# Trace family: algebra.advanced exponents and logarithms (band 6)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L6A); the lanes of the diversity generators added at v2.3 (2026-09-28, lane leaf W2A). `lint_records.py --jobs 2` over the seven L6A band-6 files and quadratic.md: SUMMARY PASS (v2 rules), 126 admissible records pass, 49 beside exemplars pass, 0 violations (2026-09-27).

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6A (bands 2-6 wave, band 6 part A). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

This family answers with **a number or a monomial**. The question is an expression, and the program prints it: plain Python for number-only exponent questions, sympy for variables and logarithms (`sympy.log(value, base)`), and `sympy.solve` for 6.10.3.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 6.9.1 | Exponent product and quotient rules | `alg_exp_prod_quot` (algebra/algebra_advanced.py:951) | numbers or one variable, × and ÷ of powers |
| 6.9.2 | Power, zero and negative exponents | `alg_exp_power_zero_neg` (algebra/algebra_advanced.py:1046) | `(x^a)^b`, `(c x^a)^0`, `c x^{−a}` |
| 6.9.3 | Mixed exponent rules | `alg_exp_mixed` (algebra/algebra_advanced.py:1138) | two variables or a product then quotient |
| 6.9.4 | Large powers | `alg_exp_lg` (algebra/algebra_advanced.py:1238) | an integer power of an integer |
| 6.10.1 | Logarithm of a power | `alg_log_basic` (algebra/algebra_advanced.py:1315) | `\log_{b}(b^k)` |
| 6.10.2 | Logarithm rules | `alg_log_properties` (algebra/algebra_advanced.py:1372) | product, quotient and power rules with one base |
| 6.10.3 | Logarithm equations | `alg_log_equations` (algebra/algebra_advanced.py:1478) | `\log_{b}(ax + c) = k` |

`algebra/algebra_advanced.py` registers 25 band-6 substages. They are split over five family files by the shape of the tool program: [algebra-advanced-polynomials.md](algebra-advanced-polynomials.md) (6.1.4, 6.1.5, 6.4.1-6.4.3), [algebra-advanced-rational.md](algebra-advanced-rational.md) (6.7.1-6.8.3), [algebra-advanced-exponents-logs.md](algebra-advanced-exponents-logs.md) (6.9.1-6.10.3), [algebra-advanced-radicals.md](algebra-advanced-radicals.md) (6.11.1-6.11.4) and [algebra-advanced-inequalities.md](algebra-advanced-inequalities.md) (6.12.1-6.12.3). Each coverage block lists its `stages:`.

Each of these substages also registers two diversity generators. Training assigns each sample a generator by `rng.choice(GeneratorRegistry.for_stage(stage))` (`datasets/shard_manager.py`), and the tool path, the linter and admission draw every generator too (STYLE.md §6.5). Until 2026-09-27 the tool path drew only the first registered name, and this file said so; that was a tool bug, not training's behaviour. A substage has one coverage block, in the file of its generator 0's module (L77), so the diversity lanes are in the coverage block below, and their lane blocks follow each substage's own lane in §5.

| substage | generator a (lanes) | generator b (lanes) | source |
|---|---|---|---|
| 6.9.1-6.9.4 | `exp_diversity_a_<id>` (product_rule, power_of_power, negative_exponent, minus_one_base) | `exp_diversity_b_<id>` (quotient_rule, zero_exponent, one_base, boundary_power) | `_Stage6ExponentDiversityGenerator` (algebra/exponents.py:308, registered at :790); one regime of bases, exponents and addends per substage (:270-305) |
| 6.10.1-6.10.3 | `log_diversity_a_<id>` (log_one, log_fraction, product_rule, power_rule, change_of_base) | `log_diversity_b_<id>` (log_base, log_boundary_1000, quotient_rule, affine_domain, log_equation) | `_Stage6LogDiversityGenerator` (algebra/logarithms.py:282, registered at :543); log argument ceiling `_LOG_ARGUMENT_CEILING` (:165) |

Every diversity question names its lane in prose (`Simplify product-rule $3^{2} \cdot 3^{6}$`). Naming the technique is allowed (the question fixes the procedure); the label `log-boundary-1000` also carries a number that is no given (§8 B-11).

Coverage (every lane of every generator the substage registers, over seeds 1-400, STYLE.md §6.5):

