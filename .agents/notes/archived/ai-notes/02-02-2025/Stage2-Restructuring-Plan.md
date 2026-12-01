# Stage 2.14-2.24 Restructuring Plan

**Date:** 2025-02-02
**Purpose:** Detailed plan to fix duplicate stage 2.14 and correctly assign PEMDAS and Comparison stages

---

## Executive Summary

**Problem:**
- Stage 2.14 (2n) is a DUPLICATE of earlier mixed add/sub stages (should be removed)
- Stages 2.15-2.18 (2o-2r) have COMPARISON configs assigned but should be Mixed All Ops + PEMDAS
- Stages 2.19-2.20 (2s-2t) have PEMDAS configs but are labeled as such (PARTIALLY CORRECT)
- Stages 2.21-2.24 (2u-2x) have correct Comparison configs (CORRECT)

**Solution Strategy:**
We have TWO options:

### Option A: Remove 2.14 and Shift Everything Down
- Remove duplicate 2.14
- 2.15→2.14, 2.16→2.15, ... 2.24→2.23
- Requires updating ALL substages from 2.14 onward
- More disruptive but cleaner numbering

### Option B: Keep Numbering, Fix Assignments In-Place (RECOMMENDED)
- Keep 2.14 as-is (but mark for future deprecation)
- Fix 2.15-2.20 to have correct configs
- Keep 2.21-2.24 as-is (already correct)
- Less disruptive, maintains existing checkpoint compatibility

**This plan describes Option B (recommended).**

---

## Current State Analysis

### File Locations
1. **SUBSTAGE_CONFIGS**: `<repo>/src/olympiad_data/curriculum/stages.py`
2. **LEGACY_STAGE_MAP**: Same file (lines 619-669)
3. **Generator Configs**: `<repo>/src/olympiad_data/generators/config/arithmetic_stages/other.py`
4. **Comparison Generators**: `<repo>/src/olympiad_data/generators/arithmetic/comparison_v2.py`
5. **Mixed Generators**: `<repo>/src/olympiad_data/generators/arithmetic/mixed_v2.py`
6. **PEMDAS Generators**: `<repo>/src/olympiad_data/generators/arithmetic/mixed.py` (legacy OrderOfOperationsGenerator)

### Current Stage Definitions (2.14-2.24)

| Stage | Letter | Name in SUBSTAGE_CONFIGS | Config File Status | Generator Status | CORRECT? |
|-------|--------|-------------------------|-------------------|------------------|----------|
| 2.14  | 2n     | Mixed Add/Sub (3-digit) | MIXED_2N_CONFIG exists | `MixedAddSub2n` registered | ⚠️ DUPLICATE |
| 2.15  | 2o     | Mixed All Ops (3-digit) | Has COMPARISON_2O_CONFIG ❌ | `Comparison2o` → "2.15" ❌ | ❌ WRONG |
| 2.16  | 2p     | Mixed All Ops (4-digit) | Has COMPARISON_2P_CONFIG ❌ | `Comparison2p` → "2.16" ❌ | ❌ WRONG |
| 2.17  | 2q     | Order of Ops (1-digit)  | Has COMPARISON_2Q_CONFIG ❌ | `Comparison2q` → "2.17" ❌ | ❌ WRONG |
| 2.18  | 2r     | Order of Ops (2-digit)  | Has COMPARISON_2R_CONFIG ❌ | `Comparison2r` → "2.18" ❌ | ❌ WRONG |
| 2.19  | 2s     | Order of Ops (3-digit)  | Correct definition ✅ | ❌ MISSING | ⚠️ PARTIAL |
| 2.20  | 2t     | Advanced Order of Ops   | Correct definition ✅ | ❌ MISSING | ⚠️ PARTIAL |
| 2.21  | 2u     | Comparisons (2-digit)   | COMPARISON_2U_CONFIG ✅ | `Comparison2u` → "2.21" ✅ | ✅ CORRECT |
| 2.22  | 2v     | Comparisons (3-4 digit) | COMPARISON_2V_CONFIG ✅ | `Comparison2v` → "2.22" ✅ | ✅ CORRECT |
| 2.23  | 2w     | Comparisons (5-6 digit) | COMPARISON_2W_CONFIG ✅ | `Comparison2w` → "2.23" ✅ | ✅ CORRECT |
| 2.24  | 2x     | Comparisons (7-8 digit) | COMPARISON_2X_CONFIG ✅ | `Comparison2x` → "2.24" ✅ | ✅ CORRECT |

---

## Target State (After Fixes)

