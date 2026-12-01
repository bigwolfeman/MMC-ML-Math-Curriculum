"""
Fixed dataset loader for overfitting experiments.

Loads a fixed set of problems and returns them in deterministic order,
enabling grokking/memorization studies.
"""

from pathlib import Path
from typing import List, Optional
from ..core.types import Problem, SpunProblem, ReasoningStep, Domain


# Fixed dataset of 20 two-digit addition problems for overfit-0 stage
OVERFIT_0_PROBLEMS = [
    ("$10 + 15$", "25", ["$10 + 15$", "$= 25$"]),
    ("$23 + 18$", "41", ["$23 + 18$", "$= 41$"]),
    ("$45 + 36$", "81", ["$45 + 36$", "$= 81$"]),
    ("$67 + 28$", "95", ["$67 + 28$", "$= 95$"]),
    ("$34 + 52$", "86", ["$34 + 52$", "$= 86$"]),
    ("$56 + 39$", "95", ["$56 + 39$", "$= 95$"]),
    ("$78 + 21$", "99", ["$78 + 21$", "$= 99$"]),
    ("$19 + 47$", "66", ["$19 + 47$", "$= 66$"]),
    ("$82 + 15$", "97", ["$82 + 15$", "$= 97$"]),
    ("$41 + 58$", "99", ["$41 + 58$", "$= 99$"]),
    ("$29 + 64$", "93", ["$29 + 64$", "$= 93$"]),
    ("$73 + 26$", "99", ["$73 + 26$", "$= 99$"]),
    ("$55 + 44$", "99", ["$55 + 44$", "$= 99$"]),
    ("$91 + 18$", "109", ["$91 + 18$", "$= 109$"]),
    ("$37 + 62$", "99", ["$37 + 62$", "$= 99$"]),
    ("$64 + 35$", "99", ["$64 + 35$", "$= 99$"]),
    ("$48 + 51$", "99", ["$48 + 51$", "$= 99$"]),
    ("$86 + 13$", "99", ["$86 + 13$", "$= 99$"]),
    ("$52 + 47$", "99", ["$52 + 47$", "$= 99$"]),
    ("$71 + 28$", "99", ["$71 + 28$", "$= 99$"]),
]

# Validation dataset for overfit-0 (20 NEW problems, no overlap with training)
OVERFIT_0_VAL_PROBLEMS = [
    ("$12 + 17$", "29", ["$12 + 17$", "$= 29$"]),
    ("$24 + 19$", "43", ["$24 + 19$", "$= 43$"]),
    ("$36 + 47$", "83", ["$36 + 47$", "$= 83$"]),
    ("$58 + 29$", "87", ["$58 + 29$", "$= 87$"]),
    ("$43 + 51$", "94", ["$43 + 51$", "$= 94$"]),
    ("$65 + 28$", "93", ["$65 + 28$", "$= 93$"]),
    ("$77 + 19$", "96", ["$77 + 19$", "$= 96$"]),
    ("$21 + 46$", "67", ["$21 + 46$", "$= 67$"]),
    ("$83 + 14$", "97", ["$83 + 14$", "$= 97$"]),
    ("$42 + 57$", "99", ["$42 + 57$", "$= 99$"]),
    ("$31 + 63$", "94", ["$31 + 63$", "$= 94$"]),
    ("$74 + 25$", "99", ["$74 + 25$", "$= 99$"]),
    ("$56 + 43$", "99", ["$56 + 43$", "$= 99$"]),
    ("$92 + 17$", "109", ["$92 + 17$", "$= 109$"]),
    ("$38 + 61$", "99", ["$38 + 61$", "$= 99$"]),
    ("$66 + 33$", "99", ["$66 + 33$", "$= 99$"]),
    ("$49 + 50$", "99", ["$49 + 50$", "$= 99$"]),
    ("$87 + 12$", "99", ["$87 + 12$", "$= 99$"]),
    ("$53 + 46$", "99", ["$53 + 46$", "$= 99$"]),
    ("$72 + 27$", "99", ["$72 + 27$", "$= 99$"]),
]

