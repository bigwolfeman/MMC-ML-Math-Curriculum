"""
Query phrase banks for math problems.

Provides varied ways to ask computation, solving, and comparison questions.

Position independence: entries may be written in either case. Generators
splice these markers both sentence-initially ("{{FIND_QUERY}} the area...")
and mid-clause after a comma ("If $x=5$, {{FIND_QUERY}} the area..."), and
``WordSpinner`` (see ``language/spinner.py``, ``_position_aware_variant``)
capitalizes or lowercases the substituted phrase's first letter to match
wherever it actually lands in the rendered text. Do not rely on an entry's
stored case to make it "always sentence-initial" -- it will be lowercased if
a generator splices it mid-clause. What still matters at authoring time is
whether an entry embeds its own preposition/complement (see the CONVERT_QUERY
comment below) -- that is a semantic issue the caser cannot fix.

THE COMPLEMENT CONTRACT (D-19, 2026-08-01) -- read before adding an entry
------------------------------------------------------------------------
A bank is spliced as a PREFIX: the call site writes ``{{BANK}} <object>`` and
then terminates the sentence. So every entry in a bank must be finished by its
object alone. Three kinds of entry are NOT:

* **periphrastic** *do* / **modals** -- "For what value does $eq$" needs a bare
  infinitive ("... hold") that the prefix slot cannot reach;
* **object-complement verbs** -- "What makes $eq$" needs "... true";
* **quantifier heads** -- "How many $S$" needs "... are there".

Mixing those with complement-free entries makes the bank unrenderable: whatever
the call site appends is wrong for one half of it. ``SOLVE_QUERY`` shipped
"What makes"/"For what value does" and ``COMPUTE_QUERY`` shipped "What does"
against ``f"{{{{SOLVE_QUERY}}}} ${eq}$?"``-shaped call sites, so ~20% of every
rendering on those stages was ungrammatical, and band 7 declined to route
through ``COMPUTE_QUERY`` at all rather than emit the broken tenth.

The fix is the two-part pattern (``SLOPE_INTERCEPT_QUERY`` +
``SLOPE_INTERCEPT_TARGET``), applied here as three new pairs:

===========================  ==============================  ================
unqualified (complement-FREE) paired (complement-TAKING)      complement bank
===========================  ==============================  ================
``SOLVE_QUERY``              ``SOLVE_MAKES_QUERY``           ``SOLVE_MAKES_COMPLEMENT``
``SOLVE_QUERY``              ``SOLVE_HOLDS_QUERY``           ``SOLVE_HOLDS_COMPLEMENT``
``COMPUTE_QUERY``            ``COMPUTE_EQUALS_QUERY``        ``COMPUTE_EQUALS_COMPLEMENT``
===========================  ==============================  ================

**The unqualified bank must stay complement-free forever.** ~200 call sites
splice ``{{SOLVE_QUERY}}``/``{{COMPUTE_QUERY}}`` bare, and most of them are in
files this repair did not touch; keeping the default safe is what makes the
call-site migration stageable. A call site opts in to the richer phrasings by
splicing both markers::

    f"{{{{SOLVE_HOLDS_QUERY}}}} ${eq}$ {{{{SOLVE_HOLDS_COMPLEMENT}}}}?"
    -> "For what value does $3x + 7 = 22$ become true?"

Gated by ``tests/generators/test_query_bank_complements.py``, which classifies
every entry of every bank and fails on a mixed bank, on a complement-taking
splice with no complement marker, and on a paired bank that nothing splices.
"""

from typing import List, Dict

__all__ = [
    "COMPUTE_QUERY",
    "COMPUTE_EQUALS_QUERY",
    "COMPUTE_EQUALS_COMPLEMENT",
    "SOLVE_QUERY",
    "SOLVE_MAKES_QUERY",
    "SOLVE_MAKES_COMPLEMENT",
    "SOLVE_HOLDS_QUERY",
    "SOLVE_HOLDS_COMPLEMENT",
    "FIND_QUERY",
    "SIMPLIFY_QUERY",
    "FACTOR_QUERY",
    "PROVE_QUERY",
    "COMPARE_QUERY",
    "COUNT_QUERY",
    "REDUCE_QUERY",
    "CONVERT_QUERY",
    "FORMAT_QUERY",
    "SOLVE_FOR",
    "SOLVE_INEQUALITY_QUERY",
    "SLOPE_THROUGH_QUERY",
    "POINT_PAIR_CONNECTOR",
    "SLOPE_INTERCEPT_QUERY",
    "SLOPE_INTERCEPT_TARGET",
    "LINE_EQUATION_QUERY",
    "POINT_SLOPE_CONNECTOR",
    "SLOPE_GIVEN",
    "RELATION_QUERY",
    "RELATION_OPTIONS",
    "DOMAIN_QUERY",
    "INVERSE_QUERY",
    "GEOMETRY_FIND_QUERY",
    "GEOMETRY_DETERMINE_QUERY",
    "GEOMETRY_RECOVER_QUERY",
    "GIVEN_IF",
    "IN_TRIANGLE_ABC",
    "QUERY_BANKS",
]

