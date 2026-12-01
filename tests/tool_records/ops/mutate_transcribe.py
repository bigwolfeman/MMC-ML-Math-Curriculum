"""T-224: mutation log of the transcriber. Not a test module (no `test_` prefix).

Each mutation breaks one construct of `ops/transcribe.py` (or of the module
a 4th field names, for a rule the transcriber reads from `lane_spec`) in an
isolated copy of `src/olympiad_data` (a temporary directory, never the
working tree) and runs `tests/tool_records/ops/test_transcribe.py` against
the copy. A mutation is killed when that run fails. Every mutation must be
killed.

    OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= flock /tmp/olympiad-phaseB-local.lock \\
        ./.venv/bin/python tests/tool_records/ops/mutate_transcribe.py --out ignored/spec03/transcribe_mutations.md
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MODULE = Path("src/olympiad_data/tool_records/ops/transcribe.py")
TESTS = Path("tests/tool_records/ops/test_transcribe.py")
# W-READ: the prose-expression tests run beside them (mutations M83 onward)
TEST_FILES = (TESTS, Path("tests/tool_records/ops/test_transcribe_prose.py"),
              Path("tests/tool_records/ops/test_transcribe_opt_in.py"))  # W-READ2 (M106 onward)

# (id, construct, [(old, new), ...][, module]): each old text must occur exactly once in the module
# (default MODULE)
MUTATIONS = [
    ("M01", "U+2212 minus: drop the dash fold",
     [("    s = fold_dashes(text)\n    out, i, n, space", "    s = text\n    out, i, n, space")]),
    ("M02", "implicit multiplication: drop juxtaposition",
     [('            elif t.kind in _OPERAND_START or (t.kind == "bar" and self.abs_depth == 0):', "            elif False:")]),
    ("M03", "juxtaposed letters: two letters do not multiply",
     [('            elif t.kind in _OPERAND_START or (t.kind == "bar" and self.abs_depth == 0):',
       '            elif (t.kind in _OPERAND_START or (t.kind == "bar" and self.abs_depth == 0)) '
       'and not (t.kind == "let" and self.toks[self.i - 1].kind == "let"):')]),
    ("M04", "E read as Euler's number",
     [('        if t.val == "e" and self.euler:\n            self.applied.add("euler")\n            return Node("const", (), "E")',
       '        if (t.val == "e" and self.euler) or t.val == "E":\n            return Node("const", (), "E")')]),
    ("M05", "I read as the imaginary unit",
     [('        if t.val == "e" and self.euler:\n            self.applied.add("euler")\n            return Node("const", (), "E")',
       '        if t.val == "I":\n            return Node("const", (), "I")\n'
       '        if t.val == "e" and self.euler:\n            self.applied.add("euler")\n            return Node("const", (), "E")')]),
    # (W-READ2: `CONSTANTS` holds "I" since `imaginary=yes`, so M05 needs only the reading edit)
    ("M06", "superscript digits: ² read as 3",
     [('"²": "2"', '"²": "3"')]),
    ("M07", "\\frac: numerator and denominator swapped",
     [("        return num, self.braced()", "        den = self.braced()\n        return den, num")]),
    ("M08", "\\sqrt read as a cube root",
     [('            return Node("sqrt", (arg,)) if index is None', '            return Node("cbrt", (arg,)) if index is None')]),
    ("M09", "\\log_b: base and argument swapped",
     [('            return Node("log", (self.log_argument(), base))',
       '            arg = self.log_argument()\n            return Node("log", (base, arg))')]),
    ("M10", "|x|: the bars dropped",
     [('            return Node("abs", (inner,))', "            return inner")]),
    ("M11", "\\equiv \\pmod: the modulus dropped",
     [("            m = self.modulus()\n            return Node(\"cong\"", "            m = None\n            return Node(\"cong\"")]),
    ("M12", "thousands commas: never read as one number",
     [('_THOUSANDS = re.compile(r"[0-9]{1,3}(?:,[0-9]{3})+(?:\\.[0-9]+)?(?![0-9])")', '_THOUSANDS = re.compile(r"(?!x)x")')]),
    ("M13", "decimals printed as float literals (T-223)",
     [("            return _call(self.exact_ctor(), ast.Constant(node.text)), _EXACT",
       "            return ast.Constant(float(node.text)), _EXACT")]),
    ("M14", "mixed number read as a product",
     [('                raise Unreadable("number-before-frac", f"{t.val}\\\\frac with a non-numeral part")\n'
       '            return Node("mixed", (node, num, den))',
       '                raise Unreadable("number-before-frac", f"{t.val}\\\\frac with a non-numeral part")\n'
       '            return Node("mul", (node, Node("div", (num, den))))')]),
    ("M15", "numeral fraction a/b not atomic (lexpr precedence)",
     [('                self.i += 2\n                return Node("div", (node, den), "numeral")', "                pass")]),
    ("M16", "letter before ( read as a product without a declaration",
     [('            if self.functions is None:\n                raise Unreadable("letter-call", f"{t.val}(...): a call or a product")',
       '            if False:\n                raise Unreadable("letter-call", f"{t.val}(...): a call or a product")')]),
    ("M17", "e as a power base read as a letter without a declaration",
     [('            if t.val == "e" and self.euler is None and (self.at("op", "^") or self.at("sup")):', "            if False:")]),
    ("M18", "a/bc read by lexpr precedence",
     [('                if t.val == "/" and self._juxtaposition_next():', "                if False:")]),
    ("M19", "lone comma number in parentheses read as one number",
     [("    if node.paren:\n        raise", "    if False:\n        raise")]),
    ("M20", "negative integer power printed as Python int power (T-223)",
     [("            if e < 0:  # a Python int to a negative power is a float", "            if False:")]),
    ("M21", "int/int division printed as true division (T-223)",
     [("            if tx == _INT and ty == _INT:\n                return _call(self.exact_ctor(), x, y), _EXACT",
       "            if False:\n                return _call(self.exact_ctor(), x, y), _EXACT")]),
    ("M22", "verify: the numbers check off",
     [("    if got_numbers != want:", "    if False:")]),
    ("M23", "verify: the letters check off",
     [("    if sorted(read) != sorted(want_letters):", "    if False:")]),
    ("M24", "verify: the round-trip value check off",
     [("            elif _as_sympy(result) != value and", "            elif False and")]),
    ("M25", "verify: the canonical-print check off",
     [("            if reparsed != text:", "            if False:")]),
    ("M26", "verify: the float check off",
     [("            if _has_float(result):", "            if False:")]),
    ("M27", "constant assigned (π = 3.14) read as an equation",
     [('        if ops[0] == "=" and operands[0].kind == "const":', "        if False:")]),
    ("M28", "ellipsis not named",
     [('        if ch == "." and s.startswith("...", i):\n            raise Unreadable("ellipsis", f"at {i}")\n', "")]),
    ("M29", "subscript not named",
     [('            if self.at("sub"):\n                raise Unreadable("subscript"', '            if False:\n                raise Unreadable("subscript"')]),
    ("M30", "chain a < b < c read as its first relation",
     [('        return Node("chain", tuple(operands), " ".join(ops))', '        return Node("rel", (operands[0], operands[1]), ops[0])')]),
    ("M31", "= printed as Python == (structural equality)",
     [('        if self.style == "sympy" and op in {"=", "!="}:', "        if False:")]),
    ("M32", "comma in a call does not make it a call",
     [("        if not (comma or declared):", "        if not declared:")]),
    ("M33", "divisor_product=True ignored (a/bc read as (a/b)c)",
     [("                    while self.divisor_product and self._juxtaposition_next():",
       "                    while False and self._juxtaposition_next():")]),
    ("M34", "a word where an operand stands read as a syntax error, not named",
     [('        if k == "word":', '        if False:')]),    ("M35", "a letter power before ( read as a product without a declaration",
     [('        if node.kind == "pow" and node.args[0].kind in {"sym", "fn"} and self.at("lpar"):', "        if False:")]),
    ("M36", "a letter used as a function and a symbol not refused",
     [("        if both:  # `x(", "        if False:  # `x(")]),
    ("M37", "a bare function letter inside an expression not refused",
     [('    if node.kind == "fn" and not top:', "    if False:")]),    ("M38", "lexpr parity: any divergence excused as declared",
     [("    if span.declared and lexpr_like.residue is None and _same_value(lexpr_like.value, theirs):", "    if True:")]),
    ("M39", "lexpr parity: a divergence excused without a declaration applied",
     [("    if span.declared and lexpr_like.residue", "    if lexpr_like.residue")]),
    # T-225
    ("M40", "gcd/lcm: the argument comma not read as a separator",
     [("        if len(q.parts) > 1 and _call_arguments(question, q, mt.start(), mt.end()):", "        if False:")]),
    ("M41", "gcd/lcm: a comma number of three groups or with a leading zero split",
     [('    if len(groups) != 2 or any(len(g) > 1 and g[0] == "0" for g in groups):\n        return False',
       "    if False:\n        return False")]),
    ("M42", "gcd/lcm: a comma number split after any name (the call check off)",
     [("bool(_MULTI_ARG_CALL.search(question[max(0, start - 24): start]))", "True")]),
    ("M43", "pair: an undecided (a, b) read as a tuple",
     [('        if self.pairs is None:\n            raise Unreadable("pair-or-interval"',
       '        if False:\n            raise Unreadable("pair-or-interval"')]),
    ("M44", "pair: the prose cue `interval` ignored",
     [("        if whole and self.interval_cue:", "        if False:")]),
    ("M45", "pair: the prose cue applied to a pair that is not the whole span",
     [("whole=self.whole_group and depth_zero", "whole=True")]),
    ("M46", "pair: a declared interval read as a tuple",
     [('        return Node("interval" if self.pairs == "interval" else "tuple", items)', '        return Node("tuple", items)')]),
    ("M47", "interval: an open interval printed as a closed one",
     [('ctor = "sympy.Interval" if node.text == "closed" else "sympy.Interval.open"', 'ctor = "sympy.Interval"')]),
    ("M48", "\\max of one argument read as sympy.Max (W-TR: the paren form)",
     [('            if len(args) >= 2 and not arg:\n                return Node("minmax", tuple(args), t.val)',
       '            if not arg:\n                return Node("minmax", tuple(args), t.val)')]),
    ("M49", "\\max valued as Min",
     [("        return getattr(sp, node.text)(*[value_of(x) for x in a])",
       '        return getattr(sp, {"Max": "Min", "Min": "Max"}[node.text])(*[value_of(x) for x in a])'),
      ('            return _call(f"sympy.{node.text}", *[self.py(x)[0] for x in a]), _SYM',
       '            return _call(f"sympy.{ {\'Max\': \'Min\', \'Min\': \'Max\'}[node.text]}", *[self.py(x)[0] for x in a]), _SYM')]),
    ("M50", "\\max without parentheses read as sympy.Max of what follows",
     [('        return self._extremum(name, self.expr())', '        return Node("minmax", (self.power(),), t.val)')]),
    ("M51", "\\Pi_ projection not named",
     [('                if name == "Pi" and s[i + m.end(): i + m.end() + 1] == "_":', "                if False:")]),
    ("M52", "letters check: keyword letters removed although the vN reader already skips them",
     [("    if not _vn_reads_keywords_as_words():  # a keyword", "    if True:  # a keyword")]),
    ("M53", "lane_spec: a prose hyphen read as a minus sign (sN)",
     [("    if _is_prose_hyphen(text, i):\n        return False\n    j = i - 1", "    j = i - 1")],
     "src/olympiad_data/tool_records/lane_spec.py"),
    ("M54", "lane_spec: a prose hyphen read as a coefficient minus (cN)",
     [("q[j] in _MINUS_GLYPHS and not _is_prose_hyphen(q, j))", "q[j] in _MINUS_GLYPHS)")],
     "src/olympiad_data/tool_records/lane_spec.py"),
    ("M55", "lane_spec: U+2212 after a word read as a hyphen",
     [('    if text[i] != "-" or not text[i + 1: i + 2].isdigit()', "    if not text[i + 1: i + 2].isdigit()")],
     "src/olympiad_data/tool_records/lane_spec.py"),
    # W-56 (T-602): 6.11.1 symbolic constants
    ("M56", "φ read as the golden ratio without the declaration",
     [('        if t.val == "φ" and self.golden:', '        if t.val == "φ":')]),
    ("M57", "a declared golden φ read as a letter",
     [('        if t.val == "φ" and self.golden:', '        if False:')]),
    ("M58", "the golden ratio printed as Euler's number",
     [('CONSTANTS = {"pi": "pi", "E": "E", "GoldenRatio": "GoldenRatio", "I": "I"}',
       'CONSTANTS = {"pi": "pi", "E": "E", "GoldenRatio": "E", "I": "I"}')]),
    # W-TR (T-608): the extremum atom, sets, intervals, membership, set-builder, placement, and two gate crashes
    ("M59", "extremum: \\arg\\max read as \\max",
     [('        name = ("arg" if arg else "") + t.val.lower()', '        name = t.val.lower()')]),
    ("M60", "extremum: \\min read as \\max",
     [('        name = ("arg" if arg else "") + t.val.lower()', '        name = ("arg" if arg else "") + "max"')]),
    ("M61", "extremum: a relation accepted as the objective",
     [("        if operand.kind in _NOT_OPERAND:", "        if False:")]),
    ("M62", "set: a brace with a comma read as a group",
     [("        if not semi and (comma or after_eq):", "        if not semi and after_eq:")]),
    ("M63", "set: a brace right after `=` read as a group (D={4} as D = 4)",
     [("        if not semi and (comma or after_eq):", "        if not semi and comma:")]),
    ("M64", "set: items not in question order",
     [('        return Node("finiteset", tuple(items))', '        return Node("finiteset", tuple(reversed(items)))')]),
    ("M65", "set: a thousands number inside a set read as one number",
     [('            if tok.kind == "num" and tok.comma:\n                raise Unreadable("comma-run"',
       '            if False:\n                raise Unreadable("comma-run"')]),
    ("M66", "set: a lone thousands number in braces read as one number",
     [('            raise Unreadable("comma-run", "a lone comma number in braces: one number or a set of two")', '            pass')]),
    ("M67", "named set: `D = S` read as an equation",
     [('        if ops == ["="] and operands[0].kind == "sym" and operands[1].kind in _SET_KINDS:', '        if False:')]),
    ("M68", "membership: the set after \\in read as a group",
     [('        if t is not None and t.kind == "lbrace":\n            return self.set_items("lbrace", "rbrace")',
       '        if t is not None and t.kind == "lbrace":\n            return self.brace()')]),
    ("M69", "membership: printed as an equation",
     [('            return _call("sympy.Contains", self.py(a[0])[0], self.py(a[1])[0]), _BOOL',
       '            return _call("sympy.Eq", self.py(a[0])[0], self.py(a[1])[0]), _BOOL')]),
    ("M70", "closed interval: valued and printed as an open one",
     [('        return Node("interval", tuple(items), "closed")\n        if self.pairs != "interval":',
       '        return Node("interval", tuple(items))\n        if self.pairs != "interval":')]),
    ("M71", "bracket pair: an undecided [a, b] read as a closed interval",
     [('        if self.pairs != "interval":\n            raise Unreadable("pair-or-interval"', '        if False:\n            raise Unreadable("pair-or-interval"')]),
    ("M72", "bracket pair: the prose cue `interval` ignored",
     [("        if member or (whole and self.interval_cue):", "        if member:")]),
    ("M73", "bracket pair: the membership `x \\in [a, b]` does not decide an interval",
     [("        if member or (whole and self.interval_cue):", "        if whole and self.interval_cue:")]),
    ("M74", "bracket: a list of three items read as an interval",
     [('        if len(items) != 2:\n            raise Unreadable("bracket-list"', '        if False:\n            raise Unreadable("bracket-list"')]),
    ("M75", "set-builder: the conditions joined by `or`",
     [('conds[0] if len(conds) == 1 else Node("and", tuple(conds))', 'conds[0] if len(conds) == 1 else Node("or", tuple(conds))')]),
    ("M76", "set-builder: a condition that is no relation accepted",
     [('                    if c.kind not in {"rel", "chain", "or", "and"}:', "                    if False:")]),
    ("M77", "set-builder: the bound letter not read as a question letter",
     [("                var = self.letter(self.take(\"let\"))", "                var = Node(\"sym\", (), self.take(\"let\").val)")]),
    ("M78", "escaped brace: a malformed one named `syntax`, not `set-brace`",
     [("            if exc.construct != \"syntax\":\n                raise", "            if True:\n                raise")]),
    ("M79", "colon: read outside a set-builder",
     [('"?": ("qmark", ""), "%": ("pct", ""),', '"?": ("qmark", ""), "%": ("pct", ""), ":": ("colon", ":"),')]),
    ("M80", "placement: a set, an extremum or a parts relation accepted inside an expression",
     [("        _placement(root)\n", "")]),
    ("M81", "placement: a congruence, divisibility or blank relation accepted inside a list",
     [("        if n.kind in _PARTS_KINDS:\n            raise", "        if False:\n            raise")]),
    ("M82", "gate detail: a huge value printed (Python's 4300-digit str limit)",
     [('    if isinstance(v, sp.Rational) and max(abs(v.p), v.q).bit_length() > 4000:', '    if False:')]),
    # W-READ: the prose-expression reference `eN` (tests: test_transcribe_prose.py)
    ("M83", "prose: function heads not read",
     [("    for m in _PROSE_FUNCTION.finditer(question):\n", "    for m in _PROSE_FUNCTION.finditer(\"\"):\n")]),
    ("M84", "prose end: `, ` does not end the expression",
     [("                return i, None\n            if ch == \".\"", "                pass\n            if ch == \".\"")]),
    ("M85", "prose end: a `.` before a digit ends the expression",
     [("            if ch == \".\" and not question[i + 1: i + 2].isdigit():", "            if ch == \".\":")]),
    ("M86", "prose end: a comma before a non-space read as an end, not residue",
     [("                if nxt not in (\"\", \" \", \"\\n\", \"\\t\"):", "                if False:")]),
    ("M87", "prose end: a `$` inside the run not residue",
     [("        if ch == \"$\":\n            return i, (\"prose-end\"", "        if False:\n            return i, (\"prose-end\"")]),
    ("M88", "prose end: a bracket opened before the head does not end it",
     [("            if depth == 0:\n                return i, None\n            depth -= 1", "            depth -= 1")]),
    ("M89", "prose: a word not residue",
     [("        if word:\n            raise Unreadable(\"prose-word\"", "        if False:\n            raise Unreadable(\"prose-word\"")]),
    ("M90", "prose: a letter other than the head's variable accepted",
     [("        if foreign:\n            raise Unreadable(\"prose-letter\"", "        if False:\n            raise Unreadable(\"prose-letter\"")]),
    ("M91", "prose: a relation accepted as an expression",
     [("        if span.kind != \"Expr\":\n            raise Unreadable(\"prose-not-expression\"",
       "        if False:\n            raise Unreadable(\"prose-not-expression\"")]),
    ("M92", "prose: an empty run not residue",
     [("        if not text:\n            raise Unreadable(\"prose-empty\"", "        if False:\n            raise Unreadable(\"prose-empty\"")]),
    ("M93", "prose: a function named by its variable accepted",
     [("        if head == \"function\" and name == variable:", "        if False:")]),
    ("M94", "prose integral: the head read without `dx`",
     [("        if d is None:\n            continue  # no `dx`", "        if d is None:\n            d = re.match(\"(x)\", \"x\")  # no `dx`")]),
    ("M95", "prose integral: a bound with a letter accepted",
     [("            if b.residue is not None or b.letters or b.kind != \"Expr\":", "            if b.residue is not None or b.kind != \"Expr\":")]),
    ("M96", "prose: a bracket value read as a prose expression",
     [("        if question.startswith(_STRUCTURE_OPENERS, start) or _is_formula_value", "        if _is_formula_value")]),
    ("M97", "prose: a formula value read as a prose expression",
     [(" or _is_formula_value(question, m.group(1), m.end()):", ":")]),
    ("M98", "prose: a head inside an earlier expression read again",
     [("        if item[0] < covered:\n            continue", "        if False:\n            continue")]),
    ("M99", "prose: heads inside `$...$` spans read",
     [("        return any(a <= i < b for a, b in inside)", "        return False")]),
    ("M100", "prose: `2p(x)=` (a letter or digit before the name) read as a head",
     [("_PROSE_FUNCTION = re.compile(r\"(?<![\\w\\\\′'])(\"", "_PROSE_FUNCTION = re.compile(r\"(?<![\\\\′'])(\"")]),
    ("M101", "prose: `x==3` read as a value head",
     [("_PROSE_VALUE = re.compile(r\"(?<![\\w\\\\′'.])(\" + _PROSE_LETTER + r\"[0-9]*)\\s*=(?!=)\")",
       "_PROSE_VALUE = re.compile(r\"(?<![\\w\\\\′'.])(\" + _PROSE_LETTER + r\"[0-9]*)\\s*=\")")]),
    ("M102", "prose: `e` references not resolved",
     [('_REF = re.compile(r"([mnvdfe])([1-9]\\d*)")', '_REF = re.compile(r"([mnvdf])([1-9]\\d*)")')]),
    ("M103", "prose: spans not verified",
     [("    return tuple(_prose_atom(f\"e{i}\", question, item, decl, verify)", "    return tuple(_prose_atom(f\"e{i}\", question, item, decl, False)")]),
    ("M104", "prose: the head's name and variable swapped",
     [('    tags = {"head": head, "name": name, "variable": variable}', '    tags = {"head": head, "name": variable, "variable": name}')]),
    ("M105", "prose: integral bounds swapped",
     [("        found.append((m.start(), \"integral\", \"\", d.group(1), m.end(), close, (m.group(1), m.group(2)), None))",
       "        found.append((m.start(), \"integral\", \"\", d.group(1), m.end(), close, (m.group(2), m.group(1)), None))")]),
    # W-READ2: `imaginary=yes`, the opt-in prose heads and a function's domain (tests: test_transcribe_opt_in.py)
    ("M106", "imaginary: a declared `i` read as a letter",
     [("        if t.val == \"i\" and self.imaginary:\n", "        if False:\n")]),
    ("M107", "imaginary: an undeclared `i` read as the imaginary unit",
     [("        if t.val == \"i\" and self.imaginary:\n", "        if t.val == \"i\":\n")]),
    ("M108", "imaginary: the declared unit counted as a foreign prose letter",
     [("        unit = {\"i\"} if \"imaginary\" in span.declared else set()", "        unit = set()")]),
    ("M109", "imaginary: the unit excuses every letter of a value",
     [("        unit = {\"i\"} if \"imaginary\" in span.declared else set()",
       "        unit = set(span.letters) if \"imaginary\" in span.declared else set()")]),
    ("M110", "sequence: a declared sequence head not read",
     [("    if \"sequence\" in extra:\n", "    if False:\n")]),
    ("M111", "sequence: a sequence head read without the declaration",
     [("    if \"sequence\" in extra:\n", "    if True:\n")]),
    ("M112", "sequence: a sequence named by its index accepted",
     [("        if head == \"sequence\" and name == variable:", "        if False:")]),
    ("M113", "sequence: a letter before the name accepted (`xa_n=`)",
     [("_PROSE_SEQUENCE = re.compile(r\"(?<![\\w\\\\′'])(\"", "_PROSE_SEQUENCE = re.compile(r\"(?<![\\\\′'])(\"")]),
    ("M114", "bare: a declared bare expression not read",
     [("    if \"bare\" in extra:\n", "    if False:\n")]),
    ("M115", "bare: a bare expression read without the declaration",
     [("    if \"bare\" in extra:\n", "    if True:\n")]),
    ("M116", "bare: a numeral before the letter accepted (`2x²`)",
     [("_PROSE_BARE = re.compile(r\"(?<![\\w\\\\′'^_(])(\"", "_PROSE_BARE = re.compile(r\"(?<![\\\\′'^_(])(\"")]),
    ("M117", "bare: a letter with no power starts one",
     [("+ r\")(?=[²³⁴⁵⁶⁷⁸⁹^])\")", "+ r\")\")")]),
    ("M118", "domain: a run ending in `on [a,b]` not split",
     [("        d = _PROSE_DOMAIN.fullmatch(text)\n", "        d = None\n")]),
    ("M119", "domain: a run split when an end has a letter",
     [("        if ends and all(b.residue is None and not b.letters and b.kind == \"Expr\" for b in ends):",
       "        if ends and all(b.residue is None and b.kind == \"Expr\" for b in ends):")]),
    ("M120", "domain: the two ends swapped",
     [("        ends = d and tuple(read_span(ref, d.group(k), 0, 0, decl, verify) for k in (\"a\", \"b\"))",
       "        ends = d and tuple(read_span(ref, d.group(k), 0, 0, decl, verify) for k in (\"b\", \"a\"))")]),
    ("M121", "domain: the expression keeps ` on [a,b]` when split",
     [("            text, end, domain = d.group(\"e\"), start + d.end(\"e\"), tuple(Term(b.node) for b in ends)",
       "            domain = tuple(Term(b.node) for b in ends)")]),
    ("M122", "declare: `prose=` accepts a head the reader does not have",
     [("all(h in PROSE_HEADS for h in heads):", "all(isinstance(h, str) for h in heads):")],
     "src/olympiad_data/tool_records/lane_spec.py"),
]


def apply(text: str, edits: list) -> str:
    for old, new in edits:
        n = text.count(old)
        if n != 1:
            raise SystemExit(f"mutation text occurs {n} times, not once: {old[:80]!r}")
        text = text.replace(old, new)
    return text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="", help="comma-separated mutation ids")
    args = ap.parse_args()
    only = set(args.only.split(",")) if args.only else None
    rows = []
    with tempfile.TemporaryDirectory(prefix="transcribe-mut-") as tmp:
        tmp = Path(tmp)
        shutil.copytree(ROOT / "src" / "olympiad_data", tmp / "src" / "olympiad_data",
                        ignore=shutil.ignore_patterns("__pycache__"))
        (tmp / "tests" / "tool_records" / "ops").mkdir(parents=True)
        shutil.copy(ROOT / "tests" / "conftest.py", tmp / "tests" / "conftest.py")
        for t in TEST_FILES:
            shutil.copy(ROOT / t, tmp / t)
        base = subprocess.run([sys.executable, "-m", "pytest", *map(str, TEST_FILES), "-q", "-p", "no:cacheprovider"],
                              cwd=tmp, capture_output=True, text=True)
        base_line = (base.stdout.strip().splitlines() or ["(no output)"])[-1]
        if base.returncode != 0:
            print(base.stdout[-3000:])
            raise SystemExit(f"the unmutated copy fails its tests: {base_line}")
        originals = {}
        for mid, construct, edits, *module in MUTATIONS:
            if only and mid not in only:
                continue
            target = Path(module[0]) if module else MODULE
            original = originals.setdefault(target, (ROOT / target).read_text())
            (tmp / target).write_text(apply(original, edits))
            t0 = time.time()
            r = subprocess.run([sys.executable, "-m", "pytest", *map(str, TEST_FILES), "-q", "-x", "-p", "no:cacheprovider"],
                               cwd=tmp, capture_output=True, text=True)
            failed = [ln.split(" - ")[0].replace("FAILED ", "") for ln in r.stdout.splitlines() if ln.startswith("FAILED")]
            killed = r.returncode != 0
            rows.append((mid, construct, "killed" if killed else "SURVIVED", failed[0] if failed else "", round(time.time() - t0)))
            print(f"{mid} {'killed' if killed else 'SURVIVED'}  {construct}  {failed[0] if failed else ''}", flush=True)
            (tmp / target).write_text(original)
    killed = sum(r[2] == "killed" for r in rows)
    lines = ["# Transcriber mutation log (T-224)", "",
             f"Module: `{MODULE}` (and `lane_spec.py` where named); tests: {', '.join(f'`{t}`' for t in TEST_FILES)}; each mutation in an isolated "
             "copy of `src/olympiad_data`.",
             f"Unmutated copy: {base_line}", "",
             f"**{killed} of {len(rows)} killed.**", "",
             "| id | construct broken | result | first failing test | s |", "|---|---|---|---|---|"]
    lines += [f"| {a} | {b} | {c} | `{d}` | {e} |" for a, b, c, d, e in rows]
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text("\n".join(lines) + "\n")
    print(f"{killed} of {len(rows)} killed; wrote {args.out}")
    return 0 if killed == len(rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