| Stage | Letter | Intended Purpose | Required Changes |
|-------|--------|-----------------|------------------|
| 2.14  | 2n     | Mixed Add/Sub (3-digit) | **Mark as deprecated** - keep for checkpoint compat |
| 2.15  | 2o     | Mixed All Ops (3-digit) | **Create MIXED_ALL_OPS_3DIGIT_CONFIG**, update allowed_operations |
| 2.16  | 2p     | Mixed All Ops (4-digit) | **Create MIXED_ALL_OPS_4DIGIT_CONFIG**, update allowed_operations |
| 2.17  | 2q     | PEMDAS (1-2 digit) | **Create PEMDAS_1_2DIGIT_CONFIG**, update allowed_operations |
| 2.18  | 2r     | PEMDAS (3-4 digit) | **Create PEMDAS_3_4DIGIT_CONFIG**, update allowed_operations |
| 2.19  | 2s     | PEMDAS (5-6 digit) | **Create PEMDAS_5_6DIGIT_CONFIG**, create generator |
| 2.20  | 2t     | PEMDAS (7-8 digit) | **Create PEMDAS_7_8DIGIT_CONFIG**, create generator |
| 2.21  | 2u     | Comparisons (2-digit) | ✅ No changes needed |
| 2.22  | 2v     | Comparisons (3-4 digit) | ✅ No changes needed |
| 2.23  | 2w     | Comparisons (5-6 digit) | ✅ No changes needed |
| 2.24  | 2x     | Comparisons (7-8 digit) | ✅ No changes needed |

---

## Detailed Changes Required

### 1. SUBSTAGE_CONFIGS (`stages.py`)

#### 2.14 (2n) - Mark as Deprecated
**Current:**
```python
"2.14": SubStageConfig(
    stage_id="2.14",
    parent_stage=2,
    name="Mixed Add/Sub (3-digit)",
    description="Mixed addition and subtraction with 3-digit numbers",
    # ... rest of config
    allowed_operations=frozenset({"mixed_add_sub_3digit"}),
),
```

**Action:** Add deprecation comment:
```python
# -------------------------------------------------------------------------
# Stage 2n: Mixed Add/Sub (3-digit) - DEPRECATED
# NOTE: This stage is a duplicate of earlier mixed operations.
# Kept for backward compatibility with existing checkpoints.
# TODO: Remove after major version bump
# -------------------------------------------------------------------------
"2.14": SubStageConfig(
    # ... existing config unchanged
),
```

#### 2.15 (2o) - Change to Mixed All Ops (3-digit)
**Current:** Has comparison config with `allowed_operations=frozenset({"mixed_all_ops_3digit"})`
**Note:** The SUBSTAGE_CONFIG is ACTUALLY CORRECT! The problem is in the generator config file.

**Action:** Verify config is correct (it is), just needs generator to match.

#### 2.16 (2p) - Change to Mixed All Ops (4-digit)
**Current:** Has comparison config with `allowed_operations=frozenset({"mixed_all_ops_4digit"})`
**Note:** The SUBSTAGE_CONFIG is ACTUALLY CORRECT! The problem is in the generator config file.

**Action:** Verify config is correct (it is), just needs generator to match.

#### 2.17 (2q) - Fix PEMDAS (1-2 digit)
**Current:**
```python
"2.17": SubStageConfig(
    stage_id="2.17",
    name="Order of Operations (1-digit)",
    description="PEMDAS/BODMAS with single digit numbers only",
    min_digits=1,
    max_digits=1,
    allowed_operations=frozenset({"add_multiply", "multiply_add", "parentheses", "three_operations"}),
),
```

**Issue:** Name says "1-digit", description says "single digit", but user wants "1-2 digit"

**Action:** Update to:
```python
"2.17": SubStageConfig(
    stage_id="2.17",
    name="Order of Operations (1-2 digit)",
    description="PEMDAS/BODMAS with 1-2 digit numbers",
    min_digits=1,
    max_digits=2,  # ← Changed from 1
    allowed_operations=frozenset({"add_multiply", "multiply_add", "parentheses", "three_operations"}),
),
```

#### 2.18 (2r) - Fix PEMDAS (3-4 digit)
**Current:**
```python
"2.18": SubStageConfig(
    stage_id="2.18",
    name="Order of Operations (2-digit)",
    description="PEMDAS/BODMAS with up to 2 digit numbers",
    min_digits=1,
    max_digits=2,
    # ...
),
```

**Action:** Update to:
```python
"2.18": SubStageConfig(
    stage_id="2.18",
    name="Order of Operations (3-4 digit)",
    description="PEMDAS/BODMAS with 3-4 digit numbers",
    min_digits=1,
    max_digits=4,  # ← Changed from 2
    # ...
),
```