# Fixed dataset of 20 addition problems for overfit-2a stage
OVERFIT_2A_PROBLEMS = [
    ("$7 + 5$", "12", ["$7 + 5$", "$= 12$"]),
    ("$23 + 18$", "41", ["$23 + 18$", "$= (20 + 10) + (3 + 8)$", "$= 30 + 11$", "$= 41$"]),
    ("$45 + 36$", "81", ["$45 + 36$", "$= (40 + 30) + (5 + 6)$", "$= 70 + 11$", "$= 81$"]),
    ("$89 + 12$", "101", ["$89 + 12$", "$= (80 + 10) + (9 + 2)$", "$= 90 + 11$", "$= 101$"]),
    ("$34 + 67$", "101", ["$34 + 67$", "$= (30 + 60) + (4 + 7)$", "$= 90 + 11$", "$= 101$"]),
    ("$56 + 78$", "134", ["$56 + 78$", "$= (50 + 70) + (6 + 8)$", "$= 120 + 14$", "$= 134$"]),
    ("$92 + 48$", "140", ["$92 + 48$", "$= (90 + 40) + (2 + 8)$", "$= 130 + 10$", "$= 140$"]),
    ("$15 + 29$", "44", ["$15 + 29$", "$= (10 + 20) + (5 + 9)$", "$= 30 + 14$", "$= 44$"]),
    ("$73 + 54$", "127", ["$73 + 54$", "$= (70 + 50) + (3 + 4)$", "$= 120 + 7$", "$= 127$"]),
    ("$88 + 25$", "113", ["$88 + 25$", "$= (80 + 20) + (8 + 5)$", "$= 100 + 13$", "$= 113$"]),
    ("$41 + 62$", "103", ["$41 + 62$", "$= (40 + 60) + (1 + 2)$", "$= 100 + 3$", "$= 103$"]),
    ("$19 + 37$", "56", ["$19 + 37$", "$= (10 + 30) + (9 + 7)$", "$= 40 + 16$", "$= 56$"]),
    ("$65 + 43$", "108", ["$65 + 43$", "$= (60 + 40) + (5 + 3)$", "$= 100 + 8$", "$= 108$"]),
    ("$28 + 91$", "119", ["$28 + 91$", "$= (20 + 90) + (8 + 1)$", "$= 110 + 9$", "$= 119$"]),
    ("$77 + 16$", "93", ["$77 + 16$", "$= (70 + 10) + (7 + 6)$", "$= 80 + 13$", "$= 93$"]),
    ("$52 + 39$", "91", ["$52 + 39$", "$= (50 + 30) + (2 + 9)$", "$= 80 + 11$", "$= 91$"]),
    ("$84 + 57$", "141", ["$84 + 57$", "$= (80 + 50) + (4 + 7)$", "$= 130 + 11$", "$= 141$"]),
    ("$31 + 68$", "99", ["$31 + 68$", "$= (30 + 60) + (1 + 8)$", "$= 90 + 9$", "$= 99$"]),
    ("$96 + 14$", "110", ["$96 + 14$", "$= (90 + 10) + (6 + 4)$", "$= 100 + 10$", "$= 110$"]),
    ("$49 + 82$", "131", ["$49 + 82$", "$= (40 + 80) + (9 + 2)$", "$= 120 + 11$", "$= 131$"]),
]

# Validation set for stage 2a - uses pipe-digit format matching training
# Format: question in $a + b$, answer, steps in pipe notation with carry
STAGE_2A_VAL_PROBLEMS = [
    # No carry problems (C:0|0)
    ("$13 + 24$", "37", ["$1|3 + 2|4$", "C:0|0", "$= 3|7$"]),
    ("$21 + 35$", "56", ["$2|1 + 3|5$", "C:0|0", "$= 5|6$"]),
    ("$42 + 31$", "73", ["$4|2 + 3|1$", "C:0|0", "$= 7|3$"]),
    ("$54 + 23$", "77", ["$5|4 + 2|3$", "C:0|0", "$= 7|7$"]),
    ("$11 + 62$", "73", ["$1|1 + 6|2$", "C:0|0", "$= 7|3$"]),
    # Carry problems (C:1|0)
    ("$17 + 25$", "42", ["$1|7 + 2|5$", "C:1|0", "$= 4|2$"]),
    ("$28 + 34$", "62", ["$2|8 + 3|4$", "C:1|0", "$= 6|2$"]),
    ("$39 + 42$", "81", ["$3|9 + 4|2$", "C:1|0", "$= 8|1$"]),
    ("$46 + 37$", "83", ["$4|6 + 3|7$", "C:1|0", "$= 8|3$"]),
    ("$58 + 24$", "82", ["$5|8 + 2|4$", "C:1|0", "$= 8|2$"]),
    ("$19 + 53$", "72", ["$1|9 + 5|3$", "C:1|0", "$= 7|2$"]),
    ("$67 + 28$", "95", ["$6|7 + 2|8$", "C:1|0", "$= 9|5$"]),
    ("$34 + 49$", "83", ["$3|4 + 4|9$", "C:1|0", "$= 8|3$"]),
    ("$45 + 38$", "83", ["$4|5 + 3|8$", "C:1|0", "$= 8|3$"]),
    ("$56 + 27$", "83", ["$5|6 + 2|7$", "C:1|0", "$= 8|3$"]),
    ("$29 + 63$", "92", ["$2|9 + 6|3$", "C:1|0", "$= 9|2$"]),
    ("$38 + 54$", "92", ["$3|8 + 5|4$", "C:1|0", "$= 9|2$"]),
    ("$47 + 45$", "92", ["$4|7 + 4|5$", "C:1|0", "$= 9|2$"]),
    ("$18 + 73$", "91", ["$1|8 + 7|3$", "C:1|0", "$= 9|1$"]),
    ("$59 + 34$", "93", ["$5|9 + 3|4$", "C:1|0", "$= 9|3$"]),
]

