# 03 — The Induction Verb Layer (`induct_on:` / `base_case:` / `ind_hyp:` / `ind_step:`)

**Status: DESIGN ONLY. Nothing in this document has been applied.**
Band 26 sits behind the training frontier (rollback target 32.5) and is FROZEN.
Applying any of it needs the maintainer's explicit go-ahead.

**Author:** InductionDesign subagent, 2026-07-26.
**vlt thread:** `proof-verb-design`.
**Scope:** stages 26.2 (weak), 26.3 (strong), 26.4 (structural).

Every number below came out of a command I ran on this machine. Where I did not
run something, I say so.

---

## 0. What I actually measured (do not skip — three of my findings contradict the brief)

### 0.1 Where the code lives

| Thing | File |
|---|---|
| 26.2 `_build_26_2` | `src/olympiad_data/generators/proof_machinery_descent_geo.py:237` |
| 26.3 `_build_26_3` | `src/olympiad_data/generators/proof_machinery_descent_geo.py:296` |
| **26.4 `_build_26_4`** | **`src/olympiad_data/generators/proof_machinery_b3a.py:946`** — NOT in the descent_geo file, whose module docstring (line 25) still says *"Skipped by design: 26.4 … its verifier op was never built"*. That comment is stale; 26.4 exists and certifies. |
| Certifying oracle | `src/olympiad_data/certification/oracles/descent.py:326` `_induction_checks`, dispatching to `_induction_closed_form` (:475), `_induction_divisibility` (:473), `_induction_structural` |
| Canonical DSL | `src/olympiad_data/generators/trace_dsl.py` |

**Band 26 does not use `trace_dsl.Trace` at all.** Both generator files emit raw
`_step(content, operation)` strings. `recognize:`, `claim:`, `rewrite:`,
`prove_leaf:`, `case:`, `invariant:` are **not** in `trace_dsl._OPS` and are not
validated by anything. Any verb work here is therefore two jobs: register the
ops, *and* migrate the builders onto `Trace` so the validators actually run.

### 0.2 Leak / collapse census — 300 seeds per stage, run via `GeneratorRegistry`

```
26.1: raw_leak=300/300 (100%)  distinct_ans=82  modal=5.0%   distinct_q=300  distinct_trace_bodies=300
26.2: raw_leak=268/300  (89%)  distinct_ans=63  modal=3.0%   distinct_q=219  distinct_trace_bodies=63
26.3: raw_leak=300/300 (100%)  distinct_ans=9   modal=11.7%  distinct_q=71   distinct_trace_bodies=9
26.4: raw_leak=0/300     (0%)  distinct_ans=5   modal=23.0%  distinct_q=20   distinct_trace_bodies=5
```

- **26.2 reproduces the brief exactly**: 268/300 (89%), 63 distinct answers,
  3.0% modal. Confirmed.
- **26.3 is worse than 26.2 and was not on the list.** 100% leak, and the entire
  stage has **nine possible answers** (`c ∈ 1..9`, answer `S(n)=c*n^2`) and nine
  possible trace bodies. It is closer to the band-29 single-fixture failure mode
  than to a leak.
- **26.4 is pure ceremony**: 5 distinct answers and 5 distinct trace bodies over
  300 draws. Its answer, `cover(binary_tree)={leaf}∪{node}`, is a verbatim
  restatement of its own `goal:` line. It scores 0% leak only because the
  detector compares against the *question*, and the question happens to spell
  the structure in prose ("binary trees") rather than in DSL form. **It is a
  100% copy from an earlier trace line, which no current detector looks for.**
- **26.1's 100% is a detector false positive.** Its answer is `min(S)` and `S` is
  enumerated in the question, so the answer string is *necessarily* a substring.
  That is selection, not copy — 82 distinct answers and 300 distinct trace bodies
  confirm it. Do not "fix" 26.1 on the strength of that number.

### 0.3 Degenerate draws in the current 26.2 — 2,000 draws

```
d=0   in 285/2000 (14.2%)   -> the quadratic term 0*n*(n-1)/2 vanishes identically
a==d  in 196/2000 ( 9.8%)   -> the two coefficient roles become indistinguishable
```

Seed 0 hitting `d=0` was not bad luck; it is a one-in-seven event.

### 0.4 Token budget — real `ProblemFormatter` + `WordSpinner` + StarCoder2, worst of 200 draws

```
26.2 = 334 tokens    26.3 = 300    26.4 = 287
```

Ceiling is 512, truncation is right-side, the `<|A|>` block is last.

### 0.5 The `check:` line is 45 tokens of pure duplication — and dropping them is safe

`_induction_closed_form` recomputes **everything from the `prove_leaf:` line**.
Every field it reads off the `check:` line is compared only `if check_value is
not None` (descent.py:420-427). I ran the oracle directly:

```
FULL    check: induction closed_form=3*n+3*n*(n-1)/2; var=n; base=1; ...  -> VERIFIED
MINIMAL check: induction leaf=L_ind ✓                                     -> VERIFIED
MUTANT  leaf base_value=3 -> 4                                            -> REFUTED
MUTANT  leaf step_increment=3+3*k -> 3+4*k                                -> REFUTED
```

