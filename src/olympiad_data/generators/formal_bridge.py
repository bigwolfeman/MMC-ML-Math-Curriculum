"""Stage 29 Lean/Z3 offline formal-artifact bridge generators."""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.cert_payload import encode_cert_payload
from olympiad_data.generators.registry import GeneratorRegistry

__all__: list[str] = []


_ARTIFACT_QUESTION_FRAMES: tuple[str, ...] = (
    "{title}: certify the {obligation} using the offline checked {backend} artifact.",
    "Use the pinned {backend} artifact for {title} to close the {obligation}.",
    "For {title}, cite the artifact that verifies the {obligation}.",
    "Check the {obligation} for {title} from the stored {backend} certificate.",
    "Bind {title} to the {obligation} and return the checked artifact citation.",
    "Confirm the offline {obligation} in {title} without rerunning the solver.",
    "Promote {title} by consuming the verified {backend} artifact for the {obligation}.",
    "Audit {title}: the {obligation} must be covered by the pinned artifact.",
    "Close the formal bridge for {title} through the {obligation}.",
    "Read the {backend} artifact for {title} and certify the {obligation}.",
)

_GENERIC_OBLIGATIONS: tuple[str, ...] = (
    "hash-and-status boundary check",
    "toolchain provenance precondition check",
    "problem-fingerprint equality binding",
    "theorem-name graph binding",
    "proof-source constructive witness check",
    "dependency edge case check",
    "verified-backend rejection guard",
    "single-target assembly boundary check",
    "boundary precondition check",
    "equality theorem check",
    "constructive witness check",
    "case branch coverage check",
    "invalid-input rejection guard",
    "zero and one boundary check",
    "domain precondition ledger",
    "formal graph dependency check",
)

_STAGE_OBLIGATION_HINTS: dict[str, tuple[str, ...]] = {
    "29.1": (
        "CRT compatibility witness",
        "non-coprime residue boundary",
        "modulus-domain precondition",
        "constructive congruence witness",
    ),
    "29.2": (
        "branch exhaustion certificate",
        "residue-class coverage boundary",
        "case-split completeness check",
        "modular partition proof",
    ),
    "29.3": (
        "simple-graph degree rejection",
        "impossible graph boundary",
        "contradiction leaf check",
        "degree precondition failure",
    ),
    "29.4": (
        "Lean statement parse check",
        "Nat-domain theorem header",
        "type-correct equality statement",
        "kernel parse boundary",
    ),
    "29.5": (
        "Lean theorem skeleton check",
        "proof-term dependency check",
        "Nat.add_zero theorem binding",
        "skeleton completeness check",
    ),
    "29.6": (
        "Lean checked-proof reference",
        "kernel proof replay",
        "equality lemma verification",
        "closed theorem dependency",
    ),
    "29.7": (
        "cross-oracle Lean leaf",
        "proof-graph dependency edge",
        "formal leaf handoff",
        "equality-leaf assembly",
    ),
    "29.8": (
        "autoformalization rejection",
        "malformed graph claim rejection",
        "invalid precondition guard",
        "refutation artifact check",
    ),
    "29.9": (
        "manifest provenance record",
        "artifact list integrity check",
        "path-hash-backend tuple",
        "manifest boundary object",
    ),
    "29.10": (
        "C4 promotion assembly",
        "kernel-checked final leaf",
        "formal artifact dependency close",
        "single-target C4 proof graph",
    ),
}


def _artifact_question(rng: random.Random, spec: "_BridgeSpec", *, theorem: str, statement: str) -> str:
    """Question variety for a fixed offline-checked artifact.

    The artifact itself stays canonical and hash-pinned.  The question surface
    varies the formal obligation being inspected: hash, provenance, theorem
    binding, rejection guard, branch coverage, or proof-graph handoff. The
    *drawn artifact's own* theorem/statement is always stated (not a generic
    per-generator constant) so that when a generator draws among multiple
    candidate artifacts with different recorded verdicts, the specific claim
    being certified -- and hence the answer -- is recoverable from the
    question alone. Without this, the verdict would be an undisclosed coin
    flip the model could not predict before the trace's ``formal_artifact:``
    line (which is emitted after the answer).
    """

    obligation = rng.choice(_STAGE_OBLIGATION_HINTS[spec.stage] + _GENERIC_OBLIGATIONS)
    backend = "Lean" if spec.backend == "lean4" else "Z3"
    surface = f"formal_id={spec.stage}; theorem={theorem}; statement={statement}"
    return rng.choice(_ARTIFACT_QUESTION_FRAMES).format(
        title=spec.title,
        backend=backend,
        obligation=obligation,
    ) + f" Data: {surface}."