# Fixed dataset of 20 mixed operation problems for overfit-2 stage
# Covers all stage 2 operations: addition, subtraction, multiplication, division, modulo
OVERFIT_2_PROBLEMS = [
    # Addition (4 problems from 2a)
    ("$7 + 5$", "12", ["$7 + 5$", "$= 12$"]),
    ("$23 + 18$", "41", ["$23 + 18$", "$= (20 + 10) + (3 + 8)$", "$= 30 + 11$", "$= 41$"]),
    ("$45 + 36$", "81", ["$45 + 36$", "$= (40 + 30) + (5 + 6)$", "$= 70 + 11$", "$= 81$"]),
    ("$88 + 25$", "113", ["$88 + 25$", "$= (80 + 20) + (8 + 5)$", "$= 100 + 13$", "$= 113$"]),

    # Subtraction (4 problems from 2b)
    ("$12 - 7$", "5", ["$12 - 7$", "$= 5$"]),
    ("$45 - 23$", "22", ["$45 - 23$", "$= (45 - 20) - 3$", "$= 25 - 3$", "$= 22$"]),
    ("$81 - 36$", "45", ["$81 - 36$", "$= (81 - 30) - 6$", "$= 51 - 6$", "$= 45$"]),
    ("$92 - 48$", "44", ["$92 - 48$", "$= (92 - 40) - 8$", "$= 52 - 8$", "$= 44$"]),

    # Multiplication (4 problems from 2c)
    ("$3 \\times 4$", "12", ["$3 \\times 4$", "$= 12$"]),
    ("$7 \\times 8$", "56", ["$7 \\times 8$", "$= 56$"]),
    ("$12 \\times 6$", "72", ["$12 \\times 6$", "$= 72$"]),
    ("$15 \\times 4$", "60", ["$15 \\times 4$", "$= 60$"]),

    # Division (4 problems from 2d)
    ("$12 \\div 3$", "4", ["$12 \\div 3$", "$= 4$"]),
    ("$45 \\div 5$", "9", ["$45 \\div 5$", "$= 9$"]),
    ("$72 \\div 8$", "9", ["$72 \\div 8$", "$= 9$"]),
    ("$84 \\div 7$", "12", ["$84 \\div 7$", "$= 12$"]),

    # Modulo (4 problems from 2e)
    ("$17 \\bmod 5$", "2", ["$17 \\bmod 5$", "$= 2$"]),
    ("$23 \\bmod 7$", "2", ["$23 \\bmod 7$", "$= 2$"]),
    ("$45 \\bmod 8$", "5", ["$45 \\bmod 8$", "$= 5$"]),
    ("$91 \\bmod 9$", "1", ["$91 \\bmod 9$", "$= 1$"]),
]


