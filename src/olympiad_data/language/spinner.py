"""
Word Spinner Engine for NLP robustness.

Provides the WordSpinner class for replacing {{SLOT}} markers in templates
with randomly selected phrase variants, while tracking usage to ensure
diversity across generated problems.

Thread Safety:
    WordSpinner is thread-safe. All usage tracking is protected by a lock,
    allowing safe concurrent spinning from multiple threads.

Example:
    >>> from olympiad_data.language import WordSpinner
    >>> from olympiad_data.language.banks import PHRASE_BANKS
    >>>
    >>> spinner = WordSpinner(PHRASE_BANKS)
    >>> text = spinner.spin("{{COMPUTE_QUERY}} $3 + 5$?")
    >>> print(text)  # "Calculate $3 + 5$?" or similar
"""

from __future__ import annotations

import random
import re
import threading
from collections import defaultdict
from dataclasses import dataclass, field
from typing import (
    TYPE_CHECKING,
    Any,
    Callable,
    Dict,
    List,
    Optional,
    Set,
    Tuple,
    Union,
)

if TYPE_CHECKING:
    # Forward references for types that may not exist yet
    from olympiad_data.core.types import Problem, SpunProblem, ReasoningStep

__all__ = [
    "WordSpinner",
    "SpinnerStats",
    "SpinResult",
]

# Pattern for matching {{SLOT_NAME}} markers
SLOT_PATTERN = re.compile(r"\{\{(\w+)\}\}")

# Characters that end a sentence (or an equivalent clause boundary, e.g. a
# label colon). A slot landing immediately after one of these -- or at the
# very start of the template -- is sentence-initial and must be capitalized.
# Anything else (most commonly a comma) is mid-clause and must be lowercased.
_SENTENCE_END_CHARS = ".!?:"


def _position_aware_variant(variant: str, preceding_text: str) -> str:
    """Force a spliced phrase's leading letter-case to match where it lands.

    The phrase banks in ``language/banks/queries.py`` are not written with
    knowledge of where a generator will splice them -- the same
    ``{{FIND_QUERY}}`` marker is used both to open a sentence
    ("{{FIND_QUERY}} the area...") and mid-clause after a comma
    ("If $x=5$, {{FIND_QUERY}} the area..."). A bank stored in one fixed case
    can only be correct at one of those positions.

    This is the single choke point every ``{{SLOT}}`` substitution passes
    through (both :meth:`WordSpinner.spin_detailed` and
    :meth:`WordSpinner.spin_problem_deterministic`), so it settles the case
    at render time from the *actual* rendered position rather than trusting
    the bank's stored casing or the call site to get it right. A bank author
    cannot reintroduce this bug by adding a differently-cased entry: whatever
    case they write is overridden here to match the splice point.

    Args:
        variant: The chosen phrase, as stored in the bank.
        preceding_text: The already-rendered text immediately before this
            splice point (i.e. the real output prefix, not just the static
            template prefix -- earlier slots in the same template may have
            already been substituted).

    Returns:
        ``variant`` with its first letter capitalized (sentence-initial) or
        lowercased (mid-clause). Non-alphabetic or empty variants are
        returned unchanged (e.g. ``COMPARE_QUERY``'s ``""`` no-prefix option).
    """
    if not variant or not variant[0].isalpha():
        return variant
    stripped = preceding_text.rstrip()
    sentence_initial = stripped == "" or stripped[-1] in _SENTENCE_END_CHARS
    desired_first = variant[0].upper() if sentence_initial else variant[0].lower()
    if desired_first == variant[0]:
        return variant
    return desired_first + variant[1:]


@dataclass(frozen=True)
class SpinResult:
    """
    Result of a spin operation.

    Attributes:
        text: The spun text with all slots replaced.
        replacements: Mapping of slot names to chosen variants.
        slots_found: Set of slot names found in the template.
        missing_slots: Set of slot names not found in any bank.
    """
    text: str
    replacements: Dict[str, str] = field(default_factory=dict)
    slots_found: Set[str] = field(default_factory=set)
    missing_slots: Set[str] = field(default_factory=set)


@dataclass
class SpinnerStats:
    """
    Statistics about spinner usage.

    Attributes:
        total_spins: Total number of spin operations performed.
        slot_usage: Nested dict of slot -> variant -> usage count.
        slot_totals: Total times each slot was requested.
        missing_slot_count: Number of times a missing slot was encountered.
        diversity_scores: Computed diversity score per slot (0-1, higher = more diverse).
    """
    total_spins: int = 0
    slot_usage: Dict[str, Dict[str, int]] = field(default_factory=dict)
    slot_totals: Dict[str, int] = field(default_factory=dict)
    missing_slot_count: int = 0
    diversity_scores: Dict[str, float] = field(default_factory=dict)

    def copy(self) -> "SpinnerStats":
        """Create a deep copy of the stats."""
        return SpinnerStats(
            total_spins=self.total_spins,
            slot_usage={
                slot: dict(variants)
                for slot, variants in self.slot_usage.items()
            },
            slot_totals=dict(self.slot_totals),
            missing_slot_count=self.missing_slot_count,
            diversity_scores=dict(self.diversity_scores),
        )