So `check: induction leaf=L_ind ✓` certifies identically and saves ~45 tokens per
trace, with mutation sensitivity intact. **Caveat I did not verify:** I grepped
the 20 `startswith("check:")` sites in `src/`; none outside `descent.py:350`
reads `check: induction` fields. I did **not** audit `scripts/`, the RL gates in
`src/olympiad_data/rl/`, or the audit harnesses for consumers that regex the
check line's payload. That audit is a prerequisite before this saving is banked.

---

## 1. Why a verb layer at all (contract argument)

Today 26.2 encodes the logical role of each line in a two-letter ID:

```
claim: B1 = S(1)=7      <- base case
claim: IH = S(k)        <- induction hypothesis
claim: ST = S(k+1)      <- step obligation
```

Three lines with the *same* op (`claim:`) and three *different* logical roles,
disambiguated only by an opaque label the model has to reverse-engineer.

Naming the role in the op **increases** determinacy: given the question "prove
by weak induction", the verb sequence becomes a fixed program, and at the
position where `ind_hyp:` is emitted there is exactly one correct token instead
of `claim:` followed by a guess between `B1`/`IH`/`ST`. This is contract-positive
under the pretraining rule "the question fixes the procedure".

It is also an RL requirement. `proof_partial_credit` is a live reward route
(`src/olympiad_data/rl/reward_routes.py`); partial credit over a proof needs to
know which step discharged which obligation. `claim: IH` is not a machine-legible
answer to that question; `ind_hyp:` is.

---

## 2. The verb grammar

All four register through `trace_dsl.register_op(name, validator)`. Payload
grammar below is exact; I ran every payload through the real `_prose_run` and
`_needs_relation` and through a live `Trace(..., strict_grounding=True).build()`
(§5) — they all pass, and every negative control below was rejected as designed.

### 2.1 `induct_on:` — declares the induction

```
induct_on: var=<v>; base=<int>; step_var=<k>; hyp=weak|strong      # arithmetic
induct_on: var=<v>; kind=structural; base={<ctors>}; ctors={<ctors>}   # structural
```

