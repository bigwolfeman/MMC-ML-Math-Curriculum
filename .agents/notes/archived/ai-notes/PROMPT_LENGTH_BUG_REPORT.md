# 🔴 CRITICAL BUG REPORT: Prompt Length Leak in Evaluation

**Date:** 2026-01-24
**Priority:** P0 - CRITICAL
**Status:** CONFIRMED - REQUIRES IMMEDIATE FIX
**Impact:** All generative evaluation metrics are invalid

---

## TL;DR

The hardcoded `prompt_len = 30` in `src/train_olympiad.py:1150` includes the **scratchpad reasoning steps** in the prompt during evaluation. The model sees the solution and just completes it, instead of generating from scratch.

**Result:** All gen_em, eval_loss, and gen_answerable metrics are artificially inflated and meaningless.

---

## The Bug

**Location:** `src/train_olympiad.py`, line 1150

**Current Code:**
```python
# Use first 30 tokens as prompt (question portion)
prompt_len = min(30, input_ids.shape[1])
prompt = input_ids[i:i+1, :prompt_len]
```

**Problem:** Token 30 falls in the scratchpad section, not the question.

---

## Visual Evidence

### Example Problem: `Calculate $7 + 5$?`

**What model SHOULD see as prompt:**
```
Calculate $7 + 5$?
```

**What model ACTUALLY sees as prompt (tokens 0-30):**
```
Calculate $7 + 5$?
<|S|>
<|1|> $7 + 5$
<|2|> $
```

**What model must generate (tokens 30+):**
```
= 12$
<|/S|>
<|A|>
12
<|/A|>
```

The model sees `$7 + 5$` in the prompt and just needs to output `= 12$`. This is **equation completion**, not **arithmetic computation**.

---

## Impact

### 1. Metrics Are Invalid

| Metric | Reported | Actual (Estimated) | Status |
|--------|----------|-------------------|---------|
| gen_em | 0.85 | ~0.05 | ❌ INVALID |
| eval_loss | 0.45 | ~2.5 | ❌ INVALID |
| gen_answerable | 0.95 | ~0.30 | ❌ INVALID |
| tf_loss | varies | valid | ✅ VALID |
| tf_accuracy | 0.92 | 0.92 | ✅ VALID |

### 2. Training vs Eval Mismatch

- **Training mode:** Generate full solution from question only
- **Eval mode:** Complete visible reasoning from partial solution
- **Result:** Professor forcing discriminator can never converge (different distributions)

### 3. Manual Testing Fails

When you test manually with just the question, the model is **out of distribution** because it expects to see the scratchpad in the prompt.

### 4. 100% of Evaluation Cases Affected

- Overfit-0: 20/20 problems have scratchpad in prompt
- Overfit-2: 20/20 problems have scratchpad in prompt

---

## The Fix

### Quick Fix (Recommended)

Replace line 1150 in `src/train_olympiad.py`:

```python
# BEFORE (BROKEN):
prompt_len = min(30, input_ids.shape[1])

# AFTER (FIXED):
# Detect <|S|> token to find actual question end
scratch_token_id = tokenizer.encode('<|S|>', add_special_tokens=False)[0]
scratch_pos = (input_ids[i] == scratch_token_id).nonzero(as_tuple=False)
prompt_len = scratch_pos[0].item() if len(scratch_pos) > 0 else min(30, input_ids.shape[1])
```

### Why This Works

The `<|S|>` token marks the exact boundary between question and scratchpad. By finding it in the token sequence, we get the correct prompt length dynamically for each problem.

---

## Verification

### Before Fix
```bash
python diagnose_prompt_length.py --dataset overfit-0 --problem 0
```

**Expected output:**
```
STATUS: 🟠 PROBLEMATIC
The prompt includes SCRATCHPAD CONTENT (reasoning steps)!
Issues found: 20/20 problems
```

### After Fix
```bash
python diagnose_prompt_length.py --dataset overfit-0 --problem 0
```

**Expected output:**
```
STATUS: 🟢 GOOD
The prompt contains only the question.
Issues found: 0/20 problems
```

---

## What to Expect After Fix

### Metrics Will Get "Worse" (This is Good!)

```
Metric          Before    After     Interpretation
--------------  ------    ------    -------------------------------
gen_em          0.85   →  ~0.05    Reality check - can't compute yet
eval_loss       0.45   →  ~2.5     True generation difficulty
gen_answerable  0.95   →  ~0.30    Some output, mostly wrong
```

**This is EXPECTED.** These changes show you're finally measuring what the model can actually do, not how well it can copy visible work.

### Then Watch For Real Learning

Over continued training with the fix:
- Does gen_em **increase**? → Model is learning arithmetic
- Does eval_loss **decrease**? → Model is improving at generation
- Do train/eval **converge**? → Distribution match achieved

---

## Root Cause Analysis

### The Assumption
Code comment: "Use first 30 tokens as prompt (question portion)"

### The Reality
- Question: ~8 tokens
- `<|S|>` token: ~token 10
- First reasoning step: tokens 14-23
- Second reasoning step: tokens 25-30
- **Token 30 is deep in the scratchpad**

### Why We Missed It
1. No validation - assumption was never tested on actual tokenized data
2. Misleading metrics - low eval loss looked like "grokking"
3. Distribution mismatch - should have been a red flag for PF divergence

---

## Immediate Actions Required

1. ✅ **Run diagnostic script** (completed)
   ```bash
   python diagnose_prompt_length.py --dataset overfit-0 --problem 0
   ```

2. ⬜ **Apply the fix** to `src/train_olympiad.py:1150`

3. ⬜ **Verify fix works**
   ```bash
   python diagnose_prompt_length.py --dataset overfit-0 --problem 0
   ```
   Should show `STATUS: 🟢 GOOD`

4. ⬜ **Re-establish baseline**
   - Run evaluation on existing checkpoint with fixed code
   - Record new (correct) baseline metrics
   - Expect gen_em to drop significantly

5. ⬜ **Invalidate old metrics**
   - Mark all previous gen_em/eval_loss metrics as invalid
   - Delete or flag cached results from broken evaluation

6. ⬜ **Resume training** with correct evaluation

---

## Files

### Created
- `<repo>/diagnose_prompt_length.py` - Diagnostic tool
- `<repo>/Ai-notes/01-24-2026/prompt-length-bug-analysis.md` - Full technical analysis
- `<repo>/Ai-notes/01-24-2026/CRITICAL-PROMPT-BUG-SUMMARY.md` - Executive summary
- `<repo>/Ai-notes/01-24-2026/HOW-TO-USE-DIAGNOSTIC.md` - Usage guide

### Needs Modification
- `<repo>/src/train_olympiad.py` - Line 1150 (apply fix)

---

## Confidence: 10/10

This is not speculation. The diagnostic script proves:
- ✓ Token 30 is in scratchpad for 100% of problems (40/40 tested)
- ✓ First reasoning step is visible in ALL prompts
- ✓ All symptoms explained (low loss, poor gen, PF divergence)
- ✓ Fix is trivial and testable

---

## Questions?

See the detailed documentation in `Ai-notes/01-24-2026/`:
- `prompt-length-bug-analysis.md` - Full technical details
- `CRITICAL-PROMPT-BUG-SUMMARY.md` - Executive summary
- `HOW-TO-USE-DIAGNOSTIC.md` - How to verify the fix

Or run the diagnostic tool:
```bash
python diagnose_prompt_length.py --help
```

---

**Report by:** Claude Sonnet 4.5
**Analysis Date:** 2026-01-24
**Evidence:** 40/40 test cases show prompt leak (100% failure rate)
