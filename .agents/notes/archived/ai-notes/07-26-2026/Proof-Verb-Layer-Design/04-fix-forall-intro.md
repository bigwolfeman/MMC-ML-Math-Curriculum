# `fix:` — universal-quantifier introduction

**Date:** 2026-07-26 · **Status:** DESIGN ONLY. No generator, test, curriculum
file or DSL file was modified. Everything empirical below was produced by two
throwaway probes in the session scratchpad that register `fix` **in-process
only**:

- `.../scratchpad/fix_probe.py` — builds all three stages through the real
  `trace_dsl.Trace` with `strict_grounding=True`, and tokenizes through the real
  `ProblemFormatter` + StarCoder2 tokenizer.
- `.../scratchpad/fix_gates.py` — mutation tests for the proposed gates plus the
  answer-distribution scan.

Sibling docs: `01-what-we-need-to-build.md` (the verb-layer list),
`05-trace-shape-detector-findings.md` (the shape detector this design depends
on).

---

## 1. The gap claim is HALF WRONG — corrected

The brief said: *"Every universal claim today is discharged by exhaustive check
over a finite domain… `fix:` is the single genuinely absent logical move."*

I ran the candidates rather than name-scanning them. **Two of the three
ingredients already exist in the corpus, in different bands, and neither knows
about the other.**

### 1a. The binder machinery exists — stage 24.7, and it is ceremony

`PYTHONPATH=src ./.venv/bin/python`, `GeneratorRegistry.for_stage("24.7")`,
seeds 1 and 7:

```
given: statement="forall n:Int, n^4>=0"; domain=Int
goal: forall_intro(n)->open(T1); fresh(n0)
recognize: strategy=givens_goal_normalization
normalize: vars={n0:Int}; hypotheses={}; target=T1
claim: T1 = n0^4 >= 0
use: forall_intro binder=n; eigenvariable=n0; fresh={n0}
check: nd_scope eigenvariable=n0; fresh_in=statement; open_goals={T1}
check: nd_close T1 by=even_power_nonneg; open_goals={}
answer: n^4>=0
```

So `forall_intro` with a fresh eigenvariable, a scope check, and an oracle
(`certification/oracles/formal_nd.py:219-227`) that enforces the eigenvariable
is named and listed in `fresh={…}` — **all already shipped.** But:

- **`check: nd_close T1 by=even_power_nonneg` is the whole mathematical
  content**, and it is a label. There is no derivation. The model learns the
  bookkeeping of ∀-intro without ever seeing an argument that is uniform in the
  fixed variable.
- **The answer is a 100% leak.** `answer: n^4>=0` is a verbatim substring of the
  question (*"…for n^4>=0 over all integers n…"*). Under the 10-15× answer
  weighting this is the exact failure the repo's leak rule names.
- Band 24 is **behind the 32.5 rollback frontier** → frozen debt, not fixable
  now.

### 1b. The uniform derivation exists — stages 13.6 / 13.8 — with a clean answer

Run output, `ProveExtremumGenerator` (13.8), seeds 1 and 7:

```
given: f(x)=x²−14x+61          given: f(x)=−x²−16x−64
goal: min f                     goal: max f
rw: x²−14x+61 = (x−7)²−49+61 = (x−7)²+12
use: sq_nonneg(x−7): (x−7)² ≥ 0 → f ≥ 12
eq_iff: x=7 ← (x−7)²=0
check: f(7) = 49−98+61 = 12 ✓
answer: 12                      answer: 0
```

**`x` is never bound to a number in the load-bearing lines.** `(x−7)² ≥ 0 → f ≥
12` is exactly a generic-element argument over ℝ, and the answer (12) is a
computed value absent from the question. 13.6 does the same for two and three
free variables. This is a working existence proof that the design the brief
hoped for is achievable — it is already achieved, just not labelled, not framed
as a universal, and frozen behind the frontier.

### 1c. Finite case-splits over an infinite domain exist — 18.6 / 18.7 / 84.5

```
18.6  given: x^2==3 (mod 4)
      lemma: L_qr square-residue table mod 4 = {0,1}
      eval: {x^2 mod 4 : x in 0..3} = {0,1}
      answer: {0,1}
```

`certification/oracles/number_theory.py:1291` recomputes
`{(v*v)%modulus for v in range(modulus)}`. Because every integer's residue lies
in `0..m−1`, this **is** a complete proof of a statement about all of ℤ. The
answer `{0,1}` / `{0,1,4,7}` is computed and not in the question.

### 1d. What is actually missing

| ingredient | exists? | where |
|---|---|---|
| ∀-binder + freshness bookkeeping | ✅ | 24.7 (frozen, ceremony, leaked answer) |
| a derivation uniform in the bound variable | ✅ | 13.6/13.8 (frozen, no ∀ framing) |
| finite exhaustive case-split over ℤ | ✅ | 18.6/18.7/84.5 |
| **a question that ASKS a universal over an infinite domain AND a trace that discharges it with a visible uniform derivation** | ❌ | **nowhere** |