class FixedDataset:
    """
    Cycles through a fixed set of problems deterministically.

    Used for overfitting experiments where you want to train on the exact
    same problems in the exact same order every time.
    """

    def __init__(self, problems_data: List[tuple]):
        """
        Initialize with problem data.

        Args:
            problems_data: List of (question, answer, steps) tuples
        """
        self.problems: List[SpunProblem] = []
        self.current_idx = 0
        self._build_problems(problems_data)

    def _build_problems(self, problems_data: List[tuple]):
        """Convert tuples to SpunProblem objects."""
        for i, (question, answer, steps) in enumerate(problems_data):
            # Convert steps to ReasoningStep objects
            reasoning_steps = tuple(
                ReasoningStep(content=step) for step in steps
            )

            # Create original Problem first (SpunProblem delegates to this)
            original = Problem(
                question_template=f"Calculate {question}?",  # No slots to spin
                steps=reasoning_steps,
                answer=answer,
                stage=2,  # Parent stage
                domain=Domain.ARITHMETIC,
                problem_type="overfit_addition",
                difficulty=0.5,
                spin_slots={},  # No spinning needed
                numeric_answer=float(answer),
            )

            # Create SpunProblem (question already resolved, no spinning)
            spun_problem = SpunProblem(
                question=f"Calculate {question}?",
                steps=reasoning_steps,
                answer=answer,
                original=original,
            )
            self.problems.append(spun_problem)

    def get_next(self) -> SpunProblem:
        """
        Get next problem in deterministic order.

        Cycles back to start when reaching the end.

        Returns:
            Next problem in the sequence
        """
        problem = self.problems[self.current_idx]
        self.current_idx = (self.current_idx + 1) % len(self.problems)
        return problem

    def get_batch(self, batch_size: int) -> List[SpunProblem]:
        """
        Get a batch of problems in order.

        Args:
            batch_size: Number of problems to return

        Returns:
            List of problems (may wrap around to start)
        """
        batch = []
        for _ in range(batch_size):
            batch.append(self.get_next())
        return batch

    def reset(self):
        """Reset to beginning of dataset."""
        self.current_idx = 0

    def __len__(self):
        """Number of problems in dataset."""
        return len(self.problems)


# Global cache of loaded datasets
_DATASET_CACHE = {}


def get_fixed_dataset(stage_id: str) -> Optional[FixedDataset]:
    """
    Get fixed dataset for a stage, if one exists.

    Args:
        stage_id: Stage identifier (e.g., "overfit-2a", "overfit-2")

    Returns:
        FixedDataset if available for this stage, None otherwise
    """
    if stage_id in _DATASET_CACHE:
        return _DATASET_CACHE[stage_id]

    # Check for overfit-0 stage
    if stage_id == "overfit-0":
        dataset = FixedDataset(OVERFIT_0_PROBLEMS)
        _DATASET_CACHE[stage_id] = dataset
        return dataset

    # Check for overfit-0 validation set
    if stage_id == "overfit-0-val":
        dataset = FixedDataset(OVERFIT_0_VAL_PROBLEMS)
        _DATASET_CACHE[stage_id] = dataset
        return dataset

    # Check for overfit-2a stage
    if stage_id == "overfit-2a":
        dataset = FixedDataset(OVERFIT_2A_PROBLEMS)
        _DATASET_CACHE[stage_id] = dataset
        return dataset

    # Check for overfit-2 stage (mixed operations)
    if stage_id == "overfit-2":
        dataset = FixedDataset(OVERFIT_2_PROBLEMS)
        _DATASET_CACHE[stage_id] = dataset
        return dataset

    # Check for stage 2a validation set (for generalization testing)
    if stage_id == "2a-val":
        dataset = FixedDataset(STAGE_2A_VAL_PROBLEMS)
        _DATASET_CACHE[stage_id] = dataset
        return dataset

    return None


def extract_addition_pairs(dataset: FixedDataset) -> set:
    """
    Extract (a, b) pairs from addition problems for exclusion.

    Parses problems like "$12 + 17$" to extract operands (12, 17).
    Used to exclude validation problems from training generator.

    Args:
        dataset: FixedDataset containing addition problems

    Returns:
        Set of (a, b) tuples to exclude from generation
    """
    import re

    exclusions = set()
    for problem in dataset.problems:
        # Parse question like "Calculate $12 + 17$?"
        # Extract the mathematical expression from question
        question = problem.question

        # Look for pattern like "$12 + 17$" or similar
        # Match: $NUMBER + NUMBER$
        match = re.search(r'\$(\d+)\s*\+\s*(\d+)\$', question)
        if match:
            a = int(match.group(1))
            b = int(match.group(2))
            exclusions.add((a, b))

    return exclusions
