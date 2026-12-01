# Architecture Evolution Case Study: From Modular Monoliths to Async Pipelines

**Date:** 2026-02-03
**Context:** FAT (Feature-Architecture-Thinking) Workshop Material
**Result:** 60-100% training throughput improvement

---

## Executive Summary

This document chronicles the evolution of the Olympiad-AI data pipeline through two major refactors. Both changes addressed "footguns" - architectural problems that weren't visible at the surface level but emerged during scaling. The original architecture *appeared* modular (class inheritance, separation of files) but had hidden coupling that made it slow and brittle.

**Key Insight:** Modularity of *code structure* is not the same as modularity of *concerns*. You can have clean class hierarchies that still create implicit dependencies and performance bottlenecks.

---

## Part 1: The Generator Architecture

### What We Started With (V1)

The original generators used classic OOP inheritance:

```
MultiDigitAdditionBase (base class)
    ├── TwoDigitAdditionGenerator
    ├── ThreeDigitAdditionGenerator
    ├── FourDigitAdditionGenerator
    └── ... (20+ subclasses)
```

**Why it looked modular:**
- Clear class hierarchy
- Each digit count in its own class
- Base class shared common logic
- Separate files per operation type

**Sample V1 code pattern:**
```python
class MultiDigitAdditionBase(ProblemGenerator):
    _digit_count: int = 2

    def generate_reasoning(self, problem_data):
        if self._digit_count == 2:
            steps.extend(self._two_digit_reasoning(a, b))
        elif self._digit_count == 3:
            steps.extend(self._three_digit_reasoning(a, b))
        elif self._digit_count == 4:
            steps.extend(self._four_digit_reasoning(a, b))
        # Each branch: 50+ lines of similar-but-different logic
```

### The Hidden Footguns

#### 1. Reasoning Drift
Each `_N_digit_reasoning()` method was implemented separately. When we needed to change the scratchpad format (e.g., switch from `*` to `×`), we had to update 20+ locations. Some got missed, creating inconsistent training data.

#### 2. Shape Coverage Gaps
A "3-digit multiplication" generator only generated `### × ###`. It never generated `### × ##` or `### × #`. The model never saw these shapes during training but encountered them at inference. This caused silent accuracy degradation.

#### 3. Commutation Blindness
For addition (`47 + 38`), we weren't guaranteed to also generate `38 + 47`. The model learned position-dependent patterns instead of the commutative property.

#### 4. Difficulty Coupling
Each generator had its own difficulty scaling logic. Stage 2.1 and Stage 2.6 scaled difficulty differently, creating inconsistent curriculum progression.

#### 5. Invisible Performance Cost
Each `generate()` call did:
- Random number generation
- String formatting with f-strings
- List building for reasoning steps
- Multiple dictionary allocations

This added up to ~80% of each training step being CPU-bound generation.

### What We Moved To (V2)

**Core insight:** Separate *what* to generate (config) from *how* to generate (strategy) from *the act of* generating (generator shell).

```
┌─────────────────────────────────────────────────────────┐
│  StageConfig (frozen dataclass)                         │
│  - stage_id: "2.6"                                      │
│  - shape_matrix: ShapeMatrix(shapes, is_commutative)   │
│  - difficulty_tiers: (easy, medium, hard)              │
│  - reasoning_strategy: "carry_pattern"                  │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│  BinaryOpGenerator (thin shell)                         │
│  - Picks shape from config                              │
│  - Generates operands                                   │
│  - Delegates reasoning to strategy                      │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│  CarryPatternStrategy (reusable)                        │
│  - Single implementation for ALL addition stages        │
│  - Consistent scratchpad format                         │
└─────────────────────────────────────────────────────────┘
```

**Key V2 types:**

```python
@dataclass(frozen=True)  # Immutable = no runtime mutation overhead
class OperandShape:
    a_digits: int  # e.g., 3 for ###
    b_digits: int  # e.g., 2 for ##

    def commuted(self) -> OperandShape:
        return OperandShape(self.b_digits, self.a_digits)

@dataclass(frozen=True)
class ShapeMatrix:
    shapes: Tuple[OperandShape, ...]
    is_commutative: bool = True  # Auto-generate both orderings
    weights: Optional[Tuple[float, ...]] = None
```

**V2 generator (entire class):**

```python
@GeneratorRegistry.register("addition_2_6", override=True)
class Addition26(BinaryOpGenerator):
    def __init__(self):
        super().__init__(
            config=ADDITION_2_6_CONFIG,  # All the "what"
            strategy=CarryPatternStrategy()  # All the "how"
        )

    def _compute(self, a, b) -> int:
        return a + b  # Only unique logic
```

### V2 Benefits

| Problem | V1 | V2 |
|---------|----|----|
| Reasoning drift | 20+ implementations | 1 strategy class |
| Shape coverage | Manual, incomplete | ShapeMatrix guarantees all shapes |
| Commutation | Forgotten | `is_commutative=True` automatic |
| Difficulty scaling | Per-generator | Per-config tier system |
| Lines of code per stage | 200-400 | 10-20 |

---

## Part 2: The Data Loading Architecture

### What We Started With

```
Training Step:
  1. Generator.generate() × batch_size    [CPU, sequential]
  2. Tokenize and pad                      [CPU]
  3. Transfer to GPU                       [blocking]
  4. Forward pass                          [GPU]
  5. Backward pass                         [GPU]
  6. Optimizer step                        [GPU]
  → Repeat
```