**Mechanically derivable from prior lines:** `var` is the free variable of the
closed form stated on `given:`; `base` is the index of the definitional base
value on `given:`; `step_var` is canonical (`k`, or the next unused single letter
if the instance already binds `k`); `hyp` is named by the question ("weak
induction" / "strong induction over all j≤k"); `kind`/`ctors` come from the
structure named on `given:`.

**Validator:**

```python
_INDUCT_ARITH = re.compile(r"var=([a-z]); base=(-?\d+); step_var=([a-z]); hyp=(weak|strong)")
_INDUCT_STRUCT = re.compile(r"var=[a-z]; kind=structural; base=\{[^}]+\}; ctors=\{[^}]+\}")

def _v_induct_on(payload: str) -> str | None:
    m = _INDUCT_ARITH.fullmatch(payload)
    if m:
        if m.group(1) == m.group(3):
            return "var and step_var must differ — the step variable must be fresh"
        return None
    if _INDUCT_STRUCT.fullmatch(payload):
        return None
    return ("induct_on payload must be 'var=<v>; base=<int>; step_var=<k>; "
            "hyp=weak|strong' or 'var=<v>; kind=structural; base={..}; ctors={..}'")
```

Note this is deliberately *stricter* than `_needs_relation`, which every line
satisfies trivially via its `=` signs and therefore constrains nothing.

### 2.2 `base_case:` — discharges the base obligation

```
base_case: <C>(<base>)=<computation>=<definitional value> ✓
base_case: <ctor> → <C>(<ctor>)=<computation>=<definitional value> ✓     # structural
```

The payload is not a restatement — it is the **obligation itself**: the closed
form evaluated at the base, computed, and shown equal to the definitional base
value. Example: `base_case: C(1)=3·1+5·1·0/2=3=S(1) ✓`.

**Mechanically derivable:** substitute `base` (from `induct_on:`) into the closed
form (from `given:`), evaluate, compare to the definitional base value (from
`given:`).

**Validator:** must carry `✓` and a relational symbol.

```python
def _v_discharged(payload: str) -> str | None:
    if "✓" not in payload:
        return "payload must close with ✓ — the obligation is discharged or it is not"
    return _needs_relation(payload)
```

Exactly one `base_case:` line per base constructor. The arithmetic families have
one; 26.4's structures have one each (all current families have a single base).

### 2.3 `ind_hyp:` — states the assumption, with an explicit range

```
ind_hyp: range=<k>;        <P>(<k>)=<C(k)>                          # weak
ind_hyp: range=<base>..<k>; ∀j≤<k>, <P>(j)=<C(j)>                   # strong
ind_hyp: range=subterms;   <P>(l)=<C(l)> ∧ <P>(r)=<C(r)>            # structural
```

**Mechanically derivable — and this is the strongest validator in the set.** The
weak form is *literally* the established closed form with `var` textually
replaced by `step_var`. A generator-side check can assert exactly that, which
makes `ind_hyp:` unfakeable:

```python
def _v_ind_hyp(payload: str) -> str | None:
    if not payload.startswith("range="):
        return "ind_hyp must open with range=<k>|<base>..<k>|subterms"
    return _needs_relation(payload)
```

plus a builder-level (not DSL-level) assertion, because `trace_dsl` validators
see only one payload at a time:

```python
assert hyp_body == closed_form.replace(var, step_var), \
    "ind_hyp is not the closed form with var->step_var substituted"
```

**Ruling: strong induction is a PAYLOAD VARIANT (`range=`), not a separate verb.**

Reasons, in order of weight:

1. **The logical role is identical.** `ind_hyp:` names the thing that
   `ind_step:` discharges. Weak and strong differ in the *extent* of the
   assumption, not in its role. A separate verb makes the model learn two tokens
   for one slot and fragments `proof_partial_credit`, which wants to score "did
   the trace state a hypothesis and use it", not "did it state a weak one".
2. **`range=` is question-determined, so it costs no shape determinism.** The
   question already says "weak induction" or "strong induction over all j≤k"
   (the current 26.3 templates do exactly this). The field is read off the
   question; nothing is hidden.
3. **It scales.** Weak, strong, structural, two-step (Fibonacci-shaped),
   well-founded, transfinite — that is six verbs under the separate-verb rule
   and one verb with six `range=` values under this one. The vocabulary is a
   closed set by design (`trace_dsl` docstring); do not blow it out on a
   distinction one field already carries.

The honest counter-argument: `∀j≤k` *is* a genuinely stronger assumption, and
collapsing it into a field could let a trace claim `range=1..k` while arguing
weakly. That is real — and it is why the `range=` value must be gated against
what `ind_step:` actually cites (§7, test T5). It is a test obligation, not a
reason for a second verb.

### 2.4 `ind_step:` — discharges the step obligation

```
ind_step: <C>(<k>+1)=<C>(<k>)+(<increment>)=<P>(<k>+1) ✓            # arithmetic
ind_step: <ctor> → <P>(<ctor>(..))=<C>(<ctor>(..)) ✓                # structural, one per ctor
```

**`ind_step:` is a CLOSING line, never a derivation.** It may only assert what
the immediately preceding `rw:`/`eval:` lines computed. This is the whole point
of §4: today's `rewrite: S(k+1)=S(k)+(7+0*k)` is a one-line assertion of the
step identity, which is precisely a magic jump.

**Validator:** same as `base_case:` — `✓` plus a relation. The real gate is
structural and lives in the required tests (§7, T4): between `ind_hyp:` and
`ind_step:` there must be at least two `rw:`/`eval:` lines, and the increment
asserted on `ind_step:` must be *token-identical* to the value produced on the
last `eval:` line before it.

One `ind_step:` per constructor for `kind=structural`; exactly one otherwise.

### 2.5 Line ordering (the verb program)

```
given: → goal: → route: → induct_on: → base_case: → ind_hyp:
      → {rw:|eval:|use:|fact:}+ → ind_step: → prove_leaf: → check: → eval: → answer:
```

`build()` already enforces `given:` first, one `goal:` in the first three lines,
`answer:` last, and a `check:`-or-`qed:` somewhere. The induction ordering above
is an additional builder-level assertion, not a `trace_dsl` change.

### 2.6 What `prove_leaf:` and `check:` still require

Unchanged. The oracle contract (`descent.py`) is:

- `prove_leaf: <ID> induction_skeleton closed_form=<F>; var=<v>; base=<b>; base_value=<bv>; step_var=<k>; step_increment=<inc>`
  — this line carries the **entire** certification payload and must not be
  shortened. `_induction_closed_form` recomputes `F(base)==bv` and the polynomial
  identity `F(k)+inc == F(k+1)` from it.
- `check: induction …` must exist and start with that exact prefix. Per §0.5 it
  may be reduced to `check: induction leaf=<ID> ✓`, pending the `scripts/` +
  `rl/` consumer audit.
- Structural: `kind=structural; structure=<s>; base_cases={..}; constructors={..}`
  on the leaf, `covers=complete` on the check.

**A defect this design does NOT fix, and someone should own it:**
`_induction_closed_form` has **no strong-induction mode**. It certifies
`F(k)+inc(k)==F(k+1)` — the *weak* step identity — regardless of what the trace
argues. Today's 26.3 differs from 26.2 only in one `claim: IH` string and its
closed-form family; the certificate is byte-for-byte a weak-induction
certificate. Any genuine strong-induction stage (§3.2) needs a new oracle
obligation, e.g.

```
check: induction_strong split_identity=C(j)+C(m−j)+<coupling>==C(m); vars=j,m
```

checked as an exact two-variable polynomial identity with the existing
`polynomial()` machinery. **That is new oracle code and is out of scope for a
frozen band.** Until it exists, 26.3's "strong" is trace decoration.

---

## 3. Redesigning the instance distributions

### 3.0 The pattern, and whether it applies

The brief's pattern (71.4 / 52.6.3) is: *question states the recurrence, closed
form must be derived*. **It applies, but only halfway, and the reason is the
512 ceiling. I measured it rather than assumed it.**

I built the full-fidelity version — question gives only `S(1)=a` and
`S(k+1)=S(k)+(a+d·k)`, the trace telescopes to the closed form via the Gauss
identity, certifies it by induction, and evaluates:

```
A full-fidelity (derive + certify + eval): question=52  body=454 (17 lines)  TOTAL=530
```

**530 > 512. It does not fit on the d512 seed, before any word-spinning.**
Per root `CLAUDE.md` — "shrink the INSTANCE, not the derivation" — the instance
is already at its floor (single-digit `a`,`d`; `N≤14`; two-digit intermediates).
There is nothing left to shrink. So:

> **Ruling: the derivation of the closed form and its certification by induction
> are two stages, not one, at 512 tokens.** 26.2 keeps the certification half.
> The telescoping half (Design A, §3.4) is specified here and belongs at a later,
> larger stage — exactly the case root `CLAUDE.md` describes as "this belongs at
> a later, larger stage", not as a reason to destroy a good derivation.

The leak dies anyway, because the leak was never really "the closed form is in
the question". It was **"the answer IS the closed form"**. Under the contract:

| | in the question? | verdict |
|---|---|---|
| the closed form `C(n)` | yes | **technique disclosure — legal, and often necessary** |
| the answer `S(N)` | no | **the value is computed — this is the learnable part** |

Change the deliverable from a symbol string to an integer and the copy path
evaporates without touching the question's method disclosure.

### 3.1 New 26.2 — weak induction, answer = `S(N)`

**Draw space**

```python
a = rng.randint(2, 9)          # base value / linear coefficient
d = rng.randint(1, 9)          # EXCLUDES d=0  (was 14.2% of draws)
N = rng.randint(6, 14)         # evaluation point
reject if a == d               # (was 9.8%) keeps the two coefficient roles distinct
reject if str(a*N + d*N*(N-1)//2) in question_without_spaces   # answer-substring gate
```

**Exclusions and why each one:**

| Exclusion | Reason |
|---|---|
| `d = 0` | `0*n*(n-1)/2` vanishes identically; the trace then teaches a dead subexpression and the `eval:` decomposition lines compute `0`. 14.2% of current draws. |
| `a = d` | the linear and quadratic coefficients become the same token; the model cannot learn which role each plays, and `ind_step:` becomes symmetric under a swap it should not be. 9.8% of current draws. |
| `str(S(N))` appears in the question | reintroduces the leak by coincidence (e.g. `a=2,d=1,N=6` → `S(6)=27`, harmless, but `a=9,d=2,N=9` → `S(9)=153` and `153` could collide with a spun literal). Cheap gate; 231 rejects per 2000 accepted draws in simulation. |
| **NOT excluded: `d` even vs odd** | `d·n(n−1)/2` simplifies when `d` is even. **The trace must NOT simplify it.** If it did, the trace shape would depend on the parity of `d` — a hidden property the question does not disclose — and the target would become non-unique. Canonical unsimplified form always. This is a determinism trap that is easy to fall into while "cleaning up" the notation. |

**Question template (word-spun; 8 surface variants as today).** One hard
lexical requirement:

> **Coefficients must be written `5*n`, never `5n`.** `trace_dsl._NUMBER` has a
> `(?!\w)` lookahead, so `5n` registers **no literal at all** and the `given:`
> line then fails groundedness with *"literal(s) ['5'] not stated in the
> question"*. I hit this while building the trace. It is the same class as the
> documented 24.4 defect (`4*12*a*b` rendered as `412ab`), and it is currently
> present in a live 26.2 template: `"…for the arithmetic sum a={a}, d={d}:
> S(n)=an+dn(n-1)/2."`

```
S(1)={a}, S(k+1)=S(k)+({a}+{d}*k) for k>=1, and C(n)={a}*n+{d}*n*(n-1)/2.
Certify C=S by weak induction and report S({N}).
```

**Measured outcome of the new draw space (2,000 simulated draws):**

```
leak = 0/2000 (0.0%)      distinct answers = 333      modal = 1.25%
```

against the current `268/300 (89%)`, 63 answers, 3.0% modal.

### 3.2 New 26.3 — strong induction, and a family that actually needs it

The current 26.3 family (`S(n)=c*n²`, increment `c*(2k+1)`) is provably weak
induction: the step uses `S(k)` only. Relabelling `claim: IH` to `∀j≤k` does not
make it strong.

**Replacement family — the split recurrence:**

```
T(1) = a
T(m) = T(j) + T(m−j) + 2a·j(m−j)     for EVERY 1 ≤ j < m
⟹  T(n) = a·n²
```

This genuinely requires strong induction: `T(k+1)` is expressed via `T(j)` and
`T(k+1−j)` for an arbitrary `j`, neither of which is `T(k)`.

I verified the recurrence is well-defined (j-independent) and hits `a·m²`:

```
26.3 recurrence T(m)=T(j)+T(m-j)+2a*j(m-j) is j-INDEPENDENT and equals a*m^2:
verified for a in 3,4,7 / m in 5,9,11 over 40 random j-splits each
```

**Determinism note:** the question says *"for every 1≤j<m"*, and the trace must
argue for **symbolic `j`**, never picking a concrete split. Picking one would be
an undisclosed hidden choice — the exact 27.4 failure mode. Arguing symbolically
is both the correct proof and the determinate one.

Draw space: `a ∈ 2..9`, `N ∈ 6..14`, answer `a·N²`. Simulated leak 0/2000;
53 distinct answers at the narrower `a∈2..9, N∈6..12` cut, modal 4.25% — better
than the current 9 answers / 11.7% modal but still the weakest of the three.
**Widening it is blocked by the token ceiling** (§6), which is an honest
limitation, not a design preference.

### 3.3 New 26.4 — structural induction with a computed answer

The current stage is a coverage schema whose answer restates its own goal. Give
it a recursively-defined function and a concrete term to evaluate:

```
h(leaf) = b
h(node(l,r)) = h(l) + h(r) + c
⟹  h(t) = (b+c)·L(t) − c        where L(t) = leaf count
```

Question draws `b ∈ 2..9`, `c ∈ 1..9`, and a concrete tree `t0` with `L(t0) ∈
4..7`; answer is `h(t0)`, an integer. Coverage is still certified by the same
`kind=structural` leaf, so the oracle contract is untouched — but the stage now
also teaches the constructor recursion and produces a per-instance value.
Trace and token count in §5.3.

### 3.4 Design A (deferred) — the telescoping derivation, for a larger model

Kept on record because it is the right stage once the sequence budget grows:

```
route: telescope→weak_induction→eval
fact:  F1 Σ_{j=1}^{m}j=m(m+1)/2
rw:    S(n)=a+Σ_{k=1}^{n−1}(a+d·k)=a+a(n−1)+d·(n−1)n/2  [F1]
rw:    C(n)=a·n+d·n(n−1)/2
… then the §3.1 induction and evaluation unchanged
```

Measured at **530 tokens**, 18 over. Do not ship on d512.

---

## 4. Decomposing the induction-step magic jump

Today, one line:

```
rewrite: S(k+1)=S(k)+(7+0*k)
```

The step identity — the entire mathematical content of an induction step — is
asserted. Nothing derives it. Under the SNR model this is a lookup the model
must memorise per `(a,d)` pair, which is exactly why 63 distinct trace bodies
produce 63 memorisable mappings.

**Replacement — five lines, each one transformation:**

```
<|6|> ind_hyp: range=k; S(k)=3·k+5·k(k−1)/2
<|7|> rw:   C(k+1)−C(k)=3(k+1)−3·k+5[(k+1)k−k(k−1)]/2
<|8|> eval: 3(k+1)−3·k=3
<|9|> eval: (k+1)k−k(k−1)=2·k
<|0|> eval: 3+5·2·k/2=3+5·k
<|1|> ind_step: C(k+1)=C(k)+(3+5·k)=S(k+1) ✓
```

Line by line: `rw:` forms the difference of the closed form at consecutive
indices and distributes the shared denominator — one substitution.
`eval:` at `<|8|>` collapses the linear part. `eval:` at `<|9|>` factors the
quadratic part (`k[(k+1)−(k−1)] = 2k`). `eval:` at `<|0|>` cancels the 2 against
the denominator. `ind_step:` asserts only what `<|0|>` just produced — and the
required test T4 (§7) enforces token-identity between them, so the closing line
cannot drift back into an assertion.

The strong-induction step (§5.2) decomposes the same way, through a cited
`use: square_of_sum` rather than a distribution.

This costs **+4 lines / roughly +80 tokens** over the single `rewrite:`. That is
the permanent tension named in the brief and it is why §6 exists.

---

## 5. Full traces at two seeds — built and validated, not hand-written

Everything below was produced by a live `trace_dsl.Trace(question,
max_lines=16, strict_grounding=True)` with the four verbs registered, and
`build()` returned successfully. `strict_grounding=True` is the harder mode:
every literal must appear on a line with a side built entirely from known values
by an arithmetic operator.

### 5.1 26.2 — two seeds

**Seed A — `a=3, d=5, N=9`. 463 tokens.**

```
Q: S(1)=3, S(k+1)=S(k)+(3+5*k) for k>=1, and C(n)=3*n+5*n*(n-1)/2.
   Certify C=S by weak induction and report S(9).

<|1|> given: S(1)=3; S(k+1)=S(k)+(3+5·k); C(n)=3·n+5·n(n−1)/2
<|2|> goal: S(9)
<|3|> route: weak_induction→eval
<|4|> induct_on: var=n; base=1; step_var=k; hyp=weak
<|5|> base_case: C(1)=3·1+5·1·0/2=3=S(1) ✓
<|6|> ind_hyp: range=k; S(k)=3·k+5·k(k−1)/2
<|7|> rw: C(k+1)−C(k)=3(k+1)−3·k+5[(k+1)k−k(k−1)]/2
<|8|> eval: 3(k+1)−3·k=3
<|9|> eval: (k+1)k−k(k−1)=2·k
<|0|> eval: 3+5·2·k/2=3+5·k
<|1|> ind_step: C(k+1)=C(k)+(3+5·k)=S(k+1) ✓
<|2|> prove_leaf: L_ind induction_skeleton closed_form=3*n+5*n*(n-1)/2; var=n; base=1; base_value=3; step_var=k; step_increment=3+5*k
<|3|> check: induction leaf=L_ind ✓
<|4|> eval: C(9)=3·9+5·9·(9−1)/2=27+180=207
<|5|> answer: 207
```

**Seed B — `a=7, d=2, N=12`. 469 tokens.**

```
Q: S(1)=7, S(k+1)=S(k)+(7+2*k) for k>=1, and C(n)=7*n+2*n*(n-1)/2.
   Certify C=S by weak induction and report S(12).

<|1|> given: S(1)=7; S(k+1)=S(k)+(7+2·k); C(n)=7·n+2·n(n−1)/2
<|2|> goal: S(12)
<|3|> route: weak_induction→eval
<|4|> induct_on: var=n; base=1; step_var=k; hyp=weak
<|5|> base_case: C(1)=7·1+2·1·0/2=7=S(1) ✓
<|6|> ind_hyp: range=k; S(k)=7·k+2·k(k−1)/2
<|7|> rw: C(k+1)−C(k)=7(k+1)−7·k+2[(k+1)k−k(k−1)]/2
<|8|> eval: 7(k+1)−7·k=7
<|9|> eval: (k+1)k−k(k−1)=2·k
<|0|> eval: 7+2·2·k/2=7+2·k
<|1|> ind_step: C(k+1)=C(k)+(7+2·k)=S(k+1) ✓
<|2|> prove_leaf: L_ind induction_skeleton closed_form=7*n+2*n*(n-1)/2; var=n; base=1; base_value=7; step_var=k; step_increment=7+2*k
<|3|> check: induction leaf=L_ind ✓
<|4|> eval: C(12)=7·12+2·12·(12−1)/2=84+132=216
<|5|> answer: 216
```

Note `<|4|>` writes `(9−1)` / `(12−1)` rather than `8` / `11`: under strict
grounding the value `8` is not in the question, so it must be produced. The
chained relation licenses it because the left side is built entirely from known
values with arithmetic operators.

### 5.2 26.3 — strong induction, `a=3, N=9`. 506 tokens.

```
Q: T(1)=3 and T(m)=T(j)+T(m-j)+6*j*(m-j) for every 1<=j<m.
   Certify C(n)=3*n^2 by strong induction over all j<=k, then report T(9).

<|1|> given: T(1)=3; T(m)=T(j)+T(m−j)+6·j(m−j), 1≤j<m; C(n)=3·n²
<|2|> goal: T(9)
<|3|> route: strong_induction→eval
<|4|> induct_on: var=n; base=1; step_var=k; hyp=strong
<|5|> base_case: C(1)=3·1²=3=T(1) ✓
<|6|> ind_hyp: range=1..k; ∀j≤k, T(j)=3·j²
<|7|> rw: T(k+1)=T(j)+T(k+1−j)+6·j(k+1−j), 1≤j≤k
<|8|> rw: T(k+1)=3[j²+(k+1−j)²+2·j(k+1−j)]  [IH]
<|9|> use: square_of_sum: (u+v)²=u²+2·u·v+v²
<|0|> eval: j²+(k+1−j)²+2·j(k+1−j)=[j+(k+1−j)]²
<|1|> eval: j+(k+1−j)=k+1
<|2|> ind_step: C(k+1)=3(k+1)²=T(k+1) ✓
<|3|> prove_leaf: L_ind induction_skeleton closed_form=3*n^2; var=n; base=1; base_value=3; step_var=k; step_increment=3*(2*k+1)
<|4|> check: induction leaf=L_ind ✓
<|5|> eval: C(9)=3·9²=3·81=243
<|6|> answer: 243
```

`<|8|>` is where the strong hypothesis is genuinely consumed — it substitutes
`C` for `T` at **two different indices**, `j` and `k+1−j`, neither of them `k`.
That is the observable difference from weak induction, and it is what test T5
checks.

### 5.3 26.4 — structural, `b=2, c=3`, `L(t0)=5`. 470 tokens.

```
Q: For binary trees h(leaf)=2 and h(node(l,r))=h(l)+h(r)+3. Certify h(t)=5*L(t)-3
   by structural induction over every constructor, then report h(t0) for
   t0=node(node(leaf,leaf),node(leaf,node(leaf,leaf))).

<|1|> given: h(leaf)=2; h(node(l,r))=h(l)+h(r)+3; t0=node(node(leaf,leaf),node(leaf,node(leaf,leaf)))
<|2|> goal: h(t0)
<|3|> route: structural_induction→eval
<|4|> induct_on: var=t; kind=structural; base={leaf}; ctors={node}
<|5|> base_case: leaf → h(leaf)=2; 5·L(leaf)−3=5·1−3=2 ✓
<|6|> ind_hyp: range=subterms; h(l)=5·L(l)−3 ∧ h(r)=5·L(r)−3
<|7|> rw: h(node(l,r))=(5·L(l)−3)+(5·L(r)−3)+3  [IH]
<|8|> eval: 5·L(l)+5·L(r)−3−3+3=5(L(l)+L(r))−3
<|9|> rw: L(node(l,r))=L(l)+L(r)
<|0|> ind_step: node → h(node(l,r))=5·L(node(l,r))−3 ✓
<|1|> prove_leaf: L_str induction_skeleton kind=structural; structure=binary_tree; base_cases={leaf}; constructors={node}
<|2|> check: induction leaf=L_str ✓
<|3|> eval: L(t0)=1+1+1+1+1=5
<|4|> eval: h(t0)=5·5−3=25−3=22
<|5|> answer: 22
```

The question's `5*L(t)` grounds the literal `5` (I checked
`_grounded_literals` returns `{'2','3','5'}`), so no `extra_literals` is needed.
Families with more constructors (ternary strings: `append0/1/2`) get one
`ind_step:` line per constructor; that is the only place the line count varies,
and it varies with the structure named in the question — so it is
question-determined, not free.