```coverage
module: algebra/algebra_advanced.py
stages: 6.9.1 6.9.2 6.9.3 6.9.4 6.10.1 6.10.2 6.10.3
stage | lane | tool | status | note
6.9.1 | exp_prod_quot | python | record | the DSL answer `y^{0}` is not simplified to 1 in 15/400 draws (§8 B-4); degenerate: a response numeral over 5 digits (the one-step cap), 14/400 draws (maintainer ruling W2)
6.9.1 | minus_one_base | python | record |
6.9.1 | negative_exponent | python | record |
6.9.1 | power_of_power | python | none | no Python lane (W-LIBFIRST, 2026-11-07, DESIGN-GUIDE N-171): the answer is the power b^k, and no library call applies an exponent rule to a numeric base and keeps the power (`sympy.powsimp`, `powdenest`, `simplify` all evaluate `3**2*3**6` to 6561). The retired op `power_rule` did the rule by hand in the exponent (`sympy.Pow(3, 2 + 6, evaluate=False)`) or computed the value and read the exponent back (`sympy.multiplicity`): `Pow(..., evaluate=False)` printed, it did not compute. The DSL pass teaches the rule.
6.9.1 | product_rule | python | none | no Python lane (W-LIBFIRST, 2026-11-07, DESIGN-GUIDE N-171): the answer is the power b^k, and no library call applies an exponent rule to a numeric base and keeps the power (`sympy.powsimp`, `powdenest`, `simplify` all evaluate `3**2*3**6` to 6561). The retired op `power_rule` did the rule by hand in the exponent (`sympy.Pow(3, 2 + 6, evaluate=False)`) or computed the value and read the exponent back (`sympy.multiplicity`): `Pow(..., evaluate=False)` printed, it did not compute. The DSL pass teaches the rule.
6.9.1 | boundary_power | python | record |
6.9.1 | one_base | python | record |
6.9.1 | quotient_rule | python | none | no Python lane (W-LIBFIRST, 2026-11-07, DESIGN-GUIDE N-171): the answer is the power b^k, and no library call applies an exponent rule to a numeric base and keeps the power (`sympy.powsimp`, `powdenest`, `simplify` all evaluate `3**2*3**6` to 6561). The retired op `power_rule` did the rule by hand in the exponent (`sympy.Pow(3, 2 + 6, evaluate=False)`) or computed the value and read the exponent back (`sympy.multiplicity`): `Pow(..., evaluate=False)` printed, it did not compute. The DSL pass teaches the rule.
6.9.1 | zero_exponent | python | record |
6.9.2 | exp_power_zero_neg | python | record | degenerate: `(…)^0`, the answer is 1 by the wording, 64/400 draws of seeds 1-400 (141/800 of 401-1200) (§8 B-1)
6.9.2 | minus_one_base | python | beside | §8 B-7: DUPLICATE of 6.9.1 minus_one_base, the same instance at every seed (303/303 draws of seeds 1-1200)
6.9.2 | negative_exponent | python | record |
6.9.2 | power_of_power | python | none | no Python lane (W-LIBFIRST, 2026-11-07, DESIGN-GUIDE N-171): the answer is the power b^k, and no library call applies an exponent rule to a numeric base and keeps the power (`sympy.powsimp`, `powdenest`, `simplify` all evaluate `3**2*3**6` to 6561). The retired op `power_rule` did the rule by hand in the exponent (`sympy.Pow(3, 2 + 6, evaluate=False)`) or computed the value and read the exponent back (`sympy.multiplicity`): `Pow(..., evaluate=False)` printed, it did not compute. The DSL pass teaches the rule.
6.9.2 | product_rule | python | none | no Python lane (W-LIBFIRST, 2026-11-07, DESIGN-GUIDE N-171): the answer is the power b^k, and no library call applies an exponent rule to a numeric base and keeps the power (`sympy.powsimp`, `powdenest`, `simplify` all evaluate `3**2*3**6` to 6561). The retired op `power_rule` did the rule by hand in the exponent (`sympy.Pow(3, 2 + 6, evaluate=False)`) or computed the value and read the exponent back (`sympy.multiplicity`): `Pow(..., evaluate=False)` printed, it did not compute. The DSL pass teaches the rule.
6.9.2 | boundary_power | python | record |
6.9.2 | one_base | python | beside | §8 B-7: DUPLICATE of 6.9.1 one_base, the same instance at every seed (298/298 draws of seeds 1-1200)
6.9.2 | quotient_rule | python | none | no Python lane (W-LIBFIRST, 2026-11-07, DESIGN-GUIDE N-171): the answer is the power b^k, and no library call applies an exponent rule to a numeric base and keeps the power (`sympy.powsimp`, `powdenest`, `simplify` all evaluate `3**2*3**6` to 6561). The retired op `power_rule` did the rule by hand in the exponent (`sympy.Pow(3, 2 + 6, evaluate=False)`) or computed the value and read the exponent back (`sympy.multiplicity`): `Pow(..., evaluate=False)` printed, it did not compute. The DSL pass teaches the rule.
6.9.2 | zero_exponent | python | record |
6.9.3 | exp_mixed | python | record |
6.9.3 | minus_one_base | python | record |
6.9.3 | negative_exponent | python | record |
6.9.3 | power_of_power | python | none | no Python lane (W-LIBFIRST, 2026-11-07, DESIGN-GUIDE N-171): the answer is the power b^k, and no library call applies an exponent rule to a numeric base and keeps the power (`sympy.powsimp`, `powdenest`, `simplify` all evaluate `3**2*3**6` to 6561). The retired op `power_rule` did the rule by hand in the exponent (`sympy.Pow(3, 2 + 6, evaluate=False)`) or computed the value and read the exponent back (`sympy.multiplicity`): `Pow(..., evaluate=False)` printed, it did not compute. The DSL pass teaches the rule.
6.9.3 | product_rule | python | none | no Python lane (W-LIBFIRST, 2026-11-07, DESIGN-GUIDE N-171): the answer is the power b^k, and no library call applies an exponent rule to a numeric base and keeps the power (`sympy.powsimp`, `powdenest`, `simplify` all evaluate `3**2*3**6` to 6561). The retired op `power_rule` did the rule by hand in the exponent (`sympy.Pow(3, 2 + 6, evaluate=False)`) or computed the value and read the exponent back (`sympy.multiplicity`): `Pow(..., evaluate=False)` printed, it did not compute. The DSL pass teaches the rule.
6.9.3 | boundary_power | python | record |
6.9.3 | one_base | python | record |
6.9.3 | quotient_rule | python | none | no Python lane (W-LIBFIRST, 2026-11-07, DESIGN-GUIDE N-171): the answer is the power b^k, and no library call applies an exponent rule to a numeric base and keeps the power (`sympy.powsimp`, `powdenest`, `simplify` all evaluate `3**2*3**6` to 6561). The retired op `power_rule` did the rule by hand in the exponent (`sympy.Pow(3, 2 + 6, evaluate=False)`) or computed the value and read the exponent back (`sympy.multiplicity`): `Pow(..., evaluate=False)` printed, it did not compute. The DSL pass teaches the rule.
6.9.3 | zero_exponent | python | record |
6.9.4 | exp_lg | python | record | degenerate: a response numeral over 5 digits (the one-step cap), 143/400 draws (maintainer ruling W2)
6.9.4 | minus_one_base | python | record |
6.9.4 | negative_exponent | python | record | degenerate: a response numeral over 5 digits (the one-step cap), 12/97 draws (maintainer ruling W2)
6.9.4 | power_of_power | python | none | no Python lane (W-LIBFIRST, 2026-11-07, DESIGN-GUIDE N-171): the answer is the power b^k, and no library call applies an exponent rule to a numeric base and keeps the power (`sympy.powsimp`, `powdenest`, `simplify` all evaluate `3**2*3**6` to 6561). The retired op `power_rule` did the rule by hand in the exponent (`sympy.Pow(3, 2 + 6, evaluate=False)`) or computed the value and read the exponent back (`sympy.multiplicity`): `Pow(..., evaluate=False)` printed, it did not compute. The DSL pass teaches the rule.
6.9.4 | product_rule | python | none | no Python lane (W-LIBFIRST, 2026-11-07, DESIGN-GUIDE N-171): the answer is the power b^k, and no library call applies an exponent rule to a numeric base and keeps the power (`sympy.powsimp`, `powdenest`, `simplify` all evaluate `3**2*3**6` to 6561). The retired op `power_rule` did the rule by hand in the exponent (`sympy.Pow(3, 2 + 6, evaluate=False)`) or computed the value and read the exponent back (`sympy.multiplicity`): `Pow(..., evaluate=False)` printed, it did not compute. The DSL pass teaches the rule.
6.9.4 | boundary_power | python | record | degenerate: a response numeral over 5 digits (the one-step cap), 32/94 draws (maintainer ruling W2)
6.9.4 | one_base | python | record |
6.9.4 | quotient_rule | python | none | no Python lane (W-LIBFIRST, 2026-11-07, DESIGN-GUIDE N-171): the answer is the power b^k, and no library call applies an exponent rule to a numeric base and keeps the power (`sympy.powsimp`, `powdenest`, `simplify` all evaluate `3**2*3**6` to 6561). The retired op `power_rule` did the rule by hand in the exponent (`sympy.Pow(3, 2 + 6, evaluate=False)`) or computed the value and read the exponent back (`sympy.multiplicity`): `Pow(..., evaluate=False)` printed, it did not compute. The DSL pass teaches the rule.
6.9.4 | zero_exponent | python | record |
6.10.1 | log_basic | python | record | degenerate: `\log_{b}(b)`, the answer is 1 by the wording, 70/400 draws of seeds 1-400 (130/800 of 401-1200) (§8 B-2); 6 distinct answers in 400 draws (§8 B-5)
6.10.1 | change_of_base | python | record |
6.10.1 | log_fraction | python | record | degenerate: `\log_{b}\frac{1}{b}`, the answer is −1 by the structure, 17/81 draws of seeds 1-400 (§8 B-10)
6.10.1 | log_one | python | none | §8 B-9: constant, every answer is 0 by the wording `\log_{b}1` (252/252 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2)
6.10.1 | power_rule | python | record |
6.10.1 | product_rule | python | record |
6.10.1 | affine_domain | python | record |
6.10.1 | log_base | python | none | §8 B-9: constant, every answer is 1 by the wording `\log_{b}b` (252/252 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2)
6.10.1 | log_boundary_1000 | python | record | wording: the `1000` of the lane label `log-boundary-1000` (§8 B-11)
6.10.1 | log_equation | python | record |
6.10.1 | quotient_rule | python | record |
6.10.2 | log_properties | python | record | 19 distinct answers in 400 draws (§8 B-5)
6.10.2 | change_of_base | python | beside | §8 B-8: DUPLICATE of 6.10.1 change_of_base, the same instance at every seed (244/244 draws of seeds 1-1200)
6.10.2 | log_fraction | python | beside | §8 B-8: DUPLICATE of 6.10.1 log_fraction, the same instance at every seed (234/234 draws of seeds 1-1200)
6.10.2 | log_one | python | none | §8 B-9: constant, every answer is 0 by the wording `\log_{b}1` (252/252 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2)
6.10.2 | power_rule | python | beside | §8 B-8: DUPLICATE of 6.10.1 power_rule, the same instance at every seed (246/246 draws of seeds 1-1200)
6.10.2 | product_rule | python | beside | §8 B-8: DUPLICATE of 6.10.1 product_rule, the same instance at every seed (224/224 draws of seeds 1-1200)
6.10.2 | affine_domain | python | beside | §8 B-8: DUPLICATE of 6.10.1 affine_domain, the same instance at every seed (246/246 draws of seeds 1-1200)
6.10.2 | log_base | python | none | §8 B-9: constant, every answer is 1 by the wording `\log_{b}b` (252/252 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2)
6.10.2 | log_boundary_1000 | python | beside | §8 B-8: DUPLICATE of 6.10.1 log_boundary_1000, the same instance at every seed (234/234 draws of seeds 1-1200)
6.10.2 | log_equation | python | beside | §8 B-8: DUPLICATE of 6.10.1 log_equation, the same instance at every seed (244/244 draws of seeds 1-1200)
6.10.2 | quotient_rule | python | beside | §8 B-8: DUPLICATE of 6.10.1 quotient_rule, the same instance at every seed (224/224 draws of seeds 1-1200)
6.10.3 | log_equations | python | record | degenerate: `\log_{b}(x) = 1`, the answer is b, 38/400 draws of seeds 1-400 (77/800 of 401-1200) (§8 B-3)
6.10.3 | change_of_base | python | record |
6.10.3 | log_fraction | python | record | degenerate: `\log_{b}\frac{1}{b}`, the answer is −1 by the structure, 7/81 draws of seeds 1-400 (§8 B-10)
6.10.3 | log_one | python | none | §8 B-9: constant, every answer is 0 by the wording `\log_{b}1` (252/252 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2)
6.10.3 | power_rule | python | record |
6.10.3 | product_rule | python | record |
6.10.3 | affine_domain | python | record |
6.10.3 | log_base | python | none | §8 B-9: constant, every answer is 1 by the wording `\log_{b}b` (252/252 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2)
6.10.3 | log_boundary_1000 | python | record | wording: the `1000` of the lane label `log-boundary-1000` (§8 B-11)
6.10.3 | log_equation | python | record | degenerate: a response numeral over 5 digits (the one-step cap), 50/79 draws (maintainer ruling W2)
6.10.3 | quotient_rule | python | record |
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 6.10.3 --seeds 1`:

```text
===== seed 1  tokens 56  answer '6'
Determine the value satisfying $\log_{6}(x) = 1$.
<|S|>
<|0|> $\log_{6}(x) = 1$
<|1|> $x = 6^1$
<|2|> $x = 6$
<|/S|>
<|A|>
6
<|/A|>
```

## 4. Instance and IR

```text
facts:     bases, exponents, coefficients (int)
relations: r0 := the exponent or logarithm expression, or log_b(ax + c) = k
query:     r0 simplified; the root x for 6.10.3
answer_type: expr (6.9.1-6.9.3), int (6.9.4, 6.10.x)
```

Comparator types `expr` and `int`. Answers use `x^{4}` braces and `\frac{3}{x^2}`; `read:` lines map them. Values live at algebra_advanced.py:951-1480 (`base`, `exp`, `val`, `v1`, `v2`).

**Sweep.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l6a/gen.py`, not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its predicates to every draw of seeds 1-1200, filled every kept draw with `lane_spec.fill_python`, emitted it with `tool_records.emit.emit`, ran the body, and compared the output with the guess through `tool_records.comparator`. Result: 7 lane blocks over 7 record lanes, 8400 draws, 520 dropped by a predicate, 7880 filled, emitted, run and compared, 0 mismatches, 0 fill errors. No beside lanes.

## 5. Tool records

A number-only question is plain Python, with `Fraction` for a quotient that is not an integer. A question with a variable or a logarithm uses sympy. 6.10.3 solves the equation with `sympy.solve`.

### Substage 6.9.1

Largest admitted record of seeds 1-400: seed 53, 56 tokens.

Records: seeds 1, 53 and 70 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 53: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 386; dropped by a predicate: 14.

```lane
stage: 6.9.1
lane: exp_prod_quot
tool: python
type: expr
read: $0^{$1} => $0 ** $1
degenerate: search('\\$\\d+\\^', q) and any(any(e == p[0] and n[0] >= p[1] for p in [(1, 100000), (2, 317), (3, 47), (4, 18), (5, 10), (6, 7), (7, 6), (8, 5), (9, 4), (10, 4), (11, 3), (12, 3), (13, 3), (14, 3), (15, 3), (16, 3)]) or (e >= 17 and n[0] >= 2) for e in [abs(n[1] + (1 - 2 * search('÷', q)) * n[3])])
op: evaluate(m1)
```

```record
stage: 6.9.1
lane: exp_prod_quot
seed: 1
source: sampler
tool: python
kind: value
tokens: 40
---
Express more simply $2^3 × 2^1$?
<|tool|>python
print(2 ** 3 * 2 ** 1)
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```record
stage: 6.9.1
lane: exp_prod_quot
seed: 70
source: sampler
tool: python
kind: value
tokens: 55
---
Simplify completely $y^8 ÷ y^3$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(y ** 8 / y ** 3)
<|/tool|>
<|A|>y^{5}<|/A|><|endoftext|>
```