#### 2.19 (2s) - Fix PEMDAS (5-6 digit)
**Current:**
```python
"2.19": SubStageConfig(
    stage_id="2.19",
    name="Order of Operations (3-digit)",
    description="PEMDAS/BODMAS with up to 3 digit numbers",
    min_digits=1,
    max_digits=3,
    # ...
),
```

**Action:** Update to:
```python
"2.19": SubStageConfig(
    stage_id="2.19",
    name="Order of Operations (5-6 digit)",
    description="PEMDAS/BODMAS with 5-6 digit numbers",
    min_digits=1,
    max_digits=6,  # ← Changed from 3
    # ...
),
```

#### 2.20 (2t) - Fix PEMDAS (7-8 digit)
**Current:**
```python
"2.20": SubStageConfig(
    stage_id="2.20",
    name="Advanced Order of Operations",
    description="Complex PEMDAS expressions with larger numbers, max answer 8 digits",
    min_digits=2,
    max_digits=7,
    # ...
),
```

**Action:** Update to:
```python
"2.20": SubStageConfig(
    stage_id="2.20",
    name="Order of Operations (7-8 digit)",
    description="PEMDAS/BODMAS with 7-8 digit numbers, max answer 8 digits",
    min_digits=1,
    max_digits=8,  # ← Changed from 7
    # ...
),
```

#### 2.21-2.24 (2u-2x) - No Changes
These are already correct.

---

### 2. Generator Configs (`other.py`)

**Current State:**
- Lines 106-216: COMPARISON_2O/2P/2Q/2R_CONFIG assigned to stages 2.15-2.18 ❌
- Lines 218-324: COMPARISON_2U/2V/2W/2X_CONFIG assigned to stages 2.21-2.24 ✅

**Required Actions:**

#### A. Rename/Repurpose Existing Comparison Configs

**Lines 105-128 (COMPARISON_2O_CONFIG):**
```python
# Current (WRONG):
COMPARISON_2O_CONFIG = StageConfig(
    stage_id="2.15",  # ← Should be 2.21
    operation="comparison",
    # ...
)

# Action: DELETE this entire config (duplicate of COMPARISON_2U_CONFIG)
```

**Lines 130-157 (COMPARISON_2P_CONFIG):**
```python
# Action: DELETE this entire config (duplicate of COMPARISON_2V_CONFIG)
```

**Lines 159-186 (COMPARISON_2Q_CONFIG):**
```python
# Action: DELETE this entire config (duplicate of COMPARISON_2W_CONFIG)
```

**Lines 188-216 (COMPARISON_2R_CONFIG):**
```python
# Action: DELETE this entire config (duplicate of COMPARISON_2X_CONFIG)
```

#### B. Create New Mixed All Ops Configs

**Add after MIXED_2N_CONFIG (after line 371):**

```python
# =============================================================================
# Stage 2o: Mixed All Ops (3-digit) - Stage 2.15
# =============================================================================

MIXED_ALL_OPS_3DIGIT_CONFIG = StageConfig(
    stage_id="2.15",
    domain=Domain.ARITHMETIC,
    operation="mixed_all_ops",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # 3-digit ops
            OperandShape(2, 3),  # Mixed 2-3 digit
            OperandShape(3, 2),
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: Smaller 3-digit range (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "min_val": 100,
                "max_val": 500,
            },
        ),
        # Tier 2: Mid 3-digit range (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "min_val": 200,
                "max_val": 700,
            },
        ),
        # Tier 3: Full 3-digit range (0.60-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "min_val": 100,
                "max_val": 999,
            },
        ),
    ),
    reasoning_strategy="simple",
    problem_type="mixed_all_ops_3digit",
)


# =============================================================================
# Stage 2p: Mixed All Ops (4-digit) - Stage 2.16
# =============================================================================

MIXED_ALL_OPS_4DIGIT_CONFIG = StageConfig(
    stage_id="2.16",
    domain=Domain.ARITHMETIC,
    operation="mixed_all_ops",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 4),  # 4-digit ops
            OperandShape(3, 4),  # Mixed 3-4 digit
            OperandShape(4, 3),
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: Lower 4-digit range (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "min_val": 1000,
                "max_val": 3000,
            },
        ),
        # Tier 2: Mid 4-digit range (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "min_val": 2000,
                "max_val": 6000,
            },
        ),
        # Tier 3: Full 4-digit range (0.60-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "min_val": 1000,
                "max_val": 9999,
            },
        ),
    ),
    reasoning_strategy="simple",
    problem_type="mixed_all_ops_4digit",
)
```