Two further honest corrections to the induction picture, since ∀ over ℕ is the
obvious alternative route:

- **26.2/26.3** put the real work in the *oracle*. `oracles/descent.py:376`
  substitutes the unbound symbol `k` and checks a polynomial identity — a
  genuine ∀k argument — but the **trace** the model trains on only declares
  `claim: IH = S(k)` / `rewrite: S(k+1)=S(k)+(2+2*k)` and never expands
  anything. Verified by running 26.2 (output in §5.2's motivation). Plus 26.2's
  answer `S(n)=2*n+2*n*(n-1)/2` is verbatim in its own `given:` line — the 89%
  leak already recorded in doc 01.
- **57.3** is pure string-matching (`"P(n)" in ih and "P(n+1)" in step`) and band
  57 is retired anyway.
- `oracles/_ops_synthesis.py` contains a genuine `_induction_divisibility`
  residue-sweep certifier that **no generator ever calls** — dead code that was
  built for exactly the family §5.1 proposes.

**Net:** the move is absent, but the parts are not. The design below is
therefore mostly *composition*, which is the cheaper and safer kind of work.

---

## 2. The `fix:` verb

### 2.1 Payload grammar

```
fix: <vars>∈<domain>[; <side-condition>]*
```

- `<vars>` — one or more comma-separated identifiers: `n`, `a,b`, `g`.
- `<domain>` — an **infinite or abstract** domain symbol:
  `ℕ ℤ ℚ ℝ ℂ ℤ⁺ ℝ⁺ ℚ⁺ ℤ[x]`, or a single capital identifier bound in `given:`
  to a structure class (`G∈Grp`).
- `<side-condition>` — optional relational constraints that **must mention a
  fixed variable** (`ord(g)=12`). Anything else belongs in `given:`.

Examples that occur in §5:

```
fix: n∈ℤ
fix: g∈G; ord(g)=12
```

**No freshness/arbitrariness field.** 24.7 carries `fresh={n0}` and a separate
eigenvariable symbol `n0`; I deliberately drop both.

- The eigenvariable rename is ND bookkeeping that buys nothing here and costs a
  symbol change on every downstream line.
- `arb={n}` after `n∈ℤ` restates `n∈ℤ`. Under the repo's own SNR rule a
  redundant field is noise, and a verb whose payload only restates itself is a
  wrapper that wraps nothing. **Arbitrariness is what the verb `fix:` *means*;
  that is the entire reason for a dedicated verb instead of `given:`.**

The arbitrariness is instead enforced structurally, by the purity rule in §2.3
— which is stronger than a marker, because a marker can be emitted while the
trace instantiates anyway.

### 2.2 The validator for `trace_dsl.py`

```python
_INFINITE_DOMAINS = frozenset({"ℕ","ℤ","ℚ","ℝ","ℂ","ℤ⁺","ℝ⁺","ℚ⁺","ℤ[x]"})
_FINITE_DOMAIN = re.compile(r"^(ℤ_\d+|\{.*\}|\[.*\])$")
_FIX_HEAD = re.compile(r"^([A-Za-z]\w*(?:,[A-Za-z]\w*)*)∈([^\s;]+)$")

def _v_fix(payload: str) -> str | None:
    parts = [p.strip() for p in payload.split(";")]
    m = _FIX_HEAD.fullmatch(parts[0])
    if not m:
        return "fix head must be 'v[,v...]∈D'"
    vars_, dom = m.group(1).split(","), m.group(2)
    if _FINITE_DOMAIN.fullmatch(dom):
        return (f"fix requires an infinite/abstract domain; {dom} is finite "
                f"— enumerate with case:")
    if dom not in _INFINITE_DOMAINS and not re.fullmatch(r"[A-Z]\w*", dom):
        return f"unknown domain {dom!r}"
    for cond in parts[1:]:
        if not re.search(r"[=≥≤<>≠∈∣≡]", cond):
            return f"fix side-condition must be relational: {cond!r}"
        if not any(re.search(rf"\b{re.escape(v)}\b", cond) for v in vars_):
            return (f"fix side-condition {cond!r} does not mention a fixed "
                    f"variable — it belongs in given:")
    return None

register_op("fix", _v_fix)
```

**The finite-domain rejection is the anti-ceremony gate and it is the most
important line in the validator.** Without it, a 34.8-shaped stage can wear the
verb over `ℤ_5` and enumerate — which is precisely the failure mode `fix:`
exists to distinguish itself from. `fix:` over a finite domain is never
necessary and always a tell.

The payload is symbolic throughout (`∈`, `∀`, `∣`), so it passes the ≤3-word
prose gate with room to spare.

### 2.3 Cross-line coupling rules for `Trace.build()`

These cannot live in the payload validator — they are relations between lines,
so they belong beside `_validate_groundedness` / `_validate_citations`. All five
are implemented and mutation-tested in the probe (§7).

1. **At most one `fix:` per trace.** Multiple universals over a tuple use one
   line: `fix: a,b∈ℝ`. Nested `fix:` would make the discharge order a hidden
   choice.
2. **`fix:` follows `goal:` and precedes every derivation line.** The goal states
   the universal; `fix:` opens it; everything after is inside the scope.
3. **Purity — no line strictly between `fix:` and the closing `qed:` may pin a
   fixed variable to a numeral.** Reject any match of
   `(?<![\w(])<var>\s*=\s*[−-]?\d`. This is the *"the generic element must not
   be secretly concrete"* requirement, mechanised. Note it correctly permits
   `ord(g)=12` (constrains a *function* of `g`, and `g` still ranges over
   infinitely many elements of infinitely many groups) and `n≡3 (\bmod 5)`
   (class membership, not instantiation) while rejecting `n=3`.
4. **Discharge shape** — see §3.
5. **Case exhaustiveness** — if a `fix:`d trace emits `case:` lines, their
   residues must be exactly `0..m−1` in ascending order, with `m` stated in the
   question. This is 18.6/18.7's discipline promoted from oracle to builder, and
   it is what makes a finite case-split a legitimate proof of an infinite claim
   *and* makes the trace shape unique (§6).

### 2.4 Renderer requirement

`fix:` is a first-class op emitted directly by `Trace.atom("fix", …)`, so the
`verified_goal_steps` class of bug (op with no renderer → no derivation line →
silent magic jump) does not apply *by that route*. It applies by another: the
**band 71-84 / 58-62 renderer registries** are the ones that translate structured
`checks`/`leaves` records into lines. If a `fix:`-based op is ever added to a
`verified_goal*` family, it needs an entry in `verified_goal_steps.py` /
`verified_goal_leaf_steps.py` and the coverage test in §7 catches its absence.
Stated explicitly because that is exactly how 246 stages went silently
unlearnable.

---

## 3. Discharging the universal — `qed:`, not a new verb

**Decision: reuse `qed:` with a mandated payload shape. Do not add a `gen:` /
`forall_close:` verb.**

```
qed: fix(<vars>) → ∀<vars>∈<domain>: <conclusion>
```

Validator (cross-line, in `build()`):

```python
_QED_DISCHARGE = re.compile(r"^fix\(([A-Za-z]\w*(?:,[A-Za-z]\w*)*)\)\s*→\s*∀")
```
plus: the variable list must equal `fix:`'s, and `∈<domain>` must match.

**Why the generalization step must be rendered at all.** Everything between
`fix:` and the end is true *of the fixed element*. "Therefore ∀" is a separate
inference with a real soundness side-condition (no assumption in scope may
mention the fixed variable). If the trace ends at the last computation, the move
from `P(n)` to `∀n P(n)` is a magic jump — the model never sees the
transformation, which is exactly what the no-magic-jump rule forbids.

**Why not a new verb.** Four reasons, in order of weight:

1. `build()` already hard-requires a `check:` or `qed:` line. Reusing `qed:`
   means the closing line's *existence* is structurally guaranteed by machinery
   that already exists; a new verb would need its own presence check, which is
   one more thing to forget.
2. `fix:` … `qed: fix(v) → ∀…` is a **matched bracket**, checkable by one
   function. Two independent new verbs are two independent things to get wrong.
3. The corpus has 55 verbs. CLAUDE.md's wrapper-that-wraps-nothing rule (19
   stages that are 3 generators) applies to vocabulary too. `qed:` already means
   "the goal is now established"; ∀-generalization is a *shape* of that, not a
   different act.