```record
stage: 6.9.1
lane: exp_prod_quot
seed: 53
source: sampler
tool: python
kind: value
tokens: 56
---
Express in simplest form $y^8 × y^6$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(y ** 8 * y ** 6)
<|/tool|>
<|A|>y^{14}<|/A|><|endoftext|>
```

#### `minus_one_base` (`exp_diversity_a_6_9_1`)

Largest admitted record of seeds 1-400: seed 193, 47 tokens.

Records: seeds 9, 193 and 250 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 193: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 94; dropped by a predicate: 0.

```lane
stage: 6.9.1
lane: minus_one_base
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.1
lane: minus_one_base
seed: 9
source: sampler
tool: python
kind: value
tokens: 46
---
Simplify minus-one-base $(-1)^{47} + 80$
<|tool|>python
print((-1) ** 47 + 80)
<|/tool|>
<|A|>79<|/A|><|endoftext|>
```

```record
stage: 6.9.1
lane: minus_one_base
seed: 250
source: sampler
tool: python
kind: value
tokens: 46
---
Simplify minus-one-base $(-1)^{20} + 53$
<|tool|>python
print((-1) ** 20 + 53)
<|/tool|>
<|A|>54<|/A|><|endoftext|>
```

```record
stage: 6.9.1
lane: minus_one_base
seed: 193
source: sampler
tool: python
kind: value
tokens: 47
---
Simplify minus-one-base $(-1)^{22} + 99$
<|tool|>python
print((-1) ** 22 + 99)
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

#### `negative_exponent` (`exp_diversity_a_6_9_1`)

Largest admitted record of seeds 1-400: seed 30, 47 tokens.

Records: seeds 5, 30 and 71 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 30: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 97; dropped by a predicate: 0.

```lane
stage: 6.9.1
lane: negative_exponent
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 6.9.1
lane: negative_exponent
seed: 5
source: sampler
tool: python
kind: value
tokens: 44
---
Simplify negative-exponent $7^{-2}$
<|tool|>python
import sympy
print(sympy.Integer(7) ** (-2))
<|/tool|>
<|A|>1/49<|/A|><|endoftext|>
```

```record
stage: 6.9.1
lane: negative_exponent
seed: 71
source: sampler
tool: python
kind: value
tokens: 46
---
Simplify negative-exponent $10^{-1}$
<|tool|>python
import sympy
print(sympy.Integer(10) ** (-1))
<|/tool|>
<|A|>1/10<|/A|><|endoftext|>
```

```record
stage: 6.9.1
lane: negative_exponent
seed: 30
source: sampler
tool: python
kind: value
tokens: 47
---
Simplify negative-exponent $11^{-2}$
<|tool|>python
from fractions import Fraction
print(Fraction(11) ** (-2))
<|/tool|>
<|A|>1/121<|/A|><|endoftext|>
```

#### `power_of_power` (`exp_diversity_a_6_9_1`), none

`power_of_power` is `none` (W-LIBFIRST, 2026-11-07): no library call applies an exponent rule to a numeric base and keeps the power, so the Python lane taught `sympy.Pow(..., evaluate=False)` as a printer; the coverage row and DESIGN-GUIDE N-171 give the measurement. The DSL pass teaches the rule.

#### `product_rule` (`exp_diversity_a_6_9_1`), none

`product_rule` is `none` (W-LIBFIRST, 2026-11-07): no library call applies an exponent rule to a numeric base and keeps the power, so the Python lane taught `sympy.Pow(..., evaluate=False)` as a printer; the coverage row and DESIGN-GUIDE N-171 give the measurement. The DSL pass teaches the rule.

#### `boundary_power` (`exp_diversity_b_6_9_1`)

Largest admitted record of seeds 1-400: seed 340, 32 tokens.

Records: seeds 9, 340 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 94; dropped by a predicate: 0.

```lane
stage: 6.9.1
lane: boundary_power
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.1
lane: boundary_power
seed: 9
source: sampler
tool: python
kind: value
tokens: 28
---
Compute boundary-power $9^{2}$
<|tool|>python
print(9 ** 2)
<|/tool|>
<|A|>81<|/A|><|endoftext|>
```

```record
stage: 6.9.1
lane: boundary_power
seed: 340
source: sampler
tool: python
kind: value
tokens: 32
---
Compute boundary-power $12^{3}$
<|tool|>python
print(12 ** 3)
<|/tool|>
<|A|>1728<|/A|><|endoftext|>
```

#### `one_base` (`exp_diversity_b_6_9_1`)

Largest admitted record of seeds 1-400: seed 307, 42 tokens.

Records: seeds 5, 71 and 307 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 307: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 97; dropped by a predicate: 0.

```lane
stage: 6.9.1
lane: one_base
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.1
lane: one_base
seed: 5
source: sampler
tool: python
kind: value
tokens: 41
---
Simplify one-base $1^{45} + 96$
<|tool|>python
print(1 ** 45 + 96)
<|/tool|>
<|A|>97<|/A|><|endoftext|>
```

```record
stage: 6.9.1
lane: one_base
seed: 71
source: sampler
tool: python
kind: value
tokens: 41
---
Simplify one-base $1^{79} + 67$
<|tool|>python
print(1 ** 79 + 67)
<|/tool|>
<|A|>68<|/A|><|endoftext|>
```

```record
stage: 6.9.1
lane: one_base
seed: 307
source: sampler
tool: python
kind: value
tokens: 42
---
Simplify one-base $1^{88} + 99$
<|tool|>python
print(1 ** 88 + 99)
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

#### `quotient_rule` (`exp_diversity_b_6_9_1`), none

`quotient_rule` is `none` (W-LIBFIRST, 2026-11-07): no library call applies an exponent rule to a numeric base and keeps the power, so the Python lane taught `sympy.Pow(..., evaluate=False)` as a printer; the coverage row and DESIGN-GUIDE N-171 give the measurement. The DSL pass teaches the rule.

#### `zero_exponent` (`exp_diversity_b_6_9_1`)

Largest admitted record of seeds 1-400: seed 1, 42 tokens.

Records: seeds 1, 161 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 100; dropped by a predicate: 0.

```lane
stage: 6.9.1
lane: zero_exponent
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.1
lane: zero_exponent
seed: 1
source: sampler
tool: python
kind: value
tokens: 42
---
Simplify zero-exponent $11^0 + 99$
<|tool|>python
print(11 ** 0 + 99)
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 6.9.1
lane: zero_exponent
seed: 161
source: sampler
tool: python
kind: value
tokens: 41
---
Simplify zero-exponent $10^0 + 23$
<|tool|>python
print(10 ** 0 + 23)
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

### Substage 6.9.2

Largest admitted record of seeds 1-400: seed 238, 61 tokens.

Records: seeds 1, 15 and 238 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 238: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 336; dropped by a predicate: 64.

```lane
stage: 6.9.2
lane: exp_power_zero_neg
tool: python
type: expr
read: \frac{$0}{$1} => $0 / $1
read: $0^{$1} => $0 ** $1
degenerate: search(r'\)\^0\$', q)
op: evaluate(m1)
```

```record
stage: 6.9.2
lane: exp_power_zero_neg
seed: 1
source: sampler
tool: python
kind: value
tokens: 52
---
Express more simply $(x^6)^3$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((x ** 6) ** 3)
<|/tool|>
<|A|>x^{18}<|/A|><|endoftext|>
```

```record
stage: 6.9.2
lane: exp_power_zero_neg
seed: 15
source: sampler
tool: python
kind: value
tokens: 60
---
Convert to simplest form $17x^{−12}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(17 * x ** (-12))
<|/tool|>
<|A|>\frac{17}{x^12}<|/A|><|endoftext|>
```

```record
stage: 6.9.2
lane: exp_power_zero_neg
seed: 238
source: sampler
tool: python
kind: value
tokens: 61
---
Express in simplest form $14x^{−12}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(14 * x ** (-12))
<|/tool|>
<|A|>\frac{14}{x^12}<|/A|><|endoftext|>
```

#### `minus_one_base` (`exp_diversity_a_6_9_2`), beside

`minus_one_base` is `beside` (§8 B-7). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.9.2
lane: minus_one_base
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.2
lane: minus_one_base
seed: 9
source: beside
tool: python
kind: value
note: §8 B-7: DUPLICATE of 6.9.1 minus_one_base, which draws the same instance at every seed; the sibling draws its own addend range: addend 180 in place of 80
tokens: 49
---
Simplify minus-one-base $(-1)^{47} + 180$
<|tool|>python
print((-1) ** 47 + 180)
<|/tool|>
<|A|>179<|/A|><|endoftext|>
```

#### `negative_exponent` (`exp_diversity_a_6_9_2`)

Largest admitted record of seeds 1-400: seed 5, 47 tokens.

Records: seeds 5, 71 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 97; dropped by a predicate: 0.

```lane
stage: 6.9.2
lane: negative_exponent
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 6.9.2
lane: negative_exponent
seed: 5
source: sampler
tool: python
kind: value
tokens: 47
---
Simplify negative-exponent $13^{-2}$
<|tool|>python
import sympy
print(sympy.Integer(13) ** (-2))
<|/tool|>
<|A|>1/169<|/A|><|endoftext|>
```

```record
stage: 6.9.2
lane: negative_exponent
seed: 71
source: sampler
tool: python
kind: value
tokens: 46
---
Simplify negative-exponent $10^{-1}$
<|tool|>python
from fractions import Fraction
print(Fraction(10) ** (-1))
<|/tool|>
<|A|>1/10<|/A|><|endoftext|>
```

#### `power_of_power` (`exp_diversity_a_6_9_2`), none