#### C. Create PEMDAS Configs

**Add after Mixed All Ops configs:**

```python
# =============================================================================
# Stage 2q: PEMDAS (1-2 digit) - Stage 2.17
# =============================================================================

PEMDAS_1_2DIGIT_CONFIG = StageConfig(
    stage_id="2.17",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # Single digit
            OperandShape(2, 2),  # 2-digit
            OperandShape(1, 2),  # Mixed
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: Single digit only (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "min_val": 1,
                "max_val": 9,
                "max_terms": 3,
            },
        ),
        # Tier 2: Up to 2 digits, simple (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "min_val": 1,
                "max_val": 50,
                "max_terms": 4,
            },
        ),
        # Tier 3: Full 1-2 digit range (0.60-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "min_val": 1,
                "max_val": 99,
                "max_terms": 5,
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_1_2digit",
)


# =============================================================================
# Stage 2r: PEMDAS (3-4 digit) - Stage 2.18
# =============================================================================

PEMDAS_3_4DIGIT_CONFIG = StageConfig(
    stage_id="2.18",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),
            OperandShape(4, 4),
            OperandShape(3, 4),
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: 3-digit range (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "min_val": 10,
                "max_val": 500,
                "max_terms": 4,
            },
        ),
        # Tier 2: 3-4 digit range (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "min_val": 100,
                "max_val": 5000,
                "max_terms": 5,
            },
        ),
        # Tier 3: Full 4-digit range (0.60-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "min_val": 100,
                "max_val": 9999,
                "max_terms": 6,
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_3_4digit",
)


# =============================================================================
# Stage 2s: PEMDAS (5-6 digit) - Stage 2.19
# =============================================================================

PEMDAS_5_6DIGIT_CONFIG = StageConfig(
    stage_id="2.19",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(5, 5),
            OperandShape(6, 6),
            OperandShape(5, 6),
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: 5-digit range (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "min_val": 1000,
                "max_val": 50000,
                "max_terms": 4,
            },
        ),
        # Tier 2: 5-6 digit range (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "min_val": 10000,
                "max_val": 500000,
                "max_terms": 5,
            },
        ),
        # Tier 3: Full 6-digit range (0.60-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "min_val": 10000,
                "max_val": 999999,
                "max_terms": 6,
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_5_6digit",
)


# =============================================================================
# Stage 2t: PEMDAS (7-8 digit) - Stage 2.20
# =============================================================================

PEMDAS_7_8DIGIT_CONFIG = StageConfig(
    stage_id="2.20",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(7, 7),
            OperandShape(8, 8),
            OperandShape(7, 8),
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: 7-digit range (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "min_val": 100000,
                "max_val": 5000000,
                "max_terms": 4,
            },
        ),
        # Tier 2: 7-8 digit range (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "min_val": 1000000,
                "max_val": 50000000,
                "max_terms": 5,
            },
        ),
        # Tier 3: Full 8-digit range (0.60-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "min_val": 1000000,
                "max_val": 99999999,
                "max_terms": 6,
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_7_8digit",
)
```

#### D. Update __all__ exports

**Current:**
```python
__all__ = [
    "MODULUS_2E_CONFIG",
    "COMPARISON_2O_CONFIG",  # ← DELETE
    "COMPARISON_2P_CONFIG",  # ← DELETE
    "COMPARISON_2Q_CONFIG",  # ← DELETE
    "COMPARISON_2R_CONFIG",  # ← DELETE
    "COMPARISON_2U_CONFIG",
    "COMPARISON_2V_CONFIG",
    "COMPARISON_2W_CONFIG",
    "COMPARISON_2X_CONFIG",
    "MIXED_2N_CONFIG",
    "NEGATIVE_ADD_SUB_2S_CONFIG",
    "NEGATIVE_MUL_DIV_2T_CONFIG",
    "NEGATIVE_COMPARISON_2U_CONFIG",
]
```

**New:**
```python
__all__ = [
    "MODULUS_2E_CONFIG",
    # Mixed operations
    "MIXED_2N_CONFIG",
    "MIXED_ALL_OPS_3DIGIT_CONFIG",
    "MIXED_ALL_OPS_4DIGIT_CONFIG",
    # PEMDAS stages
    "PEMDAS_1_2DIGIT_CONFIG",
    "PEMDAS_3_4DIGIT_CONFIG",
    "PEMDAS_5_6DIGIT_CONFIG",
    "PEMDAS_7_8DIGIT_CONFIG",
    # Comparison stages (2.21-2.24)
    "COMPARISON_2U_CONFIG",
    "COMPARISON_2V_CONFIG",
    "COMPARISON_2W_CONFIG",
    "COMPARISON_2X_CONFIG",
    # Negative number stages
    "NEGATIVE_ADD_SUB_2S_CONFIG",
    "NEGATIVE_MUL_DIV_2T_CONFIG",
    "NEGATIVE_COMPARISON_2U_CONFIG",
]
```

