"""S3-2D LET: `lane_spec.question_letters` skips an `or`, `and`, `mod` with a
space on each side inside a `$...$` span, as the transcriber's tokenizer reads
them as words; `vN` references and the transcriber then agree on every span
the transcriber parses. At a span edge the letters stay (`$or = N$`, 5.8.2)."""
from __future__ import annotations

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import transcribe as TR


def test_keywords_inside_a_span_are_not_letters():
    assert LS.question_letters("Solve $3y − 5 < −8 or 3y − 5 > 22$") == ["y", "y"]
    assert LS.question_letters("Compute $55 mod 6$.") == []
    assert LS.question_letters("Find $x > 2 and x < 7$ for $x$") == ["x", "x", "x"]


def test_letters_that_only_look_like_keywords_stay_letters():
    assert LS.question_letters("$xor + y$") == ["x", "o", "r", "y"]
    assert LS.question_letters("$(or)$") == ["o", "r"]
    assert LS.question_letters("$a nd$") == ["a", "n", "d"]
    assert LS.question_letters("Solve $r + i = G$ for $r$?") == ["r", "i", "G", "r"]
    assert LS.question_letters("prose or words $x$") == ["x"]
    assert LS.question_letters("Find all solutions to $or = N$ for $o$?") == ["o", "r", "N", "o"]  # 5.8.2 seed 323
    assert LS.question_letters("$x = mod$") == ["x", "m", "o", "d"]


def test_the_transcriber_reads_the_same_letters():
    atoms = TR.transcribe("Solve $3y − 5 < −8 or 3y − 5 > 22$")
    span = atoms.math[0]
    assert span.residue is None and span.words == ("or",)
    assert [l.name for l in atoms.letters] == ["y", "y"] and sorted(span.letters) == ["y", "y"]
