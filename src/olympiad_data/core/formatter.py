"""
Problem formatter for the olympiad_data library.

This module handles the conversion of SpunProblem objects into
formatted strings with special tokens, ready for tokenization.

The output format follows the specification:
    [Question text]
    <|S|>
    <|0|> [Step 0 content]
    <|1|> [Step 1 content]
    ...
    <|/S|>
    <|A|>
    [Raw answer - NO \\boxed{} wrapper]
    <|/A|>

Special Tokens:
    Structure Tokens (always revealed):
    - <|S|>      scratch_start
    - <|/S|>     scratch_end
    - <|A|>      answer_start
    - <|/A|>     answer_end
    - <|0|>      step_0 through <|9|> step_9, wrapping after 9
    - <|pad|>    padding
    - <|eos|>    end of sequence

Example:
    >>> from olympiad_data.core.formatter import ProblemFormatter, TokenConfig
    >>> formatter = ProblemFormatter()
    >>> formatted = formatter.format(spun_problem)
    >>> print(formatted.text)
    Calculate $47 + 38$?
    <|S|>
    <|0|> $47 + 38$
    <|1|> $= 85$
    <|/S|>
    <|A|>
    85
    <|/A|>
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from olympiad_data.core.record_format import MODE_THINK_BOXED, RecordFormat
from olympiad_data.core.tokens import TokenConfig, MAX_STEPS

if TYPE_CHECKING:
    from olympiad_data.core.types import SpunProblem, FormattedProblem


class ProblemFormatter:
    """Format problems with special tokens for training.

    This class converts SpunProblem objects into formatted strings
    suitable for tokenization and model training. It tracks character
    positions for generating training masks.

    The formatter supports two modes:

    Structured mode (default):
        [Question text]
        <|S|>
        <|0|> [Step 0 content]
        <|1|> [Step 1 content]
        ...
        <|/S|>
        <|A|>
        [Raw answer]
        <|/A|>

    Minimal mode:
        QUESTION = ANSWER
        (e.g., "47 + 38 = 85")

    Think-boxed mode (``format_mode="think_boxed"``, the SmolLM2 runs; token
    strings come from ``record_format``, see core/record_format.py):
        [Question text]
        <think>
        [Step 0 content]
        [Step 1 content]
        </think>
        \\boxed{[Raw answer]}<eos>

    Attributes:
        config: TokenConfig instance defining special tokens.
        format_mode: "structured", "minimal" or "think_boxed".
        record_format: the bound RecordFormat in think_boxed mode, else None.

    Example:
        >>> formatter = ProblemFormatter()
        >>> formatted = formatter.format(spun_problem)
        >>> print(formatted.text)
        Calculate $7 + 5$?
        <|S|>
        <|0|> $7 + 5$
        <|1|> $= 12$
        <|/S|>
        <|A|>
        12
        <|/A|>

        >>> formatter = ProblemFormatter(format_mode="minimal")
        >>> formatted = formatter.format(spun_problem)
        >>> print(formatted.text)
        7 + 5 = 12
    """

    def __init__(
        self,
        config: TokenConfig | None = None,
        format_mode: str = "structured",
        record_format: RecordFormat | None = None,
    ):
        """Initialize the formatter with a token configuration.

        Args:
            config: Optional TokenConfig instance. If None, uses defaults.
            format_mode: "structured" (default), "minimal" or "think_boxed".
                - structured: Full format with <|S|>, <|A|> tags and steps
                - minimal: Simple "QUESTION = ANSWER" format
                - think_boxed: trace in <think>, no step numbers, answer in
                  \\boxed{}, base EOS; needs ``record_format``
            record_format: the bound RecordFormat (think_boxed only).

        Example:
            >>> formatter = ProblemFormatter()  # Use defaults
            >>> custom_config = TokenConfig(max_steps=10)
            >>> formatter = ProblemFormatter(config=custom_config)
            >>> minimal_formatter = ProblemFormatter(format_mode="minimal")
        """
        if format_mode not in ("structured", "minimal", MODE_THINK_BOXED):
            raise ValueError(
                f"format_mode must be 'structured', 'minimal' or '{MODE_THINK_BOXED}', "
                f"got {format_mode}"
            )
        if (format_mode == MODE_THINK_BOXED) != (record_format is not None):
            raise ValueError(
                f"format_mode={format_mode!r} with record_format="
                f"{'set' if record_format is not None else 'None'}: the "
                f"{MODE_THINK_BOXED} mode needs a RecordFormat and no other mode takes one"
            )
        self.config = config or TokenConfig()
        self.format_mode = format_mode
        self.record_format = record_format

    def format(self, problem: "SpunProblem") -> "FormattedProblem":
        """Format a spun problem for training.

        Converts a SpunProblem into a FormattedProblem with the complete
        formatted text and index positions for training mask generation.

        The format depends on self.format_mode:
        - "structured": Full format with special tokens and steps
        - "minimal": Simple "QUESTION = ANSWER" format

        Args:
            problem: A SpunProblem instance to format.

        Returns:
            FormattedProblem with:
            - text: The complete formatted string
            - problem: Reference to the input SpunProblem
            - input_end_idx: Character position where question ends
            - scratch_start_idx: Character position where scratch begins
            - answer_start_idx: Character position where answer begins

        Raises:
            ValueError: If the problem has more steps than max_steps (structured mode).

        Example:
            >>> spun = SpunProblem(
            ...     question="Calculate $7 + 5$?",
            ...     steps=(
            ...         ReasoningStep(content="$7 + 5$"),
            ...         ReasoningStep(content="$= 12$"),
            ...     ),
            ...     answer="12",
            ...     original=problem,
            ... )
            >>> formatter = ProblemFormatter()
            >>> formatted = formatter.format(spun)
            >>> formatted.input_end_idx
            18  # Position after "?"

            >>> formatter = ProblemFormatter(format_mode="minimal")
            >>> formatted = formatter.format(spun)
            >>> formatted.text
            '7 + 5 = 12'
        """
        if self.format_mode == "minimal":
            return self._format_minimal(problem)
        if self.format_mode == MODE_THINK_BOXED:
            return self._format_think_boxed(problem)
        return self._format_structured(problem)

    def _format_minimal(self, problem: "SpunProblem") -> "FormattedProblem":
        """Format as: QUESTION = ANSWER (minimal format for basic math).

        This format strips LaTeX delimiters and produces simple equations
        like "47 + 38 = 85" for training on pure symbolic math.

        Args:
            problem: A SpunProblem instance to format.

        Returns:
            FormattedProblem with minimal format and proper indices.

        Example:
            >>> formatted = formatter._format_minimal(spun)
            >>> formatted.text
            '47 + 38 = 85'
        """
        from olympiad_data.core.types import FormattedProblem

        # Extract clean question (strip LaTeX $ delimiters if present)
        question = problem.question.strip()

        # Remove common LaTeX wrappers
        if question.startswith("$") and question.endswith("$"):
            question = question[1:-1].strip()
        elif question.startswith("$$") and question.endswith("$$"):
            question = question[2:-2].strip()

        # Remove question marks and trailing punctuation for cleaner equations
        question = question.rstrip("?").strip()

        # Get answer (strip any boxed wrapper)
        answer = self._strip_boxed(str(problem.answer).strip())

        # Build minimal text: QUESTION = ANSWER
        text = f"{question} = {answer}"

        # Calculate indices for loss masking:
        # - input_end_idx: end of question part (before " = ")
        # - scratch_start_idx: same as input_end_idx (no scratch in minimal)
        # - answer_start_idx: position after "= " (start of answer)
        input_end_idx = len(question)
        # The " = " separator is 3 characters
        answer_start_idx = len(question) + 3  # after " = "

        return FormattedProblem(
            text=text,
            problem=problem,
            input_end_idx=input_end_idx,
            scratch_start_idx=input_end_idx,  # No scratch in minimal mode
            answer_start_idx=answer_start_idx,
        )

    def _format_structured(self, problem: "SpunProblem") -> "FormattedProblem":
        """Format with full structured tokens (original format).

        Produces the full format with <|S|>, <|A|> tags and step tokens.

        Args:
            problem: A SpunProblem instance to format.

        Returns:
            FormattedProblem with structured format.

        Raises:
            ValueError: If the problem has more steps than max_steps.
        """
        # Import here to avoid circular imports
        from olympiad_data.core.types import FormattedProblem

        # Validate step count
        num_steps = len(problem.steps)
        if num_steps > self.config.max_steps:
            raise ValueError(
                f"Problem has {num_steps} steps, but max_steps is {self.config.max_steps}. "
                f"Either reduce the number of steps or increase max_steps in TokenConfig."
            )

        # Build the formatted text piece by piece, tracking positions
        parts: list[str] = []

        # 1. Question text
        parts.append(problem.question)
        input_end_idx = len(problem.question)

        # 2. Newline before scratch section
        parts.append("\n")

        # 3. Scratch start token
        scratch_start_idx = len("".join(parts))
        parts.append(self.config.scratch_start)
        parts.append("\n")

        # 4. Reasoning steps with step tokens
        for i, step in enumerate(problem.steps):
            step_token = self.config.get_step_token(i)
            parts.append(f"{step_token} {step.content}")
            parts.append("\n")

        # 5. Scratch end token
        parts.append(self.config.scratch_end)
        parts.append("\n")

        # 6. Answer start token
        answer_start_idx = len("".join(parts))
        parts.append(self.config.answer_start)
        parts.append("\n")

        # 7. Raw answer (NO \boxed{} wrapper!)
        # Strip any existing \boxed{} if present (defensive coding)
        answer = self._strip_boxed(problem.answer)
        parts.append(answer)
        parts.append("\n")

        # 8. Answer end token
        parts.append(self.config.answer_end)

        # Combine all parts
        text = "".join(parts)

        return FormattedProblem(
            text=text,
            problem=problem,
            input_end_idx=input_end_idx,
            scratch_start_idx=scratch_start_idx,
            answer_start_idx=answer_start_idx,
        )

    def _format_think_boxed(self, problem: "SpunProblem") -> "FormattedProblem":
        """Trace lines in ``<think>`` without step numbers, answer boxed, base EOS.

        Index semantics: ``scratch_start_idx`` is the ``<think>`` character
        (labels start there, as they start at ``<|S|>`` in structured mode);
        ``answer_start_idx``/``answer_end_idx`` bound the boxed content.

        Raises:
            ValueError: more steps than max_steps (the same limit as structured
                mode, so both modes admit the same instances), a reserved
                record token inside the question, a trace line or the answer,
                or an answer whose braces do not read back as the boxed span.
        """
        from olympiad_data.core.types import FormattedProblem

        num_steps = len(problem.steps)
        if num_steps > self.config.max_steps:
            raise ValueError(
                f"Problem has {num_steps} steps, but max_steps is {self.config.max_steps}. "
                f"Either reduce the number of steps or increase max_steps in TokenConfig."
            )
        answer = self._strip_boxed(problem.answer)
        rendered = self.record_format.render_dsl(
            problem.question, [step.content for step in problem.steps], answer
        )
        return FormattedProblem(
            text=rendered.text,
            problem=problem,
            input_end_idx=len(problem.question),
            scratch_start_idx=rendered.label_start,
            answer_start_idx=rendered.answer_span[0],
            answer_end_idx=rendered.answer_span[1],
        )

    def _strip_boxed(self, answer: str) -> str:
        """Strip \\boxed{} wrapper from answer if present.

        This ensures the answer is always raw, without any LaTeX boxing.
        Handles both \\boxed{...} and \\fbox{...} variants.

        Args:
            answer: The answer string, possibly wrapped.

        Returns:
            The answer with any box wrapper removed.

        Example:
            >>> formatter._strip_boxed("\\\\boxed{42}")
            '42'
            >>> formatter._strip_boxed("85")
            '85'
        """
        answer = answer.strip()

        # Check for \boxed{...}
        if answer.startswith("\\boxed{") and answer.endswith("}"):
            return answer[7:-1]

        # Check for \fbox{...}
        if answer.startswith("\\fbox{") and answer.endswith("}"):
            return answer[6:-1]

        return answer

    def get_special_tokens(self) -> dict[str, str]:
        """Get all special tokens for tokenizer registration.

        Returns a dictionary mapping token names to their string values.
        This is suitable for adding to a tokenizer's vocabulary.

        Returns:
            Dictionary with token names as keys and token strings as values.
            Includes:
            - scratch_start, scratch_end
            - answer_start, answer_end
            - step_0 through step_{step_token_count - 1}
            - pad, eos

        Example:
            >>> formatter = ProblemFormatter()
            >>> tokens = formatter.get_special_tokens()
            >>> tokens["scratch_start"]
            '<|S|>'
            >>> tokens["step_5"]
            '<|5|>'
            >>> len(tokens)  # 4 structure + 10 steps + 2 control
            16

        In think_boxed mode: exactly the configured record tokens
        (think_open, think_close, tool_open, tool_close).
        """
        if self.record_format is not None:
            names = ("think_open", "think_close", "tool_open", "tool_close")
            return dict(zip(names, self.record_format.special_tokens))
        tokens: dict[str, str] = {
            # Structure tokens
            "scratch_start": self.config.scratch_start,
            "scratch_end": self.config.scratch_end,
            "answer_start": self.config.answer_start,
            "answer_end": self.config.answer_end,
            # Control tokens
            "pad": self.config.pad_token,
            "eos": self.config.eos_token,
        }

        # Step tokens
        for i, token in enumerate(self.config.get_all_step_tokens()):
            tokens[f"step_{i}"] = token

        return tokens

    def get_special_tokens_list(self) -> list[str]:
        """Get all special tokens as a flat list.

        This is useful for adding tokens to a tokenizer that expects
        a list rather than a dictionary.

        Returns:
            List of all special token strings.

        Example:
            >>> formatter = ProblemFormatter()
            >>> tokens = formatter.get_special_tokens_list()
            >>> "<|S|>" in tokens
            True
            >>> len(tokens)
            17

        In think_boxed mode: exactly the configured record tokens, the list
        the tokenizer adds (the EOS is the base tokenizer's own).
        """
        if self.record_format is not None:
            return list(self.record_format.special_tokens)
        tokens = [
            self.config.scratch_start,
            self.config.scratch_end,
            self.config.answer_start,
            self.config.answer_end,
            self.config.pad_token,
            self.config.eos_token,
            self.config.mask_token,
        ]
        tokens.extend(self.config.get_all_step_tokens())
        return tokens

    def get_structure_tokens(self) -> dict[str, int]:
        """Get structure token positions for attention masking.

        Returns a dictionary mapping each structure token to its
        typical role in the sequence, useful for implementing
        custom attention patterns.

        Returns:
            Dictionary with token types and their semantic roles:
            - "input_tokens": Question tokens (role=0)
            - "scratch_tokens": Reasoning tokens (role=1)
            - "answer_tokens": Answer tokens (role=2)

        Example:
            >>> formatter = ProblemFormatter()
            >>> roles = formatter.get_structure_tokens()
            >>> roles["scratch_start"]
            1  # Part of scratch section
        """
        if self.record_format is not None:
            # The boxed answer is plain text, so no token carries role 2.
            fmt = self.record_format
            return {"question": 0, fmt.think_open: 1, fmt.think_close: 1}
        roles = {
            # Input section (question)
            "question": 0,
            # Scratch section (reasoning)
            self.config.scratch_start: 1,
            self.config.scratch_end: 1,
            # Answer section
            self.config.answer_start: 2,
            self.config.answer_end: 2,
        }

        # Step tokens are part of scratch
        for step_token in self.config.get_all_step_tokens():
            roles[step_token] = 1

        return roles

    def parse_formatted_text(self, text: str) -> dict[str, str]:
        """Parse a formatted text back into its components.

        This is the inverse of format(), useful for debugging
        and validation.

        Args:
            text: A formatted text string produced by format().

        Returns:
            Dictionary with keys:
            - "question": The question text
            - "steps": List of step content strings
            - "answer": The answer string

        Raises:
            ValueError: If the text doesn't match expected format.

        Example:
            >>> text = "What is $2+2$?\\n<|S|>\\n<|0|> $2+2$\\n<|1|> $=4$\\n<|/S|>\\n<|A|>\\n4\\n<|/A|>"
            >>> parsed = formatter.parse_formatted_text(text)
            >>> parsed["question"]
            'What is $2+2$?'
            >>> parsed["steps"]
            ['$2+2$', '$=4$']
            >>> parsed["answer"]
            '4'
        """
        if self.record_format is not None:
            return self._parse_think_boxed(text)
        # Split by scratch start
        parts = text.split(self.config.scratch_start)
        if len(parts) != 2:
            raise ValueError(
                f"Expected exactly one {self.config.scratch_start} in text"
            )

        question = parts[0].rstrip("\n")
        rest = parts[1]

        # Split by answer start
        parts = rest.split(self.config.answer_start)
        if len(parts) != 2:
            raise ValueError(
                f"Expected exactly one {self.config.answer_start} in text"
            )

        scratch_section = parts[0]
        answer_section = parts[1]

        # Parse steps from scratch section
        # Remove scratch_end and split by lines
        scratch_section = scratch_section.replace(self.config.scratch_end, "")
        lines = [line.strip() for line in scratch_section.strip().split("\n") if line.strip()]

        steps = []
        for line in lines:
            # Remove step token prefix
            for step_token in self.config.get_all_step_tokens():
                if line.startswith(step_token):
                    step_content = line[len(step_token):].strip()
                    steps.append(step_content)
                    break

        # Parse answer
        answer_section = answer_section.replace(self.config.answer_end, "")
        answer = answer_section.strip()

        return {
            "question": question,
            "steps": steps,
            "answer": answer,
        }


    def _parse_think_boxed(self, text: str) -> dict[str, str]:
        """``parse_formatted_text`` for a think_boxed DSL record."""
        fmt = self.record_format
        head, sep, rest = text.partition(f"\n{fmt.think_open}\n")
        if not sep:
            raise ValueError(f"Expected exactly one {fmt.think_open} line in text")
        trace, sep, tail = rest.partition(f"{fmt.think_close}\n")
        if not sep:
            raise ValueError(f"Expected a {fmt.think_close} line in text")
        answer = fmt.extract_answer(tail)
        if answer is None:
            raise ValueError(f"Expected a closed {fmt.config.answer_wrapper} answer")
        steps = trace.split("\n")[:-1] if trace else []
        return {"question": head, "steps": steps, "answer": answer}


def create_training_mask(
    formatted: "FormattedProblem",
    mask_input: bool = True,
    mask_scratch: bool = False,
    mask_answer: bool = False,
) -> list[int]:
    """Create a loss mask for training.

    Generates a mask indicating which character positions should
    contribute to the training loss. By default, masks out the
    input (question) and computes loss on scratch and answer.

    Args:
        formatted: A FormattedProblem instance.
        mask_input: If True, mask the input (don't compute loss).
        mask_scratch: If True, mask the scratch section.
        mask_answer: If True, mask the answer section.

    Returns:
        List of 0s and 1s, same length as formatted.text.
        1 = compute loss, 0 = mask out.

    Example:
        >>> mask = create_training_mask(formatted, mask_input=True)
        >>> sum(mask[:formatted.input_end_idx])  # Input is masked
        0
        >>> any(mask[formatted.scratch_start_idx:formatted.answer_start_idx])
        True  # Scratch has some non-masked positions
    """
    text_len = len(formatted.text)
    mask = [1] * text_len

    if mask_input:
        # Mask everything up to and including the newline after question
        for i in range(formatted.scratch_start_idx):
            mask[i] = 0

    if mask_scratch:
        # Mask from scratch_start to answer_start
        for i in range(formatted.scratch_start_idx, formatted.answer_start_idx):
            mask[i] = 0

    if mask_answer:
        # Mask from answer_start to end
        for i in range(formatted.answer_start_idx, text_len):
            mask[i] = 0

    return mask