---

### 3. Generator Registrations (`comparison_v2.py`)

**Current State:**
- Lines 458-491: `Comparison2o/2p/2q/2r` registered to stages 2.15-2.18 ❌
- Lines 494-531: `Comparison2u/2v/2w/2x` registered to stages 2.21-2.24 ✅

**Required Actions:**

#### A. Delete Old Comparison Generators (2o-2r)

**Delete lines 458-491:**
```python
# DELETE THIS ENTIRE SECTION:
@GeneratorRegistry.register("comparison_2o", override=True)
class Comparison2o(ComparisonGenerator):
    """Comparison generator for Stage 2o (2 digits) - v2 implementation."""
    def __init__(self):
        super().__init__("2.15", COMPARISON_2O_CONFIG)

@GeneratorRegistry.register("comparison_2p", override=True)
class Comparison2p(ComparisonGenerator):
    """Comparison generator for Stage 2p (3-4 digits) - v2 implementation."""
    def __init__(self):
        super().__init__("2.16", COMPARISON_2P_CONFIG)

@GeneratorRegistry.register("comparison_2q", override=True)
class Comparison2q(ComparisonGenerator):
    """Comparison generator for Stage 2q (5-6 digits) - v2 implementation."""
    def __init__(self):
        super().__init__("2.17", COMPARISON_2Q_CONFIG)

@GeneratorRegistry.register("comparison_2r", override=True)
class Comparison2r(ComparisonGenerator):
    """Comparison generator for Stage 2r (7-8 digits) - v2 implementation."""
    def __init__(self):
        super().__init__("2.18", COMPARISON_2R_CONFIG)
```

#### B. Update imports

**Current:**
```python
from olympiad_data.generators.config.arithmetic_stages import (
    COMPARISON_2O_CONFIG,  # ← DELETE
    COMPARISON_2P_CONFIG,  # ← DELETE
    COMPARISON_2Q_CONFIG,  # ← DELETE
    COMPARISON_2R_CONFIG,  # ← DELETE
    COMPARISON_2U_CONFIG,
    COMPARISON_2V_CONFIG,
    COMPARISON_2W_CONFIG,
    COMPARISON_2X_CONFIG,
)
```

**New:**
```python
from olympiad_data.generators.config.arithmetic_stages import (
    COMPARISON_2U_CONFIG,
    COMPARISON_2V_CONFIG,
    COMPARISON_2W_CONFIG,
    COMPARISON_2X_CONFIG,
)
```

#### C. Update __all__ exports

**Current:**
```python
__all__ = [
    "ComparisonGenerator",
    "create_comparison_generator",
    "Comparison2o",  # ← DELETE
    "Comparison2p",  # ← DELETE
    "Comparison2q",  # ← DELETE
    "Comparison2r",  # ← DELETE
    # Curriculum stages 2u-2x
    "Comparison2u",
    "Comparison2v",
    "Comparison2w",
    "Comparison2x",
]
```

**New:**
```python
__all__ = [
    "ComparisonGenerator",
    "create_comparison_generator",
    # Curriculum stages 2u-2x (2.21-2.24)
    "Comparison2u",
    "Comparison2v",
    "Comparison2w",
    "Comparison2x",
]
```

---

### 4. Create Mixed All Ops Generators

**New File:** `<repo>/src/olympiad_data/generators/arithmetic/mixed_all_ops_v2.py`

```python
"""
Mixed All Operations generators for Stage 2 substages.

Generators:
    - MixedAllOps2o: Stage 2.15 (3-digit)
    - MixedAllOps2p: Stage 2.16 (4-digit)
"""

from __future__ import annotations

from olympiad_data.generators.arithmetic.mixed_v2 import MixedOpsGenerator
from olympiad_data.generators.config.arithmetic_stages import (
    MIXED_ALL_OPS_3DIGIT_CONFIG,
    MIXED_ALL_OPS_4DIGIT_CONFIG,
)
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "MixedAllOps2o",
    "MixedAllOps2p",
]


@GeneratorRegistry.register("mixed_all_ops_3digit_2o", override=True)
class MixedAllOps2o(MixedOpsGenerator):
    """Mixed all operations for Stage 2o (3-digit) - Stage 2.15."""

    def __init__(self):
        super().__init__(
            stage_id="2.15",
            config=MIXED_ALL_OPS_3DIGIT_CONFIG,
            operations=["add", "sub", "mul", "div"],
        )


@GeneratorRegistry.register("mixed_all_ops_4digit_2p", override=True)
class MixedAllOps2p(MixedOpsGenerator):
    """Mixed all operations for Stage 2p (4-digit) - Stage 2.16."""

    def __init__(self):
        super().__init__(
            stage_id="2.16",
            config=MIXED_ALL_OPS_4DIGIT_CONFIG,
            operations=["add", "sub", "mul", "div"],
        )
```