---

## 6. Token budget

All figures: real `ProblemFormatter` + StarCoder2 tokenizer with the 17 special
tokens, `+1` for the EOS the dataset appends. Ceiling 512, right-side
truncation, `<|A|>` block last.

| Stage | current worst/200 | proposed | worst over the whole proposed draw space | headroom at worst |
|---|---|---|---|---|
| 26.2 | 334 | 463–469 | **470** (`a=8,d=2,N=13`), 576/576 instances ≤ 490 | 42 |
| 26.3 | 300 | 506 | **504** at `a∈2..9,N∈6..14`; 517 if `a` goes to 10 | 8 |
| 26.4 | 287 | 470 | not swept — single instance measured | — |
| 26.2 Design A (telescope) | — | **530** | — | **−18, over ceiling** |

**The cost is +136 to +206 tokens, and every one of them buys derivation.**
Breakdown for 26.2: the step decomposition is +80 (§4), the base-case obligation
+29, the evaluation line +34, `induct_on:` +25, the `route:` line +11; the
minimal `check:` line gives back −45.

Where the budget forced a choice, I shrank the **instance**, never the
derivation, per the standing rule:

- `a,d ≤ 9`, `N ≤ 14` for 26.2 — every one of the 576 instances lands ≤ 490.
- `a ≤ 9`, `N ≤ 14` for 26.3. **This is the binding constraint on 26.3's answer
  diversity** — widening `a` to 15 pushes the worst case to 504–517 and eats the
  spin headroom. 26.3 therefore has ~72–126 distinct answers, notably fewer than
  26.2's 333. That is a real, unresolved weakness of the 26.3 design; the fix is
  either a shorter step decomposition or a larger sequence budget, and I do not
  have one that keeps the derivation intact.