4. `qed:` is already used by 35 stages, so the token has established statistics.
   A brand-new closing token that appears in three stages is a rare-token
   liability at the highest-weighted end of the trace.

**Cost, stated honestly:** the `qed:` payload restates the goal. That is
standard proof form and it is *not* an answer leak — the leak rule governs the
`answer:` token, and §4 keeps the answer disjoint from the goal. But it does mean
`qed:` is a partially predictable line. It is cheap (≈12 tokens) and it carries
the one thing nothing else does: the name of the variable being generalized.

---

## 4. THE ANSWER PROBLEM — resolution

### 4.1 The principle

> **In a generic-element proof, the answer is the object the uniform argument
> CONSTRUCTS, never the proposition it establishes.**

A correct universal proof does not merely certify — somewhere it produces a
value that is a function of the instance and that nobody can write down without
running the derivation. That value is the answer.

The corollary is the useful part, because it turns the tension into a *design
gate*:

> **If a proposed ∀-stage has no such constructed object, it has no derivation
> either. The absence of a non-leaked witness is the diagnostic that the stage
> is ceremony — not an inconvenience to work around.**

24.7 is the worked example of the failure: no constructed object exists, so its
only available answer was the statement, so it leaked 100%. That was predictable
from the trace shape before anyone measured it.