class WordSpinner:
    """
    Engine for word spinning with diversity tracking.

    The spinner replaces {{SLOT}} markers in template strings with randomly
    selected phrase variants from configurable phrase banks. It tracks
    usage of each variant to favor less-used options, ensuring diverse
    output across many generations.

    Diversity Algorithm:
        Variants are selected using weighted random choice, where weights
        are inversely proportional to usage count. Specifically:
            weight = 1 / (usage_count + 1)
        This naturally biases selection toward less-used variants while
        still allowing all variants to be selected.

    Thread Safety:
        All public methods are thread-safe. Usage tracking is protected
        by a lock, allowing concurrent spinning from multiple threads.

    Args:
        phrase_banks: Dictionary mapping slot names to lists of variants.
        seed: Optional random seed for reproducibility.
        strict: If True, raise KeyError for missing slots. Default False.

    Example:
        >>> banks = {"QUERY": ["What is", "Calculate", "Find"]}
        >>> spinner = WordSpinner(banks)
        >>> spinner.spin("{{QUERY}} 2 + 2?")
        'Calculate 2 + 2?'
    """

    def __init__(
        self,
        phrase_banks: Dict[str, List[str]],
        seed: Optional[int] = None,
        strict: bool = False,
    ):
        self._banks: Dict[str, List[str]] = dict(phrase_banks)
        self._strict = strict
        self._lock = threading.RLock()

        # Usage tracking: slot -> variant -> count
        self._usage: Dict[str, Dict[str, int]] = defaultdict(
            lambda: defaultdict(int)
        )

        # Statistics
        self._total_spins: int = 0
        self._slot_totals: Dict[str, int] = defaultdict(int)
        self._missing_count: int = 0

        # Random state (thread-local for safety)
        self._rng = random.Random(seed)
        self._seed = seed

    @property
    def banks(self) -> Dict[str, List[str]]:
        """Get the phrase banks (read-only copy)."""
        return dict(self._banks)

    @property
    def slot_names(self) -> Set[str]:
        """Get all available slot names."""
        return set(self._banks.keys())

    def add_bank(self, name: str, variants: List[str]) -> None:
        """
        Add or replace a phrase bank.

        Args:
            name: Slot name for the bank.
            variants: List of phrase variants.
        """
        with self._lock:
            self._banks[name] = list(variants)

    def remove_bank(self, name: str) -> bool:
        """
        Remove a phrase bank.

        Args:
            name: Slot name to remove.

        Returns:
            True if removed, False if not found.
        """
        with self._lock:
            if name in self._banks:
                del self._banks[name]
                return True
            return False

    def spin(self, template: str) -> str:
        """
        Spin all {{SLOT}} markers in a template string.

        Replaces each {{SLOT}} marker with a randomly selected variant
        from the corresponding phrase bank, biased toward less-used
        variants for diversity.

        Args:
            template: String containing {{SLOT}} markers to replace.

        Returns:
            The template with all known slots replaced.

        Raises:
            KeyError: If strict mode and a slot is not found in banks.

        Example:
            >>> spinner.spin("{{COMPUTE_QUERY}} $7 + 5$?")
            'Calculate $7 + 5$?'
        """
        result = self.spin_detailed(template)
        return result.text

    def spin_detailed(self, template: str) -> SpinResult:
        """
        Spin template and return detailed result.

        Like spin(), but returns a SpinResult with additional metadata
        about what was replaced and any missing slots.

        Args:
            template: String containing {{SLOT}} markers to replace.

        Returns:
            SpinResult with text, replacements, and slot info.

        Raises:
            KeyError: If strict mode and a slot is not found in banks.
        """
        replacements: Dict[str, str] = {}
        slots_found: Set[str] = set()
        missing_slots: Set[str] = set()

        # Build the output incrementally (rather than via SLOT_PATTERN.sub)
        # so _position_aware_variant can see the actual rendered prefix --
        # including any earlier slot in this same template that was just
        # substituted -- instead of the static, pre-substitution template
        # text (which would still contain literal "{{OTHER_SLOT}}" markers).
        out_parts: List[str] = []
        last_end = 0
        for match in SLOT_PATTERN.finditer(template):
            out_parts.append(template[last_end:match.start()])
            last_end = match.end()
            slot_name = match.group(1)
            slots_found.add(slot_name)

            with self._lock:
                if slot_name not in self._banks:
                    missing_slots.add(slot_name)
                    self._missing_count += 1
                    if self._strict:
                        raise KeyError(f"Unknown slot: {slot_name}")
                    # Leave unrecognized slots as-is
                    out_parts.append(match.group(0))
                    continue

                variant = self._choose_variant(slot_name)

            rendered_so_far = "".join(out_parts)
            variant = _position_aware_variant(variant, rendered_so_far)
            replacements[slot_name] = variant
            out_parts.append(variant)

        out_parts.append(template[last_end:])
        result_text = "".join(out_parts)

        with self._lock:
            self._total_spins += 1

        return SpinResult(
            text=result_text,
            replacements=replacements,
            slots_found=slots_found,
            missing_slots=missing_slots,
        )

    def spin_problem(self, problem: Any) -> Any:
        """
        Spin an entire Problem object.

        Applies word spinning to the problem's question template and
        any spin_slots configuration. Creates a new SpunProblem with
        the spun question text.

        Args:
            problem: A Problem object with question_template and steps.

        Returns:
            A SpunProblem with the spun question and original steps.

        Note:
            This method uses duck typing to avoid hard dependencies on
            the core.types module. It expects the problem to have:
            - question_template: str
            - steps: tuple of ReasoningStep
            - answer: str

            It returns an object with:
            - question: str (spun)
            - steps: tuple (preserved)
            - answer: str (preserved)
            - original: the input problem
        """
        # Spin the question template
        spun_question = self.spin(problem.question_template)

        # Also spin any steps that contain slots
        spun_steps = []
        for step in problem.steps:
            spun_content = self.spin(step.content)
            # Create new step with spun content
            # Use duck typing to preserve other attributes
            if hasattr(step, "_replace"):
                # Named tuple or dataclass with _replace
                spun_step = step._replace(content=spun_content)
            elif hasattr(step, "__class__") and hasattr(step.__class__, "__dataclass_fields__"):
                # Dataclass - create new instance
                from dataclasses import replace
                spun_step = replace(step, content=spun_content)
            else:
                # Fall back to duck typing
                spun_step = type(step)(
                    content=spun_content,
                    operation=getattr(step, "operation", None),
                    justification=getattr(step, "justification", None),
                )
            spun_steps.append(spun_step)

        # Create SpunProblem - use duck typing
        try:
            from olympiad_data.core.types import SpunProblem
            return SpunProblem(
                question=spun_question,
                steps=tuple(spun_steps),
                answer=problem.answer,
                original=problem,
            )
        except ImportError:
            # Fallback: return a simple dict-like object
            from dataclasses import make_dataclass
            SpunProblemFallback = make_dataclass(
                "SpunProblem",
                [
                    ("question", str),
                    ("steps", tuple),
                    ("answer", str),
                    ("original", Any),
                ],
                frozen=True,
            )
            return SpunProblemFallback(
                question=spun_question,
                steps=tuple(spun_steps),
                answer=problem.answer,
                original=problem,
            )

    def spin_problem_deterministic(self, problem: Any, *, seed: int) -> Any:
        """Spin a problem as a pure function of its content and sample seed.

        Shard regeneration and process resume cannot depend on the mutable
        diversity counters of every shard generated earlier in the run. This
        path samples each slot uniformly from a local RNG and does not mutate
        global spinner state.
        """
        rng = random.Random(int(seed))

        def spin_text(template: str) -> str:
            # Incremental build (see spin_detailed for why): position-aware
            # casing must see the real rendered prefix, not the raw template.
            out_parts: List[str] = []
            last_end = 0
            for match in SLOT_PATTERN.finditer(template):
                out_parts.append(template[last_end:match.start()])
                last_end = match.end()
                slot_name = match.group(1)
                variants = self._banks.get(slot_name)
                if variants is None:
                    if self._strict:
                        raise KeyError(f"Unknown slot: {slot_name}")
                    out_parts.append(match.group(0))
                    continue
                variant = rng.choice(variants) if variants else ""
                rendered_so_far = "".join(out_parts)
                out_parts.append(_position_aware_variant(variant, rendered_so_far))
            out_parts.append(template[last_end:])
            return "".join(out_parts)

        spun_question = spin_text(problem.question_template)
        spun_steps = []
        for step in problem.steps:
            spun_content = spin_text(step.content)
            if hasattr(step, "_replace"):
                spun_step = step._replace(content=spun_content)
            elif hasattr(step, "__class__") and hasattr(step.__class__, "__dataclass_fields__"):
                from dataclasses import replace
                spun_step = replace(step, content=spun_content)
            else:
                spun_step = type(step)(
                    content=spun_content,
                    operation=getattr(step, "operation", None),
                    justification=getattr(step, "justification", None),
                )
            spun_steps.append(spun_step)

        from olympiad_data.core.types import SpunProblem
        return SpunProblem(
            question=spun_question,
            steps=tuple(spun_steps),
            answer=problem.answer,
            original=problem,
        )

    def _choose_variant(self, slot: str) -> str:
        """
        Choose a variant with diversity bias (favor least-used).

        Uses weighted random selection where weights are inversely
        proportional to usage count:
            weight = 1 / (usage_count + 1)

        Must be called with self._lock held.

        Args:
            slot: The slot name to choose a variant for.

        Returns:
            The chosen variant string.
        """
        variants = self._banks[slot]
        if not variants:
            return ""

        if len(variants) == 1:
            # Only one option
            variant = variants[0]
            self._usage[slot][variant] += 1
            self._slot_totals[slot] += 1
            return variant

        # Calculate weights inversely proportional to usage
        slot_usage = self._usage[slot]
        weights = []
        for variant in variants:
            count = slot_usage.get(variant, 0)
            # Weight is inverse of (count + 1)
            # This ensures unused variants have weight 1.0
            # and used variants have decreasing weights
            weight = 1.0 / (count + 1)
            weights.append(weight)

        # Weighted random selection
        chosen = self._rng.choices(variants, weights=weights, k=1)[0]

        # Update usage
        self._usage[slot][chosen] += 1
        self._slot_totals[slot] += 1

        return chosen

    def reset_usage(self) -> None:
        """
        Reset all usage counts.

        Call this at epoch boundaries to prevent any variant from being
        over-avoided due to historical usage.
        """
        with self._lock:
            self._usage.clear()
            self._slot_totals.clear()
            self._total_spins = 0
            self._missing_count = 0

    def get_stats(self) -> SpinnerStats:
        """
        Get usage statistics for debugging and monitoring.

        Returns:
            SpinnerStats object with usage details.
        """
        with self._lock:
            # Compute diversity scores
            diversity_scores = {}
            for slot, usage in self._usage.items():
                if slot not in self._banks:
                    continue
                n_variants = len(self._banks[slot])
                if n_variants <= 1:
                    diversity_scores[slot] = 1.0
                    continue

                # Compute normalized entropy as diversity score
                total = sum(usage.values())
                if total == 0:
                    diversity_scores[slot] = 1.0
                    continue

                # Normalized entropy (0 = all same variant, 1 = uniform)
                import math
                entropy = 0.0
                for count in usage.values():
                    if count > 0:
                        p = count / total
                        entropy -= p * math.log2(p)
                max_entropy = math.log2(n_variants)
                diversity_scores[slot] = entropy / max_entropy if max_entropy > 0 else 1.0

            return SpinnerStats(
                total_spins=self._total_spins,
                slot_usage={
                    slot: dict(variants)
                    for slot, variants in self._usage.items()
                },
                slot_totals=dict(self._slot_totals),
                missing_slot_count=self._missing_count,
                diversity_scores=diversity_scores,
            )

    def get_usage_report(self) -> str:
        """
        Get a human-readable usage report.

        Returns:
            Formatted string showing usage statistics.
        """
        stats = self.get_stats()
        lines = [
            f"WordSpinner Usage Report",
            f"========================",
            f"Total spins: {stats.total_spins}",
            f"Missing slots encountered: {stats.missing_slot_count}",
            f"",
            f"Per-slot usage:",
        ]

        for slot in sorted(stats.slot_usage.keys()):
            usage = stats.slot_usage[slot]
            total = stats.slot_totals.get(slot, 0)
            diversity = stats.diversity_scores.get(slot, 0.0)
            lines.append(f"  {slot} (total: {total}, diversity: {diversity:.2f})")
            for variant, count in sorted(usage.items(), key=lambda x: -x[1]):
                pct = (count / total * 100) if total > 0 else 0
                lines.append(f"    {variant!r}: {count} ({pct:.1f}%)")

        return "\n".join(lines)

    def set_seed(self, seed: int) -> None:
        """
        Set the random seed.

        Useful for reproducibility in tests or debugging.

        Args:
            seed: The random seed to use.
        """
        with self._lock:
            self._seed = seed
            self._rng = random.Random(seed)

    def fork(self, seed: Optional[int] = None) -> "WordSpinner":
        """
        Create a new spinner with copied banks but fresh usage.

        Useful for parallel processing where each worker needs its
        own spinner instance.

        Args:
            seed: Optional seed for the new spinner.

        Returns:
            New WordSpinner instance with same banks.
        """
        return WordSpinner(
            phrase_banks=self._banks,
            seed=seed,
            strict=self._strict,
        )

    def __repr__(self) -> str:
        return (
            f"WordSpinner(banks={len(self._banks)}, "
            f"total_spins={self._total_spins})"
        )
