# Answer Weighting Bug Analysis

## The Problem

User reports:
```
Ans: 582tok (15.1%) W=0.0001 U=0.0003
```

- Weighted loss (W) = 0.0001
- Unweighted loss (U) = 0.0003
- **W < U** (should be W > U with answer_weight=10.0)
- User claims: "failing every answer" (0% accuracy)

## Mathematical Proof

For W < U to occur with answer_weight = 10.0:

```
W = (N_answer * L_answer * 10 + N_format * L_format * 1) / (N_answer * 10 + N_format * 1)
U = (N_answer * L_answer + N_format * L_format) / (N_answer + N_format)

For W < U:
  9 * L_answer < 9 * L_format
  L_answer < L_format
```

**Conclusion:** W < U happens ONLY when per-token loss on answer tokens is LOWER than per-token loss on format tokens.

## Possible Root Causes

### 1. Answer Regions Not Detected (MOST LIKELY)
- `AnswerTokenWeighter.get_weights_for_batch()` cannot find `<|A|>` and `<|/A|>` tags
- All weights = 1.0 (no weighting applied)
- BUT: This would make W = U, not W < U!

### 2. Model is Better at Answers Than Format (UNLIKELY)
- Contradicts user's claim of "failing every answer"
- Possible if teacher-forcing loss (token-level) is different from generation accuracy (sequence-level)
- Exposure bias: model predicts well given correct context, but fails when generating from scratch

### 3. Answer Tags in Wrong Position
- Tags might be getting shifted or masked incorrectly
- Weighter detects wrong tokens as "answers"

### 4. Loss Computation Bug
- Maybe there's a bug in how weighted loss is computed
- Check normalization, masking, etc.

## Investigation Plan

1. **Add Debug Logging** - In `AnswerTokenWeighter.get_weights_for_batch()`:
   ```python
   # After computing weights, log:
   print(f"DEBUG weights unique: {weights.unique()}")
   print(f"DEBUG answer token count: {(weights == self.answer_weight).sum()}")
   print(f"DEBUG format token count: {(weights == self.default_weight).sum()}")
   print(f"DEBUG weight mean: {weights.mean()}")
   ```

2. **Add Per-Token Loss Logging** - In `_compute_weighted_nll_loss()`:
   ```python
   # After computing loss_per_token
   answer_mask = (weights_flat > 1.0) & (mask == 1.0)
   format_mask = (weights_flat == 1.0) & (mask == 1.0)

   if answer_mask.any():
       answer_loss = loss_per_token_flat[answer_mask].mean()
       print(f"DEBUG answer loss: {answer_loss:.6f}")

   if format_mask.any():
       format_loss = loss_per_token_flat[format_mask].mean()
       print(f"DEBUG format loss: {format_loss:.6f}")
   ```

3. **Check Tag Detection** - Verify `<|A|>` and `<|/A|>` are present in shift_labels:
   ```python
   # In get_weights_for_batch, for first sequence:
   if b == 0:
       has_start = (seq == self.answer_start_id).any()
       has_end = (seq == self.answer_end_id).any()
       print(f"DEBUG seq[0] has <|A|>: {has_start}, has <|/A|>: {has_end}")
       if has_start:
           start_pos = (seq == self.answer_start_id).nonzero()[0].item()
           print(f"DEBUG <|A|> position: {start_pos}")
       if has_end:
           end_pos = (seq == self.answer_end_id).nonzero()[0].item()
           print(f"DEBUG <|/A|> position: {end_pos}")
   ```

## Expected vs Actual

### If Weighting Works Correctly:
- Weights should show: many 1.0s, some 10.0s
- Weight mean should be ~1.5-2.0 (depending on answer percentage)
- W should be > U (higher because answer errors weighted 10x)

### If Answer Regions Not Detected:
- Weights would all be 1.0
- Weight mean = 1.0
- W = U (exactly equal)

### If Answer Tokens Have Lower Loss:
- W < U (observed behavior)
- Suggests model is MORE confident on answers than format
- Contradicts "failing every answer" claim
- Could indicate exposure bias (good at teacher forcing, bad at generation)

## Recommended Fix

**PRIORITY 1:** Add debug logging to see:
1. What are the actual weight values?
2. Are answer regions being detected?
3. What are the per-token losses for answers vs format?

Then based on findings:
- If regions not detected: Fix tag detection logic
- If weights all 1.0: Check tokenizer has special tokens
- If answer loss < format loss: This is actually CORRECT behavior! The user's interpretation may be wrong.

## Key Insight

The extremely low loss values (0.0001, 0.0003) suggest the model has nearly perfect teacher-forcing accuracy. This is CONSISTENT with exposure bias where:
- Teacher forcing: ~99.9% token accuracy (loss ≈ 0.0001)
- Generation: 0% sequence accuracy (all full answers wrong)

**The weighting might actually be working correctly!** The issue might be that W < U is the EXPECTED behavior when the model has learned to predict answers well in teacher-forcing mode, even though generated sequences are wrong.