`power_of_power` is `none` (W-LIBFIRST, 2026-11-07): no library call applies an exponent rule to a numeric base and keeps the power, so the Python lane taught `sympy.Pow(..., evaluate=False)` as a printer; the coverage row and DESIGN-GUIDE N-171 give the measurement. The DSL pass teaches the rule.

#### `product_rule` (`exp_diversity_a_6_9_2`), none

`product_rule` is `none` (W-LIBFIRST, 2026-11-07): no library call applies an exponent rule to a numeric base and keeps the power, so the Python lane taught `sympy.Pow(..., evaluate=False)` as a printer; the coverage row and DESIGN-GUIDE N-171 give the measurement. The DSL pass teaches the rule.

#### `boundary_power` (`exp_diversity_b_6_9_2`)

Largest admitted record of seeds 1-400: seed 340, 32 tokens.

Records: seeds 9, 340 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 94; dropped by a predicate: 0.

```lane
stage: 6.9.2
lane: boundary_power
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.2
lane: boundary_power
seed: 9
source: sampler
tool: python
kind: value
tokens: 31
---
Compute boundary-power $13^{2}$
<|tool|>python
print(13 ** 2)
<|/tool|>
<|A|>169<|/A|><|endoftext|>
```

```record
stage: 6.9.2
lane: boundary_power
seed: 340
source: sampler
tool: python
kind: value
tokens: 32
---
Compute boundary-power $12^{3}$
<|tool|>python
print(12 ** 3)
<|/tool|>
<|A|>1728<|/A|><|endoftext|>
```

#### `one_base` (`exp_diversity_b_6_9_2`), beside

`one_base` is `beside` (§8 B-7). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.9.2
lane: one_base
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.2
lane: one_base
seed: 5
source: beside
tool: python
kind: value
note: §8 B-7: DUPLICATE of 6.9.1 one_base, which draws the same instance at every seed; the sibling draws its own addend range: addend 196 in place of 96
tokens: 44
---
Simplify one-base $1^{45} + 196$
<|tool|>python
print(1 ** 45 + 196)
<|/tool|>
<|A|>197<|/A|><|endoftext|>
```

#### `quotient_rule` (`exp_diversity_b_6_9_2`), none

`quotient_rule` is `none` (W-LIBFIRST, 2026-11-07): no library call applies an exponent rule to a numeric base and keeps the power, so the Python lane taught `sympy.Pow(..., evaluate=False)` as a printer; the coverage row and DESIGN-GUIDE N-171 give the measurement. The DSL pass teaches the rule.

#### `zero_exponent` (`exp_diversity_b_6_9_2`)

Largest admitted record of seeds 1-400: seed 1, 42 tokens.

Records: seeds 1, 161 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 100; dropped by a predicate: 0.

```lane
stage: 6.9.2
lane: zero_exponent
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.2
lane: zero_exponent
seed: 1
source: sampler
tool: python
kind: value
tokens: 42
---
Simplify zero-exponent $11^0 + 99$
<|tool|>python
print(11 ** 0 + 99)
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 6.9.2
lane: zero_exponent
seed: 161
source: sampler
tool: python
kind: value
tokens: 41
---
Simplify zero-exponent $10^0 + 23$
<|tool|>python
print(10 ** 0 + 23)
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

### Substage 6.9.3

Largest admitted record of seeds 1-400: seed 53, 75 tokens.

Records: seeds 1, 53 and 70 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 53: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 400; dropped by a predicate: 0.

```lane
stage: 6.9.3
lane: exp_mixed
tool: python
type: expr
read: $0x^{$1}y^{$2} => $0 * x ** $1 * y ** $2
read: $0^{$1} => $0 ** $1
op: evaluate(m1)
```

```record
stage: 6.9.3
lane: exp_mixed
seed: 1
source: sampler
tool: python
kind: value
tokens: 70
---
Express more simply $(2x^3y^1)^3$?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print((2 * x ** 3 * y ** 1) ** 3)
<|/tool|>
<|A|>8x^{9}y^{3}<|/A|><|endoftext|>
```

```record
stage: 6.9.3
lane: exp_mixed
seed: 70
source: sampler
tool: python
kind: value
tokens: 71
---
Simplify completely $(4x^4y^4)^2$?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print((4 * x ** 4 * y ** 4) ** 2)
<|/tool|>
<|A|>16x^{8}y^{8}<|/A|><|endoftext|>
```

```record
stage: 6.9.3
lane: exp_mixed
seed: 53
source: sampler
tool: python
kind: value
tokens: 75
---
Express in simplest form $(5x^4y^3)^4$?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print((5 * x ** 4 * y ** 3) ** 4)
<|/tool|>
<|A|>625x^{16}y^{12}<|/A|><|endoftext|>
```

#### `minus_one_base` (`exp_diversity_a_6_9_3`)

Largest admitted record of seeds 1-400: seed 9, 49 tokens.

Records: seeds 9, 250 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 94; dropped by a predicate: 0.

```lane
stage: 6.9.3
lane: minus_one_base
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.3
lane: minus_one_base
seed: 9
source: sampler
tool: python
kind: value
tokens: 49
---
Simplify minus-one-base $(-1)^{47} + 158$
<|tool|>python
print((-1) ** 47 + 158)
<|/tool|>
<|A|>157<|/A|><|endoftext|>
```

```record
stage: 6.9.3
lane: minus_one_base
seed: 250
source: sampler
tool: python
kind: value
tokens: 49
---
Simplify minus-one-base $(-1)^{20} + 104$
<|tool|>python
print((-1) ** 20 + 104)
<|/tool|>
<|A|>105<|/A|><|endoftext|>
```

#### `negative_exponent` (`exp_diversity_a_6_9_3`)

Largest admitted record of seeds 1-400: seed 71, 49 tokens.

Records: seeds 5, 71 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 97; dropped by a predicate: 0.

```lane
stage: 6.9.3
lane: negative_exponent
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 6.9.3
lane: negative_exponent
seed: 5
source: sampler
tool: python
kind: value
tokens: 45
---
Simplify negative-exponent $9^{-3}$
<|tool|>python
import sympy
print(sympy.Integer(9) ** (-3))
<|/tool|>
<|A|>1/729<|/A|><|endoftext|>
```

```record
stage: 6.9.3
lane: negative_exponent
seed: 71
source: sampler
tool: python
kind: value
tokens: 49
---
Simplify negative-exponent $12^{-4}$
<|tool|>python
import sympy
print(sympy.Integer(12) ** (-4))
<|/tool|>
<|A|>1/20736<|/A|><|endoftext|>
```

#### `power_of_power` (`exp_diversity_a_6_9_3`), none

`power_of_power` is `none` (W-LIBFIRST, 2026-11-07): no library call applies an exponent rule to a numeric base and keeps the power, so the Python lane taught `sympy.Pow(..., evaluate=False)` as a printer; the coverage row and DESIGN-GUIDE N-171 give the measurement. The DSL pass teaches the rule.

#### `product_rule` (`exp_diversity_a_6_9_3`), none

`product_rule` is `none` (W-LIBFIRST, 2026-11-07): no library call applies an exponent rule to a numeric base and keeps the power, so the Python lane taught `sympy.Pow(..., evaluate=False)` as a printer; the coverage row and DESIGN-GUIDE N-171 give the measurement. The DSL pass teaches the rule.

#### `boundary_power` (`exp_diversity_b_6_9_3`)

Largest admitted record of seeds 1-400: seed 9, 33 tokens.

Records: seeds 9, 251 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 94; dropped by a predicate: 0.

```lane
stage: 6.9.3
lane: boundary_power
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.3
lane: boundary_power
seed: 9
source: sampler
tool: python
kind: value
tokens: 33
---
Compute boundary-power $10^{4}$
<|tool|>python
print(10 ** 4)
<|/tool|>
<|A|>10000<|/A|><|endoftext|>
```

```record
stage: 6.9.3
lane: boundary_power
seed: 251
source: sampler
tool: python
kind: value
tokens: 33
---
Compute boundary-power $11^{4}$
<|tool|>python
print(11 ** 4)
<|/tool|>
<|A|>14641<|/A|><|endoftext|>
```

#### `one_base` (`exp_diversity_b_6_9_3`)

Largest admitted record of seeds 1-400: seed 5, 44 tokens.

Records: seeds 5, 71 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 97; dropped by a predicate: 0.

```lane
stage: 6.9.3
lane: one_base
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.3
lane: one_base
seed: 5
source: sampler
tool: python
kind: value
tokens: 44
---
Simplify one-base $1^{45} + 191$
<|tool|>python
print(1 ** 45 + 191)
<|/tool|>
<|A|>192<|/A|><|endoftext|>
```

```record
stage: 6.9.3
lane: one_base
seed: 71
source: sampler
tool: python
kind: value
tokens: 44
---
Simplify one-base $1^{79} + 132$
<|tool|>python
print(1 ** 79 + 132)
<|/tool|>
<|A|>133<|/A|><|endoftext|>
```

#### `quotient_rule` (`exp_diversity_b_6_9_3`), none

`quotient_rule` is `none` (W-LIBFIRST, 2026-11-07): no library call applies an exponent rule to a numeric base and keeps the power, so the Python lane taught `sympy.Pow(..., evaluate=False)` as a printer; the coverage row and DESIGN-GUIDE N-171 give the measurement. The DSL pass teaches the rule.

#### `zero_exponent` (`exp_diversity_b_6_9_3`)

Largest admitted record of seeds 1-400: seed 1, 44 tokens.

Records: seeds 1, 107 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 100; dropped by a predicate: 0.

```lane
stage: 6.9.3
lane: zero_exponent
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.3
lane: zero_exponent
seed: 1
source: sampler
tool: python
kind: value
tokens: 44
---
Simplify zero-exponent $11^0 + 197$
<|tool|>python
print(11 ** 0 + 197)
<|/tool|>
<|A|>198<|/A|><|endoftext|>
```

```record
stage: 6.9.3
lane: zero_exponent
seed: 107
source: sampler
tool: python
kind: value
tokens: 44
---
Simplify zero-exponent $11^0 + 150$
<|tool|>python
print(11 ** 0 + 150)
<|/tool|>
<|A|>151<|/A|><|endoftext|>
```

### Substage 6.9.4

Largest admitted record of seeds 1-400: seed 9, 35 tokens.

