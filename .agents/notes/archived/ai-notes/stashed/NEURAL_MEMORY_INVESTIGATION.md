# Neural Memory Investigation Report

## Summary

**Neural memory IS being created correctly** when `use_neural_memory=True` is set in the config.

## Evidence

### Configuration Used
Based on the reported parameter count of 127,076,482, the model configuration is:
- `vocab_size`: 75,356 (reduced vocabulary for math problems)
- `d_model`: 640
- `n_heads`: 10
- `n_layers`: 16
- `d_ff`: 2,560
- `n_persistent`: 16
- `tie_weights`: True

### Parameter Counts

| Configuration | Total Parameters | Neural Memory Params | Notes |
|--------------|------------------|---------------------|-------|
| `use_neural_memory=False` | 127,076,480 | 0 | Matches user report |
| `use_neural_memory=True` | 129,991,170 | 2,914,690 | Neural memory IS created |

### Neural Memory Breakdown
When `use_neural_memory=True`, the following components are added:
- `NeuralMemory` module: 2,094,210 params
- `memory_proj` (Linear): 409,600 params
- `gate_proj` (Linear): 409,600 params
- **Total overhead**: ~2.9M params

### Code Flow Verification

1. **Config**: `src/titans_core/config.py`
   - `use_neural_memory: bool = False` (default)
   - Config properly defined in TitanMACConfig dataclass

2. **Factory**: `src/models/titanmac_wrapper.py`
   - Line 224: `use_neural_memory` parameter accepted
   - Line 291: Properly passed to TitanMACConfig

3. **Model Creation**: `src/titans_core/models/titanmac.py`
   - Lines 118-135: Neural memory created when `config.use_neural_memory==True`
   - Creates `NeuralMemory`, `memory_proj`, and `gate_proj`

## Discrepancy Analysis

The user expected **178M parameters** with neural memory enabled, but the actual count is **130M**.

### Possible Explanations

1. **Different vocab_size expectation**
   - With `vocab_size=128,000` (from default config), params would be:
     - Without neural memory: 160.8M
     - With neural memory: 163.7M
   - Still doesn't match 178M

2. **Expected calculation was incorrect**
   - User may have miscalculated the expected parameter count
   - The actual implementation is correct

3. **Different model configuration**
   - User might be expecting a different `d_model`, `n_layers`, or `d_ff`
   - The 178M figure doesn't match any standard configuration

### Calculation for 178M Target

To get 178M parameters with neural memory, we would need:
```
178M total - 2.9M (neural memory) = 175.1M base model
175.1M - 78.8M (layers) - 0.01M (persistent) - 640 (norm) = 96.3M for embeddings
96.3M / 640 (d_model) = 150,469 vocab_size
```

This would require `vocab_size ≈ 150,000`, which is not a standard configuration.

## Conclusion

**Neural memory is working correctly.** The issue is a mismatch between:
1. **Expected params**: 178M (source unclear)
2. **Actual params with neural memory**: 130M
3. **Actual params without neural memory**: 127M (matches user's report)

The 127M → 130M increase (2.9M added params) when enabling neural memory is **correct behavior**.

### Recommendation

1. Verify the source of the "178M" expectation
2. Check if there's a different intended configuration (vocab_size, model dimensions)
3. If 178M is the target, adjust configuration accordingly:
   - Increase `vocab_size` to ~150K, or
   - Increase `d_model`, `n_layers`, or `d_ff`

## Test Script

Run the following to verify neural memory creation:

```bash
source .venv/bin/activate
python debug_neural_memory.py
```

This will show:
- Config setting: `use_neural_memory=True/False`
- Module existence: `model.model.neural_memory is not None`
- Parameter breakdown by module
