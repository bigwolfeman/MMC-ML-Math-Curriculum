# Stage ID Lookup Fix

**Date:** 2025-02-02
**Issue:** RuntimeError: No generators registered for stage 2.22
**Root Cause:** Mismatch between generator registration format (letter IDs) and shard_manager lookup format (numeric IDs)

## Problem Summary

The training system encountered a `RuntimeError` when trying to generate data for stage "2.22":

```
RuntimeError: No generators registered for stage 2.22
```

This occurred because:

1. **Generators are registered with letter-based stage IDs** (e.g., `"2v"`)
   - Example: `Comparison2v` is initialized with `stage="2v"`
   - The registry stores this as `_by_stage["2v"] = ["comparison_2v"]`

2. **Shard manager queries with numeric stage IDs** (e.g., `"2.22"`)
   - `shard_manager.py` line 439: `GeneratorRegistry.for_stage("2.22")`
   - This lookup failed because `_by_stage["2.22"]` was empty

3. **LEGACY_STAGE_MAP provides the mapping** (e.g., `"2v" -> "2.22"`)
   - But the registry wasn't using this map for lookups

## Solution

Modified `<repo>/src/olympiad_data/generators/registry.py` to add bidirectional stage ID conversion in the `for_stage()` method.

### Changes Made

1. **Added dual-format stage tracking** (lines 329-349)
   - `lookup_stage`: Converted to letter format for registry lookup (generators indexed by letter IDs)
   - `config_stage`: Converted to numeric format for config lookup (configs indexed by numeric IDs)

2. **Bidirectional conversion logic:**
   ```python
   # Numeric "2.22" -> Letter "2v" for registry lookup
   if isinstance(stage, str) and '.' in stage:
       reverse_map = {v: k for k, v in LEGACY_STAGE_MAP.items()}
       lookup_stage = reverse_map.get(stage, stage)

   # Letter "2v" -> Numeric "2.22" for config lookup
   elif isinstance(stage, str) and not '.' in stage:
       config_stage = LEGACY_STAGE_MAP.get(stage, stage)
   ```

3. **Updated stage references throughout the method:**
   - Line 352: Use `lookup_stage` for registry lookups
   - Line 368: Use `lookup_stage` for parent stage parsing
   - Line 382-383: Use `config_stage` for `is_substage()` and `get_stage_config()`
   - Line 429: Use `lookup_stage` for sibling comparison
   - Lines 436-440: Convert sibling keys from letter to numeric for config lookups

## Testing

Tested all 66 entries in `LEGACY_STAGE_MAP`:
- All bidirectional conversions work correctly
- Stage "2.22" now successfully finds `comparison_2v` generator
- Letter and numeric IDs return identical generator sets

### Test Results

```
✓ Stage "2v" <-> "2.22": 1 generator (Comparison2v)
✓ Stage "2a" <-> "2.1": 1 generator
✓ Stage "2f" <-> "2.6": 1 generator
✓ All 66 LEGACY_STAGE_MAP entries passed
```

## Impact

- **Backward compatible:** Existing code using letter IDs continues to work
- **Forward compatible:** New code using numeric IDs now works
- **Consistent behavior:** Both formats return identical results
- **No breaking changes:** All generators maintain their original stage IDs

## Files Modified

- `<repo>/src/olympiad_data/generators/registry.py`
  - `for_stage()` method: Added bidirectional stage ID conversion

## Related Files

- `<repo>/src/olympiad_data/curriculum/stages.py`
  - Contains `LEGACY_STAGE_MAP` (mapping letter -> numeric)
  - `is_substage()` and `get_stage_config()` expect numeric format

- `<repo>/src/olympiad_data/datasets/shard_manager.py`
  - Line 439: Calls `GeneratorRegistry.for_stage(stage)` with numeric IDs

- `<repo>/src/olympiad_data/generators/arithmetic/comparison_v2.py`
  - Example generator registered with letter ID: `Comparison2v(stage="2v")`