# Queries for computation problems (arithmetic, evaluation).
#
# COMPLEMENT-FREE: every entry is finished by the object the call site splices
# after it, so `f"{{{{COMPUTE_QUERY}}}} ${expr}$?"` renders for all of them.
# "What does" used to live here and does NOT satisfy that -- "What does
# $3 + 5$?" needs "... equal?" -- so it moved to COMPUTE_EQUALS_QUERY below.
COMPUTE_QUERY: List[str] = [
    "What is",
    "Calculate",
    "Find",
    "Compute",
    "Determine",
    "Evaluate",
    "Work out",
    "Figure out",
    "Find the value of",
    "What is the value of",
    "Determine the value of",
    "Compute the value of",
]

# COMPLEMENT-TAKING counterpart of COMPUTE_QUERY. Splice as
#   f"{{{{COMPUTE_EQUALS_QUERY}}}} ${expr}$ {{{{COMPUTE_EQUALS_COMPLEMENT}}}}?"
# -> "What does $3 + 5$ evaluate to?"
# Every (query, complement) pair in the 4x4 cross product is grammatical; keep
# it that way when adding entries -- the two banks are drawn independently.
COMPUTE_EQUALS_QUERY: List[str] = [
    "What does",
    "What value does",
    "What number does",
    "What exactly does",
]

COMPUTE_EQUALS_COMPLEMENT: List[str] = [
    "equal",
    "come to",
    "evaluate to",
    "work out to",
]

# Queries for equation solving.
#
# COMPLEMENT-FREE -- see the complement contract in the module docstring. The
# two entries that were not ("What makes", "For what value does") are now in
# SOLVE_MAKES_QUERY / SOLVE_HOLDS_QUERY with their own complement banks.
SOLVE_QUERY: List[str] = [
    "Solve",
    "Find the solution to",
    "Determine the value in",
    "What value satisfies",
    "Find all solutions to",
    "Solve for the unknown in",
    "Find the root of",
    "Determine the solution of",
    # Added 2026-08-01 to replace the two relocated entries. Checked against
    # all seven distinct `{{SOLVE_QUERY}}` call-site suffix shapes in src
    # ("$eq$?", "$eq$ for $var$?", "the system: $e1$ and $e2$", ...). None
    # implies an answer FORMAT the generators do not emit -- "the solution
    # set of" was rejected for exactly that reason.
    "Find every solution of",
    "Work out the solution to",
    "Give the solution of",
    "Determine the unknown in",
]

# COMPLEMENT-TAKING (object complement). Splice as
#   f"{{{{SOLVE_MAKES_QUERY}}}} ${eq}$ {{{{SOLVE_MAKES_COMPLEMENT}}}}?"
# -> "What value makes $3x + 7 = 22$ a true statement?"
SOLVE_MAKES_QUERY: List[str] = [
    "What makes",
    "What value makes",
    "Which value makes",
    "What number makes",
]

SOLVE_MAKES_COMPLEMENT: List[str] = [
    "true",
    "hold",
    "a true statement",
    "a valid equation",
]

# COMPLEMENT-TAKING (bare infinitive after periphrastic *do*). Splice as
#   f"{{{{SOLVE_HOLDS_QUERY}}}} ${eq}$ {{{{SOLVE_HOLDS_COMPLEMENT}}}}?"
# -> "For what value does $3x + 7 = 22$ hold?"
# Note the complements are NOT interchangeable with SOLVE_MAKES_COMPLEMENT:
# "For what value does $eq$ true?" is broken and "What makes $eq$ become true?"
# is clumsy. That is why these are two pairs rather than one.
SOLVE_HOLDS_QUERY: List[str] = [
    "For what value does",
    "For which value does",
    "At what value does",
    "For what number does",
]

SOLVE_HOLDS_COMPLEMENT: List[str] = [
    "hold",
    "hold true",
    "become true",
    "balance",
]

