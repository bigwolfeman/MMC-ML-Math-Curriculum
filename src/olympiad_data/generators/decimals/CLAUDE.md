# Decimal Generators — CLAUDE.md

**Parent rules:** See `../CLAUDE.md` for all symbol-usage rules, signal-to-noise theory, commutative coverage, and the V2 config-driven architecture. Everything there applies here.

---

## Decimal-Specific Architecture

### Generators in This Package

| File            | Stage | Name                    | Description                          |
|-----------------|-------|-------------------------|--------------------------------------|
| place_value.py  | 4.1   | `decimal_place_value`   | Identify digit at a positional place |
| conversions.py  | 4.2   | `decimal_frac_to_dec`   | Fraction → decimal (long division)   |
| conversions.py  | 4.3   | `decimal_dec_to_frac`   | Decimal → fraction (GCD reduction)   |

### Config Source

All StageConfig objects live in:
`src/olympiad_data/generators/config/decimal_stages/place_value.py`

---

## Scratchpad Rules for Decimals

### 4.1 — Place Value
- Step 1: Show the number as-is (`$3456.789$`).
- Step 2: Symbolic exponent → digit (`$10^{-1} → 7$`).
- **No English place names in scratchpad.** Questions can use English ("tenths"), scratchpads cannot.

### 4.2 — Fraction → Decimal (Long Division)
- Step 1: `n/d → n ÷ d`  (arrow = transformation, ÷ = division)
- Steps 2..k: `{dividend} ÷ d = {quotient} R{remainder}` — one digit per step, no skipping.
- Final step: `→ {result}`
- Use `SCRATCH_ARROW` (→) and `SCRATCH_DIV` (÷) from symbol_spin.
- Only terminating denominators are generated (powers of 2×5 only).

### 4.3 — Decimal → Fraction (GCD Reduction)
- Step 1: `decimal → num_raw/den_raw`
- Step 2 (if GCD > 1): `\gcd(num_raw, den_raw) = g`  — use `SCRATCH_GCD` (= `\gcd`)
- Step 3 (if GCD > 1): `simplified_fraction`
- If already simplified: just Step 1.
- **Never use bare `gcd` — always `\gcd` (LaTeX).** See parent CLAUDE.md.

---

## Key Invariants

- `long_division_steps(n, d)` always terminates for terminating denominators.
- `decimal_to_fraction_parts(s)` returns `(num_raw, den_raw, gcd, num_s, den_s)`.
- Both generators accept `_rng: random.Random` for reproducible generation.
- All scratchpad content is wrapped in `$...$` LaTeX math mode.
