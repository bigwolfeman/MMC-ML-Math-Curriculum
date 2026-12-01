"""
Formatting generators for Stage 1 of the curriculum.

Stage 1: Pure format learning (no math operations)

These generators teach the model the output format structure before
introducing any mathematical operations. The goal is to establish:
- Scratch pad token usage: <S>step1|step2</S>
- Answer format: <A>digits|formatted</A>
- Pipe-separated digit representation
- Comma formatting for large numbers

All generators produce problems where the "computation" is simply
formatting a given number, allowing the model to learn the output
structure without any mathematical reasoning burden.
"""

from olympiad_data.generators.formatting.format_only import (
    FormatOnlyGenerator,
)

__all__ = [
    "FormatOnlyGenerator",
]