# Queries for finding specific values or elements
FIND_QUERY: List[str] = [
    "Find",
    "Determine",
    "What is",
    "Identify",
    "Locate",
    "Discover",
    "Obtain",
    "Derive",
    "Calculate",
    "Figure out",
]

# Queries for simplification problems
SIMPLIFY_QUERY: List[str] = [
    "Simplify",
    "Reduce",
    "Express in simplest form",
    "Write in lowest terms",
    "Simplify completely",
    "Reduce to simplest form",
    "Express more simply",
    "Put in simplest form",
    "Make simpler",
    "Convert to simplest form",
]

# Queries for factoring problems
FACTOR_QUERY: List[str] = [
    "Factor",
    "Factor completely",
    "Find the factors of",
    "Write as a product",
    "Express as factors",
    "Factor fully",
    "Decompose",
    "Break into factors",
    "Find the prime factorization of",
    "Write in factored form",
]

# Queries for proof problems
PROVE_QUERY: List[str] = [
    "Prove that",
    "Show that",
    "Demonstrate that",
    "Establish that",
    "Verify that",
    "Confirm that",
    "Justify why",
    "Explain why",
    "Prove",
    "Show",
]

# Queries for comparison problems (symbolic - returns 1 for true, 0 for false)
COMPARE_QUERY: List[str] = [
    "Is",
    "Evaluate",
    "True or false:",
    "",  # No prefix, just the expression
]

# Queries for counting problems.
#
# COMPLEMENT-FREE, and every real call site relies on that: all six live in
# `combinatorics/advanced_combinatorics.py` and have the shape
#   f"{{{{COUNT_QUERY}}}} integers from $1$ to ${n}$ divisible by ${d}$."
# i.e. the marker is followed by a bare plural noun phrase and a full stop.
# "How many" / "Determine how many" / "In how many ways" / "How many ways can"
# were removed on 2026-08-01 (D-19): they need a predicate after the noun
# phrase ("... are there") that no call site supplies, so 4 of 10 draws on
# every band-14 counting stage rendered "How many integers from 1 to 100
# divisible by 3." Restoring them requires a paired COUNT_*_COMPLEMENT bank
# AND a call-site edit in advanced_combinatorics.py; the four interrogative
# replacements below keep the register varied without one.
COUNT_QUERY: List[str] = [
    "Count",
    "Find the number of",
    "What is the count of",
    "Find the total number of",
    "Calculate the number of",
    "What is the total count of",
    "What is the number of",
    "Determine the number of",
    "Compute the number of",
    "Give the number of",
]

# Queries for reduction problems (fractions to lowest terms).
#
# Its ONE call site (`fractions/simplify.py:138`) appends its own target
# phrase: f"{{{{REDUCE_QUERY}}}} ${frac}$ to lowest terms?". So this bank has
# the same contract as CONVERT_QUERY below -- bare verbs that take "X to Y" --
# and it shipped the same defect the CONVERT_QUERY comment warns about:
# "Put in lowest terms $6/8$ to lowest terms?" was 1 draw in 10, and
# "Express $6/8$ to lowest terms?" / "Write ... to lowest terms?" /
# "Express more simply ... to lowest terms?" take "in", not "to". Found
# 2026-08-01 by the generalized sweep in test_query_bank_complements.py; the
# 2026-07-29 sweep missed it because it only checked CONVERT_QUERY.
#
# The self-contained phrasings are NOT lost: SIMPLIFY_QUERY already carries
# "Express in simplest form" / "Write in lowest terms" / "Reduce to simplest
# form" / "Put in simplest form", and the very same generator draws
# SIMPLIFY_QUERY at `f"{{{{SIMPLIFY_QUERY}}}} ${frac}$?"` on the other half of
# its coin flip -- which is the call site those phrasings are correct at.
REDUCE_QUERY: List[str] = [
    "Reduce",
    "Simplify",
    "Convert",
    "Change",
    "Bring",
    "Rewrite",
]

# Queries for conversion problems (fractions/decimals/units).
#
# Every call site splices this bank as a bare verb immediately followed by
# ITS OWN hardcoded target preposition, e.g.
#   f"{{{{CONVERT_QUERY}}}} ${frac}$ to a decimal?"
# So every entry here must be a preposition-free verb. An entry that already
# carries its own preposition/complement (the removed "Turn into" /
# "Represent as" / "Show as" / "Express as") collides with the call site's
# "to ..." and renders a doubled preposition ("Turn into $x$ to a decimal?").
# If a future stage needs a self-contained verb+target phrase, give it its
# own bank (see SLOPE_INTERCEPT_QUERY + SLOPE_INTERCEPT_TARGET for the
# correct two-part pattern) rather than adding one here.
CONVERT_QUERY: List[str] = [
    "Convert",
    "Express",
    "Write",
    "Change",
    "Transform",
    "Rewrite",
]