Records: seeds 1, 9 and 13 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 13: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 257; dropped by a predicate: 143. W-CAP (2026-10-06, maintainer ruling W2): the one-step cap drops the draw of seed 13; the records of seed 3 replace it.

```lane
stage: 6.9.4
lane: exp_lg
tool: python
type: int
degenerate: any(n[1] == p[0] and n[0] >= p[1] for p in [(1, 100000), (2, 317), (3, 47), (4, 18), (5, 10), (6, 7), (7, 6), (8, 5), (9, 4), (10, 4), (11, 3), (12, 3), (13, 3), (14, 3), (15, 3), (16, 3)]) or (n[1] >= 17 and n[0] >= 2)
op: evaluate(m1)
```

```record
stage: 6.9.4
lane: exp_lg
seed: 1
source: sampler
tool: python
kind: value
tokens: 30
---
Compute $8^{5}$.
<|tool|>python
print(8 ** 5)
<|/tool|>
<|A|>32,768<|/A|><|endoftext|>
```

```record
stage: 6.9.4
lane: exp_lg
seed: 9
source: sampler
tool: python
kind: value
tokens: 35
---
Find the value of $46^{3}$.
<|tool|>python
print(46 ** 3)
<|/tool|>
<|A|>97,336<|/A|><|endoftext|>
```

```record
stage: 6.9.4
lane: exp_lg
seed: 3
source: sampler
tool: python
kind: value
tokens: 34
---
Evaluate $17^{4}$ exactly.
<|tool|>python
print(17 ** 4)
<|/tool|>
<|A|>83,521<|/A|><|endoftext|>
```

#### `minus_one_base` (`exp_diversity_a_6_9_4`)

Largest admitted record of seeds 1-400: seed 88, 50 tokens.

Records: seeds 9, 88 and 250 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 88: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 94; dropped by a predicate: 0.

```lane
stage: 6.9.4
lane: minus_one_base
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.4
lane: minus_one_base
seed: 9
source: sampler
tool: python
kind: value
tokens: 49
---
Simplify minus-one-base $(-1)^{47} + 629$
<|tool|>python
print((-1) ** 47 + 629)
<|/tool|>
<|A|>628<|/A|><|endoftext|>
```

```record
stage: 6.9.4
lane: minus_one_base
seed: 250
source: sampler
tool: python
kind: value
tokens: 49
---
Simplify minus-one-base $(-1)^{20} + 413$
<|tool|>python
print((-1) ** 20 + 413)
<|/tool|>
<|A|>414<|/A|><|endoftext|>
```

```record
stage: 6.9.4
lane: minus_one_base
seed: 88
source: sampler
tool: python
kind: value
tokens: 50
---
Simplify minus-one-base $(-1)^{24} + 999$
<|tool|>python
print((-1) ** 24 + 999)
<|/tool|>
<|A|>1000<|/A|><|endoftext|>
```

#### `negative_exponent` (`exp_diversity_a_6_9_4`)

Largest admitted record of seeds 1-400: seed 80, 49 tokens.

Records: seeds 5, 369 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 85; dropped by a predicate: 12. W-CAP (2026-10-06, maintainer ruling W2): the one-step cap drops the draw of seed 369; the records of seed 80 replace it.

```lane
stage: 6.9.4
lane: negative_exponent
tool: python
type: rational
degenerate: any(n[1] == p[0] and n[0] >= p[1] for p in [(1, 100000), (2, 317), (3, 47), (4, 18), (5, 10), (6, 7), (7, 6), (8, 5), (9, 4), (10, 4), (11, 3), (12, 3), (13, 3), (14, 3), (15, 3), (16, 3)]) or (n[1] >= 17 and n[0] >= 2)
op: evaluate(m1)
```

```record
stage: 6.9.4
lane: negative_exponent
seed: 5
source: sampler
tool: python
kind: value
tokens: 48
---
Simplify negative-exponent $13^{-3}$
<|tool|>python
import sympy
print(sympy.Integer(13) ** (-3))
<|/tool|>
<|A|>1/2197<|/A|><|endoftext|>
```

```record
stage: 6.9.4
lane: negative_exponent
seed: 80
source: sampler
tool: python
kind: value
tokens: 49
---
Simplify negative-exponent $14^{-4}$
<|tool|>python
import sympy
print(sympy.Integer(14) ** (-4))
<|/tool|>
<|A|>1/38416<|/A|><|endoftext|>
```

#### `power_of_power` (`exp_diversity_a_6_9_4`), none

`power_of_power` is `none` (W-LIBFIRST, 2026-11-07): no library call applies an exponent rule to a numeric base and keeps the power, so the Python lane taught `sympy.Pow(..., evaluate=False)` as a printer; the coverage row and DESIGN-GUIDE N-171 give the measurement. The DSL pass teaches the rule.

#### `product_rule` (`exp_diversity_a_6_9_4`), none

`product_rule` is `none` (W-LIBFIRST, 2026-11-07): no library call applies an exponent rule to a numeric base and keeps the power, so the Python lane taught `sympy.Pow(..., evaluate=False)` as a printer; the coverage row and DESIGN-GUIDE N-171 give the measurement. The DSL pass teaches the rule.

#### `boundary_power` (`exp_diversity_b_6_9_4`)

Largest admitted record of seeds 1-400: seed 11, 33 tokens.

Records: seeds 9 (the first admitted seed of the lane, also the largest). Admitted draws of seeds 1-400: 62; dropped by a predicate: 32. W-CAP (2026-10-06, maintainer ruling W2): the one-step cap drops the draw of seed 9; the records of seed 11 replace it.

```lane
stage: 6.9.4
lane: boundary_power
tool: python
type: int
degenerate: any(n[1] == p[0] and n[0] >= p[1] for p in [(1, 100000), (2, 317), (3, 47), (4, 18), (5, 10), (6, 7), (7, 6), (8, 5), (9, 4), (10, 4), (11, 3), (12, 3), (13, 3), (14, 3), (15, 3), (16, 3)]) or (n[1] >= 17 and n[0] >= 2)
op: evaluate(m1)
```

```record
stage: 6.9.4
lane: boundary_power
seed: 11
source: sampler
tool: python
kind: value
tokens: 33
---
Compute boundary-power $16^{4}$
<|tool|>python
print(16 ** 4)
<|/tool|>
<|A|>65536<|/A|><|endoftext|>
```

#### `one_base` (`exp_diversity_b_6_9_4`)

Largest admitted record of seeds 1-400: seed 5, 44 tokens.

Records: seeds 5, 71 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 97; dropped by a predicate: 0.

```lane
stage: 6.9.4
lane: one_base
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.4
lane: one_base
seed: 5
source: sampler
tool: python
kind: value
tokens: 44
---
Simplify one-base $1^{45} + 761$
<|tool|>python
print(1 ** 45 + 761)
<|/tool|>
<|A|>762<|/A|><|endoftext|>
```

```record
stage: 6.9.4
lane: one_base
seed: 71
source: sampler
tool: python
kind: value
tokens: 44
---
Simplify one-base $1^{79} + 522$
<|tool|>python
print(1 ** 79 + 522)
<|/tool|>
<|A|>523<|/A|><|endoftext|>
```

#### `quotient_rule` (`exp_diversity_b_6_9_4`), none

`quotient_rule` is `none` (W-LIBFIRST, 2026-11-07): no library call applies an exponent rule to a numeric base and keeps the power, so the Python lane taught `sympy.Pow(..., evaluate=False)` as a printer; the coverage row and DESIGN-GUIDE N-171 give the measurement. The DSL pass teaches the rule.

#### `zero_exponent` (`exp_diversity_b_6_9_4`)

Largest admitted record of seeds 1-400: seed 1, 44 tokens.

Records: seeds 1, 161 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 100; dropped by a predicate: 0.

```lane
stage: 6.9.4
lane: zero_exponent
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.9.4
lane: zero_exponent
seed: 1
source: sampler
tool: python
kind: value
tokens: 44
---
Simplify zero-exponent $20^0 + 869$
<|tool|>python
print(20 ** 0 + 869)
<|/tool|>
<|A|>870<|/A|><|endoftext|>
```

```record
stage: 6.9.4
lane: zero_exponent
seed: 161
source: sampler
tool: python
kind: value
tokens: 44
---
Simplify zero-exponent $19^0 + 174$
<|tool|>python
print(19 ** 0 + 174)
<|/tool|>
<|A|>175<|/A|><|endoftext|>
```

### Substage 6.10.1

Largest admitted record of seeds 1-400: seed 214, 55 tokens.

Records: seeds 1, 214 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 330; dropped by a predicate: 70.

```lane
stage: 6.10.1
lane: log_basic
tool: python
type: int
degenerate: search(r'\\log_\{([\d,]+)\}\(\1\)', q)
op: evaluate(m1)
```

```record
stage: 6.10.1
lane: log_basic
seed: 1
source: sampler
tool: python
kind: value
tokens: 43
---
Compute $\log_{4}(1,024)$.
<|tool|>python
import sympy
print(sympy.log(1024, 4))
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 6.10.1
lane: log_basic
seed: 214
source: sampler
tool: python
kind: value
tokens: 55
---
Find the value of $\log_{10}(1,000,000)$.
<|tool|>python
import sympy
print(sympy.log(1000000, 10))
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

#### `change_of_base` (`log_diversity_a_6_10_1`)

Largest admitted record of seeds 1-400: seed 142, 83 tokens.

Records: seeds 5, 142 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 79; dropped by a predicate: 0.

```lane
stage: 6.10.1
lane: change_of_base
tool: python
type: expr
declare: euler=yes
op: simplify(m1)
```

```record
stage: 6.10.1
lane: change_of_base
seed: 5
source: sampler
tool: python
kind: value
tokens: 73
---
Simplify change-of-base $\frac{\log_{3}3125}{\log_{3}5}$
<|tool|>python
import sympy
print(sympy.simplify(sympy.log(3125, 3) / sympy.log(5, 3)))
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 6.10.1
lane: change_of_base
seed: 142
source: sampler
tool: python
kind: value
tokens: 83
---
Simplify change-of-base $\frac{\log_{11}100000}{\log_{11}10}$
<|tool|>python
import sympy
print(sympy.simplify(sympy.log(100000, 11) / sympy.log(10, 11)))
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

