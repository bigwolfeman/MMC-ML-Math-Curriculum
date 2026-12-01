#!/usr/bin/env python3
"""Teacher-render GSM8K paraphrases with explicit non-oracle admission metadata."""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import hydra
import torch
from omegaconf import DictConfig, OmegaConf
from transformers import AutoModelForCausalLM, AutoTokenizer

from olympiad_data.ir.counterfactuals import with_natural_question
from olympiad_data.ir.serialize import record_from_dict, record_to_dict
from olympiad_data.ir.validators import certify_ir


ROOT = Path(__file__).resolve().parents[1]
SYSTEM = (
    "Rewrite math word problems in natural English. Preserve every quantity, named entity, "
    "unit, comparison, rate, and arithmetic relation. Return only one complete problem ending "
    "in a question. Do not solve it or mention the answer."
)


def _anchors(record) -> tuple[str, ...]:
    values = []
    for fact in record.facts:
        if fact.provenance is not None and fact.provenance.text:
            values.append(fact.provenance.text)
    for relation in record.relations:
        for item in relation.literal_provenance:
            if item.provenance.text:
                values.append(item.provenance.text)
    return tuple(dict.fromkeys(values))


# D-21 (2026-08-11). The old `_clean` stripped three fixed labels, so the model's
# own preamble sailed straight into the question: 1,047 of 2,689 accepted
# paraphrases (38.9%) began "Here's a rewritten problem in natural English: ...".
# That text then trains as if it were part of the word problem. Match the whole
# family instead -- a short leading clause ending in a colon that talks about
# rewriting -- rather than enumerating the phrasings the model happened to use.
_SCAFFOLD = re.compile(
    r"^\s*(?:sure|okay|here)?[^.?!]{0,300}?"
    r"(?:rewritten|rewrite|rephrase|paraphrase|version|wording|strategy|"
    r"natural english|problem)\b[^.?!]{0,200}?:\s*",
    flags=re.IGNORECASE,
)
# Fail-closed companion to the stripper. Anchored at position 0 and restricted to
# opener phrases, so a legitimate "there's a significant difference..." is not
# touched while "Here's a rewritten version of the problem..." is. A first pass
# stripped 97.8% of the scaffold family but 31 accepted paraphrases still opened
# with one -- the preamble ran past the strip bound. Rejecting what survives the
# strip is the difference between "usually clean" and "clean".
_SCAFFOLD_OPENER = re.compile(
    r"^\s*(?:sure|okay|of course|certainly|here'?s|here is|below is|this is|"
    r"i(?:'ve| have)\s+rewritten)\b",
    flags=re.IGNORECASE,
)
_NUMBER = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")


def _clean(text: str) -> str:
    text = text.strip().strip('"')
    text = _SCAFFOLD.sub("", text, count=1)
    text = re.sub(r"^(Paraphrase|Rewritten problem|Problem)\s*:\s*", "", text, flags=re.I)
    return " ".join(text.split()).strip('"')


def _still_scaffolded(question: str) -> bool:
    """Whether the model's own preamble survived `_clean`."""

    return _SCAFFOLD_OPENER.search(question) is not None


def _numbers(text: str) -> list[str]:
    return sorted(token.replace(",", "") for token in _NUMBER.findall(text))


def _numeric_fidelity_problem(question: str, original: str) -> str | None:
    """Reject a paraphrase that does not state the same quantities as the source.

    D-21's real damage: 889 of 2,689 (33.1%) carried a different number multiset
    from the problem they claim to restate, while the IR they ship is the
    ORIGINAL's, unchanged. One read "She gives her sister 3 shirts" over an IR
    that divides by 3. Certification cannot see it -- the IR is correct, and
    `ir_facts_grounded` only asks that each fact VALUE appear somewhere in the
    prose, whatever the prose now means.

    Requiring the exact multiset is stricter than requiring the anchors: it also
    catches INVENTED numbers, which an anchor check passes by construction.
    """

    stated, source = _numbers(question), _numbers(original)
    if stated == source:
        return None
    missing = sorted(set(source) - set(stated))
    extra = sorted(set(stated) - set(source))
    if missing:
        return f"drops {', '.join(missing[:3])}"
    if extra:
        return f"invents {', '.join(extra[:3])}"
    return "restates a quantity a different number of times"