# Queries for formatting/representation problems.
#
# Both call sites are `formatting/format_only.py` (stage 1, pure output-format
# drill) and both are bare: f"{{{{FORMAT_QUERY}}}} ${n}$?". The task is
# "render this number in the house format", so an entry must name that task by
# itself. Seven of the previous ten did not: "Express $123$?" / "Write $123$?"
# / "Represent $123$?" / "Show $123$?" are transitive verbs with no target,
# and "Put in the form" / "Write in the form" / "Express in the form" are
# two-part phrases whose object belongs INSIDE them ("Put $123$ in the form
# ..."), which a prefix slot cannot do. Replaced 2026-08-01 (D-19) with
# self-sufficient phrasings drawn from the generator's own docstring examples
# ("Format the number 5", "Format 1000").
#
# NOTE: `format_only.py` also defines a module-level `FORMAT_QUERY` list of its
# own. It is dead -- `{{FORMAT_QUERY}}` resolves against PHRASE_BANKS, i.e.
# against THIS list. Filed, not fixed here (that file is not owned by the D-19
# repair).
FORMAT_QUERY: List[str] = [
    "Format",
    "Format the number",
    "Display",
    "Present",
    "Output",
    "Print",
    "Render",
    "Show the format of",
    "Give the formatted form of",
    "Write the formatted form of",
]

# Queries for "solve for x" type instructions in reasoning steps
SOLVE_FOR: List[str] = [
    "Solve for",
    "Find",
    "Determine",
    "Calculate",
    "Work out",
    "Evaluate",
    "Obtain",
    "Get the value of",
    "Find the value of",
    "Solve to find",
]

SOLVE_INEQUALITY_QUERY: List[str] = [
    "Solve",
    "Find the solution set for",
    "Determine the solution set of",
    "Find all values satisfying",
    "Solve the inequality",
    "Give the interval solution for",
]

# Queries for coordinate-geometry and function prompts.
SLOPE_THROUGH_QUERY: List[str] = [
    "Find the slope from",
    "Compute the slope using",
    "Determine the slope for",
    "What is the slope from",
    "Calculate the slope between",
    "Find the slope determined by",
    "Determine the rate of change from",
    "Compute the slope for the line through",
]

POINT_PAIR_CONNECTOR: List[str] = [
    "and",
    "with",
    "to",
    "paired with",
    "and the point",
    "together with",
]

SLOPE_INTERCEPT_QUERY: List[str] = [
    "Rewrite",
    "Convert",
    "Transform",
    "Change",
    "Rearrange",
]

SLOPE_INTERCEPT_TARGET: List[str] = [
    "into slope-intercept form",
    "to slope-intercept form",
    "to y = mx + b",
    "into y = mx + b form",
    "to a slope-intercept equation",
]

LINE_EQUATION_QUERY: List[str] = [
    "Find the line",
    "Write a line",
    "Determine an equation",
    "Give an equation",
    "Find an equation",
    "Write the equation",
    "Determine the linear equation",
    "Give the line equation",
]

POINT_SLOPE_CONNECTOR: List[str] = [
    "through",
    "passing through",
    "containing",
    "that passes through",
    "using the point",
]

SLOPE_GIVEN: List[str] = [
    "with slope",
    "and slope",
    "whose slope is",
    "using slope",
    "if the slope is",
    "for slope",
]

RELATION_QUERY: List[str] = [
    "Classify",
    "Determine the relation between",
    "Identify the relationship between",
    "State the relationship between",
    "Compare",
    "Classify the pair",
    "Choose the relation for",
    "Label the pair",
]

RELATION_OPTIONS: List[str] = [
    "as parallel, perpendicular, or neither",
    "among parallel, perpendicular, and neither",
    "using parallel/perpendicular/neither",
    "with choices parallel, perpendicular, neither",
    "as either parallel, perpendicular, or neither",
]

DOMAIN_QUERY: List[str] = [
    "Find the domain of",
    "Determine allowed inputs for",
    "State input restrictions for",
    "Give the valid inputs for",
    "Identify excluded inputs for",
    "Find all allowed inputs for",
    "Determine all valid inputs for",
    "State the domain restrictions on",
]