#### `log_fraction` (`log_diversity_a_6_10_1`)

Largest admitted record of seeds 1-400: seed 314, 65 tokens.

Records: seeds 1, 314 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 64; dropped by a predicate: 17.

```lane
stage: 6.10.1
lane: log_fraction
tool: python
type: int
degenerate: n[0] == n[2]
op: evaluate(m1)
```

```record
stage: 6.10.1
lane: log_fraction
seed: 1
source: sampler
tool: python
kind: value
tokens: 57
---
Evaluate log-fraction $\log_{2}\frac{1}{512}$
<|tool|>python
import sympy
print(sympy.log(sympy.Rational(1, 512), 2))
<|/tool|>
<|A|>−9<|/A|><|endoftext|>
```

```record
stage: 6.10.1
lane: log_fraction
seed: 314
source: sampler
tool: python
kind: value
tokens: 65
---
Evaluate log-fraction $\log_{10}\frac{1}{100000}$
<|tool|>python
import sympy
print(sympy.log(sympy.Rational(1, 100000), 10))
<|/tool|>
<|A|>−5<|/A|><|endoftext|>
```

#### `log_one` (`log_diversity_a_6_10_1`), none

`log_one` is `none`: §8 B-9: constant, every answer is 0 by the wording `\log_{b}1` (252/252 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2).

#### `power_rule` (`log_diversity_a_6_10_1`)

Largest admitted record of seeds 1-400: seed 11, 67 tokens.

Records: seeds 9, 11 and 93 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 11: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 79; dropped by a predicate: 0.

```lane
stage: 6.10.1
lane: power_rule
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.10.1
lane: power_rule
seed: 9
source: sampler
tool: python
kind: value
tokens: 49
---
Simplify power-rule $\log_{7}(49^{7})$
<|tool|>python
import sympy
print(sympy.log(49 ** 7, 7))
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```record
stage: 6.10.1
lane: power_rule
seed: 93
source: sampler
tool: python
kind: value
tokens: 65
---
Simplify power-rule $\log_{11}(14641^{-3})$
<|tool|>python
import sympy
print(sympy.log(sympy.Integer(14641) ** (-3), 11))
<|/tool|>
<|A|>−12<|/A|><|endoftext|>
```

```record
stage: 6.10.1
lane: power_rule
seed: 11
source: sampler
tool: python
kind: value
tokens: 67
---
Simplify power-rule $\log_{10}(100000^{-5})$
<|tool|>python
import sympy
print(sympy.log(sympy.Integer(100000) ** (-5), 10))
<|/tool|>
<|A|>−25<|/A|><|endoftext|>
```

#### `product_rule` (`log_diversity_a_6_10_1`)

Largest admitted record of seeds 1-400: seed 186, 71 tokens.

Records: seeds 7, 186 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 72; dropped by a predicate: 0.

```lane
stage: 6.10.1
lane: product_rule
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.10.1
lane: product_rule
seed: 7
source: sampler
tool: python
kind: value
tokens: 66
---
Simplify product-rule $\log_{2}128+\log_{2}128$
<|tool|>python
import sympy
print(sympy.log(128, 2) + sympy.log(128, 2))
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```record
stage: 6.10.1
lane: product_rule
seed: 186
source: sampler
tool: python
kind: value
tokens: 71
---
Simplify product-rule $\log_{10}1+\log_{10}100000$
<|tool|>python
import sympy
print(sympy.log(1, 10) + sympy.log(100000, 10))
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

#### `affine_domain` (`log_diversity_b_6_10_1`)

Largest admitted record of seeds 1-400: seed 368, 100 tokens.

Records: seeds 9, 368 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 79; dropped by a predicate: 0.

```lane
stage: 6.10.1
lane: affine_domain
tool: python
type: int
declare: euler=yes
op: solve_for(m1, v1)
```

```record
stage: 6.10.1
lane: affine_domain
seed: 9
source: sampler
tool: python
kind: value
tokens: 95
---
Solve affine-domain $\log_{12}(2x + 1790) = 3$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.log(2 * x + 1790, 12), 3), x)[0])
<|/tool|>
<|A|>−31<|/A|><|endoftext|>
```

```record
stage: 6.10.1
lane: affine_domain
seed: 368
source: sampler
tool: python
kind: value
tokens: 100
---
Solve affine-domain $\log_{11}(-11x + 13651) = 4$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.log(-11 * x + 13651, 11), 4), x)[0])
<|/tool|>
<|A|>−90<|/A|><|endoftext|>
```

#### `log_base` (`log_diversity_b_6_10_1`), none

`log_base` is `none`: §8 B-9: constant, every answer is 1 by the wording `\log_{b}b` (252/252 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2).

#### `log_boundary_1000` (`log_diversity_b_6_10_1`)

Largest admitted record of seeds 1-400: seed 3, 54 tokens.

Records: seeds 1, 3 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 81; dropped by a predicate: 0.

```lane
stage: 6.10.1
lane: log_boundary_1000
tool: python
type: int
wording: 1000
op: evaluate(m1)
```

```record
stage: 6.10.1
lane: log_boundary_1000
seed: 1
source: sampler
tool: python
kind: value
tokens: 52
---
Evaluate log-boundary-1000 $\log_{11}1331$
<|tool|>python
import sympy
print(sympy.log(1331, 11))
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 6.10.1
lane: log_boundary_1000
seed: 3
source: sampler
tool: python
kind: value
tokens: 54
---
Evaluate log-boundary-1000 $\log_{11}14641$
<|tool|>python
import sympy
print(sympy.log(14641, 11))
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

#### `log_equation` (`log_diversity_b_6_10_1`)

Largest admitted record of seeds 1-400: seed 5, 83 tokens.

Records: seeds 5, 161 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 79; dropped by a predicate: 0.

```lane
stage: 6.10.1
lane: log_equation
tool: python
type: int
declare: euler=yes
op: solve_for(m1, v1)
```

```record
stage: 6.10.1
lane: log_equation
seed: 5
source: sampler
tool: python
kind: value
tokens: 83
---
Solve log-equation $\log_{132}x = 2$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.log(x, 132), 2), x)[0])
<|/tool|>
<|A|>17424<|/A|><|endoftext|>
```

```record
stage: 6.10.1
lane: log_equation
seed: 161
source: sampler
tool: python
kind: value
tokens: 83
---
Solve log-equation $\log_{106}x = 2$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.log(x, 106), 2), x)[0])
<|/tool|>
<|A|>11236<|/A|><|endoftext|>
```

#### `quotient_rule` (`log_diversity_b_6_10_1`)

Largest admitted record of seeds 1-400: seed 348, 72 tokens.

Records: seeds 7, 348 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 72; dropped by a predicate: 0.

```lane
stage: 6.10.1
lane: quotient_rule
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.10.1
lane: quotient_rule
seed: 7
source: sampler
tool: python
kind: value
tokens: 62
---
Simplify quotient-rule $\log_{2}256-\log_{2}4$
<|tool|>python
import sympy
print(sympy.log(256, 2) - sympy.log(4, 2))
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```record
stage: 6.10.1
lane: quotient_rule
seed: 348
source: sampler
tool: python
kind: value
tokens: 72
---
Simplify quotient-rule $\log_{10}100000-\log_{10}1$
<|tool|>python
import sympy
print(sympy.log(100000, 10) - sympy.log(1, 10))
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

### Substage 6.10.2

Largest admitted record of seeds 1-400: seed 92, 87 tokens.

Records: seeds 1, 92 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 400; dropped by a predicate: 0.

```lane
stage: 6.10.2
lane: log_properties
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.10.2
lane: log_properties
seed: 1
source: sampler
tool: python
kind: value
tokens: 71
---
Express more simply $\log_{11}(11) + \log_{11}(1,331)$?
<|tool|>python
import sympy
print(sympy.log(11, 11) + sympy.log(1331, 11))
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 6.10.2
lane: log_properties
seed: 92
source: sampler
tool: python
kind: value
tokens: 87
---
Write in lowest terms $\log_{10}(1,000,000) − \log_{10}(100,000)$?
<|tool|>python
import sympy
print(sympy.log(1000000, 10) - sympy.log(100000, 10))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

#### `change_of_base` (`log_diversity_a_6_10_2`), beside

`change_of_base` is `beside` (§8 B-8). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.10.2
lane: change_of_base
tool: python
type: expr
declare: euler=yes
op: simplify(m1)
```

```record
stage: 6.10.2
lane: change_of_base
seed: 5
source: beside
tool: python
kind: value
note: §8 B-8: DUPLICATE of 6.10.1 change_of_base, which draws the same instance at every seed; the sibling draws a log argument above 10^5, 6.10.1's ceiling: 390625 = 5^8 in place of 3125
tokens: 77
---
Simplify change-of-base $\frac{\log_{3}390625}{\log_{3}5}$
<|tool|>python
import sympy
print(sympy.simplify(sympy.log(390625, 3) / sympy.log(5, 3)))
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

#### `log_fraction` (`log_diversity_a_6_10_2`), beside

`log_fraction` is `beside` (§8 B-8). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.10.2
lane: log_fraction
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.10.2
lane: log_fraction
seed: 1
source: beside
tool: python
kind: value
note: §8 B-8: DUPLICATE of 6.10.1 log_fraction, which draws the same instance at every seed; the sibling draws a log argument above 10^5, 6.10.1's ceiling: 1/524288 = 2^(−19) in place of 1/512
tokens: 64
---
Evaluate log-fraction $\log_{2}\frac{1}{524288}$
<|tool|>python
import sympy
print(sympy.log(sympy.Rational(1, 524288), 2))
<|/tool|>
<|A|>−19<|/A|><|endoftext|>
```

#### `log_one` (`log_diversity_a_6_10_2`), none

`log_one` is `none`: §8 B-9: constant, every answer is 0 by the wording `\log_{b}1` (252/252 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2).

#### `power_rule` (`log_diversity_a_6_10_2`), beside