@hydra.main(version_base="1.3", config_path="../configs/data_build", config_name="stage1_paraphrases")
def main(config: DictConfig) -> None:
    torch.manual_seed(int(config.seed))
    source = ROOT / str(config.input_jsonl)
    output = ROOT / str(config.output_jsonl)
    manifest_path = ROOT / str(config.manifest)
    records = [record_from_dict(json.loads(line)) for line in source.open() if line.strip()]
    if config.max_records is not None:
        records = records[: int(config.max_records)]

    tokenizer = AutoTokenizer.from_pretrained(str(config.teacher_model), local_files_only=True)
    tokenizer.padding_side = "left"
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token_id = tokenizer.eos_token_id
    model = AutoModelForCausalLM.from_pretrained(
        str(config.teacher_model), local_files_only=True, torch_dtype=torch.bfloat16
    ).cuda().eval()

    resume_from = int(config.resume_from_index)
    if resume_from < 0 or resume_from > len(records):
        raise ValueError(f"resume_from_index out of range: {resume_from}")
    accepted = 0
    rejects = Counter()
    digest = hashlib.sha256()
    output.parent.mkdir(parents=True, exist_ok=True)
    if resume_from:
        if not output.is_file():
            raise FileNotFoundError("resume requested but output JSONL is absent")
        existing = output.read_bytes()
        digest.update(existing)
        accepted = sum(1 for line in existing.splitlines() if line.strip())
    with output.open("a" if resume_from else "w", encoding="utf-8") as writer:
        batch_size = int(config.batch_size)
        for start in range(resume_from, len(records), batch_size):
            batch = records[start : start + batch_size]
            prompts = []
            for record in batch:
                anchors = _anchors(record)
                user = (
                    "Required exact substrings (each must appear): "
                    + ", ".join(json.dumps(value) for value in anchors)
                    + "\nOriginal problem: "
                    + record.natural_question
                )
                for candidate_index in range(int(config.candidates_per_record)):
                    prompts.append(
                        tokenizer.apply_chat_template(
                            [
                                {"role": "system", "content": SYSTEM},
                                {
                                    "role": "user",
                                    "content": user
                                    + f"\nUse a distinct wording strategy number {candidate_index + 1}.",
                                },
                            ],
                            tokenize=False,
                            add_generation_prompt=True,
                        )
                    )
            encoded = tokenizer(prompts, return_tensors="pt", padding=True).to("cuda")
            with torch.inference_mode():
                generated = model.generate(
                    **encoded,
                    max_new_tokens=int(config.max_new_tokens),
                    do_sample=True,
                    temperature=float(config.temperature),
                    top_p=float(config.top_p),
                    pad_token_id=tokenizer.pad_token_id,
                )
            continuations = generated[:, encoded.input_ids.shape[1] :]
            texts = tokenizer.batch_decode(continuations, skip_special_tokens=True)
            count = int(config.candidates_per_record)
            for record_index, record in enumerate(batch):
                anchors = _anchors(record)
                accepted_candidate = None
                for raw in texts[record_index * count : (record_index + 1) * count]:
                    question = _clean(raw)
                    if question == record.natural_question or not question.endswith("?"):
                        rejects["not_distinct_complete_question"] += 1
                        continue
                    if _still_scaffolded(question):
                        rejects["scaffold_survived_clean"] += 1
                        continue
                    if not all(value in question for value in anchors):
                        rejects["missing_required_anchor"] += 1
                        continue
                    fidelity = _numeric_fidelity_problem(
                        question, record.natural_question
                    )
                    if fidelity is not None:
                        rejects[f"numeric_fidelity:{fidelity.split()[0]}"] += 1
                        continue
                    try:
                        candidate = with_natural_question(
                            record,
                            question,
                            problem_id=f"{record.problem_id}/teacher_paraphrase/0",
                        )
                    except ValueError:
                        rejects["provenance_reanchor"] += 1
                        continue
                    report = certify_ir(candidate)
                    if not report.accepted:
                        for check in report.failed_checks():
                            rejects[f"ir:{check.id}"] += 1
                        continue
                    accepted_candidate = candidate
                    break
                if accepted_candidate is not None:
                    line = json.dumps(
                        record_to_dict(accepted_candidate),
                        sort_keys=True,
                        separators=(",", ":"),
                    ) + "\n"
                    writer.write(line)
                    digest.update(line.encode())
                    accepted += 1
            print(f"[*] teacher paraphrases {min(start + batch_size, len(records))}/{len(records)} accepted={accepted}")

    rate = accepted / len(records) if records else 0.0
    manifest = {
        "resolved_config": OmegaConf.to_container(config, resolve=True),
        "source_records": len(records),
        "accepted_records": accepted,
        "acceptance_rate": rate,
        "reject_reasons": dict(sorted(rejects.items())),
        "output_sha256": digest.hexdigest(),
        "semantic_equivalence_oracle": False,
        "admission_scope": "anchor preservation plus typed-IR validity; free-form semantic equivalence is not proven",
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(manifest, indent=2, sort_keys=True))
    if rate < float(config.min_acceptance_rate):
        raise RuntimeError(f"teacher paraphrase acceptance {rate:.1%} below configured floor")


if __name__ == "__main__":
    main()