INVERSE_QUERY: List[str] = [
    "Find the inverse of",
    "Determine the inverse for",
    "Compute the inverse function of",
    "Write f⁻¹ for",
    "Give the inverse function for",
    "Find the inverse function for",
    "Determine f⁻¹ for",
    "Solve for the inverse of",
]

GEOMETRY_FIND_QUERY: List[str] = [
    "Find",
    "Determine",
    "Compute",
    "Calculate",
    "Obtain",
    "Recover",
    "What is",
    "Give",
]

GEOMETRY_DETERMINE_QUERY: List[str] = [
    "Determine",
    "Find",
    "Compute",
    "Calculate",
    "Work out",
    "Obtain",
    "Recover",
    "Give",
]

GEOMETRY_RECOVER_QUERY: List[str] = [
    "recover",
    "find",
    "determine",
    "compute",
    "calculate",
    "obtain",
    "solve for",
    "give",
]

# Sentence-initial conditional openers. Every variant is capitalized and must be
# placed where a condition clause follows, e.g. "{{GIVEN_IF}} $AB=5$, find $x$."
GIVEN_IF: List[str] = [
    "If",
    "Given",
    "Given that",
    "Suppose",
    "When",
    "Provided",
]

# Sentence-initial triangle-context openers. Each is interchangeable in front of a
# lowercase continuation clause, e.g. "{{IN_TRIANGLE_ABC}} angle bisector $AD$...".
IN_TRIANGLE_ABC: List[str] = [
    "In triangle $ABC$,",
    "In $\\triangle ABC$,",
    "For triangle $ABC$,",
    "Within triangle $ABC$,",
    "Consider triangle $ABC$:",
]

# Combined dictionary for easy access
QUERY_BANKS: Dict[str, List[str]] = {
    "COMPUTE_QUERY": COMPUTE_QUERY,
    "COMPUTE_EQUALS_QUERY": COMPUTE_EQUALS_QUERY,
    "COMPUTE_EQUALS_COMPLEMENT": COMPUTE_EQUALS_COMPLEMENT,
    "SOLVE_QUERY": SOLVE_QUERY,
    "SOLVE_MAKES_QUERY": SOLVE_MAKES_QUERY,
    "SOLVE_MAKES_COMPLEMENT": SOLVE_MAKES_COMPLEMENT,
    "SOLVE_HOLDS_QUERY": SOLVE_HOLDS_QUERY,
    "SOLVE_HOLDS_COMPLEMENT": SOLVE_HOLDS_COMPLEMENT,
    "FIND_QUERY": FIND_QUERY,
    "SIMPLIFY_QUERY": SIMPLIFY_QUERY,
    "FACTOR_QUERY": FACTOR_QUERY,
    "PROVE_QUERY": PROVE_QUERY,
    "COMPARE_QUERY": COMPARE_QUERY,
    "COUNT_QUERY": COUNT_QUERY,
    "REDUCE_QUERY": REDUCE_QUERY,
    "CONVERT_QUERY": CONVERT_QUERY,
    "FORMAT_QUERY": FORMAT_QUERY,
    "SOLVE_FOR": SOLVE_FOR,
    "SOLVE_INEQUALITY_QUERY": SOLVE_INEQUALITY_QUERY,
    "SLOPE_THROUGH_QUERY": SLOPE_THROUGH_QUERY,
    "POINT_PAIR_CONNECTOR": POINT_PAIR_CONNECTOR,
    "SLOPE_INTERCEPT_QUERY": SLOPE_INTERCEPT_QUERY,
    "SLOPE_INTERCEPT_TARGET": SLOPE_INTERCEPT_TARGET,
    "LINE_EQUATION_QUERY": LINE_EQUATION_QUERY,
    "POINT_SLOPE_CONNECTOR": POINT_SLOPE_CONNECTOR,
    "SLOPE_GIVEN": SLOPE_GIVEN,
    "RELATION_QUERY": RELATION_QUERY,
    "RELATION_OPTIONS": RELATION_OPTIONS,
    "DOMAIN_QUERY": DOMAIN_QUERY,
    "INVERSE_QUERY": INVERSE_QUERY,
    "GEOMETRY_FIND_QUERY": GEOMETRY_FIND_QUERY,
    "GEOMETRY_DETERMINE_QUERY": GEOMETRY_DETERMINE_QUERY,
    "GEOMETRY_RECOVER_QUERY": GEOMETRY_RECOVER_QUERY,
    "GIVEN_IF": GIVEN_IF,
    "IN_TRIANGLE_ABC": IN_TRIANGLE_ABC,
}