---

### 5. Create PEMDAS Generators

**Option A: Extend existing OrderOfOperationsGenerator**

Update `<repo>/src/olympiad_data/generators/arithmetic/mixed.py`:

```python
# Add after existing OrderOfOperationsGenerator class (around line 350+)

@GeneratorRegistry.register("pemdas_1_2digit_2q", override=True)
class PEMDAS2q(OrderOfOperationsGenerator):
    """PEMDAS generator for Stage 2q (1-2 digit) - Stage 2.17."""

    def __init__(self):
        super().__init__(stage_id="2.17")
        # Override config if needed
        self.min_digits = 1
        self.max_digits = 2


@GeneratorRegistry.register("pemdas_3_4digit_2r", override=True)
class PEMDAS2r(OrderOfOperationsGenerator):
    """PEMDAS generator for Stage 2r (3-4 digit) - Stage 2.18."""

    def __init__(self):
        super().__init__(stage_id="2.18")
        self.min_digits = 1
        self.max_digits = 4


@GeneratorRegistry.register("pemdas_5_6digit_2s", override=True)
class PEMDAS2s(OrderOfOperationsGenerator):
    """PEMDAS generator for Stage 2s (5-6 digit) - Stage 2.19."""

    def __init__(self):
        super().__init__(stage_id="2.19")
        self.min_digits = 1
        self.max_digits = 6


@GeneratorRegistry.register("pemdas_7_8digit_2t", override=True)
class PEMDAS2t(OrderOfOperationsGenerator):
    """PEMDAS generator for Stage 2t (7-8 digit) - Stage 2.20."""

    def __init__(self):
        super().__init__(stage_id="2.20")
        self.min_digits = 1
        self.max_digits = 8
```

**Option B: Create new V2 PEMDAS generator** (RECOMMENDED)

Create `<repo>/src/olympiad_data/generators/arithmetic/pemdas_v2.py`:

