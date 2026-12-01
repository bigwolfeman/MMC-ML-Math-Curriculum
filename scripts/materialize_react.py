import json, os
from datasets import load_dataset

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "react_sources")
os.makedirs(OUT, exist_ok=True)

def dump(path, rows):
    with open(path, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"  wrote {len(rows):5d} -> {path}")

# 1. StrategyQA (parquet branch; test-only mirror)
sqa = load_dataset("parquet",
      data_files="hf://datasets/wics/strategy-qa@refs/convert/parquet/strategyQA/test/0000.parquet",
      split="train")
rows = [{"question": r["question"], "answer": bool(r["answer"]),
         "facts": list(r["facts"]), "decomposition": list(r["decomposition"])}
        for r in sqa if r.get("question") and r.get("decomposition") and r.get("facts")]
dump(f"{OUT}/strategyqa.jsonl", rows)

# 2. QASC (native loads fine)
qasc = load_dataset("allenai/qasc", split="train")
rows = []
for r in qasc:
    labels = r["choices"]["label"]; texts = r["choices"]["text"]
    key = r["answerKey"]
    if key not in labels:
        continue
    ans_text = texts[labels.index(key)]
    rows.append({"question": r["question"], "formatted_question": r["formatted_question"],
                 "answerKey": key, "answer_text": ans_text,
                 "fact1": r["fact1"], "fact2": r["fact2"], "combinedfact": r["combinedfact"]})
dump(f"{OUT}/qasc.jsonl", rows)

# 3. GSM8K train (calculator-annotated solutions)
gsm = load_dataset("openai/gsm8k", "main", split="train")
rows = [{"question": r["question"], "solution": r["answer"]} for r in gsm]
dump(f"{OUT}/gsm8k_train.jsonl", rows)
print("done")