### 4.2 Why the alternatives lose

| candidate | verdict |
|---|---|
| the statement itself | 100% leak (24.7 measured). Also redundant with `qed:`. |
| `true` / `proved` / `qed` | constant answer. Repo has 31 measured single-answer stages; 100% accuracy there is guaranteed and meaningless. |
| `attained` / `no_solution` (84.5's actual answer) | one bit. The wave-2 answer-collapse sweep exists precisely to kill this shape. |
| the eigenvariable name | stated in the question. |
| **the constructed object** | **adopted** |

### 4.3 Three witness archetypes, each with existing prior art

| archetype | constructed object | answer type | prior art |
|---|---|---|---|
| **image set** | `S = {P(r) mod m : r ∈ ℤ_m}` | set | 18.6 answers `{0,1,4,7}` — computed, 0% leak |
| **symbolic residual** | `Q(n) = P(n+1) − P(n)` expanded | polynomial | none — new |
| **extremal / reduced constant** | the tight bound, or `k/gcd(k,d)` | number(+cert) | 13.8 answers `12` — computed, 0% leak |

Two of three are already demonstrated to work in the corpus. That is the reason
to believe the design rather than hope for it.

### 4.4 Measured, on 300 draws each (`fix_gates.py` PART 2)

```
34.13 residue image : 47 distinct / 300 draws | modal '{1,3}'      6.7% | verbatim leak  0.0%
34.14 forward diff  : 277 distinct / 300 draws | modal '9n²+21n+15' 1.0% | verbatim leak  0.0%
38.14 ord(g^d) naive:  29 distinct / 300 draws | modal 3            7.0% | verbatim leak 63.0%   <-- REJECTED
38.14 composite     :  51 distinct / 300 draws | modal 'ord=3;gcd=3' 8.3% | verbatim leak  0.0%  <-- ADOPTED
```

**The 38.14 63% row is the design lesson and I am keeping it in the record.** A
bare single-digit answer is a substring of almost any question containing digits,
so it registers as a leak under the repo's own substring detector — and the
detector is *right* to flag it: a model that learns "copy a digit from the
question" scores on it. The fix is the repo's established verdict+witness shape
(34.8's `true,checked=8`, 15.5's `not possible,balance=30`): answer
`ord=3;gcd=3`. 0% leak, 51 distinct, 8.3% modal.

A second degeneracy the scan exposed: drawing `d` uniformly gives `gcd(k,d)=1`
often, and then `ord(g^d)=k`, which **is** the stated `ord(g)`. That whole lane
is a copy. Draws must enforce `gcd(k,d)>1`, outcome-first (pick the target order
first, then a `d` realising it) — the same recipe as the wave-2 balance fixes.
The numbers above are with that enforced.

---

## 5. Three stages

All traces below are **verbatim probe output**, built through the real
`trace_dsl.Trace` with `strict_grounding=True`. Token counts are through the
real `ProblemFormatter` + StarCoder2 tokenizer with the 17 special tokens added.

### 5.1 Stage 34.13 — residue image over ℤ (`fix:` + exhaustive case-split)

**Claim proved:** `∀n∈ℤ: P(n) mod m ∈ S`.
**Constructed object / answer:** `S`, the image of `P` in ℤ_m.

**Question template** (word-spun per the NL/DSL split; the *shape-determining
disclosures* are fixed):

> *Fix an arbitrary integer n and split on its residue mod **{m}**. For
> P(n)=**{poly}**, report the set of values P(n) takes mod **{m}**, valid for
> every integer n.*

Disclosed, and therefore shape-fixing: the method (`fix` + residue split), the
modulus `m` (→ exactly `m` `case:` lines), the polynomial (→ each case's
arithmetic). Not disclosed: the image set.

**Seed A** — `P(n)=n²+3n+1`, `m=5` — **384 tokens**

```
given: P(n)=1n²+3n+1; n∈ℤ; m=5
goal: ∀n∈ℤ: P(n)\bmod 5∈?
route: forall_intro(residue_split 5)
fix: n∈ℤ
use: mod_hom: n≡n′ (\bmod 5) → P(n)≡P(n′) (\bmod 5)
case: n≡0: P≡1·0²+3·0+1=1≡1
case: n≡1: P≡1·1²+3·1+1=5≡0
case: n≡2: P≡1·2²+3·2+1=11≡1
case: n≡3: P≡1·3²+3·3+1=19≡4
case: n≡4: P≡1·4²+3·4+1=29≡4
gate: img={1,0,1,4,4}→{0,1,4}
qed: fix(n) → ∀n∈ℤ: P(n)\bmod 5∈{0,1,4}
answer: {0,1,4}
```

**Seed B** — `P(n)=3n²+2n+5`, `m=6` — **439 tokens**

```
given: P(n)=3n²+2n+5; n∈ℤ; m=6
goal: ∀n∈ℤ: P(n)\bmod 6∈?
route: forall_intro(residue_split 6)
fix: n∈ℤ
use: mod_hom: n≡n′ (\bmod 6) → P(n)≡P(n′) (\bmod 6)
case: n≡0: P≡3·0²+2·0+5=5≡5
case: n≡1: P≡3·1²+2·1+5=10≡4
case: n≡2: P≡3·2²+2·2+5=21≡3
case: n≡3: P≡3·3²+2·3+5=38≡2
case: n≡4: P≡3·4²+2·4+5=61≡1
case: n≡5: P≡3·5²+2·5+5=90≡0
gate: img={5,4,3,2,1,0}→{0,1,2,3,4,5}
qed: fix(n) → ∀n∈ℤ: P(n)\bmod 6∈{0,1,2,3,4,5}
answer: {0,1,2,3,4,5}
```

**The generic-element content is the `use: mod_hom` line.** It is the only line
about arbitrary `n`, and it is what licenses the finite split — without it the
`case:` lines are five statements about five integers rather than a proof about
all of them. That line is the whole point of the stage.

**Answer not leaked:** the image set is nowhere in the question. Measured 0.0%
verbatim leak over 300 draws, 47 distinct, modal 6.7%.

**Token budget:** measured `m=4 → 363`, `m=5 → 384`, `m=6 → 439`, `m=7 → 454`.
**Cap `m ≤ 6`.** `m=7` at 454 leaves only 58 tokens of headroom, and the answer
block is last — an over-budget draw loses the answer, not a tail. Per the repair
standard, shrink the instance (cap `m`, keep coefficients ≤ 9), never the
derivation.

**Note this stage subsumes divisibility identities and why they are NOT their
own stage.** `∀n: m ∣ P(n)` is exactly `image = {0}`. As a standalone stage its
constructed object is the constant `0`, which is a single-answer stage by
construction. This is §4.1's diagnostic firing correctly: the classic
"6 ∣ n³−n" is a *bad* pretraining target as usually posed, and the honest repair
is to ask for the image rather than for a yes/no.

### 5.2 Stage 34.14 — forward difference over ℤ (`fix:`, no cases)

**Claim proved:** `∀n∈ℤ: P(n+1) − P(n) = Q(n)`.
**Constructed object / answer:** `Q`, the expanded difference polynomial.

This is the **induction-step primitive** that doc 01 showed 26.2/26.3 declare but
never perform. It is the missing half: 26.2's oracle does the polynomial identity
in `k`; nothing in the corpus shows a model how.

**Question template:**

> *Fix an arbitrary integer n and expand. For P(n)=**{poly}**, give the forward
> difference P(n+1)−P(n) as an expanded polynomial in n.*

**Seed A** — `P(n)=2n³−n²+4n−3` — **392 tokens**

```
given: P(n)=2n³−n²+4n−3; n∈ℤ
goal: ∀n∈ℤ: P(n+1)−P(n)=?
route: forall_intro(expand)
fix: n∈ℤ
sub: P(n+1)=2(n+1)³−(n+1)²+4(n+1)−3
rw: (n+1)³=n³+3n²+3n+1
rw: (n+1)²=n²+2n+1
eval: P(n+1)=2n³+6n²+6n+2−n²−2n−1+4n+4−3
eval: P(n+1)=2n³+5n²+8n+2
eval: P(n+1)−P(n)=(2n³+5n²+8n+2)−(2n³−n²+4n−3)=6n²+4n+5
qed: fix(n) → ∀n∈ℤ: P(n+1)−P(n)=6n²+4n+5
answer: 6n²+4n+5
```

**Seed B** — `P(n)=n³+4n²−2n+5` — **387 tokens**

```
given: P(n)=n³+4n²−2n+5; n∈ℤ
goal: ∀n∈ℤ: P(n+1)−P(n)=?
route: forall_intro(expand)
fix: n∈ℤ
sub: P(n+1)=(n+1)³+4(n+1)²−2(n+1)+5
rw: (n+1)³=n³+3n²+3n+1
rw: (n+1)²=n²+2n+1
eval: P(n+1)=n³+3n²+3n+1+4n²+8n+4−2n−2+5
eval: P(n+1)=n³+7n²+9n+8
eval: P(n+1)−P(n)=(n³+7n²+9n+8)−(n³+4n²−2n+5)=3n²+11n+3
qed: fix(n) → ∀n∈ℤ: P(n+1)−P(n)=3n²+11n+3
answer: 3n²+11n+3
```

**Answer not leaked:** `Q`'s coefficients `(3a, 3a+2b, a+b+c)` require the
binomial expansion — nothing in the question is `Q`. Measured 0.0% leak, **277
distinct answers in 300 draws, modal 1.0%.** This is the strongest answer
distribution of the three by a wide margin.

**Token budget:** 387-392 measured, comfortable. Degree is capped at 3 by design
— a quartic adds a fourth `rw:` and a longer `eval:` and should be measured
before being allowed.

### 5.3 Stage 38.14 — order of a power in an ARBITRARY group

**Claim proved:** `∀G, ∀g∈G with ord(g)=k: ord(g^d) = k/gcd(k,d)`.
**Constructed object / answer:** that order, plus the gcd certificate.

This fills the gap doc 01 identified after the abstract-algebra correction: all
46 stages in bands 38-40 compute **inside a concrete `Z_n`**; nothing reasons
about an arbitrary structure. This trace never names a group.

**Question template:**

> *Fix an arbitrary group G and an arbitrary g∈G with ord(g)=**{k}**. By
> reducing the divisibility condition, report ord(g^**{d}**) and the gcd used.*

**Seed A** — `k=12, d=8` — **281 tokens**

```
given: G∈Grp; g∈G; ord(g)=12; d=8
goal: ∀g∈G: ord(g)=12 → ord(g^8)=?
route: forall_intro(order_reduction)
fix: g∈G; ord(g)=12
rw: (g^8)^t=g^{8t}; g^{8t}=e ↔ 12∣8t
eval: \gcd(8,12)=4
eval: 12÷4=3, 8÷4=2
rw: 12∣8t ↔ 3∣2t
gate: \gcd(3,2)=1 → 3∣t
eval: min{t∈ℤ⁺: 3∣t}=3
qed: fix(g) → ∀g∈G: ord(g)=12 → ord(g^8)=3
answer: ord=3;gcd=4
```

**Seed B** — `k=18, d=15` — **292 tokens**

```
given: G∈Grp; g∈G; ord(g)=18; d=15
goal: ∀g∈G: ord(g)=18 → ord(g^15)=?
route: forall_intro(order_reduction)
fix: g∈G; ord(g)=18
rw: (g^15)^t=g^{15t}; g^{15t}=e ↔ 18∣15t
eval: \gcd(15,18)=3
eval: 18÷3=6, 15÷3=5
rw: 18∣15t ↔ 6∣5t
gate: \gcd(6,5)=1 → 6∣t
eval: min{t∈ℤ⁺: 6∣t}=6
qed: fix(g) → ∀g∈G: ord(g)=18 → ord(g^15)=6
answer: ord=6;gcd=3
```

(The probe emitted the bare `answer: 3` / `answer: 6`; §4.4 measured that shape
at 63% substring leak and replaced it with the composite shown here, which
measured 0.0%. The trace lines are otherwise unchanged.)

**Uniformity is visible and load-bearing:** every line uses only `ord(g)=k` and
group axioms. No concrete group appears. That is the "argument must be uniform in
the fixed variable, and that must be visible in the trace" requirement satisfied
by construction rather than by assertion.

**Draw constraints (from §4.4):** enforce `gcd(k,d) > 1` (else the answer is the
stated `k`) and pick the target order outcome-first. `k ∈ [6,30]`, `d ∈ [2,k)`.

**Token budget:** 281-292 measured. Roomiest of the three.

---

## 6. Shape-determinism argument, per stage

The test is doc 05's Tier 1: *a byte-identical question must produce a
byte-identical verb sequence.*

**34.13.** Sequence is `given, goal, route, fix, use, case×m, gate, qed, answer`.
The only variable-length element is `case×m`, and **`m` is stated in the
question** — twice, in fact ("mod {m}"). Residues are emitted `0..m−1` in
ascending order, enforced by coupling rule 5, so even the case *order* is not an
RNG choice. Each case's arithmetic is fixed by the stated polynomial. **One verb
sequence per question.** ✅

This is the stage where the danger was real: doc 05's 82.2 violation is exactly
"`eval:` count varies with an undisclosed domain size." Rule 5 + the disclosed
modulus is the 27.4/82.2 recipe applied pre-emptively.

**34.14.** Sequence is fixed at 12 lines with no branch at all: `given, goal,
route, fix, sub, rw, rw, eval, eval, eval, qed, answer`. Degree is pinned to 3
by the generator, so even the two `rw:` expansion lines are constant in count.
**One verb sequence, full stop.** ✅
*Tier 2 note:* with numerals masked, all draws collapse into one bucket with an
identical shape, so 34.14 will be silent in Tier 2 as well.

**38.14.** Sequence is fixed at 12 lines, no branch. ✅

**Case-split discipline in general.** Doc 01 flags that 217 stages emit `case:`
and none has been checked. The rule this design contributes: **a `case:` split
inside a `fix:` scope is legal only when the case list is a *complete residue
system* whose modulus is stated in the question.** That is simultaneously the
soundness condition (the split must cover ℤ) and the determinism condition (the
question must fix the number and order of branches). They coincide, which is a
good sign the rule is the right one rather than two rules stapled together.

Conversely: a case-split that is *not* forced by stated data — "n even / n odd"
where the question never says which — is a hidden branch, and the same rule
rejects it because parity is a residue system mod 2 whose modulus must then be
stated. This gives a mechanical answer to the brief's worry.

---

## 7. Required tests, with the mutation that must fail each

All five gate mutations below **were run** (`fix_gates.py` PART 1). Output:

```
REJECTED ✓  M1 fix: over a finite domain ℤ_5
            fix: fix requires an infinite/abstract domain; ℤ_5 is finite — enumerate with case:
REJECTED ✓  M2 qed: ✓ (no ∀-discharge)
            qed: must discharge as 'fix(v) → ∀…': '✓'
REJECTED ✓  M3 'eval: n=3' inside the fix scope
            line 5 instantiates fixed n: 'n=3'
REJECTED ✓  M4 residue case r=3 dropped (4 of 5 cases)
            case residues [0, 1, 2, 4] are not 0..3 in order
REJECTED ✓  M5 fix side-condition not about the fixed var
            fix: fix side-condition 'm=7' does not mention a fixed variable — it belongs in given:
CONTROL: clean traces pass all gates: True

5/5 mutations rejected
```

| test | asserts | mutation that must make it FAIL |
|---|---|---|
| `test_fix_requires_infinite_domain` | `fix: x∈ℤ_5` raises | delete the `_FINITE_DOMAIN` branch → a 34.8-shaped enumeration passes as ∀-intro |
| `test_fix_discharges_through_qed` | `qed:` matches `fix(v) → ∀v∈D` with matching var **and** domain | replace `qed:` payload with `✓` |
| `test_fixed_variable_is_never_instantiated` | no `v = <numeral>` inside scope | insert `eval: n=3` after `fix:` |
| `test_case_split_is_a_complete_residue_system` | residues are exactly `0..m−1` ascending | drop one `case:` line; separately, shuffle their order |
| `test_fix_side_conditions_mention_the_bound_var` | side-conditions are about `v` | `fix: x∈ℤ; m=7` |
| `test_fix_renderer_emits_a_line` | a `fix`-carrying stage's rendered trace contains a `fix:` line | remove the renderer entry (the `verified_goal_steps` failure mode — an unrendered op silently reverts the stage to a magic jump) |
| `test_forall_stages_do_not_leak_the_answer` | over 300 draws, `answer not in question`, ≤5% | set `answer = goal` (reproduces 24.7) |
| `test_forall_stages_answer_distribution` | ≥20 distinct answers / 300, modal <50% | replace `answer` with `"proved"` |
| `test_forall_stages_token_budget` | max tokens ≤ 460 over 300 draws | raise the `m` cap to 9 |
| **`test_forall_stages_shape_determinism`** | doc 05 Tier 1 on the three stages | make `m` an undisclosed draw (reproduces 82.2) |

Three of these — leak, distribution, token budget — have existing harnesses
(`scripts/audit_answer_shape.py`, `scripts/audit_token_budget.py`,
`scripts/audit_trace_shape.py`) and should be *registrations* in those, not new
scripts.

---

## 8. Certification oracles

Every oracle must recompute the answer **from the question's parameters**, never
from the generator's `.answer` string.

**34.13 `forall_residue_image`.** Parse `(coeffs, m)` from the trace's structured
payload; recompute `sorted({P(r) % m for r in range(m)})`; compare to the answer.
Also assert (a) the emitted case list is exactly `range(m)`, (b) each case line's
stated value equals `P(r)` and `P(r) % m`, (c) the `gate:` dedup is set-correct.

**34.14 `forall_forward_difference`.** Recompute `Q` symbolically (exact integer
polynomial arithmetic, no sampling) and compare coefficient-wise. Independently
assert `Q(n₀) == P(n₀+1) − P(n₀)` at several integer `n₀` as a falsification
probe.

**38.14 `forall_order_of_power`.** Recompute `k // gcd(k, d)`. Independently
instantiate in `Z_k` — a concrete group in which an element of order `k` exists —
and assert the additive order of `d mod k` equals the claim. That is a genuine
second computation by a different route, not a restatement.

### What certification CAN and CANNOT verify for a universal claim

**Cannot:** check infinitely many instances. Any oracle that samples `n` and
declares the universal proved is theater.

**Can, soundly and completely, for 34.13:** the case split reduces the infinite
claim to `m` finite obligations. The oracle verifies (i) the reduction is the
cited theorem `n≡n′ ⇒ P(n)≡P(n′)` — a fact about the ring map ℤ→ℤ_m, not about
the instance — and (ii) all `m` obligations, exhaustively. **That is a complete
proof, not a sample.** Same for 18.6 today.

**Can, soundly and completely, for 34.14:** polynomial identity over ℤ is decided
by exact coefficient comparison. No sampling involved.

**Can, for 38.14:** verify the arithmetic (`gcd`, the division, the minimality
step) and that the cited group-theoretic facts are the standard ones. It
**cannot** verify the group axioms are applied correctly in general — that is a
proof-checking problem outside the oracle's reach. Recorded as a real limit: for
38.14 the oracle certifies the *value*, and the *uniformity* rests on the
generator emitting a fixed, human-reviewed line template. That is weaker than
34.13/34.14 and is the honest reason to build 38.14 third.

---

## 9. Band placement

| stage | id | why here |
|---|---|---|
| residue image | **34.13** | Band 34 is logic: 34.8 finite quantifiers, 34.9 quantifier negation. Placing ∀-intro immediately after "∀ over a finite domain by enumeration" is the pedagogical contrast the whole design is about. |
| forward difference | **34.14** | same band, deliberately — see below |
| ord of a power | **38.14** | requires 38.8 *Element Order*; must follow it |

Both 34.x slots are free (band 34 currently runs 34.1-34.12) and both are
**ahead of the 32.5 rollback frontier**, so they are fixable-before-training
rather than frozen debt.

**Appending after a band's assembly stage is established practice** — 33.13/14/15
(rational eigenvalues, normalized eigenvectors) were added after 33.12
*Conceptual Linear Algebra Assembly* in the current tree. Same shape here after
34.12 *Logic Proof Assembly*.

**Why 34.14 (algebra) goes in the logic band.** Its topic is polynomial
expansion, mastered back in band 12. That is the point: **hold the mathematics
easy so the only new signal is the logical move.** Putting it beside 34.13
creates a two-stage cluster where the model sees `fix:` discharged with and
without a case split, over material it already knows. Under SNR theory that is
the right factoring — one new concept per stage, small solution space, WGS→SGS
without a memorization phase. Filing it by topic instead would scatter three
stages across three bands and teach the verb three times from cold.

---

## 10. Two DSL findings, incidental but real

Both surfaced as build failures while probing, both are pre-existing and affect
more than these stages.

1. **A coefficient glued to a variable is invisible to groundedness.**
   `_literals("P(n)=3n²+2n+5")` returns `{'5'}` — verified. `_NUMBER`'s
   `(?!\w)` lookahead kills `3n`, and `²` is a Python `\w` character so `3n²`
   dies too. Consequence: **a question stating a polynomial in natural form does
   not ground its own coefficients**, and any trace line restating them fails
   `strict_grounding`. Workaround used here: pass them via `extra_literals`
   (which is what that parameter is documented for). Worth a corpus-wide check —
   any polynomial stage using `strict_grounding` is either passing
   `extra_literals` or getting lucky.
2. **`_produces` grounding is order-sensitive in a surprising way.** The `known`
   set absorbs *all* literals of any line that passes, including results. So
   `case: n≡1: …=10≡4` retroactively grounds the literal `4`, which then makes
   `case: n≡4` pass. A residue that never appears as an intermediate result
   fails. Fix in a generator: pass `extra_literals=(*coeffs, *range(m))` — the
   residues genuinely *are* stated by "mod m", just not as digits. This is why
   the `m=7` seed initially failed and `m=5`/`m=6` did not; the asymmetry was
   coincidence, not design.

---

## 11. What I did NOT verify

- **No generator exists.** Everything here is probe code that hand-constructs
  traces. The traces build and tokenize; the *generators* are unwritten, so
  question spinning, registry wiring, curriculum-config entries, schedule
  fragments and oracles are all unbuilt and unrun.
- **No oracle was written or run.** §8 is a specification. The claim "the
  certification is complete rather than sampled for 34.13" is a mathematical
  argument I believe, not a passing test.
- **Answer distributions were measured on the probe's draw policy, not a real
  generator's.** A real generator with edge-case injection and difficulty tiers
  will have a different distribution. The 34.13 numbers in particular depend on
  the coefficient range `[1,9]`.
- **Word-spun question variants were not built or measured.** All token counts
  are for a single unspun phrasing. Spinning generally lengthens questions;
  34.13 at `m=6` (439) has ~73 tokens of headroom and could plausibly be eaten by
  a verbose spin. **Re-measure at the 95th percentile over spun questions before
  accepting `m=6`.**
- **The `fix:`/`qed:` coupling was tested by my own `check_coupling` function,
  not by a modified `Trace.build()`.** The rules are proven implementable and
  proven to catch their mutations; they are not proven to compose cleanly with
  `_validate_groundedness` and `_validate_citations` inside the real `build()`.
- **I read three of the ~217 `case:`-emitting stages.** The claim that the
  complete-residue-system rule generalizes to them is untested.
- **38.14's uniformity is reviewed by me, not machine-checked.** §8 says why.
- I did not run `pytest`. Nothing in the repo was modified, so there was nothing
  to regress, but I am not citing a green suite.