- Design A gets deferred entirely rather than compressed.

**Caveat I did not verify:** all proposed-trace token counts are for raw
question strings. I did *not* run them through `WordSpinner`, because there is no
generator to spin. The 42-token headroom on 26.2 is my margin for that; 26.3's
8-token headroom is **not** a safe margin and must be re-measured through the
real spin path before implementation. Current 26.2 measured 334 through the full
spin path, so spinning these plain-prose questions appears cheap — but "appears"
is the right word.

---

## 7. Shape-determinism argument

**Claim: for each design, a fixed question admits exactly one verb sequence.**

**26.2.** The question fixes: the technique (`weak induction`), the recurrence
(hence `given:`), the closed form (hence `ind_hyp:`'s body by textual `n→k`
substitution), the base index (`S(1)=…` ⟹ `base=1`), and the deliverable
(`report S(N)` ⟹ `goal: S(N)` and a terminal `eval:`). The verb sequence
`induct_on → base_case → ind_hyp → rw → eval×3 → ind_step` is then forced:

- `induct_on:` payload is fully determined (§2.1) — `var` from the closed form,
  `base` from the recurrence, `step_var` canonical, `hyp` from the question.
- `base_case:` is the closed form at the base — one substitution, one value.
- `ind_hyp:` is the closed form with `n→k` — a textual operation with one output.
- The three `eval:` lines decompose `C(k+1)−C(k)` in a fixed order: linear part,
  quadratic factor, denominator cancellation. **This order is a property of the
  family, not of the instance** — every draw in the space has the same two
  polynomial parts in the same positions.