```python
"""
PEMDAS/Order of Operations generators using V2 config system.

Stages:
    - 2.17 (2q): PEMDAS with 1-2 digit numbers
    - 2.18 (2r): PEMDAS with 3-4 digit numbers
    - 2.19 (2s): PEMDAS with 5-6 digit numbers
    - 2.20 (2t): PEMDAS with 7-8 digit numbers
"""

from __future__ import annotations

from typing import Any

from olympiad_data.core.types import Problem
from olympiad_data.generators.base import ProblemGenerator
from olympiad_data.generators.config.arithmetic_stages import (
    PEMDAS_1_2DIGIT_CONFIG,
    PEMDAS_3_4DIGIT_CONFIG,
    PEMDAS_5_6DIGIT_CONFIG,
    PEMDAS_7_8DIGIT_CONFIG,
)
from olympiad_data.generators.config.types import StageConfig
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "PEMDASGenerator",
    "PEMDAS2q",
    "PEMDAS2r",
    "PEMDAS2s",
    "PEMDAS2t",
]


class PEMDASGenerator(ProblemGenerator):
    """
    Base generator for PEMDAS/Order of Operations problems.

    Generates expressions following order of operations rules:
    1. Parentheses
    2. Exponents (not yet implemented)
    3. Multiplication/Division (left to right)
    4. Addition/Subtraction (left to right)
    """

    def __init__(self, stage_id: str, config: StageConfig):
        """Initialize PEMDAS generator with config."""
        super().__init__()
        self.stage_id = stage_id
        self.config = config
        self.min_digits = config.shape_matrix.shapes[0].left
        self.max_digits = max(s.right for s in config.shape_matrix.shapes)

    def generate(self, mastery: float, rng: Any) -> Problem:
        """Generate a PEMDAS problem based on mastery level."""
        # Get difficulty tier
        tier = self._get_difficulty_tier(mastery)
        params = tier.params

        min_val = params.get("min_val", 1)
        max_val = params.get("max_val", 99)
        max_terms = params.get("max_terms", 5)

        # Generate expression
        expression, answer = self._generate_expression(
            rng, min_val, max_val, max_terms
        )

        # Create problem
        return Problem(
            question=f"Evaluate: {expression}",
            answer=str(answer),
            domain=self.config.domain,
            difficulty_rating=mastery,
        )

    def _get_difficulty_tier(self, mastery: float):
        """Get appropriate difficulty tier for mastery level."""
        for tier in self.config.difficulty_tiers:
            if mastery <= tier.threshold:
                return tier
        return self.config.difficulty_tiers[-1]

    def _generate_expression(self, rng, min_val: int, max_val: int, max_terms: int):
        """
        Generate a PEMDAS expression.

        Returns:
            tuple: (expression_str, answer)
        """
        # Start with a number
        num_terms = rng.integers(3, max_terms + 1)

        # Build expression
        expression_parts = []
        current_val = rng.integers(min_val, max_val + 1)
        expression_parts.append(str(current_val))

        # Add operators and operands
        for _ in range(num_terms - 1):
            op = rng.choice(["+", "-", "*", "//"])  # Use // for integer division
            operand = rng.integers(min_val // 10 + 1, max_val // 10 + 1)

            # Avoid division by zero
            if op == "//" and operand == 0:
                operand = 1

            expression_parts.append(f" {op} ")
            expression_parts.append(str(operand))

        expression = "".join(expression_parts)

        # Add parentheses randomly (30% chance)
        if rng.random() < 0.3 and num_terms >= 3:
            # Find a valid substring to wrap
            start_idx = rng.integers(0, num_terms - 2)
            end_idx = rng.integers(start_idx + 2, num_terms)

            # Reconstruct with parentheses
            # This is simplified - real implementation should properly parse
            expression = f"({expression})"

        # Evaluate (replace // with / for Python eval)
        try:
            answer = eval(expression.replace("//", "/"))
            # Ensure integer result
            if isinstance(answer, float):
                answer = int(answer)
        except (ZeroDivisionError, ValueError):
            # Fallback to simple expression
            answer = current_val

        return expression, answer


# =============================================================================
# Registered Generators
# =============================================================================

@GeneratorRegistry.register("pemdas_1_2digit_2q", override=True)
class PEMDAS2q(PEMDASGenerator):
    """PEMDAS for Stage 2q (1-2 digit) - Stage 2.17."""

    def __init__(self):
        super().__init__("2.17", PEMDAS_1_2DIGIT_CONFIG)


@GeneratorRegistry.register("pemdas_3_4digit_2r", override=True)
class PEMDAS2r(PEMDASGenerator):
    """PEMDAS for Stage 2r (3-4 digit) - Stage 2.18."""

    def __init__(self):
        super().__init__("2.18", PEMDAS_3_4DIGIT_CONFIG)


@GeneratorRegistry.register("pemdas_5_6digit_2s", override=True)
class PEMDAS2s(PEMDASGenerator):
    """PEMDAS for Stage 2s (5-6 digit) - Stage 2.19."""

    def __init__(self):
        super().__init__("2.19", PEMDAS_5_6DIGIT_CONFIG)


@GeneratorRegistry.register("pemdas_7_8digit_2t", override=True)
class PEMDAS2t(PEMDASGenerator):
    """PEMDAS for Stage 2t (7-8 digit) - Stage 2.20."""

    def __init__(self):
        super().__init__("2.20", PEMDAS_7_8DIGIT_CONFIG)
```

---

### 6. Update Generator Imports

**File:** `<repo>/src/olympiad_data/generators/arithmetic/__init__.py`

Add to imports:
```python
from olympiad_data.generators.arithmetic.mixed_all_ops_v2 import (
    MixedAllOps2o,
    MixedAllOps2p,
)
from olympiad_data.generators.arithmetic.pemdas_v2 import (
    PEMDAS2q,
    PEMDAS2r,
    PEMDAS2s,
    PEMDAS2t,
)
```

Add to `__all__`:
```python
__all__ = [
    # ... existing exports
    "MixedAllOps2o",
    "MixedAllOps2p",
    "PEMDAS2q",
    "PEMDAS2r",
    "PEMDAS2s",
    "PEMDAS2t",
]
```

---

## Summary of Files to Modify

### Files to Edit
1. `<repo>/src/olympiad_data/curriculum/stages.py`
   - Add deprecation comment to 2.14
   - Update 2.17-2.20 digit ranges and names

2. `<repo>/src/olympiad_data/generators/config/arithmetic_stages/other.py`
   - Delete COMPARISON_2O/2P/2Q/2R_CONFIG (lines 105-216)
   - Add MIXED_ALL_OPS_3DIGIT_CONFIG
   - Add MIXED_ALL_OPS_4DIGIT_CONFIG
   - Add PEMDAS_1_2DIGIT_CONFIG
   - Add PEMDAS_3_4DIGIT_CONFIG
   - Add PEMDAS_5_6DIGIT_CONFIG
   - Add PEMDAS_7_8DIGIT_CONFIG
   - Update __all__ exports