`power_rule` is `beside` (§8 B-8). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.10.2
lane: power_rule
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.10.2
lane: power_rule
seed: 9
source: beside
tool: python
kind: value
note: §8 B-8: DUPLICATE of 6.10.1 power_rule, which draws the same instance at every seed; the sibling draws a log argument above 10^5, 6.10.1's ceiling: 117649 = 7^6 in place of 49
tokens: 57
---
Simplify power-rule $\log_{7}(117649^{3})$
<|tool|>python
import sympy
print(sympy.log(117649 ** 3, 7))
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

#### `product_rule` (`log_diversity_a_6_10_2`), beside

`product_rule` is `beside` (§8 B-8). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.10.2
lane: product_rule
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.10.2
lane: product_rule
seed: 7
source: beside
tool: python
kind: value
note: §8 B-8: DUPLICATE of 6.10.1 product_rule, which draws the same instance at every seed; the sibling draws a log argument above 10^5, 6.10.1's ceiling: 1024 × 512 = 2^19 in place of 128 × 128
tokens: 68
---
Simplify product-rule $\log_{2}1024+\log_{2}512$
<|tool|>python
import sympy
print(sympy.log(1024, 2) + sympy.log(512, 2))
<|/tool|>
<|A|>19<|/A|><|endoftext|>
```

#### `affine_domain` (`log_diversity_b_6_10_2`), beside

`affine_domain` is `beside` (§8 B-8). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.10.2
lane: affine_domain
tool: python
type: int
declare: euler=yes
op: solve_for(m1, v1)
```

```record
stage: 6.10.2
lane: affine_domain
seed: 9
source: beside
tool: python
kind: value
note: §8 B-8: DUPLICATE of 6.10.1 affine_domain, which draws the same instance at every seed; the sibling draws a log argument above 10^5, 6.10.1's ceiling: 12^5 = 248832 in place of 12^3; the root −31 kept
tokens: 99
---
Solve affine-domain $\log_{12}(2x + 248894) = 5$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.log(2 * x + 248894, 12), 5), x)[0])
<|/tool|>
<|A|>−31<|/A|><|endoftext|>
```

#### `log_base` (`log_diversity_b_6_10_2`), none

`log_base` is `none`: §8 B-9: constant, every answer is 1 by the wording `\log_{b}b` (252/252 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2).

#### `log_boundary_1000` (`log_diversity_b_6_10_2`), beside

`log_boundary_1000` is `beside` (§8 B-8). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.10.2
lane: log_boundary_1000
tool: python
type: int
wording: 1000
op: evaluate(m1)
```

```record
stage: 6.10.2
lane: log_boundary_1000
seed: 1
source: beside
tool: python
kind: value
note: §8 B-8: DUPLICATE of 6.10.1 log_boundary_1000, which draws the same instance at every seed; the sibling draws a log argument above 10^5, 6.10.1's ceiling: 161051 = 11^5 in place of 1331
tokens: 56
---
Evaluate log-boundary-1000 $\log_{11}161051$
<|tool|>python
import sympy
print(sympy.log(161051, 11))
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

#### `log_equation` (`log_diversity_b_6_10_2`), beside

`log_equation` is `beside` (§8 B-8). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.10.2
lane: log_equation
tool: python
type: int
declare: euler=yes
op: solve_for(m1, v1)
```

```record
stage: 6.10.2
lane: log_equation
seed: 5
source: beside
tool: python
kind: value
note: §8 B-8: DUPLICATE of 6.10.1 log_equation, which draws the same instance at every seed; the sibling draws a log argument above 10^5, 6.10.1's ceiling: base 400 (answer 400^2 = 160,000) in place of 132
tokens: 85
---
Solve log-equation $\log_{400}x = 2$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.log(x, 400), 2), x)[0])
<|/tool|>
<|A|>160,000<|/A|><|endoftext|>
```

#### `quotient_rule` (`log_diversity_b_6_10_2`), beside

`quotient_rule` is `beside` (§8 B-8). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.10.2
lane: quotient_rule
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.10.2
lane: quotient_rule
seed: 7
source: beside
tool: python
kind: value
note: §8 B-8: DUPLICATE of 6.10.1 quotient_rule, which draws the same instance at every seed; the sibling draws a log argument above 10^5, 6.10.1's ceiling: 262144 = 2^18 in place of 256
tokens: 69
---
Simplify quotient-rule $\log_{2}262144-\log_{2}4$
<|tool|>python
import sympy
print(sympy.log(262144, 2) - sympy.log(4, 2))
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

### Substage 6.10.3

Largest admitted record of seeds 1-400: seed 24, 88 tokens.

Records: seeds 3, 24 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 362; dropped by a predicate: 38.

```lane
stage: 6.10.3
lane: log_equations
tool: python
type: int
degenerate: search(r'\\log_\{[\d,]+\}\(x\) = 1\$', q)
declare: euler=yes
op: solve_for(m1, v1)
```

```record
stage: 6.10.3
lane: log_equations
seed: 3
source: sampler
tool: python
kind: value
tokens: 73
---
Find the solution to $\log_{6}(x) = 5$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.log(x, 6) - 5, x)[0])
<|/tool|>
<|A|>7,776<|/A|><|endoftext|>
```

```record
stage: 6.10.3
lane: log_equations
seed: 24
source: sampler
tool: python
kind: value
tokens: 88
---
Find the solution to $\log_{8}(2x − 4) = 5$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.log(2 * x - 4, 8), 5), x)[0])
<|/tool|>
<|A|>16,386<|/A|><|endoftext|>
```

#### `change_of_base` (`log_diversity_a_6_10_3`)

Largest admitted record of seeds 1-400: seed 74, 81 tokens.

Records: seeds 5, 74 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 79; dropped by a predicate: 0.

```lane
stage: 6.10.3
lane: change_of_base
tool: python
type: expr
declare: euler=yes
op: simplify(m1)
```

```record
stage: 6.10.3
lane: change_of_base
seed: 5
source: sampler
tool: python
kind: value
tokens: 71
---
Simplify change-of-base $\frac{\log_{3}625}{\log_{3}5}$
<|tool|>python
import sympy
print(sympy.simplify(sympy.log(625, 3) / sympy.log(5, 3)))
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 6.10.3
lane: change_of_base
seed: 74
source: sampler
tool: python
kind: value
tokens: 81
---
Simplify change-of-base $\frac{\log_{10}531441}{\log_{10}9}$
<|tool|>python
import sympy
print(sympy.simplify(sympy.log(531441, 10) / sympy.log(9, 10)))
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

#### `log_fraction` (`log_diversity_a_6_10_3`)

Largest admitted record of seeds 1-400: seed 332, 67 tokens.

Records: seeds 3, 332 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 74; dropped by a predicate: 7.

```lane
stage: 6.10.3
lane: log_fraction
tool: python
type: int
degenerate: n[0] == n[2]
op: evaluate(m1)
```

```record
stage: 6.10.3
lane: log_fraction
seed: 3
source: sampler
tool: python
kind: value
tokens: 63
---
Evaluate log-fraction $\log_{12}\frac{1}{20736}$
<|tool|>python
import sympy
print(sympy.log(sympy.Rational(1, 20736), 12))
<|/tool|>
<|A|>−4<|/A|><|endoftext|>
```

```record
stage: 6.10.3
lane: log_fraction
seed: 332
source: sampler
tool: python
kind: value
tokens: 67
---
Evaluate log-fraction $\log_{10}\frac{1}{1000000}$
<|tool|>python
import sympy
print(sympy.log(sympy.Rational(1, 1000000), 10))
<|/tool|>
<|A|>−6<|/A|><|endoftext|>
```

#### `log_one` (`log_diversity_a_6_10_3`), none

`log_one` is `none`: §8 B-9: constant, every answer is 0 by the wording `\log_{b}1` (252/252 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2).

#### `power_rule` (`log_diversity_a_6_10_3`)

Largest admitted record of seeds 1-400: seed 291, 69 tokens.

Records: seeds 9, 291 and 340 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 291: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 79; dropped by a predicate: 0.

```lane
stage: 6.10.3
lane: power_rule
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.10.3
lane: power_rule
seed: 9
source: sampler
tool: python
kind: value
tokens: 64
---
Simplify power-rule $\log_{7}(823543^{-1})$
<|tool|>python
import sympy
print(sympy.log(sympy.Integer(823543) ** (-1), 7))
<|/tool|>
<|A|>−7<|/A|><|endoftext|>
```

```record
stage: 6.10.3
lane: power_rule
seed: 340
source: sampler
tool: python
kind: value
tokens: 67
---
Simplify power-rule $\log_{12}(248832^{-2})$
<|tool|>python
import sympy
print(sympy.log(sympy.Integer(248832) ** (-2), 12))
<|/tool|>
<|A|>−10<|/A|><|endoftext|>
```

```record
stage: 6.10.3
lane: power_rule
seed: 291
source: sampler
tool: python
kind: value
tokens: 69
---
Simplify power-rule $\log_{10}(1000000^{-7})$
<|tool|>python
import sympy
print(sympy.log(sympy.Integer(1000000) ** (-7), 10))
<|/tool|>
<|A|>−42<|/A|><|endoftext|>
```

#### `product_rule` (`log_diversity_a_6_10_3`)

Largest admitted record of seeds 1-400: seed 295, 73 tokens.

Records: seeds 7, 295 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 72; dropped by a predicate: 0.

```lane
stage: 6.10.3
lane: product_rule
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.10.3
lane: product_rule
seed: 7
source: sampler
tool: python
kind: value
tokens: 66
---
Simplify product-rule $\log_{2}128+\log_{2}128$
<|tool|>python
import sympy
print(sympy.log(128, 2) + sympy.log(128, 2))
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```record
stage: 6.10.3
lane: product_rule
seed: 295
source: sampler
tool: python
kind: value
tokens: 73
---
Simplify product-rule $\log_{10}1+\log_{10}1000000$
<|tool|>python
import sympy
print(sympy.log(1, 10) + sympy.log(1000000, 10))
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

#### `affine_domain` (`log_diversity_b_6_10_3`)

Largest admitted record of seeds 1-400: seed 110, 101 tokens.

Records: seeds 9, 110 and 368 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 110: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 79; dropped by a predicate: 0.