_FIXTURE_ROOT = (
    Path(__file__).resolve().parents[1]
    / "certification"
    / "fixtures"
    / "formal_bridge"
)


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _display_path(path: Path) -> str:
    try:
        return str(path.relative_to(Path.cwd()))
    except ValueError:
        return str(path)


def _artifact_verdict(payload: dict) -> str:
    """The artifact's own recorded mathematical verdict.

    A v2 artifact's top-level ``status`` records whether the *check itself*
    succeeded (matched the builder's ``expected_status``) -- it is always
    ``"verified"`` for a correctly-built fixture, even when the underlying
    obligation is refuted. The genuine verified-vs-refuted bit for
    Z3-backed obligations lives in ``backend_result.status``. Lean-backed
    artifacts have no obligation-kind concept (Lean is binary compile
    success/failure), so their top-level ``status`` (recorded by
    ``build_lean_artifact``/``build_lean_reference_artifact``) *is* the
    genuine verdict.
    """

    backend_result = payload.get("backend_result")
    if isinstance(backend_result, dict) and isinstance(backend_result.get("status"), str):
        return backend_result["status"]
    status = payload.get("status")
    return status if isinstance(status, str) else "unknown"


@dataclass(frozen=True, slots=True)
class _DrawnArtifact:
    step: ReasoningStep
    verdict: str
    statement: str
    theorem: str
    reference: dict  # {"path", "sha256", "backend"} for cert_payload["formal_artifacts"]


def _artifact_step(filename: str, backend: str) -> _DrawnArtifact:
    """Build the ``formal_artifact:`` trace line and return the fixture's own facts.

    The line's ``status=`` field is grounded in the fixture's own recorded
    verdict (see ``_artifact_verdict``) rather than a hardcoded string, so the
    disclosed artifact and the problem's answer always agree. The statement
    and theorem name are also read back from the fixture (not a per-generator
    constant) so that when a generator draws among multiple candidate
    artifacts, the caller can surface the *specific* claim being certified
    into the question -- otherwise the verdict would be ungrounded.
    """

    artifact_path = _FIXTURE_ROOT / filename
    payload = json.loads(artifact_path.read_text(encoding="utf-8"))
    verdict = _artifact_verdict(payload)
    # 2026-09-04: the repository path and the 64-hex sha256 left the trace.
    # They are pipeline metadata in the supervised target (and the path held
    # the stage index); the validator reads them from cert_payload instead
    # (certification/formal_artifacts.py::_payload_reference_lines). This
    # line is excluded from the fixtures' problem_fingerprint, so the pinned
    # artifacts stay valid.
    step = _step(f"formal_artifact: backend={backend}; status={verdict}", "formal_artifact")
    return _DrawnArtifact(
        step=step,
        reference={
            "path": _display_path(artifact_path),
            "sha256": _sha256_file(artifact_path),
            "backend": backend,
        },
        verdict=verdict,
        statement=str(payload["statement"]["normalized"]),
        theorem=str(payload["theorem"]["name"]),
    )


@dataclass(frozen=True, slots=True)
class _BridgeSpec:
    stage: str
    registry: str
    class_name: str
    title: str
    backend: str
    artifact: str
    # Note: the question surface no longer uses a spec-level constant statement
    # -- it is read back from the drawn artifact itself (see _artifact_step /
    # _DrawnArtifact) so it always matches whichever candidate fixture (and
    # verdict) was actually cited. A per-spec constant here would go stale the
    # moment a generator draws among >1 candidates with different statements.
    theorem: str
    problem_type: str
    cue: str
    # Candidate fixture filenames to draw from at generation time. Empty means
    # "only ``artifact``" (a single sound recorded verdict -- see per-stage
    # notes in _SPECS). When non-empty the tuple always includes ``artifact``
    # itself as one candidate.
    artifact_variants: tuple[str, ...] = ()