- `ind_step:` restates the last `eval:`.
- The evaluation line substitutes `N`.

The one place a second ordering could sneak in is the parity simplification of
`d·n(n−1)/2` (§3.1), which is why the canonical unsimplified form is mandatory.

**26.3.** Same argument, plus: the question says "for every 1≤j<m", which forbids
choosing a concrete `j` — so the symbolic argument is the only one available.
The `use: square_of_sum` citation is forced by the shape of `<|8|>`'s
right-hand side (a sum of two squares plus twice the cross term); there is no
alternative identity that applies.

**26.4.** The number of `ind_step:` lines equals the number of constructors,
which the question names via the structure. `L(t0)` is fixed by the term written
in the question. No branch.

**What this argument does NOT cover, and the brief already flags it:** there is
no detector in the repo for same-question → different-*trace-shape*. The exact
question collision test catches same-question → different-*answer* only. Test T6
below is my proposal for that gate, scoped to these three stages; a
curriculum-wide version is a separate project.

---

## 8. Required tests, each with the mutation that must break it

These are statements of what must exist. **I did not write them** — this is a
design doc and the band is frozen.

| # | Test | Mutation that must make it fail |
|---|---|---|
| **T1** | **Renderer coverage.** For every op emitted by 26.2/26.3/26.4, assert a renderer exists and produces a non-empty line. This is the gate the repo already learned it needs (`test_verified_goal_steps_coverage`) — a verb with no renderer silently emits nothing and the stage reverts to a magic jump. | Delete the `ind_step:` renderer entry. The trace must lose its closing line and the test must fail. If it still passes, the test is checking registration rather than output. |
| **T2** | **Verb-sequence determinism.** For 200 seeds per stage, extract the op sequence; assert it is constant within a stage (constant *modulo constructor count* for 26.4). | Make `_v_induct_on` accept a missing `hyp=` field and have the builder emit `base_case:` before `induct_on:` on odd seeds. Two distinct sequences must appear and the test must fail. |
| **T3** | **Answer is not copyable.** Over 500 draws: `str(answer)` must not appear in the whitespace-stripped question, **nor in any pre-answer trace line**, at a rate above 0%. Both halves matter — 26.4 scored 0% on the question test today while copying its own `goal:` line verbatim. | Revert 26.2's deliverable to `S(n)=<closed form>`. The rate must jump to ~89% and the test must fail. Separately, revert 26.4's answer to `cover(...)={..}∪{..}` — the trace-line half must fail even though the question half stays at 0%. |
| **T4** | **No magic jump in the step.** Between `ind_hyp:` and `ind_step:` there must be ≥2 `rw:`/`eval:` lines, and the increment expression on `ind_step:` must be token-identical to the value produced on the last `eval:` before it. | Replace the four derivation lines with the single current `rewrite: S(k+1)=S(k)+(a+d*k)`. The line-count assertion must fail. Separately, change `ind_step:`'s increment to `(a+d*k+0)` — the token-identity assertion must fail while the line count still passes, proving the two halves are independent. |
| **T5** | **`range=strong` is earned.** When `induct_on:` carries `hyp=strong`, assert the `ind_hyp:` line uses `range=<base>..<k>` **and** that some line between `ind_hyp:` and `ind_step:` substitutes the closed form at an index other than `step_var`. | Take the *current* 26.3 (weak family, `IH` relabelled to `∀j≤k`) and run it through this test. It must fail — that is the whole point, since today's 26.3 certifies a weak identity under a strong label. |
| **T6** | **Same question → same trace.** Group 2,000 draws by whitespace-stripped question text; within each group assert every trace body is byte-identical. | Draw the evaluation point `N` independently of the question template (i.e. do not state it in the question). Groups must appear with differing bodies and the test must fail. This is the shape-collision gate §7 says the repo lacks. |
| **T7** | **Degeneracy exclusion.** Over 2,000 draws assert `d != 0` and `a != d` for 26.2, and `L(t0) ≥ 4` for 26.4. | Restore `d = rng.randint(0, 6)`. `d=0` must appear at ~14% and the test must fail. |
| **T8** | **Certification survives the rewrite.** `scripts/certify_stage_samples.py --stage 26.2 --expect C2` (and 26.3, 26.4) over ≥250 samples, 0 refutes. Plus: mutate the emitted `base_value` and the emitted `step_increment` and assert the oracle REFUTES both. | Already run by hand against `_induction_checks`: `base_value 3→4` → REFUTED, `step_increment 3+3*k → 3+4*k` → REFUTED. The test must encode this, otherwise it is asserting that certification *ran*, not that it *bites*. |
| **T9** | **Token ceiling.** Add 26.2/26.3/26.4 to `REPAIRED` in `tests/generators/test_token_budget_repair.py`. | Raise `N` to 25 in 26.2. The worst-case must exceed 512 and the test must fail with the answer block truncated. |
| **T10** | **Question writes `*` explicitly.** Assert no question template contains a digit immediately followed by a letter (`5n`). | Restore the live template `"S(n)=an+dn(n-1)/2"`. The test must fail — and the *reason* it matters is that `trace_dsl` groundedness then rejects the `given:` line, which I hit and reproduced. |