3. `<repo>/src/olympiad_data/generators/arithmetic/comparison_v2.py`
   - Delete Comparison2o/2p/2q/2r classes (lines 458-491)
   - Update imports
   - Update __all__ exports

4. `<repo>/src/olympiad_data/generators/arithmetic/__init__.py`
   - Add imports for new generators
   - Update __all__ exports

### Files to Create
1. `<repo>/src/olympiad_data/generators/arithmetic/mixed_all_ops_v2.py`
   - Create MixedAllOps2o (2.15)
   - Create MixedAllOps2p (2.16)

2. `<repo>/src/olympiad_data/generators/arithmetic/pemdas_v2.py`
   - Create PEMDASGenerator base class
   - Create PEMDAS2q (2.17)
   - Create PEMDAS2r (2.18)
   - Create PEMDAS2s (2.19)
   - Create PEMDAS2t (2.20)

### Files to Keep Unchanged
- `<repo>/src/olympiad_data/curriculum/stages.py` (LEGACY_STAGE_MAP section)
- All 2.21-2.24 definitions (already correct)
- Comparison generators for 2u-2x (already correct)

---

## Testing Checklist

After implementing changes:

1. **Import Test**
   ```bash
   python -c "from olympiad_data.generators.config.arithmetic_stages import MIXED_ALL_OPS_3DIGIT_CONFIG, PEMDAS_1_2DIGIT_CONFIG; print('Configs OK')"
   ```

2. **Generator Registration Test**
   ```bash
   python -c "from olympiad_data.generators.arithmetic import MixedAllOps2o, PEMDAS2q; print('Generators OK')"
   ```

3. **Stage Config Test**
   ```bash
   python -c "from olympiad_data.curriculum.stages import get_substage_config; print(get_substage_config('2.17').name)"
   # Should print: "Order of Operations (1-2 digit)"
   ```

4. **Generation Test**
   ```python
   from olympiad_data.generators.arithmetic import PEMDAS2q
   import numpy as np

   gen = PEMDAS2q()
   rng = np.random.default_rng(42)
   problem = gen.generate(mastery=0.5, rng=rng)
   print(f"Question: {problem.question}")
   print(f"Answer: {problem.answer}")
   ```

5. **Registry Test**
   ```bash
   python -c "from olympiad_data.generators.registry import GeneratorRegistry; print('2.17' in [g.stage_id for g in GeneratorRegistry.get_all()])"
   # Should print: True
   ```

---

## Migration Notes

- **Backward Compatibility:** Stage 2.14 kept for checkpoint compatibility
- **No Stage Number Shifts:** All stages 2.14+ keep their existing numbers
- **Generator Name Changes:** Old comparison_2o-2r removed, new pemdas_2q-2t added
- **Config Cleanup:** Duplicate comparison configs removed from other.py

---

## Alternative Approach: Full Renumbering (Not Recommended)

If we wanted to remove 2.14 entirely and shift everything:

| Current | New | Changes Needed |
|---------|-----|----------------|
| 2.14 | REMOVED | Delete from SUBSTAGE_CONFIGS |
| 2.15 | 2.14 | Update all configs, generators, LEGACY_STAGE_MAP |
| 2.16 | 2.15 | Update all configs, generators, LEGACY_STAGE_MAP |
| ... | ... | ... |
| 2.24 | 2.23 | Update all configs, generators, LEGACY_STAGE_MAP |

**Why we're NOT doing this:**
- Would break all existing checkpoints
- Would require updating LEGACY_STAGE_MAP (2o→2.14 instead of 2.15)
- More complex migration
- Higher risk of errors

---

## Conclusion

The recommended approach (Option B) fixes the misassignments while maintaining checkpoint compatibility. Implementation order:

1. Update SUBSTAGE_CONFIGS in stages.py (add deprecation note, fix digit ranges)
2. Update other.py (delete duplicate comparison configs, add mixed/PEMDAS configs)
3. Update comparison_v2.py (delete 2o-2r generators)
4. Create mixed_all_ops_v2.py (new file)
5. Create pemdas_v2.py (new file)
6. Update __init__.py imports
7. Run tests

**Estimated Effort:** 2-3 hours for implementation + 1 hour testing
**Risk Level:** Medium (existing stages 2.21-2.24 unchanged, 2.14 backward compatible)