class _FormalBridgeBase(ProblemGenerator):
    _spec: _BridgeSpec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return Domain.COMPETITION

    @property
    def problem_types(self) -> list[str]:
        return [self._spec.problem_type]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 1.0,
        *,
        max_digits=None,
        min_digits=None,
        **kwargs,
    ) -> Problem:
        selected = problem_type or self._spec.problem_type
        if selected != self._spec.problem_type:
            raise ValueError(f"unsupported problem_type {selected!r}; expected {self._spec.problem_type!r}")
        rng = kwargs.get("_rng", random)
        return _problem(self._spec, rng)


def _problem(spec: _BridgeSpec, rng: random.Random) -> Problem:
    source_kind = "Lean" if spec.backend == "lean4" else "Z3"
    candidates = spec.artifact_variants or (spec.artifact,)
    artifact_name = rng.choice(candidates)
    drawn = _artifact_step(artifact_name, spec.backend)
    answer = f"artifact: claim {drawn.verdict}"
    steps = (
        _step(f"given: backend={spec.backend}; formal_id={spec.stage}; source={source_kind}", "given"),
        _step("goal: certify(artifact); live_solver_run=false", "goal"),
        # Canonical symbolic provenance marker: names the three integrity checks
        # the C4 formal-artifact validator actually enforces (problem fingerprint,
        # artifact/source hash, toolchain provenance). Replaces the old English
        # `signals:` liturgy line; carries the same semantic intent as a Lean-shaped
        # tactic-application op with a brace-tokened symbolic payload (no prose).
        _step("use: artifact_provenance{fingerprint,artifact_hash,toolchain}", "use"),
        # 2026-09-04: `family={spec.cue}` is the generator cue and `artifact_proof=offline_manifest` is pipeline vocabulary,
        # both metadata -- but every byte of this trace is hashed into the 23 fixture files under
        # certification/fixtures/{formal_bridge,lean} as `problem_fingerprint`, so this line cannot change without
        # re-pinning those fixtures. Left as-is and recorded in the 2026-09-04 metadata-sweep note.
        _step(f"recognize: proof_leaf=declared; family={spec.cue}; artifact_proof=offline_manifest", "recognize"),
        _step(f"claim: P0 := stmt[{spec.theorem}]", "claim"),
        _step(f"lemma: L0 theorem={spec.theorem} backend={spec.backend}", "lemma"),
        _step("depends_on: L0 <- {P0}", "depends_on"),
        _step("assemble: target <- {L0}", "assemble"),
        _step("check: deps={L0}; branches_exhaustive=single", "check"),
        _step(f"answer: {answer}", "answer"),
        drawn.step,
    )
    return Problem(
        question_template=_artifact_question(rng, spec, theorem=drawn.theorem, statement=drawn.statement),
        steps=steps,
        answer=answer,
        stage=spec.stage,
        domain=Domain.COMPETITION,
        problem_type=spec.problem_type,
        difficulty=1.0,
        symbolic_answer=answer,
        cert_payload=encode_cert_payload({"formal_artifacts": [drawn.reference]}),
    )