---

## 9. Open risks and things I did not verify

1. **The whole band is frozen.** Nothing here is applied. Applying it needs
   The maintainer's go-ahead, and 26.x is behind the 32.5 rollback target.
2. **The minimal `check:` line is only *partly* cleared.** I verified the
   `descent.py` oracle and grepped `src/`. I did **not** audit `scripts/`, the
   RL gates under `src/olympiad_data/rl/`, or the audit harnesses for consumers
   that parse `check:` payload fields. If any of them do, the 45-token saving
   disappears and 26.3 goes over the ceiling.
3. **26.3 has 8 tokens of headroom and no spin measurement.** This is the
   weakest part of the design. If spinning costs more than 8 tokens the stage
   truncates its own answer, which is the exact failure the ceiling exists to
   prevent. Re-measure through `WordSpinner` before implementing.
4. **26.3's answer space stays small (~72–126)** because the token ceiling caps
   `a` and `N`. Better than today's 9, but it is the least-improved of the three
   and I have no fix that preserves the derivation.
5. **The strong-induction oracle does not exist.** `_induction_closed_form`
   certifies the weak step identity regardless of the argument. The proposed
   `check: induction_strong split_identity=…` is new oracle code and is
   unwritten and unvalidated. Until it lands, 26.3's certificate does not
   distinguish strong from weak — and neither did the old one, so this is not a
   regression, but it is a hole this design does not close.
6. **I did not run the full test suite.** No code was modified, so there was
   nothing to regress, but I also cannot report a green gate.
7. **No trained-model evidence.** Every claim here is about data properties
   (leak rate, answer entropy, trace determinism, token count). Whether the
   verb layer actually improves `gen_em` on band 26 is untested and untestable
   without a run.
8. **Design A's 530-token figure is for one instance** (`a=3,d=3,N=9`), not the
   worst of a swept space. The real worst case is higher, which only strengthens
   the "does not fit" conclusion.
9. **`_prose_run` accepts these payloads but the English is real.** 26.4's
   existing `case: append0 -> P(s) implies P(s append 0)` uses the English words
   *implies* and *append*; my `ind_step:` replacement drops *implies* but the
   constructor names still read as English. The builder's 4-consecutive-word
   rule does not catch this because math symbols break the runs. That is a
   pre-existing notation debt in this band, not something this design fixes.
