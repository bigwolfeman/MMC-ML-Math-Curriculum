#!/usr/bin/env python3
"""
Answer grading utilities for curriculum training.

This module provides functions for:

- Answer normalization (removing formatting, whitespace)
- Answer extraction from model output
- Correctness computation (exact match)
- Batch grading

The grading follows AIME conventions where appropriate:
- Integer answers 0-999
- Exact match required
- No partial credit
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Callable, List, Optional, Tuple, Union

from olympiad_data.core.record_format import last_boxed_content
from olympiad_data.core.text_norm import fold_dashes

if TYPE_CHECKING:
    from olympiad_data.core.types import Problem


__all__ = [
    "normalize_answer",
    "extract_answer",
    "compute_correctness",
    "grade_batch",
    "extract_boxed",
    "is_numeric_match",
    "extract_answer_from_tags",
    "extract_answer_from_boxed",
    "extract_answer_from_minimal_format",
    "compute_aime_accuracy",
]


_CONTAINER_CHARS = re.compile(r"[\[\](){}]")
# A digit-grouped number: 1-3 leading digits then one or more ",ddd" groups,
# not glued to further digits or commas.
_THOUSANDS = re.compile(r"(?<![\d,])\d{1,3}(?:,\d{3})+(?![\d,])")


def normalize_answer(answer: str) -> str:
    """
    Normalize an answer string for comparison.

    Performs the following normalizations:
    - Strip whitespace
    - Remove LaTeX formatting artifacts (\\, {, })
    - Normalize fractions (\\frac{1}{2} -> 1/2)
    - Remove thousands separators from numbers (never commas that separate
      the elements of a bracketed list, tuple or set)
    - Unify Unicode minus/dash variants onto ASCII '-'
    - Convert to lowercase

    Args:
        answer: Raw answer string

    Returns:
        Normalized answer string

    Example:
        >>> normalize_answer("  \\boxed{123}  ")
        '123'
        >>> normalize_answer("1,234,567")
        '1234567'
        >>> normalize_answer("\\frac{3}{4}")
        '3/4'
        >>> normalize_answer("−24") == normalize_answer("-24")
        True
    """
    if not answer:
        return ""

    # Strip whitespace
    answer = answer.strip()

    # Remove boxed wrapper if present: the content of the last balanced
    # \boxed{...} (nested braces counted, core/record_format.py). The old
    # `[^}]*` regex cut \boxed{\frac{1}{2}} at the first `}`.
    boxed = last_boxed_content(answer)
    if boxed is not None:
        answer = boxed

    # Decide before the braces go: inside a bracketed list, tuple or set a
    # comma separates elements and is never a thousands separator.
    is_container = bool(_CONTAINER_CHARS.search(answer))

    # Remove LaTeX backslashes and braces (but not content)
    answer = answer.replace("\\", "")
    answer = answer.replace("{", "")
    answer = answer.replace("}", "")

    # Normalize fractions: frac12 -> 1/2
    answer = re.sub(r'frac(\d+)(\d+)', r'\1/\2', answer)

    # Also handle frac with spaces: frac 1 2 -> 1/2
    answer = re.sub(r'frac\s*(\d+)\s*(\d+)', r'\1/\2', answer)

    # Fold thousands separators (1,234 -> 1234). This used to delete every
    # comma, which made [1,23,4] and [12,3,4] grade as equal, so a wrong
    # list or tuple answer scored as correct. Only a grouped number outside
    # a container is folded now; element separators keep their comma, with
    # the space after it removed so "1, 2" and "1,2" still agree.
    answer = re.sub(r",\s+", ",", answer)
    if not is_container:
        answer = _THOUSANDS.sub(lambda m: m.group(0).replace(",", ""), answer)

    # Unify minus glyphs. Traces render negatives with U+2212 (the notation
    # contract), while generator `answer` strings come from Python's str() and
    # carry ASCII '-'. 46 stages in bands 36-84 taught U+2212 and then graded
    # against ASCII, so a model emitting the glyph it was shown scored ZERO
    # despite being right. The certifier already folded these; this path did
    # not. See core.text_norm for the full account.
    answer = fold_dashes(answer)

    # Remove extra whitespace
    answer = " ".join(answer.split())

    # Lowercase for string comparison
    answer = answer.lower()

    return answer


def extract_boxed(text: str) -> Optional[str]:
    """
    Extract content from \\boxed{} notation.

    Args:
        text: Text potentially containing \\boxed{answer}

    Returns:
        Content of the LAST balanced \\boxed{...} (nested braces counted,
        escaped braces skipped), or None if there is none

    Example:
        >>> extract_boxed("The answer is \\boxed{42}")
        '42'
    """
    return last_boxed_content(text)


def extract_answer(generated_text: str, expect_numeric: bool = False) -> str:
    """
    Extract the answer from model-generated text.

    Extraction strategy:
    1. Look for \\boxed{} notation
    2. Look for text after "answer is" or "="
    3. If expect_numeric, extract last number
    4. Fall back to last word/token

    Args:
        generated_text: Raw model output text
        expect_numeric: If True, expect a numeric answer

    Returns:
        Extracted answer string

    Example:
        >>> extract_answer("Step 1: 5 + 3 = 8. The answer is \\boxed{8}.")
        '8'
        >>> extract_answer("5 + 3 = 8", expect_numeric=True)
        '8'
    """
    if not generated_text:
        return ""

    text = generated_text.strip()

    # Clean up special tokens that may be in generated text
    special_tokens = ['<|endoftext|>', '<|pad|>', '<|eos|>', '<|bos|>', '</s>', '<s>']
    for token in special_tokens:
        text = text.replace(token, '')
    text = text.strip()

    # Strategy 1: Look for \boxed{}
    boxed = extract_boxed(text)
    if boxed:
        return boxed.strip()

    # Strategy 2: Look for "answer is X" or "= X" patterns
    answer_patterns = [
        r'(?:the\s+)?answer\s+is\s*[:=]?\s*([^\n.]+)',
        r'(?:therefore|thus|hence|so)[,\s]+([^\n.]+)',
        r'=\s*([^\n=]+?)(?:\s*$|\s*\.)',
    ]

    for pattern in answer_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            candidate = match.group(1).strip()
            if candidate:
                return candidate

    # Strategy 3: If expecting numeric, extract last number
    if expect_numeric:
        numbers = re.findall(r'-?\d+(?:\.\d+)?', text)
        if numbers:
            return numbers[-1]

    # Strategy 4: Fall back to last non-empty line
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    if lines:
        return lines[-1]

    return text


def is_numeric_match(
    generated: str,
    gold: str,
    tolerance: float = 1e-9,
) -> bool:
    """
    Check if two answers match numerically.

    Handles:
    - Integer comparison
    - Float comparison with tolerance
    - Fraction conversion (1/2 = 0.5)

    Args:
        generated: Generated answer
        gold: Gold answer
        tolerance: Tolerance for float comparison

    Returns:
        True if numerically equivalent
    """
    try:
        # Try direct numeric conversion
        gen_num = _parse_number(generated)
        gold_num = _parse_number(gold)

        if gen_num is not None and gold_num is not None:
            return abs(gen_num - gold_num) < tolerance

    except (ValueError, ZeroDivisionError):
        pass

    return False


def _parse_number(s: str) -> Optional[float]:
    """
    Parse a string as a number, handling fractions.

    Args:
        s: String to parse

    Returns:
        Float value, or None if not parseable
    """
    s = s.strip()

    # Handle fractions (a/b)
    frac_match = re.match(r'^(-?\d+)\s*/\s*(-?\d+)$', s)
    if frac_match:
        num = int(frac_match.group(1))
        denom = int(frac_match.group(2))
        if denom == 0:
            return None
        return num / denom

    # Handle regular numbers
    try:
        return float(s)
    except ValueError:
        return None


def compute_correctness(
    generated: str,
    gold: str,
    use_numeric: bool = True,
) -> bool:
    """
    Compute whether a generated answer is correct.

    First normalizes both answers, then checks:
    1. Exact string match (after normalization)
    2. Numeric match (if use_numeric=True)

    Args:
        generated: Model's generated answer
        gold: Gold/expected answer
        use_numeric: Whether to try numeric comparison

    Returns:
        True if answers match

    Example:
        >>> compute_correctness("  42  ", "42")
        True
        >>> compute_correctness("1/2", "0.5", use_numeric=True)
        True
        >>> compute_correctness("forty-two", "42")
        False
    """
    # Normalize both
    gen_norm = normalize_answer(generated)
    gold_norm = normalize_answer(gold)

    # Exact string match
    if gen_norm == gold_norm:
        return True

    # Numeric match
    if use_numeric:
        if is_numeric_match(gen_norm, gold_norm):
            return True

    return False


def grade_single(
    generated: str,
    problem: "Problem",
    use_numeric: bool = True,
) -> Tuple[bool, str]:
    """
    Grade a single problem.

    Args:
        generated: Model's generated text
        problem: Problem instance with gold answer

    Returns:
        Tuple of (is_correct, extracted_answer)
    """
    # Determine if we expect numeric
    expect_numeric = problem.numeric_answer is not None

    # Extract answer from generated text
    extracted = extract_answer(generated, expect_numeric=expect_numeric)

    # Check against gold
    gold = problem.answer

    # Also check against numeric answer if available
    is_correct = compute_correctness(extracted, gold, use_numeric=use_numeric)

    if not is_correct and problem.numeric_answer is not None:
        # Try numeric comparison with numeric_answer
        extracted_num = _parse_number(normalize_answer(extracted))
        if extracted_num is not None:
            is_correct = abs(extracted_num - problem.numeric_answer) < 1e-9

    return is_correct, extracted


def grade_batch(
    generated_texts: List[str],
    problems: List["Problem"],
    use_numeric: bool = True,
) -> Tuple[List[bool], List[str]]:
    """
    Grade a batch of problems.

    Args:
        generated_texts: List of model-generated texts
        problems: List of Problem instances
        use_numeric: Whether to use numeric comparison

    Returns:
        Tuple of (correctness_list, extracted_answers_list)

    Raises:
        ValueError: If lengths don't match
    """
    if len(generated_texts) != len(problems):
        raise ValueError(
            f"Mismatched lengths: {len(generated_texts)} generated, "
            f"{len(problems)} problems"
        )

    correct_list = []
    extracted_list = []

    for gen_text, problem in zip(generated_texts, problems):
        is_correct, extracted = grade_single(gen_text, problem, use_numeric)
        correct_list.append(is_correct)
        extracted_list.append(extracted)

    return correct_list, extracted_list


def grade_aime(generated: str, gold: int) -> float:
    """
    Grade an answer using AIME conventions.

    AIME answers are integers 0-999 (inclusive).
    Exact match required, no partial credit.

    Args:
        generated: Generated text to grade
        gold: Gold answer (integer 0-999)

    Returns:
        1.0 if correct, 0.0 otherwise

    Example:
        >>> grade_aime("The answer is 42", 42)
        1.0
        >>> grade_aime("The answer is 43", 42)
        0.0
    """
    # Extract last integer from generation
    nums = re.findall(r'\d+', generated)
    if not nums:
        return 0.0  # No answer generated

    # Take the last number and mod 1000 (AIME range)
    predicted = int(nums[-1]) % 1000

    # Exact match required
    return 1.0 if predicted == gold else 0.0


def extract_answer_from_tags(text: str) -> Optional[str]:
    """
    Extract the answer from text enclosed in <|A|>...<|/A|> tags.

    This is the primary extraction method for olympiad_data formatted output.
    The tags mark the answer region explicitly, making extraction reliable.

    Args:
        text: Generated text potentially containing <|A|>...<|/A|> tags

    Returns:
        Content inside the answer tags, or None if not found

    Example:
        >>> extract_answer_from_tags("...<|A|>\\n42\\n<|/A|>")
        '42'
        >>> extract_answer_from_tags("...<|A|>85<|/A|>")
        '85'
        >>> extract_answer_from_tags("no tags here")
        None
    """
    # Match <|A|>...<|/A|> pattern (non-greedy)
    pattern = r'<\|A\|>\s*(.*?)\s*<\|/A\|>'
    match = re.search(pattern, text, re.DOTALL)

    if match:
        return match.group(1).strip()
    return None


def extract_answer_from_boxed(text: str, opener: str = "\\boxed{") -> Optional[str]:
    """The answer of a think_boxed record or generation: the content of the
    LAST balanced ``\\boxed{...}`` (character offsets, nested braces
    counted), or None when no wrapper closes. ``opener`` is the configured
    answer wrapper up to its ``{`` (``RecordFormat.answer_open``).

    Example:
        >>> extract_answer_from_boxed("<think>\\nx=1\\n</think>\\n\\boxed{\\frac{1}{2}}<|endoftext|>")
        '\\frac{1}{2}'
    """
    return last_boxed_content(text, opener)


def extract_answer_from_minimal_format(text: str) -> Optional[str]:
    """
    Extract the answer from minimal format text: 'QUESTION = ANSWER'.

    This handles the minimal format where problems are formatted as
    simple equations like "47 + 38 = 85".

    Args:
        text: Text in minimal format, e.g., "47 + 38 = 85"

    Returns:
        The answer part after the equals sign, or None if not found

    Example:
        >>> extract_answer_from_minimal_format("47 + 38 = 85")
        '85'
        >>> extract_answer_from_minimal_format("Evaluate $50 + 12$ = 62")
        '62'
        >>> extract_answer_from_minimal_format("no equals here")
        None
    """
    # Clean up special tokens first
    clean_text = text.strip()
    special_tokens = ['<|endoftext|>', '<|pad|>', '<|eos|>', '<|bos|>', '</s>', '<s>']
    for token in special_tokens:
        clean_text = clean_text.replace(token, '')
    clean_text = clean_text.strip()

    # Match pattern: anything followed by = and then a number (possibly with spaces)
    # Use the LAST equals sign to handle cases like "2 + 3 = 5"
    # where we want the answer after the final "="
    pattern = r'=\s*(-?\d+(?:\.\d+)?)\s*$'
    match = re.search(pattern, clean_text)

    if match:
        return match.group(1).strip()

    # Fallback: try to find any "= NUMBER" pattern (not just at end)
    pattern_anywhere = r'=\s*(-?\d+(?:\.\d+)?)'
    matches = re.findall(pattern_anywhere, clean_text)
    if matches:
        # Return the last number after an equals sign
        return matches[-1].strip()

    return None


def compute_magnitude_score(predicted: str, expected: str) -> float:
    """
    Compute magnitude-based score for how close predicted is to expected.

    Returns a score between 0.0 and 1.0 where:
    - 1.0 = exact match
    - 0.5 = 50% relative error
    - 0.0 = >= 100% relative error or non-numeric

    Uses symmetric relative error to handle both over/under predictions fairly.

    Args:
        predicted: Predicted answer string
        expected: Expected answer string

    Returns:
        Float score between 0.0 and 1.0
    """
    # First check exact match (handles non-numeric cases)
    pred_norm = normalize_answer(predicted)
    exp_norm = normalize_answer(expected)

    if pred_norm == exp_norm:
        return 1.0

    # Try numeric comparison
    try:
        pred_val = float(pred_norm.replace(",", ""))
        exp_val = float(exp_norm.replace(",", ""))

        # Handle zero expected value
        if exp_val == 0:
            return 1.0 if pred_val == 0 else 0.0

        # Symmetric relative error: |pred - exp| / max(|pred|, |exp|)
        # This treats over/under prediction symmetrically
        max_abs = max(abs(pred_val), abs(exp_val))
        if max_abs == 0:
            return 1.0

        relative_error = abs(pred_val - exp_val) / max_abs

        # Convert error to score: 0% error = 1.0, 100%+ error = 0.0
        score = max(0.0, 1.0 - relative_error)
        return score

    except (ValueError, TypeError):
        # Non-numeric comparison failed, return 0
        return 0.0


def compute_aime_accuracy(
    generated_texts: List[str],
    gold_answers: List[str],
    use_tags: bool = True,
    use_magnitude: bool = False,
    generation_hit_limit: Optional[List[bool]] = None,
    answer_extractor: Optional[Callable[[str], Optional[str]]] = None,
) -> dict:
    """
    Compute AIME-style accuracy for a batch of generated outputs.

    Only extracts answers from <|A|>...<|/A|> tags. Missing tags remain
    incorrect. When generation termination metadata is provided, true
    length-limit exhaustion is distinguished from malformed early termination.

    Args:
        generated_texts: List of model-generated texts
        gold_answers: List of expected answer strings
        use_tags: If True, extract from <|A|>...<|/A|> tags only.
                  If False, use general extraction (legacy).
        use_magnitude: If True, use magnitude-based scoring (how close)
                       instead of binary (right/wrong). Score is 0-1 based
                       on relative error.
        generation_hit_limit: Per-sample flag indicating generation exhausted
            its available token/context budget without EOS.
        answer_extractor: reads the answer span of a generation instead of
            the <|A|> tags (think_boxed format: ``extract_answer_from_boxed``);
            None keeps the tag path. A None result counts as a missing answer
            exactly as missing tags do.

    Returns:
        Dict containing:
        - accuracy: Float between 0.0 and 1.0 over all samples; missing answers
          count as wrong
        - num_correct: Number of exact matches (always computed)
        - num_total: Total number of samples
        - answerable: Number of generations that produced answer tags
        - num_truncated: Generations cut off before producing answer tags
        - num_malformed: Generations terminated without valid answer tags
        - extracted_answers: List of extracted answers for debugging
        - magnitude_scores: List of per-sample scores (only if use_magnitude=True)
    """
    if len(generated_texts) != len(gold_answers):
        raise ValueError(
            f"Mismatched lengths: {len(generated_texts)} generated, "
            f"{len(gold_answers)} gold answers"
        )
    if generation_hit_limit is not None and len(generation_hit_limit) != len(generated_texts):
        raise ValueError(
            "generation_hit_limit length must match generated_texts: "
            f"{len(generation_hit_limit)} != {len(generated_texts)}"
        )

    num_correct = 0
    num_answerable = 0
    num_truncated = 0
    num_malformed = 0
    extracted_answers = []
    missing_answer_reasons: List[Optional[str]] = []
    magnitude_scores = []
    total_magnitude_score = 0.0

    per_sample_correct = []  # Track per-sample correctness for stage-level accuracy

    for index, (gen_text, gold) in enumerate(zip(generated_texts, gold_answers)):
        extracted = None
        if answer_extractor is not None:
            extracted = answer_extractor(gen_text)
        elif use_tags:
            extracted = extract_answer_from_tags(gen_text)

        if extracted is None and not use_tags and answer_extractor is None:
            extracted = extract_answer(gen_text, expect_numeric=True)

        if extracted is None:
            # Do NOT fall back to scratchpad extraction; count as incorrect.
            hit_limit = (
                bool(generation_hit_limit[index])
                if generation_hit_limit is not None
                else False
            )
            if hit_limit:
                num_truncated += 1
                missing_answer_reasons.append("length_limit")
            else:
                num_malformed += 1
                missing_answer_reasons.append("malformed_answer_tags")
            extracted_answers.append(None)
            per_sample_correct.append(0.0)
            magnitude_scores.append(0.0)
            continue

        extracted_answers.append(extracted)
        missing_answer_reasons.append(None)
        num_answerable += 1

        is_correct = compute_correctness(extracted, gold, use_numeric=True)
        per_sample_correct.append(1.0 if is_correct else 0.0)
        if is_correct:
            num_correct += 1

        if use_magnitude:
            score = compute_magnitude_score(extracted, gold)
            magnitude_scores.append(score)
            total_magnitude_score += score
        else:
            magnitude_scores.append(1.0 if is_correct else 0.0)

    num_total = len(generated_texts)

    # Accuracy over all samples — truncated generations count as wrong.
    if use_magnitude:
        accuracy = total_magnitude_score / num_total if num_total > 0 else 0.0
    else:
        accuracy = num_correct / num_total if num_total > 0 else 0.0

    exact_accuracy = num_correct / num_total if num_total > 0 else 0.0

    result = {
        "accuracy": accuracy,
        "exact_accuracy": exact_accuracy,
        "num_correct": num_correct,
        "num_total": num_total,
        "answerable": num_answerable,
        "answerable_rate": num_answerable / num_total if num_total > 0 else 0.0,
        "num_truncated": num_truncated,
        "num_malformed": num_malformed,
        "missing_answer_reasons": missing_answer_reasons,
        "extracted_answers": extracted_answers,
        "per_sample_correct": per_sample_correct,
    }

    if use_magnitude:
        result["magnitude_scores"] = magnitude_scores
        result["binary_accuracy"] = exact_accuracy

    return result


def compute_batch_metrics(
    correct: List[bool],
    stages: List[int],
) -> dict:
    """
    Compute aggregate metrics for a graded batch.

    Args:
        correct: List of correctness booleans
        stages: List of stage numbers

    Returns:
        Dict with aggregate metrics
    """
    if not correct:
        return {
            "accuracy": 0.0,
            "total": 0,
            "correct": 0,
            "by_stage": {},
        }

    total = len(correct)
    num_correct = sum(correct)

    # Per-stage accuracy
    by_stage: dict = {}
    for is_correct, stage in zip(correct, stages):
        if stage not in by_stage:
            by_stage[stage] = {"correct": 0, "total": 0}
        by_stage[stage]["total"] += 1
        if is_correct:
            by_stage[stage]["correct"] += 1

    for stage in by_stage:
        by_stage[stage]["accuracy"] = (
            by_stage[stage]["correct"] / by_stage[stage]["total"]
        )

    return {
        "accuracy": num_correct / total,
        "total": total,
        "correct": num_correct,
        "by_stage": by_stage,
    }