_SPECS: tuple[_BridgeSpec, ...] = (
    _BridgeSpec(
        "29.1",
        "z3_arithmetic_leaf_artifact_29_1",
        "Z3ArithmeticLeafArtifactGenerator",
        "Z3 Arithmetic Leaf Artifact",
        "z3",
        "stage29_1_z3_arithmetic_leaf.json",
        "crt_compatibility",
        "z3_arithmetic_leaf_artifact",
        "z3_arithmetic_leaf",
        (
            "stage29_1_z3_arithmetic_leaf.json",
            "stage29_1_z3_arithmetic_leaf_refuted.json",
        ),
    ),
    _BridgeSpec(
        "29.2",
        "z3_branch_artifact_29_2",
        "Z3BranchArtifactGenerator",
        "Z3 Branch Artifact",
        "z3",
        "stage29_2_z3_branch.json",
        "modular_branch_exhaustive",
        "z3_branch_artifact",
        "z3_branch_coverage",
        (
            "stage29_2_z3_branch.json",
            "stage29_2_z3_branch_refuted.json",
        ),
    ),
    _BridgeSpec(
        "29.3",
        "z3_contradiction_artifact_29_3",
        "Z3ContradictionArtifactGenerator",
        "Z3 Contradiction Artifact",
        "z3",
        "stage29_3_z3_contradiction.json",
        "simple_graph_degree_refutation",
        "z3_contradiction_artifact",
        "z3_checked_refutation",
        (
            "stage29_3_z3_contradiction.json",
            "stage29_3_z3_contradiction_verified.json",
        ),
    ),
    _BridgeSpec(
        "29.4",
        "lean_statement_parse_artifact_29_4",
        "LeanStatementParseArtifactGenerator",
        "Lean Statement Parse Artifact",
        "lean4",
        "stage29_4_lean_statement_parse.json",
        "add_zero_statement_cert",
        "lean_statement_parse_artifact",
        "lean_checked_statement_parse",
    ),
    _BridgeSpec(
        "29.5",
        "lean_theorem_skeleton_artifact_29_5",
        "LeanTheoremSkeletonArtifactGenerator",
        "Lean Theorem Skeleton Artifact",
        "lean4",
        "stage29_5_lean_theorem_skeleton.json",
        "add_zero_skeleton_cert",
        "lean_theorem_skeleton_artifact",
        "lean_checked_skeleton",
    ),
    _BridgeSpec(
        "29.6",
        "lean_checked_proof_reference_29_6",
        "LeanCheckedProofReferenceGenerator",
        "Lean Checked Proof Reference",
        "lean4",
        "stage29_6_lean_checked_proof.json",
        "add_zero_checked_cert",
        "lean_checked_proof_reference",
        "lean_checked_proof",
    ),
    _BridgeSpec(
        "29.7",
        "cross_oracle_lean_leaf_29_7",
        "CrossOracleLeanLeafGenerator",
        "Cross-Oracle Proof Graph with Lean Leaf",
        "lean4",
        "stage29_7_cross_oracle_lean_leaf.json",
        "lean_leaf_dependency",
        "cross_oracle_lean_leaf",
        "cross_oracle_formal_leaf",
    ),
    _BridgeSpec(
        "29.8",
        "autoformalization_rejection_artifact_29_8",
        "AutoformalizationRejectionArtifactGenerator",
        "Autoformalization Rejection Artifact",
        "z3",
        "stage29_8_autoformalization_rejection.json",
        "autoformalization_rejection",
        "autoformalization_rejection_artifact",
        "checked_rejection_case",
        (
            "stage29_8_autoformalization_rejection.json",
            "stage29_8_autoformalization_rejection_verified.json",
        ),
    ),
    _BridgeSpec(
        "29.9",
        "formal_artifact_manifest_29_9",
        "FormalArtifactManifestGenerator",
        "Formal Artifact Provenance Manifest",
        "z3",
        "stage29_9_formal_artifact_manifest.json",
        "formal_artifact_manifest",
        "formal_artifact_manifest",
        "manifest_provenance",
        (
            "stage29_9_formal_artifact_manifest.json",
            "stage29_9_formal_artifact_manifest_refuted.json",
        ),
    ),
    _BridgeSpec(
        "29.10",
        "c4_proof_assembly_29_10",
        "C4ProofAssemblyGenerator",
        "C4 Proof Assembly",
        "lean4",
        "stage29_10_c4_proof_assembly.json",
        "c4_formal_artifact_assembly",
        "c4_proof_assembly",
        "c4_formal_assembly",
    ),
)


def _register(spec: _BridgeSpec) -> None:
    cls = type(spec.class_name, (_FormalBridgeBase,), {"_spec": spec})
    GeneratorRegistry.register(spec.registry)(cls)
    globals()[spec.class_name] = cls
    __all__.append(spec.class_name)


for _spec in _SPECS:
    _register(_spec)