**The footgun:** Steps 1-3 happened *synchronously*. The GPU sat idle waiting for the CPU to prepare data. From profiling: **GPU was idle 60-80% of each step.**

The utilization graph looked "smooth" because the GPU was consistently doing a little work, waiting, doing a little work, waiting. It *appeared* healthy but was actually terrible.

### What We Moved To

```
┌────────────────────────────────────────────────────────────┐
│  Training Loop (GPU)                                       │
│  - Pulls from prefetch queue (instant)                    │
│  - Non-blocking transfer with pinned memory               │
└────────────────────────┬───────────────────────────────────┘
                         │ Batches ready instantly
┌────────────────────────▼───────────────────────────────────┐
│  AsyncCurriculumLoader                                      │
│  - 4 background threads preparing batches                  │
│  - Queue of 8 pre-loaded batches                          │
│  - pin_memory=True for DMA transfers                      │
└────────────────────────┬───────────────────────────────────┘
                         │ Async fetch
┌────────────────────────▼───────────────────────────────────┐
│  ShardManager                                               │
│  - 10K pre-tokenized problems per stage in RAM            │
│  - Dynamic padding (actual length, not max)               │
│  - Background regeneration when 80% consumed              │
└────────────────────────────────────────────────────────────┘
```

**Three-tier caching:**

1. **ShardManager:** Pre-generates 10,000 tokenized problems per stage. Stores in RAM. Background thread regenerates when depleted.

2. **CurriculumSampler:** Implements 70-30 mixing (70% current stage, 30% review). Batches requests by stage to minimize lock contention.

3. **AsyncCurriculumLoader:** Background threads continuously fill a queue. Training loop just pops from queue.

### The Surprising Result

**Before:** GPU utilization ~30-40%, looked "smooth"
**After:** GPU utilization ~91%, looks "spiky"

The spiky pattern confused us at first. But the spikes are *good* - they show the GPU doing intense bursts of compute, then brief dips during memory transfers. The old "smooth" line was actually the GPU constantly waiting.

**Throughput:** 60-100% faster (same model, same data, same hardware)

---

## FAT Analysis

### Features We Wanted
1. Generate diverse math problems on-the-fly
2. Curriculum learning with stage mixing
3. Consistent scratchpad format across stages
4. Scale to multi-digit operations

### Architecture That Seemed Sufficient
- Class inheritance for generators
- Synchronous data loading
- Per-generator reasoning methods

### Footguns That Emerged
1. Reasoning logic duplicated across 20+ classes
2. Shape coverage gaps (missing operand combinations)
3. GPU starved by CPU-bound generation
4. Lock contention in sampling

### Architecture That Actually Worked
- Config objects (frozen dataclasses) define *what*
- Strategy objects (stateless) define *how*
- Generator shells compose config + strategy
- Three-tier async caching eliminates CPU bottleneck

### Features This Enabled
1. **New stages in 10 lines** - just define config, reuse strategy
2. **Guaranteed coverage** - ShapeMatrix + commutation flags
3. **2x training speed** - async loading hides latency
4. **Consistent format** - single strategy implementation

---

## Key Takeaways for Agentic Development

### 1. "Looks Modular" ≠ "Is Modular"
The V1 class hierarchy *looked* like good OOP. But the reasoning logic was duplicated, not shared. True modularity means a change in one place propagates everywhere automatically.

### 2. Profile Before You Optimize (But Also: Trust Your Instincts)
We audited the code twice looking for CPU bottlenecks and didn't find them. The generation code *looked* fast (simple operations). But thousands of small allocations added up. The async loader was built on hypothesis, and the hypothesis was correct.

### 3. Frozen Dataclasses Are Your Friend
`@dataclass(frozen=True)` gives you:
- Zero mutation overhead at runtime
- Hashable (can be dict keys, set members)
- Thread-safe by construction
- Self-documenting immutability

### 4. Separate Config from Logic from Execution
The V2 pattern:
- **Config:** What to generate (StageConfig)
- **Logic:** How to reason (Strategy)
- **Execution:** The act of generating (Generator shell)

This separation makes each piece independently testable and replaceable.

### 5. Async Everything at Scale
If your GPU is expensive and your CPU is cheap, never let the GPU wait for the CPU. Prefetch queues, pinned memory, and background threads are worth the complexity.

---

## File Reference

| Component | Location |
|-----------|----------|
| V2 Config Types | `src/olympiad_data/generators/config/types.py` |
| V2 Stage Configs | `src/olympiad_data/generators/config/arithmetic_stages.py` |
| V2 Generator Base | `src/olympiad_data/generators/arithmetic/binary_op.py` |
| Reasoning Strategies | `src/olympiad_data/generators/reasoning/arithmetic.py` |
| Async Loader | `src/olympiad_data/datasets/async_loader.py` |
| Shard Manager | `src/olympiad_data/datasets/shard_manager.py` |
| Curriculum Sampler | `src/olympiad_data/datasets/curriculum_sampler.py` |

---

*This case study demonstrates that architecture decisions compound. A "good enough" initial design can become a bottleneck at scale. The investment in proper separation of concerns pays dividends in both velocity (new stages are trivial) and performance (2x throughput).*