```lane
stage: 6.10.3
lane: affine_domain
tool: python
type: int
declare: euler=yes
op: solve_for(m1, v1)
```

```record
stage: 6.10.3
lane: affine_domain
seed: 9
source: sampler
tool: python
kind: value
tokens: 90
---
Solve affine-domain $\log_{10}(2x + 1062) = 3$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.log(2 * x + 1062, 10) - 3, x)[0])
<|/tool|>
<|A|>−31<|/A|><|endoftext|>
```

```record
stage: 6.10.3
lane: affine_domain
seed: 368
source: sampler
tool: python
kind: value
tokens: 100
---
Solve affine-domain $\log_{9}(-11x + 530451) = 6$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.log(-11 * x + 530451, 9), 6), x)[0])
<|/tool|>
<|A|>−90<|/A|><|endoftext|>
```

```record
stage: 6.10.3
lane: affine_domain
seed: 110
source: sampler
tool: python
kind: value
tokens: 101
---
Solve affine-domain $\log_{12}(10x + 249192) = 5$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.log(10 * x + 249192, 12), 5), x)[0])
<|/tool|>
<|A|>−36<|/A|><|endoftext|>
```

#### `log_base` (`log_diversity_b_6_10_3`), none

`log_base` is `none`: §8 B-9: constant, every answer is 1 by the wording `\log_{b}b` (252/252 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2).

#### `log_boundary_1000` (`log_diversity_b_6_10_3`)

Largest admitted record of seeds 1-400: seed 312, 58 tokens.

Records: seeds 1, 312 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 81; dropped by a predicate: 0.

```lane
stage: 6.10.3
lane: log_boundary_1000
tool: python
type: int
wording: 1000
op: evaluate(m1)
```

```record
stage: 6.10.3
lane: log_boundary_1000
seed: 1
source: sampler
tool: python
kind: value
tokens: 52
---
Evaluate log-boundary-1000 $\log_{9}59049$
<|tool|>python
import sympy
print(sympy.log(59049, 9))
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 6.10.3
lane: log_boundary_1000
seed: 312
source: sampler
tool: python
kind: value
tokens: 58
---
Evaluate log-boundary-1000 $\log_{10}1000000$
<|tool|>python
import sympy
print(sympy.log(1000000, 10))
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

#### `log_equation` (`log_diversity_b_6_10_3`)

Largest admitted record of seeds 1-400: seed 5, 83 tokens.

Records: seeds 5, 6, 34 and 161 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seeds 6, 34: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 29; dropped by a predicate: 50. W-CAP (2026-10-06, maintainer ruling W2): the one-step cap drops the draws of seeds 6, 34; the records of seeds 10, 29 replace them.

```lane
stage: 6.10.3
lane: log_equation
tool: python
type: int
declare: euler=yes
degenerate: any(n[1] == p[0] and n[0] >= p[1] for p in [(1, 100000), (2, 317), (3, 47), (4, 18), (5, 10), (6, 7), (7, 6), (8, 5), (9, 4), (10, 4), (11, 3), (12, 3), (13, 3), (14, 3), (15, 3), (16, 3)]) or (n[1] >= 17 and n[0] >= 2)
op: solve_for(m1, v1)
```

```record
stage: 6.10.3
lane: log_equation
seed: 5
source: sampler
tool: python
kind: value
tokens: 83
---
Solve log-equation $\log_{263}x = 2$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.log(x, 263), 2), x)[0])
<|/tool|>
<|A|>69169<|/A|><|endoftext|>
```

```record
stage: 6.10.3
lane: log_equation
seed: 161
source: sampler
tool: python
kind: value
tokens: 83
---
Solve log-equation $\log_{211}x = 2$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.log(x, 211), 2), x)[0])
<|/tool|>
<|A|>44521<|/A|><|endoftext|>
```

```record
stage: 6.10.3
lane: log_equation
seed: 10
source: sampler
tool: python
kind: value
tokens: 75
---
Solve log-equation $\log_{35}x = 2$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.log(x, 35) - 2, x)[0])
<|/tool|>
<|A|>1225<|/A|><|endoftext|>
```

```record
stage: 6.10.3
lane: log_equation
seed: 29
source: sampler
tool: python
kind: value
tokens: 80
---
Solve log-equation $\log_{79}x = 2$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.log(x, 79), 2), x)[0])
<|/tool|>
<|A|>6241<|/A|><|endoftext|>
```

#### `quotient_rule` (`log_diversity_b_6_10_3`)

Largest admitted record of seeds 1-400: seed 16, 74 tokens.

Records: seeds 7, 16 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 72; dropped by a predicate: 0.

```lane
stage: 6.10.3
lane: quotient_rule
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.10.3
lane: quotient_rule
seed: 7
source: sampler
tool: python
kind: value
tokens: 62
---
Simplify quotient-rule $\log_{3}729-\log_{3}3$
<|tool|>python
import sympy
print(sympy.log(729, 3) - sympy.log(3, 3))
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 6.10.3
lane: quotient_rule
seed: 16
source: sampler
tool: python
kind: value
tokens: 74
---
Simplify quotient-rule $\log_{10}1000000-\log_{10}1$
<|tool|>python
import sympy
print(sympy.log(1000000, 10) - sympy.log(1, 10))
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

## 6. Contract check

The program is the question's expression. Whether it is plain Python or sympy is a function of the question (a variable or a logarithm present). No hidden choice.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Mark `(…)^0` draws as a separate lane or drop them: the answer is 1 by the wording. | algebra_advanced.py:1096-1100; 64/400 draws | does not block |
| B-2 | Never draw `\log_{b}(b)` in 6.10.1. | 70/400 draws | does not block |
| B-3 | Never draw `\log_{b}(x) = 1` in 6.10.3 (the answer is b). | algebra_advanced.py:1504; 38/400 draws | does not block |
| B-4 | Write answers in canonical notation (`x^4`, `3/x^2`) and simplify `y^{0}` to 1. | braces in 267 (6.9.1), 168 (6.9.2), 366 (6.9.3) answers; `y^{0}` in 15 6.9.1 answers, seed 42 `y^4 ÷ y^4` => `y^{0}` | does not block |
| B-5 | Widen the answer range. | 6.10.1 6 distinct answers in 400 draws; 6.10.2 19 distinct answers in 400 draws | does not block |
| B-6 | Never draw equal exponents in the diversity `quotient_rule` lane (`\frac{b^{k}}{b^{k}}`): the answer `b^{0}` is 1 by the structure, and it is not simplified. | exponents.py:421-428 draws `left` and `right` independently; seed 6.9.1 degenerate draws 9/109 of seeds 1-400 (6.9.2 11/109, 6.9.3 13/109, 6.9.4 6/109) | does not block |
| B-7 | 6.9.2 draws its own instances. Its diversity regime equals 6.9.1's except for one more base and one more exponent (exponents.py:282-283), so `minus_one_base` and `one_base`, which read only the addend range (99 in both), draw 6.9.1's instance at every seed: 303/303 and 298/298 draws of seeds 1-1200 are equal. The other six 6.9.2 diversity lanes equal 6.9.1's on 222-276 of 289-310 draws (nested ranges); that overlap does not block. | seed 9 `(-1)^{47} + 80` in both substages; `scratchpad/w2a/dup.py` | blocks: `minus_one_base`, `one_base` of 6.9.2 (`beside`, DUPLICATE) |
| B-8 | 6.10.2 draws its own instances. `_LOG_ARGUMENT_CEILING` is 10^5 for both 6.10.1 and 6.10.2 (logarithms.py:165), so every 6.10.2 diversity draw of seeds 1-1200 equals 6.10.1's at the same seed (10 lanes, 2,380 draws). The sibling draws a log argument above 10^5. | seed 1 `\log_{2}\frac{1}{512}` in both substages | blocks: the 8 non-constant 6.10.2 diversity lanes (`beside`, DUPLICATE) |
| B-9 | Retire `log_one` (`\log_{b}1`) and `log_base` (`\log_{b}b`): the answer is 0 or 1 by the wording on every draw. They are the degenerate instances B-2 names; no sibling of this shape has another answer. | logarithms.py:354, :442; 252/252 draws each of seeds 1-1200, in each of 6.10.1-6.10.3 | blocks: `none` |
| B-10 | Never draw `\log_{b}\frac{1}{b}` in `log_fraction` (the answer is −1 by the structure). | logarithms.py:366 draws exponent 1; 6.10.1 17/81, 6.10.2 17/81, 6.10.3 7/81 draws of seeds 1-400 | does not block |
| B-11 | The question does not carry the generator's lane label. `Evaluate log-boundary-1000 $\log_{11}1331$` states 1000, which is no given; the lane block declares it `wording: 1000` so L30 accepts a program without it. | every `log_boundary_1000` draw | does not block |

## 9. Conventions

- A number-only exponent question is plain Python (`2 ** 3 * 2 ** 1`), with `Fraction` when a quotient is not an integer. Rejected: sympy for every question, a longer program with no gain.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- W2A (2026-09-28) checked every diversity lane block with a scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/w2a/verify.py`, not committed): every draw of seeds 1-1200 through the block's predicates, `emit.emit` (the admission fill and static checks), the body run in-process, and the typed comparator. Result: 46 record lane blocks of 6.9.1-6.10.3, 12,791 draws, 206 dropped by a predicate, 12,585 filled, emitted, run and compared, 0 mismatches, 0 fill errors. Each beside block was checked the same way on its corrected question(s). The W2A admission runs are in `/tmp/claude-1000/b26/gates/W2A.md`.
- W2A judged the diversity lanes from their draws and the generator source; the `none` and `beside` calls are the maintainer-audit items in the same classes as L6A's (constant answers, copies, DUPLICATE stages).
- Beside records are design exemplars. No sibling generator exists, so no generator emits their bytes.
- The review-only rules of STYLE.md §10 (shortest faithful form, §9) were read by hand, not checked by a tool.
- Admission (`admission admit --bands 6-6 --tools python`, this file's stages, run with all seven L6A files and quadratic.md): seeds 1-400: admitted 2628, degenerate_instance 172; held-out seeds 401-1200: admitted 5252, degenerate_instance 348. No family-side reject in either run; `check_leaf.py` prints LEAF OK on both.
