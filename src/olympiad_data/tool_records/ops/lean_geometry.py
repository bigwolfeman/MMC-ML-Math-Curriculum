"""Lean ops of the geometry and inequality bands 9, 10, 11 and 13 (Spec 03 T-604).

Geometry (bands 9-11). A lane states a fixed figure: named points, the
hypotheses that make it the figure the question describes, the values the
question gives; the record proves the value the question asks for. A figure
op is one such figure: its signature with the question's numbers in it, the
proof lines of the figure, and the uniqueness proof `u` (STYLE §5.4) that
pins the value over every configuration of the figure. The statement, the
proof and `u` are the ones the template lanes wrote, so an op lane writes the
same record and the same checks (W-GEO compares every draw of seeds 1-400);
where a template line failed the ship standard (lean-recipes.md §4: F-3
lines of 120 tokens or more, F-7 parenthesized vector elements) the op writes
the better form and the kernel checks it.

Why a figure op takes numbers and not math spans: the transcriber reads no
geometry notation. `$89°$`, `$∠C=90°$`, `$AD/AB=3/2$` and `$99:100$` are
residue (`unknown-char`, `division-juxtaposition`, `colon`;
transcriber-residue.md), so a figure op takes the question's numbers (`nN`).
What a number is (a degree, the `n` of `π/n`, a side) is the op's parameter
list; the op line's predicate picks the op from what the question writes, as
the template lanes' `bind:` lines did. An angle figure therefore has one op
per form the questions write: `<name>` (degrees: the given `d` is `d * π /
180`, the hole `?1 * π / 180`) and `<name>_pi…` / `<name>_kpi…` (radians:
`π / n`, `k * π / n`; the hole is the radian term).

A figure is written in the template's own notation: `#k` is the k-th
question number the op line passes (`#(k)` parenthesized where it needs it,
`{= e}` a value computed from them, `lane_spec.fill_proof`), `?k` the k-th
hole. The spec letter of each number says how the question's number is
written in Lean: `s` with its sign, `q` its magnitude (a `-` before it is
prose, as in `$45°$-$45°$-$90°$`).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops.lean import (
    ADD,
    ATOM,
    BINDER,
    LANE_TYPED,
    LEAN_OP_KINDS,
    MUL,
    NEG,
    NO_BINDERS,
    REL,
    Binders,
    LeanBuilt,
    LeanOpError,
    Term,
    _Hole,
    _lean_op,
    _one,
    _statement,
    binop,
    extremum_set,
    ident,
    is_greatest,
    is_least,
    minus,
    number_term,
    recipe,
    span_term,
    term,
    verdict,
)


def _lines(*parts: str) -> str:
    """Lean proof text from its lines (a part may be a block of lines)."""
    return "\n".join(parts)


# ---------------------------------------------------------------- figure ops

_HOLE = re.compile(r"\?\((\d+)\)|\?(\d+)")
_HYP = re.compile(r"\(h(\d+) : (.*)\)", re.S)
_CLOSE = {"(": ")", "[": "]"}


def _split_signature(sig: str) -> tuple:
    """(binder groups, conclusion) of `(A B : T) (h1 : P) … : goal`."""
    groups, i = [], 0
    while i < len(sig) and sig[i] in _CLOSE:
        depth, j = 0, i
        while True:
            if sig[j] in "([{⟨":
                depth += 1
            elif sig[j] in ")]}⟩":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        if sig[j] != _CLOSE[sig[i]]:
            raise ValueError(f"binder group at {i} closes with {sig[j]!r}: {sig!r}")
        groups.append(sig[i:j + 1])
        i = j + 1
        if sig[i] == " ":
            i += 1
    if not sig.startswith(": ", i):
        raise ValueError(f"no conclusion after the binders: {sig!r}")
    return tuple(groups), sig[i + 2:]


def _binders(groups: tuple) -> Binders:
    """The `Binders` of the filled groups. A hypothesis keeps its template
    number: `Binders.hyp` numbers them in order, and the figure's proof and `u`
    name them, so a group out of order is an error, never renumbered."""
    b = NO_BINDERS
    for g in groups:
        if g.startswith("["):
            b = b.inst(g[1:-1])
            continue
        m = _HYP.fullmatch(g)
        if m:
            b = b.hyp(Term(m.group(2)))
            if b.hyps != int(m.group(1)):
                raise LeanOpError("op_template", f"hypothesis {g[:20]!r} is h{b.hyps} in order")
            continue
        names, sep, typ = g[1:-1].partition(" : ")
        if not sep:
            raise LeanOpError("op_template", f"binder group {g!r} has no type")
        b = b.data(names, typ)
    return b


def _goal_parts(goal: str) -> tuple:
    """The conclusion as text and holes (`?k`, and `?(k)` in argument position)."""
    parts, last = [], 0
    for m in _HOLE.finditer(goal):
        if m.start() > last:
            parts.append(goal[last:m.start()])
        parts.append(_Hole(int(m.group(1) or m.group(2)), m.group(1) is not None))
        last = m.end()
    if last < len(goal):
        parts.append(goal[last:])
    return tuple(parts)


_SPEC = {"s": lambda ref: number_term(ref).text, "q": lambda ref: number_term(ref, signed=False).text}


def _slots(spec: str, args: list, fixed: tuple) -> dict:
    """`{#k: text}` of the figure's numbers, each written as its spec letter
    says. A `fixed` number the question states otherwise is refused
    (`op_arg_type`): the proof is about that figure only."""
    slots = {f"#{k}": _SPEC[c](a) for k, (c, a) in enumerate(zip(spec, args), start=1)}
    for k, text in fixed:
        if slots[f"#{k}"] != text:
            raise LeanOpError("op_arg_type", f"{args[k - 1].ref} is {slots[f'#{k}']}, but the figure's proof needs {text}")
    return slots


@dataclass(frozen=True)
class Figure:
    """A figure op: `spec` (one letter per question number, `s` or `q`), the
    signature without `theorem t` and `:= by`, the proof lines and `u`."""

    spec: str
    signature: str
    proof: tuple
    u: str
    fixed: tuple = ()  # (k, text): the k-th number must be this one (an angle the proof is about)

    def build(self, args: list, value) -> LeanBuilt:
        slots = _slots(self.spec, args, self.fixed)
        holes = list(value) if isinstance(value, list) else [value]
        texts = [h.text for h in holes]
        groups, goal = _split_signature(self.signature)
        groups = tuple(LS.fill_proof(g, slots, []) for g in groups)
        if any(_HOLE.search(g) for g in groups):
            raise LeanOpError("op_template", "a hole in a hypothesis")  # the figures put every hole in the goal
        st = _statement("value", "eq", _binders(groups), _goal_parts(LS.fill_proof(goal, slots, [])), holes,
                        " ; ".join(["ℝ"] * len(holes)))
        proof = tuple(LS.fill_proof(ln, slots, texts) for ln in self.proof)
        u = "\n".join(LS.fill_proof(ln, slots, []) for ln in self.u.split("\n"))
        return LeanBuilt(st, proof, uniqueness_proof=u)


FIGURES: dict = {}


def _figure(name: str, spec: str, signature: str, proof: tuple, u: str, why: str, fixed: dict | None = None) -> None:
    """Register the figure op `name` (parameters: one question number per
    letter of `spec`; the lane's `type:`/`read:`/`hole-type:` read the guess).
    `fixed` names the numbers the figure's proof is about (`{2: "45"}`: the
    second number is an angle of 45°, which `Real.sin_pi_div_four` needs): the
    question states them and the op reads them, and a draw that states another
    value is refused (`op_arg_type`), never proved about the wrong figure."""
    if set(spec) - set(_SPEC):
        raise ValueError(f"{name}: spec {spec!r}")
    used = {int(k) for k in re.findall(r"#\(?(\d+)", signature + "\n".join(proof) + u)}
    if used != set(range(1, len(spec) + 1)):
        raise ValueError(f"{name}: the figure uses numbers {sorted(used)} but takes {len(spec)}")
    _split_signature(signature)
    fig = Figure(spec, signature, tuple(proof), u, tuple(sorted((fixed or {}).items())))
    FIGURES[name] = fig
    holes = len({m.group(1) or m.group(2) for m in _HOLE.finditer(signature)})
    _lean_op(name, ("n",) * len(spec), LANE_TYPED, " ; ".join(["ℝ"] * holes), why)(fig.build)


# ---------------------------------------------------------------- uniqueness proofs (STYLE §5.4)
#
# `u` of each figure: any value that makes the statement true for every
# configuration of the figure is the record's value. Each proof builds one
# configuration (which also shows the hypotheses can hold) and reads the
# value off `h` and `t` there. The texts are the template lanes' proofs after
# `---`, byte for byte; blocks two or more figures share are named once.

_TRIANGLE_BY_ANGLES = _lines(
    "  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by",
    "    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by",
    "      intro x y r s h2 h3",
    "      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]",
    "      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]",
    "      ring_nf",
    "    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by",
    "      intro x r h3",
    "      rw [norm_smul, Real.norm_of_nonneg h3.le]",
    "      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]",
    "    intro x y r h3 h4 h5 h11",
    "    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)",
    "    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)",
    "    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5",
    "    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by",
    "      ext i; fin_cases i <;> simp",
    "    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by",
    "      ext i; fin_cases i",
    "      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring",
    "      · simp [Real.sin_pi_sub]; field_simp",
    "    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]",
    "    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]",
    "    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]",
    "    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by",
    "      intro h",
    "      rw [← h, dist_self] at h12",
    "      linarith",
    "    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by",
    "      intro h",
    "      rw [← h, dist_self] at h13",
    "      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity",
    "      linarith",
    "    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by",
    "      intro h",
    "      rw [← h, dist_self] at h14",
    "      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity",
    "      linarith",
    "    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by",
    "      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]",
    "    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by",
    "      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]",
    "    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩",
    "    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]",
)

_EXTEND_PAST = _lines(
    "  have h2 : ∀ X Y : EuclideanSpace ℝ (Fin 2), X ≠ Y → Sbtw ℝ X Y (Y + (Y - X)) := by",
    "    intro X Y h",
    "    refine ⟨⟨1 / 2, ⟨by norm_num, by norm_num⟩, ?_⟩, h.symm, ?_⟩",
    "    · rw [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]",
    "      module",
    "    · intro h'",
    "      apply h",
    "      have h'' : Y - X = 0 := by",
    "        have := congrArg (fun v => v - Y) h'",
    "        simpa using this.symm",
    "      exact (sub_eq_zero.1 h'').symm",
)

_AREA_ROTATION = _lines(
    "  have h2 : ∀ (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (a : ℝ), o.areaForm (a • EuclideanSpace.single 0 1) (o.rightAngleRotation (EuclideanSpace.single 0 1)) = a := by",
    "    intro o a",
    "    rw [map_smul, LinearMap.smul_apply, o.areaForm_rightAngleRotation_right, real_inner_self_eq_norm_sq]",
    "    simp",
)

_ALTITUDE_FIGURE = _lines(
    "  have h1 : ∀ p q h : ℝ, 0 < p → 0 < q → 0 < h → h ^ 2 = p * q → ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = p ∧ dist B D = q ∧ dist C D = h := by",
    "    intro p q h h2 h3 h4 h5",
    "    refine ⟨!₂[-p, 0], !₂[q, 0], !₂[0, h], !₂[0, 0], ?_, ?_, ?_, ?_, ?_, ?_⟩",
    "    · rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]",
    "      simp [PiLp.inner_apply, Fin.sum_univ_two]",
    "      nlinarith",
    "    · have h6 : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) = AffineMap.lineMap !₂[-p, 0] !₂[q, 0] (p / (p + q)) := by",
    "        ext i; fin_cases i",
    "        · simp [AffineMap.lineMap_apply]; field_simp; ring",
    "        · simp [AffineMap.lineMap_apply]",
    "      rw [h6]",
    "      refine sbtw_lineMap_iff.2 ⟨fun h7 => ?_, by positivity, ?_⟩",
    "      · have h8 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h7",
    "        simp at h8",
    "        linarith",
    "      · rw [div_lt_one (by positivity)]; linarith",
    "    · rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]",
    "      simp [PiLp.inner_apply, Fin.sum_univ_two]",
    "    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h2.le]",
    "    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h3.le]",
    "    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h4.le]",
)

_SCALED_DISTANCES = _lines(
    "  have h2 : ∀ e : ℝ, 0 < e → dist (0 : EuclideanSpace ℝ (Fin 2)) (EuclideanSpace.single 0 e) = e := by",
    "    intro e he",
    "    simp [abs_of_pos he]",
)

_SINGLE_DISTANCE = _lines(
    "  have h1 : ∀ k : ℝ, 0 < k → ∀ D E F : EuclideanSpace ℝ (Fin 2), ∀ i j : Fin 3, dist (![k • D, k • E, k • F] i) (![k • D, k • E, k • F] j) = k * dist (![D, E, F] i) (![D, E, F] j) := by",
    "    intro k hk D E F i j",
    "    fin_cases i <;> fin_cases j <;> simp [dist_smul₀, abs_of_pos hk]",
)

_TRIANGLE_SUM_PIN = _lines(
    "  have h2 : ∀ x y z w : ℝ, 0 < x → 0 < y → x + y < π → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → ∠ B A C = x → ∠ A B C = y → ∠ A C B = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → ∠ B A C = x → ∠ A B C = y → ∠ A C B = w) → z = w := by",
    "    intro x y z w h3 h4 h5 h6 h7",
    "    obtain ⟨A, B, C, h8, -, -, h9, h10, -⟩ := h1 x y 1 h3 h4 h5 one_pos",
    "    exact (h6 A B C h8 h9 h10).symm.trans (h7 A B C h8 h9 h10)",
)

_SAME_SIDE_PIN = _lines(
    "  have h3 : ∀ θ z w : ℝ, 0 < θ → θ < π → (∀ (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), 0 < x → D -ᵥ C = x • (A -ᵥ B) → ∠ A B C = θ → ∠ B C D = z) → (∀ (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), 0 < x → D -ᵥ C = x • (A -ᵥ B) → ∠ A B C = θ → ∠ B C D = w) → z = w := by",
    "    intro θ z w h3 h4 h5 h6",
    "    obtain ⟨A, B, C, -, -, -, -, h7, -⟩ := h1 ((π - θ) / 2) θ 1 (by linarith) h3 (by linarith) one_pos",
    "    exact (h5 A B C _ 1 one_pos (vadd_vsub _ _) h7).symm.trans (h6 A B C _ 1 one_pos (vadd_vsub _ _) h7)",
)

_BASE_ANGLES_PIN = _lines(
    "  have h2 : ∀ V z w : ℝ, 0 < V → V < π → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → dist A B = dist A C → ∠ B A C = V → ∠ A B C = z ∧ ∠ A C B = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → dist A B = dist A C → ∠ B A C = V → ∠ A B C = w ∧ ∠ A C B = w) → z = w := by",
    "    intro V z w h3 h4 h5 h6",
    "    obtain ⟨A, B, C, h7, -, -, h8, h9, h10, -⟩ := h1 V ((π - V) / 2) 1 h3 (by linarith) (by linarith) one_pos",
    "    have h11 : dist A B = dist A C := EuclideanGeometry.dist_eq_of_angle_eq_angle_of_angle_ne_pi (by rw [h9, h10]; ring) (by rw [h8]; exact ne_of_lt h4)",
    "    exact (h5 A B C h7 h11 h8).1.symm.trans (h6 A B C h7 h11 h8).1",
)

_ALTITUDE_MEAN_PIN = _lines(
    "  have h2 : ∀ p q z w : ℝ, 0 < p → 0 < q → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist A D = p → dist B D = q → dist C D = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist A D = p → dist B D = q → dist C D = w) → z = w := by",
    "    intro p q z w h3 h4 h5 h6",
    "    obtain ⟨A, B, C, D, h7, h8, h9, h10, h11, -⟩ := h1 p q √(p * q) h3 h4 (by positivity) (Real.sq_sqrt (by positivity))",
    "    exact (h5 A B C D h7 h8 h9 h10 h11).symm.trans (h6 A B C D h7 h8 h9 h10 h11)",
)

_COMMON_HEIGHT_PIN = _lines(
    "  have h3 : ∀ k S z w : ℝ, 0 < k → 0 < S → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)), A -ᵥ B = (-k) • (C -ᵥ B) → |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = S → |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = z) → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)), A -ᵥ B = (-k) • (C -ᵥ B) → |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = S → |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = w) → z = w := by",
    "    intro k S z w h4 h5 h6 h7",
    "    have h8 : |o.areaForm ((2 * S) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0)| / 2 = S := by",
    "      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h2, abs_of_pos (by positivity)]",
    "      ring",
    "    have h9 : (-k * (2 * S)) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2)) = (-k) • ((2 * S) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) := by",
    "      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, smul_smul]",
    "    exact (h6 o _ 0 _ _ h9 h8).symm.trans (h7 o _ 0 _ _ h9 h8)",
)

_FORTYFIVE_LEG_PIN = _lines(
    "  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist A B = a → dist A C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist A B = a → dist A C = w) → z = w := by",
    "    intro x y c a z w h3 h4 h5 h6 h7 h18 h19",
    "    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)",
    "    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)",
    "    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)",
    "    obtain ⟨A, B, C, -, -, -, -, h12, h13, h14, h15, h16⟩ := h1 x y (a) h3 h4 (by linarith) (by positivity)",
    "    replace h13 : ∠ A C B = c := by rw [h13]; linarith",
    "    have h17 : dist A B = a := by",
    "      rw [h14]",
    "    exact (h18 A B C h12 h13 h17).symm.trans (h19 A B C h12 h13 h17)",
)

_U_9_1_REMOTE_FROM_EXTERIOR = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    _EXTEND_PAST,
    "  have h3 : ∀ X a z w : ℝ, 0 < a → a < X → X < π → (∀ A B C D : EuclideanSpace ℝ (Fin 2), Sbtw ℝ A C D → ∠ B C D = X → ∠ B A C = a → ∠ A B C = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), Sbtw ℝ A C D → ∠ B C D = X → ∠ B A C = a → ∠ A B C = w) → z = w := by",
    "    intro X a z w h3 h4 h5 h6 h7",
    "    obtain ⟨A, B, C, -, h8, -, h9, h10, -⟩ := h1 a (X - a) 1 h3 (by linarith) (by linarith) one_pos",
    "    have h11 := h2 A C h8",
    "    have h12 : ∠ B C (C + (C - A)) = X := by",
    "      linarith [EuclideanGeometry.exterior_angle_eq_angle_add_angle (p₃ := B) (C + (C - A)) h11.symm, EuclideanGeometry.angle_comm A B C]",
    "    exact (h6 A B C _ h11 h12 h9).symm.trans (h7 A B C _ h11 h12 h9)",
    "  have h4 := h3 _ _ _ _ (by positivity) (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]) h t",
    "  nlinarith [Real.pi_pos]",
)

_U_9_1_TRIANGLE_SUM = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    _TRIANGLE_SUM_PIN,
    "  have h3 := h2 _ _ _ _ (by positivity) (by positivity) (by linarith [Real.pi_pos]) h t",
    "  nlinarith [Real.pi_pos]",
)

_U_9_1_RIGHT_COMPLEMENT = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    "  have h2 : ∀ c x z w : ℝ, 0 < x → 0 < π - c - x → 0 < c → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → ∠ A C B = c → ∠ B A C = x → ∠ A B C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → ∠ A C B = c → ∠ B A C = x → ∠ A B C = w) → z = w := by",
    "    intro c x z w h3 h4 h5 h6 h7",
    "    obtain ⟨A, B, C, h8, -, -, h9, -, h10, -⟩ := h1 x (π - c - x) 1 h3 h4 (by linarith) one_pos",
    "    have h11 : ∠ A C B = c := by rw [h10]; ring",
    "    exact (h6 A B C h8 h11 h9).symm.trans (h7 A B C h8 h11 h9)",
    "  have h3 := h2 _ _ _ _ (by positivity) (by linarith [Real.pi_pos]) (by positivity) h t",
    "  nlinarith [Real.pi_pos]",
)

_U_9_1_EXTERIOR_ANGLE = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    _EXTEND_PAST,
    "  have h3 : ∀ a b z w : ℝ, 0 < a → 0 < b → a + b < π → (∀ A B C D : EuclideanSpace ℝ (Fin 2), Sbtw ℝ A C D → ∠ B A C = a → ∠ A B C = b → ∠ B C D = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), Sbtw ℝ A C D → ∠ B A C = a → ∠ A B C = b → ∠ B C D = w) → z = w := by",
    "    intro a b z w h3 h4 h5 h6 h7",
    "    obtain ⟨A, B, C, -, h8, -, h9, h10, -⟩ := h1 a b 1 h3 h4 h5 one_pos",
    "    have h11 := h2 A C h8",
    "    exact (h6 A B C _ h11 h9 h10).symm.trans (h7 A B C _ h11 h9 h10)",
    "  have h4 := h3 _ _ _ _ (by positivity) (by positivity) (by linarith [Real.pi_pos]) h t",
    "  nlinarith [Real.pi_pos]",
)

_U_9_2_ALTERNATE_INTERIOR = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    _EXTEND_PAST,
    "  have h3 : ∀ θ z w : ℝ, 0 < θ → θ < π → (∀ (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), x < 0 → D -ᵥ C = x • (A -ᵥ B) → ∠ A B C = θ → ∠ B C D = z) → (∀ (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), x < 0 → D -ᵥ C = x • (A -ᵥ B) → ∠ A B C = θ → ∠ B C D = w) → z = w := by",
    "    intro θ z w h3 h4 h5 h6",
    "    obtain ⟨A, B, C, -, -, -, -, h7, -⟩ := h1 ((π - θ) / 2) θ 1 (by linarith) h3 (by linarith) one_pos",
    "    exact (h5 A B C _ (-1) (by norm_num) (vadd_vsub _ _) h7).symm.trans (h6 A B C _ (-1) (by norm_num) (vadd_vsub _ _) h7)",
    "  have h4 := h3 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t",
    "  nlinarith [Real.pi_pos]",
)

_U_9_2_CORRESPONDING = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    _EXTEND_PAST,
    "  have h3 : ∀ θ z w : ℝ, 0 < θ → θ < π → (∀ (A B C D F : EuclideanSpace ℝ (Fin 2)) (x : ℝ), 0 < x → D -ᵥ C = x • (A -ᵥ B) → Sbtw ℝ B C F → ∠ A B C = θ → ∠ D C F = z) → (∀ (A B C D F : EuclideanSpace ℝ (Fin 2)) (x : ℝ), 0 < x → D -ᵥ C = x • (A -ᵥ B) → Sbtw ℝ B C F → ∠ A B C = θ → ∠ D C F = w) → z = w := by",
    "    intro θ z w h3 h4 h5 h6",
    "    obtain ⟨A, B, C, -, -, h7, -, h8, -⟩ := h1 ((π - θ) / 2) θ 1 (by linarith) h3 (by linarith) one_pos",
    "    exact (h5 A B C _ _ 1 one_pos (vadd_vsub _ _) (h2 B C h7) h8).symm.trans (h6 A B C _ _ 1 one_pos (vadd_vsub _ _) (h2 B C h7) h8)",
    "  have h4 := h3 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t",
    "  nlinarith [Real.pi_pos]",
)

_U_9_2_ALTERNATE_EXTERIOR = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    _EXTEND_PAST,
    "  have h3 : ∀ θ z w : ℝ, 0 < θ → θ < π → (∀ (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ), x < 0 → D -ᵥ C = x • (A -ᵥ B) → Sbtw ℝ C B E → Sbtw ℝ B C F → ∠ A B E = θ → ∠ D C F = z) → (∀ (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ), x < 0 → D -ᵥ C = x • (A -ᵥ B) → Sbtw ℝ C B E → Sbtw ℝ B C F → ∠ A B E = θ → ∠ D C F = w) → z = w := by",
    "    intro θ z w h3 h4 h5 h6",
    "    obtain ⟨A, B, C, -, -, h7, -, h8, -⟩ := h1 (θ / 2) (π - θ) 1 (by linarith) (by linarith) (by linarith) one_pos",
    "    have h9 := h2 C B h7.symm",
    "    have h10 : ∠ A B (B + (B - C)) = θ := by",
    "      linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A (EuclideanGeometry.angle_eq_pi_iff_sbtw.2 h9)]",
    "    exact (h5 A B C _ _ _ (-1) (by norm_num) (vadd_vsub _ _) h9 (h2 B C h7) h10).symm.trans (h6 A B C _ _ _ (-1) (by norm_num) (vadd_vsub _ _) h9 (h2 B C h7) h10)",
    "  have h4 := h3 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t",
    "  nlinarith [Real.pi_pos]",
)

_U_9_2_SAME_SIDE = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    _EXTEND_PAST,
    _SAME_SIDE_PIN,
    "  have h4 := h3 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t",
    "  nlinarith [Real.pi_pos]",
)

_U_9_2_VERTICAL_THEN_CORRESPONDING = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    _EXTEND_PAST,
    "  have h3 : ∀ θ z w : ℝ, 0 < θ → θ < π → (∀ (A B C D E F G : EuclideanSpace ℝ (Fin 2)) (x : ℝ), 0 < x → D -ᵥ C = x • (A -ᵥ B) → Sbtw ℝ A B G → Sbtw ℝ C B E → Sbtw ℝ B C F → ∠ G B E = θ → ∠ D C F = z) → (∀ (A B C D E F G : EuclideanSpace ℝ (Fin 2)) (x : ℝ), 0 < x → D -ᵥ C = x • (A -ᵥ B) → Sbtw ℝ A B G → Sbtw ℝ C B E → Sbtw ℝ B C F → ∠ G B E = θ → ∠ D C F = w) → z = w := by",
    "    intro θ z w h3 h4 h5 h6",
    "    obtain ⟨A, B, C, h7, -, h8, -, h9, -⟩ := h1 ((π - θ) / 2) θ 1 (by linarith) h3 (by linarith) one_pos",
    "    have h10 := h2 A B h7",
    "    have h11 := h2 C B h8.symm",
    "    have h12 : ∠ (B + (B - A)) B (B + (B - C)) = θ := by",
    "      linarith [EuclideanGeometry.angle_eq_angle_of_angle_eq_pi_of_angle_eq_pi (EuclideanGeometry.angle_eq_pi_iff_sbtw.2 h10) (EuclideanGeometry.angle_eq_pi_iff_sbtw.2 h11)]",
    "    exact (h5 A B C _ _ _ _ 1 one_pos (vadd_vsub _ _) h10 h11 (h2 B C h8) h12).symm.trans (h6 A B C _ _ _ _ 1 one_pos (vadd_vsub _ _) h10 h11 (h2 B C h8) h12)",
    "  have h4 := h3 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t",
    "  nlinarith [Real.pi_pos]",
)

_U_9_3_APEX_FROM_EXTERIOR = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    _EXTEND_PAST,
    "  have h3 : ∀ X z w : ℝ, 0 < 2 * X - π → X < π → (∀ A B C D : EuclideanSpace ℝ (Fin 2), A ≠ B → dist A B = dist A C → Sbtw ℝ A B D → ∠ C B D = X → ∠ B A C = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), A ≠ B → dist A B = dist A C → Sbtw ℝ A B D → ∠ C B D = X → ∠ B A C = w) → z = w := by",
    "    intro X z w h3 h4 h5 h6",
    "    obtain ⟨A, B, C, h7, -, -, h8, h9, h10, -⟩ := h1 (2 * X - π) (π - X) 1 h3 (by linarith) (by linarith) one_pos",
    "    have h11 : dist A B = dist A C := EuclideanGeometry.dist_eq_of_angle_eq_angle_of_angle_ne_pi (by rw [h9, h10]; ring) (by rw [h8]; linarith)",
    "    have h12 := h2 A B h7",
    "    have h13 : ∠ C B (B + (B - A)) = X := by",
    "      linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C (EuclideanGeometry.angle_eq_pi_iff_sbtw.2 h12), EuclideanGeometry.angle_comm C B A]",
    "    exact (h5 A B C _ h7 h11 h12 h13).symm.trans (h6 A B C _ h7 h11 h12 h13)",
    "  have h4 := h3 _ _ _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]) h t",
    "  nlinarith [Real.pi_pos]",
)

_U_9_3_BASE_FROM_VERTEX = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    _BASE_ANGLES_PIN,
    "  have h3 := h2 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t",
    "  nlinarith [Real.pi_pos]",
)

_U_9_3_BASE_FROM_OTHER_BASE = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    "  have h2 : ∀ c z w : ℝ, 0 < c → 0 < π - 2 * c → (∀ A B C : EuclideanSpace ℝ (Fin 2), dist A B = dist A C → ∠ A C B = c → ∠ A B C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), dist A B = dist A C → ∠ A C B = c → ∠ A B C = w) → z = w := by",
    "    intro c z w h3 h4 h5 h6",
    "    obtain ⟨A, B, C, -, -, -, h7, h8, h9, -⟩ := h1 (π - 2 * c) c 1 h4 h3 (by linarith) one_pos",
    "    have h10 : ∠ A C B = c := by rw [h9]; ring",
    "    have h11 : dist A B = dist A C := EuclideanGeometry.dist_eq_of_angle_eq_angle_of_angle_ne_pi (by rw [h8, h10]) (by rw [h7]; linarith)",
    "    exact (h5 A B C h11 h10).symm.trans (h6 A B C h11 h10)",
    "  have h3 := h2 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t",
    "  nlinarith [Real.pi_pos]",
)

_U_9_3_VERTEX_FROM_BASE = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    "  have h2 : ∀ b z w : ℝ, 0 < b → 0 < π - 2 * b → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → dist A B = dist A C → ∠ A B C = b → ∠ B A C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → dist A B = dist A C → ∠ A B C = b → ∠ B A C = w) → z = w := by",
    "    intro b z w h3 h4 h5 h6",
    "    obtain ⟨A, B, C, h7, -, -, h8, h9, h10, -⟩ := h1 (π - 2 * b) b 1 h4 h3 (by linarith) one_pos",
    "    have h11 : dist A B = dist A C := EuclideanGeometry.dist_eq_of_angle_eq_angle_of_angle_ne_pi (by rw [h9, h10]; ring) (by rw [h8]; linarith)",
    "    exact (h5 A B C h7 h11 h9).symm.trans (h6 A B C h7 h11 h9)",
    "  have h3 := h2 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t",
    "  nlinarith [Real.pi_pos]",
)

_U_9_4_RECOVER_HYPOTENUSE_SEGMENT = _lines(
    "  intro v1 h",
    _ALTITUDE_FIGURE,
    "  have h2 : ∀ c p z w : ℝ, 0 < c → 0 < p → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist C D = c → dist A D = p → dist B D = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist C D = c → dist A D = p → dist B D = w) → z = w := by",
    "    intro c p z w h3 h4 h5 h6",
    "    obtain ⟨A, B, C, D, h7, h8, h9, h10, -, h11⟩ := h1 p (c ^ 2 / p) c h4 (by positivity) h3 (by field_simp)",
    "    exact (h5 A B C D h7 h8 h9 h11 h10).symm.trans (h6 A B C D h7 h8 h9 h11 h10)",
    "  exact h2 _ _ _ _ (by norm_num) (by norm_num) h t",
)

_U_9_4_ALTITUDE_GEOMETRIC_MEAN = _lines(
    "  intro v1 h",
    _ALTITUDE_FIGURE,
    _ALTITUDE_MEAN_PIN,
    "  exact h2 _ _ _ _ (by norm_num) (by norm_num) h t",
)

_U_9_4_LEG_PROJECTION = _lines(
    "  intro v1 h",
    _ALTITUDE_FIGURE,
    "  have h2 : ∀ p q z w : ℝ, 0 < p → 0 < q → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist A D = p → dist B D = q → dist A C = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist A D = p → dist B D = q → dist A C = w) → z = w := by",
    "    intro p q z w h3 h4 h5 h6",
    "    obtain ⟨A, B, C, D, h7, h8, h9, h10, h11, -⟩ := h1 p q √(p * q) h3 h4 (by positivity) (Real.sq_sqrt (by positivity))",
    "    exact (h5 A B C D h7 h8 h9 h10 h11).symm.trans (h6 A B C D h7 h8 h9 h10 h11)",
    "  exact h2 _ _ _ _ (by norm_num) (by norm_num) h t",
)

_U_9_4_SOLVE_OTHER_LEG_PROJECTION = _lines(
    "  intro v1 h",
    _ALTITUDE_FIGURE,
    "  have h2 : ∀ p q z w : ℝ, 0 < p → 0 < q → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist A D = p → dist B D = q → dist B C = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist A D = p → dist B D = q → dist B C = w) → z = w := by",
    "    intro p q z w h3 h4 h5 h6",
    "    obtain ⟨A, B, C, D, h7, h8, h9, h10, h11, -⟩ := h1 p q √(p * q) h3 h4 (by positivity) (Real.sq_sqrt (by positivity))",
    "    exact (h5 A B C D h7 h8 h9 h10 h11).symm.trans (h6 A B C D h7 h8 h9 h10 h11)",
    "  exact h2 _ _ _ _ (by norm_num) (by norm_num) h t",
)

_U_9_5_PARALLEL_AUXILIARY_SCALE = _lines(
    "  intro v1 h",
    "  have h1 : ∀ k d z w : ℝ, 0 < k → 0 < d → (∀ A B C D E : EuclideanSpace ℝ (Fin 2), LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] → (∃ x : ℝ, E -ᵥ D = x • (C -ᵥ B)) → (∃ y : ℝ, E -ᵥ A = y • (C -ᵥ A)) → D -ᵥ A = k • (B -ᵥ A) → dist D E = d → dist B C = z) → (∀ A B C D E : EuclideanSpace ℝ (Fin 2), LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] → (∃ x : ℝ, E -ᵥ D = x • (C -ᵥ B)) → (∃ y : ℝ, E -ᵥ A = y • (C -ᵥ A)) → D -ᵥ A = k • (B -ᵥ A) → dist D E = d → dist B C = w) → z = w := by",
    "    intro k d z w h2 h3 h4 h5",
    "    have h6 : LinearIndependent ℝ ![!₂[1, 0] -ᵥ (0 : EuclideanSpace ℝ (Fin 2)), !₂[1, d / k] -ᵥ (0 : EuclideanSpace ℝ (Fin 2))] := by",
    "      rw [LinearIndependent.pair_iff]",
    "      intro s u h7",
    "      have h8 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h7",
    "      have h9 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) h7",
    "      simp at h8 h9",
    "      have h10 : u = 0 := by",
    "        rcases h9 with h9 | h9 | h9 <;> first | exact h9 | (exfalso; linarith)",
    "      subst h10",
    "      simp at h8",
    "      exact ⟨h8, rfl⟩",
    "    have h7 : ∃ x : ℝ, k • !₂[1, d / k] -ᵥ k • !₂[1, 0] = x • (!₂[1, d / k] -ᵥ (!₂[1, 0] : EuclideanSpace ℝ (Fin 2))) := ⟨k, by rw [vsub_eq_sub, vsub_eq_sub, smul_sub]⟩",
    "    have h8 : ∃ y : ℝ, k • !₂[1, d / k] -ᵥ (0 : EuclideanSpace ℝ (Fin 2)) = y • (!₂[1, d / k] -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) := ⟨k, by simp⟩",
    "    have h9 : k • !₂[1, 0] -ᵥ (0 : EuclideanSpace ℝ (Fin 2)) = k • (!₂[1, 0] -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) := by simp",
    "    have h10 : dist (k • !₂[1, 0]) (k • !₂[1, d / k] : EuclideanSpace ℝ (Fin 2)) = d := by",
    "      rw [dist_smul₀, Real.norm_of_nonneg h2.le]",
    "      simp [EuclideanSpace.dist_eq, Fin.sum_univ_two]",
    "      rw [Real.sqrt_sq (by positivity)]",
    "      field_simp",
    "      rw [abs_of_pos h2, abs_of_pos h3]",
    "    exact (h4 0 _ _ _ _ h6 h7 h8 h9 h10).symm.trans (h5 0 _ _ _ _ h6 h7 h8 h9 h10)",
    "  exact h1 _ _ _ _ (by norm_num) (by norm_num) h t",
)

_U_9_5_SIDE_SCALE = _lines(
    "  intro v1 h",
    _SINGLE_DISTANCE,
    _SCALED_DISTANCES,
    "  have h3 : ∀ k e z w : ℝ, 0 < k → 0 < e → (∀ A B C D E F : EuclideanSpace ℝ (Fin 2), (∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = k * dist (![D, E, F] i) (![D, E, F] j)) → dist E F = e → dist B C = z) → (∀ A B C D E F : EuclideanSpace ℝ (Fin 2), (∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = k * dist (![D, E, F] i) (![D, E, F] j)) → dist E F = e → dist B C = w) → z = w := by",
    "    intro k e z w h4 h5 h6 h7",
    "    have h8 := h1 k h4 0 0 (EuclideanSpace.single 0 e)",
    "    exact (h6 _ _ _ 0 0 _ h8 (h2 e h5)).symm.trans (h7 _ _ _ 0 0 _ h8 (h2 e h5))",
    "  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t",
)

_U_9_5_SOLVE_SCALE_FROM_SIDES = _lines(
    "  intro v1 h",
    _SINGLE_DISTANCE,
    _SCALED_DISTANCES,
    "  have h3 : ∀ b e z w : ℝ, 0 < b → 0 < e → (∀ (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ), (∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j)) → dist B C = b → dist E F = e → x = z) → (∀ (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ), (∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j)) → dist B C = b → dist E F = e → x = w) → z = w := by",
    "    intro b e z w h4 h5 h6 h7",
    "    have h8 := h1 (b / e) (by positivity) 0 0 (EuclideanSpace.single 0 e)",
    "    have h9 : dist ((b / e) • (0 : EuclideanSpace ℝ (Fin 2))) ((b / e) • EuclideanSpace.single 0 e) = b := by",
    "      rw [dist_smul₀, Real.norm_of_nonneg (by positivity), h2 _ h5]",
    "      field_simp",
    "    exact (h6 _ _ _ 0 0 _ _ h8 h9 (h2 e h5)).symm.trans (h7 _ _ _ 0 0 _ _ h8 h9 (h2 e h5))",
    "  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t",
)

_U_9_5_AA_SCALE = _lines(
    "  intro v1 h",
    "  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < Real.pi → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = Real.pi - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by",
    "    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by",
    "      intro x y r s h2 h3",
    "      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]",
    "      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]",
    "      ring_nf",
    "    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by",
    "      intro x r h3",
    "      rw [norm_smul, Real.norm_of_nonneg h3.le]",
    "      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]",
    "    intro x y r h3 h4 h5 h11",
    "    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)",
    "    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)",
    "    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5",
    "    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos Real.pi, Real.sin Real.pi] := by",
    "      ext i; fin_cases i <;> simp",
    "    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (Real.pi - y), Real.sin (Real.pi - y)] := by",
    "      ext i; fin_cases i",
    "      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring",
    "      · simp [Real.sin_pi_sub]; field_simp",
    "    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]",
    "    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]",
    "    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]",
    "    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by",
    "      intro h",
    "      rw [← h, dist_self] at h12",
    "      linarith",
    "    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by",
    "      intro h",
    "      rw [← h, dist_self] at h13",
    "      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity",
    "      linarith",
    "    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by",
    "      intro h",
    "      rw [← h, dist_self] at h14",
    "      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity",
    "      linarith",
    "    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by",
    "      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]",
    "    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by",
    "      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]",
    "    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩",
    "    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]",
    "  have h2 : ∀ (k : ℝ) (X Y Z : EuclideanSpace ℝ (Fin 2)), 0 < k → ∠ (k • X) (k • Y) (k • Z) = ∠ X Y Z := by",
    "    intro k X Y Z hk",
    "    simp only [EuclideanGeometry.angle, vsub_eq_sub, ← smul_sub, InnerProductGeometry.angle_smul_smul hk.ne']",
    "  have h3 : ∀ k e z w : ℝ, 0 < k → 0 < e → (∀ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} → D ≠ E → ∠ B A C = ∠ E D F → ∠ A B C = ∠ D E F → dist A B = k * dist D E → dist E F = e → dist B C = z) → (∀ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} → D ≠ E → ∠ B A C = ∠ E D F → ∠ A B C = ∠ D E F → dist A B = k * dist D E → dist E F = e → dist B C = w) → z = w := by",
    "    intro k e z w h4 h5 h6 h7",
    "    obtain ⟨P0, Q0, R0, h8, h9, h10, h11, -, -, h12, -⟩ := h1 (Real.pi / 3) (Real.pi / 3) e (by positivity) (by positivity) (by linarith [Real.pi_pos]) h5",
    "    have h13 : ¬ Collinear ℝ {k • R0, k • P0, k • Q0} := by",
    "      rw [EuclideanGeometry.collinear_iff_eq_or_eq_or_angle_eq_zero_or_angle_eq_pi, h2 k R0 P0 Q0 h4, EuclideanGeometry.angle_comm R0 P0 Q0, h11]",
    "      rintro (h14 | h14 | h14 | h14)",
    "      · exact h9 ((smul_right_injective _ h4.ne') h14).symm",
    "      · exact h8 ((smul_right_injective _ h4.ne') h14).symm",
    "      · linarith [Real.pi_pos]",
    "      · linarith [Real.pi_pos]",
    "    have h14 : ∠ (k • P0) (k • R0) (k • Q0) = ∠ P0 R0 Q0 := h2 k P0 R0 Q0 h4",
    "    have h15 : ∠ (k • R0) (k • P0) (k • Q0) = ∠ R0 P0 Q0 := h2 k R0 P0 Q0 h4",
    "    have h16 : dist (k • R0) (k • P0) = k * dist R0 P0 := by rw [dist_smul₀, Real.norm_of_nonneg h4.le]",
    "    exact (h6 _ _ _ R0 P0 Q0 h13 h9.symm h14 h15 h16 h12).symm.trans (h7 _ _ _ R0 P0 Q0 h13 h9.symm h14 h15 h16 h12)",
    "  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t",
)

_U_9_5_RECOVER_REFERENCE_SIDE = _lines(
    "  intro v1 h",
    _SINGLE_DISTANCE,
    _SCALED_DISTANCES,
    "  have h3 : ∀ k b z w : ℝ, 0 < k → 0 < b → (∀ A B C D E F : EuclideanSpace ℝ (Fin 2), (∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = k * dist (![D, E, F] i) (![D, E, F] j)) → dist B C = b → dist E F = z) → (∀ A B C D E F : EuclideanSpace ℝ (Fin 2), (∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = k * dist (![D, E, F] i) (![D, E, F] j)) → dist B C = b → dist E F = w) → z = w := by",
    "    intro k b z w h4 h5 h6 h7",
    "    have h8 := h1 k h4 0 0 (EuclideanSpace.single 0 (b / k))",
    "    have h9 : dist (k • (0 : EuclideanSpace ℝ (Fin 2))) (k • EuclideanSpace.single 0 (b / k)) = b := by",
    "      rw [dist_smul₀, Real.norm_of_nonneg h4.le, h2 _ (by positivity)]",
    "      field_simp",
    "    exact (h6 _ _ _ 0 0 _ h8 h9).symm.trans (h7 _ _ _ 0 0 _ h8 h9)",
    "  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t",
)

_U_9_5_CONSTRUCT_MIDLINE_SIMILARITY = _lines(
    "  intro v1 h",
    "  have h1 : ∀ d z w : ℝ, 0 < d → (∀ A B C : EuclideanSpace ℝ (Fin 2), dist (midpoint ℝ A B) (midpoint ℝ A C) = d → dist B C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), dist (midpoint ℝ A B) (midpoint ℝ A C) = d → dist B C = w) → z = w := by",
    "    intro d z w h2 h3 h4",
    "    have h5 : dist (midpoint ℝ (0 : EuclideanSpace ℝ (Fin 2)) 0) (midpoint ℝ 0 (EuclideanSpace.single 0 (2 * d))) = d := by",
    "      rw [dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), midpoint_vsub_midpoint_same_left, norm_smul, ← dist_eq_norm_vsub]",
    "      simp [abs_of_pos h2]",
    "    exact (h3 0 0 _ h5).symm.trans (h4 0 0 _ h5)",
    "  exact h1 _ _ _ (by norm_num) h t",
)

_U_9_6_FIND_OTHER_AREA = _lines(
    "  intro v1 h",
    "  have h1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩",
    _AREA_ROTATION,
    "  obtain ⟨o⟩ : Nonempty (Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩",
    "  have h3 : ∀ k S z w : ℝ, 0 < k → 0 < S → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)), A -ᵥ B = (-k) • (C -ᵥ B) → |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = S → |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = z) → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)), A -ᵥ B = (-k) • (C -ᵥ B) → |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = S → |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = w) → z = w := by",
    "    intro k S z w h4 h5 h6 h7",
    "    have h8 : (-k * (2 * S / k)) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2)) = (-k) • ((2 * S / k) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) := by",
    "      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, smul_smul]",
    "    have h9 : |o.areaForm ((-k * (2 * S / k)) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0)| / 2 = S := by",
    "      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h2]",
    "      rw [show -k * (2 * S / k) = -(2 * S) by field_simp, abs_neg, abs_of_pos (by positivity)]",
    "      ring",
    "    exact (h6 o _ 0 _ _ h8 h9).symm.trans (h7 o _ 0 _ _ h8 h9)",
    "  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t",
)

_U_9_6_COMMON_HEIGHT = _lines(
    "  intro v1 h",
    "  have h1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩",
    _AREA_ROTATION,
    "  obtain ⟨o⟩ : Nonempty (Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩",
    _COMMON_HEIGHT_PIN,
    "  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t",
)

_U_9_6_COMMON_BASE_HEIGHT_RATIO = _lines(
    "  intro v1 h",
    "  have h1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩",
    _AREA_ROTATION,
    "  obtain ⟨o⟩ : Nonempty (Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩",
    "  have h3 : ∀ k S z w : ℝ, 0 < S → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), C -ᵥ A = k • (D -ᵥ A) + x • (B -ᵥ A) → |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = S → |o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = z) → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), C -ᵥ A = k • (D -ᵥ A) + x • (B -ᵥ A) → |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = S → |o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = w) → z = w := by",
    "    intro k S z w h5 h6 h7",
    "    have h8 : |o.areaForm ((2 * S) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0)| / 2 = S := by",
    "      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h2, abs_of_pos (by positivity)]",
    "      ring",
    "    have h9 : k • o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2)) = k • (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0) + (0 : ℝ) • ((2 * S) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) := by",
    "      rw [vsub_eq_sub, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, zero_smul, add_zero]",
    "    exact (h6 o 0 _ _ _ 0 h9 h8).symm.trans (h7 o 0 _ _ _ 0 h9 h8)",
    "  exact h3 _ _ _ _ (by norm_num) h t",
)

_U_9_6_RECOVER_BASE_RATIO = _lines(
    "  intro v1 h",
    "  have h1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩",
    _AREA_ROTATION,
    "  obtain ⟨o⟩ : Nonempty (Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩",
    "  have h3 : ∀ k b z w : ℝ, 0 < k → 0 < b → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), o.areaForm (C -ᵥ B) (D -ᵥ B) ≠ 0 → A -ᵥ B = x • (C -ᵥ B) → |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = k * (|o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2) → dist B C = b → dist A B = z) → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), o.areaForm (C -ᵥ B) (D -ᵥ B) ≠ 0 → A -ᵥ B = x • (C -ᵥ B) → |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = k * (|o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2) → dist B C = b → dist A B = w) → z = w := by",
    "    intro k b z w h4 h5 h6 h7",
    "    have h8 : o.areaForm (b • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0) ≠ 0 := by",
    "      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h2]",
    "      exact h5.ne'",
    "    have h9 : (k * b) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2)) = k • (b • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) := by",
    "      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, smul_smul]",
    "    have h10 : |o.areaForm ((k * b) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0)| / 2 = k * (|o.areaForm (b • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0)| / 2) := by",
    "      simp only [vsub_eq_sub, sub_zero]",
    "      rw [h2, h2, abs_of_pos (by positivity), abs_of_pos h5]",
    "      ring",
    "    have h11 : dist (0 : EuclideanSpace ℝ (Fin 2)) (b • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2))) = b := by",
    "      simp [norm_smul, abs_of_pos h5]",
    "    exact (h6 o _ 0 _ _ k h8 h9 h10 h11).symm.trans (h7 o _ 0 _ _ k h8 h9 h10 h11)",
    "  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t",
)

_U_9_6_TOTAL_AREA_PARTITION = _lines(
    "  intro v1 h",
    "  have h1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩",
    _AREA_ROTATION,
    "  obtain ⟨o⟩ : Nonempty (Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩",
    "  have h3 : ∀ r T z w : ℝ, 0 < r → 0 < T → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)), A -ᵥ B = (-r) • (C -ᵥ B) → |o.areaForm (C -ᵥ A) (D -ᵥ A)| / 2 = T → |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = z) → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)), A -ᵥ B = (-r) • (C -ᵥ B) → |o.areaForm (C -ᵥ A) (D -ᵥ A)| / 2 = T → |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = w) → z = w := by",
    "    intro r T z w h4 h5 h6 h7",
    "    have h8 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ (r / (1 + r)) • ((2 * T) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2))) = (-r) • ((2 * T) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (r / (1 + r)) • ((2 * T) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)))) := by",
    "      rw [vsub_eq_sub, vsub_eq_sub, smul_smul, zero_sub, ← sub_smul, smul_smul, ← neg_smul]",
    "      congr 1",
    "      field_simp",
    "      ring",
    "    have h9 : |o.areaForm ((2 * T) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0)| / 2 = T := by",
    "      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h2, abs_of_pos (by positivity)]",
    "      ring",
    "    exact (h6 o 0 _ _ _ h8 h9).symm.trans (h7 o 0 _ _ _ h8 h9)",
    "  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t",
)

_U_9_7_FORTYFIVE = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    "  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist A C = a → dist A B = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist A C = a → dist A B = w) → z = w := by",
    "    intro x y c a z w h3 h4 h5 h6 h7 h18 h19",
    "    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)",
    "    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)",
    "    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)",
    "    obtain ⟨A, B, C, -, -, -, -, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin y) h3 h4 (by linarith) (by positivity)",
    "    replace h13 : ∠ A C B = c := by rw [h13]; linarith",
    "    have h17 : dist A C = a := by",
    "      rw [h15]",
    "      field_simp",
    "    exact (h18 A B C h12 h13 h17).symm.trans (h19 A B C h12 h13 h17)",
    "  exact h2 (#2 * π / 180) _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t",
)

_U_9_7_FORTYFIVE_PERIMETER = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    "  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist A C = a → dist A B + dist A C + dist B C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist A C = a → dist A B + dist A C + dist B C = w) → z = w := by",
    "    intro x y c a z w h3 h4 h5 h6 h7 h18 h19",
    "    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)",
    "    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)",
    "    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)",
    "    obtain ⟨A, B, C, -, -, -, -, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin y) h3 h4 (by linarith) (by positivity)",
    "    replace h13 : ∠ A C B = c := by rw [h13]; linarith",
    "    have h17 : dist A C = a := by",
    "      rw [h15]",
    "      field_simp",
    "    exact (h18 A B C h12 h13 h17).symm.trans (h19 A B C h12 h13 h17)",
    "  exact h2 (#2 * π / 180) _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t",
)

_U_9_7_FORTYFIVE_LEG_FROM_HYPOTENUSE = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    _FORTYFIVE_LEG_PIN,
    "  exact h2 (#2 * π / 180) _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t",
)

_U_9_7_SCALE_RATIO_TABLE = _lines(
    "  intro v1 v2 v3 h",
    _TRIANGLE_BY_ANGLES,
    "  have h2 : ∀ x y c a z1 z2 z3 w1 w2 w3 : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist A C = a → dist A C = z1 ∧ dist B C = z2 ∧ dist A B = z3) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist A C = a → dist A C = w1 ∧ dist B C = w2 ∧ dist A B = w3) → z1 = w1 ∧ z2 = w2 ∧ z3 = w3 := by",
    "    intro x y c a z1 z2 z3 w1 w2 w3 h3 h4 h5 h6 h7 h18 h19",
    "    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)",
    "    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)",
    "    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)",
    "    obtain ⟨A, B, C, -, -, -, -, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin y) h3 h4 (by linarith) (by positivity)",
    "    replace h13 : ∠ A C B = c := by rw [h13]; linarith",
    "    have h17 : dist A C = a := by",
    "      rw [h15]",
    "      field_simp",
    "    exact ⟨(h18 A B C h12 h13 h17).1.symm.trans (h19 A B C h12 h13 h17).1, (h18 A B C h12 h13 h17).2.1.symm.trans (h19 A B C h12 h13 h17).2.1, (h18 A B C h12 h13 h17).2.2.symm.trans (h19 A B C h12 h13 h17).2.2⟩",
    "  exact h2 (#2 * π / 180) _ _ _ _ _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t",
)

_U_9_7_THIRTY_SIXTY = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    "  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist B C = a → dist A B = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist B C = a → dist A B = w) → z = w := by",
    "    intro x y c a z w h3 h4 h5 h6 h7 h18 h19",
    "    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)",
    "    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)",
    "    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)",
    "    obtain ⟨A, B, C, -, -, -, -, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin x) h3 h4 (by linarith) (by positivity)",
    "    replace h13 : ∠ A C B = c := by rw [h13]; linarith",
    "    have h17 : dist B C = a := by",
    "      rw [h16]",
    "      field_simp",
    "    exact (h18 A B C h12 h13 h17).symm.trans (h19 A B C h12 h13 h17)",
    "  exact h2 (#2 * π / 180) _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t",
)

_U_9_7_THIRTY_SIXTY_SHORT_FROM_HYPOTENUSE = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    "  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist A B = a → dist B C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist A B = a → dist B C = w) → z = w := by",
    "    intro x y c a z w h3 h4 h5 h6 h7 h18 h19",
    "    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)",
    "    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)",
    "    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)",
    "    obtain ⟨A, B, C, -, -, -, -, h12, h13, h14, h15, h16⟩ := h1 x y (a) h3 h4 (by linarith) (by positivity)",
    "    replace h13 : ∠ A C B = c := by rw [h13]; linarith",
    "    have h17 : dist A B = a := by",
    "      rw [h14]",
    "    exact (h18 A B C h12 h13 h17).symm.trans (h19 A B C h12 h13 h17)",
    "  exact h2 (#2 * π / 180) _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t",
)

_U_9_7_THIRTY_SIXTY_LONG_FROM_SHORT = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    "  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist B C = a → dist A C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist B C = a → dist A C = w) → z = w := by",
    "    intro x y c a z w h3 h4 h5 h6 h7 h18 h19",
    "    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)",
    "    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)",
    "    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)",
    "    obtain ⟨A, B, C, -, -, -, -, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin x) h3 h4 (by linarith) (by positivity)",
    "    replace h13 : ∠ A C B = c := by rw [h13]; linarith",
    "    have h17 : dist B C = a := by",
    "      rw [h16]",
    "      field_simp",
    "    exact (h18 A B C h12 h13 h17).symm.trans (h19 A B C h12 h13 h17)",
    "  exact h2 (#2 * π / 180) _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t",
)

_U_9_7_THIRTY_SIXTY_SHORT_FROM_LONG = _lines(
    "  intro v1 h",
    _TRIANGLE_BY_ANGLES,
    "  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist A C = a → dist B C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist A C = a → dist B C = w) → z = w := by",
    "    intro x y c a z w h3 h4 h5 h6 h7 h18 h19",
    "    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)",
    "    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)",
    "    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)",
    "    obtain ⟨A, B, C, -, -, -, -, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin y) h3 h4 (by linarith) (by positivity)",
    "    replace h13 : ∠ A C B = c := by rw [h13]; linarith",
    "    have h17 : dist A C = a := by",
    "      rw [h15]",
    "      field_simp",
    "    exact (h18 A B C h12 h13 h17).symm.trans (h19 A B C h12 h13 h17)",
    "  exact h2 (#2 * π / 180) _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t",
)

_U_9_7_CONSTRUCT_EQUILATERAL_ALTITUDE = _lines(
    "  intro v1 h",
    "  have h1 : ∀ s z w : ℝ, 0 < s → (∀ A B C D : EuclideanSpace ℝ (Fin 2), dist A B = s → dist A C = s → dist B C = s → Sbtw ℝ B D C → ∠ A D B = π / 2 → dist A D = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), dist A B = s → dist A C = s → dist B C = s → Sbtw ℝ B D C → ∠ A D B = π / 2 → dist A D = w) → z = w := by",
    "    intro s z w h2 h3 h4",
    "    have h5 : (0 : ℝ) ≤ 3 := by norm_num",
    "    have h6 : dist (!₂[0, s / 2 * √3] : EuclideanSpace ℝ (Fin 2)) (!₂[-(s / 2), 0] : EuclideanSpace ℝ (Fin 2)) = s := by",
    "      simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, abs_of_pos h2, abs_of_nonneg (Real.sqrt_nonneg 3)]",
    "      rw [Real.sqrt_eq_iff_mul_self_eq_of_pos h2]",
    "      nlinarith [Real.sq_sqrt h5]",
    "    have h7 : dist (!₂[0, s / 2 * √3] : EuclideanSpace ℝ (Fin 2)) (!₂[s / 2, 0] : EuclideanSpace ℝ (Fin 2)) = s := by",
    "      simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, abs_of_pos h2, abs_of_nonneg (Real.sqrt_nonneg 3)]",
    "      rw [Real.sqrt_eq_iff_mul_self_eq_of_pos h2]",
    "      nlinarith [Real.sq_sqrt h5]",
    "    have h8 : dist (!₂[-(s / 2), 0] : EuclideanSpace ℝ (Fin 2)) (!₂[s / 2, 0] : EuclideanSpace ℝ (Fin 2)) = s := by",
    "      simp [EuclideanSpace.dist_eq, Fin.sum_univ_two]",
    "      rw [Real.dist_eq, show -(s / 2) - s / 2 = -s by ring, abs_neg, abs_of_pos h2]",
    "    have h9 : Sbtw ℝ (!₂[-(s / 2), 0] : EuclideanSpace ℝ (Fin 2)) (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) (!₂[s / 2, 0] : EuclideanSpace ℝ (Fin 2)) := by",
    "      have h10 : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) = midpoint ℝ (!₂[-(s / 2), 0] : EuclideanSpace ℝ (Fin 2)) (!₂[s / 2, 0] : EuclideanSpace ℝ (Fin 2)) := by",
    "        ext i; fin_cases i <;> simp [midpoint_eq_smul_add]",
    "      rw [h10]",
    "      refine sbtw_midpoint_of_ne ℝ (fun h11 => ?_)",
    "      have h12 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h11",
    "      simp at h12",
    "      linarith",
    "    have h10 : ∠ (!₂[0, s / 2 * √3] : EuclideanSpace ℝ (Fin 2)) (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) (!₂[-(s / 2), 0] : EuclideanSpace ℝ (Fin 2)) = π / 2 := by",
    "      rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]",
    "      simp [PiLp.inner_apply, Fin.sum_univ_two]",
    "    exact (h3 _ _ _ _ h6 h7 h8 h9 h10).symm.trans (h4 _ _ _ _ h6 h7 h8 h9 h10)",
    "  exact h1 _ _ _ (by norm_num) h t",
)


_U_9_13_SHORT_LEG_SIDES = _lines(
    "  intro v1 v2 v3 h",
    _TRIANGLE_BY_ANGLES,
    "  have h2 : ∀ x y c a z0 z1 z2 w0 w1 w2 : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist B C = a → dist B C = z0 ∧ dist A C = z1 ∧ dist A B = z2) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ A B C = y → ∠ A C B = c → dist B C = a → dist B C = w0 ∧ dist A C = w1 ∧ dist A B = w2) → z0 = w0 ∧ z1 = w1 ∧ z2 = w2 := by",
    "    intro x y c a z0 z1 z2 w0 w1 w2 h3 h4 h5 h6 h7 h18 h19",
    "    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)",
    "    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)",
    "    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)",
    "    obtain ⟨A, B, C, -, -, -, -, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin x) h3 h4 (by linarith) (by positivity)",
    "    replace h13 : ∠ A C B = c := by rw [h13]; linarith",
    "    have h17 : dist B C = a := by",
    "      rw [h16]",
    "      field_simp",
    "    exact ⟨(h18 A B C h12 h13 h17).1.symm.trans (h19 A B C h12 h13 h17).1, (h18 A B C h12 h13 h17).2.1.symm.trans (h19 A B C h12 h13 h17).2.1, (h18 A B C h12 h13 h17).2.2.symm.trans (h19 A B C h12 h13 h17).2.2⟩",
    "  exact h2 (#2 * π / 180) _ _ _ _ _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t",
)

_U_10_14_TANGENT_LENGTH_FROM_POINT = _lines(
    "  intro v1 h",
    "  have h1 : dist (!₂[?1, 0] : EuclideanSpace ℝ (Fin 2)) (EuclideanGeometry.Sphere.mk (!₂[0, #1] : EuclideanSpace ℝ (Fin 2)) #1).center = #2 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
    "  have h2 : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) ∈ EuclideanGeometry.Sphere.mk (!₂[0, #1] : EuclideanSpace ℝ (Fin 2)) #1 := by",
    "    rw [EuclideanGeometry.mem_sphere]",
    "    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
    "  have h3 : (EuclideanGeometry.Sphere.mk (!₂[0, #1] : EuclideanSpace ℝ (Fin 2)) #1).IsTangentAt !₂[0, 0] line[ℝ, !₂[?1, 0], !₂[0, 0]] := by",
    "    rw [EuclideanGeometry.Sphere.isTangentAt_iff_dist_sq_eq_power h2, EuclideanGeometry.Sphere.power]",
    "    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
    "  exact (h (EuclideanGeometry.Sphere.mk !₂[0, #1] #1) !₂[?1, 0] !₂[0, 0] rfl h1 h3).symm.trans (t (EuclideanGeometry.Sphere.mk !₂[0, #1] #1) !₂[?1, 0] !₂[0, 0] rfl h1 h3)",
)

_U_10_15_CHORD_FROM_CENTER_DISTANCE = _lines(
    "  intro v1 h",
    "  have h1 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[-?1 / 2, #2] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
    "  have h2 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[?1 / 2, #2] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
    "  have h3 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) (midpoint ℝ !₂[-?1 / 2, #2] !₂[?1 / 2, #2]) = #2 := by norm_num [midpoint_eq_smul_add, EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
    "  exact (h _ _ _ h1 h2 h3).symm.trans (t _ _ _ h1 h2 h3)",
)

_U_10_16_THALES_THIRD_SIDE = _lines(
    "  intro v1 h",
    "  have h1 : dist (!₂[-#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#1 / 2, 0] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
    "  have h2 : dist (!₂[#2 ^ 2 / #1 - #1 / 2, #2 * ?1 / #1] : EuclideanSpace ℝ (Fin 2)) (midpoint ℝ !₂[-#1 / 2, 0] !₂[#1 / 2, 0]) = dist (!₂[-#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#1 / 2, 0] / 2 := by norm_num [midpoint_eq_smul_add, EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
    "  have h3 : dist (!₂[#2 ^ 2 / #1 - #1 / 2, #2 * ?1 / #1] : EuclideanSpace ℝ (Fin 2)) !₂[-#1 / 2, 0] = #2 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
    "  exact (h _ _ _ h1 h2 h3).symm.trans (t _ _ _ h1 h2 h3)",
)

_U_10_17_INCIRCLE_VERTEX_TANGENT = _lines(
    "  intro v1 h",
    "  obtain ⟨y, h1, h2⟩ : ∃ y : ℝ, 0 < y ∧ y ^ 2 = #3 ^ 2 - ((#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1)) ^ 2 := ⟨√(#3 ^ 2 - ((#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1)) ^ 2), Real.sqrt_pos.2 (by norm_num), Real.sq_sqrt (by norm_num)⟩",
    "  have h3 : ∀ (p q : EuclideanSpace ℝ (Fin 2)) (r : ℝ), 0 ≤ r → (p 0 - q 0) ^ 2 + (p 1 - q 1) ^ 2 = r ^ 2 → dist p q = r := by",
    "    intro p q r h4 h5",
    "    rw [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, Real.dist_eq, sq_abs, sq_abs, h5, Real.sqrt_sq h4]",
    "  have h4 : ∀ (c p q r : EuclideanSpace ℝ (Fin 2)) (ρ : ℝ), dist p c = ρ → Wbtw ℝ q p r → (q 0 - p 0) * (p 0 - c 0) + (q 1 - p 1) * (p 1 - c 1) = 0 → (r 0 - p 0) * (p 0 - c 0) + (r 1 - p 1) * (p 1 - c 1) = 0 → (EuclideanGeometry.Sphere.mk c ρ).IsTangentAt p line[ℝ, q, r] := by",
    "    intro c p q r ρ h5 h6 h7 h8",
    "    refine ⟨EuclideanGeometry.mem_sphere.2 h5, h6.mem_affineSpan, affineSpan_le.2 ?_⟩",
    "    rintro z (rfl | rfl) <;> simpa [EuclideanGeometry.Sphere.mem_orthRadius_iff_inner_left, PiLp.inner_apply, Fin.sum_univ_two, mul_comm] using by linarith",
    "  have w1 : Wbtw ℝ (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[(#1 + #3 - #2) / 2, 0] !₂[#1, 0] := ⟨(#1 + #3 - #2) / (2 * #1), ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩",
    "  have w2 : Wbtw ℝ (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#1 + (#1 + #2 - #3) / (2 * #2) * ((#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1) - #1), (#1 + #2 - #3) / (2 * #2) * y] !₂[(#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1), y] := ⟨(#1 + #2 - #3) / (2 * #2), ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩",
    "  have w3 : Wbtw ℝ (!₂[(#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1), y] : EuclideanSpace ℝ (Fin 2)) !₂[(#1 + #3 - #2) / (2 * #3) * ((#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1)), (#1 + #3 - #2) / (2 * #3) * y] !₂[0, 0] := Wbtw.symm ⟨(#1 + #3 - #2) / (2 * #3), ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩",
    "  have k1 := h4 !₂[(#1 + #3 - #2) / 2, #1 * y / (#1 + #2 + #3)] _ _ _ (#1 * y / (#1 + #2 + #3)) (h3 _ _ _ (by positivity) (by simp)) w1 (by simp) (by simp)",
    "  have k2 := h4 !₂[(#1 + #3 - #2) / 2, #1 * y / (#1 + #2 + #3)] _ _ _ (#1 * y / (#1 + #2 + #3)) (h3 _ _ _ (by positivity) (by simp; nlinarith [h2])) w2 (by simp; nlinarith [h2]) (by simp; nlinarith [h2])",
    "  have k3 := h4 !₂[(#1 + #3 - #2) / 2, #1 * y / (#1 + #2 + #3)] _ _ _ (#1 * y / (#1 + #2 + #3)) (h3 _ _ _ (by positivity) (by simp; nlinarith [h2])) w3 (by simp; nlinarith [h2]) (by simp; nlinarith [h2])",
    "  have d1 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#1, 0] = #1 := h3 _ _ _ (by norm_num) (by simp)",
    "  have d2 : dist (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[(#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1), y] = #2 := h3 _ _ _ (by norm_num) (by simp; nlinarith [h2])",
    "  have d3 : dist (!₂[(#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1), y] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] = #3 := h3 _ _ _ (by norm_num) (by simp; nlinarith [h2])",
    "  exact (h _ _ _ _ _ _ _ w1 w2 w3 k1 k2 k3 d1 d2 d3).symm.trans (t _ _ _ _ _ _ _ w1 w2 w3 k1 k2 k3 d1 d2 d3)",
)

_U_10_19_CHORD_SEGMENT_PRODUCT = _lines(
    "  intro v1 h",
    "  have c1 : EuclideanGeometry.Cospherical {(!₂[-#1, 0] : EuclideanSpace ℝ (Fin 2)), !₂[#2, 0], !₂[0, -#3], !₂[0, ?1]} := by",
    "    refine ⟨!₂[(#2 - #1) / 2, (?1 - #3) / 2], dist (!₂[-#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[(#2 - #1) / 2, (?1 - #3) / 2], ?_⟩",
    "    simp only [Set.mem_insert_iff, Set.mem_singleton_iff]",
    "    rintro p (rfl | rfl | rfl | rfl) <;> norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
    "  have a1 : ∠ (!₂[-#1, 0] : EuclideanSpace ℝ (Fin 2)) 0 !₂[#2, 0] = π := by",
    "    rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_eq_pi_iff]",
    "    refine ⟨by simp, -(#2 / #1), by norm_num, by ext i; fin_cases i <;> norm_num⟩",
    "  have a2 : ∠ (!₂[0, -#3] : EuclideanSpace ℝ (Fin 2)) 0 !₂[0, ?1] = π := by",
    "    rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_eq_pi_iff]",
    "    refine ⟨by simp, -(?1 / #3), by norm_num, by ext i; fin_cases i <;> norm_num⟩",
    "  have d1 : dist (!₂[-#1, 0] : EuclideanSpace ℝ (Fin 2)) 0 = #1 := by norm_num [dist_zero_right, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
    "  have d2 : dist (!₂[#2, 0] : EuclideanSpace ℝ (Fin 2)) 0 = #2 := by norm_num [dist_zero_right, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
    "  have d3 : dist (!₂[0, -#3] : EuclideanSpace ℝ (Fin 2)) 0 = #3 := by norm_num [dist_zero_right, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
    "  exact (h _ _ _ _ _ c1 a1 a2 d1 d2 d3).symm.trans (t _ _ _ _ _ c1 a1 a2 d1 d2 d3)",
)

_U_11_20_CIRCUMCENTRE_POINT = _lines(
    "  intro v1 v2 h",
    "  simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, sq_nonneg] at h",
    "  constructor <;> nlinarith [h.1, h.2]",
)

_U_11_20_CIRCUMRADIUS = _lines(
    "  rintro v1 ⟨O, h1, h2, h3⟩",
    "  have h4 : v1 ^ 2 = (O.ofLp 0 - #(1)) ^ 2 + (O.ofLp 1 - #(2)) ^ 2 := by",
    "    rw [← h1, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]",
    "    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]",
    "  have h5 : v1 ^ 2 = (O.ofLp 0 - #(3)) ^ 2 + (O.ofLp 1 - #(4)) ^ 2 := by",
    "    rw [← h2, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]",
    "    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]",
    "  have h6 : v1 ^ 2 = (O.ofLp 0 - #(5)) ^ 2 + (O.ofLp 1 - #(6)) ^ 2 := by",
    "    rw [← h3, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]",
    "    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]",
    "  have h7 : 0 ≤ v1 := by rw [← h1]; exact dist_nonneg",
    "  have h8 : O.ofLp 0 = ((#(3) ^ 2 + #(4) ^ 2 - #(1) ^ 2 - #(2) ^ 2) * (2 * (#(6) - #(4))) - (2 * (#(4) - #(2))) * (#(5) ^ 2 + #(6) ^ 2 - #(3) ^ 2 - #(4) ^ 2)) / ((2 * (#(3) - #(1))) * (2 * (#(6) - #(4))) - (2 * (#(4) - #(2))) * (2 * (#(5) - #(3)))) := by",
    "    rw [eq_div_iff (by norm_num)]",
    "    linear_combination (2 * (#(6) - #(4))) * (h5 - h4) - (2 * (#(4) - #(2))) * (h6 - h5)",
    "  have h9 : O.ofLp 1 = ((2 * (#(3) - #(1))) * (#(5) ^ 2 + #(6) ^ 2 - #(3) ^ 2 - #(4) ^ 2) - (#(3) ^ 2 + #(4) ^ 2 - #(1) ^ 2 - #(2) ^ 2) * (2 * (#(5) - #(3)))) / ((2 * (#(3) - #(1))) * (2 * (#(6) - #(4))) - (2 * (#(4) - #(2))) * (2 * (#(5) - #(3)))) := by",
    "    rw [eq_div_iff (by norm_num)]",
    "    linear_combination (2 * (#(3) - #(1))) * (h6 - h5) - (2 * (#(5) - #(3))) * (h5 - h4)",
    "  rw [h8, h9] at h4",
    "  have h10 : v1 ^ 2 = ?(1) ^ 2 := by",
    "    rw [h4]",
    "    norm_num [mul_pow]",
    "  exact (pow_left_inj₀ h7 (by positivity) two_ne_zero).1 h10",
)

_U_11_21_BISECTOR_AXIS_POINT = _lines(
    "  intro v1 h",
    "  rw [AffineSubspace.mem_perpBisector_iff_dist_eq] at h",
    "  simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, sq_nonneg] at h",
    "  nlinarith [h]",
)

_U_11_22_REFLECT_POINT_IN_LINE = _lines(
    "  rintro v1 v2 ⟨h1, h2, h3⟩",
    "  rw [AffineSubspace.mem_perpBisector_iff_dist_eq] at h1 h2",
    "  have h4 := congrArg (fun r : ℝ => r ^ 2) h1",
    "  have h5 := congrArg (fun r : ℝ => r ^ 2) h2",
    "  simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sq_sqrt, add_nonneg, sq_nonneg] at h4 h5",
    "  have h6 : (v1 - #1) * (#5 - #3) + (v2 - #2) * (#6 - #4) = 0 := by nlinarith",
    "  have h7 : (v1 - #1) ^ 2 + (v2 - #2) ^ 2 + 2 * ((v1 - #1) * (#1 - #3) + (v2 - #2) * (#2 - #4)) = 0 := by nlinarith",
    "  have h8 : ((v2 - #2) * (#5 - #3) - (v1 - #1) * (#6 - #4)) * ((v2 - #2) * (#5 - #3) - (v1 - #1) * (#6 - #4) + 2 * ((#2 - #4) * (#5 - #3) - (#1 - #3) * (#6 - #4))) = 0 := by",
    "    linear_combination ((#5 - #3) ^ 2 + (#6 - #4) ^ 2) * h7 - ((v1 - #1) * (#5 - #3) + (v2 - #2) * (#6 - #4) + 2 * ((#1 - #3) * (#5 - #3) + (#2 - #4) * (#6 - #4))) * h6",
    "  rcases mul_eq_zero.1 h8 with h9 | h9",
    "  · exfalso",
    "    have h10 : ((v1 - #1) ^ 2 + (v2 - #2) ^ 2) * ((#5 - #3) ^ 2 + (#6 - #4) ^ 2) = 0 := by",
    "      linear_combination ((v1 - #1) * (#5 - #3) + (v2 - #2) * (#6 - #4)) * h6 + ((v2 - #2) * (#5 - #3) - (v1 - #1) * (#6 - #4)) * h9",
    "    have h11 : (v1 - #1) ^ 2 + (v2 - #2) ^ 2 = 0 := by",
    "      rcases mul_eq_zero.1 h10 with h12 | h12",
    "      · exact h12",
    "      · norm_num at h12",
    "    apply h3",
    "    have h12 : v1 = #1 := by nlinarith [sq_nonneg (v1 - #1), sq_nonneg (v2 - #2)]",
    "    have h13 : v2 = #2 := by nlinarith [sq_nonneg (v1 - #1), sq_nonneg (v2 - #2)]",
    "    rw [h12, h13]",
    "  · constructor <;> nlinarith",
)

_U_11_23_PARALLELOGRAM_OTHER_DIAGONAL = _lines(
    "  intro v1 h",
    "  have h0 : (0 : ℝ) ≤ #2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2 := by norm_num",
    "  have h1 : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) -ᵥ !₂[#1, 0] = !₂[(#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1), √(#2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2)] -ᵥ !₂[(#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1) + #1, √(#2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2)] := by",
    "    ext i; fin_cases i <;> simp",
    "  have h2 : dist (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
    "  have h3 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[(#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1), √(#2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2)] = #2 := by",
    "    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sq_sqrt h0, div_pow, mul_pow, Real.sq_sqrt, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
    "  have h4 : dist (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[(#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1), √(#2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2)] = #3 := by",
    "    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sq_sqrt h0, div_pow, mul_pow, Real.sq_sqrt, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
    "  exact (h _ _ _ _ h1 h2 h3 h4).symm.trans (t _ _ _ _ h1 h2 h3 h4)",
)

_U_11_23_RHOMBUS_SIDE = _lines(
    "  intro v1 h",
    "  have h1 : (!₂[0, -#2 / 2] : EuclideanSpace ℝ (Fin 2)) -ᵥ !₂[-#1 / 2, 0] = (!₂[#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) -ᵥ !₂[0, #2 / 2] := by",
    "    ext i; fin_cases i <;> norm_num",
    "  have h2 : dist (!₂[-#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, -#2 / 2] = dist (!₂[0, -#2 / 2] : EuclideanSpace ℝ (Fin 2)) !₂[#1 / 2, 0] := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
    "  have h3 : dist (!₂[-#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#1 / 2, 0] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
    "  have h4 : dist (!₂[0, -#2 / 2] : EuclideanSpace ℝ (Fin 2)) !₂[0, #2 / 2] = #2 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
    "  exact (h _ _ _ _ h1 h2 h3 h4).symm.trans (t _ _ _ _ h1 h2 h3 h4)",
)

_U_11_24_SHORTEST_PATH_VIA_AXIS = _lines(
    "  intro v1 h",
    "  exact h.unique t",
)

_U_9_17_SIXTY_DEGREE_OPPOSITE_SIDE = _lines(
    "  intro v1 h",
    "  have h1 : ∠ (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) 0 !₂[#2 * Real.cos (60 * π / 180), #2 * Real.sin (60 * π / 180)] = 60 * π / 180 := by",
    "    rw [EuclideanGeometry.angle, InnerProductGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, EuclideanSpace.norm_eq, EuclideanSpace.norm_eq]",
    "    have h2 : (#2 * Real.cos (60 * π / 180)) ^ 2 + (#2 * Real.sin (60 * π / 180)) ^ 2 = #2 ^ 2 := by nlinarith [Real.cos_sq_add_sin_sq (60 * π / 180)]",
    "    simp [Fin.sum_univ_two, PiLp.inner_apply, h2]",
    "    rw [show #2 * Real.cos (60 * π / 180) * #1 / (#1 * #2) = Real.cos (60 * π / 180) by field_simp]",
    "    exact Real.arccos_cos (by positivity) (by nlinarith [Real.pi_pos])",
    "  have h3 : dist (0 : EuclideanSpace ℝ (Fin 2)) !₂[#1, 0] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
    "  have h4 : dist (0 : EuclideanSpace ℝ (Fin 2)) !₂[#2 * Real.cos (60 * π / 180), #2 * Real.sin (60 * π / 180)] = #2 := by",
    "    have h2 : (#2 * Real.cos (60 * π / 180)) ^ 2 + (#2 * Real.sin (60 * π / 180)) ^ 2 = #2 ^ 2 := by nlinarith [Real.cos_sq_add_sin_sq (60 * π / 180)]",
    "    simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, h2]",
    "  exact (h _ _ _ h1 h3 h4).symm.trans (t _ _ _ h1 h3 h4)",
)




def _altitude_proof(p: str, q: str) -> tuple:
    """The proof of a 9.4 figure (the altitude CD to the hypotenuse of a right
    triangle ABC): the right angle at D on the B side, Pythagoras in the three
    right triangles, `AB = AD + DB`, then `nlinarith` solves for `dist p q`,
    which is nonnegative. Each fact is its own `have`: the template wrote them
    as one `nlinarith` line of 172 SmolLM2 tokens (lean-recipes.md §4 F-3)."""
    return ("have h6 : ∠ B D C = π / 2 := by",
            "  linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, "
            "EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]",
            "have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3",
            "have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6",
            "have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1",
            "have h10 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi",
            f"nlinarith [h7, h8, h9, h10, dist_nonneg (x := {p}) (y := {q})]")


# ---------------------------------------------------------------- figures of bands 9-11

_P_REMOTE_FROM_EXTERIOR = ("linarith [EuclideanGeometry.exterior_angle_eq_angle_add_angle (p₃ := B) D h1.symm, EuclideanGeometry.angle_comm A B C]",)

_P_TRIANGLE_ANGLE_SUM = ("linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]",)

_P_ALTERNATE_INTERIOR = ("rw [← h3]",
         "unfold EuclideanGeometry.angle",
         "rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_neg _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_neg]",)

_P_CORRESPONDING_ANGLE = ("have h5 : ∠ D C B = π - ∠ A B C := by",
         "  unfold EuclideanGeometry.angle",
         "  rw [h2, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]",
         "linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h3.angle₁₂₃_eq_pi]",)

_P_ALTERNATE_EXTERIOR = ("have h6 : ∠ D C B = ∠ A B C := by",
         "  unfold EuclideanGeometry.angle",
         "  rw [h2, InnerProductGeometry.angle_smul_left_of_neg _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_neg]",
         "linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h4.angle₁₂₃_eq_pi, EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h3.angle₁₂₃_eq_pi]",)

_P_SAME_SIDE_INTERIOR = ("have h4 : ∠ B C D = π - ∠ A B C := by",
         "  unfold EuclideanGeometry.angle",
         "  rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]",
         "linarith",)

_P_VERTICAL_THEN_CORRESPONDING = ("have h7 : ∠ D C B = π - ∠ A B C := by",
         "  unfold EuclideanGeometry.angle",
         "  rw [h2, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]",
         "linarith [EuclideanGeometry.angle_eq_angle_of_angle_eq_pi_of_angle_eq_pi h3.angle₁₂₃_eq_pi h4.angle₁₂₃_eq_pi, EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h5.angle₁₂₃_eq_pi]",)

_P_BASE_FROM_VERTEX = ("constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]",)

_P_BASE_FROM_OTHER_BASE = ("linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h1]",)

_P_VERTEX_FROM_BASE = ("linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]",)

_P_SIMILAR_SIDE = ("have h3 := h1 1 2",
         "simp at h3",
         "linarith",)

_P_COMMON_HEIGHT_OTHER_AREA = ("rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul] at h2",
         "generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 ⊢",
         "norm_num at h2",
         "linarith",)

_P_COMMON_HEIGHT_AREA = ("rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul]",
         "generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 ⊢",
         "norm_num",
         "linarith",)

_P_COMMON_BASE_AREA = ("rw [h1, map_add, map_smul, map_smul, o.areaForm_apply_self, smul_zero, add_zero, smul_eq_mul, abs_mul]",
         "generalize |o.areaForm (B -ᵥ A) (D -ᵥ A)| = y at h2 ⊢",
         "norm_num",
         "linarith",)

_P_THIRTY_SIXTY_HYPOTENUSE = ("have h4 : ∠ A C B = π / 2 := by linarith",
         "have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4",
         "rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5",
         "linarith",)


_figure('remote_from_exterior', 'ss',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B C D = #1 * π / 180) (h3 : ∠ B A C = #2 * π / 180) : ∠ A B C = ?1 * π / 180",
        _P_REMOTE_FROM_EXTERIOR,
        _U_9_1_REMOTE_FROM_EXTERIOR,
        'the exterior angle at C is the sum of the two remote interior angles, so the other remote angle is the difference (question words: exterior angle, one remote interior angle, the other remote angle); refs: the exterior angle, the remote angle; a given degree `d` is `d * π / 180` and the value `v` is the hole of `?1 * π / 180`')

_figure('remote_from_exterior_pi_pi', 'qq',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B C D = π / #1) (h3 : ∠ B A C = π / #2) : ∠ A B C = ?1",
        _P_REMOTE_FROM_EXTERIOR,
        _U_9_1_REMOTE_FROM_EXTERIOR,
        'the exterior angle at C is the sum of the two remote interior angles, so the other remote angle is the difference (question words: exterior angle, one remote interior angle, the other remote angle); refs: the exterior angle, the remote angle; the angles are the radian terms the question writes')

_figure('remote_from_exterior_kpi_pi', 'qqq',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B C D = #1 * π / #2) (h3 : ∠ B A C = π / #3) : ∠ A B C = ?1",
        _P_REMOTE_FROM_EXTERIOR,
        _U_9_1_REMOTE_FROM_EXTERIOR,
        'the exterior angle at C is the sum of the two remote interior angles, so the other remote angle is the difference (question words: exterior angle, one remote interior angle, the other remote angle); refs: the exterior angle, the remote angle; the angles are the radian terms the question writes')

_figure('remote_from_exterior_pi_kpi', 'qqq',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B C D = π / #1) (h3 : ∠ B A C = #2 * π / #3) : ∠ A B C = ?1",
        _P_REMOTE_FROM_EXTERIOR,
        _U_9_1_REMOTE_FROM_EXTERIOR,
        'the exterior angle at C is the sum of the two remote interior angles, so the other remote angle is the difference (question words: exterior angle, one remote interior angle, the other remote angle); refs: the exterior angle, the remote angle; the angles are the radian terms the question writes')

_figure('triangle_angle_sum', 'ss',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ B A C = #1 * π / 180) (h3 : ∠ A B C = #2 * π / 180) : ∠ A C B = ?1 * π / 180",
        _P_TRIANGLE_ANGLE_SUM,
        _U_9_1_TRIANGLE_SUM,
        'the angles of a triangle sum to π, so the third angle is π less the two given (question words: two angles, the remaining angle); refs: ∠A, ∠B; a given degree `d` is `d * π / 180` and the value `v` is the hole of `?1 * π / 180`')

_figure('right_complement', 'ss',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ A C B = #1 * π / 180) (h3 : ∠ B A C = #2 * π / 180) : ∠ A B C = ?1 * π / 180",
        _P_TRIANGLE_ANGLE_SUM,
        _U_9_1_RIGHT_COMPLEMENT,
        'the angle sum with the right angle at C stated: the acute angles are complementary (question words: right triangle, ∠C = 90°, find ∠B); refs: ∠C, ∠A; a given degree `d` is `d * π / 180` and the value `v` is the hole of `?1 * π / 180`')

_figure('right_complement_pi_pi', 'qq',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ A C B = π / #1) (h3 : ∠ B A C = π / #2) : ∠ A B C = ?1",
        _P_TRIANGLE_ANGLE_SUM,
        _U_9_1_RIGHT_COMPLEMENT,
        'the angle sum with the right angle at C stated: the acute angles are complementary (question words: right triangle, ∠C = 90°, find ∠B); refs: ∠C, ∠A; the angles are the radian terms the question writes')

_figure('exterior_angle', 'ss',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B A C = #1 * π / 180) (h3 : ∠ A B C = #2 * π / 180) : ∠ B C D = ?1 * π / 180",
        _P_REMOTE_FROM_EXTERIOR,
        _U_9_1_EXTERIOR_ANGLE,
        'the exterior angle at C is the sum of the two remote interior angles (question words: exterior angle x, remote interior angles); refs: the two remote angles; a given degree `d` is `d * π / 180` and the value `v` is the hole of `?1 * π / 180`')

_figure('exterior_angle_pi_pi', 'qq',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B A C = π / #1) (h3 : ∠ A B C = π / #2) : ∠ B C D = ?1",
        _P_REMOTE_FROM_EXTERIOR,
        _U_9_1_EXTERIOR_ANGLE,
        'the exterior angle at C is the sum of the two remote interior angles (question words: exterior angle x, remote interior angles); refs: the two remote angles; the angles are the radian terms the question writes')

_figure('exterior_angle_kpi_pi', 'qqq',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B A C = #1 * π / #2) (h3 : ∠ A B C = π / #3) : ∠ B C D = ?1",
        _P_REMOTE_FROM_EXTERIOR,
        _U_9_1_EXTERIOR_ANGLE,
        'the exterior angle at C is the sum of the two remote interior angles (question words: exterior angle x, remote interior angles); refs: the two remote angles; the angles are the radian terms the question writes')

_figure('exterior_angle_pi_kpi', 'qqq',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B A C = π / #1) (h3 : ∠ A B C = #2 * π / #3) : ∠ B C D = ?1",
        _P_REMOTE_FROM_EXTERIOR,
        _U_9_1_EXTERIOR_ANGLE,
        'the exterior angle at C is the sum of the two remote interior angles (question words: exterior angle x, remote interior angles); refs: the two remote angles; the angles are the radian terms the question writes')

_figure('alternate_interior_kpi', 'qq',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = #1 * π / #2) : ∠ B C D = ?1",
        _P_ALTERNATE_INTERIOR,
        _U_9_2_ALTERNATE_INTERIOR,
        'alternate interior angles of parallel lines are equal: the directions are opposite multiples (question words: parallel, alternate interior ∠1, ∠2); refs: the given angle (after the label number of ∠1); the angles are the radian terms the question writes')

_figure('alternate_interior_pi', 'q',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = π / #1) : ∠ B C D = ?1",
        _P_ALTERNATE_INTERIOR,
        _U_9_2_ALTERNATE_INTERIOR,
        'alternate interior angles of parallel lines are equal: the directions are opposite multiples (question words: parallel, alternate interior ∠1, ∠2); refs: the given angle (after the label number of ∠1); the angles are the radian terms the question writes')

_figure('alternate_interior', 's',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = #1 * π / 180) : ∠ B C D = ?1 * π / 180",
        _P_ALTERNATE_INTERIOR,
        _U_9_2_ALTERNATE_INTERIOR,
        'alternate interior angles of parallel lines are equal: the directions are opposite multiples (question words: parallel, alternate interior ∠1, ∠2); refs: the given angle (after the label number of ∠1); a given degree `d` is `d * π / 180` and the value `v` is the hole of `?1 * π / 180`')

_figure('corresponding_angle_kpi', 'qq',
        "(A B C D F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ B C F) (h4 : ∠ A B C = #1 * π / #2) : ∠ D C F = ?1",
        _P_CORRESPONDING_ANGLE,
        _U_9_2_CORRESPONDING,
        'corresponding angles of parallel lines are equal: the same-side angle is the supplement and the straight angle at C gives it back (question words: parallel, corresponding ∠1, ∠2); refs: the given angle; the angles are the radian terms the question writes')

_figure('corresponding_angle_pi', 'q',
        "(A B C D F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ B C F) (h4 : ∠ A B C = π / #1) : ∠ D C F = ?1",
        _P_CORRESPONDING_ANGLE,
        _U_9_2_CORRESPONDING,
        'corresponding angles of parallel lines are equal: the same-side angle is the supplement and the straight angle at C gives it back (question words: parallel, corresponding ∠1, ∠2); refs: the given angle; the angles are the radian terms the question writes')

_figure('corresponding_angle', 's',
        "(A B C D F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ B C F) (h4 : ∠ A B C = #1 * π / 180) : ∠ D C F = ?1 * π / 180",
        _P_CORRESPONDING_ANGLE,
        _U_9_2_CORRESPONDING,
        'corresponding angles of parallel lines are equal: the same-side angle is the supplement and the straight angle at C gives it back (question words: parallel, corresponding ∠1, ∠2); refs: the given angle; a given degree `d` is `d * π / 180` and the value `v` is the hole of `?1 * π / 180`')

_figure('alternate_exterior_kpi', 'qq',
        "(A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ C B E) (h4 : Sbtw ℝ B C F) (h5 : ∠ A B E = #1 * π / #2) : ∠ D C F = ?1",
        _P_ALTERNATE_EXTERIOR,
        _U_9_2_ALTERNATE_EXTERIOR,
        'alternate exterior angles of parallel lines are equal: both are supplements of equal alternate interior angles (question words: parallel, alternate exterior ∠1, ∠2); refs: the given angle; the angles are the radian terms the question writes')

_figure('alternate_exterior_pi', 'q',
        "(A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ C B E) (h4 : Sbtw ℝ B C F) (h5 : ∠ A B E = π / #1) : ∠ D C F = ?1",
        _P_ALTERNATE_EXTERIOR,
        _U_9_2_ALTERNATE_EXTERIOR,
        'alternate exterior angles of parallel lines are equal: both are supplements of equal alternate interior angles (question words: parallel, alternate exterior ∠1, ∠2); refs: the given angle; the angles are the radian terms the question writes')

_figure('alternate_exterior', 's',
        "(A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ C B E) (h4 : Sbtw ℝ B C F) (h5 : ∠ A B E = #1 * π / 180) : ∠ D C F = ?1 * π / 180",
        _P_ALTERNATE_EXTERIOR,
        _U_9_2_ALTERNATE_EXTERIOR,
        'alternate exterior angles of parallel lines are equal: both are supplements of equal alternate interior angles (question words: parallel, alternate exterior ∠1, ∠2); refs: the given angle; a given degree `d` is `d * π / 180` and the value `v` is the hole of `?1 * π / 180`')

_figure('same_side_interior_kpi', 'qq',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = #1 * π / #2) : ∠ B C D = ?1",
        _P_SAME_SIDE_INTERIOR,
        _U_9_2_SAME_SIDE,
        'same-side interior angles of parallel lines are supplementary (question words: parallel, same-side interior, its partner); refs: the given angle; the angles are the radian terms the question writes')

_figure('same_side_interior_pi', 'q',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = π / #1) : ∠ B C D = ?1",
        _P_SAME_SIDE_INTERIOR,
        _U_9_2_SAME_SIDE,
        'same-side interior angles of parallel lines are supplementary (question words: parallel, same-side interior, its partner); refs: the given angle; the angles are the radian terms the question writes')

_figure('same_side_interior', 's',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = #1 * π / 180) : ∠ B C D = ?1 * π / 180",
        _P_SAME_SIDE_INTERIOR,
        _U_9_2_SAME_SIDE,
        'same-side interior angles of parallel lines are supplementary (question words: parallel, same-side interior, its partner); refs: the given angle; a given degree `d` is `d * π / 180` and the value `v` is the hole of `?1 * π / 180`')

_figure('vertical_then_corresponding_kpi', 'qq',
        "(A B C D E F G : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ A B G) (h4 : Sbtw ℝ C B E) (h5 : Sbtw ℝ B C F) (h6 : ∠ G B E = #1 * π / #2) : ∠ D C F = ?1",
        _P_VERTICAL_THEN_CORRESPONDING,
        _U_9_2_VERTICAL_THEN_CORRESPONDING,
        'a vertical angle is equal, then the corresponding angle of parallel lines is equal (question words: vertical to ∠3, ∠3 corresponds to ∠2); refs: the given angle; the angles are the radian terms the question writes')

_figure('vertical_then_corresponding_pi', 'q',
        "(A B C D E F G : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ A B G) (h4 : Sbtw ℝ C B E) (h5 : Sbtw ℝ B C F) (h6 : ∠ G B E = π / #1) : ∠ D C F = ?1",
        _P_VERTICAL_THEN_CORRESPONDING,
        _U_9_2_VERTICAL_THEN_CORRESPONDING,
        'a vertical angle is equal, then the corresponding angle of parallel lines is equal (question words: vertical to ∠3, ∠3 corresponds to ∠2); refs: the given angle; the angles are the radian terms the question writes')

_figure('vertical_then_corresponding', 's',
        "(A B C D E F G : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ A B G) (h4 : Sbtw ℝ C B E) (h5 : Sbtw ℝ B C F) (h6 : ∠ G B E = #1 * π / 180) : ∠ D C F = ?1 * π / 180",
        _P_VERTICAL_THEN_CORRESPONDING,
        _U_9_2_VERTICAL_THEN_CORRESPONDING,
        'a vertical angle is equal, then the corresponding angle of parallel lines is equal (question words: vertical to ∠3, ∠3 corresponds to ∠2); refs: the given angle; a given degree `d` is `d * π / 180` and the value `v` is the hole of `?1 * π / 180`')

_figure('apex_from_exterior', 's',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : Sbtw ℝ A B D) (h4 : ∠ C B D = #1 * π / 180) : ∠ B A C = ?1 * π / 180",
        ("linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h3.angle₁₂₃_eq_pi, EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm C B A, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]",),
        _U_9_3_APEX_FROM_EXTERIOR,
        'the exterior angle at a base vertex of an isosceles triangle gives the base angle, and the apex is π less two base angles (question words: isosceles, exterior angle at B, ∠A); refs: the exterior angle; a given degree `d` is `d * π / 180` and the value `v` is the hole of `?1 * π / 180`')

_figure('base_from_vertex_kpi', 'qq',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ B A C = #1 * π / #2) : ∠ A B C = ?1 ∧ ∠ A C B = ?1",
        _P_BASE_FROM_VERTEX,
        _U_9_3_BASE_FROM_VERTEX,
        'the base angles of an isosceles triangle are equal and the angles sum to π (question words: isosceles, apex angle, base angles); refs: the apex angle; the angles are the radian terms the question writes')

_figure('base_from_vertex_pi', 'q',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ B A C = π / #1) : ∠ A B C = ?1 ∧ ∠ A C B = ?1",
        _P_BASE_FROM_VERTEX,
        _U_9_3_BASE_FROM_VERTEX,
        'the base angles of an isosceles triangle are equal and the angles sum to π (question words: isosceles, apex angle, base angles); refs: the apex angle; the angles are the radian terms the question writes')

_figure('base_from_vertex', 's',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ B A C = #1 * π / 180) : ∠ A B C = ?1 * π / 180 ∧ ∠ A C B = ?1 * π / 180",
        _P_BASE_FROM_VERTEX,
        _U_9_3_BASE_FROM_VERTEX,
        'the base angles of an isosceles triangle are equal and the angles sum to π (question words: isosceles, apex angle, base angles); refs: the apex angle; a given degree `d` is `d * π / 180` and the value `v` is the hole of `?1 * π / 180`')

_figure('base_from_other_base_pi', 'q',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = dist A C) (h2 : ∠ A C B = π / #1) : ∠ A B C = ?1",
        _P_BASE_FROM_OTHER_BASE,
        _U_9_3_BASE_FROM_OTHER_BASE,
        'the base angles of an isosceles triangle are equal (question words: isosceles, AB = AC, ∠C, find ∠B); refs: the given base angle; the angles are the radian terms the question writes')

_figure('base_from_other_base', 's',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = dist A C) (h2 : ∠ A C B = #1 * π / 180) : ∠ A B C = ?1 * π / 180",
        _P_BASE_FROM_OTHER_BASE,
        _U_9_3_BASE_FROM_OTHER_BASE,
        'the base angles of an isosceles triangle are equal (question words: isosceles, AB = AC, ∠C, find ∠B); refs: the given base angle; a given degree `d` is `d * π / 180` and the value `v` is the hole of `?1 * π / 180`')

_figure('vertex_from_base_pi', 'q',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ A B C = π / #1) : ∠ B A C = ?1",
        _P_VERTEX_FROM_BASE,
        _U_9_3_VERTEX_FROM_BASE,
        'the apex of an isosceles triangle is π less twice the base angle (question words: isosceles, ∠B, find ∠A); refs: the base angle; the angles are the radian terms the question writes')

_figure('vertex_from_base', 's',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ A B C = #1 * π / 180) : ∠ B A C = ?1 * π / 180",
        _P_VERTEX_FROM_BASE,
        _U_9_3_VERTEX_FROM_BASE,
        'the apex of an isosceles triangle is π less twice the base angle (question words: isosceles, ∠B, find ∠A); refs: the base angle; a given degree `d` is `d * π / 180` and the value `v` is the hole of `?1 * π / 180`')

_figure('altitude_other_segment', 'ss',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist C D = #1) (h5 : dist A D = #2) : dist B D = ?1",
        _altitude_proof("B", "D"),
        _U_9_4_RECOVER_HYPOTENUSE_SEGMENT,
        'the altitude to the hypotenuse is the geometric mean of the two segments: Pythagoras in the three right triangles (question words: altitude to the hypotenuse, one segment, the other segment); refs: the altitude, the segment')

_figure('altitude_geometric_mean', 'ss',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = #1) (h5 : dist B D = #2) : dist C D = ?1",
        _altitude_proof("C", "D"),
        _U_9_4_ALTITUDE_GEOMETRIC_MEAN,
        'the altitude to the hypotenuse is the geometric mean of the segments it cuts (question words: altitude splits the hypotenuse into, the altitude); refs: the two segments')

_figure('altitude_leg_first', 'ss',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = #1) (h5 : dist B D = #2) : dist A C = ?1",
        _altitude_proof("A", "C"),
        _U_9_4_LEG_PROJECTION,
        'a leg is the geometric mean of the hypotenuse and its adjacent segment (question words: altitude splits the hypotenuse, leg adjacent to the first segment); refs: the two segments')

_figure('altitude_leg_second', 'ss',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = #1) (h5 : dist B D = #2) : dist B C = ?1",
        _altitude_proof("B", "C"),
        _U_9_4_SOLVE_OTHER_LEG_PROJECTION,
        'the same for the leg adjacent to the second segment (question words: leg adjacent to the second segment); refs: the two segments')

_figure('parallel_cut_side_frac', 'qqq',
        "(A B C D E : EuclideanSpace ℝ (Fin 2)) (h1 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A]) (h2 : ∃ x : ℝ, E -ᵥ D = x • (C -ᵥ B)) (h3 : ∃ y : ℝ, E -ᵥ A = y • (C -ᵥ A)) (h4 : D -ᵥ A = (#1 / #2 : ℝ) • (B -ᵥ A)) (h5 : dist D E = #3) : dist B C = ?1",
        ("obtain ⟨x, h6⟩ := h2",
         "obtain ⟨y, h7⟩ := h3",
         "have h8 : (x - #1 / #2) • (B -ᵥ A) + (y - x) • (C -ᵥ A) = 0 := by",
         "  rw [← vsub_sub_vsub_cancel_right E D A, ← vsub_sub_vsub_cancel_right C B A, h7, h4] at h6",
         "  linear_combination (norm := module) h6",
         "have h9 := (LinearIndependent.pair_iff.1 h1 _ _ h8).1",
         "rw [dist_comm D E, dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), h6, norm_smul, ← dist_eq_norm_vsub, show x = #1 / #2 by linarith, dist_comm C B] at h5",
         "norm_num at h5",
         "linarith",),
        _U_9_5_PARALLEL_AUXILIARY_SCALE,
        'a parallel to BC cuts a triangle similar to ABC with the scale AD/AB (question words: DE ∥ BC, AD/AB = p/q, DE, BC); refs: p, q, DE')

_figure('parallel_cut_side', 'qq',
        "(A B C D E : EuclideanSpace ℝ (Fin 2)) (h1 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A]) (h2 : ∃ x : ℝ, E -ᵥ D = x • (C -ᵥ B)) (h3 : ∃ y : ℝ, E -ᵥ A = y • (C -ᵥ A)) (h4 : D -ᵥ A = (#1 : ℝ) • (B -ᵥ A)) (h5 : dist D E = #2) : dist B C = ?1",
        ("obtain ⟨x, h6⟩ := h2",
         "obtain ⟨y, h7⟩ := h3",
         "have h8 : (x - #1) • (B -ᵥ A) + (y - x) • (C -ᵥ A) = 0 := by",
         "  rw [← vsub_sub_vsub_cancel_right E D A, ← vsub_sub_vsub_cancel_right C B A, h7, h4] at h6",
         "  linear_combination (norm := module) h6",
         "have h9 := (LinearIndependent.pair_iff.1 h1 _ _ h8).1",
         "rw [dist_comm D E, dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), h6, norm_smul, ← dist_eq_norm_vsub, show x = #1 by linarith, dist_comm C B] at h5",
         "norm_num at h5",
         "linarith",),
        _U_9_5_PARALLEL_AUXILIARY_SCALE,
        'the same with an integer scale (question words: DE ∥ BC, AD/AB = k); refs: k, DE')

_figure('similar_side_frac', 'qqq',
        "(A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = #1 / #2 * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist E F = #3) : dist B C = ?1",
        _P_SIMILAR_SIDE,
        _U_9_5_SIDE_SCALE,
        'similar triangles scale every side by the ratio (question words: ABC ∼ DEF, scale p/q, EF, BC); refs: p, q, EF')

_figure('similar_side', 'qq',
        "(A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = #1 * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist E F = #2) : dist B C = ?1",
        _P_SIMILAR_SIDE,
        _U_9_5_SIDE_SCALE,
        'the same with an integer scale (question words: scale k); refs: k, EF')

_figure('similarity_scale', 'ss',
        "(A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist B C = #1) (h3 : dist E F = #2) : x = ?1",
        ("have h4 := h1 1 2",
         "simp [h2, h3] at h4",
         "linarith",),
        _U_9_5_SOLVE_SCALE_FROM_SIDES,
        'the scale of a similarity is a ratio of corresponding sides (question words: similar, corresponding sides, scale factor); refs: BC, EF')

_figure('aa_similar_side_frac', 'qqq',
        "(A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ≠ E) (h3 : ∠ B A C = ∠ E D F) (h4 : ∠ A B C = ∠ D E F) (h5 : dist A B = #1 / #2 * dist D E) (h6 : dist E F = #3) : dist B C = ?1",
        ("have h7 := EuclideanGeometry.similar_of_angle_angle (by rwa [Set.insert_comm, Set.pair_comm]) (by rw [EuclideanGeometry.angle_comm C A B, h3, EuclideanGeometry.angle_comm E D F]) h4",
         "obtain ⟨x, -, h8⟩ := similar_iff_exists_pos_dist_eq.1 h7",
         "have h9 := h8 1 2",
         "have h10 := h8 2 0",
         "simp at h9 h10",
         "have h11 : x = #1 / #2 := mul_right_cancel₀ (dist_ne_zero.2 h2) (by linarith)",
         "rw [h10, h11, h6]",
         "norm_num",),
        _U_9_5_AA_SCALE,
        'two equal angles make the triangles similar (AA), then the scale carries a side (question words: ∠A = ∠D, ∠B = ∠E, scale p/q, EF, BC); refs: p, q, EF')

_figure('aa_similar_side', 'qq',
        "(A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ≠ E) (h3 : ∠ B A C = ∠ E D F) (h4 : ∠ A B C = ∠ D E F) (h5 : dist A B = #1 * dist D E) (h6 : dist E F = #2) : dist B C = ?1",
        ("have h7 := EuclideanGeometry.similar_of_angle_angle (by rwa [Set.insert_comm, Set.pair_comm]) (by rw [EuclideanGeometry.angle_comm C A B, h3, EuclideanGeometry.angle_comm E D F]) h4",
         "obtain ⟨x, -, h8⟩ := similar_iff_exists_pos_dist_eq.1 h7",
         "have h9 := h8 1 2",
         "have h10 := h8 2 0",
         "simp at h9 h10",
         "have h11 : x = #1 := mul_right_cancel₀ (dist_ne_zero.2 h2) (by linarith)",
         "rw [h10, h11, h6]",
         "norm_num",),
        _U_9_5_AA_SCALE,
        'the same with an integer scale (question words: ∠A = ∠D, ∠B = ∠E, scale k); refs: k, EF')

_figure('similar_reference_side_frac', 'qqq',
        "(A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = #1 / #2 * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist B C = #3) : dist E F = ?1",
        _P_SIMILAR_SIDE,
        _U_9_5_RECOVER_REFERENCE_SIDE,
        'the reference side of a similarity is the image side divided by the scale (question words: ABC ∼ DEF, scale p/q, BC, EF); refs: p, q, BC')

_figure('similar_reference_side', 'qq',
        "(A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = #1 * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist B C = #2) : dist E F = ?1",
        _P_SIMILAR_SIDE,
        _U_9_5_RECOVER_REFERENCE_SIDE,
        'the same with an integer scale (question words: scale k); refs: k, BC')

_figure('midline_base', 's',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist (midpoint ℝ A B) (midpoint ℝ A C) = #1) : dist B C = ?1",
        ("rw [dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), midpoint_vsub_midpoint_same_left, norm_smul, ← dist_eq_norm_vsub] at h1",
         "norm_num at h1",
         "linarith",),
        _U_9_5_CONSTRUCT_MIDLINE_SIMILARITY,
        'the midline of a triangle is half the third side (question words: midline, DE, BC); refs: DE')

_figure('common_height_other_area_frac', 'qqq',
        "[Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-(#1 / #2) : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #3) : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = ?1",
        _P_COMMON_HEIGHT_OTHER_AREA,
        _U_9_6_FIND_OTHER_AREA,
        'triangles with a common height have areas in the ratio of their bases (question words: share the altitude, AB/BC = p/q, [ABD], [CBD]); refs: p, q, [ABD]')

_figure('common_height_other_area', 'qq',
        "[Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-#1 : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #2) : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = ?1",
        _P_COMMON_HEIGHT_OTHER_AREA,
        _U_9_6_FIND_OTHER_AREA,
        'the same with an integer base ratio (question words: AB/BC = k); refs: k, [ABD]')

_figure('common_height_area_frac', 'qqq',
        "[Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-(#1 / #2) : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #3) : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = ?1",
        _P_COMMON_HEIGHT_AREA,
        _U_9_6_COMMON_HEIGHT,
        'the same, the other area asked (question words: share the altitude, AB/BC = p/q, [CBD], [ABD]); refs: p, q, [CBD]')

_figure('common_height_area', 'qq',
        "[Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-#1 : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #2) : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = ?1",
        _P_COMMON_HEIGHT_AREA,
        _U_9_6_COMMON_HEIGHT,
        'the same with an integer base ratio (question words: AB/BC = k); refs: k, [CBD]')

_figure('common_base_area_frac', 'qqq',
        "[Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : C -ᵥ A = (#1 / #2 : ℝ) • (D -ᵥ A) + x • (B -ᵥ A)) (h2 : |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = #3) : |o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = ?1",
        _P_COMMON_BASE_AREA,
        _U_9_6_COMMON_BASE_HEIGHT_RATIO,
        'triangles on a common base have areas in the ratio of their heights (question words: share a base, heights ratio p/q, the second area); refs: p, q, the area')

_figure('common_base_area', 'qq',
        "[Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : C -ᵥ A = (#1 : ℝ) • (D -ᵥ A) + x • (B -ᵥ A)) (h2 : |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = #2) : |o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = ?1",
        _P_COMMON_BASE_AREA,
        _U_9_6_COMMON_BASE_HEIGHT_RATIO,
        'the same with an integer height ratio (question words: heights ratio k); refs: k, the area')

_figure('common_height_base_frac', 'qqq',
        "[Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : o.areaForm (C -ᵥ B) (D -ᵥ B) ≠ 0) (h2 : A -ᵥ B = x • (C -ᵥ B)) (h3 : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #1 / #2 * (|o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2)) (h4 : dist B C = #3) : dist A B = ?1",
        ("rw [h2, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul] at h3",
         "have h5 : |x| = #1 / #2 := mul_right_cancel₀ (abs_ne_zero.2 h1) (by linarith)",
         "rw [dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), h2, norm_smul, ← dist_eq_norm_vsub, dist_comm C B, h4, Real.norm_eq_abs, h5]",
         "norm_num",),
        _U_9_6_RECOVER_BASE_RATIO,
        'with a common height, the base ratio is the area ratio (question words: share a height, areas in ratio p/q, the second base); refs: p, q, the base')

_figure('common_height_base', 'qq',
        "[Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : o.areaForm (C -ᵥ B) (D -ᵥ B) ≠ 0) (h2 : A -ᵥ B = x • (C -ᵥ B)) (h3 : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #1 * (|o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2)) (h4 : dist B C = #2) : dist A B = ?1",
        ("rw [h2, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul] at h3",
         "have h5 : |x| = #1 := mul_right_cancel₀ (abs_ne_zero.2 h1) (by linarith)",
         "rw [dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), h2, norm_smul, ← dist_eq_norm_vsub, dist_comm C B, h4, Real.norm_eq_abs, h5]",
         "norm_num",),
        _U_9_6_RECOVER_BASE_RATIO,
        'the same with an integer area ratio (question words: areas in ratio k); refs: k, the base')

_figure('equal_base_area', 's',
        "[Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-1 : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #1) : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = ?1",
        _P_COMMON_HEIGHT_AREA,
        _U_9_6_COMMON_HEIGHT,
        'equal bases and a common height give equal areas (question words: equal bases AB = BC, [CBD]); refs: [CBD]')

_figure('cevian_subarea', 'sss',
        "[Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-(#1 / #2) : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ A) (D -ᵥ A)| / 2 = #3) : |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = ?1",
        ("have h3 : B -ᵥ A = (#1 / {= #1 + #2} : ℝ) • (C -ᵥ A) := by",
         "  rw [← vsub_sub_vsub_cancel_right C B A, ← neg_vsub_eq_vsub_rev A B] at h1",
         "  rw [← neg_vsub_eq_vsub_rev A B]",
         "  linear_combination (norm := module) (-(#2 / {= #1 + #2}) : ℝ) • h1",
         "rw [h3, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul]",
         "generalize |o.areaForm (C -ᵥ A) (D -ᵥ A)| = x at h2 ⊢",
         "norm_num",
         "linarith",),
        _U_9_6_TOTAL_AREA_PARTITION,
        'a cevian splits the area in the ratio of the bases it cuts (question words: cevian, bases in ratio p:q, total area, first subarea); refs: p, q, the total area')

_figure('fortyfive_hypotenuse', 'sqqq',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = #3 * π / 180) (h2 : ∠ A C B = #4 * π / 180) (h3 : dist A C = #1) : dist A B = ?1",
        ("have h4 : ∠ A C B = π / 2 := by linarith",
         "have h5 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4",
         "rw [EuclideanGeometry.angle_comm C B A, h1, show (45 : ℝ) * π / 180 = π / 4 by ring, Real.sin_pi_div_four, h3] at h5",
         "have h6 := Real.mul_self_sqrt zero_le_two",
         "linear_combination √2 * h5 - dist A B / 2 * h6",),
        _U_9_7_FORTYFIVE,
        'a 45°-45°-90° triangle has hypotenuse √2 times the leg (question words: 45°-45°-90°, leg, hypotenuse); refs: the leg',
        fixed={2: "45", 3: "45", 4: "90"})

_figure('fortyfive_perimeter', 'sqqq',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = #3 * π / 180) (h2 : ∠ A C B = #4 * π / 180) (h3 : dist A C = #1) : dist A B + dist A C + dist B C = ?1",
        ("have h4 : ∠ A C B = π / 2 := by linarith",
         "have h5 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4",
         "have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4",
         "rw [EuclideanGeometry.angle_comm C B A, h1, show (45 : ℝ) * π / 180 = π / 4 by ring] at h5 h6",
         "rw [Real.sin_pi_div_four] at h5",
         "rw [Real.cos_pi_div_four] at h6",
         "have h7 := Real.mul_self_sqrt zero_le_two",
         "linear_combination (√2 + 1) * h5 - h6 - dist A B / 2 * h7 + (√2 + 2) * h3",),
        _U_9_7_FORTYFIVE_PERIMETER,
        'its perimeter is two legs and the hypotenuse (question words: 45°-45°-90°, leg, exact perimeter); refs: the leg',
        fixed={2: "45", 3: "45", 4: "90"})

_figure('fortyfive_leg', 'sqqq',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = #3 * π / 180) (h2 : ∠ A C B = #4 * π / 180) (h3 : dist A B = #1 * √2) : dist A C = ?1",
        ("have h4 : ∠ A C B = π / 2 := by linarith",
         "have h5 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4",
         "rw [EuclideanGeometry.angle_comm C B A, h1, show (45 : ℝ) * π / 180 = π / 4 by ring, Real.sin_pi_div_four, h3] at h5",
         "have h6 := Real.mul_self_sqrt zero_le_two",
         "nlinarith",),
        _U_9_7_FORTYFIVE_LEG_FROM_HYPOTENUSE,
        'its leg is the hypotenuse over √2 (question words: 45°-45°-90°, hypotenuse k√2, a leg, its scale); refs: k',
        fixed={2: "45", 3: "45", 4: "90"})

_figure('fortyfive_sides', 'sqqq',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = #3 * π / 180) (h2 : ∠ A C B = #4 * π / 180) (h3 : dist A C = #1) : dist A C = ?1 ∧ dist B C = ?2 ∧ dist A B = ?3",
        ("have h4 : ∠ A C B = π / 2 := by linarith",
         "have h5 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4",
         "have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4",
         "rw [EuclideanGeometry.angle_comm C B A, h1, show (45 : ℝ) * π / 180 = π / 4 by ring] at h5 h6",
         "rw [Real.sin_pi_div_four] at h5",
         "rw [Real.cos_pi_div_four] at h6",
         "have h7 := Real.mul_self_sqrt zero_le_two",
         "refine ⟨h3, ?_, ?_⟩",
         "· linear_combination h5 - h6 + h3",
         "· linear_combination √2 * h5 - dist A B / 2 * h7 + √2 * h3",),
        _U_9_7_SCALE_RATIO_TABLE,
        'its sides are the scale times 1, 1, √2 (question words: scale the 45°-45°-90° ratio by, side table); refs: the scale',
        fixed={2: "45", 3: "45", 4: "90"})

_figure('thirty_sixty_hypotenuse', 'sqqq',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = #3 * π / 180) (h2 : ∠ A C B = #4 * π / 180) (h3 : dist B C = #1) : dist A B = ?1",
        _P_THIRTY_SIXTY_HYPOTENUSE,
        _U_9_7_THIRTY_SIXTY,
        'a 30°-60°-90° triangle has hypotenuse twice the short leg (question words: 30°-60°-90°, short leg, hypotenuse); refs: the short leg',
        fixed={2: "30", 3: "60", 4: "90"})

_figure('thirty_sixty_short_from_hypotenuse', 'sqqq',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = #3 * π / 180) (h2 : ∠ A C B = #4 * π / 180) (h3 : dist A B = #1) : dist B C = ?1",
        _P_THIRTY_SIXTY_HYPOTENUSE,
        _U_9_7_THIRTY_SIXTY_SHORT_FROM_HYPOTENUSE,
        'its short leg is half the hypotenuse (question words: 30°-60°-90°, hypotenuse, short leg); refs: the hypotenuse',
        fixed={2: "30", 3: "60", 4: "90"})

_figure('thirty_sixty_long_leg', 'sqqq',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = #3 * π / 180) (h2 : ∠ A C B = #4 * π / 180) (h3 : dist B C = #1) : dist A C = ?1",
        ("have h4 : ∠ A C B = π / 2 := by linarith",
         "have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4",
         "have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4",
         "rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring] at h5 h6",
         "rw [Real.cos_pi_div_three, h3] at h5",
         "rw [Real.sin_pi_div_three] at h6",
         "linear_combination -h6 + √3 * h5",),
        _U_9_7_THIRTY_SIXTY_LONG_FROM_SHORT,
        'its long leg is √3 times the short leg (question words: 30°-60°-90°, short leg, long leg); refs: the short leg',
        fixed={2: "30", 3: "60", 4: "90"})

_figure('thirty_sixty_short_from_long', 'sqqq',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = #3 * π / 180) (h2 : ∠ A C B = #4 * π / 180) (h3 : dist A C = #1 * √3) : dist B C = ?1",
        ("have h4 : ∠ A C B = π / 2 := by linarith",
         "have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4",
         "have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4",
         "rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring] at h5 h6",
         "rw [Real.cos_pi_div_three] at h5",
         "rw [Real.sin_pi_div_three, h3] at h6",
         "have h7 : (0 : ℝ) < √3 := by positivity",
         "nlinarith",),
        _U_9_7_THIRTY_SIXTY_SHORT_FROM_LONG,
        'its short leg is the long leg over √3 (question words: 30°-60°-90°, long leg k√3, short leg); refs: k',
        fixed={2: "30", 3: "60", 4: "90"})

_figure('equilateral_altitude', 's',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = #1) (h2 : dist A C = #1) (h3 : dist B C = #1) (h4 : Sbtw ℝ B D C) (h5 : ∠ A D B = π / 2) : dist A D = ?1",
        ("have h6 : ∠ A D C = π / 2 := by",
         "  linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h4.angle₁₂₃_eq_pi]",
         "have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D B).2 h5",
         "have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h6",
         "have h9 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h4.angle₁₂₃_eq_pi",
         "have h10 : dist B D = {= #1 / 2} := by nlinarith",
         "have h11 := Real.mul_self_sqrt zero_le_three",
         "nlinarith [dist_nonneg (x := A) (y := D), Real.sqrt_nonneg 3]",),
        _U_9_7_CONSTRUCT_EQUILATERAL_ALTITUDE,
        'the altitude of an equilateral triangle bisects the base, then Pythagoras (question words: equilateral, side, altitude); refs: the side')

_figure('thirty_sixty_sides', 'qqqq',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = #3 * π / 180) (h2 : ∠ A C B = #4 * π / 180) (h3 : dist B C = #1) : dist B C = ?1 ∧ dist A C = ?2 ∧ dist A B = ?3",
        ("have h4 : ∠ A C B = π / 2 := by linarith",
         "have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4",
         "have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4",
         "rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring] at h5 h6",
         "rw [Real.cos_pi_div_three, h3] at h5",
         "rw [Real.sin_pi_div_three] at h6",
         "exact ⟨h3, by linear_combination -h6 + √3 * h5, by linarith⟩",),
        _U_9_13_SHORT_LEG_SIDES,
        'the sides of a 30°-60°-90° triangle are the short leg times 1, √3, 2 (question words: 30°-60°-90°, short leg, side lengths); refs: the short leg',
        fixed={2: "30", 3: "60", 4: "90"})

_figure('tangent_length', 'ss',
        "(s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T : EuclideanSpace ℝ (Fin 2)) (h1 : s.radius = #1) (h2 : dist P s.center = #2) (h3 : s.IsTangentAt T line[ℝ, P, T]) : dist P T = ?1",
        ("have h4 := h3.power_eq_dist_sq",
         "rw [EuclideanGeometry.Sphere.power, h1, h2] at h4",
         "nlinarith [dist_nonneg (x := P) (y := T)]",),
        _U_10_14_TANGENT_LENGTH_FROM_POINT,
        'a tangent is perpendicular to the radius at the point of contact, then Pythagoras (question words: tangent, radius, OP, PT); refs: the radius, OP')

_figure('chord_from_center_distance', 'ss',
        "(O A B : EuclideanSpace ℝ (Fin 2)) (h1 : dist O A = #1) (h2 : dist O B = #1) (h3 : dist O (midpoint ℝ A B) = #2) : dist A B = ?1",
        ("have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq O A B",
         "rw [h1, h2, h3] at h4",
         "nlinarith [dist_nonneg (x := A) (y := B)]",),
        _U_10_15_CHORD_FROM_CENTER_DISTANCE,
        'the perpendicular from the centre bisects a chord, then Pythagoras (question words: chord, radius, OM, AB); refs: the radius, OM')

_figure('thales_third_side', 'ss',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = #1) (h2 : dist C (midpoint ℝ A B) = dist A B / 2) (h3 : dist C A = #2) : dist C B = ?1",
        ("have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq C A B",
         "rw [h2, h1, h3] at h4",
         "nlinarith [dist_nonneg (x := C) (y := B)]",),
        _U_10_16_THALES_THIRD_SIDE,
        'an angle in a semicircle is right (Thales), then Pythagoras (question words: diameter AB, C on the circle, CA, CB); refs: AB, CA')

_figure('incircle_tangent_length', 'sss',
        "(s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : Wbtw ℝ B D C) (h2 : Wbtw ℝ C E A) (h3 : Wbtw ℝ A F B) (h4 : s.IsTangentAt D line[ℝ, B, C]) (h5 : s.IsTangentAt E line[ℝ, C, A]) (h6 : s.IsTangentAt F line[ℝ, A, B]) (h7 : dist B C = #1) (h8 : dist C A = #2) (h9 : dist A B = #3) : dist A F = ?1",
        ("have h10 := h5.dist_eq_of_mem_of_mem h6 (right_mem_affineSpan_pair ℝ C A) (left_mem_affineSpan_pair ℝ A B)",
         "have h11 := h4.dist_eq_of_mem_of_mem h6 (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ A B)",
         "have h12 := h4.dist_eq_of_mem_of_mem h5 (right_mem_affineSpan_pair ℝ B C) (left_mem_affineSpan_pair ℝ C A)",
         "linarith [h1.dist_add_dist, h2.dist_add_dist, h3.dist_add_dist, dist_comm D C, dist_comm E A, dist_comm F B]",),
        _U_10_17_INCIRCLE_VERTEX_TANGENT,
        'the two tangents from a vertex to the incircle are equal, so AF = s − a (question words: incircle touches, BC, CA, AB, AF); refs: BC, CA, AB')

_figure('intersecting_chords', 'sss',
        "(A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : ∠ A P B = π) (h3 : ∠ C P D = π) (h4 : dist A P = #1) (h5 : dist B P = #2) (h6 : dist C P = #3) : dist D P = ?1",
        ("have h7 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3",
         "rw [h4, h5, h6] at h7",
         "linarith",),
        _U_10_19_CHORD_SEGMENT_PRODUCT,
        'the products of the segments of two intersecting chords are equal (question words: chords meet at P, PA, PB, PC, PD); refs: PA, PB, PC')

_figure('circumcentre', 'ssssss',
        ": dist !₂[?1, ?2] !₂[(#1 : ℝ), #2] = dist (!₂[?1, ?2] : EuclideanSpace ℝ (Fin 2)) !₂[#3, #4] ∧ dist !₂[?1, ?2] !₂[(#3 : ℝ), #4] = dist (!₂[?1, ?2] : EuclideanSpace ℝ (Fin 2)) !₂[#5, #6]",
        ("norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",),
        _U_11_20_CIRCUMCENTRE_POINT,
        'the circumcentre is equidistant from the three vertices (question words: circle through A, B, C, its centre); refs: the six coordinates')

_figure('circumradius', 'ssssss',
        ": ∃ O : EuclideanSpace ℝ (Fin 2), dist O !₂[#1, #2] = ?1 ∧ dist O !₂[#3, #4] = ?1 ∧ dist O !₂[#5, #6] = ?1",
        ("refine ⟨!₂[{= ((#3 ** 2 + #4 ** 2 - #1 ** 2 - #2 ** 2) * (2 * (#6 - #4)) - (2 * (#4 - #2)) * (#5 ** 2 + #6 ** 2 - #3 ** 2 - #4 ** 2)) / ((2 * (#3 - #1)) * (2 * (#6 - #4)) - (2 * (#4 - #2)) * (2 * (#5 - #3)))}, {= ((2 * (#3 - #1)) * (#5 ** 2 + #6 ** 2 - #3 ** 2 - #4 ** 2) - (#3 ** 2 + #4 ** 2 - #1 ** 2 - #2 ** 2) * (2 * (#5 - #3))) / ((2 * (#3 - #1)) * (2 * (#6 - #4)) - (2 * (#4 - #2)) * (2 * (#5 - #3)))}], ?_, ?_, ?_⟩ <;> rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by positivity)] <;> norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs, mul_mul_mul_comm]",),
        _U_11_20_CIRCUMRADIUS,
        'the circumradius is the common distance from the centre to the vertices (question words: circle through A, B, C, its radius); refs: the six coordinates')

_figure('bisector_axis_point', 'ssss',
        ": !₂[?1, 0] ∈ AffineSubspace.perpBisector (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) !₂[#3, #4]",
        ("rw [AffineSubspace.mem_perpBisector_iff_dist_eq]",
         "norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",),
        _U_11_21_BISECTOR_AXIS_POINT,
        'a point of the perpendicular bisector of AB is equidistant from A and B (question words: on the x-axis, equidistant, perpendicular bisector, PA = PB); refs: the coordinates of A, B')

_figure('reflect_point_in_line', 'ssssss',
        ": !₂[#3, #4] ∈ AffineSubspace.perpBisector (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) !₂[?1, ?2] ∧ !₂[#5, #6] ∈ AffineSubspace.perpBisector (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) !₂[?1, ?2] ∧ (!₂[?1, ?2] : EuclideanSpace ℝ (Fin 2)) ≠ !₂[#1, #2]",
        ("simp only [AffineSubspace.mem_perpBisector_iff_dist_eq]",
         "refine ⟨by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs], by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs], by norm_num⟩",),
        _U_11_22_REFLECT_POINT_IN_LINE,
        'the reflection of P in line AB has A and B on the perpendicular bisector of P and its image (question words: mirror image, reflect, the line AB); refs: P, then A and B')

_figure('parallelogram_other_diagonal', 'sss',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B -ᵥ A = C -ᵥ D) (h2 : dist A B = #1) (h3 : dist B C = #2) (h4 : dist A C = #3) : dist B D = ?1",
        ("rw [vsub_eq_sub, vsub_eq_sub] at h1",
         "have h5 := parallelogram_law_with_norm ℝ (C - B) (B - A)",
         "rw [sub_add_sub_cancel, show C - B - (B - A) = -(B - D) by rw [h1]; abel, norm_neg, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, dist_comm C B, dist_comm B A, dist_comm C A, h2, h3, h4] at h5",
         "nlinarith [dist_nonneg (x := B) (y := D), Real.sq_sqrt (show (0 : ℝ) ≤ {= (2 * (#1 ** 2 + #2 ** 2) - #3 ** 2) // max(k * k for k in range(1, isqrt((2 * (#1 ** 2 + #2 ** 2) - #3 ** 2)) + 1) if (2 * (#1 ** 2 + #2 ** 2) - #3 ** 2) % (k * k) == 0)} by norm_num), Real.sqrt_nonneg {= (2 * (#1 ** 2 + #2 ** 2) - #3 ** 2) // max(k * k for k in range(1, isqrt((2 * (#1 ** 2 + #2 ** 2) - #3 ** 2)) + 1) if (2 * (#1 ** 2 + #2 ** 2) - #3 ** 2) % (k * k) == 0)}]",),
        _U_11_23_PARALLELOGRAM_OTHER_DIAGONAL,
        'the parallelogram law: the squares of the diagonals sum to twice the squares of the sides (question words: parallelogram, AB, BC, AC, the other diagonal BD); refs: AB, BC, AC')

_figure('rhombus_side', 'ss',
        "(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B -ᵥ A = C -ᵥ D) (h2 : dist A B = dist B C) (h3 : dist A C = #1) (h4 : dist B D = #2) : dist A B = ?1",
        ("rw [vsub_eq_sub, vsub_eq_sub] at h1",
         "have h5 := parallelogram_law_with_norm ℝ (C - B) (B - A)",
         "rw [sub_add_sub_cancel, show C - B - (B - A) = -(B - D) by rw [h1]; abel, norm_neg, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, dist_comm C B, dist_comm B A, dist_comm C A, ← h2, h3, h4] at h5",
         "nlinarith [dist_nonneg (x := A) (y := B), Real.sq_sqrt (show (0 : ℝ) ≤ {= ((#1 ** 2 + #2 ** 2) / 4) / max(k * k for k in range(1, isqrt(((#1 ** 2 + #2 ** 2) / 4)) + 1) if ((#1 ** 2 + #2 ** 2) / 4) % (k * k) == 0)} by norm_num), Real.sqrt_nonneg {= ((#1 ** 2 + #2 ** 2) / 4) / max(k * k for k in range(1, isqrt(((#1 ** 2 + #2 ** 2) / 4)) + 1) if ((#1 ** 2 + #2 ** 2) / 4) % (k * k) == 0)}]",),
        _U_11_23_RHOMBUS_SIDE,
        'the diagonals of a rhombus bisect each other at right angles, then Pythagoras (question words: rhombus, AC, BD, side AB); refs: AC, BD')

_figure('shortest_path_via_axis', 'ssss',
        ": IsLeast {v : ℝ | ∃ x : ℝ, v = dist (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) !₂[x, 0] + dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#3, #4]} ?1",
        ("refine ⟨⟨{= #1 + (#3 - #1) * #2 / (#2 + #4)}, ?_⟩, ?_⟩",
         "· have h1 : √{(= ((#3 - #1) * #2 / (#2 + #4)) ** 2 + #2 ** 2)} = {= ?1 * #2 / (#2 + #4)} := by rw [Real.sqrt_eq_iff_mul_self_eq_of_pos] <;> norm_num",
         "  have h2 : √{(= ((#3 - #1) * #4 / (#2 + #4)) ** 2 + #4 ** 2)} = {= ?1 * #4 / (#2 + #4)} := by rw [Real.sqrt_eq_iff_mul_self_eq_of_pos] <;> norm_num",
         "  norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, h1, h2]",
         "· rintro v ⟨x, rfl⟩",
         "  have h1 : dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#3, #4] = dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#3, {= -#4}] := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
         "  have h2 : dist (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) !₂[#3, {= -#4}] = ?1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
         "  linarith [dist_triangle (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) !₂[x, 0] !₂[#3, {= -#4}]]",),
        _U_11_24_SHORTEST_PATH_VIA_AXIS,
        'reflect one end in the x-axis: the shortest broken path is the straight distance (question words: path to the x-axis, minimum of PX + XQ); refs: the coordinates of P, Q')

_figure('sixty_degree_opposite_side', 'ssq',
        "(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = #3 * π / 180) (h2 : dist A B = #1) (h3 : dist A C = #2) : dist B C = ?1",
        ("have h4 := EuclideanGeometry.law_cos B A C",
         "rw [h1, show 60 * π / 180 = π / 3 by ring, Real.cos_pi_div_three, dist_comm B A, dist_comm C A, h2, h3] at h4",
         "nlinarith [dist_nonneg (x := B) (y := C)]",),
        _U_9_17_SIXTY_DEGREE_OPPOSITE_SIDE,
        'the law of cosines with the 60° angle (question words: sides AB, AC, ∠BAC = 60°, BC); refs: AB, AC',
        fixed={3: "60"})


# ---------------------------------------------------------------- verdict figures of bands 9-11
#
# A verdict lane decides one proposition about the figure the question states:
# the record proves it or its negation (`¬ P`, or the Mathlib spelling `≠` /
# `∉`, `lean.negate`). A verdict figure is that proposition (binders and goal,
# in the notation of the value figures), the proof of each outcome, and the
# witness lines of `w` (STYLE §5.3) when the statement has hypotheses that
# could be vacuous. The two outcomes are a negation pair, so neither needs a
# refutation beside `t` (`lane_spec.negation_pair`, T-405 L-2: the template
# lanes' `refute:` lines of 10.18 and 11.21 were unused). The statements,
# proofs and witnesses are the template lanes', except the F-3 split of the
# 9.4 refutation and the F-7 vector elements of 10.18 and 11.21.
#
# Registration needs the verdict routing of `ops/lean.py` (`LEAN_OP_KINDS`
# with "verdict", `compile_lean_lane` reading the outcome from the guess;
# ignored/spec03/w-la/needs/, W-LA T-607). Until it lands `_lean_op` refuses
# the kind, so the verdict ops are registered only when the kind exists and
# the verdict lanes stay template lanes (their reason is in the family files).

def _prop(goal: str, style: str) -> Term:
    """The decided proposition as a `Term` that `lean.verdict` negates: an
    `∃` binds loosest (`¬ ∃ …`), a relation gives `≠` / `∉` under style
    `rel` and `¬ a = b` under `not`, an application is atomic."""
    if goal.startswith("∃ "):
        return Term(goal, BINDER)
    for op in (" = ", " ∈ "):
        if goal.count(op) == 1:
            left, _, right = goal.partition(op)
            return Term(goal, REL, False, (left, op.strip(), right))
    if style == "rel":
        raise ValueError(f"style `rel` needs one top-level = or ∈: {goal!r}")
    return Term(goal)


@dataclass(frozen=True)
class Verdict:
    """A verdict figure: `spec` as a figure's, the holding proposition's
    signature (binder groups and goal), the negation `style`, the labels of
    the two outcomes with their proof lines, and the witness lines of `w`."""

    spec: str
    signature: str
    style: str
    holds: str
    fails: str
    proofs: tuple  # (holds proof lines, fails proof lines)
    witness: tuple | None
    fixed: tuple = ()

    def build(self, args: list, outcome: str, value) -> LeanBuilt:
        if value:
            raise LeanOpError("op_typing", f"a verdict figure has no holes; the lane gives {len(value)}")
        slots = _slots(self.spec, args, self.fixed)
        groups, goal = _split_signature(self.signature)
        binders = _binders(tuple(LS.fill_proof(g, slots, []) for g in groups))
        prop = _prop(LS.fill_proof(goal, slots, []), self.style)
        st = {self.holds: verdict(prop, True, binders, self.style), self.fails: verdict(prop, False, binders, self.style)}
        if outcome not in st:
            raise LeanOpError("verdict_outcome", f"the figure decides {self.holds!r} or {self.fails!r}, not {outcome!r}")
        proof = self.proofs[0] if outcome == self.holds else self.proofs[1]
        witness = None if self.witness is None else tuple(LS.fill_proof(ln, slots, []) for ln in self.witness)
        return LeanBuilt(st[outcome], tuple(LS.fill_proof(ln, slots, []) for ln in proof),
                         others=tuple((k, s) for k, s in st.items() if k != outcome), witness=witness)


VERDICTS: dict = {}


def _verdict(name: str, spec: str, signature: str, style: str, holds: str, fails: str, holds_proof: tuple,
             fails_proof: tuple, witness: tuple | None, why: str, fixed: dict | None = None) -> None:
    """Define the verdict figure `name` (a lane-typed verdict op over one
    question number per letter of `spec`, no holes) and register it when
    `ops/lean.py` routes verdict ops."""
    if set(spec) - set(_SPEC) or style not in ("not", "rel"):
        raise ValueError(f"{name}: spec {spec!r}, style {style!r}")
    text = "\n".join((signature, *holds_proof, *fails_proof, *(witness or ())))
    used = {int(k) for k in re.findall(r"#\(?(\d+)", text)}
    if used != set(range(1, len(spec) + 1)):
        raise ValueError(f"{name}: the figure uses numbers {sorted(used)} but takes {len(spec)}")
    _prop(_split_signature(signature)[1], style)
    VERDICTS[name] = Verdict(spec, signature, style, holds, fails, (tuple(holds_proof), tuple(fails_proof)),
                             None if witness is None else tuple(witness), tuple(sorted((fixed or {}).items())))
    if "verdict" in LEAN_OP_KINDS:
        _lean_op(name, ("n",) * len(spec), LANE_TYPED, "", why, kind="verdict")(VERDICTS[name].build)


_verdict('triangle_angles_verdict', 'qqq',  # 9.1 validate_triangle_sum
         ': ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = #1 * π / 180 ∧ ∠ A B C = #2 * π / 180 ∧ ∠ A C B = #3 * π / 180',
         'not', 'valid triangle angles', 'reject triangle claim',
         (
          'have h1 : ∀ a s : ℝ, 0 < s → InnerProductGeometry.angle !₂[1, 0] (s • !₂[Real.cos a, Real.sin a]) = Real.arccos (Real.cos a) := by',
          '  intro a s h2',
          '  rw [InnerProductGeometry.angle_smul_right_of_pos _ _ h2, InnerProductGeometry.angle]',
          '  simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]',
          'have h2 : ∀ x y : ℝ, 0 < x → 0 < y → x + y < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = x ∧ ∠ A B C = y := by',
          '  intro x y h3 h4 h5',
          '  have h6 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5',
          '  have h7 : (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] - !₂[1, 0] = (Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by',
          '    ext i; fin_cases i <;> simp <;> field_simp; rw [Real.sin_add]; ring',
          '  refine ⟨0, !₂[1, 0], (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], Ne.symm (by simp), ?_, ?_⟩',
          '  · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)) h6), Real.arccos_cos h3.le (by linarith)]',
          '  · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, h7, zero_sub, InnerProductGeometry.angle_neg_left, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)) h6), Real.arccos_cos (by linarith) (by linarith), sub_sub_cancel]',
          'obtain ⟨A, B, C, h3, h4, h5⟩ := h2 (#1 * π / 180) (#2 * π / 180) (by positivity) (by positivity) (by linarith [Real.pi_pos])',
          'exact ⟨A, B, C, h3, h4, h5, by linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h3.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩',),
         (
          'rintro ⟨A, B, C, h1, h2, h3, h4⟩',
          'linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C, Real.pi_pos]',),
         None,
         "three angles are a triangle's exactly when they sum to π: `valid` constructs the triangle (law of sines), `reject` sums them (question words: can a triangle have ∠A, ∠B, ∠C; is the claim valid); refs: ∠A, ∠B, ∠C; the angles are degrees, `d * π / 180`")

_verdict('corresponding_parallel_verdict', 'qq',  # 9.2 converse_parallel_check
         '(A B C D F : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B C F) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = #1 * π / 180) (h4 : ∠ D C F = #2 * π / 180) : line[ℝ, A, B].Parallel line[ℝ, C, D]',
         'not', 'parallel', 'not parallel',
         (
          'have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩',
          'have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩',
          'have h7 : A ≠ B := fun h8 => h2.left_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B C)',
          'have h8 : D ≠ C := fun h9 => h2.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B C)',
          'have h9 : ∡ D C B = ∡ D C F + π := h1.oangle_eq_add_pi_right h8',
          'have h10 : ∡ A B C = ∡ D C F := by',
          '  refine EuclideanGeometry.oangle_eq_of_angle_eq_of_sign_eq (by rw [h3, h4]) ?_',
          '  have h11 := h2.oangle_sign_eq (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C)',
          '  rw [EuclideanGeometry.oangle_rotate_sign C A B, ← EuclideanGeometry.oangle_swap₁₃_sign B A C, ← h11, ← EuclideanGeometry.oangle_rotate_sign B D C, h9, Real.Angle.sign_add_pi, neg_neg]',
          'unfold EuclideanGeometry.oangle at h9 h10',
          'rw [← neg_vsub_eq_vsub_rev C B, Orientation.oangle_neg_right _ (vsub_ne_zero.2 h8) (vsub_ne_zero.2 h1.left_ne.symm), add_left_inj, ← h10] at h9',
          'have h11 := positiveOrientation.oangle_add (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h1.left_ne.symm) (vsub_ne_zero.2 h8)',
          'rw [Orientation.oangle_rev _ (D -ᵥ C) (C -ᵥ B), h9, add_neg_cancel, eq_comm, Orientation.oangle_eq_zero_iff_sameRay] at h11',
          'obtain ⟨x, h12, h13⟩ := h11.exists_pos_left (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h8)',
          'rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D C, ← h13, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]',),
         (
          'intro h5',
          'rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair] at h5',
          'obtain ⟨r, h6⟩ := Submodule.mem_span_singleton.1 (h5 ▸ Submodule.mem_span_singleton_self (C -ᵥ D))',
          'have h7 : D -ᵥ C = (-r) • (A -ᵥ B) := by rw [neg_smul, h6, neg_vsub_eq_vsub_rev]',
          'rcases lt_trichotomy (-r) 0 with h8 | h8 | h8',
          '· have h9 := AffineSubspace.sOppSide_smul_vsub_vadd_left h2.left_notMem (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C) h8',
          '  rw [← h7, vsub_vadd] at h9',
          '  exact h2.not_sOppSide h9.symm',
          '· rw [h8, zero_smul, vsub_eq_zero_iff_eq] at h7',
          '  exact h2.right_notMem (h7 ▸ right_mem_affineSpan_pair ℝ B C)',
          '· have h9 : ∠ D C B = π - ∠ A B C := by',
          '    unfold EuclideanGeometry.angle',
          '    rw [h7, InnerProductGeometry.angle_smul_left_of_pos _ _ h8, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]',
          '  linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h1.angle₁₂₃_eq_pi, Real.pi_pos]',),
         (
          'have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by',
          '  intro x y r s h2 h3',
          '  rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]',
          '  simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]',
          '  ring_nf',
          'have h2 : ∀ a b : ℝ, 0 < a → a < π → 0 < b → b < π → ∃ A B C D F : EuclideanSpace ℝ (Fin 2), Sbtw ℝ B C F ∧ line[ℝ, B, C].SSameSide A D ∧ ∠ A B C = a ∧ ∠ D C F = b ∧ ∠ B C D = π - b := by',
          '  intro a b h3 h4 h5 h6',
          '  have h7 := Real.sin_pos_of_pos_of_lt_pi h3 h4',
          '  have h8 := Real.sin_pos_of_pos_of_lt_pi h5 h6',
          '  set B : EuclideanSpace ℝ (Fin 2) := 0',
          '  set C : EuclideanSpace ℝ (Fin 2) := (1 : ℝ) • !₂[Real.cos 0, Real.sin 0]',
          '  set A : EuclideanSpace ℝ (Fin 2) := (1 : ℝ) • !₂[Real.cos a, Real.sin a]',
          '  set D : EuclideanSpace ℝ (Fin 2) := C + (1 : ℝ) • !₂[Real.cos b, Real.sin b]',
          '  set F : EuclideanSpace ℝ (Fin 2) := (2 : ℝ) • !₂[Real.cos 0, Real.sin 0]',
          '  have h9 : C = AffineMap.lineMap B F (1 / 2 : ℝ) := by',
          '    ext i; fin_cases i <;> simp [C, B, F, AffineMap.lineMap_apply]',
          '  have h10 : ∀ r : ℝ, AffineMap.lineMap B C r ∈ line[ℝ, B, C] := fun r => AffineMap.lineMap_mem_affineSpan_pair r B C',
          '  have h11 : A ∉ line[ℝ, B, C] := by',
          '    intro h12',
          '    have h13 := AffineSubspace.vsub_mem_direction h12 (left_mem_affineSpan_pair ℝ B C)',
          '    rw [direction_affineSpan, mem_vectorSpan_pair_rev] at h13',
          '    obtain ⟨r, h14⟩ := h13',
          '    have h15 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) h14',
          '    simp [A, B, C] at h15',
          '    linarith',
          '  have h12 : D = (Real.sin b / Real.sin a) • (A -ᵥ AffineMap.lineMap B C (Real.cos a)) +ᵥ AffineMap.lineMap B C (1 + Real.cos b) := by',
          '    ext i; fin_cases i',
          '    · simp [A, B, C, D, AffineMap.lineMap_apply]',
          '    · simp [A, B, C, D, AffineMap.lineMap_apply]; field_simp',
          '  refine ⟨A, B, C, D, F, ?_, ?_, ?_, ?_, ?_⟩',
          '  · rw [h9]',
          '    refine sbtw_lineMap_iff.2 ⟨fun h13 => ?_, by norm_num⟩',
          '    have h14 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h13',
          '    simp [B, F] at h14',
          '  · rw [h12]',
          '    exact (AffineSubspace.sSameSide_smul_vsub_vadd_left h11 (h10 _) (h10 _) (by positivity)).symm',
          '  · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ one_pos one_pos, sub_zero, Real.arccos_cos h3.le h4.le]',
          '  · have h13 : F -ᵥ C = (1 : ℝ) • !₂[Real.cos 0, Real.sin 0] := by',
          '      ext i; fin_cases i <;> simp [F, C]; norm_num',
          '    rw [EuclideanGeometry.angle, h13, show D -ᵥ C = (1 : ℝ) • !₂[Real.cos b, Real.sin b] by simp [D], h1 _ _ _ _ one_pos one_pos, sub_zero, Real.arccos_cos h5.le h6.le]',
          '  · have h13 : B -ᵥ C = (1 : ℝ) • !₂[Real.cos π, Real.sin π] := by',
          '      ext i; fin_cases i <;> simp [B, C]',
          '    rw [EuclideanGeometry.angle, h13, show D -ᵥ C = (1 : ℝ) • !₂[Real.cos b, Real.sin b] by simp [D], h1 _ _ _ _ one_pos one_pos, Real.arccos_cos (by linarith) (by linarith)]',
          'obtain ⟨A, B, C, D, F, h3, h4, h5, h6, -⟩ := h2 (#1 * π / 180) (#2 * π / 180) (by positivity) (by linarith [Real.pi_pos]) (by positivity) (by linarith [Real.pi_pos])',
          'exact ⟨A, B, C, D, F, h3, h4, h5, h6⟩',),
         'lines cut by a transversal are parallel exactly when the corresponding angles are equal (question words: transversal BC, F beyond C, ∠ABC, ∠DCF, decide whether l ∥ m); refs: ∠ABC, ∠DCF; the angles are degrees, `d * π / 180`')

_verdict('same_side_parallel_verdict', 'ss',  # 9.2 same_side_converse
         '(A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : line[ℝ, B, C].SSameSide A D) (h2 : ∠ A B C = #1 * π / 180) (h3 : ∠ B C D = #2 * π / 180) : line[ℝ, A, B].Parallel line[ℝ, C, D]',
         'not', 'parallel', 'not parallel',
         (
          'rcases eq_or_ne B C with h4 | h4',
          '· subst h4',
          '  have h5 : A ≠ B := fun h6 => h1.left_notMem (h6 ▸ left_mem_affineSpan_pair ℝ B B)',
          '  have h6 : D ≠ B := fun h7 => h1.right_notMem (h7 ▸ right_mem_affineSpan_pair ℝ B B)',
          '  obtain ⟨p, h7, h8⟩ := ((AffineSubspace.wSameSide_iff_exists_left (left_mem_affineSpan_pair ℝ B B)).1 h1.wSameSide).resolve_left h1.left_notMem',
          '  rw [Set.pair_eq_singleton, AffineSubspace.mem_affineSpan_singleton] at h7',
          '  subst h7',
          '  obtain ⟨x, h9, h10⟩ := h8.exists_pos_left (vsub_ne_zero.2 h5) (vsub_ne_zero.2 h6)',
          '  rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D p, ← h10, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]',
          'have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩',
          'have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩',
          'have h7 : A ≠ B := fun h8 => h1.left_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B C)',
          'have h8 : D ≠ C := fun h9 => h1.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B C)',
          'have h9 := h1.oangle_sign_eq (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C)',
          'rw [← EuclideanGeometry.oangle_rotate_sign B D C, ← EuclideanGeometry.oangle_rotate_sign B A C, ← EuclideanGeometry.oangle_rotate_sign A C B] at h9',
          'unfold EuclideanGeometry.oangle at h9',
          'unfold EuclideanGeometry.angle at h2 h3',
          'rw [← neg_vsub_eq_vsub_rev C B, Orientation.oangle_neg_right _ (vsub_ne_zero.2 h8) (vsub_ne_zero.2 h4.symm), Real.Angle.sign_add_pi, Orientation.oangle_rev _ (C -ᵥ B) (D -ᵥ C), Real.Angle.sign_neg, neg_neg] at h9',
          'rw [← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_left] at h3',
          'have h10 := positiveOrientation.oangle_eq_of_angle_eq_of_sign_eq (by rw [InnerProductGeometry.angle_comm] at h2; linarith) h9.symm',
          'have h11 := positiveOrientation.oangle_add (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h4.symm) (vsub_ne_zero.2 h8)',
          'rw [Orientation.oangle_rev _ (C -ᵥ B) (A -ᵥ B), h10, neg_add_cancel, eq_comm, Orientation.oangle_eq_zero_iff_sameRay] at h11',
          'obtain ⟨x, h12, h13⟩ := h11.exists_pos_left (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h8)',
          'rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D C, ← h13, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]',),
         (
          'intro h4',
          'rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair] at h4',
          'obtain ⟨r, h5⟩ := Submodule.mem_span_singleton.1 (h4 ▸ Submodule.mem_span_singleton_self (C -ᵥ D))',
          'have h6 : D -ᵥ C = (-r) • (A -ᵥ B) := by rw [neg_smul, h5, neg_vsub_eq_vsub_rev]',
          'rcases lt_trichotomy (-r) 0 with h7 | h7 | h7',
          '· have h8 := AffineSubspace.sOppSide_smul_vsub_vadd_left h1.left_notMem (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C) h7',
          '  rw [← h6, vsub_vadd] at h8',
          '  exact h1.not_sOppSide h8.symm',
          '· rw [h7, zero_smul, vsub_eq_zero_iff_eq] at h6',
          '  exact h1.right_notMem (h6 ▸ right_mem_affineSpan_pair ℝ B C)',
          '· have h8 : ∠ B C D = π - ∠ A B C := by',
          '    unfold EuclideanGeometry.angle',
          '    rw [h6, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_pos _ _ h7, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]',
          '  linarith [Real.pi_pos]',),
         (
          'have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by',
          '  intro x y r s h2 h3',
          '  rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]',
          '  simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]',
          '  ring_nf',
          'have h2 : ∀ a b : ℝ, 0 < a → a < π → 0 < b → b < π → ∃ A B C D F : EuclideanSpace ℝ (Fin 2), Sbtw ℝ B C F ∧ line[ℝ, B, C].SSameSide A D ∧ ∠ A B C = a ∧ ∠ D C F = b ∧ ∠ B C D = π - b := by',
          '  intro a b h3 h4 h5 h6',
          '  have h7 := Real.sin_pos_of_pos_of_lt_pi h3 h4',
          '  have h8 := Real.sin_pos_of_pos_of_lt_pi h5 h6',
          '  set B : EuclideanSpace ℝ (Fin 2) := 0',
          '  set C : EuclideanSpace ℝ (Fin 2) := (1 : ℝ) • !₂[Real.cos 0, Real.sin 0]',
          '  set A : EuclideanSpace ℝ (Fin 2) := (1 : ℝ) • !₂[Real.cos a, Real.sin a]',
          '  set D : EuclideanSpace ℝ (Fin 2) := C + (1 : ℝ) • !₂[Real.cos b, Real.sin b]',
          '  set F : EuclideanSpace ℝ (Fin 2) := (2 : ℝ) • !₂[Real.cos 0, Real.sin 0]',
          '  have h9 : C = AffineMap.lineMap B F (1 / 2 : ℝ) := by',
          '    ext i; fin_cases i <;> simp [C, B, F, AffineMap.lineMap_apply]',
          '  have h10 : ∀ r : ℝ, AffineMap.lineMap B C r ∈ line[ℝ, B, C] := fun r => AffineMap.lineMap_mem_affineSpan_pair r B C',
          '  have h11 : A ∉ line[ℝ, B, C] := by',
          '    intro h12',
          '    have h13 := AffineSubspace.vsub_mem_direction h12 (left_mem_affineSpan_pair ℝ B C)',
          '    rw [direction_affineSpan, mem_vectorSpan_pair_rev] at h13',
          '    obtain ⟨r, h14⟩ := h13',
          '    have h15 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) h14',
          '    simp [A, B, C] at h15',
          '    linarith',
          '  have h12 : D = (Real.sin b / Real.sin a) • (A -ᵥ AffineMap.lineMap B C (Real.cos a)) +ᵥ AffineMap.lineMap B C (1 + Real.cos b) := by',
          '    ext i; fin_cases i',
          '    · simp [A, B, C, D, AffineMap.lineMap_apply]',
          '    · simp [A, B, C, D, AffineMap.lineMap_apply]; field_simp',
          '  refine ⟨A, B, C, D, F, ?_, ?_, ?_, ?_, ?_⟩',
          '  · rw [h9]',
          '    refine sbtw_lineMap_iff.2 ⟨fun h13 => ?_, by norm_num⟩',
          '    have h14 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h13',
          '    simp [B, F] at h14',
          '  · rw [h12]',
          '    exact (AffineSubspace.sSameSide_smul_vsub_vadd_left h11 (h10 _) (h10 _) (by positivity)).symm',
          '  · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ one_pos one_pos, sub_zero, Real.arccos_cos h3.le h4.le]',
          '  · have h13 : F -ᵥ C = (1 : ℝ) • !₂[Real.cos 0, Real.sin 0] := by',
          '      ext i; fin_cases i <;> simp [F, C]; norm_num',
          '    rw [EuclideanGeometry.angle, h13, show D -ᵥ C = (1 : ℝ) • !₂[Real.cos b, Real.sin b] by simp [D], h1 _ _ _ _ one_pos one_pos, sub_zero, Real.arccos_cos h5.le h6.le]',
          '  · have h13 : B -ᵥ C = (1 : ℝ) • !₂[Real.cos π, Real.sin π] := by',
          '      ext i; fin_cases i <;> simp [B, C]',
          '    rw [EuclideanGeometry.angle, h13, show D -ᵥ C = (1 : ℝ) • !₂[Real.cos b, Real.sin b] by simp [D], h1 _ _ _ _ one_pos one_pos, Real.arccos_cos (by linarith) (by linarith)]',
          'obtain ⟨A, B, C, D, F, -, h3, h4, -, h5⟩ := h2 (#1 * π / 180) (π - #2 * π / 180) (by positivity) (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])',
          'exact ⟨A, B, C, D, h3, h4, by rw [h5]; ring⟩',),
         'lines cut by a transversal are parallel exactly when the same-side interior angles are supplementary (question words: same side, ∠ABC, ∠BCD, parallel); refs: ∠ABC, ∠BCD; the angles are degrees, `d * π / 180`')

_verdict('isosceles_angles_verdict', 'qqq',  # 9.3 validate_isosceles_angles
         ': ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = #1 * π / 180 ∧ ∠ A B C = #2 * π / 180 ∧ ∠ A C B = #3 * π / 180',
         'not', 'consistent isosceles angles', 'reject isosceles claim',
         (
          'have h1 : ∀ x : ℝ, 0 < x → x < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = x := by',
          '  intro x h2 h3',
          '  refine ⟨0, !₂[1, 0], !₂[Real.cos x, Real.sin x], Ne.symm (by simp), by simp [EuclideanSpace.dist_eq, Fin.sum_univ_two], ?_⟩',
          '  rw [EuclideanGeometry.angle, InnerProductGeometry.angle]',
          '  simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two, Real.arccos_cos h2.le h3.le]',
          'obtain ⟨A, B, C, h4, h5, h6⟩ := h1 (#1 * π / 180) (by positivity) (by linarith [Real.pi_pos])',
          'exact ⟨A, B, C, h4, h5, h6, by constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h5, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h4.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩',),
         (
          'rintro ⟨A, B, C, h1, h2, h3, h4, h5⟩',
          'linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C, Real.pi_pos]',),
         None,
         'AB = AC forces equal base angles and the angle sum π (question words: AB = AC, ∠A, ∠B, ∠C, possible or consistent); refs: ∠A, ∠B, ∠C; the angles are degrees, `d * π / 180`')

_verdict('altitude_verdict', 'qqq',  # 9.4 validate_altitude
         ': ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = #1 ∧ dist B D = #2 ∧ dist C D = #3',
         'not', 'valid altitude', 'reject altitude claim',
         (
          'refine ⟨!₂[-#1, 0], !₂[#2, 0], !₂[0, #3], 0, ?_, ⟨⟨#1 / {= #1 + #2}, ⟨by norm_num, by norm_num⟩, ?_⟩, ?_, ?_⟩, ?_, ?_, ?_, ?_⟩',
          'all_goals first',
          '  | rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]; norm_num [PiLp.inner_apply, Fin.sum_univ_two]',
          '  | ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]',
          '  | intro h1; simpa using congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h1',
          '  | rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]; norm_num [Fin.sum_univ_two]',),
         (
          'rintro ⟨A, B, C, D, h1, h2, h3, h4, h5, h6⟩',
          'have h7 : ∠ B D C = π / 2 := by',
          '  linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]',
          'have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3',
          'have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h7',
          'have h10 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1',
          'have h11 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi',
          'nlinarith [h8, h9, h10, h11, dist_comm D B]',),
         None,
         'the altitude to the hypotenuse is the geometric mean of the two segments, CD² = AD·DB: `valid` places the figure on the axes, `reject` combines the three Pythagoras facts (question words: altitude from the right angle C, AD, DB, CD possible); refs: AD, DB, CD')

_verdict('correspondence_ratio_verdict', 'qqqq',  # 9.5 reject_correspondence
         ': ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = #1 / #2 ∧ dist B C = #3 ∧ dist E F = #4 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j)',
         'not', 'valid correspondence', 'reject correspondence',
         (
          'refine ⟨(#1 / #2 : ℝ) • !₂[0, #4], (#1 / #2 : ℝ) • 0, (#1 / #2 : ℝ) • !₂[#4, 0], !₂[0, #4], 0, !₂[#4, 0], ?_, ?_, ?_, ?_, #1 / #2, ?_⟩',
          '· rw [EuclideanGeometry.collinear_iff_eq_or_eq_or_sin_eq_zero, EuclideanGeometry.angle, (InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two _ _).1 (by simp [PiLp.inner_apply, Fin.sum_univ_two])]',
          '  norm_num',
          'all_goals norm_num [dist_smul₀, norm_smul, EuclideanSpace.norm_eq, Fin.sum_univ_two, Fin.forall_fin_succ]',),
         (
          'rintro ⟨A, B, C, D, E, F, -, h1, h2, h3, x, h4⟩',
          'have h5 := h4 0 1',
          'have h6 := h4 1 2',
          'simp at h5 h6',
          'have h7 : dist D E ≠ 0 := fun h8 => by rw [h8, div_zero] at h1; norm_num at h1',
          'rw [h5, mul_div_assoc, div_self h7, mul_one] at h1',
          'rw [h1, h2, h3] at h6',
          'norm_num at h6',),
         None,
         'a similarity ABC → DEF scales every side by the one ratio AB:DE, so BC:EF must equal it (question words: AB:DE = p:q or p/q, BC, EF, correspondence valid); refs: p, q, BC, EF')

_verdict('correspondence_scale_verdict', 'qqq',  # 9.5 reject_correspondence
         ': ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = #1 ∧ dist B C = #2 ∧ dist E F = #3 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j)',
         'not', 'valid correspondence', 'reject correspondence',
         (
          'refine ⟨(#1 : ℝ) • !₂[0, #3], (#1 : ℝ) • 0, (#1 : ℝ) • !₂[#3, 0], !₂[0, #3], 0, !₂[#3, 0], ?_, ?_, ?_, ?_, #1, ?_⟩',
          '· rw [EuclideanGeometry.collinear_iff_eq_or_eq_or_sin_eq_zero, EuclideanGeometry.angle, (InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two _ _).1 (by simp [PiLp.inner_apply, Fin.sum_univ_two])]',
          '  norm_num',
          'all_goals norm_num [dist_smul₀, norm_smul, EuclideanSpace.norm_eq, Fin.sum_univ_two, Fin.forall_fin_succ]',),
         (
          'rintro ⟨A, B, C, D, E, F, -, h1, h2, h3, x, h4⟩',
          'have h5 := h4 0 1',
          'have h6 := h4 1 2',
          'simp at h5 h6',
          'have h7 : dist D E ≠ 0 := fun h8 => by rw [h8, div_zero] at h1; norm_num at h1',
          'rw [h5, mul_div_assoc, div_self h7, mul_one] at h1',
          'rw [h1, h2, h3] at h6',
          'norm_num at h6',),
         None,
         'a similarity ABC → DEF scales every side by the one ratio AB/DE, so BC/EF must equal it (question words: AB/DE = k, BC, EF, correspondence valid); refs: k, BC, EF')

_verdict('common_height_ratio_verdict', 'qqqq',  # 9.6 validate_common_height
         '[Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (#1 / #2 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #3 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #4',
         'not', 'consistent equal heights', 'reject common-height claim',
         (
          'have h1 : ∀ x : ℝ, |o.areaForm !₂[x, 0] !₂[0, {= 2 * #4}]| = |x| * {= 2 * #4} := by',
          '  intro x',
          '  rw [o.abs_areaForm_of_orthogonal (by simp [PiLp.inner_apply, Fin.sum_univ_two])]',
          '  simp [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_sq_eq_abs]',
          'refine ⟨!₂[#1 / #2, 0], 0, !₂[-1, 0], !₂[0, {= 2 * #4}], by ext i; fin_cases i <;> simp, ?_, ?_⟩',
          '· simp only [vsub_eq_sub, sub_zero, h1]; norm_num',
          '· simp only [vsub_eq_sub, sub_zero, h1]; norm_num',),
         (
          'rintro ⟨A, B, C, D, h1, h2, h3⟩',
          'rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul, ← neg_vsub_eq_vsub_rev C B, map_neg, LinearMap.neg_apply, abs_neg] at h2',
          'generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 h3',
          'norm_num at h2',
          'linarith',),
         (
          'exact ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation, by simp⟩',),
         'triangles ABD and CBD with B on AC share the height from D, so their areas are in the ratio AB:BC (question words: AB:BC = p:q, [ABD], [CBD], possible); refs: p, q, [ABD], [CBD]')

_verdict('common_height_scale_verdict', 'qqq',  # 9.6 validate_common_height
         '[Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (#1 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #2 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #3',
         'not', 'consistent equal heights', 'reject common-height claim',
         (
          'have h1 : ∀ x : ℝ, |o.areaForm !₂[x, 0] !₂[0, {= 2 * #3}]| = |x| * {= 2 * #3} := by',
          '  intro x',
          '  rw [o.abs_areaForm_of_orthogonal (by simp [PiLp.inner_apply, Fin.sum_univ_two])]',
          '  simp [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_sq_eq_abs]',
          'refine ⟨!₂[#1, 0], 0, !₂[-1, 0], !₂[0, {= 2 * #3}], by ext i; fin_cases i <;> simp, ?_, ?_⟩',
          '· simp only [vsub_eq_sub, sub_zero, h1]; norm_num',
          '· simp only [vsub_eq_sub, sub_zero, h1]; norm_num',),
         (
          'rintro ⟨A, B, C, D, h1, h2, h3⟩',
          'rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul, ← neg_vsub_eq_vsub_rev C B, map_neg, LinearMap.neg_apply, abs_neg] at h2',
          'generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 h3',
          'norm_num at h2',
          'linarith',),
         (
          'exact ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation, by simp⟩',),
         'triangles ABD and CBD with B on AC share the height from D, so their areas are in the ratio AB/BC (question words: AB/BC = k, [ABD], [CBD], possible); refs: k, [ABD], [CBD]')

_verdict('thirty_sixty_hypotenuse_verdict', 'qqqqq',  # 9.7 validate_special_ratio
         '(A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = #2 * π / 180) (h2 : ∠ A C B = #3 * π / 180) (h3 : dist B C = #4) : dist A B = #5',
         'not', 'valid hypotenuse claim', 'reject hypotenuse claim',
         (
          'have h4 : ∠ A C B = π / 2 := by linarith',
          'have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4',
          'rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5',
          'linarith',),
         (
          'have h4 : ∠ A C B = π / 2 := by linarith',
          'have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4',
          'rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5',
          'intro h6',
          'linarith',),
         (
          'have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by',
          '  have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by',
          '    intro x y r s h2 h3',
          '    rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]',
          '    simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]',
          '    ring_nf',
          '  have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by',
          '    intro x r h3',
          '    rw [norm_smul, Real.norm_of_nonneg h3.le]',
          '    simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]',
          '  intro x y r h3 h4 h5 h11',
          '  have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)',
          '  have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)',
          '  have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5',
          '  have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by',
          '    ext i; fin_cases i <;> simp',
          '  have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by',
          '    ext i; fin_cases i',
          '    · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring',
          '    · simp [Real.sin_pi_sub]; field_simp',
          '  have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]',
          '  have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]',
          '  have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]',
          '  have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by',
          '    intro h',
          '    rw [← h, dist_self] at h12',
          '    linarith',
          '  have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by',
          '    intro h',
          '    rw [← h, dist_self] at h13',
          '    have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity',
          '    linarith',
          '  have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by',
          '    intro h',
          '    rw [← h, dist_self] at h14',
          '    have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity',
          '    linarith',
          '  have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by',
          '    rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]',
          '  have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by',
          '    rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]',
          '  refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩',
          '  linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]',
          'have h2 : Real.sin (30 * π / 180 + 60 * π / 180) = 1 := by rw [show 30 * π / 180 + 60 * π / 180 = π / 2 by ring, Real.sin_pi_div_two]',
          'have h3 : Real.sin (30 * π / 180) = 1 / 2 := by rw [show (30 : ℝ) * π / 180 = π / 6 by ring, Real.sin_pi_div_six]',
          'obtain ⟨A, B, C, -, -, -, -, h4, h5, -, -, h6⟩ := h1 (#1 * π / 180) (60 * π / 180) (2 * #4) (by positivity) (by positivity) (by linarith [Real.pi_pos]) (by norm_num)',
          'refine ⟨A, B, C, h4, by rw [h5]; ring, ?_⟩',
          'rw [h6, h2, h3]; norm_num',),
         'in a 30°-60°-90° triangle the hypotenuse is twice the short leg (cos 60° = 1/2) (question words: ∠A = 30°, ∠B = 60°, ∠C = 90°, short leg BC, hypotenuse AB claimed); refs: the three angles, BC, AB; the angles must be 30, 60, 90, and the statement leaves ∠A = 30° out (∠B and the right angle fix it; a hypothesis no proof uses is a kernel warning, W-WARN)',
         fixed={1: "30", 2: "60", 3: "90"})

_verdict('right_angle_verdict', 'ssssss',  # 10.18 right_angle_at_c
         ': ∠ (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) !₂[#5, #6] !₂[#3, #4] = π / 2',
         'rel', 'right angle', 'not a right angle',
         (
          'rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]',
          'norm_num [PiLp.inner_apply, Fin.sum_univ_two]',),
         (
          'rw [EuclideanGeometry.angle, Ne, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]',
          'norm_num [PiLp.inner_apply, Fin.sum_univ_two]',),
         None,
         '∠ACB is right exactly when (A − C)·(B − C) = 0 (question words: A, B, C coordinates, ∠ACB right angle); refs: the coordinates of A, B, C')

_verdict('perp_bisector_verdict', 'ssssss',  # 11.21 bisector_membership
         ': !₂[#5, #6] ∈ AffineSubspace.perpBisector (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) !₂[#3, #4]',
         'rel', 'on perpendicular bisector', 'not on perpendicular bisector',
         (
          'rw [AffineSubspace.mem_perpBisector_iff_dist_eq, EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, Real.sqrt_inj (by positivity) (by positivity)]',
          'norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]',),
         (
          'rw [AffineSubspace.mem_perpBisector_iff_dist_eq, EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, Real.sqrt_inj (by positivity) (by positivity)]',
          'norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]',),
         None,
         'P is on the perpendicular bisector of AB exactly when PA = PB (question words: P, A, B coordinates, perpendicular bisector of AB); refs: the coordinates of A, B, P')


# ---------------------------------------------------------------- extrema of band 13
#
# An extremum is `IsLeast`/`IsGreatest` of the value set of the objective
# (STYLE §5.6). The objective and the constraints are the question's own math
# spans (`span_term`) where the transcriber reads them; the op checks the
# span has the shape its proof is about and computes the witness from the
# question's numbers, so the kernel, not the op, checks the value. Two
# families are written as figures (`_figure`): the Engel sums of 13.2
# (`x^2/2` is residue `numeral-fraction-power`) and the pairwise sum of 13.6
# (one draw shape writes the sum in prose, "summing to 5").

_U_EXTREMUM = "  intro v1 h\n  exact h.unique t"


def _sympy():
    import sympy

    return sympy


def _expr(span, what: str):
    """(Lean term, sympy value, symbols) of an expression span."""
    if span.kind != "Expr":
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not {what}")
    return span_term(span), span.value, [_sympy().Symbol(s) for s in span.symbols]


def _rational(v, what: str) -> Fraction:
    sp = _sympy()
    v = sp.nsimplify(v)
    if not v.is_Rational:
        raise LeanOpError("op_arg_type", f"{what} is {v}, not a rational number")
    return Fraction(int(v.p), int(v.q))


def _const(span, v, what: str) -> Fraction:
    """The constant `v` an objective of the shape `what` leaves; a `v` with a
    variable in it means the span is not of that shape."""
    v = _sympy().nsimplify(v)
    if not v.is_Rational:
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not {what}")
    return Fraction(int(v.p), int(v.q))


def _shape(span, expr, expected, what: str) -> None:
    if _sympy().simplify(expr - expected) != 0:
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not {what}")


def _num(v: Fraction) -> Term:
    """A computed witness as a Lean term (`lean_rational`, the template's `{= e}` print)."""
    text = LS.lean_rational(v)
    return Term(text, NEG if text.startswith("-") else (MUL if "/" in text else ATOM))


def _linear_in(v: Term, coef: Fraction, const: Fraction) -> Term:
    """`coef * v ± |const|` as a Lean user writes it (`2 * x - 14`), `coef * v` when const is 0."""
    head = binop(_num(coef), "*", v) if coef != 1 else v
    if const == 0:
        return head
    return binop(head, "+" if const > 0 else "-", _num(abs(const)))


def _value_set(objective: Term, names: list, constraints: tuple = ()) -> Term:
    return extremum_set(objective, names, "ℝ", constraints)


def _positive(names: list) -> tuple:
    return tuple(binop(term("0"), "<", ident(n)) for n in names)


def _integer_root(k: Fraction, n: int, what: str) -> Fraction:
    r = round(float(k) ** (1 / n))
    if k.denominator != 1 or k <= 0 or r ** n != k:
        raise LeanOpError("op_arg_type", f"{what} {k} is not a positive integer {('square', 'cube')[n - 2]}")
    return Fraction(r)


def _extremum_op(name: str, params: tuple, hole_type: str, why: str):
    return _lean_op(name, params, LANE_TYPED, hole_type, why)


@_extremum_op("amgm_reciprocal_min", ("m",), "ℝ",
              "the minimum of `x + k/x` over `x > 0` is `2√k` at `x = √k` (AM-GM); the witness attains it and "
              "`(x − √k)² ≥ 0` bounds every value after `field_simp` (question words: x > 0 or positive x, minimum, "
              "x + k/x); refs: the objective")
def _amgm_reciprocal_min(args, value):
    (obj,) = args
    t, e, syms = _expr(obj, "x + k/x")
    if len(syms) != 1:
        raise LeanOpError("op_arg_type", f"{obj.ref} must be in one variable")
    x = syms[0]
    k = _const(obj, _sympy().expand((e - x) * x), "x + k/x")
    _shape(obj, e, x + _sympy().Rational(k.numerator, k.denominator) / x, "x + k/x")
    w = _integer_root(k, 2, "k")
    st = is_least(_value_set(t, [x.name], _positive([x.name])), _one(value)[0], "ℝ")
    proof = recipe("extremum_sos", witness=[_num(w)], variables=[x.name], constraints=1,
                   hints=[minus(ident(x.name), _num(w))], clear_denominators=True)
    return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_EXTREMUM)


@_extremum_op("amgm_weighted_min", ("m",), "ℝ",
              "the minimum of `2x + k/x²` over `x > 0` is `3∛k` at `x = ∛k` (AM-GM over x, x, k/x²); the witness "
              "attains it and `(x − ∛k)² ≥ 0` bounds every value after `field_simp` (question words: weighted AM-GM, "
              "positive x, 2x + k/x²); refs: the objective")
def _amgm_weighted_min(args, value):
    (obj,) = args
    sp = _sympy()
    t, e, syms = _expr(obj, "2x + k/x²")
    if len(syms) != 1:
        raise LeanOpError("op_arg_type", f"{obj.ref} must be in one variable")
    x = syms[0]
    k = _const(obj, sp.expand((e - 2 * x) * x ** 2), "2x + k/x²")
    _shape(obj, e, 2 * x + sp.Rational(k.numerator, k.denominator) / x ** 2, "2x + k/x²")
    w = _integer_root(k, 3, "k")
    st = is_least(_value_set(t, [x.name], _positive([x.name])), _one(value)[0], "ℝ")
    proof = recipe("extremum_sos", witness=[_num(w)], variables=[x.name], constraints=1,
                   hints=[minus(ident(x.name), _num(w))], clear_denominators=True)
    return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_EXTREMUM)


@_extremum_op("ratio_pair_min", ("m",), "ℝ",
              "`x/y + y/x ≥ 2` for positive x, y, with equality at x = y: the minimum of `x/y + y/x + c` is `c + 2` "
              "at (1, 1), and `(x − y)² ≥ 0` bounds every value after `field_simp` (question words: positive x, y, "
              "x/y + y/x + c, minimum); refs: the objective")
def _ratio_pair_min(args, value):
    (obj,) = args
    sp = _sympy()
    t, e, syms = _expr(obj, "x/y + y/x + c")
    if len(syms) != 2:
        raise LeanOpError("op_arg_type", f"{obj.ref} must be in two variables")
    x, y = syms
    c = _const(obj, sp.expand(e - x / y - y / x), "x/y + y/x + c")
    _shape(obj, e, x / y + y / x + sp.Rational(c.numerator, c.denominator), "x/y + y/x + c")
    st = is_least(_value_set(t, [x.name, y.name], _positive([x.name, y.name])), _one(value)[0], "ℝ")
    proof = recipe("extremum_sos", witness=[term("1"), term("1")], variables=[x.name, y.name], constraints=2,
                   hints=[minus(ident(x.name), ident(y.name))], clear_denominators=True)
    return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_EXTREMUM)


def _sorted_triple(span) -> list:
    if span.kind != "Tuple" or len(span.parts) != 3:
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not a triple")
    items = [span_term(p) for p in span.parts]
    vals = [int(x.text) for x in items]
    if vals != sorted(vals):
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not sorted ascending: the pairing the proof "
                                         f"names is the sorted one")
    return items


def _pairing(args, value, greatest: bool) -> LeanBuilt:
    a, b = (_sorted_triple(s) for s in args)
    vec = lambda xs: "![" + ", ".join(x.text for x in xs) + "]"  # noqa: E731
    s = Term(f"{{v : ℤ | ∃ σ : Equiv.Perm (Fin 3), v = ∑ i, {vec(a)} i * {vec(b)} (σ i)}}", ATOM)
    st = (is_greatest if greatest else is_least)(s, _one(value)[0], "ℤ")
    witness = "1" if greatest else "Equiv.swap 0 2"
    proof = (f"refine ⟨⟨{witness}, by decide +kernel⟩, ?_⟩", "rintro v ⟨σ, rfl⟩", "revert σ", "decide +kernel")
    return LeanBuilt(st, proof, uniqueness_proof=_U_EXTREMUM)


@_extremum_op("rearrangement_max", ("m", "m"), "ℤ",
              "the rearrangement inequality: two sorted triples pair largest with largest for the maximum; the "
              "identity pairing attains it and `decide` checks the other five permutations (question words: sorted "
              "triples, maximum paired-product sum); refs: the two triples")
def _rearrangement_max(args, value):
    return _pairing(args, value, True)


@_extremum_op("rearrangement_min", ("m", "m"), "ℤ",
              "the rearrangement inequality: the reversed pairing of two sorted triples is the minimum; `Equiv.swap "
              "0 2` attains it and `decide` checks the others (question words: sorted triples, minimum paired-product "
              "sum); refs: the two triples")
def _rearrangement_min(args, value):
    return _pairing(args, value, False)


def _interval(lo, hi, x: str) -> tuple:
    a, b = number_term(lo), number_term(hi)
    if Fraction(a.text) > Fraction(b.text):
        raise LeanOpError("op_arg_type", f"{lo.ref}..{hi.ref} = [{a.text}, {b.text}] is empty")
    return a, b, (binop(a, "≤", ident(x)), binop(ident(x), "≤", b))


@_extremum_op("linear_max", ("m", "n", "n"), "ℝ",
              "a linear function on a closed interval is greatest at the right end when the slope is positive, at "
              "the left end otherwise; `linarith` bounds every value (question words: maximize, ax + b, on [p, q] or "
              "p ≤ x ≤ q); refs: the objective, the two ends")
def _linear_max(args, value):
    obj, lo, hi = args
    sp = _sympy()
    t, e, syms = _expr(obj, "a linear function")
    if len(syms) != 1 or sp.degree(e, syms[0]) != 1:
        raise LeanOpError("op_arg_type", f"{obj.ref} {obj.text!r} is not linear in one variable")
    x = syms[0]
    a, b, cons = _interval(lo, hi, x.name)
    slope = _rational(sp.Poly(e, x).coeffs()[0], "the slope")
    st = is_greatest(_value_set(t, [x.name], cons), _one(value)[0], "ℝ")
    proof = recipe("extremum_linear", witness=[b if slope > 0 else a], variables=[x.name], constraints=2)
    return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_EXTREMUM)


@_extremum_op("reciprocal_max", ("m", "n", "n"), "ℝ",
              "`1/x` decreases on an interval of negative numbers, so its maximum is at the left end; "
              "`div_le_iff_of_neg` turns `1/x ≤ 1/p` into a linear bound (question words: maximize 1/x, negative "
              "interval [p, q]); refs: the objective, the two ends")
def _reciprocal_max(args, value):
    obj, lo, hi = args
    t, e, syms = _expr(obj, "1/x")
    if len(syms) != 1:
        raise LeanOpError("op_arg_type", f"{obj.ref} must be in one variable")
    x = syms[0]
    _shape(obj, e, 1 / x, "1/x")
    a, b, cons = _interval(lo, hi, x.name)
    if Fraction(b.text) >= 0:
        raise LeanOpError("op_arg_type", f"the interval [{a.text}, {b.text}] is not negative: 1/x is not monotone there")
    st = is_greatest(_value_set(t, [x.name], cons), _one(value)[0], "ℝ")
    proof = (f"refine ⟨⟨{a.text}, by norm_num⟩, ?_⟩", f"rintro v ⟨{x.name}, h1, h2, rfl⟩",
             "rw [div_le_iff_of_neg (by linarith)]", "linarith")
    return LeanBuilt(st, proof, uniqueness_proof=_U_EXTREMUM)


@_extremum_op("abs_max", ("m", "n", "n"), "ℝ",
              "`|x − c|` on a closed interval is greatest at the end farther from the corner c; `abs_le` bounds "
              "every value (question words: maximize |x + c|, on [p, q]); refs: the objective, the two ends")
def _abs_max(args, value):
    obj, lo, hi = args
    sp = _sympy()
    t, e, syms = _expr(obj, "|x + c|")
    if len(syms) != 1 or not isinstance(e, sp.Abs):
        raise LeanOpError("op_arg_type", f"{obj.ref} {obj.text!r} is not |x + c|")
    x = syms[0]
    c = _const(obj, e.args[0] - x, "|x + c|")  # a constant only when the inside is x + c
    a, b, cons = _interval(lo, hi, x.name)
    far = a if abs(Fraction(a.text) + c) >= abs(Fraction(b.text) + c) else b
    st = is_greatest(_value_set(t, [x.name], cons), _one(value)[0], "ℝ")
    proof = recipe("extremum_abs", witness=[far], variables=[x.name], constraints=2)
    return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_EXTREMUM)


def _fixed_sum(cons) -> tuple:
    """(Lean term, the variables, the sum) of a constraint `x + y (+ z) = s`."""
    sp = _sympy()
    if cons.kind != "Eq":
        raise LeanOpError("op_arg_type", f"{cons.ref} {cons.text!r} is not an equation")
    names = list(cons.symbols)
    lhs, rhs = cons.value.lhs, cons.value.rhs
    if len(names) not in (2, 3) or sp.simplify(lhs - sum(sp.Symbol(n) for n in names)) != 0 or rhs.free_symbols:
        raise LeanOpError("op_arg_type", f"{cons.ref} {cons.text!r} is not x + y (+ z) = s")
    return span_term(cons), names, span_term(cons.parts[1])


def _stated_objective(args, expected, what: str) -> None:
    """The objective span the question writes, if any, is the op's objective."""
    for obj in args[1:]:
        _t, e, _syms = _expr(obj, what)
        _shape(obj, e, expected, what)


_SUM_SQUARES_WHY = ("under a fixed sum the sum of squares is least when the variables are equal (QM-AM); the "
                    "pairwise squares `(x − y)² ≥ 0` bound every value (question words: x + y = s, minimum of x² + "
                    "y², square-sum, real)")


@_extremum_op("sum_squares_min", ("m",), "ℝ", _SUM_SQUARES_WHY + "; refs: the constraint (the question names the "
              "objective in words)")
def _sum_squares_min_named(args, value):
    return _sum_squares_min(args, value)


@_extremum_op("sum_squares_min_stated", ("m", "m"), "ℝ", _SUM_SQUARES_WHY + "; refs: the constraint, the objective")
def _sum_squares_min_stated(args, value):
    return _sum_squares_min(args, value)


def _sum_squares_min(args, value):
    t, names, s = _fixed_sum(args[0])
    sp = _sympy()
    syms = [sp.Symbol(n) for n in names]
    _stated_objective(args, sum(v ** 2 for v in syms), "the sum of squares of " + ", ".join(names))
    obj = Term(" + ".join(f"{n} ^ 2" for n in names), ADD)
    st = is_least(_value_set(obj, names, (t,)), _one(value)[0], "ℝ")
    each = Term(f"{s.text} / {len(names)}", MUL)
    pairs = [(names[0], names[1])] if len(names) == 2 else [(names[0], names[1]), (names[1], names[2]), (names[2], names[0])]
    proof = recipe("extremum_sos", witness=[each] * len(names), variables=names, constraints=1,
                   hints=[minus(ident(p), ident(q)) for p, q in pairs], clear_denominators=False)
    return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_EXTREMUM)


@_extremum_op("product_max", ("m", "m"), "ℝ",
              "under a fixed sum the product is greatest when the factors are equal (AM-GM); `(x − y)² ≥ 0` bounds "
              "every value (question words: x + y = s, maximum of xy); refs: the constraint, the objective")
def _product_max(args, value):
    t, names, s = _fixed_sum(args[0])
    if len(names) != 2:
        raise LeanOpError("op_arg_type", f"{args[0].ref} must constrain two variables")
    sp = _sympy()
    x, y = names
    _stated_objective(args, sp.Symbol(x) * sp.Symbol(y), f"{x}{y}")
    st = is_greatest(_value_set(binop(ident(x), "*", ident(y)), names, (t,)), _one(value)[0], "ℝ")
    half = Term(f"{s.text} / 2", MUL)
    proof = recipe("extremum_sos", witness=[half, half], variables=names, constraints=1,
                   hints=[minus(ident(x), ident(y))], clear_denominators=False)
    return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_EXTREMUM)


def _quadratic(obj, lead: int) -> tuple:
    """(Lean term, the variables, [(b, x)…]) of `lead·(x² + y² …) + Σ b·x + c`, one term per variable."""
    sp = _sympy()
    t, e, syms = _expr(obj, "a quadratic")
    poly = sp.Poly(sp.expand(e), *syms)
    if poly.total_degree() != 2:
        raise LeanOpError("op_arg_type", f"{obj.ref} {obj.text!r} is not a quadratic")
    lin = []
    for v in syms:
        if poly.coeff_monomial(v ** 2) != lead:
            raise LeanOpError("op_arg_type", f"{obj.ref} {obj.text!r}: the coefficient of {v}² is not {lead}")
        lin.append((_rational(poly.coeff_monomial(v), f"the coefficient of {v}"), v.name))
    for i, a in enumerate(syms):
        for b in syms[i + 1:]:
            if poly.coeff_monomial(a * b) != 0:
                raise LeanOpError("op_arg_type", f"{obj.ref} {obj.text!r} has a cross term {a}{b}")
    return t, [v.name for v in syms], lin


@_extremum_op("completed_square_min", ("m",), "ℝ",
              "complete the square: `x² + bx + c = (x + b/2)² + …` is least at `x = −b/2`; `(2x + b)² ≥ 0` bounds "
              "every value, one square per variable (question words: complete the square, minimum, x² + bx + c, "
              "x² + ax + y² + by + c); refs: the objective")
def _completed_square_min(args, value):
    t, names, lin = _quadratic(args[0], 1)
    st = is_least(_value_set(t, names), _one(value)[0], "ℝ")
    proof = recipe("extremum_sos", witness=[_num(-b / 2) for b, _ in lin], variables=names, constraints=0,
                   hints=[_linear_in(ident(v), Fraction(2), b) for b, v in lin], clear_denominators=False)
    return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_EXTREMUM)


@_extremum_op("completed_square_max", ("m",), "ℝ",
              "complete the square: `−x² + bx + c` is greatest at `x = b/2`; `(b − 2x)² ≥ 0` bounds every value "
              "(question words: complete the square, maximum, −x² + bx + c); refs: the objective")
def _completed_square_max(args, value):
    t, names, lin = _quadratic(args[0], -1)
    if len(names) != 1:
        raise LeanOpError("op_arg_type", f"{args[0].ref} must be in one variable")
    (b, x), = lin
    st = is_greatest(_value_set(t, names), _one(value)[0], "ℝ")
    hint = binop(_num(b), "-", binop(term("2"), "*", ident(x)))
    proof = recipe("extremum_sos", witness=[_num(b / 2)], variables=names, constraints=0, hints=[hint],
                   clear_denominators=False)
    return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_EXTREMUM)


# The Engel sums of 13.2: `x^2/a` is residue (`numeral-fraction-power`), so
# the figure takes the question's numbers: the sum, then the denominators.
# The equality case is `x : y (: z) = a : b (: c)`; the template lanes' bind
# lines decided which draws state positivity in the statement, and the op
# lines keep that choice.

_ENGEL2_WITNESS = "refine ⟨⟨{= #1 * #2 / (#2 + #3)}, {= #1 * #3 / (#2 + #3)}, by norm_num⟩, ?_⟩"
_ENGEL3_WITNESS = ("refine ⟨⟨{= #1 * #2 / (#2 + #3 + #4)}, {= #1 * #3 / (#2 + #3 + #4)}, "
                   "{= #1 * #4 / (#2 + #3 + #4)}, by norm_num⟩, ?_⟩")
_ENGEL3_BOUND = ("nlinarith [sq_nonneg (x - {= #1 * #2 / (#2 + #3 + #4)}), sq_nonneg (y - {= #1 * #3 / (#2 + #3 + #4)}), "
                 "sq_nonneg (z - {= #1 * #4 / (#2 + #3 + #4)})]")

_figure("engel_two_positive", "sss",
        ": IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ x + y = #1 ∧ v = x ^ 2 / #2 + y ^ 2 / #3} ?1",
        (_ENGEL2_WITNESS, "rintro v ⟨x, y, h1, h2, h3, rfl⟩", "nlinarith [sq_nonneg (#3 * x - #2 * y)]"),
        _U_EXTREMUM,
        "Engel's form of Cauchy-Schwarz: `x²/a + y²/b ≥ (x + y)²/(a + b)`, equality at x : y = a : b; "
        "`(bx − ay)² ≥ 0` bounds every value (question words: positive x, y, summing to s, minimize x²/a + y²/b); "
        "refs: s, a, b")

_figure("engel_two", "sss",
        ": IsLeast {v : ℝ | ∃ x y : ℝ, x + y = #1 ∧ v = x ^ 2 / #2 + y ^ 2 / #3} ?1",
        (_ENGEL2_WITNESS, "rintro v ⟨x, y, h1, rfl⟩", "nlinarith [sq_nonneg (#3 * x - #2 * y)]"),
        _U_EXTREMUM,
        "the same without positivity in the statement (question words: Engel form, x + y = s, minimize x²/a + "
        "y²/b); refs: s, a, b")

_figure("engel_three_positive", "ssss",
        ": IsLeast {v : ℝ | ∃ x y z : ℝ, 0 < x ∧ 0 < y ∧ 0 < z ∧ x + y + z = #1 ∧ v = x ^ 2 / #2 + y ^ 2 / #3 + "
        "z ^ 2 / #4} ?1",
        (_ENGEL3_WITNESS, "rintro v ⟨x, y, z, h1, h2, h3, h4, rfl⟩", _ENGEL3_BOUND),
        _U_EXTREMUM,
        "Engel's form for three terms, equality at x : y : z = a : b : c; one square per variable bounds every "
        "value (question words: positive x, y, z, summing to s, minimize x²/a + y²/b + z²/c); refs: s, a, b, c")

_figure("engel_three", "ssss",
        ": IsLeast {v : ℝ | ∃ x y z : ℝ, x + y + z = #1 ∧ v = x ^ 2 / #2 + y ^ 2 / #3 + z ^ 2 / #4} ?1",
        (_ENGEL3_WITNESS, "rintro v ⟨x, y, z, h1, rfl⟩", _ENGEL3_BOUND),
        _U_EXTREMUM,
        "the same without positivity in the statement (question words: 3-variable Engel form, x + y + z = s); "
        "refs: s, a, b, c")

_figure("pairwise_sum_max", "s",
        ": IsGreatest {v : ℝ | ∃ x y z : ℝ, 0 ≤ x ∧ 0 ≤ y ∧ 0 ≤ z ∧ x + y + z = #1 ∧ v = x * y + y * z + z * x} ?(1)",
        ("refine ⟨⟨#1 / 3, #1 / 3, #1 / 3, by norm_num⟩, ?_⟩", "rintro v ⟨x, y, z, h1, h2, h3, h4, rfl⟩",
         "nlinarith [sq_nonneg (x - y), sq_nonneg (y - z), sq_nonneg (z - x)]"),
        _U_EXTREMUM,
        "`xy + yz + zx ≤ (x + y + z)²/3`, equality at x = y = z; the pairwise squares bound every value (question "
        "words: nonnegative x, y, z, summing to s or x + y + z = s, maximize xy + yz + zx); refs: s")


# ---------------------------------------------------------------- radian and trigonometry bridges (10.10-10.13)
#
# W-G10. Mathlib states these faithfully: `Real.sin`, `Real.cos`, `Real.tan`,
# `Real.arcsin`, `Real.arccos` and `Real.pi` are the functions and the number
# the questions name, and `toIcoMod Real.two_pi_pos 0 t` is "the angle in
# [0, 2π) coterminal with t". Mathlib has no degree, revolution, arc length or
# sector area: a degree is written `d * π / 180`, a revolution `2 * π`, and an
# arc length or sector area is the formula the question states (`s = r * t`,
# `A = r ^ 2 * t / 2`) with the question's values written in place
# (`6 * (π / 3)`), as STYLE §4.3 asks of every numeral.
#
# Every op here computes the value from the question with sympy and refuses
# a guess that disagrees (`value_disagrees`), before the kernel sees the
# record. The transcriber reads no trigonometric call (`cos(t)`, `sin(30°)`,
# `arccos(−1/2)` are residue `letter-call` / `unknown-char`), so an angle is
# read from a math span when the question writes it alone (`$t=7π/6$`,
# `$π/4$`), and otherwise from the question's numbers in a form the op line's
# predicate names (`_ANGLE_FORMS`); a value inside a call is read the same way
# (`_VALUE_FORMS`).

def _pa(text: str) -> str:
    """`text` as a parenthesized operand, without the parentheses when it is an atom (`π`, `Real.pi`, a name, a
    numeral): the ops write `↑(90 * π / 180)` and `↑π`, never `↑(π)`."""
    return text if re.fullmatch(r"π|Real\.pi|[A-Za-z][\w.']*|\d+", text) else f"({text})"


def _exact(v):
    """`v` as an exact sympy number: a rational as itself, anything else through `nsimplify`.
    `nsimplify` must not see a rational: it rewrites some into products of powers (measured on sympy
    1.14.0: `nsimplify(Rational(1099, 4))` is `84*2**(5/22)*3**(19/22)*5**(17/44)*7**(217/396)/5`; 301 of
    the p/q with 1 ≤ p < 6000 and q in 2, 3, 4, 8, 199 change)."""
    sp = _sympy()
    if isinstance(v, Fraction):
        return sp.Rational(v.numerator, v.denominator)
    v = sp.sympify(v)
    return v if v.is_Rational else sp.nsimplify(v)


def _frac(v) -> Fraction:
    """A sympy rational (or int) as a Fraction; anything else is refused."""
    sp = _sympy()
    v = _exact(v)
    if not v.is_Rational:
        raise LeanOpError("op_arg_type", f"{v} is not rational")
    return Fraction(int(v.p), int(v.q))


def _pi_ratio(v) -> Fraction:
    """r where the angle `v` (sympy) is r·π."""
    sp = _sympy()
    r = sp.simplify(v / sp.pi)
    if not r.is_Rational:
        raise LeanOpError("op_arg_type", f"the angle {v} is not a rational multiple of π")
    return Fraction(int(r.p), int(r.q))


def _pi_text(r: Fraction) -> str:
    """The Lean text of r·π as a question writes it: `0`, `π`, `2 * π`, `π / 6`, `-7 * π / 4`."""
    if r == 0:
        return "0"
    a = abs(r)
    core = "π" if a.numerator == 1 else f"{a.numerator} * π"
    text = core if a.denominator == 1 else f"{core} / {a.denominator}"
    return ("-" if r < 0 else "") + text


@dataclass(frozen=True)
class _Angle:
    """An angle of a question: its Lean text and r, the angle being r·π."""

    text: str
    r: Fraction

    @property
    def term(self) -> Term:
        return Term(self.text, ATOM) if self.text == "π" else term(self.text)

    @property
    def value(self):
        sp = _sympy()
        return sp.Rational(self.r.numerator, self.r.denominator) * sp.pi


def _side(span):
    """(Lean term, sympy value) of what a span states: the right side of `x=…`,
    else the span itself (`$π/4$`)."""
    kind = span.kind
    if kind == "Eq":
        right = span.parts[1]
        return span_term(right), right.value
    if kind == "Expr":
        return span_term(span), span.value
    raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is a {kind}, not a value or `x=value`")


def _angle_of_span(span) -> _Angle:
    t, v = _side(span)
    return _Angle(t.text, _pi_ratio(v))


def _ref_num(ref) -> Fraction:
    return _frac(ref.value)


# number forms of an angle: (count of question numbers, builder of the _Angle)
_ANGLE_FORMS = {
    "zero": (1, lambda n: _Angle("0", Fraction(0)) if _ref_num(n[0]) == 0 else None),
    "pi": (0, lambda n: _Angle("π", Fraction(1))),
    "kpi": (1, lambda n: _Angle(f"{number_term(n[0]).text} * π", _ref_num(n[0]))),
    "pi_n": (1, lambda n: _Angle(f"π / {number_term(n[0], signed=False).text}", 1 / _ref_num(n[0]))),
    "kpi_n": (2, lambda n: _Angle(f"{number_term(n[0]).text} * π / {number_term(n[1], signed=False).text}",
                                  _ref_num(n[0]) / _ref_num(n[1]))),
    "deg": (1, lambda n: _Angle(f"{number_term(n[0]).text} * π / 180", _ref_num(n[0]) / 180)),
}


def _angle_of_numbers(form: str, nums: list) -> _Angle:
    count, build = _ANGLE_FORMS[form]
    if len(nums) != count:
        raise LeanOpError("op_arity", f"angle form {form} takes {count} numbers, got {len(nums)}")
    a = build(nums)
    if a is None:
        raise LeanOpError("op_arg_type", f"angle form {form}: {nums[0].ref} is {nums[0].text}, not 0")
    return a


def _angle(src: str, args: list) -> _Angle:
    """The angle an op reads: `m` from one math span, else a number form."""
    if src == "m":
        if len(args) != 1:
            raise LeanOpError("op_arity", "an angle from a span takes one span")
        return _angle_of_span(args[0])
    return _angle_of_numbers(src, args)


# number forms of a value written inside a call (`cos(t)=−1/2`, `arccos(√2/2)`): the sign of `−√a/b`
# stands before `√`, which the transcriber gives no number, so the form says it
_VALUE_FORMS = {
    "int": (1, lambda n: (number_term(n[0]).text, _ref_num(n[0]))),
    "frac": (2, lambda n: (f"{number_term(n[0]).text} / {number_term(n[1], signed=False).text}", _ref_num(n[0]) / _ref_num(n[1]))),
    "sqrt": (2, lambda n: (f"√{number_term(n[0], signed=False).text} / {number_term(n[1], signed=False).text}",
                           _sympy().sqrt(_sympy().Integer(int(_ref_num(n[0])))) / int(_ref_num(n[1])))),
    "negsqrt": (2, lambda n: (f"-√{number_term(n[0], signed=False).text} / {number_term(n[1], signed=False).text}",
                              -_sympy().sqrt(_sympy().Integer(int(_ref_num(n[0])))) / int(_ref_num(n[1])))),
}


def _value_of_numbers(form: str, nums: list) -> tuple:
    """(Lean text, sympy value) of a value form."""
    count, build = _VALUE_FORMS[form]
    if len(nums) != count:
        raise LeanOpError("op_arity", f"value form {form} takes {count} numbers, got {len(nums)}")
    if form in ("sqrt", "negsqrt") and any(n.negative for n in nums):
        raise LeanOpError("op_arg_type", f"value form {form} takes unsigned numbers")
    text, v = build(nums)
    return text, _exact(v)


def _agree(op: str, want, value) -> str:
    """The Lean literal of the computed value `want`; refuses a guess (`value`, a
    one-hole op's `[Lit]`) that reads otherwise."""
    lit = _one(value)[0]
    got = lit.text if hasattr(lit, "text") else str(lit)
    expect = LS.lean_literal(_exact(want), "ℝ")
    if got != expect:
        raise LeanOpError("value_disagrees", f"{op}: the question gives {expect}; the guess reads {got}")
    return expect


# Exact values Mathlib states, by base angle (r·π, 0 ≤ r ≤ 1/2): the lemma suffix and its right side.
_BASE = {Fraction(1, 6): "pi_div_six", Fraction(1, 4): "pi_div_four", Fraction(1, 3): "pi_div_three",
         Fraction(1, 2): "pi_div_two"}
_BASE_RHS = {
    "cos": {"zero": "1", "pi_div_six": "√3 / 2", "pi_div_four": "√2 / 2", "pi_div_three": "1 / 2", "pi_div_two": "0",
            "pi": "-1", "two_pi": "1"},
    "sin": {"zero": "0", "pi_div_six": "1 / 2", "pi_div_four": "√2 / 2", "pi_div_three": "√3 / 2", "pi_div_two": "1",
            "pi": "0", "two_pi": "0"},
    "tan": {"zero": "0", "pi_div_six": "1 / √3", "pi_div_four": "1", "pi_div_three": "√3", "pi": "0"},
}
# the reduction lemmas: (Lean form of the angle with `{b}` the base, lemma suffix, whether it negates)
_REDUCE = {
    ("cos", "pi_sub"): ("π - {b}", True), ("sin", "pi_sub"): ("π - {b}", False),
    ("cos", "add_pi"): ("{b} + π", True), ("sin", "add_pi"): ("{b} + π", True),
    ("cos", "two_pi_sub"): ("2 * π - {b}", False), ("sin", "two_pi_sub"): ("2 * π - {b}", True),
    ("tan", "pi_sub"): ("π - {b}", True), ("tan", "add_pi"): ("{b} + π", False),
}


def _base(b: Fraction) -> str:
    if b not in _BASE:
        raise LeanOpError("op_arg_type", f"{_pi_text(b)} has no exact value lemma in Mathlib (π/6, π/4, π/3, π/2)")
    return _BASE[b]


def _negated(rhs: str) -> str:
    if rhs == "0":
        return "-0"
    return "-" + (rhs if LS.paren(rhs) == rhs else f"{_pa(rhs)}")


def _trig_steps(fn: str, r: Fraction) -> tuple:
    """(the angle rewritten into the form of Mathlib's lemmas, the lemmas, the
    right side they leave) for `Real.<fn>` at r·π. A negative angle is
    `-(|t|)` and `Real.<fn>_neg` (cos is even, sin and tan odd)."""
    if r < 0:
        form, lemmas, rhs = _trig_steps(fn, -r)
        return f"-{_pa(form)}", (f"Real.{fn}_neg", *lemmas), (rhs if fn == "cos" else _negated(rhs))
    if fn == "tan":
        if (r - Fraction(1, 2)) % 1 == 0:
            raise LeanOpError("op_arg_type", f"tan is undefined at {_pi_text(r)}; Mathlib's `Real.tan` is 0 there")
        if r == 0:
            return "0", ("Real.tan_zero",), "0"
        if 0 < r < Fraction(1, 2):
            s = _base(r)
            return _pi_text(r), (f"Real.tan_{s}",), _BASE_RHS["tan"][s]
        if Fraction(1, 2) < r < 1:
            return _reduced("tan", "pi_sub", 1 - r)
        if 1 < r < Fraction(3, 2):
            return _reduced("tan", "add_pi", r - 1)
        if r == 1:
            return "π", ("Real.tan_pi",), _BASE_RHS["tan"]["pi"]
        return _period("tan", r - 1, "π")
    if r == 2:
        return "2 * π", (f"Real.{fn}_two_pi",), _BASE_RHS[fn]["two_pi"]
    if r > 2:
        return _period(fn, r - 2, "2 * π")
    if not 0 <= r < 2:
        raise LeanOpError("op_arg_type", f"{fn} at {_pi_text(r)}: the op reduces angles in [0, 2π] only")
    if r == 0:
        return "0", (f"Real.{fn}_zero",), _BASE_RHS[fn]["zero"]
    if r == 1:
        return "π", (f"Real.{fn}_pi",), _BASE_RHS[fn]["pi"]
    if r <= Fraction(1, 2):
        s = _base(r)
        return _pi_text(r), (f"Real.{fn}_{s}",), _BASE_RHS[fn][s]
    if r < 1:
        return _reduced(fn, "pi_sub", 1 - r)
    if r <= Fraction(3, 2):
        return _reduced(fn, "add_pi", r - 1)
    return _reduced(fn, "two_pi_sub", 2 - r)


def _period(fn: str, s: Fraction, shift: str) -> tuple:
    """An angle past the first period (W-G63, band 63: up to 4π, tan past 3π/2): `s + 2 * π` for sin and cos
    (`Real.<fn>_add_two_pi`), `s + π` for tan (`Real.tan_add_pi`), then the steps of `s` itself. The lemma
    removes one period per step, so an angle several periods out takes one step per period."""
    form, lemmas, rhs = _trig_steps(fn, s)
    lemma = "Real.tan_add_pi" if shift == "π" else f"Real.{fn}_add_two_pi"
    return f"{form} + {shift}", (lemma, *lemmas), rhs


def _reduced(fn: str, how: str, b: Fraction) -> tuple:
    form, negates = _REDUCE[(fn, how)]
    s = _base(b)
    rhs = _BASE_RHS[fn][s]
    if negates:
        rhs = _negated(rhs)
    return form.format(b=_pi_text(b)), (f"Real.{fn}_{how}", f"Real.{fn}_{s}"), rhs


def _atomic_neg(text: str) -> str:
    """`-(√3)` as `-√3`: a negated atom needs no parentheses, and both texts are the same Lean term."""
    if text.startswith("-(") and text.endswith(")") and " " not in text:
        return "-" + text[2:-1]
    return text


def _trig_value(fn: str, a: _Angle):
    sp = _sympy()
    return {"sin": sp.sin, "cos": sp.cos, "tan": sp.tan}[fn](a.value)


def _trig_proof(fn: str, a: _Angle, target: str) -> list:
    """Tactic lines proving `Real.<fn> (a) = target`: rewrite the angle into the
    form of Mathlib's reduction lemma, rewrite with the lemmas, then close what
    is left (`ring` for a sign written apart, `field_simp`/`norm_num` for
    `1 / √3`)."""
    form, lemmas, rhs = _trig_steps(fn, a.r)
    rw = list(lemmas) if form == a.text else [f"show {a.text} = {form} by ring", *lemmas]
    lines = [f"rw [{', '.join(rw)}]"]
    if rhs == target or _atomic_neg(rhs) == target:
        return lines  # `rw` closes `-(√3) = -√3` by rfl: the two print one term
    if "/ √" in rhs:
        return lines + ["field_simp", "norm_num"]
    return lines + ["ring"]


# The angle forms each op family registers: the forms a lane's op line names. An op no op line names is never
# called, so admission never checks it; it is not registered (`_ANGLE_FORMS` lists every form the readers know).
_TRIG_VALUE_FORMS = {"sin": ("m", "deg"), "cos": ("m", "deg", "pi", "kpi"), "tan": ("m", "deg", "pi_n", "kpi_n")}


def _qualify_pi(text: str) -> str:
    """`π` written `Real.pi`. A lane that draws the angle 0 (`Real.cos 0 = 1`, `Real.tan 0 = 0`) next to multiples of
    π would otherwise open `Real` on some records and not on others, and L48 (STYLE §5.1) fixes the `open` line per
    lane; the value of a trig value op has no π, so the qualified name keeps every record of these ops unopened."""
    return text.replace("π", "Real.pi")


def _register_trig_values() -> None:
    """`<fn>_value_<src>`: `Real.<fn> (t) = v` for fn sin, cos, tan; the angle
    from a span (`m`) or a number form."""
    for fn, srcs in _TRIG_VALUE_FORMS.items():
        for src in srcs:
            params = ("m",) if src == "m" else ("n",) * _ANGLE_FORMS[src][0]
            where = "the angle's span" if src == "m" else f"the angle written `{src}`"

            def build(args, value, fn=fn, src=src):
                a = _angle(src, list(args))
                lit = _agree(f"{fn}_value_{src}", _trig_value(fn, a), value)
                st = _statement("value", "eq", NO_BINDERS, (_qualify_pi(f"Real.{fn} {a.term.arg()} = "),
                                                            _Hole(1, False)), _one(value), "ℝ")
                return LeanBuilt(st, tuple(_qualify_pi(ln) for ln in _trig_proof(fn, a, lit)), uniqueness_proof=None)

            _lean_op(f"{fn}_value_{src}", params, LANE_TYPED, "ℝ",
                     f"the exact value of `Real.{fn}` at a multiple of π/6 or π/4, rewritten into Mathlib's "
                     f"reduction and exact-value lemmas (question words: exact {fn}(t), t in rad or degrees); "
                     f"refs: {where}")(build)


_register_trig_values()


_INVERSE = {  # fn: (Mathlib inverse, the injectivity lemma's interval as (lo, hi) in units of π)
    "cos": ("Real.arccos", "Real.injOn_cos", Fraction(0), Fraction(1)),
    "sin": ("Real.arcsin", "Real.injOn_sin", Fraction(-1, 2), Fraction(1, 2)),
}


def _inverse_answer(op: str, fn: str, v) -> _Angle:
    """The angle in the principal range of `fn` whose value is `v` (sympy)."""
    sp = _sympy()
    if not -1 <= v <= 1:
        raise LeanOpError("op_arg_type", f"{op}: {v} is not a value of {fn}")
    a = (sp.acos if fn == "cos" else sp.asin)(v)
    r = _pi_ratio(a)
    return _Angle(_pi_text(r), r)


def _domain(span) -> tuple:
    """(letter, lo, hi, shape) of a domain span `a≤t≤b` (`chain`) or `|t|≤b`
    (`abs`); lo and hi in units of π."""
    node = span._node()
    if span.kind == "Chain" and span.relation == "<= <=" and len(span.parts) == 3:
        lo, x, hi = span.parts
        if x.node.kind == "sym":
            return x.node.text, _pi_ratio(lo.value), _pi_ratio(hi.value), "chain"
    if span.kind == "Rel" and node.text == "<=" and node.args[0].kind == "abs" and node.args[0].args[0].kind == "sym":
        b = _pi_ratio(span.parts[1].value)
        return node.args[0].args[0].text, -b, b, "abs"
    raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not a domain `a≤t≤b` or `|t|≤b`")


def _register_inverse() -> None:
    """`<fn>_solve_<form>`: `{t : ℝ | Real.<fn> t = v ∧ <domain>} = {θ}` (the
    domain span and the equation in question order); `<inverse>_<form>`:
    `Real.arccos v = θ` / `Real.arcsin v = θ`."""
    for fn, (inv, inj, lo0, hi0) in _INVERSE.items():
        for form, (count, _) in _VALUE_FORMS.items():

            def solve(args, value, fn=fn, inv=inv, inj=inj, lo0=lo0, hi0=hi0, form=form):
                name = f"{fn}_solve_{form}"
                span, nums = args[0], list(args[1:])
                x, lo, hi, shape = _domain(span)
                if not (lo0 <= lo < hi <= hi0):
                    raise LeanOpError("op_arg_type", f"{name}: the domain [{_pi_text(lo)}, {_pi_text(hi)}] is not "
                                                     f"inside [{_pi_text(lo0)}, {_pi_text(hi0)}], where {fn} is injective")
                vtext, v = _value_of_numbers(form, nums)
                ans = _inverse_answer(name, fn, v)
                if not lo <= ans.r <= hi:
                    raise LeanOpError("op_arg_type", f"{name}: the solution {ans.text} is outside the domain")
                lit = _agree(name, ans.value, value)
                eq = f"Real.{fn} {x} = {vtext}"
                dom = span_term(span).text
                first_domain = span.start < nums[0].start
                body = f"{dom} ∧ {eq}" if first_domain else f"{eq} ∧ {dom}"
                st = _statement("value", "singleton", NO_BINDERS, (f"{{{x} : ℝ | {body}}} = {{", _Hole(1, False), "}"),
                                _one(value), "ℝ")
                ev = _trig_proof(fn, ans, vtext)
                proof = [f"have h1 : Real.{fn} {term(lit).arg()} = {vtext} := by", *("  " + ln for ln in ev),
                         f"ext {x}", "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]", "constructor"]
                pi = "by linarith [Real.pi_pos]"
                if shape == "chain":
                    pat = "⟨h2, h3, h4⟩" if first_domain else "⟨h4, h2, h3⟩"
                    mem_back = f"{pi}, {pi}"
                else:
                    pat = "⟨h2, h4⟩" if first_domain else "⟨h4, h2⟩"
                    mem_back = f"abs_le.2 ⟨{pi}, {pi}⟩"
                proof.append(f"· rintro {pat}")
                if shape == "abs":
                    proof.append("  obtain ⟨h2, h3⟩ := abs_le.1 h2")
                proof += [f"  exact {inj} ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨{pi}, {pi}⟩ "
                          "(h4.trans h1.symm)", f"· rintro rfl",
                          f"  exact ⟨{mem_back}, h1⟩" if first_domain else f"  exact ⟨h1, {mem_back}⟩"]
                return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_SINGLETON_SET)

            _lean_op(f"{fn}_solve_{form}", ("m",) + ("n",) * count, LANE_TYPED, "ℝ",
                     f"the one solution of `{fn} t = v` on a domain where {fn} is injective: the solution set is a "
                     f"singleton, by `{inj}` (question words: {fn}(t) = v and a ≤ t ≤ b, give t in rad); refs: the "
                     f"domain span, then v written `{form}`")(solve)

            def closed(args, value, fn=fn, inv=inv, form=form):
                name = f"{inv.split('.')[1]}_{form}"
                vtext, v = _value_of_numbers(form, list(args))
                ans = _inverse_answer(name, fn, v)
                lit = _agree(name, ans.value, value)
                st = _statement("value", "eq", NO_BINDERS, (f"{inv} {term(vtext).arg()} = ", _Hole(1, False)),
                                _one(value), "ℝ")
                ev = _trig_proof(fn, ans, vtext)
                inv_lemma = "Real.arccos_cos" if fn == "cos" else "Real.arcsin_sin"
                proof = [f"have h1 : Real.{fn} {term(lit).arg()} = {vtext} := by", *("  " + ln for ln in ev),
                         "conv_lhs => rw [← h1]",
                         f"exact {inv_lemma} (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])"]
                return LeanBuilt(st, tuple(proof), uniqueness_proof=None)

            if form in ("frac", "int"):
                _lean_op(f"{inv.split('.')[1]}_{form}", ("n",) * count, LANE_TYPED, "ℝ",
                         f"`{inv} v` is the angle in its principal range whose {fn} is v: rewrite v as `{fn} θ`, then "
                         f"`{'Real.arccos_cos' if fn == 'cos' else 'Real.arcsin_sin'}` (question words: which value is "
                         f"{inv.split('.')[1]}(v)); refs: v written `{form}`")(closed)


_U_SINGLETON_SET = "  intro v1 h\n  exact Set.singleton_eq_singleton_iff.1 (h.symm.trans t)"

_register_inverse()


def _register_coterminal() -> None:
    """`coterminal_<src>`: `toIcoMod Real.two_pi_pos 0 t = u`, the angle in
    [0, 2π) coterminal with t."""
    for src in ("m",):
        params = ("m",) if src == "m" else ("n",) * _ANGLE_FORMS[src][0]

        def build(args, value, src=src):
            a = _angle(src, list(args))
            u = a.r % 2
            k = (a.r - u) / 2
            lit = _agree(f"coterminal_{src}", _Angle(_pi_text(u), u).value, value)
            st = _statement("value", "eq", NO_BINDERS,
                            (f"toIcoMod Real.two_pi_pos 0 {a.term.arg()} = ", _Hole(1, False)), _one(value), "ℝ")
            proof = ("rw [toIcoMod_eq_iff]",
                     f"exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, {int(k)}, by ring⟩")
            return LeanBuilt(st, proof, uniqueness_proof=None)

        _lean_op(f"coterminal_{src}", params, LANE_TYPED, "ℝ",
                 "the angle in [0, 2π) coterminal with t is `toIcoMod Real.two_pi_pos 0 t`: it lies in [0, 2π) and "
                 "differs from t by a whole number of turns (question words: u with 0 ≤ u < 2π, t mod 2π, reduce t to "
                 f"[0, 2π)); refs: {'the angle span' if src == 'm' else 'the angle written ' + src}")(build)


_register_coterminal()


def _closed(name: str, params: tuple, why: str, lhs, want) -> None:
    """A closed value op `lhs(args) = v`, proved by `ring` (no binders): `lhs`
    gives the Lean text, `want` the sympy value."""

    def build(args, value):
        args = list(args)
        _agree(name, want(args), value)
        st = _statement("value", "eq", NO_BINDERS, (f"{lhs(args)} = ", _Hole(1, False)), _one(value), "ℝ")
        return LeanBuilt(st, ("ring",), uniqueness_proof=None)

    _lean_op(name, params, LANE_TYPED, "ℝ", why)(build)


def _s(n) -> str:
    return number_term(n).text


def _sv(n):
    return _sympy().Rational(_ref_num(n).numerator, _ref_num(n).denominator)


_closed("degrees_to_radians", ("n",),
        "an angle of d degrees is `d * π / 180` radians (question words: t in rad for D = d°); refs: d",
        lambda a: f"{_s(a[0])} * π / 180", lambda a: _sv(a[0]) * _sympy().pi / 180)
_closed("revolutions_to_radians", ("n",),
        "a revolution is `2 * π` radians (question words: x in rad for n rev); refs: n",
        lambda a: f"{_s(a[0])} * (2 * π)", lambda a: _sv(a[0]) * 2 * _sympy().pi)
_closed("revolutions_per_time", ("n", "n"),
        "n revolutions in time T turn `n * (2 * π) / T` radians per unit of time (question words: w in rad/min for "
        "n rev, t min); refs: n, T",
        lambda a: f"{_s(a[0])} * (2 * π) / {_s(a[1])}", lambda a: _sv(a[0]) * 2 * _sympy().pi / _sv(a[1]))


def _register_to_degrees() -> None:
    for src in ("m",):
        params = ("m",) if src == "m" else ("n",) * _ANGLE_FORMS[src][0]

        def build(args, value, src=src):
            a = _angle(src, list(args))
            _agree(f"radians_to_degrees_{src}", _sympy().Rational(a.r.numerator, a.r.denominator) * 180, value)
            st = _statement("value", "eq", NO_BINDERS, (f"{a.term.at(MUL)} * 180 / π = ", _Hole(1, False)),
                            _one(value), "ℝ")
            return LeanBuilt(st, ("rw [div_eq_iff Real.pi_ne_zero]", "ring"), uniqueness_proof=None)

        _lean_op(f"radians_to_degrees_{src}", params, LANE_TYPED, "ℝ",
                 "t radians are `t * 180 / π` degrees (question words: D in deg for t rad); refs: "
                 f"{'the angle span' if src == 'm' else 'the angle written ' + src}")(build)


_register_to_degrees()


# ---- formulas the question states (`s=rt`, `A=r²t/2`) and the closed arc and sector formulas

def _value_span(span) -> tuple:
    """(letter, Lean value term, sympy value) of a span `x=value`."""
    if span.kind != "Eq" or span.parts[0].node.kind != "sym":
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not `x=value`")
    return span.parts[0].node.text, span_term(span.parts[1]), span.parts[1].value


_SUBST_OPS = {"add": "+", "sub": "-", "mul": "*", "div": "/", "pow": "^"}


def _subst(node, values: dict) -> Term:
    """The Lean term of a formula's side with each letter in `values` replaced by its value term (`binop` keeps
    the precedence: `r * t` at t = π / 3 is `r * (π / 3)`)."""
    if node.kind == "sym":
        if node.text not in values:
            raise LeanOpError("op_arg_type", f"the formula's letter {node.text} has no value")
        return values[node.text]
    if node.kind == "int":
        return Term(node.text, ATOM)
    if node.kind == "const" and node.text == "pi":
        return Term("π", ATOM)
    if node.kind in _SUBST_OPS:
        return binop(_subst(node.args[0], values), _SUBST_OPS[node.kind], _subst(node.args[1], values))
    raise LeanOpError("op_arg_type", f"the formula holds a {node.kind!r} node, which this op does not write")


@_lean_op("given_formula", ("m", "m+"), LANE_TYPED, "ℝ",
          "the value of a formula the question states (`s = r * t`, `A = r ^ 2 * t / 2`) at the values it gives, "
          "each value written in place; `ring` evaluates (question words: compute s when s=rt, r=…, t=…); refs: "
          "the formula, then each value `x=…`")
def _given_formula(args, value):
    formula, values = args[0], list(args[1:])
    if formula.kind != "Eq" or formula.parts[0].node.kind != "sym":
        raise LeanOpError("op_arg_type", f"{formula.ref} {formula.text!r} is not a formula `x=expression`")
    target = formula.parts[0].node.text
    given = [_value_span(s) for s in values]
    names = [g[0] for g in given]
    letters = list(formula.symbols)
    if sorted(names) != sorted(x for x in letters if x != target) or target in names:
        raise LeanOpError("op_arg_type", f"the values {names} do not give every letter of {formula.text!r} but {target}")
    sp = _sympy()
    want = formula.value.rhs.subs({sp.Symbol(n): v for n, _, v in given})
    _agree("given_formula", want, value)
    rhs = _subst(formula.parts[1].node, {n: t for n, t, _ in given})
    st = _statement("value", "eq", NO_BINDERS, (f"{rhs.text} = ", _Hole(1, False)), _one(value), "ℝ")
    return LeanBuilt(st, ("ring",), uniqueness_proof=None)


@_lean_op("radian_degree_sum", ("m", "n", "m"), LANE_TYPED, "ℝ",
          "the sum of an angle in radians and an angle in degrees, the degrees written `d * π / 180`; `ring` adds "
          "(question words: angle A rad and D°, t=A+D in rad); refs: `A=…`, the degree number, `t=A+D`")
def _radian_degree_sum(args, value):
    a_span, d_num, s_span = args
    a, a_term, a_val = _value_span(a_span)
    if s_span.kind != "Eq" or s_span.parts[0].node.kind != "sym" or s_span.parts[1].node.kind != "add":
        raise LeanOpError("op_arg_type", f"{s_span.ref} {s_span.text!r} is not `t=A+D`")
    summands = [x.text for x in s_span.parts[1].node.args]
    if len(summands) != 2 or a not in summands or any(n.kind != "sym" for n in s_span.parts[1].node.args):
        raise LeanOpError("op_arg_type", f"{s_span.text!r} does not add {a} to one other angle")
    sp = _sympy()
    _agree("radian_degree_sum", a_val + _sv(d_num) * sp.pi / 180, value)
    d_term = Term(f"{_s(d_num)} * π / 180", MUL)
    lhs = binop(a_term, "+", d_term) if summands[0] == a else binop(d_term, "+", a_term)
    st = _statement("value", "eq", NO_BINDERS, (f"{lhs.text} = ", _Hole(1, False)), _one(value), "ℝ")
    return LeanBuilt(st, ("ring",), uniqueness_proof=None)


def _radius_angle(r_span, t_span) -> tuple:
    (rt, rv), (tt, tv) = _side(r_span), _side(t_span)
    return rt, rv, tt, tv


@_lean_op("arc_length", ("m", "m"), LANE_TYPED, "ℝ",
          "the arc of radius r and angle t radians has length `r * t` (Mathlib defines no arc length: the "
          "statement is the formula; question words: arc length for r and t); refs: r, t")
def _arc_length(args, value):
    rt, rv, tt, tv = _radius_angle(*args)
    _agree("arc_length", rv * tv, value)
    st = _statement("value", "eq", NO_BINDERS, (f"{binop(rt, '*', tt).text} = ", _Hole(1, False)), _one(value), "ℝ")
    return LeanBuilt(st, ("ring",), uniqueness_proof=None)


@_lean_op("sector_area", ("m", "m"), LANE_TYPED, "ℝ",
          "the sector of radius r and angle t radians has area `r ^ 2 * t / 2` (Mathlib defines no sector area: "
          "the statement is the formula; question words: area for radius r and angle t); refs: r, t")
def _sector_area(args, value):
    rt, rv, tt, tv = _radius_angle(*args)
    _agree("sector_area", rv ** 2 * tv / 2, value)
    lhs = binop(binop(binop(rt, "^", term("2")), "*", tt), "/", term("2"))
    st = _statement("value", "eq", NO_BINDERS, (f"{lhs.text} = ", _Hole(1, False)), _one(value), "ℝ")
    return LeanBuilt(st, ("ring",), uniqueness_proof=None)


# ---- triangles with radian angles (law of cosines, law of sines, a right triangle, a chord, a sector-free area)

def _rewrite_trig(fn: str, a: _Angle) -> tuple:
    """(rw items turning `Real.<fn> (a)` into its exact value, that value's text)."""
    form, lemmas, rhs = _trig_steps(fn, a.r)
    return ([] if form == a.text else [f"show {a.text} = {form} by ring"]) + list(lemmas), rhs


def _surd_hints(v) -> list:
    """nlinarith hints that pin a positive length `v` = k·√m from its square: `Real.sq_sqrt`, `Real.sqrt_nonneg`."""
    sp = _sympy()
    roots = {p.base for p in _exact(v).atoms(sp.Pow) if p.exp == sp.Rational(1, 2)}
    if not roots:
        return []
    if len(roots) > 1 or not all(r.is_Integer for r in roots):
        raise LeanOpError("op_arg_type", f"the length {v} is not k·√m")
    m = int(next(iter(roots)))
    return [f"Real.sq_sqrt (show (0 : ℝ) ≤ {m} by norm_num)", f"Real.sqrt_nonneg {m}"]


def _sqrt_facts(texts: list, first: int) -> tuple:
    """`have hK : √m * √m = m` lines for every `√m` in `texts`, and the hint names."""
    ms = sorted({int(m) for t in texts for m in re.findall(r"√(\d+)", t)})
    lines = [f"have h{first + i} : √{m} * √{m} = {m} := Real.mul_self_sqrt (by norm_num)" for i, m in enumerate(ms)]
    return lines, [f"h{first + i}" for i in range(len(ms))] + [f"Real.sqrt_nonneg {m}" for m in ms]


_SAS_LEMMA = _lines(
    "  have h1 : ∀ θ a b : ℝ, 0 < a → 0 < b → 0 ≤ θ → θ ≤ π → ∠ (!₂[b * Real.cos θ, b * Real.sin θ] : EuclideanSpace ℝ (Fin 2)) 0 !₂[a, 0] = θ ∧ dist (!₂[a, 0] : EuclideanSpace ℝ (Fin 2)) 0 = a ∧ dist (!₂[b * Real.cos θ, b * Real.sin θ] : EuclideanSpace ℝ (Fin 2)) 0 = b := by",
    "    intro θ a b h2 h3 h4 h5",
    "    have h6 : (b * Real.cos θ) ^ 2 + (b * Real.sin θ) ^ 2 = b ^ 2 := by nlinarith [Real.cos_sq_add_sin_sq θ]",
    "    have h7 : ‖(!₂[b * Real.cos θ, b * Real.sin θ] : EuclideanSpace ℝ (Fin 2))‖ = b := by",
    "      rw [EuclideanSpace.norm_eq, Fin.sum_univ_two]",
    "      simp only [Matrix.cons_val_zero, Matrix.cons_val_one, Real.norm_eq_abs, sq_abs]",
    "      rw [h6, Real.sqrt_sq h3.le]",
    "    have h8 : ‖(!₂[a, 0] : EuclideanSpace ℝ (Fin 2))‖ = a := by",
    "      rw [EuclideanSpace.norm_eq, Fin.sum_univ_two]",
    "      simp [Real.sqrt_sq h2.le]",
    "    refine ⟨?_, by rw [dist_zero_right, h8], by rw [dist_zero_right, h7]⟩",
    "    rw [EuclideanGeometry.angle, InnerProductGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h7, h8]",
    "    simp only [PiLp.inner_apply, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one, RCLike.inner_apply, conj_trivial]",
    "    rw [show (a * (b * Real.cos θ) + 0 * (b * Real.sin θ)) / (b * a) = Real.cos θ by field_simp; ring]",
    "    exact Real.arccos_cos h4 h5",
)

_POS = "(by linarith [Real.pi_pos])"


def _sas_pin(theta: str, a: str, b: str, use: str) -> str:
    """`u` from the SAS construction: C = 0, B = (a, 0), A = b(cos θ, sin θ);
    `use` is the line applying `h` and `t` to the hypotheses `h2` (the angle
    at the origin), `h3` (dist B 0 = a), `h4` (dist A 0 = b)."""
    return _lines("  intro v1 h", _SAS_LEMMA,
                  f"  obtain ⟨h2, h3, h4⟩ := h1 {_pa(theta)} {a} {b} (by norm_num) (by norm_num) {_POS} {_POS}", use)


def _register_triangles() -> None:
    for src in ("m", "deg"):
        aparams = ("m",) if src == "m" else ("n",)

        def loc(args, value, src=src, squared=False):
            name = f"law_cosines{'_sq' if squared else ''}_{src}"
            a, b, ang = args[0], args[1], _angle(src, list(args[2:]))
            if not 0 < ang.r < 1:
                raise LeanOpError("op_arg_type", f"{name}: the angle {ang.text} is not strictly between 0 and π")
            sp = _sympy()
            c2 = _exact(_sv(a) ** 2 + _sv(b) ** 2 - 2 * _sv(a) * _sv(b) * sp.cos(ang.value))
            want = c2 if squared else sp.sqrt(c2)
            _agree(name, want, value)
            bnd = NO_BINDERS.data("A B C", "EuclideanSpace ℝ (Fin 2)")
            bnd = bnd.hyp(Term(f"dist B C = {_s(a)}", REL)).hyp(Term(f"dist A C = {_s(b)}", REL))
            bnd = bnd.hyp(Term(f"∠ A C B = {ang.text}", REL))
            goal = "dist A B ^ 2 = " if squared else "dist A B = "
            st = _statement("value", "eq", bnd, (goal, _Hole(1, False)), _one(value), "ℝ")
            rw, rhs = _rewrite_trig("cos", ang)
            if "√" in rhs:
                raise LeanOpError("op_arg_type", f"{name}: cos {ang.text} = {rhs} is irrational; the op takes angles with a rational cosine")
            proof = ["have h4 := EuclideanGeometry.law_cos A C B", f"rw [{', '.join(['h1', 'h2', 'h3', *rw])}] at h4"]
            if squared:
                proof += ["rw [sq]", "linarith"]
            else:
                proof.append(f"nlinarith [{', '.join(['dist_nonneg (x := A) (y := B)', *_surd_hints(want)])}]")
            u = _sas_pin(ang.text, _s(a), _s(b), "  exact (h _ _ _ h3 h4 h2).symm.trans (t _ _ _ h3 h4 h2)")
            return LeanBuilt(st, tuple(proof), uniqueness_proof=u)

        if src == "m":  # the degree form of 10.13 is the area only
            _lean_op(f"law_cosines_{src}", ("n", "n") + aparams, LANE_TYPED, "ℝ",
                     "the law of cosines `EuclideanGeometry.law_cos` at the included angle C (question words: triangle "
                     "ABC, a, b, C in rad, find c); refs: a = BC, b = AC, C")(loc)
            _lean_op(f"law_cosines_sq_{src}", ("n", "n") + aparams, LANE_TYPED, "ℝ",
                     "the law of cosines for c² (question words: find c² if a, b, C); refs: a = BC, b = AC, C")(
                lambda args, value, loc=loc: loc(args, value, squared=True))

        def chord(args, value, src=src):
            name = f"central_chord_{src}"
            r, ang = args[0], _angle(src, list(args[1:]))
            if not 0 < ang.r <= 1:
                raise LeanOpError("op_arg_type", f"{name}: the central angle {ang.text} is not in (0, π]")
            sp = _sympy()
            want = sp.sqrt(_exact(2 * _sv(r) ** 2 - 2 * _sv(r) ** 2 * sp.cos(ang.value)))
            _agree(name, want, value)
            bnd = NO_BINDERS.data("O A B", "EuclideanSpace ℝ (Fin 2)")
            bnd = bnd.hyp(Term(f"dist O A = {_s(r)}", REL)).hyp(Term(f"dist O B = {_s(r)}", REL))
            bnd = bnd.hyp(Term(f"∠ A O B = {ang.text}", REL))
            st = _statement("value", "eq", bnd, ("dist A B = ", _Hole(1, False)), _one(value), "ℝ")
            rw, rhs = _rewrite_trig("cos", ang)
            if "√" in rhs:
                raise LeanOpError("op_arg_type", f"{name}: cos {ang.text} = {rhs} is irrational")
            proof = ("have h4 := EuclideanGeometry.law_cos A O B",
                     f"rw [{', '.join(['dist_comm A O', 'dist_comm B O', 'h1', 'h2', 'h3', *rw])}] at h4",
                     f"nlinarith [{', '.join(['dist_nonneg (x := A) (y := B)', *_surd_hints(want)])}]")
            u = _sas_pin(ang.text, _s(r), _s(r), _lines("  rw [dist_comm] at h3 h4",
                                                       "  exact (h _ _ _ h4 h3 h2).symm.trans (t _ _ _ h4 h3 h2)"))
            return LeanBuilt(st, proof, uniqueness_proof=u)

        if src == "m":
            _lean_op(f"central_chord_{src}", ("n",) + aparams, LANE_TYPED, "ℝ",
                     "a chord of a circle of radius r with central angle t: the law of cosines in the triangle OAB "
                     "(question words: chord length c for r and central angle t); refs: r, t")(chord)

        def area(args, value, src=src):
            name = f"sas_area_{src}"
            a, b, ang = args[0], args[1], _angle(src, list(args[2:]))
            if not 0 < ang.r < 1:
                raise LeanOpError("op_arg_type", f"{name}: the included angle {ang.text} is not strictly between 0 and π")
            sp = _sympy()
            twice = _exact(_sv(a) * _sv(b) * sp.sin(ang.value))
            if not twice.is_Rational:
                raise LeanOpError("op_arg_type", f"{name}: sin {ang.text} is irrational; the op takes a rational area")
            _agree(name, twice / 2, value)
            bnd = (NO_BINDERS.inst("Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)")
                   .data("o", "Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)")
                   .data("A B C", "EuclideanSpace ℝ (Fin 2)"))
            bnd = bnd.hyp(Term(f"dist C B = {_s(a)}", REL)).hyp(Term(f"dist C A = {_s(b)}", REL))
            bnd = bnd.hyp(Term(f"∠ A C B = {ang.text}", REL))
            st = _statement("value", "eq", bnd, ("|o.areaForm (A -ᵥ C) (B -ᵥ C)| / 2 = ", _Hole(1, False)),
                            _one(value), "ℝ")
            rw, rhs = _rewrite_trig("cos", ang)
            hints = [f"Real.sq_sqrt (show (0 : ℝ) ≤ {m} by norm_num)" for m in sorted(set(re.findall(r"√(\d+)", rhs)))]
            proof = ("have h4 := o.inner_sq_add_areaForm_sq (A -ᵥ C) (B -ᵥ C)",
                     "have h5 := InnerProductGeometry.cos_angle_mul_norm_mul_norm (A -ᵥ C) (B -ᵥ C)",
                     f"rw [{', '.join(['← EuclideanGeometry.angle', 'h3', *rw, '← dist_eq_norm_vsub', '← dist_eq_norm_vsub', 'dist_comm A C', 'dist_comm B C', 'h1', 'h2'])}] at h5",
                     "rw [← dist_eq_norm_vsub, ← dist_eq_norm_vsub, dist_comm A C, dist_comm B C, h1, h2, ← h5] at h4",
                     f"have h6 : (o.areaForm (A -ᵥ C)) (B -ᵥ C) ^ 2 = {LS.lean_literal(twice, 'ℝ')} ^ 2 := by "
                     + (f"nlinarith [{', '.join(hints)}]" if hints else "nlinarith"),
                     "rw [(sq_eq_sq_iff_abs_eq_abs _ _).1 h6]",
                     "norm_num")
            u = _lines("  intro v1 h",
                       "  have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩",
                       "  obtain ⟨o⟩ : Nonempty (Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩",
                       _SAS_LEMMA,
                       f"  obtain ⟨h2, h3, h4⟩ := h1 {_pa(ang.text)} {_s(a)} {_s(b)} (by norm_num) (by norm_num) {_POS} {_POS}",
                       "  rw [dist_comm] at h3 h4",
                       "  exact (h o _ _ _ h3 h4 h2).symm.trans (t o _ _ _ h3 h4 h2)")
            return LeanBuilt(st, proof, uniqueness_proof=u)

        _lean_op(f"sas_area_{src}", ("n", "n") + aparams, LANE_TYPED, "ℝ",
                 "the area `|ω(CA, CB)| / 2` of a triangle from two sides and the included angle: "
                 "`Orientation.inner_sq_add_areaForm_sq` and the cosine of the angle give ω² (question words: "
                 "triangle area from a, b and included angle C); refs: a = BC, b = CA, C")(area)


_register_triangles()


@_lean_op("law_sines", ("n", "m", "m"), LANE_TYPED, "ℝ",
          "the law of sines `EuclideanGeometry.law_sin`: `sin B · a = sin A · b` (question words: triangle, a, A, B "
          "in rad, find b); refs: a = BC, A, B")
def _law_sines(args, value):
    a, al, be = args[0], _angle_of_span(args[1]), _angle_of_span(args[2])
    if not (0 < al.r and 0 < be.r and al.r + be.r < 1):
        raise LeanOpError("op_arg_type", f"law_sines: angles {al.text}, {be.text} are not two angles of a triangle")
    sp = _sympy()
    want = _exact(_sv(a) * sp.sin(be.value) / sp.sin(al.value))
    _agree("law_sines", want, value)
    bnd = NO_BINDERS.data("A B C", "EuclideanSpace ℝ (Fin 2)")
    bnd = bnd.hyp(Term(f"dist B C = {_s(a)}", REL)).hyp(Term(f"∠ B A C = {al.text}", REL))
    bnd = bnd.hyp(Term(f"∠ A B C = {be.text}", REL))
    st = _statement("value", "eq", bnd, ("dist A C = ", _Hole(1, False)), _one(value), "ℝ")
    rw_b, sb = _rewrite_trig("sin", be)
    rw_a, sa = _rewrite_trig("sin", al)
    items = ["h3", "h1", "EuclideanGeometry.angle_comm C A B", "h2", "dist_comm C A"]
    for x in rw_b + rw_a:
        if x not in items:
            items.append(x)
    facts, hints = _sqrt_facts([sb, sa, LS.lean_literal(want, "ℝ")], 5)
    proof = ["have h4 := EuclideanGeometry.law_sin A B C", f"rw [{', '.join(items)}] at h4", *facts,
             f"nlinarith [{', '.join(hints)}]" if hints else "linarith"]
    u = _lines("  intro v1 h", _TRIANGLE_BY_ANGLES,
               f"  have h8 := Real.sin_pos_of_pos_of_lt_pi (show 0 < {al.text} by positivity) {_POS}",
               f"  have h9 := Real.sin_pos_of_pos_of_lt_pi (show 0 < {al.text} + {be.text} by positivity) {_POS}",
               f"  obtain ⟨A, B, C, -, -, -, h12, h13, -, -, -, h16⟩ := h1 {_pa(al.text)} {_pa(be.text)} ({_s(a)} * Real.sin ({al.text} + {be.text}) / Real.sin {_pa(al.text)}) (by positivity) (by positivity) {_POS} (by positivity)",
               "  have h17 : dist B C = " + _s(a) + " := by rw [h16, div_mul_cancel₀ _ h8.ne', mul_div_cancel_right₀ _ h9.ne']",
               "  exact (h A B C h17 h12 h13).symm.trans (t A B C h17 h12 h13)")
    return LeanBuilt(st, tuple(proof), uniqueness_proof=u)


@_lean_op("right_opposite", ("n", "m"), LANE_TYPED, "ℝ",
          "in a right triangle the leg opposite an acute angle t is `sin t` times the hypotenuse, "
          "`EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two` (question words: right triangle, "
          "hypotenuse h, angle t, opposite side; opp = h sin(t)); refs: h, t")
def _right_opposite(args, value):
    h, ang = args[0], _angle_of_span(args[1])
    if not 0 < ang.r < Fraction(1, 2):
        raise LeanOpError("op_arg_type", f"right_opposite: {ang.text} is not an acute angle")
    sp = _sympy()
    want = _exact(_sv(h) * sp.sin(ang.value))
    _agree("right_opposite", want, value)
    bnd = NO_BINDERS.data("A B C", "EuclideanSpace ℝ (Fin 2)")
    bnd = bnd.hyp(Term("∠ A C B = π / 2", REL)).hyp(Term(f"dist A B = {_s(h)}", REL))
    bnd = bnd.hyp(Term(f"∠ B A C = {ang.text}", REL))
    st = _statement("value", "eq", bnd, ("dist B C = ", _Hole(1, False)), _one(value), "ℝ")
    rw, _rhs = _rewrite_trig("sin", ang)
    proof = ("have h4 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two ((EuclideanGeometry.angle_comm B C A).trans h1)",
             f"rw [{', '.join(['EuclideanGeometry.angle_comm C A B', 'h3', 'dist_comm B A', 'h2', *rw])}] at h4",
             "linarith")
    u = _lines("  intro v1 h", _TRIANGLE_BY_ANGLES,
               f"  obtain ⟨A, B, C, -, -, -, h12, -, h14, h15, -, -⟩ := h1 {_pa(ang.text)} (π / 2 - {ang.text}) {_s(h)} (by positivity) {_POS} {_POS} (by norm_num)",
               "  replace h14 : ∠ A C B = π / 2 := by rw [h14]; ring",
               "  exact (h A B C h14 h15 h12).symm.trans (t A B C h14 h15 h12)")
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("slopes_angle", ("n", "n"), LANE_TYPED, "ℝ",
          "the angle between lines of slopes m₁ and m₂ is the angle between their direction vectors (1, m₁) and "
          "(1, m₂) when 1 + m₁m₂ ≥ 0 (question words: acute angle between lines with slopes m₁, m₂); refs: m₁, m₂")
def _slopes_angle(args, value):
    m1, m2 = _sv(args[0]), _sv(args[1])
    sp = _sympy()
    dot = 1 + m1 * m2
    if dot < 0:
        raise LeanOpError("op_arg_type", "slopes_angle: 1 + m₁m₂ < 0, the direction vectors meet at an obtuse angle")
    want = sp.acos(_exact(dot / (sp.sqrt(1 + m1 ** 2) * sp.sqrt(1 + m2 ** 2))))
    lit = _agree("slopes_angle", want, value)
    lhs = f"InnerProductGeometry.angle (!₂[1, {_s(args[0])}] : EuclideanSpace ℝ (Fin 2)) !₂[1, {_s(args[1])}]"
    st = _statement("value", "eq", NO_BINDERS, (f"{lhs} = ", _Hole(1, False)), _one(value), "ℝ")
    if dot == 0:
        proof = ("rw [← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]",
                 "norm_num [PiLp.inner_apply, Fin.sum_univ_two]")
    elif sorted([abs(m1), abs(m2)]) == [0, 1]:
        # (1, ±1) and (1, 0): cos = 1/√2, which norm_num leaves as `(√2)⁻¹`
        proof = ("rw [InnerProductGeometry.angle]", "norm_num [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]",
                 "rw [show (√2)⁻¹ = Real.cos (π / 4) by rw [Real.cos_pi_div_four]; field_simp; norm_num]",
                 "exact Real.arccos_cos (by positivity) (by linarith [Real.pi_pos])")
    else:
        raise LeanOpError("op_arg_type", f"slopes_angle: the op proves perpendicular slopes and slopes 1 and 0 only, "
                                         f"not {_s(args[0])} and {_s(args[1])}")
    return LeanBuilt(st, proof, uniqueness_proof=None)


# ---------------------------------------------------------------- circles: power of a point, tangents, coordinates (10.4-10.7, 10.9)
#
# W-G10. Each op computes its value (or verdict) from the question's numbers
# and refuses a guess that disagrees, then states the figure: chords meeting
# at P (`Cospherical` with `∠ A P B = π`, as the 10.19 figure), a secant
# (`P ∈ line[ℝ, A, B]` with `A, B ∈ s`), a tangent (`s.IsTangentAt T
# line[ℝ, P, T]`), a power (`s.power P`), a circle given by its equation
# (a set of coordinates). `u` builds one figure with the question's numbers
# on the axes; it also shows that the hypotheses can hold, so a draw whose
# numbers fit no figure (a secant with PA = PB, two tangents longer than the
# chord they span) is refused (`op_arg_type`) instead of stated vacuously.

_E2 = "EuclideanSpace ℝ (Fin 2)"
_NORM_DIST = ("norm_num [EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, "
              "Real.sqrt_eq_iff_mul_self_eq_of_pos]")


def _lit(x) -> str:
    """The Lean literal of a sympy (or Fraction) number."""
    sp = _sympy()
    if isinstance(x, Fraction):
        x = sp.Rational(x.numerator, x.denominator)
    return LS.lean_literal(_exact(x), "ℝ")


def _pt(x, y) -> str:
    return f"!₂[{_lit(x)}, {_lit(y)}]"


def _have_dist(name: str, p: str, q: str, d) -> str:
    return f"  have {name} : dist ({p} : {_E2}) {q} = {_lit(d)} := by {_NORM_DIST}"


def _have_mem(name: str, p: str, sphere: str) -> str:
    return _lines(f"  have {name} : ({p} : {_E2}) ∈ {sphere} := by",
                  "    rw [EuclideanGeometry.mem_sphere]",
                  f"    {_NORM_DIST}")


def _have_on_line(name: str, p: str, a: str, b: str, r) -> str:
    """`p ∈ line[ℝ, a, b]` from `p = lineMap a b r`."""
    return _lines(f"  have {name} : ({p} : {_E2}) ∈ line[ℝ, {a}, {b}] := by",
                  f"    convert AffineMap.lineMap_mem_affineSpan_pair ({_lit(r)} : ℝ) ({a} : {_E2}) {b} using 1",
                  "    ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]")


def _have_tangent(name: str, sphere: str, t: str, p: str, mem: str) -> str:
    """`sphere.IsTangentAt t line[ℝ, p, t]` from `dist p t ^ 2 = sphere.power p` (`mem : t ∈ sphere`)."""
    return _lines(f"  have {name} : {sphere}.IsTangentAt {t} line[ℝ, {p}, {t}] := by",
                  f"    rw [EuclideanGeometry.Sphere.isTangentAt_iff_dist_sq_eq_power {mem}, EuclideanGeometry.Sphere.power]",
                  "    rw [EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity), Real.sq_sqrt (by positivity)]",
                  "    norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]")


def _sphere(c: str, r) -> str:
    return f"(EuclideanGeometry.Sphere.mk ({c} : {_E2}) ({_lit(r)} : ℝ))"


def _pos_lengths(op: str, *xs) -> None:
    if any(x <= 0 for x in xs):
        raise LeanOpError("op_arg_type", f"{op}: a length is not positive")


def _chords_pin(a, b, c, d, use: str) -> str:
    """`u` from chords on the axes: P = 0, A = (−a, 0), B = (b, 0), C = (0, −c), D = (0, d), ab = cd;
    `use` applies `h` and `t` to `c1` (cospherical), `a1`, `a2` (the straight angles) and the distances."""
    A, B, C, D = _pt(-a, 0), _pt(b, 0), _pt(0, -c), _pt(0, d)
    O = _pt((b - a) / 2, (d - c) / 2)
    return _lines(
        "  intro v1 h",
        f"  have c1 : EuclideanGeometry.Cospherical {{({A} : {_E2}), {B}, {C}, {D}}} := by",
        f"    refine ⟨{O}, dist ({A} : {_E2}) {O}, ?_⟩",
        "    simp only [Set.mem_insert_iff, Set.mem_singleton_iff]",
        "    rintro p (rfl | rfl | rfl | rfl) <;> norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
        f"  have a1 : ∠ ({A} : {_E2}) 0 {B} = π := by",
        "    rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_eq_pi_iff]",
        f"    refine ⟨by simp, {_lit(-b / a)}, by norm_num, by ext i; fin_cases i <;> norm_num⟩",
        f"  have a2 : ∠ ({C} : {_E2}) 0 {D} = π := by",
        "    rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_eq_pi_iff]",
        f"    refine ⟨by simp, {_lit(-d / c)}, by norm_num, by ext i; fin_cases i <;> norm_num⟩",
        _have_dist("d1", A, "0", a), _have_dist("d2", B, "0", b), _have_dist("d3", C, "0", c), _have_dist("d4", D, "0", d),
        use)


_CHORD_FIG = "(A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : ∠ A P B = π) (h3 : ∠ C P D = π)"
_CHORD_LEMMA = "have {h} := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3"


def _value_figure(name: str, params: tuple, hole_types: str, why: str):
    """Register a value op whose builder returns (signature groups, goal parts, values, proof, u)."""

    def deco(fn):
        def build(args, value):
            groups, parts, want, proof, u = fn(list(args), value)
            vals = list(value) if isinstance(value, list) else [value]
            wants = list(want) if isinstance(want, (list, tuple)) else [want]
            for w, v in zip(wants, vals):
                _agree(name, w, [v])
            st = _statement("value", "eq", _binders(tuple(groups)), tuple(parts), vals, hole_types)
            return LeanBuilt(st, tuple(proof), uniqueness_proof=u)

        _lean_op(name, params, LANE_TYPED, hole_types, why)(build)
        return fn

    return deco


def _groups(sig: str) -> list:
    return list(_split_signature(sig + " : x")[0])


@_value_figure("chord_product", ("n", "n"), "ℝ",
               "the products of the segments of two chords through P are equal, so PC·PD = PA·PB "
               "(question words: interior point P, chord segments PA, PB, the matching product on any other chord); "
               "refs: PA, PB")
def _chord_product(args, value):
    a, b = _sv(args[0]), _sv(args[1])
    _pos_lengths("chord_product", a, b)
    sig = f"{_CHORD_FIG} (h4 : dist A P = {_s(args[0])}) (h5 : dist B P = {_s(args[1])})"
    proof = (_CHORD_LEMMA.format(h="h6"), "rw [h4, h5] at h6", "linarith")
    u = _chords_pin(a, b, 1, a * b, "  exact (h _ _ _ _ _ c1 a1 a2 d1 d2).symm.trans (t _ _ _ _ _ c1 a1 a2 d1 d2)")
    return _groups(sig), ("dist C P * dist D P = ", _Hole(1, False)), a * b, proof, u


@_value_figure("chord_first_segment", ("n", "n", "n"), "ℝ",
               "intersecting chords: PA·PB = PC·PD, solved for PA (question words: two chords meet at P, PB, PC, PD, "
               "find PA); refs: PB, PC, PD")
def _chord_first_segment(args, value):
    b, c, d = (_sv(x) for x in args)
    _pos_lengths("chord_first_segment", b, c, d)
    a = c * d / b
    sig = (f"{_CHORD_FIG} (h4 : dist B P = {_s(args[0])}) (h5 : dist C P = {_s(args[1])}) "
           f"(h6 : dist D P = {_s(args[2])})")
    proof = (_CHORD_LEMMA.format(h="h7"), "rw [h4, h5, h6] at h7", "linarith")
    u = _chords_pin(a, b, c, d, "  exact (h _ _ _ _ _ c1 a1 a2 d2 d3 d4).symm.trans (t _ _ _ _ _ c1 a1 a2 d2 d3 d4)")
    return _groups(sig), ("dist A P = ", _Hole(1, False)), a, proof, u


# ---- a tangent and a secant from P (10.5): PT² = PA·PB

_TS_FIG = ("(s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T A B : EuclideanSpace ℝ (Fin 2)) (h1 : A ∈ s) "
           "(h2 : B ∈ s) (h3 : P ∈ line[ℝ, A, B]) (h4 : s.IsTangentAt T line[ℝ, P, T])")
_TS_LEMMA = "have h7 := EuclideanGeometry.Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant h1 h2 h3 h4"


def _tangent_secant_pin(t, a, b, use: str) -> str:
    """`u`: P = 0, A = (a, 0), B = (b, 0), T = (0, t) and the circle through A, B, T with centre ((a+b)/2, t)."""
    if a == b:
        raise LeanOpError("op_arg_type", "a secant with PA = PB meets the circle once: no figure has these lengths")
    A, B, T, O = _pt(a, 0), _pt(b, 0), _pt(0, t), _pt((a + b) / 2, t)
    s = _sphere(O, (a + b) / 2)
    return _lines("  intro v1 h", _have_mem("h1", A, s), _have_mem("h2", B, s),
                  _have_on_line("h3", "0", A, B, a / (a - b)), _have_mem("h0", T, s),
                  _have_tangent("h4", s, T, "0", "h0"),
                  _have_dist("h5", "0", T, t), _have_dist("h6", "0", A, a), _have_dist("h8", "0", B, b), use)


@_value_figure("tangent_secant_whole", ("n", "n"), "ℝ",
               "tangent-secant: PT² = PA·PB, `Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant`, solved for the whole "
               "secant PB (question words: tangent PT, near segment PA, whole secant PB); refs: PT, PA")
def _tangent_secant_whole(args, value):
    t, a = _sv(args[0]), _sv(args[1])
    _pos_lengths("tangent_secant_whole", t, a)
    b = t ** 2 / a
    sig = f"{_TS_FIG} (h5 : dist P T = {_s(args[0])}) (h6 : dist P A = {_s(args[1])})"
    proof = (_TS_LEMMA, "rw [h5, h6] at h7", "linarith")
    u = _tangent_secant_pin(t, a, b, "  exact (h _ _ _ _ _ h1 h2 h3 h4 h5 h6).symm.trans (t _ _ _ _ _ h1 h2 h3 h4 h5 h6)")
    return _groups(sig), ("dist P B = ", _Hole(1, False)), b, proof, u


@_value_figure("tangent_secant_near", ("n", "n"), "ℝ",
               "tangent-secant: PT² = PA·PB, solved for the near segment PA (question words: tangent PT, whole "
               "secant PB, near segment PA); refs: PT, PB")
def _tangent_secant_near(args, value):
    t, b = _sv(args[0]), _sv(args[1])
    _pos_lengths("tangent_secant_near", t, b)
    a = t ** 2 / b
    sig = f"{_TS_FIG} (h5 : dist P T = {_s(args[0])}) (h6 : dist P B = {_s(args[1])})"
    proof = (_TS_LEMMA, "rw [h5, h6] at h7", "linarith")
    u = _tangent_secant_pin(t, a, b, "  exact (h _ _ _ _ _ h1 h2 h3 h4 h5 h8).symm.trans (t _ _ _ _ _ h1 h2 h3 h4 h5 h8)")
    return _groups(sig), ("dist P A = ", _Hole(1, False)), a, proof, u


@_value_figure("tangent_secant_tangent", ("n", "n"), "ℝ",
               "tangent-secant: PT² = PA·PB, and PT ≥ 0 (question words: secant PA and whole PB, tangent PT); "
               "refs: PA, PB")
def _tangent_secant_tangent(args, value):
    a, b = _sv(args[0]), _sv(args[1])
    _pos_lengths("tangent_secant_tangent", a, b)
    sp = _sympy()
    t = sp.sqrt(a * b)
    sig = f"{_TS_FIG} (h5 : dist P A = {_s(args[0])}) (h6 : dist P B = {_s(args[1])})"
    proof = (_TS_LEMMA, "rw [h5, h6] at h7", f"nlinarith [{', '.join(['dist_nonneg (x := P) (y := T)', *_surd_hints(t)])}]")
    if not _exact(t).is_Rational:
        raise LeanOpError("op_arg_type", "tangent_secant_tangent: PA·PB is not a square; the figure's u puts T at a rational point")
    u = _tangent_secant_pin(t, a, b, "  exact (h _ _ _ _ _ h1 h2 h3 h4 h6 h8).symm.trans (t _ _ _ _ _ h1 h2 h3 h4 h6 h8)")
    return _groups(sig), ("dist P T = ", _Hole(1, False)), t, proof, u


# ---- two secants from P to one circle (10.5, 10.7): PA·PB = PC·PD

_SECANTS_FIG = ("(s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C D : EuclideanSpace ℝ (Fin 2)) "
                "(h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : D ∈ s) (h5 : P ∈ line[ℝ, A, B]) (h6 : P ∈ line[ℝ, C, D])")
_SECANTS_LEMMAS = ("have h10 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h5 h1 h2",
                   "have h11 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h6 h3 h4")


def _secants_pin(a, b, c, d, use: str) -> str:
    """`u`: P = 0, A = (a, 0), B = (b, 0), C = (0, c), D = (0, d), ab = cd, on the circle centred at
    ((a+b)/2, (c+d)/2) through A."""
    if a == b or c == d:
        raise LeanOpError("op_arg_type", "a secant with two equal segments meets the circle once: no figure has these lengths")
    A, B, C, D, O = _pt(a, 0), _pt(b, 0), _pt(0, c), _pt(0, d), _pt((a + b) / 2, (c + d) / 2)
    s = f"(EuclideanGeometry.Sphere.mk ({O} : {_E2}) (dist ({A} : {_E2}) {O}))"

    def mem(name, p):
        return _lines(f"  have {name} : ({p} : {_E2}) ∈ {s} := by",
                      "    rw [EuclideanGeometry.mem_sphere]",
                      "    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]")

    return _lines("  intro v1 h", f"  have h1 : ({A} : {_E2}) ∈ {s} := EuclideanGeometry.mem_sphere.2 rfl",
                  mem("h2", B), mem("h3", C), mem("h4", D),
                  _have_on_line("h5", "0", A, B, a / (a - b)), _have_on_line("h6", "0", C, D, c / (c - d)),
                  _have_dist("h7", "0", A, a), _have_dist("h8", "0", B, b), _have_dist("h9", "0", C, c), use)


@_value_figure("secants_product", ("n", "n"), "ℝ",
               "two secants from P to one circle have equal products PA·PB = PC·PD = |power of P|, "
               "`Sphere.mul_dist_eq_abs_power` (question words: two secants leave P, one product, the other "
               "product); refs: PA, PB")
def _secants_product(args, value):
    a, b = _sv(args[0]), _sv(args[1])
    _pos_lengths("secants_product", a, b)
    sig = f"{_SECANTS_FIG} (h7 : dist P A = {_s(args[0])}) (h8 : dist P B = {_s(args[1])})"
    proof = ("have h9 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h5 h1 h2",
             "have h10 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h6 h3 h4", "rw [h7, h8] at h9", "linarith")
    u = _secants_pin(a, b, a, b, "  exact (h _ _ _ _ _ _ h1 h2 h3 h4 h5 h6 h7 h8).symm.trans (t _ _ _ _ _ _ h1 h2 h3 h4 h5 h6 h7 h8)")
    return _groups(sig), ("dist P C * dist P D = ", _Hole(1, False)), a * b, proof, u


@_value_figure("secants_fourth", ("n", "n", "n"), "ℝ",
               "two secants from P to one circle: PA·PB = PC·PD, solved for PD (question words: from the same point, "
               "two secants, products PA·PB and PC·x); refs: PA, PB, PC")
def _secants_fourth(args, value):
    a, b, c = (_sv(x) for x in args)
    _pos_lengths("secants_fourth", a, b, c)
    d = a * b / c
    sig = (f"{_SECANTS_FIG} (h7 : dist P A = {_s(args[0])}) (h8 : dist P B = {_s(args[1])}) "
           f"(h9 : dist P C = {_s(args[2])})")
    proof = (*_SECANTS_LEMMAS, "rw [h7, h8, ← h11, h9] at h10", "linarith")
    u = _secants_pin(a, b, c, d, "  exact (h _ _ _ _ _ _ h1 h2 h3 h4 h5 h6 h7 h8 h9).symm.trans (t _ _ _ _ _ _ h1 h2 h3 h4 h5 h6 h7 h8 h9)")
    return _groups(sig), ("dist P D = ", _Hole(1, False)), d, proof, u


# ---- a point on the radical axis of two circles (10.7): equal powers

_RADICAL_FIG = ("(s₁ s₂ : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C D : EuclideanSpace ℝ (Fin 2)) "
                "(h1 : A ∈ s₁) (h2 : B ∈ s₁) (h3 : C ∈ s₂) (h4 : D ∈ s₂) (h5 : P ∈ line[ℝ, A, B]) "
                "(h6 : P ∈ line[ℝ, C, D]) (h7 : s₁.power P = s₂.power P)")
_RADICAL_LEMMAS = ("have h11 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h5 h1 h2",
                   "have h12 := EuclideanGeometry.Sphere.mul_dist_eq_abs_power h6 h3 h4")


def _radical_pin(a, b, c, d, use: str) -> str:
    """`u`: P = 0, A = (a, 0), B = (b, 0) on the circle with diameter AB, C = (0, c), D = (0, d) on the circle
    with diameter CD; P has power ab and cd, equal."""
    if a == b or c == d:
        raise LeanOpError("op_arg_type", "a secant with two equal segments meets the circle once: no figure has these lengths")
    A, B, C, D = _pt(a, 0), _pt(b, 0), _pt(0, c), _pt(0, d)
    s1, s2 = _sphere(_pt((a + b) / 2, 0), abs(b - a) / 2), _sphere(_pt(0, (c + d) / 2), abs(d - c) / 2)
    return _lines("  intro v1 h", _have_mem("h1", A, s1), _have_mem("h2", B, s1), _have_mem("h3", C, s2),
                  _have_mem("h4", D, s2), _have_on_line("h5", "0", A, B, a / (a - b)),
                  _have_on_line("h6", "0", C, D, c / (c - d)),
                  f"  have h7 : {s1}.power 0 = {s2}.power 0 := by",
                  "    norm_num [EuclideanGeometry.Sphere.power, EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
                  _have_dist("h8", "0", A, a), _have_dist("h9", "0", B, b), _have_dist("h10", "0", C, c),
                  _have_dist("h13", "0", D, d), use)


@_value_figure("radical_fourth", ("n", "n", "n"), "ℝ",
               "a point with equal powers to two circles: PA·PB = |power| = PC·PD, solved for PD (question words: "
               "equal powers to two circles, one power a·b, the other c·x); refs: PA, PB, PC")
def _radical_fourth(args, value):
    a, b, c = (_sv(x) for x in args)
    _pos_lengths("radical_fourth", a, b, c)
    d = a * b / c
    sig = (f"{_RADICAL_FIG} (h8 : dist P A = {_s(args[0])}) (h9 : dist P B = {_s(args[1])}) "
           f"(h10 : dist P C = {_s(args[2])})")
    proof = (*_RADICAL_LEMMAS, "rw [h7, ← h12, h8, h9, h10] at h11", "linarith")
    u = _radical_pin(a, b, c, d, "  exact (h _ _ _ _ _ _ _ h1 h2 h3 h4 h5 h6 h7 h8 h9 h10).symm.trans (t _ _ _ _ _ _ _ h1 h2 h3 h4 h5 h6 h7 h8 h9 h10)")
    return _groups(sig), ("dist P D = ", _Hole(1, False)), d, proof, u


@_value_figure("radical_first", ("n", "n", "n"), "ℝ",
               "a point on the radical axis: PA·PB = PC·PD, solved for PA (question words: lies on a radical axis, "
               "y·b = c·d, find y); refs: PB, PC, PD")
def _radical_first(args, value):
    b, c, d = (_sv(x) for x in args)
    _pos_lengths("radical_first", b, c, d)
    a = c * d / b
    sig = (f"{_RADICAL_FIG} (h8 : dist P B = {_s(args[0])}) (h9 : dist P C = {_s(args[1])}) "
           f"(h10 : dist P D = {_s(args[2])})")
    proof = (*_RADICAL_LEMMAS, "rw [h7, ← h12, h8, h9, h10] at h11", "linarith")
    u = _radical_pin(a, b, c, d, "  exact (h _ _ _ _ _ _ _ h1 h2 h3 h4 h5 h6 h7 h9 h10 h13).symm.trans (t _ _ _ _ _ _ _ h1 h2 h3 h4 h5 h6 h7 h9 h10 h13)")
    return _groups(sig), ("dist P A = ", _Hole(1, False)), a, proof, u


# ---- two tangents from P (10.6): PA = PB

_TANGENTS_FIG = ("(s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B : EuclideanSpace ℝ (Fin 2)) "
                 "(h1 : s.IsTangentAt A line[ℝ, P, A]) (h2 : s.IsTangentAt B line[ℝ, P, B])")
_TANGENTS_LEMMA = "have {h} := h1.dist_eq_of_mem_of_mem h2 (left_mem_affineSpan_pair ℝ P A) (left_mem_affineSpan_pair ℝ P B)"


def _tangents_chord_pin(L, c, use: str) -> str:
    """`u` of a tangent length L and the chord c = AB between the points of contact (c < 2L): P = 0,
    A = (x, c/2), B = (x, −c/2) with x² = L² − c²/4, and the circle centred at (L²/x, 0) through A."""
    if not 0 < c < 2 * L:
        raise LeanOpError("op_arg_type", f"two tangents of length {L} touch at points at most {2 * L} apart, not {c}")
    Ll, cl, h = _lit(L), _lit(c), _lit(c / 2)
    O = f"!₂[{Ll} ^ 2 / x, 0]"
    s = f"(EuclideanGeometry.Sphere.mk ({O} : {_E2}) (dist (!₂[x, {h}] : {_E2}) {O}))"
    return _lines(
        "  intro v1 h",
        f"  obtain ⟨x, k1, k2⟩ : ∃ x : ℝ, 0 < x ∧ x ^ 2 = {Ll} ^ 2 - {cl} ^ 2 / 4 := "
        f"⟨√({Ll} ^ 2 - {cl} ^ 2 / 4), Real.sqrt_pos.2 (by norm_num), Real.sq_sqrt (by norm_num)⟩",
        f"  have k3 : ∀ y : ℝ, y ^ 2 = {cl} ^ 2 / 4 → (!₂[x, y] : {_E2}) ∈ {s} := by",
        "    intro y k4",
        "    rw [EuclideanGeometry.mem_sphere, EuclideanSpace.dist_eq, EuclideanSpace.dist_eq]",
        "    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs, k4]",
        "    norm_num",
        f"  have k5 : ∀ y : ℝ, y ^ 2 = {cl} ^ 2 / 4 → {s}.IsTangentAt !₂[x, y] line[ℝ, 0, !₂[x, y]] := by",
        "    intro y k4",
        "    rw [EuclideanGeometry.Sphere.isTangentAt_iff_dist_sq_eq_power (k3 y k4), EuclideanGeometry.Sphere.power]",
        "    rw [EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity), "
        "Real.sq_sqrt (by positivity), Real.sq_sqrt (by positivity)]",
        "    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs, k4]",
        "    field_simp",
        "    nlinarith [k2]",
        f"  have h1 := k5 {_pa(h)} (by norm_num)",
        f"  have h2 := k5 (-{_pa(h)}) (by norm_num)",
        f"  have d1 : dist (0 : {_E2}) !₂[x, {h}] = {Ll} := by",
        "    rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]",
        "    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]",
        "    nlinarith [k2]",
        f"  have d2 : dist (!₂[x, {h}] : {_E2}) !₂[x, -{_pa(h)}] = {cl} := by {_NORM_DIST}",
        f"  have d3 : dist (0 : {_E2}) !₂[x, {h}] + dist (0 : {_E2}) !₂[x, -{_pa(h)}] + dist (!₂[x, {h}] : {_E2}) !₂[x, -{_pa(h)}] = {_lit(2 * L + c)} := by",
        f"    rw [d1, d2, show dist (0 : {_E2}) !₂[x, -{_pa(h)}] = {Ll} by",
        "      rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]",
        "      simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]",
        "      nlinarith [k2]]",
        "    norm_num",
        use)


@_value_figure("tangents_perimeter", ("n", "n"), "ℝ",
               "two equal tangents and the chord between the points of contact: PA + PB + AB = 2·PA + AB (question "
               "words: tangents from P touch at A, B, PA, AB, find PA+PB+AB); refs: PA, AB")
def _tangents_perimeter(args, value):
    L, c = _sv(args[0]), _sv(args[1])
    _pos_lengths("tangents_perimeter", L, c)
    sig = f"{_TANGENTS_FIG} (h3 : dist P A = {_s(args[0])}) (h4 : dist A B = {_s(args[1])})"
    proof = (_TANGENTS_LEMMA.format(h="h5"), "linarith")
    u = _tangents_chord_pin(L, c, "  exact (h _ _ _ _ h1 h2 d1 d2).symm.trans (t _ _ _ _ h1 h2 d1 d2)")
    return _groups(sig), ("dist P A + dist P B + dist A B = ", _Hole(1, False)), 2 * L + c, proof, u


@_value_figure("tangents_base", ("n", "n"), "ℝ",
               "the perimeter of PAB is 2·PA + AB, solved for the base AB (question words: two tangents from P, PA, "
               "perimeter of PAB, find AB); refs: PA, the perimeter")
def _tangents_base(args, value):
    L, per = _sv(args[0]), _sv(args[1])
    _pos_lengths("tangents_base", L, per)
    c = per - 2 * L
    sig = f"{_TANGENTS_FIG} (h3 : dist P A = {_s(args[0])}) (h4 : dist P A + dist P B + dist A B = {_s(args[1])})"
    proof = (_TANGENTS_LEMMA.format(h="h5"), "linarith")
    u = _tangents_chord_pin(L, c, "  exact (h _ _ _ _ h1 h2 d1 d3).symm.trans (t _ _ _ _ h1 h2 d1 d3)")
    return _groups(sig), ("dist A B = ", _Hole(1, False)), c, proof, u


@_value_figure("tangents_length", ("n", "n"), "ℝ",
               "the perimeter of PAB is 2·PA + AB, solved for the tangent PA (question words: triangle PAB of two "
               "tangents from P, base AB, perimeter, find PA); refs: AB, the perimeter")
def _tangents_length(args, value):
    c, per = _sv(args[0]), _sv(args[1])
    _pos_lengths("tangents_length", c, per)
    L = (per - c) / 2
    sig = f"{_TANGENTS_FIG} (h3 : dist A B = {_s(args[0])}) (h4 : dist P A + dist P B + dist A B = {_s(args[1])})"
    proof = (_TANGENTS_LEMMA.format(h="h5"), "linarith")
    u = _tangents_chord_pin(L, c, "  exact (h _ _ _ _ h1 h2 d2 d3).symm.trans (t _ _ _ _ h1 h2 d2 d3)")
    return _groups(sig), ("dist P A = ", _Hole(1, False)), L, proof, u


# ---- a circle centred at the origin, by its equation (10.9)

_ORIGIN_CIRCLE = "{p | p.ofLp 0 ^ 2 + p.ofLp 1 ^ 2 = "
_SPHERE_EQ_PROOF = ("ext p",
                    "rw [mem_sphere_zero_iff_norm, EuclideanSpace.norm_eq, Fin.sum_univ_two, Set.mem_setOf_eq, "
                    "Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]",
                    "simp [sq_abs]",
                    "constructor <;> intro h <;> linarith")


def _square_root(op: str, n) -> object:
    sp = _sympy()
    r = sp.sqrt(_sv(n))
    if not r.is_Rational or r <= 0:
        raise LeanOpError("op_arg_type", f"{op}: {_s(n)} is not the square of a positive rational")
    return r


@_lean_op("circle_equation_origin", ("n",), LANE_TYPED, "ℝ",
          "the circle of radius r centred at the origin is the set x² + y² = r² (`Metric.sphere 0 r`, "
          "`EuclideanSpace.norm_eq`; question words: centred at the origin, radius r, its equation); refs: r")
def _circle_equation_origin(args, value):
    r = _sv(args[0])
    _pos_lengths("circle_equation_origin", r)
    lit = _agree("circle_equation_origin", r ** 2, value)
    st = _statement("value", "eq", NO_BINDERS,
                    (f"Metric.sphere (0 : {_E2}) {_s(args[0])} = {_ORIGIN_CIRCLE}", _Hole(1, False), "}"), _one(value), "ℝ")
    u = _lines("  intro v1 h",
               f"  have h1 := (Set.ext_iff.1 (h.symm.trans t)) !₂[{_s(args[0])}, 0]",
               "  norm_num at h1",
               "  linarith")
    return LeanBuilt(st, _SPHERE_EQ_PROOF, uniqueness_proof=u)


@_lean_op("circle_radius_origin", ("n",), LANE_TYPED, "ℝ",
          "x² + y² = N is the circle of radius √N centred at the origin (question words: a circle has equation "
          "x²+y²=N, its radius); refs: N")
def _circle_radius_origin(args, value):
    r = _square_root("circle_radius_origin", args[0])
    lit = _agree("circle_radius_origin", r, value)
    st = _statement("value", "eq", NO_BINDERS,
                    (f"Metric.sphere (0 : {_E2}) ", _Hole(1, True), f" = {_ORIGIN_CIRCLE}{_s(args[0])}}}"), _one(value), "ℝ")
    u = _lines("  intro v1 h",
               f"  have h1 := (Set.ext_iff.1 (h.trans t.symm)) !₂[{lit}, 0]",
               "  norm_num [EuclideanSpace.norm_eq] at h1",
               "  linarith")
    return LeanBuilt(st, _SPHERE_EQ_PROOF, uniqueness_proof=u)


@_lean_op("circle_line_points", ("n", "n"), LANE_TYPED, "Set (ℝ × ℝ)",
          "the points of x² + y² = N on the line y = c are (±√(N − c²), c) (question words: the intersections of "
          "x²+y²=N and y=c); refs: N, c")
def _circle_line_points(args, value):
    sp = _sympy()
    N, c = _sv(args[0]), _sv(args[1])
    x = sp.sqrt(N - c ** 2)
    if not (N - c ** 2 > 0 and x.is_Rational):
        raise LeanOpError("op_arg_type", f"circle_line_points: N − c² = {N - c ** 2} is not the square of a positive rational")
    lit = _one(value)[0]
    expect = LS.lean_literal({(-x, c), (x, c)}, "Set (ℝ × ℝ)")
    if lit.text != expect:
        raise LeanOpError("value_disagrees", f"circle_line_points: the question gives {expect}; the guess reads {lit.text}")
    st = _statement("value", "eq", NO_BINDERS,
                    (f"{{p : ℝ × ℝ | p.1 ^ 2 + p.2 ^ 2 = {_s(args[0])} ∧ p.2 = {_s(args[1])}}} = ", _Hole(1, False)),
                    _one(value), "Set (ℝ × ℝ)")
    proof = ("ext ⟨x, y⟩",
             "simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff, Prod.mk.injEq]",
             "constructor",
             "· rintro ⟨h1, rfl⟩",
             f"  have h2 : (x + {_lit(x)}) * (x - {_lit(x)}) = 0 := by linarith",
             "  rcases mul_eq_zero.1 h2 with h3 | h3",
             "  · left; exact ⟨by linarith, rfl⟩",
             "  · right; exact ⟨by linarith, rfl⟩",
             "· rintro (⟨rfl, rfl⟩ | ⟨rfl, rfl⟩) <;> norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=None)


@_lean_op("circle_y_values", ("n", "n"), LANE_TYPED, "Set ℝ",
          "the points of x² + y² = N with x = a have y = ±√(N − a²) (question words: on x²+y²=N, a point has x=a, "
          "the possible y); refs: N, a")
def _circle_y_values(args, value):
    sp = _sympy()
    N, a = _sv(args[0]), _sv(args[1])
    y = sp.sqrt(N - a ** 2)
    if not (N - a ** 2 > 0 and y.is_Rational):
        raise LeanOpError("op_arg_type", f"circle_y_values: N − a² = {N - a ** 2} is not the square of a positive rational")
    lit = _one(value)[0]
    expect = LS.lean_literal({-y, y}, "Set ℝ")
    if lit.text != expect:
        raise LeanOpError("value_disagrees", f"circle_y_values: the question gives {expect}; the guess reads {lit.text}")
    st = _statement("value", "eq", NO_BINDERS,
                    (f"{{y : ℝ | ({_s(args[1])} : ℝ) ^ 2 + y ^ 2 = {_s(args[0])}}} = ", _Hole(1, False)),
                    _one(value), "Set ℝ")
    proof = ("ext y",
             "simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]",
             "constructor",
             "· intro h1",
             f"  have h2 : (y + {_lit(y)}) * (y - {_lit(y)}) = 0 := by linarith",
             "  rcases mul_eq_zero.1 h2 with h3 | h3",
             "  · left; linarith",
             "  · right; linarith",
             "· rintro (rfl | rfl) <;> norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=None)


# ---- computing verdict ops: the op decides the verdict from the question's numbers

def _renumber(lines: tuple, first: int) -> tuple:
    """The proof lines with the hypotheses from `h<first>` on renamed in order of first appearance (STYLE §5.1:
    `h1`, `h2`, ... in order of introduction). A refutation that shares a derivation with the other outcome names
    the negated claim `h20` or `h30` so the shared lines keep their names; this pass gives the body its final
    numbering. The rename is a bijection on the names, so the proof is unchanged up to names."""
    order: dict = {}
    for m in re.finditer(r"\bh(\d+)\b", "\n".join(lines)):
        k = int(m.group(1))
        if k >= first and k not in order:
            order[k] = first + len(order)
    return tuple(re.sub(r"\bh(\d+)\b", lambda m: f"h{order.get(int(m.group(1)), int(m.group(1)))}", ln)
                 for ln in lines)


def _verdict_op(name: str, params: tuple, holds_label: str, fails_label: str, why: str):
    """Register a verdict op whose builder returns (holds, binders, proposition, style, holds proof, fails
    proof). The op decides the verdict itself and refuses a guess that names the other label
    (`verdict_disagrees`)."""

    def deco(fn):
        def build(args, outcome, value):
            if value:
                raise LeanOpError("op_typing", f"{name}: a verdict has no holes; the lane gives {len(value)}")
            if outcome not in (holds_label, fails_label):
                raise LeanOpError("verdict_outcome", f"{name} decides {holds_label!r} or {fails_label!r}, not {outcome!r}")
            holds, binders, prop, style, hp, fp, *rest = fn(list(args))
            witness = tuple(rest[0]) if rest else None
            want = holds_label if holds else fails_label
            if outcome != want:
                raise LeanOpError("verdict_disagrees", f"{name}: the question's numbers give {want!r}; the guess says {outcome!r}")
            st = {holds_label: verdict(prop, True, binders, style), fails_label: verdict(prop, False, binders, style)}
            other = fails_label if holds else holds_label
            proof = _renumber(tuple(hp if holds else fp), binders.hyps + 1)
            return LeanBuilt(st[outcome], proof, others=((other, st[other]),), witness=witness)

        _lean_op(name, params, LANE_TYPED, "", why, kind="verdict")(build)
        return fn

    return deco


@_verdict_op("chord_segments_verdict", ("n", "n", "n", "n"), "valid chord products", "reject chord configuration",
             "four segments PA, PB, PC, PD fit two chords meeting at P exactly when PA·PB = PC·PD: `valid` builds the "
             "chords on the axes, `reject` applies the intersecting-chords theorem (question words: intersecting "
             "chord segments, PA, PB, PC, PD, whether they fit); refs: PA, PB, PC, PD")
def _chord_segments_verdict(args):
    a, b, c, d = (_sv(x) for x in args)
    _pos_lengths("chord_segments_verdict", a, b, c, d)
    sa, sb, sc, sd = (_s(x) for x in args)
    prop = Term(f"∃ A B C D P : {_E2}, EuclideanGeometry.Cospherical {{A, B, C, D}} ∧ ∠ A P B = π ∧ ∠ C P D = π ∧ "
                f"dist A P = {sa} ∧ dist B P = {sb} ∧ dist C P = {sc} ∧ dist D P = {sd}", BINDER)
    A, B, C, D = _pt(-a, 0), _pt(b, 0), _pt(0, -c), _pt(0, d)
    O = _pt((b - a) / 2, (d - c) / 2)
    hp = (f"refine ⟨{A}, {B}, {C}, {D}, 0, ⟨{O}, dist ({A} : {_E2}) {O}, ?_⟩, ?_, ?_, ?_, ?_, ?_, ?_⟩",
          "· simp only [Set.mem_insert_iff, Set.mem_singleton_iff]",
          "  rintro p (rfl | rfl | rfl | rfl) <;> norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
          "· rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_eq_pi_iff]",
          f"  exact ⟨by simp, {_lit(-b / a)}, by norm_num, by ext i; fin_cases i <;> norm_num⟩",
          "· rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_eq_pi_iff]",
          f"  exact ⟨by simp, {_lit(-d / c)}, by norm_num, by ext i; fin_cases i <;> norm_num⟩",
          f"all_goals {_NORM_DIST}")
    fp = ("rintro ⟨A, B, C, D, P, h1, h2, h3, h4, h5, h6, h7⟩",
          "have h8 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3",
          "rw [h4, h5, h6, h7] at h8",
          "norm_num at h8")
    return a * b == c * d, NO_BINDERS, prop, "not", hp, fp


@_verdict_op("tangent_secant_verdict", ("n", "n", "n"), "valid tangent-secant data", "reject tangent length",
             "a tangent PT and a secant PA, PB from P fit one circle exactly when PT² = PA·PB (PA ≠ PB): `valid` "
             "builds the circle through A, B, T, `reject` applies `Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant` "
             "(question words: tangent PT, PA, PB, whether the data fit); refs: PT, PA, PB")
def _tangent_secant_verdict(args):
    t, a, b = (_sv(x) for x in args)
    _pos_lengths("tangent_secant_verdict", t, a, b)
    if a == b:
        raise LeanOpError("op_arg_type", "tangent_secant_verdict: PA = PB is no secant; the op decides PA ≠ PB only")
    st, sa, sb = (_s(x) for x in args)
    prop = Term(f"∃ (s : EuclideanGeometry.Sphere {_pa(_E2)}) (P T A B : {_E2}), A ∈ s ∧ B ∈ s ∧ P ∈ line[ℝ, A, B] ∧ "
                f"s.IsTangentAt T line[ℝ, P, T] ∧ dist P T = {st} ∧ dist P A = {sa} ∧ dist P B = {sb}", BINDER)
    holds = t ** 2 == a * b
    if holds:
        A, B, T, O = _pt(a, 0), _pt(b, 0), _pt(0, t), _pt((a + b) / 2, t)
        s = _sphere(O, (a + b) / 2)
        hp = (_outdent(_have_mem("h1", A, s)), _outdent(_have_mem("h2", B, s)), _outdent(_have_mem("h3", T, s)),
              f"refine ⟨{s}, 0, {T}, {A}, {B}, h1, h2, ?_, ?_, ?_, ?_, ?_⟩",
              f"· convert AffineMap.lineMap_mem_affineSpan_pair ({_lit(a / (a - b))} : ℝ) ({A} : {_E2}) {B} using 1",
              "  ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]",
              "· rw [EuclideanGeometry.Sphere.isTangentAt_iff_dist_sq_eq_power h3, EuclideanGeometry.Sphere.power]",
              "  rw [EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity), Real.sq_sqrt (by positivity)]",
              "  norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]",
              f"all_goals {_NORM_DIST}")
        hp = tuple(ln for part in hp for ln in part.split("\n"))
    else:
        hp = ()
    fp = ("rintro ⟨s, P, T, A, B, h1, h2, h3, h4, h5, h6, h7⟩",
          "have h8 := EuclideanGeometry.Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant h1 h2 h3 h4",
          "rw [h5, h6, h7] at h8",
          "norm_num at h8")
    return holds, NO_BINDERS, prop, "not", hp, fp


@_verdict_op("equal_tangents_verdict", ("n", "n"), "valid tangent pair", "reject tangent pair",
             "the two tangents from one point to a circle are equal (`Sphere.IsTangentAt.dist_eq_of_mem_of_mem`): "
             "`valid` builds the circle of radius a tangent to both axes, `reject` applies the lemma (question words: "
             "PA and PB tangents from the same point, lengths a and b, determine the data); refs: PA, PB")
def _equal_tangents_verdict(args):
    a, b = (_sv(x) for x in args)
    _pos_lengths("equal_tangents_verdict", a, b)
    sa, sb = (_s(x) for x in args)
    prop = Term(f"∃ (s : EuclideanGeometry.Sphere {_pa(_E2)}) (P A B : {_E2}), A ≠ B ∧ s.IsTangentAt A line[ℝ, P, A] ∧ "
                f"s.IsTangentAt B line[ℝ, P, B] ∧ dist P A = {sa} ∧ dist P B = {sb}", BINDER)
    holds = a == b
    if holds:
        A, B = _pt(a, 0), _pt(0, a)
        s = _sphere(_pt(a, a), a)
        hp = (_outdent(_have_mem("h1", A, s)), _outdent(_have_mem("h2", B, s)),
              _outdent(_have_tangent("h3", s, A, "0", "h1")), _outdent(_have_tangent("h4", s, B, "0", "h2")),
              f"refine ⟨{s}, 0, {A}, {B}, ?_, h3, h4, ?_, ?_⟩",
              "· intro h5",
              f"  have h6 := congrArg (fun w : {_E2} => w 0) h5",
              "  norm_num at h6",
              f"all_goals {_NORM_DIST}")
        hp = tuple(ln for part in hp for ln in part.split("\n"))
    else:
        hp = ()
    fp = ("rintro ⟨s, P, A, B, -, h1, h2, h3, h4⟩",
          _TANGENTS_LEMMA.format(h="h5"),
          "linarith")
    return holds, NO_BINDERS, prop, "not", hp, fp


def _outdent(block: str) -> str:
    """A `u` block (two-space indent) as top-level proof lines."""
    return "\n".join(ln[2:] if ln.startswith("  ") else ln for ln in block.split("\n"))


def _radical_verdict(args, products: list):
    """Shared body of the radical-axis verdicts: `products` are the two powers as (text, value)."""
    (p1, v1), (p2, v2) = products
    b = (NO_BINDERS.data("s₁ s₂", f"EuclideanGeometry.Sphere {_pa(_E2)}").data("P", _E2)
         .hyp(Term(f"s₁.power P = {p1}", REL)).hyp(Term(f"s₂.power P = {p2}", REL)))
    prop = Term("s₁.power P = s₂.power P", REL, False, ("s₁.power P", "=", "s₂.power P"))
    proof = ("norm_num [h1, h2]",)
    if v1 < 1 or v2 < 1:
        raise LeanOpError("op_arg_type", "radical axis verdict: the witness circles need powers of at least 1")
    sph = [f"⟨!₂[{_lit((v + 1) / 2)}, 0], {_lit((v - 1) / 2)}⟩" for v in (v1, v2)]
    witness = (f"refine ⟨{sph[0]}, {sph[1]}, 0, ?_, ?_⟩",
               "all_goals norm_num [EuclideanGeometry.Sphere.power, EuclideanSpace.dist_eq, EuclideanSpace.norm_eq, "
               "Fin.sum_univ_two, Real.dist_eq, sq_abs]")
    return v1 == v2, b, prop, "rel", proof, proof, witness


@_verdict_op("radical_axis_verdict", ("n", "n", "n", "n"), "on radical axis", "reject radical-axis claim",
             "P lies on the radical axis of two circles exactly when its powers to them are equal (question words: "
             "two circle powers at P, a·b and c·d, whether P lies on the radical axis); refs: a, b, c, d")
def _radical_axis_verdict(args):
    a, b, c, d = (_sv(x) for x in args)
    return _radical_verdict(args, [(f"{_s(args[0])} * {_s(args[1])}", a * b), (f"{_s(args[2])} * {_s(args[3])}", c * d)])


@_verdict_op("radical_axis_verdict_one", ("n", "n", "n"), "on radical axis", "reject radical-axis claim",
             "the same with one power stated as a number (question words: claimed on a radical axis, powers p and "
             "c·d); refs: p, c, d")
def _radical_axis_verdict_one(args):
    p, c, d = (_sv(x) for x in args)
    return _radical_verdict(args, [(_s(args[0]), p), (f"{_s(args[1])} * {_s(args[2])}", c * d)])


@_verdict_op("point_on_circle_verdict", ("n", "n", "n"), "point lies on circle", "point not on circle",
             "(a, b) lies on x² + y² = N exactly when a² + b² = N (question words: point (a, b) tested against "
             "x²+y²=N, membership); refs: a, b, N")
def _point_on_circle_verdict(args):
    a, b, N = (_sv(x) for x in args)
    prop = Term(f"(({_s(args[0])}, {_s(args[1])}) : ℝ × ℝ) ∈ {{p : ℝ × ℝ | p.1 ^ 2 + p.2 ^ 2 = {_s(args[2])}}}", REL,
                False, (f"(({_s(args[0])}, {_s(args[1])}) : ℝ × ℝ)", "∈", f"{{p : ℝ × ℝ | p.1 ^ 2 + p.2 ^ 2 = {_s(args[2])}}}"))
    return a ** 2 + b ** 2 == N, NO_BINDERS, prop, "rel", ("norm_num",), ("norm_num",)


@_verdict_op("line_meets_circle_verdict", ("n", "n"), "real intersections", "no real intersections",
             "the line y = c meets the circle of radius r centred at the origin exactly when |c| ≤ r (question words: "
             "circle radius r, line y=c, real intersections); refs: r, c")
def _line_meets_circle_verdict(args):
    r, c = (_sv(x) for x in args)
    _pos_lengths("line_meets_circle_verdict", r)
    sr, sc = _s(args[0]), _s(args[1])
    prop = Term(f"∃ p : ℝ × ℝ, p.1 ^ 2 + p.2 ^ 2 = {sr} ^ 2 ∧ p.2 = {sc}", BINDER)
    hp = (f"refine ⟨(√({sr} ^ 2 - {sc} ^ 2), {sc}), ?_, rfl⟩", "rw [Real.sq_sqrt (by norm_num)]", "ring")
    fp = ("rintro ⟨p, h1, h2⟩", "rw [h2] at h1", "nlinarith [sq_nonneg p.1]")
    return c ** 2 <= r ** 2, NO_BINDERS, prop, "not", hp, fp


@_verdict_op("tangent_line_verdict", ("n", "n"), "tangent line", "not tangent",
             "the line y = c is tangent to x² + y² = N exactly when it meets the circle in one point, c² = N "
             "(question words: for x²+y²=N, whether y=c is tangent); refs: N, c")
def _tangent_line_verdict(args):
    N, c = (_sv(x) for x in args)
    sN, sc = _s(args[0]), _s(args[1])
    prop = Term(f"∃! p : ℝ × ℝ, p.1 ^ 2 + p.2 ^ 2 = {sN} ∧ p.2 = {sc}", BINDER)
    hp = (f"refine ⟨(0, {sc}), ⟨by norm_num, rfl⟩, ?_⟩",
          "rintro ⟨x, y⟩ ⟨h1, h2⟩",
          "simp only at h1 h2",
          "subst h2",
          "have h3 : x = 0 := by nlinarith [sq_nonneg x]",
          "rw [h3]")
    if c ** 2 > N:
        fp = ("rintro ⟨p, ⟨h1, h2⟩, -⟩", "rw [h2] at h1", "nlinarith [sq_nonneg p.1]")
    else:
        root = f"√({sN} - {sc} ^ 2)"
        fp = ("rintro ⟨p, -, h1⟩",
              f"have h2 := h1 ({root}, {sc}) ⟨by rw [Real.sq_sqrt (by norm_num)]; ring, rfl⟩",
              f"have h3 := h1 (-{root}, {sc}) ⟨by rw [neg_sq, Real.sq_sqrt (by norm_num)]; ring, rfl⟩",
              "rw [← h3, Prod.mk.injEq] at h2",
              f"have h4 : (0 : ℝ) < {root} := Real.sqrt_pos.2 (by norm_num)",
              "linarith [h2.1]")
    return c ** 2 == N, NO_BINDERS, prop, "not", hp, fp


# ---- Heron's formula (9.8): sides a = BC, b = CA, c = AB in question order

_ORIENTED = (f"[Fact (Module.finrank ℝ {_pa(_E2)} = 2)] (o : Orientation ℝ {_pa(_E2)} (Fin 2)) (A B C : {_E2})")
_HERON_AREA = "|o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2"


def _sides(op: str, args) -> tuple:
    a, b, c = (_sv(x) for x in args)
    _pos_lengths(op, a, b, c)
    if not (a < b + c and b < c + a and c < a + b):
        raise LeanOpError("op_arg_type", f"{op}: sides {a}, {b}, {c} form no triangle")
    return a, b, c


def _sides_sig(args, first: str) -> str:
    return (f"{first} (h1 : dist B C = {_s(args[0])}) (h2 : dist C A = {_s(args[1])}) "
            f"(h3 : dist A B = {_s(args[2])})")


def _triangle_pin(a, b, c, intro: str, use: str, oriented: bool = False) -> str:
    """`u` from the triangle A = 0, B = (c, 0), C = (x, y), y > 0: `d1 : dist B C = a`,
    `d2 : dist C A = b`, `d3 : dist A B = c`; with `oriented`, also the instance and `o`."""
    x = (b ** 2 + c ** 2 - a ** 2) / (2 * c)
    y2 = b ** 2 - x ** 2
    C = f"!₂[{_lit(x)}, y]"
    return _lines(
        intro,
        *((f"  have k0 : Fact (Module.finrank ℝ {_pa(_E2)} = 2) := ⟨finrank_euclideanSpace_fin⟩",
           f"  obtain ⟨o⟩ : Nonempty (Orientation ℝ {_pa(_E2)} (Fin 2)) := "
           "⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩") if oriented else ()),
        f"  obtain ⟨y, k1, k2⟩ : ∃ y : ℝ, 0 < y ∧ y ^ 2 = {_lit(y2)} := "
        f"⟨√({_lit(y2)}), Real.sqrt_pos.2 (by norm_num), Real.sq_sqrt (by norm_num)⟩",
        f"  have k3 : ∀ (p q : {_E2}) (r : ℝ), 0 ≤ r → (p 0 - q 0) ^ 2 + (p 1 - q 1) ^ 2 = r ^ 2 → dist p q = r := by",
        "    intro p q r k4 k5",
        "    rw [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, Real.dist_eq, sq_abs, sq_abs, k5, Real.sqrt_sq k4]",
        f"  have d1 : dist ({_pt(c, 0)} : {_E2}) {C} = {_lit(a)} := k3 _ _ _ (by norm_num) (by simp; nlinarith [k2])",
        f"  have d2 : dist ({C} : {_E2}) 0 = {_lit(b)} := k3 _ _ _ (by norm_num) (by simp; nlinarith [k2])",
        f"  have d3 : dist (0 : {_E2}) {_pt(c, 0)} = {_lit(c)} := k3 _ _ _ (by norm_num) (by simp)",
        use)


def _heron_core(args, a, b, c) -> tuple:
    """`h4` (Lagrange's identity for the two sides at A) and `h5` (the cosine rule as a norm identity),
    both read through the given sides; the inner product at A is (b² + c² − a²) / 2."""
    inner = (b ** 2 + c ** 2 - a ** 2) / 2
    return ("have h4 := o.inner_sq_add_areaForm_sq (B -ᵥ A) (C -ᵥ A)",
            "have h5 := norm_sub_sq_real (B -ᵥ A) (C -ᵥ A)",
            "rw [vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, h1, h2, "
            "dist_comm B A, h3] at h5",
            "rw [← dist_eq_norm_vsub, ← dist_eq_norm_vsub, h2, dist_comm B A, h3] at h4",
            f"have h6 : inner ℝ (B -ᵥ A) (C -ᵥ A) = {_lit(inner)} := by linarith",
            "rw [h6] at h4")


def _heron_value(a, b, c):
    sp = _sympy()
    s = (a + b + c) / 2
    return sp.sqrt(s * (s - a) * (s - b) * (s - c))


_HERON_USE = "  exact (h o _ _ _ d1 d2 d3).symm.trans (t o _ _ _ d1 d2 d3)"


@_value_figure("heron_area", ("n", "n", "n"), "ℝ",
               "Heron's formula through Lagrange's identity `⟪u, v⟫² + ω(u, v)² = ‖u‖²‖v‖²` and the cosine rule as "
               "`‖u − v‖² = ‖u‖² − 2⟪u, v⟫ + ‖v‖²`: the area is `|ω(B − A, C − A)| / 2` for any orientation "
               "(question words: triangle with sides a, b, c, its exact area); refs: a, b, c")
def _heron_area(args, value):
    sp = _sympy()
    a, b, c = _sides("heron_area", args)
    K = _heron_value(a, b, c)
    roots = sorted({p.base for p in K.atoms(sp.Pow) if p.exp == sp.Rational(1, 2)}, key=str)
    hints = ", ".join(f"Real.sq_sqrt (show (0 : ℝ) ≤ {_lit(r)} by norm_num)" for r in roots)
    proof = (*_heron_core(args, a, b, c),
             "rw [div_eq_iff two_ne_zero, ← sq_eq_sq₀ (abs_nonneg _) (by positivity), sq_abs]",
             f"nlinarith [{hints}]" if hints else "linarith")
    u = _triangle_pin(a, b, c, "  intro v1 h", _HERON_USE, oriented=True)
    return _groups(_sides_sig(args, _ORIENTED)), (f"{_HERON_AREA} = ", _Hole(1, False)), K, proof, u


@_value_figure("heron_area_squared", ("n", "n", "n"), "ℝ",
               "the square of the area, K² = s(s − a)(s − b)(s − c), through the same two identities (question "
               "words: sides a, b, c, K² from Heron's formula); refs: a, b, c")
def _heron_area_squared(args, value):
    a, b, c = _sides("heron_area_squared", args)
    proof = (*_heron_core(args, a, b, c), "rw [div_pow, sq_abs]", "linarith")
    u = _triangle_pin(a, b, c, "  intro v1 h", _HERON_USE, oriented=True)
    return (_groups(_sides_sig(args, _ORIENTED)), (f"{_pa(_HERON_AREA)} ^ 2 = ", _Hole(1, False)),
            _heron_value(a, b, c) ** 2, proof, u)


@_value_figure("triangle_semiperimeter", ("n", "n", "n"), "ℝ",
               "the semiperimeter s = (a + b + c) / 2 of a triangle with sides a, b, c (question words: before "
               "Heron's formula, sides a, b, c, the semiperimeter); refs: a, b, c")
def _triangle_semiperimeter(args, value):
    a, b, c = _sides("triangle_semiperimeter", args)
    sig = _sides_sig(args, f"(A B C : {_E2})")
    u = _triangle_pin(a, b, c, "  intro v1 h", "  exact (h _ _ _ d1 d2 d3).symm.trans (t _ _ _ d1 d2 d3)")
    return (_groups(sig), ("(dist B C + dist C A + dist A B) / 2 = ", _Hole(1, False)), (a + b + c) / 2,
            ("rw [h1, h2, h3]", "norm_num"), u)


@_value_figure("perimeter_from_semiperimeter", ("n",), "ℝ",
               "the perimeter is twice the semiperimeter (question words: a Heron setup, semiperimeter s, the "
               "perimeter); refs: s")
def _perimeter_from_semiperimeter(args, value):
    s = _sv(args[0])
    _pos_lengths("perimeter_from_semiperimeter", s)
    sig = f"(A B C : {_E2}) (h1 : (dist B C + dist C A + dist A B) / 2 = {_s(args[0])})"
    u = _triangle_pin(2 * s / 3, 2 * s / 3, 2 * s / 3, "  intro v1 h",
                      _lines(f"  have d4 : (dist ({_pt(2 * s / 3, 0)} : {_E2}) !₂[{_lit(s / 3)}, y] + "
                             f"dist (!₂[{_lit(s / 3)}, y] : {_E2}) 0 + dist (0 : {_E2}) {_pt(2 * s / 3, 0)}) / 2 = "
                             f"{_s(args[0])} := by",
                             "    rw [d1, d2, d3]",
                             "    norm_num",
                             "  exact (h _ _ _ d4).symm.trans (t _ _ _ d4)"))
    return _groups(sig), ("dist B C + dist C A + dist A B = ", _Hole(1, False)), 2 * s, ("linarith",), u


@_verdict_op("triangle_sides_verdict", ("n", "n", "n"), "valid triangle sides", "reject triangle sides",
             "three lengths are the sides of a nondegenerate triangle exactly when each is less than the sum of the "
             "other two: `valid` builds the triangle, `reject` meets the triangle inequality (`dist_triangle`) or, "
             "at equality, `dist_add_dist_eq_iff` puts the third vertex between the other two (question words: "
             "sides a, b, c proposed for Heron's formula, whether they form a triangle); refs: a, b, c")
def _triangle_sides_verdict(args):
    a, b, c = (_sv(x) for x in args)
    _pos_lengths("triangle_sides_verdict", a, b, c)
    sa, sb, sc = (_s(x) for x in args)
    prop = Term(f"∃ A B C : {_E2}, ¬ Collinear ℝ {{A, B, C}} ∧ dist B C = {sa} ∧ dist C A = {sb} ∧ dist A B = {sc}",
                BINDER)
    holds = a < b + c and b < c + a and c < a + b
    if holds:
        x = (b ** 2 + c ** 2 - a ** 2) / (2 * c)
        y2 = b ** 2 - x ** 2
        Cpt = f"!₂[{_lit(x)}, y]"
        hp = (f"obtain ⟨y, k1, k2⟩ : ∃ y : ℝ, 0 < y ∧ y ^ 2 = {_lit(y2)} := "
              f"⟨√({_lit(y2)}), Real.sqrt_pos.2 (by norm_num), Real.sq_sqrt (by norm_num)⟩",
              f"have k3 : ∀ (p q : {_E2}) (r : ℝ), 0 ≤ r → (p 0 - q 0) ^ 2 + (p 1 - q 1) ^ 2 = r ^ 2 → dist p q = r := by",
              "  intro p q r k4 k5",
              "  rw [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, Real.dist_eq, sq_abs, sq_abs, k5, Real.sqrt_sq k4]",
              f"refine ⟨0, {_pt(c, 0)}, {Cpt}, ?_, k3 _ _ _ (by norm_num) (by simp; nlinarith [k2]), "
              "k3 _ _ _ (by norm_num) (by simp; nlinarith [k2]), k3 _ _ _ (by norm_num) (by simp)⟩",
              *_not_collinear_lines(_pt(c, 0), Cpt, "k6", "k1"))
        fp = ()
    else:
        # the longest side and the vertex opposite it: (length, X, vertex, Y) with the side X Y
        far, X, V, Y = max((a, "B", "A", "C"), (b, "C", "B", "A"), (c, "A", "C", "B"), key=lambda r: r[0])
        rest = a + b + c - far
        hp = ()
        flips = f"dist_comm {X} {V}, dist_comm {V} {Y}"
        if far > rest:
            fp = ("rintro ⟨A, B, C, -, h1, h2, h3⟩", f"linarith [dist_triangle {X} {V} {Y}, {flips}]")
        else:
            fp = ("rintro ⟨A, B, C, h1, h2, h3, h4⟩",
                  f"have h5 : dist {X} {V} + dist {V} {Y} = dist {X} {Y} := by",
                  f"  rw [{flips}]",
                  "  linarith",
                  "exact h1 ((dist_add_dist_eq_iff.1 h5).collinear.subset (by simp [Set.insert_subset_iff]))")
    return holds, NO_BINDERS, prop, "not", hp, fp


def _not_collinear_lines(B: str, C: str, name: str, pos: str) -> tuple:
    """Proof lines of `¬ Collinear ℝ {0, B, C}` for the points of a goal, `C`'s second coordinate `y`
    positive (`pos : 0 < y`) and `B` on the first axis away from 0."""
    return ("intro k6",
            f"obtain ⟨v, k7⟩ := (collinear_iff_of_mem (p₀ := (0 : {_E2})) (by simp)).1 k6",
            f"obtain ⟨m, k8⟩ := k7 {B} (by simp)",
            f"obtain ⟨n, k9⟩ := k7 {C} (by simp)",
            f"have e1 := congrArg (fun w : {_E2} => w 0) k8",
            f"have e2 := congrArg (fun w : {_E2} => w 1) k8",
            f"have e3 := congrArg (fun w : {_E2} => w 0) k9",
            f"have e4 := congrArg (fun w : {_E2} => w 1) k9",
            "simp at e1 e2 e3 e4",
            "rcases e2 with e2 | e2",
            "· simp [e2] at e1",
            f"· rw [e2, mul_zero] at e4; linarith [{pos}]")


# ---- the angle bisector theorem (9.9)

_BISECTOR_FIG = (f"(A B C D : {_E2}) (h1 : ¬ Collinear ℝ {{A, B, C}}) (h2 : Sbtw ℝ B D C) "
                 "(h3 : ∠ B A D = ∠ D A C)")


def _bisector_core(k: int) -> tuple:
    """The angle bisector theorem `BD·AC = DC·AB` as `h{k+5}`, from the law of sines in ABD and ADC:
    the angles at D are supplementary (D strictly between B and C), so their sines agree, and the sine
    at D is not 0 because A, D, B are not collinear. Names `h{k}`.. `h{k+6}` are free."""
    h = [f"h{k + i}" for i in range(7)]
    return (f"have {h[0]} : ¬ Collinear ℝ {{A, D, B}} := fun {h[1]} => h1 (collinear_insert_of_mem_affineSpan_pair "
            "(affineSpan_pair_le_of_mem_of_mem h2.wbtw.mem_affineSpan (left_mem_affineSpan_pair ℝ B C) "
            f"({h[1]}.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h2.ne_left)))",
            f"have {h[1]} := EuclideanGeometry.law_sin A D B",
            f"have {h[2]} := EuclideanGeometry.law_sin A D C",
            f"have {h[3]} := EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h2.angle₁₂₃_eq_pi",
            f"rw [show ∠ A D C = π - ∠ A D B by linarith [EuclideanGeometry.angle_comm B D A], Real.sin_pi_sub, "
            f"EuclideanGeometry.angle_comm C A D, ← h3] at {h[2]}",
            f"have {h[4]} : Real.sin (∠ A D B) * (dist D B * dist C A - dist D C * dist B A) = 0 := by "
            f"linear_combination dist C A * {h[1]} - dist B A * {h[2]}",
            f"have {h[5]} : dist B D * dist A C = dist D C * dist A B := by",
            f"  rcases mul_eq_zero.1 {h[4]} with {h[6]} | {h[6]}",
            f"  · exact absurd {h[6]} (EuclideanGeometry.sin_pos_of_not_collinear {h[0]}).ne'",
            "  · rw [dist_comm B D, dist_comm A C, dist_comm A B]",
            "    linarith")


def _bisector_pin(p, q, a, intro: str, use: str) -> str:
    """`u` from a triangle with AB = p, AC = q, BC = a (a strict triangle) and D the foot of the bisector
    from A: A = 0, B = p·(c, s), C = q·(c, −s) with c = cos(A/2), s = sin(A/2), D on the first axis at
    BD : DC = p : q. Facts: `g1` (not collinear), `g2` (Sbtw), `g3` (the equal angles), `dAB`, `dAC`,
    `dBC`, `dBD`, `dDC`."""
    if not (abs(p - q) < a < p + q):
        raise LeanOpError("op_arg_type", f"AB = {p}, AC = {q}, BC = {a} form no triangle")
    c2 = ((p + q) ** 2 - a ** 2) / (4 * p * q)
    P, Q = _par(p), _par(q)
    B, C = f"!₂[{P} * c, {P} * s]", f"!₂[{Q} * c, -({Q} * s)]"
    t = p / (p + q)
    D = f"!₂[2 * {P} * {Q} * c / ({P} + {Q}), 0]"
    E = _E2
    return _lines(
        intro,
        f"  obtain ⟨c, k1, k2⟩ : ∃ c : ℝ, 0 < c ∧ c ^ 2 = {_lit(c2)} := "
        f"⟨√({_lit(c2)}), Real.sqrt_pos.2 (by norm_num), Real.sq_sqrt (by norm_num)⟩",
        f"  obtain ⟨s, k3, k4⟩ : ∃ s : ℝ, 0 < s ∧ s ^ 2 = {_lit(1 - c2)} := "
        f"⟨√({_lit(1 - c2)}), Real.sqrt_pos.2 (by norm_num), Real.sq_sqrt (by norm_num)⟩",
        f"  have k5 : ∀ x y : ℝ, ‖(!₂[x, y] : {E})‖ = √(x ^ 2 + y ^ 2) := by",
        "    intro x y",
        "    simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]",
        f"  have k6 : ∀ x y z w : ℝ, inner ℝ (!₂[x, y] : {E}) !₂[z, w] = x * z + y * w := by",
        "    intro x y z w",
        "    simp [PiLp.inner_apply, Fin.sum_univ_two]",
        "    ring",
        f"  have k7 : ({B} : {E}) ≠ {C} := by",
        "    intro k8",
        f"    have k9 := congrArg (fun v : {E} => v 1) k8",
        "    simp at k9",
        "    nlinarith",
        f"  have k8 : ({D} : {E}) = AffineMap.lineMap {B} {C} ({_lit(t)} : ℝ) := by",
        "    ext i",
        "    fin_cases i <;> simp [AffineMap.lineMap_apply] <;> ring",
        f"  have g1 : ¬ Collinear ℝ {{(0 : {E}), {B}, {C}}} := by",
        "    intro k9",
        f"    obtain ⟨v, k10⟩ := (collinear_iff_of_mem (p₀ := (0 : {E})) (by simp)).1 k9",
        f"    obtain ⟨m, k11⟩ := k10 {B} (by simp)",
        f"    obtain ⟨n, k12⟩ := k10 {C} (by simp)",
        f"    have e1 := congrArg (fun w : {E} => w 0) k11",
        f"    have e2 := congrArg (fun w : {E} => w 1) k11",
        f"    have e3 := congrArg (fun w : {E} => w 0) k12",
        f"    have e4 := congrArg (fun w : {E} => w 1) k12",
        "    simp at e1 e2 e3 e4",
        f"    have e5 : {P} * c * -({Q} * s) - {P} * s * ({Q} * c) = 0 := by",
        "      rw [e1, e2, e3, e4]",
        "      ring",
        "    nlinarith [mul_pos k1 k3]",
        f"  have g2 : Sbtw ℝ ({B} : {E}) {D} {C} := by",
        "    rw [k8]",
        "    exact sbtw_lineMap_iff.2 ⟨k7, by norm_num, by norm_num⟩",
        f"  have g3 : ∠ ({B} : {E}) 0 {D} = ∠ ({D} : {E}) 0 {C} := by",
        "    simp only [EuclideanGeometry.angle, vsub_eq_sub, sub_zero, InnerProductGeometry.angle, k5, k6]",
        "    congr 1",
        f"    rw [show ({P} * c) ^ 2 + ({P} * s) ^ 2 = {P} ^ 2 by nlinarith, "
        f"show ({Q} * c) ^ 2 + (-({Q} * s)) ^ 2 = {Q} ^ 2 by nlinarith, Real.sqrt_sq (by norm_num), "
        f"Real.sqrt_sq (by norm_num), show (2 * {P} * {Q} * c / ({P} + {Q})) ^ 2 + 0 ^ 2 = "
        f"(2 * {P} * {Q} * c / ({P} + {Q})) ^ 2 by ring, Real.sqrt_sq (by positivity)]",
        "    field_simp",
        "    ring",
        f"  have dAB : dist (0 : {E}) {B} = {P} := by",
        f"    rw [dist_comm, dist_zero_right, k5, show ({P} * c) ^ 2 + ({P} * s) ^ 2 = {P} ^ 2 by nlinarith, "
        "Real.sqrt_sq (by norm_num)]",
        f"  have dAC : dist (0 : {E}) {C} = {Q} := by",
        f"    rw [dist_comm, dist_zero_right, k5, show ({Q} * c) ^ 2 + (-({Q} * s)) ^ 2 = {Q} ^ 2 by nlinarith, "
        "Real.sqrt_sq (by norm_num)]",
        f"  have dBC : dist ({B} : {E}) {C} = {_lit(a)} := by",
        "    rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]",
        "    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]",
        "    nlinarith [k2, k4]",
        f"  have dBD : dist ({B} : {E}) {D} = {_lit(a * t)} := by",
        "    rw [k8, dist_left_lineMap, dBC]",
        "    norm_num",
        f"  have dDC : dist ({D} : {E}) {C} = {_lit(a * (1 - t))} := by",
        "    rw [k8, dist_lineMap_right, dBC]",
        "    norm_num",
        use)


def _par(x) -> str:
    """The literal of `x`, in parentheses unless it is an integer (`250 / 3 ^ 2` is `250 / 9`)."""
    t = _lit(x)
    return t if t.lstrip("-").isdigit() else f"{_pa(t)}"


def _bisector_use(facts: str, holes: int) -> str:
    if holes == 1:
        return f"  exact (h _ _ _ _ g1 g2 g3 {facts}).symm.trans (t _ _ _ _ g1 g2 g3 {facts})"
    return _lines(f"  have k13 := h _ _ _ _ g1 g2 g3 {facts}",
                  f"  have k14 := t _ _ _ _ g1 g2 g3 {facts}",
                  "  exact ⟨k13.1.symm.trans k14.1, k13.2.symm.trans k14.2⟩")


@_value_figure("bisector_ratio_split", ("n", "n", "n"), "ℝ ; ℝ",
               "the angle bisector from A splits BC in the ratio AB : AC (law of sines in ABD and ADC); with "
               "AB : AC = m : n and BC given, BD = m·BC/(m + n) and DC = n·BC/(m + n) (question words: angle "
               "bisector, adjacent-side ratio m:n, BC, the two split lengths); refs: m, n, BC")
def _bisector_ratio_split(args, value):
    m, n, a = (_sv(x) for x in args)
    _pos_lengths("bisector_ratio_split", m, n, a)
    sm, sn = _s(args[0]), _s(args[1])
    sig = f"{_BISECTOR_FIG} (h4 : dist A B * {sn} = dist A C * {sm}) (h5 : dist B C = {_s(args[2])})"
    proof = (*_bisector_core(6),
             "have h13 : A ≠ C := fun h14 => h1 (by rw [h14, Set.insert_eq_of_mem (by simp)]; exact collinear_pair ℝ B C)",
             f"have h14 : dist A C * ({sn} * dist B D - {sm} * dist D C) = 0 := by "
             f"linear_combination {sn} * h11 + dist D C * h4",
             "have h15 := h2.wbtw.dist_add_dist",
             "rcases mul_eq_zero.1 h14 with h16 | h16",
             "· exact absurd h16 (dist_pos.2 h13).ne'",
             "· constructor <;> linarith")
    # AB = m·k, AC = n·k with |AC − AB| < BC < AB + AC: the least whole k above BC/(m + n) when it fits
    hi = a / abs(n - m) if m != n else None
    k = _sympy().floor(a / (m + n)) + 1
    if hi is not None and k >= hi:
        k = (a / (m + n) + hi) / 2
    p, q = m * k, n * k
    u = _bisector_pin(p, q, a, "  intro v1 v2 h",
                      _lines("  have d4 : dist (0 : EuclideanSpace ℝ (Fin 2)) "
                             f"!₂[{_par(p)} * c, {_par(p)} * s] * {sn} = dist (0 : EuclideanSpace ℝ (Fin 2)) "
                             f"!₂[{_par(q)} * c, -({_par(q)} * s)] * {sm} := by",
                             "    rw [dAB, dAC]",
                             "    norm_num",
                             _bisector_use("d4 dBC", 2)))
    want = [m * a / (m + n), n * a / (m + n)]
    return _groups(sig), ("dist B D = ", _Hole(1, False), " ∧ dist D C = ", _Hole(2, False)), want, proof, u


@_value_figure("bisector_split", ("n", "n", "n"), "ℝ ; ℝ",
               "the angle bisector theorem with the sides given: BD : DC = AB : AC and BD + DC = BC (question "
               "words: angle bisector AD, AB, AC, BC, find BD and DC); refs: AB, AC, BC")
def _bisector_split(args, value):
    p, q, a = (_sv(x) for x in args)
    _pos_lengths("bisector_split", p, q, a)
    sig = (f"{_BISECTOR_FIG} (h4 : dist A B = {_s(args[0])}) (h5 : dist A C = {_s(args[1])}) "
           f"(h6 : dist B C = {_s(args[2])})")
    proof = (*_bisector_core(7), "rw [h4, h5] at h12", "have h14 := h2.wbtw.dist_add_dist",
             "constructor <;> linarith")
    u = _bisector_pin(p, q, a, "  intro v1 v2 h", _bisector_use("dAB dAC dBC", 2))
    want = [p * a / (p + q), q * a / (p + q)]
    return _groups(sig), ("dist B D = ", _Hole(1, False), " ∧ dist D C = ", _Hole(2, False)), want, proof, u


@_value_figure("bisector_recover_ab", ("n", "n", "n"), "ℝ",
               "the angle bisector theorem BD·AC = DC·AB solved for AB (question words: angle bisector AD, BD, DC, "
               "AC, find AB); refs: BD, DC, AC")
def _bisector_recover_ab(args, value):
    r, s_, q = (_sv(x) for x in args)
    _pos_lengths("bisector_recover_ab", r, s_, q)
    sig = (f"{_BISECTOR_FIG} (h4 : dist B D = {_s(args[0])}) (h5 : dist D C = {_s(args[1])}) "
           f"(h6 : dist A C = {_s(args[2])})")
    proof = (*_bisector_core(7), "rw [h4, h5, h6] at h12", "linarith")
    p = r * q / s_
    u = _bisector_pin(p, q, r + s_, "  intro v1 h", _bisector_use("dBD dDC dAC", 1))
    return _groups(sig), ("dist A B = ", _Hole(1, False)), p, proof, u


@_value_figure("bisector_recover_ac", ("n", "n", "n"), "ℝ",
               "the angle bisector theorem BD·AC = DC·AB solved for AC (question words: angle bisector AD, BD, DC, "
               "AB, find AC); refs: BD, DC, AB")
def _bisector_recover_ac(args, value):
    r, s_, p = (_sv(x) for x in args)
    _pos_lengths("bisector_recover_ac", r, s_, p)
    sig = (f"{_BISECTOR_FIG} (h4 : dist B D = {_s(args[0])}) (h5 : dist D C = {_s(args[1])}) "
           f"(h6 : dist A B = {_s(args[2])})")
    proof = (*_bisector_core(7), "rw [h4, h5, h6] at h12", "linarith")
    q = s_ * p / r
    u = _bisector_pin(p, q, r + s_, "  intro v1 h", _bisector_use("dBD dDC dAB", 1))
    return _groups(sig), ("dist A C = ", _Hole(1, False)), q, proof, u


@_value_figure("bisector_isosceles_split", ("n",), "ℝ ; ℝ",
               "in an isosceles triangle the bisector from the apex meets the base at its midpoint: the cosine rule "
               "in ABD and ADC gives BD = DC (question words: AB = AC, angle bisector AD meets BC, find BD and DC); "
               "refs: BC")
def _bisector_isosceles_split(args, value):
    a = _sv(args[0])
    _pos_lengths("bisector_isosceles_split", a)
    sig = (f"(A B C D : {_E2}) (h1 : dist A B = dist A C) (h2 : ∠ B A D = ∠ D A C) (h3 : Sbtw ℝ B D C) "
           f"(h4 : dist B C = {_s(args[0])})")
    proof = ("have h5 := EuclideanGeometry.law_cos B A D",
             "have h6 := EuclideanGeometry.law_cos D A C",
             "rw [dist_comm B A, h1, h2] at h5",
             "rw [dist_comm C A] at h6",
             "have h7 : dist B D = dist D C := by nlinarith [dist_nonneg (x := B) (y := D), dist_nonneg (x := D) (y := C)]",
             "have h8 := h3.wbtw.dist_add_dist",
             "constructor <;> linarith")
    hb = _lit(a / 2)
    E = _E2
    u = _lines("  intro v1 v2 h",
               f"  have k1 : dist (!₂[0, 1] : {E}) !₂[-{hb}, 0] = dist (!₂[0, 1] : {E}) !₂[{hb}, 0] := by",
               "    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
               f"  have k2 : ∠ (!₂[-{hb}, 0] : {E}) !₂[0, 1] 0 = ∠ (0 : {E}) !₂[0, 1] !₂[{hb}, 0] := by",
               "    unfold EuclideanGeometry.angle InnerProductGeometry.angle",
               "    norm_num [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]",
               f"  have k3 : Sbtw ℝ (!₂[-{hb}, 0] : {E}) 0 !₂[{hb}, 0] := by",
               "    refine ⟨⟨1 / 2, ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩, "
               f"?_, ?_⟩ <;> intro k5 <;> have k6 := congrArg (fun v : {E} => v 0) k5 <;> norm_num at k6",
               f"  have k4 : dist (!₂[-{hb}, 0] : {E}) !₂[{hb}, 0] = {_lit(a)} := by {_NORM_DIST}",
               "  have k5 := h _ _ _ _ k1 k2 k3 k4",
               "  have k6 := t _ _ _ _ k1 k2 k3 k4",
               "  exact ⟨k5.1.symm.trans k6.1, k5.2.symm.trans k6.2⟩")
    return (_groups(sig), ("dist B D = ", _Hole(1, False), " ∧ dist D C = ", _Hole(2, False)), [a / 2, a / 2],
            proof, u)


@_value_figure("segment_sum", ("n", "n"), "ℝ",
               "D strictly between B and C splits BC into BD + DC (`Wbtw.dist_add_dist`; question words: a cevian "
               "or bisector cuts BC into two parts, the whole side BC); refs: BD, DC")
def _segment_sum(args, value):
    m, n = (_sv(x) for x in args)
    _pos_lengths("segment_sum", m, n)
    sig = f"(B C D : {_E2}) (h1 : Sbtw ℝ B D C) (h2 : dist B D = {_s(args[0])}) (h3 : dist D C = {_s(args[1])})"
    E = _E2
    C = _pt(m + n, 0)
    u = _lines("  intro v1 h",
               f"  have k1 : Sbtw ℝ (0 : {E}) {_pt(m, 0)} {C} := by",
               f"    refine ⟨⟨{_lit(m / (m + n))}, ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> "
               f"norm_num [AffineMap.lineMap_apply]⟩, ?_, ?_⟩ <;> intro k5 <;> "
               f"have k6 := congrArg (fun v : {E} => v 0) k5 <;> norm_num at k6",
               _have_dist("k2", "0", _pt(m, 0), m),
               _have_dist("k3", _pt(m, 0), C, n),
               "  exact (h _ _ _ k1 k2 k3).symm.trans (t _ _ _ k1 k2 k3)")
    return (_groups(sig), ("dist B C = ", _Hole(1, False)), m + n,
            ("rw [← h1.wbtw.dist_add_dist, h2, h3]", "norm_num"), u)


@_verdict_op("bisector_verdict", ("n", "n", "n", "n"), "valid angle bisector", "reject claim",
             "a cevian AD with BD, DC of a triangle with sides AB, AC can bisect the angle at A exactly when "
             "BD : DC = AB : AC: `valid` builds the triangle and its bisector, `reject` applies the angle bisector "
             "theorem (question words: cevian AD splits BC as BD, DC, AB, AC, whether AD can bisect angle A); "
             "refs: BD, DC, AB, AC")
def _bisector_verdict(args):
    r, s_, p, q = (_sv(x) for x in args)
    _pos_lengths("bisector_verdict", r, s_, p, q)
    a = r + s_
    if not abs(p - q) < a < p + q:
        raise LeanOpError("op_arg_type", f"bisector_verdict: AB = {p}, AC = {q}, BC = {a} form no triangle")
    sr, ss, sp, sq = (_s(x) for x in args)
    prop = Term(f"∃ A B C D : {_E2}, ¬ Collinear ℝ {{A, B, C}} ∧ Sbtw ℝ B D C ∧ ∠ B A D = ∠ D A C ∧ "
                f"dist A B = {sp} ∧ dist A C = {sq} ∧ dist B D = {sr} ∧ dist D C = {ss}", BINDER)
    holds = r * q == s_ * p
    if holds:
        pin = _bisector_pin(p, q, a, "", f"  exact ⟨0, _, _, _, g1, g2, g3, dAB, dAC, dBD, dDC⟩")
        hp = tuple(ln[2:] for ln in pin.split("\n") if ln)
        fp = ()
    else:
        hp = ()
        # `Real.pi`, not `π`: the valid proof writes no π, and the `open` line is a function of the lane (L48)
        fp = ("rintro ⟨A, B, C, D, h1, h2, h3, h4, h5, h6, h7⟩", *(ln.replace("π", "Real.pi") for ln in _bisector_core(8)),
              "rw [h4, h5, h6, h7] at h13", "norm_num at h13")
    return holds, NO_BINDERS, prop, "not", hp, fp


# ---- arcs (10.1-10.3, 10.8): oriented central angles on a circle
#
# Mathlib measures no arc. An arc is the oriented central angle `o.oangle (A -ᵥ s.center) (C -ᵥ s.center)`
# for an orientation `o` of the plane, so "arc AC" is the arc from A to C in the direction of `o`. A given arc
# is a hypothesis `o.oangle … = ↑θ`; an arc asked for is the representative in [0, 2π) of that angle,
# `toIcoMod Real.two_pi_pos 0 (o.oangle …).toReal`. Which arc an angle intercepts is a sign hypothesis
# (`(o.oangle (A -ᵥ B) (C -ᵥ B)).sign = 1`: B lies on the other arc). The orientation is a binder, so the
# statement holds for both orientations, never one chosen. `u` builds the figure on the unit circle from
# rotations of `v = !₂[1, 0]` (`_CIRCLE_KIT`: chords, central and inscribed angles of rotated points).

_OFIG = (f"[Fact (Module.finrank ℝ {_pa(_E2)} = 2)] (o : Orientation ℝ {_pa(_E2)} (Fin 2)) "
         f"(s : EuclideanGeometry.Sphere {_pa(_E2)})")
_OPI = "linarith [Real.pi_pos]"


def _circle_kit(given_o: bool, ind: str = "  ") -> str:
    """Lines that build the unit-circle kit: `v`, `K1` (a chord as a rotated vector), `K2` (the oriented
    angle between rotated vectors), `K3` (rotated points lie on the unit circle), `K4` (the inscribed
    oriented angle at a rotated point), `K5` (distinct rotated points), `S` (sine positivity) and `SG`
    (the sign of an angle in (0, π))."""
    E = _E2
    head = () if given_o else (
        f"have i1 : Fact (Module.finrank ℝ {_pa(E)} = 2) := ⟨finrank_euclideanSpace_fin⟩",
        f"obtain ⟨o⟩ : Nonempty (Orientation ℝ {_pa(E)} (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩")
    lines = (
        *head,
        f"letI : Module.Oriented ℝ {_pa(E)} (Fin 2) := ⟨o⟩",
        f"set v : {E} := !₂[1, 0]",
        "have k1 : v ≠ 0 := by",
        "  intro k",
        f"  have k2 := congrArg (fun w : {E} => w 0) k",
        "  simp [v] at k2",
        "have k2 : ‖v‖ = 1 := by simp [v, EuclideanSpace.norm_eq]",
        "have K1 : ∀ a b : ℝ, o.rotation (↑b) v - o.rotation (↑a) v = "
        "(2 * Real.sin ((b - a) / 2)) • o.rotation (↑((a + b) / 2 + π / 2)) v := by",
        "  intro a b",
        "  obtain ⟨m, d, rfl, rfl⟩ : ∃ m d : ℝ, a = m - d ∧ b = m + d := ⟨(a + b) / 2, (b - a) / 2, by ring, by ring⟩",
        "  rw [show (m + d - (m - d)) / 2 = d by ring, show (m - d + (m + d)) / 2 = m by ring]",
        "  simp only [o.rotation_apply, Real.Angle.cos_coe, Real.Angle.sin_coe, Real.cos_add, Real.cos_sub, "
        "Real.sin_add, Real.sin_sub, Real.cos_pi_div_two, Real.sin_pi_div_two]",
        "  module",
        "have K2 : ∀ a b : ℝ, o.oangle (o.rotation (↑a) v) (o.rotation (↑b) v) = ↑(b - a) := by",
        "  intro a b",
        "  rw [o.oangle_rotation_left (by simpa using k1) (by simpa using k1), o.oangle_rotation_right k1 "
        "(by simpa using k1), o.oangle_self, zero_add, ← Real.Angle.coe_sub]",
        f"have K3 : ∀ a : ℝ, o.rotation (↑a) v ∈ EuclideanGeometry.Sphere.mk (0 : {E}) 1 := by",
        "  intro a",
        "  rw [EuclideanGeometry.mem_sphere, dist_zero_right, LinearIsometryEquiv.norm_map, k2]",
        "have K4 : ∀ a p r : ℝ, 0 < Real.sin ((p - a) / 2) → 0 < Real.sin ((r - a) / 2) → "
        "o.oangle (o.rotation (↑p) v -ᵥ o.rotation (↑a) v) (o.rotation (↑r) v -ᵥ o.rotation (↑a) v) = ↑((r - p) / 2) := by",
        "  intro a p r k3 k4",
        "  rw [vsub_eq_sub, vsub_eq_sub, K1, K1, o.oangle_smul_left_of_pos _ _ (by linarith), "
        "o.oangle_smul_right_of_pos _ _ (by linarith), K2]",
        "  congr 1",
        "  ring",
        "have K5 : ∀ a b : ℝ, 0 < Real.sin ((b - a) / 2) → o.rotation (↑b) v ≠ o.rotation (↑a) v := by",
        "  intro a b k3 k4",
        "  have k5 := K1 a b",
        "  rw [k4, sub_self, eq_comm, smul_eq_zero] at k5",
        "  rcases k5 with k5 | k5",
        "  · linarith",
        "  · exact k1 ((LinearIsometryEquiv.map_eq_zero_iff _).1 k5)",
        "have S : ∀ x : ℝ, 0 < x → x < π → 0 < Real.sin x := fun _ => Real.sin_pos_of_pos_of_lt_pi",
        "have SG : ∀ x : ℝ, 0 < x → x < π → (↑x : Real.Angle).sign = 1 := by",
        "  intro x k3 k4",
        "  apply Real.Angle.toReal_mem_Ioo_iff_sign_pos.1",
        "  rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, k4.le⟩]",
        "  exact ⟨k3, k4⟩")
    return "\n".join(ind + ln for ln in lines)


_SPOS = f"(S _ (by {_OPI}) (by {_OPI}))"


def _rot(x: str) -> str:
    return f"o.rotation (↑({x} : ℝ)) v"


def _answer_parts(deg: bool, lhs: str) -> tuple:
    return (lhs, _Hole(1, False), " * π / 180") if deg else (lhs, _Hole(1, False))


def _answer_value(deg: bool, r):
    """r·π as the answer: the degree number when `deg`, else the radian value."""
    sp = _sympy()
    return r * 180 if deg else r * sp.pi


def _close_u(deg: bool, facts: str) -> str:
    """The last lines of `u`: `h` and `t` at the figure; a degree hole `v1 * π / 180` cancels π."""
    both = f"(h {facts}).symm.trans (t {facts})"
    if not deg:
        return f"  exact {both}"
    return _lines(f"  have m20 := {both}", "  exact mul_right_cancel₀ Real.pi_ne_zero (by linarith)")


def _forms_of(*srcs) -> tuple:
    return tuple(p for src in srcs for p in (("m",) if src == "m" else ("n",) * _ANGLE_FORMS[src][0]))


def _split_args(srcs: tuple, args: list) -> list:
    out, i = [], 0
    for src in srcs:
        k = 1 if src == "m" else _ANGLE_FORMS[src][0]
        out.append(_angle(src, args[i:i + k]))
        i += k
    return out


_INSCRIBED_FIG = (f"{_OFIG} (A B C : {_E2}) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : B ≠ A) (h5 : B ≠ C)")
_INSCRIBED_SIGN = "(o.oangle (A -ᵥ B) (C -ᵥ B)).sign = 1"
_ARC_AC = "o.oangle (A -ᵥ s.center) (C -ᵥ s.center)"


def _half_angle_proof(arc: str, two_lemma: str, close: bool, ang: str = "∡ A B C", ne: str = "h4.symm h5.symm",
                      key: str = "h8", n: int = 9, sign: str = "h7") -> tuple:
    """From `key : ↑arc = 2 • ang` (set up by `two_lemma` lines) and the sign hypothesis `h7`: the
    unoriented angle `ang` names is arc / 2 (0 < arc < 2π). `close` adds the step that turns arc / 2
    into the stated answer. `ne` proves the two arms differ from the vertex; `sign` names the sign
    hypothesis; names from `h{n}` are free."""
    a, b, c = (f"h{n + i}" for i in range(3))
    return (*two_lemma.split("\n"),
            f"rw [show ({arc} : ℝ) = (2 : ℤ) • ({arc} / 2) by simp only [zsmul_eq_mul]; push_cast; ring, "
            f"Real.Angle.coe_zsmul] at {key}",
            f"have {a} : (↑({arc} / 2) : Real.Angle).sign = 1 := Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 "
            f"(by rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by {_OPI}, by {_OPI}⟩]; exact ⟨by {_OPI}, by {_OPI}⟩)",
            f"rcases Real.Angle.two_zsmul_eq_iff.1 {key}.symm with {b} | {b}",
            f"· rw [EuclideanGeometry.angle_eq_abs_oangle_toReal {ne}, {b}]",
            f"  exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by {_OPI}, by {_OPI}⟩)" + (".trans (by ring)" if close else ""),
            f"· have {c} : {_pa(ang)}.sign = 1 := {sign}",
            f"  rw [{b}, Real.Angle.sign_add_pi, {a}] at {c}",
            f"  exact absurd {c} (by decide +kernel)")


def _inscribed_two(arc: str) -> str:
    return _lines("letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩",
                  f"have h8 : (↑{_pa(arc)} : Real.Angle) = (2 : ℤ) • ∡ A B C := "
                  "h6 ▸ EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h4 h5")


def _inscribed_config(arc: str) -> tuple:
    """(lines, names) of the unit-circle figure A = rot 0, B = rot (arc/2 − π), C = rot arc: m1-m5 the
    memberships and distinctness, `mA`/`mC` the points; the arc and the sign come from K2 and K4."""
    b = f"{arc} / 2 - π"
    lines = (f"have m1 := K3 0", f"have m2 := K3 {_pa(b)}", f"have m3 := K3 {_pa(arc)}",
             f"have m4 := (K5 {_pa(b)} 0 {_SPOS}).symm",
             f"have m5 := (K5 {_pa(b)} {_pa(arc)} {_SPOS}).symm",
             f"have m6 : o.oangle ({_rot('0')} -ᵥ (EuclideanGeometry.Sphere.mk (0 : {_E2}) 1).center) "
             f"({_rot(arc)} -ᵥ (EuclideanGeometry.Sphere.mk (0 : {_E2}) 1).center) = ↑{_pa(arc)} := by",
             "  simp only [vsub_eq_sub, sub_zero]",
             "  rw [K2]",
             "  congr 1",
             "  ring",
             f"have m7 : (o.oangle ({_rot('0')} -ᵥ {_rot(b)}) ({_rot(arc)} -ᵥ {_rot(b)})).sign = 1 := by",
             f"  rw [K4 _ _ _ {_SPOS} {_SPOS}]",
             f"  exact SG _ (by {_OPI}) (by {_OPI})")
    return lines


def _register_inscribed() -> None:
    for src in ("deg", "pi", "pi_n", "kpi_n"):
        deg = src == "deg"

        def angle_build(args, value, src=src, deg=deg):
            (a,) = _split_args((src,), list(args))
            if not 0 < a.r < 2:
                raise LeanOpError("op_arg_type", f"inscribed angle: the arc {a.text} is not in (0, 2π)")
            arc = a.text
            want = _answer_value(deg, Fraction(a.r) / 2)
            sig = f"{_INSCRIBED_FIG} (h6 : {_ARC_AC} = ↑{_pa(arc)}) (h7 : {_INSCRIBED_SIGN})"
            proof = _half_angle_proof(arc, _inscribed_two(arc), True)
            u = _lines("  intro v1 h", _circle_kit(False),
                       *("  " + ln for ln in _lines(*_inscribed_config(arc)).split("\n")),
                       _close_u(deg, "o _ _ _ _ m1 m2 m3 m4 m5 m6 m7"))
            _agree("inscribed_angle", _exact(want), value)
            st = _statement("value", "eq", _binders(tuple(_groups(sig))), _answer_parts(deg, "∠ A B C = "),
                            _one(value), "ℝ")
            return LeanBuilt(st, proof, uniqueness_proof=u)

        _lean_op(f"inscribed_angle_{src}", _forms_of(src), LANE_TYPED, "ℝ",
                 "the inscribed angle theorem `Sphere.oangle_center_eq_two_zsmul_oangle`: twice the oriented "
                 "inscribed angle is the central angle, and the sign hypothesis picks the half in (0, π) (question "
                 "words: inscribed angle ABC intercepts arc AC, its measure); refs: the arc")(angle_build)

        def arc_build(args, value, src=src, deg=deg):
            (a,) = _split_args((src,), list(args))
            if not 0 < a.r < 1:
                raise LeanOpError("op_arg_type", f"inscribed arc: the angle {a.text} is not in (0, π)")
            ang = a.text
            want = _answer_value(deg, 2 * Fraction(a.r))
            sig = f"{_INSCRIBED_FIG} (h6 : ∠ A B C = {ang}) (h7 : {_INSCRIBED_SIGN})"
            proof = ("letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩",
                     f"have h8 : {_ARC_AC} = ↑((2 : ℤ) • {_pa(ang)}) := by",
                     "  rw [Real.Angle.coe_zsmul, ← h6, ← EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h7]",
                     "  exact EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h4 h5",
                     "rw [h8, toIcoMod_eq_iff]",
                     "obtain ⟨k, h9⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 "
                     f"(Real.Angle.coe_toReal (↑((2 : ℤ) • {_pa(ang)}) : Real.Angle))",
                     f"refine ⟨⟨by positivity, by {_OPI}⟩, k, ?_⟩",
                     "simp only [zsmul_eq_mul] at h9 ⊢",
                     "push_cast at h9 ⊢",
                     "linarith")
            arc = f"2 * {_pa(ang)}"
            cfg = _inscribed_config(arc)
            b = f"{arc} / 2 - π"
            u = _lines("  intro v1 h", _circle_kit(False),
                       *("  " + ln for ln in _lines(*cfg).split("\n")),
                       f"  have m8 : ∠ ({_rot('0')}) ({_rot(b)}) ({_rot(arc)}) = {ang} := by",
                       f"    have m9 : ∡ ({_rot('0')}) ({_rot(b)}) ({_rot(arc)}) = ↑(({arc} - 0) / 2) := "
                       f"K4 _ _ _ {_SPOS} {_SPOS}",
                       f"    rw [EuclideanGeometry.angle_eq_abs_oangle_toReal (K5 {_pa(b)} 0 {_SPOS}) (K5 {_pa(b)} {_pa(arc)} {_SPOS}), "
                       f"m9, Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by {_OPI}, by {_OPI}⟩]",
                       "    ring",
                       _close_u(deg, "o _ _ _ _ m1 m2 m3 m4 m5 m8 m7"))
            _agree("inscribed_arc", _exact(want), value)
            st = _statement("value", "eq", _binders(tuple(_groups(sig))),
                            _answer_parts(deg, f"toIcoMod Real.two_pi_pos 0 {_pa(_ARC_AC)}.toReal = "), _one(value), "ℝ")
            return LeanBuilt(st, proof, uniqueness_proof=u)

        if src != "pi":
            _lean_op(f"inscribed_arc_{src}", _forms_of(src), LANE_TYPED, "ℝ",
                     "the inscribed angle theorem read backwards: the central angle is twice the inscribed angle, "
                     "and the arc is its representative in [0, 2π) (question words: inscribed angle ABC, the arc AC "
                     "it intercepts); refs: the angle")(arc_build)


_register_inscribed()


_ORIENTED_BINDERS = (NO_BINDERS.inst(f"Fact (Module.finrank ℝ {_pa(_E2)} = 2)")
                     .data("o", f"Orientation ℝ {_pa(_E2)} (Fin 2)"))
_ORIENTED_WITNESS = ("exact ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation, finrank_euclideanSpace_fin⟩",)


def _top(block: str) -> tuple:
    """The lines of a two-space-indented block as top-level proof lines."""
    return tuple(ln[2:] if ln.startswith("  ") else ln for ln in block.split("\n") if ln)


def _register_inscribed_verdict() -> None:
    pairs = (("deg", "deg"), ("kpi_n", "pi_n"))
    for arc_src, ang_src in pairs:
        name = f"inscribed_angle_verdict_{arc_src}_{ang_src}"

        def fn(args, arc_src=arc_src, ang_src=ang_src, name=name):
            a, g = _split_args((arc_src, ang_src), args)
            if not 0 < a.r < 2 or not 0 < g.r < 1:
                raise LeanOpError("op_arg_type", f"{name}: arc {a.text} or angle {g.text} out of range")
            arc, ang = a.text, g.text
            prop = Term(f"∃ (s : EuclideanGeometry.Sphere {_pa(_E2)}) (A B C : {_E2}), A ∈ s ∧ B ∈ s ∧ C ∈ s ∧ "
                        f"B ≠ A ∧ B ≠ C ∧ {_ARC_AC} = ↑{_pa(arc)} ∧ {_INSCRIBED_SIGN} ∧ ∠ A B C = {ang}", BINDER)
            b = f"{arc} / 2 - π"
            hp = (*_top(_circle_kit(True)), *_inscribed_config(arc),
                  f"refine ⟨EuclideanGeometry.Sphere.mk 0 1, _, _, _, m1, m2, m3, m4, m5, m6, m7, ?_⟩",
                  f"have m9 : ∡ ({_rot('0')}) ({_rot(b)}) ({_rot(arc)}) = ↑(({arc} - 0) / 2) := K4 _ _ _ {_SPOS} {_SPOS}",
                  f"rw [EuclideanGeometry.angle_eq_abs_oangle_toReal (K5 {_pa(b)} 0 {_SPOS}) (K5 {_pa(b)} {_pa(arc)} {_SPOS}), m9]",
                  f"exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by {_OPI}, by {_OPI}⟩).trans (by ring)")
            core = _half_angle_proof(arc, _inscribed_two(arc), False)
            fp = ("rintro ⟨s, A, B, C, h1, h2, h3, h4, h5, h6, h7, h12⟩",
                  f"have h13 : ∠ A B C = {arc} / 2 := by",
                  *("  " + ln for ln in core),
                  "rw [h13] at h12",
                  f"{_OPI}")
            holds = 2 * g.r == a.r
            return holds, _ORIENTED_BINDERS, prop, "not", hp, fp, _ORIENTED_WITNESS

        _verdict_op(name, _forms_of(arc_src, ang_src), "valid inscribed angle", "reject inscribed-angle claim",
                    "an inscribed angle is half its arc (`Sphere.oangle_center_eq_two_zsmul_oangle`): `valid` "
                    "builds the circle, the arc and the angle; `reject` computes the angle from the arc (question "
                    "words: arc AC, inscribed angle ABC, whether they match); refs: the arc, the angle")(fn)


_register_inscribed_verdict()


# ---- the tangent-chord angle (10.3): twice the angle between a tangent and a chord is the arc

_TANGENT_FIG = (f"{_OFIG} (A B T : {_E2}) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : s.IsTangentAt A line[ℝ, A, T]) "
                "(h4 : B ≠ A) (h5 : T ≠ A)")
_TANGENT_SIGN = "(o.oangle (T -ᵥ A) (B -ᵥ A)).sign = 1"
_ARC_AB = "o.oangle (A -ᵥ s.center) (B -ᵥ s.center)"

def _tangent_chord(tg: str, ch: str, ln: str, h_tg: str, h_ch: str, h_tan: str, h_ch_tg: str, h_ln_tg: str,
                   n: int) -> tuple:
    """Lines that end in `h{n+4} : ∡ tg s.center ch = 2 • ∡ ln tg ch` (`tg` the tangency point, `ch` the other
    end of the chord, `ln` a point of the tangent line): the tangent is perpendicular to the radius
    (2•∡ ln tg O = π), the base angle of the isosceles triangle O tg ch is (π − ∡ ch O tg)/2, and
    ∡ ln tg ch = ∡ ln tg O + ∡ O tg ch. `h_ch_tg : ch ≠ tg`, `h_ln_tg : ln ≠ tg`."""
    a, b, c, d, e = (f"h{n + i}" for i in range(5))
    return (
        "letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩",
        f"have {a} : s.center ≠ {tg} := fun {b} => {h_ch_tg} (by rw [EuclideanGeometry.mem_sphere, ← {b}, dist_self] at {h_tg}; "
        f"rwa [EuclideanGeometry.mem_sphere, ← {h_tg}, dist_eq_zero, {b}] at {h_ch})",
        f"have {b} : (2 : ℤ) • ∡ {ln} {tg} s.center = ↑π := by",
        f"  have {c} := {h_tan}.inner_left_eq_zero_of_mem (right_mem_affineSpan_pair ℝ {tg} {ln})",
        f"  rw [← neg_vsub_eq_vsub_rev s.center {tg}, inner_neg_right, neg_eq_zero] at {c}",
        f"  rcases o.eq_zero_or_oangle_eq_iff_inner_eq_zero.2 {c} with {d} | {d} | {d} | {d}",
        f"  · exact absurd (vsub_eq_zero_iff_eq.1 {d}) {h_ln_tg}",
        f"  · exact absurd (vsub_eq_zero_iff_eq.1 {d}) {a}",
        f"  · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inl {d})",
        f"  · exact Real.Angle.two_zsmul_eq_pi_iff.2 (Or.inr {d})",
        f"have {c} := EuclideanGeometry.Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left {h_ch} {h_tg} {h_ch_tg}",
        f"have {d} := EuclideanGeometry.oangle_add {h_ln_tg} {a} {h_ch_tg}",
        f"have {e} : ∡ {tg} s.center {ch} = (2 : ℤ) • ∡ {ln} {tg} {ch} := by",
        f"  rw [← {d}, smul_add, {b}, show (2 : ℤ) • ∡ s.center {tg} {ch} = ↑π - ∡ {ch} s.center {tg} by rw [{c}]; abel, "
        f"EuclideanGeometry.oangle_rev {tg} s.center {ch}, sub_neg_eq_add, ← add_assoc, Real.Angle.coe_pi_add_coe_pi, zero_add]")


# `h12 : ∡ A s.center B = 2 • ∡ T A B` for the 10.3 figure.
_TANGENT_CHORD = _tangent_chord("A", "B", "T", "h1", "h2", "h3", "h4", "h5", 8)


def _tangent_config(arc: str) -> tuple:
    """A = rot 0, B = rot arc, T = A + rot (π/2) v on the unit circle: m1, m2 memberships, m3 tangency,
    m4 B ≠ A, m5 T ≠ A, m6 the arc, m7 the sign."""
    A, B = _rot("0"), _rot(arc)
    T = f"{A} + {_rot('π / 2')}"
    E = _E2
    return (f"have m1 := K3 0",
            f"have m2 := K3 {_pa(arc)}",
            f"have m0 : {T} -ᵥ {A} = {_rot('π / 2')} := by rw [vsub_eq_sub, add_sub_cancel_left]",
            f"have m3 : (EuclideanGeometry.Sphere.mk (0 : {E}) 1).IsTangentAt {_pa(A)} line[ℝ, {A}, {T}] := by",
            "  refine EuclideanGeometry.Sphere.IsTangentAt_of_angle_eq_pi_div_two ?_ m1",
            "  rw [EuclideanGeometry.angle, m0, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]",
            "  simp only [vsub_eq_sub, zero_sub, inner_neg_right, neg_eq_zero]",
            "  rw [Real.Angle.coe_zero, o.rotation_zero, LinearIsometryEquiv.coe_refl, id_eq, o.rotation_pi_div_two]",
            "  exact o.inner_rightAngleRotation_self v",
            f"have m4 := K5 0 {_pa(arc)} {_SPOS}",
            f"have m5 : {T} ≠ {A} := by",
            "  intro m8",
            "  rw [← sub_eq_zero, add_sub_cancel_left] at m8",
            "  exact k1 ((LinearIsometryEquiv.map_eq_zero_iff _).1 m8)",
            f"have m6 : o.oangle ({A} -ᵥ (EuclideanGeometry.Sphere.mk (0 : {E}) 1).center) "
            f"({B} -ᵥ (EuclideanGeometry.Sphere.mk (0 : {E}) 1).center) = ↑{_pa(arc)} := by",
            "  simp only [vsub_eq_sub, sub_zero]",
            "  rw [K2]",
            "  congr 1",
            "  ring",
            f"have m9 : o.oangle ({T} -ᵥ {A}) ({B} -ᵥ {A}) = ↑({arc} / 2) := by",
            f"  rw [m0, vsub_eq_sub, K1, o.oangle_smul_right_of_pos _ _ (by linarith [S (({arc} - 0) / 2) "
            f"(by {_OPI}) (by {_OPI})]), K2]",
            "  congr 1",
            "  ring",
            "have m7 : (o.oangle (" + T + " -ᵥ " + A + ") (" + B + " -ᵥ " + A + ")).sign = 1 := by",
            f"  rw [m9]",
            f"  exact SG _ (by {_OPI}) (by {_OPI})")


def _register_tangent_chord() -> None:
    for src in ("deg", "pi_n", "kpi_n"):
        deg = src == "deg"

        def angle_build(args, value, src=src, deg=deg):
            (a,) = _split_args((src,), list(args))
            if not 0 < a.r < 2:
                raise LeanOpError("op_arg_type", f"tangent-chord angle: the arc {a.text} is not in (0, 2π)")
            arc = a.text
            want = _answer_value(deg, Fraction(a.r) / 2)
            sig = f"{_TANGENT_FIG} (h6 : {_ARC_AB} = ↑{_pa(arc)}) (h7 : {_TANGENT_SIGN})"
            two = _lines(*_TANGENT_CHORD, f"have h13 : (↑{_pa(arc)} : Real.Angle) = (2 : ℤ) • ∡ T A B := h6 ▸ h12")
            proof = _half_angle_proof(arc, two, True, "∡ T A B", "h5 h4", "h13", 14)
            u = _lines("  intro v1 h", _circle_kit(False), *("  " + ln for ln in _tangent_config(arc)),
                       _close_u(deg, "o _ _ _ _ m1 m2 m3 m4 m5 m6 m7"))
            _agree("tangent_chord_angle", _exact(want), value)
            st = _statement("value", "eq", _binders(tuple(_groups(sig))), _answer_parts(deg, "∠ T A B = "),
                            _one(value), "ℝ")
            return LeanBuilt(st, proof, uniqueness_proof=u)

        _lean_op(f"tangent_chord_angle_{src}", _forms_of(src), LANE_TYPED, "ℝ",
                 "the tangent-chord angle is half the arc it cuts off: the tangent is perpendicular to the radius "
                 "(`IsTangentAt.inner_left_eq_zero_of_mem`) and the base angle of the isosceles triangle is "
                 "`Sphere.oangle_eq_pi_sub_two_zsmul_oangle_center_left` (question words: tangent at A, chord AB, "
                 "arc AB, the tangent-chord angle); refs: the arc")(angle_build)

        def arc_build(args, value, src=src, deg=deg):
            (a,) = _split_args((src,), list(args))
            if not 0 < a.r < 1:
                raise LeanOpError("op_arg_type", f"tangent-chord arc: the angle {a.text} is not in (0, π)")
            ang = a.text
            want = _answer_value(deg, 2 * Fraction(a.r))
            sig = f"{_TANGENT_FIG} (h6 : ∠ T A B = {ang}) (h7 : {_TANGENT_SIGN})"
            proof = (*_TANGENT_CHORD,
                     f"have h13 : {_ARC_AB} = ↑((2 : ℤ) • {_pa(ang)}) := by",
                     "  rw [Real.Angle.coe_zsmul, ← h6, ← EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h7]",
                     "  exact h12",
                     "rw [h13, toIcoMod_eq_iff]",
                     "obtain ⟨k, h14⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 "
                     f"(Real.Angle.coe_toReal (↑((2 : ℤ) • {_pa(ang)}) : Real.Angle))",
                     f"refine ⟨⟨by positivity, by {_OPI}⟩, k, ?_⟩",
                     "simp only [zsmul_eq_mul] at h14 ⊢",
                     "push_cast at h14 ⊢",
                     "linarith")
            arc = f"2 * {_pa(ang)}"
            A, B = _rot("0"), _rot(arc)
            T = f"{A} + {_rot('π / 2')}"
            u = _lines("  intro v1 h", _circle_kit(False), *("  " + ln for ln in _tangent_config(arc)),
                       f"  have m8 : ∠ {_pa(T)} {_pa(A)} {_pa(B)} = {ang} := by",
                       f"    have m10 : ∡ {_pa(T)} {_pa(A)} {_pa(B)} = ↑({arc} / 2) := m9",
                       f"    rw [EuclideanGeometry.angle_eq_abs_oangle_toReal m5 m4, m10]",
                       f"    exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by {_OPI}, by {_OPI}⟩).trans (by ring)",
                       _close_u(deg, "o _ _ _ _ m1 m2 m3 m4 m5 m8 m7"))
            _agree("tangent_chord_arc", _exact(want), value)
            st = _statement("value", "eq", _binders(tuple(_groups(sig))),
                            _answer_parts(deg, f"toIcoMod Real.two_pi_pos 0 {_pa(_ARC_AB)}.toReal = "), _one(value), "ℝ")
            return LeanBuilt(st, proof, uniqueness_proof=u)

        _lean_op(f"tangent_chord_arc_{src}", _forms_of(src), LANE_TYPED, "ℝ",
                 "the tangent-chord angle read backwards: the arc AB is twice the angle between the tangent at A "
                 "and the chord AB (question words: tangent at A, chord AB, the angle, the intercepted arc); refs: "
                 "the angle")(arc_build)


_register_tangent_chord()


def _register_tangent_chord_verdict() -> None:
    pairs = (("deg", "deg"), ("kpi_n", "pi_n"))
    for arc_src, ang_src in pairs:
        name = f"tangent_chord_verdict_{arc_src}_{ang_src}"

        def fn(args, arc_src=arc_src, ang_src=ang_src, name=name):
            a, g = _split_args((arc_src, ang_src), args)
            if not 0 < a.r < 2 or not 0 < g.r < 1:
                raise LeanOpError("op_arg_type", f"{name}: arc {a.text} or angle {g.text} out of range")
            arc, ang = a.text, g.text
            prop = Term(f"∃ (s : EuclideanGeometry.Sphere {_pa(_E2)}) (A B T : {_E2}), A ∈ s ∧ B ∈ s ∧ "
                        f"s.IsTangentAt A line[ℝ, A, T] ∧ B ≠ A ∧ T ≠ A ∧ {_ARC_AB} = ↑{_pa(arc)} ∧ {_TANGENT_SIGN} ∧ "
                        f"∠ T A B = {ang}", BINDER)
            A, B = _rot("0"), _rot(arc)
            T = f"{A} + {_rot('π / 2')}"
            hp = (*_top(_circle_kit(True)), *_tangent_config(arc),
                  "refine ⟨EuclideanGeometry.Sphere.mk 0 1, _, _, _, m1, m2, m3, m4, m5, m6, m7, ?_⟩",
                  f"have m10 : ∡ {_pa(T)} {_pa(A)} {_pa(B)} = ↑({arc} / 2) := m9",
                  "rw [EuclideanGeometry.angle_eq_abs_oangle_toReal m5 m4, m10]",
                  f"exact (Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by {_OPI}, by {_OPI}⟩).trans (by ring)")
            two = _lines(*_TANGENT_CHORD, f"have h13 : (↑{_pa(arc)} : Real.Angle) = (2 : ℤ) • ∡ T A B := h6 ▸ h12")
            core = _half_angle_proof(arc, two, False, "∡ T A B", "h5 h4", "h13", 14)
            fp = ("rintro ⟨s, A, B, T, h1, h2, h3, h4, h5, h6, h7, h17⟩",
                  f"have h18 : ∠ T A B = {arc} / 2 := by",
                  *("  " + ln for ln in core),
                  "rw [h18] at h17",
                  f"{_OPI}")
            holds = 2 * g.r == a.r
            return holds, _ORIENTED_BINDERS, prop, "not", hp, fp, _ORIENTED_WITNESS

        _verdict_op(name, _forms_of(arc_src, ang_src), "valid tangent-chord data", "reject tangent-chord claim",
                    "a tangent-chord angle is half its arc: `valid` builds the circle, the tangent and the chord; "
                    "`reject` computes the angle from the arc (question words: tangent and chord, the arc, the "
                    "angle, whether they fit); refs: the arc, the angle")(fn)


_register_tangent_chord_verdict()


# ---- cyclic quadrilaterals (10.2)
#
# "ABCD is a cyclic quadrilateral" is `Cospherical {A, B, C, D}` with A and C strictly on opposite sides
# of the diagonal BD (`line[ℝ, B, D].SOppSide A C`), which is what makes ABCD a quadrilateral in that
# order. The proofs pick an orientation inside (the statement has none): inscribed angles on the chord
# agree mod π (`Cospherical.two_zsmul_oangle_eq`), the opposite sides give opposite signs
# (`SOppSide.oangle_sign_eq_neg`), so the oriented angles differ by π and the cosines are opposite.

_CYC_SET = "({A, B, C, D} : Set (EuclideanSpace ℝ (Fin 2)))"
_ORIENT_IN = ("have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩",
              "letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := "
              "⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩")


def _cyclic_core(P: str, Q: str, X: str, Y: str, side: str, given: str, swap: bool, cosph: str = "h1") -> tuple:
    """Lines from `h1 : Cospherical {A, B, C, D}` and `side : line[ℝ, P, Q].SOppSide X Y` (`swap`: the
    hypothesis names them Y X) to `h12 : ∡ P Y Q = ∡ P X Q + π`, with h4-h7 the vertices off the
    diagonal, h8 `P ≠ Q` (from `given : ∠ … = θ`, the angle at X), h9-h11 the steps."""
    hs = f"{side}.symm" if swap else side
    return (*_ORIENT_IN,
            f"have h4 : {X} ≠ {P} := fun h5 => {hs}.left_notMem (h5 ▸ left_mem_affineSpan_pair ℝ {P} {Q})",
            f"have h5 : {X} ≠ {Q} := fun h6 => {hs}.left_notMem (h6 ▸ right_mem_affineSpan_pair ℝ {P} {Q})",
            f"have h6 : {Y} ≠ {P} := fun h7 => {hs}.right_notMem (h7 ▸ left_mem_affineSpan_pair ℝ {P} {Q})",
            f"have h7 : {Y} ≠ {Q} := fun h8 => {hs}.right_notMem (h8 ▸ right_mem_affineSpan_pair ℝ {P} {Q})",
            f"have h8 : {P} ≠ {Q} := by",
            "  rintro rfl",
            f"  rw [EuclideanGeometry.angle_self_of_ne h4.symm] at {given}",
            f"  {_OPI}",
            f"have h9 := ({cosph}.subset (by intro p q0; simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at q0 ⊢; tauto : "
            f"({{{P}, {X}, {Y}, {Q}}} : Set (EuclideanSpace ℝ (Fin 2))) ⊆ {{A, B, C, D}})).two_zsmul_oangle_eq h4 h5 h6 h7",
            f"have h10 := {hs}.oangle_sign_eq_neg (left_mem_affineSpan_pair ℝ {P} {Q}) (right_mem_affineSpan_pair ℝ {P} {Q})",
            f"have h11 : (∡ {P} {X} {Q}).sign ≠ 0 := by",
            "  rw [Ne, EuclideanGeometry.oangle_sign_eq_zero_iff_collinear]",
            f"  exact fun h12 => {hs}.left_notMem (h12.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h8)",
            f"have h12 : ∡ {P} {Y} {Q} = ∡ {P} {X} {Q} + ↑π := by",
            "  rcases Real.Angle.two_zsmul_eq_iff.1 h9.symm with h13 | h13",
            "  · rw [h13] at h10",
            f"    generalize (∡ {P} {X} {Q}).sign = σ at h10 h11",
            "    exfalso",
            "    revert h10 h11",
            "    cases σ <;> decide +kernel",
            "  · exact h13")


def _cyclic_cos(P: str, Q: str, X: str, Y: str, asked: str, given: str, given_text: str) -> tuple:
    """After `apply Real.injOn_cos …`: `cos (∠ asked) = cos (π − θ)` from h12 and `given`."""
    a1, a2, a3 = asked.split()
    g1, g2, g3 = given_text.split()
    pre = () if (a1, a3) == (P, Q) else (f"rw [EuclideanGeometry.angle_comm {a1} {a2} {a3}]",)
    flip = "" if (g1, g3) == (P, Q) else f"EuclideanGeometry.angle_comm {P} {X} {Q}, "
    return (*pre,
            f"rw [← EuclideanGeometry.cos_oangle_eq_cos_angle h6.symm h7.symm, h12, Real.Angle.cos_add_pi, "
            f"EuclideanGeometry.cos_oangle_eq_cos_angle h4.symm h5.symm, {flip}{given}, ← Real.cos_pi_sub]")


# (statement diagonal, side pair, given angle text, asked angle text): the given angle is at X
_CYC_LANES = {
    "a_to_c": ("B D", "A C", "D A B", "B C D"),
    "c_to_a": ("B D", "A C", "B C D", "D A B"),
    "b_to_d": ("A C", "B D", "A B C", "C D A"),
}


def _iso_config(theta: str, line: tuple, top_is_first: bool, cyclic: bool, other: str = "") -> tuple:
    """The isosceles figure: the diagonal from (−1, 0) to (1, 0), the top vertex (0, y) with
    y = cot(θ/2), so its angle is θ (`QA`), the bottom vertex (0, −z) with z = cot(φ/2), φ = π − θ when
    `cyclic` (then y·z = 1 and the four points are concyclic, `g1`) or φ = `other`. `g2` the opposite
    sides of the diagonal `line` (its two end points, as the statement orders them; the side hypothesis
    names the top first when `top_is_first`), `g9` the top angle, `g10` the bottom angle."""
    E = _E2
    phi = f"(π - {_pa(theta)})" if cyclic else f"{_pa(other)}"
    lines = [
        f"have QA : ∀ x : ℝ, 0 < x → x < π → ∠ (!₂[1, 0] : {E}) !₂[0, Real.cos (x / 2) / Real.sin (x / 2)] !₂[-1, 0] = x := by",
        "  intro x q1 q2",
        "  have q3 : 0 < Real.sin (x / 2) := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith)",
        "  have q4 := Real.sin_sq_add_cos_sq (x / 2)",
        f"  have q5 : ∀ w : ℝ, w ^ 2 = 1 → ‖(!₂[w, 0] : {E}) -ᵥ !₂[0, Real.cos (x / 2) / Real.sin (x / 2)]‖ = 1 / Real.sin (x / 2) := by",
        "    intro w q6",
        "    rw [vsub_eq_sub, EuclideanSpace.norm_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by positivity)]",
        "    simp [Fin.sum_univ_two, sq_abs]",
        "    field_simp",
        "    nlinarith [q6]",
        "  rw [EuclideanGeometry.angle, InnerProductGeometry.angle, q5 1 (by norm_num), q5 (-1) (by norm_num)]",
        "  conv_rhs => rw [← Real.arccos_cos q1.le q2.le]",
        "  congr 1",
        "  simp [PiLp.inner_apply, Fin.sum_univ_two]",
        "  rw [show x = 2 * (x / 2) by ring, Real.cos_two_mul]",
        "  field_simp",
        "  nlinarith",
        f"have QC : ∀ x : ℝ, 0 < x → x < π → ∠ (!₂[-1, 0] : {E}) !₂[0, -(Real.cos (x / 2) / Real.sin (x / 2))] !₂[1, 0] = x := by",
        "  intro x q1 q2",
        "  have q3 : 0 < Real.sin (x / 2) := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith)",
        "  have q4 := Real.sin_sq_add_cos_sq (x / 2)",
        f"  have q5 : ∀ w : ℝ, w ^ 2 = 1 → ‖(!₂[w, 0] : {E}) -ᵥ !₂[0, -(Real.cos (x / 2) / Real.sin (x / 2))]‖ = 1 / Real.sin (x / 2) := by",
        "    intro w q6",
        "    rw [vsub_eq_sub, EuclideanSpace.norm_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by positivity)]",
        "    simp [Fin.sum_univ_two, sq_abs]",
        "    field_simp",
        "    nlinarith [q6]",
        "  rw [EuclideanGeometry.angle, InnerProductGeometry.angle, q5 (-1) (by norm_num), q5 1 (by norm_num)]",
        "  conv_rhs => rw [← Real.arccos_cos q1.le q2.le]",
        "  congr 1",
        "  simp [PiLp.inner_apply, Fin.sum_univ_two]",
        "  rw [show x = 2 * (x / 2) by ring, Real.cos_two_mul]",
        "  field_simp",
        "  nlinarith",
        f"set y := Real.cos ({_pa(theta)} / 2) / Real.sin ({_pa(theta)} / 2) with gy",
        f"set z := Real.cos ({phi} / 2) / Real.sin ({phi} / 2) with gz",
        f"have p1 : 0 < Real.sin ({_pa(theta)} / 2) := Real.sin_pos_of_pos_of_lt_pi (by {_OPI}) (by {_OPI})",
        f"have p2 : 0 < Real.cos ({_pa(theta)} / 2) := Real.cos_pos_of_mem_Ioo ⟨by {_OPI}, by {_OPI}⟩",
        "have p3 : 0 < y := div_pos p2 p1",
        f"have p6 : 0 < Real.sin ({phi} / 2) := Real.sin_pos_of_pos_of_lt_pi (by {_OPI}) (by {_OPI})",
        f"have p7 : 0 < Real.cos ({phi} / 2) := Real.cos_pos_of_mem_Ioo ⟨by {_OPI}, by {_OPI}⟩",
        "have p5 : 0 < z := div_pos p7 p6",
    ]
    if cyclic:
        lines += [
            "have p4 : y * z = 1 := by",
            f"  rw [gy, gz, show {phi} / 2 = π / 2 - {_pa(theta)} / 2 by ring, Real.cos_pi_div_two_sub, Real.sin_pi_div_two_sub]",
            "  rw [div_mul_div_comm, mul_comm (Real.cos _) (Real.sin _), div_self (mul_pos p1 p2).ne']"]
    lp, lq = line
    top, bot = "!₂[0, y]", "!₂[0, -z]"
    first, second = (top, bot) if top_is_first else (bot, top)
    t = "y / (y + z)" if top_is_first else "z / (y + z)"
    lines += [
        f"have g3 : (0 : {E}) ∈ line[ℝ, ({lp} : {E}), {lq}] := by",
        f"  convert AffineMap.lineMap_mem_affineSpan_pair (1 / 2 : ℝ) ({lp} : {E}) {lq} using 1",
        "  ext i",
        "  fin_cases i <;> norm_num [AffineMap.lineMap_apply]",
        f"have g4 : ({first} : {E}) ∉ line[ℝ, ({lp} : {E}), {lq}] := by",
        "  rw [mem_affineSpan_pair_iff_exists_lineMap_eq]",
        "  rintro ⟨r, g5⟩",
        f"  have g6 := congrArg (fun w : {E} => w 1) g5",
        "  simp [AffineMap.lineMap_apply] at g6",
        "  linarith",
        f"have g2 : line[ℝ, ({lp} : {E}), {lq}].SOppSide {first} {second} := by",
        f"  refine Sbtw.sOppSide_of_notMem_of_mem ⟨⟨{t}, ⟨by positivity, by rw [div_le_one (by positivity)]; linarith⟩, ?_⟩, ?_, ?_⟩ g4 g3",
        "  · ext i",
        "    fin_cases i <;> simp [AffineMap.lineMap_apply]",
        "    field_simp",
        "    ring",
        "  · intro g7",
        f"    have g8 := congrArg (fun w : {E} => w 1) g7",
        "    simp at g8",
        "    linarith",
        "  · intro g7",
        f"    have g8 := congrArg (fun w : {E} => w 1) g7",
        "    simp at g8",
        "    linarith",
        f"have g9 : ∠ (!₂[1, 0] : {E}) !₂[0, y] !₂[-1, 0] = {theta} := QA _ (by {_OPI}) (by {_OPI})",
        f"have g10 : ∠ (!₂[-1, 0] : {E}) !₂[0, -z] !₂[1, 0] = {phi} := QC _ (by {_OPI}) (by {_OPI})"]
    return tuple(lines)


def _iso_points(variant: str) -> dict:
    """The statement's points in the isosceles figure: the given vertex on top (0, y), the asked one
    below (0, −z), the diagonal at (∓1, 0) in the order the angle at the top reads them (QA: ∠ (1,0) top (−1,0))."""
    diag, side, given, _ = _CYC_LANES[variant]
    p, q = diag.split()
    g1, gx, g3 = given.split()
    x = gx
    y = [v for v in side.split() if v != x][0]
    pts = {x: "!₂[0, y]", y: "!₂[0, -z]", g1: "!₂[1, 0]", g3: "!₂[-1, 0]"}
    return pts


def _register_cyclic() -> None:
    for variant, (diag, side, given, asked) in _CYC_LANES.items():
        P, Q = diag.split()
        X = given.split()[1]
        Y = [v for v in side.split() if v != X][0]
        swap = side.split()[0] != X
        for src in ("deg", "pi_n", "kpi_n"):
            deg = src == "deg"

            def build(args, value, src=src, deg=deg, variant=variant, P=P, Q=Q, X=X, Y=Y, swap=swap,
                      diag=diag, side=side, given=given, asked=asked):
                (a,) = _split_args((src,), list(args))
                if not 0 < a.r < 1:
                    raise LeanOpError("op_arg_type", f"cyclic quadrilateral: the angle {a.text} is not in (0, π)")
                th = a.text
                want = _answer_value(deg, 1 - Fraction(a.r))
                s1, s2 = side.split()
                sig = (f"(A B C D : {_E2}) (h1 : EuclideanGeometry.Cospherical {_CYC_SET}) "
                       f"(h2 : line[ℝ, {P}, {Q}].SOppSide {s1} {s2}) (h3 : ∠ {given} = {th})")
                proof = (*_cyclic_core(P, Q, X, Y, "h2", "h3", swap),
                         "apply Real.injOn_cos ⟨EuclideanGeometry.angle_nonneg _ _ _, EuclideanGeometry.angle_le_pi _ _ _⟩ "
                         f"⟨by positivity, by {_OPI}⟩",
                         *_cyclic_cos(P, Q, X, Y, asked, "h3", given),
                         "congr 1",
                         "ring")
                pts = _iso_points(variant)
                order = [pts[v] for v in "ABCD"]
                top_first = s1 == X
                cfg = _iso_config(th, (pts[P], pts[Q]), top_first, True)
                u = _lines("  intro v1 h", *("  " + ln for ln in cfg),
                           f"  have g1 : EuclideanGeometry.Cospherical ({{{', '.join(order)}}} : Set {_pa(_E2)}) := by",
                           "    refine ⟨!₂[0, (y - z) / 2], (y + z) / 2, ?_⟩",
                           "    simp only [Set.mem_insert_iff, Set.mem_singleton_iff]",
                           "    rintro p (rfl | rfl | rfl | rfl) <;> rw [EuclideanSpace.dist_eq, "
                           "Real.sqrt_eq_iff_mul_self_eq_of_pos (by positivity)] <;> "
                           "simp [Fin.sum_univ_two, Real.dist_eq, sq_abs] <;> nlinarith [p4]",
                           _close_u(deg, "_ _ _ _ g1 g2 g9"))
                _agree(f"cyclic_{variant}", _exact(want), value)
                st = _statement("value", "eq", _binders(tuple(_groups(sig))), _answer_parts(deg, f"∠ {asked} = "),
                                _one(value), "ℝ")
                return LeanBuilt(st, proof, uniqueness_proof=u)

            _lean_op(f"cyclic_{variant}_{src}", _forms_of(src), LANE_TYPED, "ℝ",
                     "opposite angles of a cyclic quadrilateral are supplementary: inscribed angles on the diagonal "
                     "agree mod π (`Cospherical.two_zsmul_oangle_eq`) and the opposite vertices give opposite signs "
                     "(`SOppSide.oangle_sign_eq_neg`), so the cosines are opposite (question words: cyclic "
                     "quadrilateral ABCD, one angle, the opposite angle); refs: the given angle")(build)


_register_cyclic()


def _cyclic_refute(P: str, Q: str, X: str, Y: str, side: str, given: str, given_text: str, asked: str,
                   asked_name: str, th: str, swap: bool, cosph: str) -> tuple:
    """Lines that end a proof of False from a cyclic quadrilateral whose asked angle (`asked_name : ∠ asked
    = c`) is not π − θ."""
    return (*_cyclic_core(P, Q, X, Y, side, given, swap, cosph),
            f"have h14 : Real.cos (∠ {asked}) = Real.cos (π - {_pa(th)}) := by",
            *("  " + ln for ln in _cyclic_cos(P, Q, X, Y, asked, given, given_text)),
            "have h15 := Real.injOn_cos ⟨EuclideanGeometry.angle_nonneg _ _ _, EuclideanGeometry.angle_le_pi _ _ _⟩ "
            f"⟨by {_OPI}, by {_OPI}⟩ h14",
            f"rw [h15] at {asked_name}",
            _OPI)


def _register_cyclic_verdicts() -> None:
    pairs = (("deg", "deg"), ("kpi_n", "pi_n"), ("pi_n", "kpi_n"))
    E = _E2
    for sa, sc in pairs:
        # the converse (∀ form): A, C on opposite sides of BD with ∠DAB = a, ∠BCD = c is cyclic iff a + c = π
        name = f"cyclic_converse_verdict_{sa}_{sc}"

        def conv(args, sa=sa, sc=sc, name=name):
            a, c = _split_args((sa, sc), args)
            if not (0 < a.r < 1 and 0 < c.r < 1):
                raise LeanOpError("op_arg_type", f"{name}: angles {a.text}, {c.text} not in (0, π)")
            ta, tc = a.text, c.text
            b = (NO_BINDERS.data("A B C D", E).hyp(Term("line[ℝ, B, D].SOppSide A C", REL))
                 .hyp(Term(f"∠ D A B = {ta}", REL)).hyp(Term(f"∠ B C D = {tc}", REL)))
            prop = Term(f"EuclideanGeometry.Cospherical {_CYC_SET}", BINDER)
            holds = a.r + c.r == 1
            ne = ("have h4 : A ≠ B := fun h5 => h1.left_notMem (h5 ▸ left_mem_affineSpan_pair ℝ B D)",
                  "have h5 : A ≠ D := fun h6 => h1.left_notMem (h6 ▸ right_mem_affineSpan_pair ℝ B D)",
                  "have h6 : C ≠ B := fun h7 => h1.right_notMem (h7 ▸ left_mem_affineSpan_pair ℝ B D)",
                  "have h7 : C ≠ D := fun h8 => h1.right_notMem (h8 ▸ right_mem_affineSpan_pair ℝ B D)",
                  "have h8 : B ≠ D := by",
                  "  rintro rfl",
                  "  rw [EuclideanGeometry.angle_self_of_ne h4.symm] at h2",
                  f"  {_OPI}")
            hp = (*_ORIENT_IN, *ne,
                  "have h9 := h1.oangle_sign_eq_neg (left_mem_affineSpan_pair ℝ B D) (right_mem_affineSpan_pair ℝ B D)",
                  "have h10 : ¬ Collinear ℝ ({B, A, D} : Set (EuclideanSpace ℝ (Fin 2))) := fun h11 => "
                  "h1.left_notMem (h11.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h8)",
                  "have h11 : (∡ B A D).sign ≠ 0 := by",
                  "  rw [Ne, EuclideanGeometry.oangle_sign_eq_zero_iff_collinear]",
                  "  exact h10",
                  "have h12 : (2 : ℤ) • ∡ B A D = (2 : ℤ) • ∡ B C D := by",
                  "  rcases h13 : (∡ B A D).sign with _ | _ | _ <;> rw [h13] at h9",
                  "  · exact absurd h13 h11",
                  "  · rw [EuclideanGeometry.oangle_eq_neg_angle_of_sign_eq_neg_one (by rw [h13]; decide +kernel), "
                  "EuclideanGeometry.oangle_eq_angle_of_sign_eq_one (by rw [h9]; decide +kernel), EuclideanGeometry.angle_comm B A D, "
                  "h2, h3, ← Real.Angle.coe_neg, ← Real.Angle.coe_zsmul, ← Real.Angle.coe_zsmul, "
                  "Real.Angle.angle_eq_iff_two_pi_dvd_sub]",
                  "    exact ⟨-1, by simp only [zsmul_eq_mul]; push_cast; ring⟩",
                  "  · rw [EuclideanGeometry.oangle_eq_angle_of_sign_eq_one (by rw [h13]; decide +kernel), "
                  "EuclideanGeometry.oangle_eq_neg_angle_of_sign_eq_neg_one (by rw [h9]; decide +kernel), "
                  "EuclideanGeometry.angle_comm B A D, h2, h3, ← Real.Angle.coe_neg, ← Real.Angle.coe_zsmul, "
                  "← Real.Angle.coe_zsmul, Real.Angle.angle_eq_iff_two_pi_dvd_sub]",
                  "    exact ⟨1, by simp only [zsmul_eq_mul]; push_cast; ring⟩",
                  "have h14 := EuclideanGeometry.cospherical_of_two_zsmul_oangle_eq_of_not_collinear h12 h10",
                  "rwa [Set.insert_comm B A] at h14") if holds else ()
            fp = () if holds else ("intro h20",
                                   *_cyclic_refute("B", "D", "A", "C", "h1", "h2", "D A B", "B C D", "h3", ta, False, "h20"))
            cfg = _iso_config(ta, ("!₂[-1, 0]", "!₂[1, 0]"), True, False, tc)
            witness = (*cfg, "exact ⟨!₂[0, y], !₂[-1, 0], !₂[0, -z], !₂[1, 0], g2, g9, g10⟩")
            return holds, b, prop, "not", hp, fp, witness

        if (sa, sc) != ("pi_n", "kpi_n"):
            _verdict_op(name, _forms_of(sa, sc), "cyclic by converse", "reject cyclic claim",
                        "a quadrilateral ABCD (A, C on opposite sides of BD) with ∠DAB = a, ∠BCD = c is cyclic exactly when "
                        "a + c = π: `cyclic` is the converse (`cospherical_of_two_zsmul_oangle_eq_of_not_collinear`), "
                        "`reject` the forward theorem (question words: a quadrilateral, opposite angles a and c, whether "
                        "the cyclic converse applies or the cyclic claim fails); refs: a, c")(conv)

        # the ∃ forms: a cyclic quadrilateral with these opposite angles exists iff they are supplementary
        for variant, holds_label in (("a_to_c", "cyclic possible"), ("b_to_d", "valid opposite pair")):
            name2 = f"cyclic_exists_verdict_{variant}_{sa}_{sc}"
            diag, side, given, asked = _CYC_LANES[variant]

            def ex(args, sa=sa, sc=sc, name2=name2, variant=variant, diag=diag, side=side, given=given, asked=asked):
                a, c = _split_args((sa, sc), args)
                if not (0 < a.r < 1 and 0 < c.r < 1):
                    raise LeanOpError("op_arg_type", f"{name2}: angles {a.text}, {c.text} not in (0, π)")
                ta, tc = a.text, c.text
                P, Q = diag.split()
                s1, s2 = side.split()
                X = given.split()[1]
                Y = [v for v in side.split() if v != X][0]
                prop = Term(f"∃ A B C D : {E}, EuclideanGeometry.Cospherical {_CYC_SET} ∧ "
                            f"line[ℝ, {P}, {Q}].SOppSide {s1} {s2} ∧ ∠ {given} = {ta} ∧ ∠ {asked} = {tc}", BINDER)
                holds = a.r + c.r == 1
                pts = _iso_points(variant)
                order = [pts[v] for v in "ABCD"]
                cfg = _iso_config(ta, (pts[P], pts[Q]), s1 == X, True)
                hp = (*cfg,
                      f"have g1 : EuclideanGeometry.Cospherical ({{{', '.join(order)}}} : Set {_pa(E)}) := by",
                      "  refine ⟨!₂[0, (y - z) / 2], (y + z) / 2, ?_⟩",
                      "  simp only [Set.mem_insert_iff, Set.mem_singleton_iff]",
                      "  rintro p (rfl | rfl | rfl | rfl) <;> rw [EuclideanSpace.dist_eq, "
                      "Real.sqrt_eq_iff_mul_self_eq_of_pos (by positivity)] <;> "
                      "simp [Fin.sum_univ_two, Real.dist_eq, sq_abs] <;> nlinarith [p4]",
                      f"exact ⟨{', '.join(order)}, g1, g2, g9, g10.trans (by ring)⟩") if holds else ()
                fp = () if holds else ("rintro ⟨A, B, C, D, h1, h2, h3, h20⟩",
                                       *_cyclic_refute(P, Q, X, Y, "h2", "h3", given, asked, "h20", ta, s1 != X, "h1"))
                return holds, NO_BINDERS, prop, "not", hp, fp

            _verdict_op(name2, _forms_of(sa, sc), holds_label, "reject cyclic claim",
                        "a cyclic quadrilateral with opposite angles a and c exists exactly when a + c = π: `valid` "
                        "builds it (an isosceles figure on the diagonal), `reject` applies the forward theorem "
                        "(question words: opposite angles in a claimed cyclic quadrilateral, whether they fit); "
                        "refs: the two angles")(ex)


_register_cyclic_verdicts()


# ---- exterior angles (10.8): an angle from an outside point is half the difference of its arcs
#
# The arcs are oriented central angles (counterclockwise under `o`). Tangent-secant figure: the tangent at T
# passes through P, the secant P → A → B (`Sbtw ℝ P A B`), the near arc runs from A to T and the far arc
# from T to B; the sign hypothesis says the angle from PT to PB is counterclockwise, as these arcs put it.
# Two-secant figure: P → A → B and P → C → D, the near arc from A to C, the far arc from D to B.

_EXT_TS_FIG = (f"{_OFIG} (P T A B : {_E2}) (h1 : T ∈ s) (h2 : A ∈ s) (h3 : B ∈ s) (h4 : s.IsTangentAt T line[ℝ, T, P]) "
           "(h5 : Sbtw ℝ P A B)")
_EXT_TS_NEAR = "o.oangle (A -ᵥ s.center) (T -ᵥ s.center)"
_EXT_TS_FAR = "o.oangle (T -ᵥ s.center) (B -ᵥ s.center)"
_EXT_TS_SIGN = "(o.oangle (T -ᵥ P) (B -ᵥ P)).sign = 1"
_EXT_SS_FIG = (f"{_OFIG} (P A B C D : {_E2}) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : C ∈ s) (h4 : D ∈ s) (h5 : Sbtw ℝ P A B) "
           "(h6 : Sbtw ℝ P C D)")
_EXT_SS_NEAR = "o.oangle (A -ᵥ s.center) (C -ᵥ s.center)"
_EXT_SS_FAR = "o.oangle (D -ᵥ s.center) (B -ᵥ s.center)"
_EXT_SS_SIGN = "(o.oangle (D -ᵥ P) (B -ᵥ P)).sign = 1"


def _ts_core() -> tuple:
    """Lines from the tangent-secant figure (h1-h5, the sign h8) to
    `h19 : ∡ T s.center B + ∡ T s.center A = 2 • ∡ T P B`: P ≠ T (a point strictly between two points of
    a circle is inside it, `Sbtw.dist_lt_max_dist`), A ≠ T (else ∡TPB = 0 against the sign), the
    tangent-chord angle at T, the inscribed angle at A, and the angle sum of triangle PTA."""
    return ("letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩",
            "have h9 : P ≠ T := by",
            "  intro h10",
            "  rw [h10] at h5",
            "  have h11 := h5.dist_lt_max_dist s.center",
            "  rw [EuclideanGeometry.mem_sphere.1 h1, EuclideanGeometry.mem_sphere.1 h2, EuclideanGeometry.mem_sphere.1 h3, "
            "max_self] at h11",
            "  exact lt_irrefl _ h11",
            "have h10 : A ≠ T := by",
            "  intro h11",
            "  rw [h11] at h5",
            "  have h12 : o.oangle (T -ᵥ P) (B -ᵥ P) = 0 := h5.oangle₂₁₃_eq_zero",
            "  rw [h12, Real.Angle.sign_zero] at h8",
            "  exact absurd h8 (by decide +kernel)",
            *_tangent_chord("T", "A", "P", "h1", "h2", "h4", "h10", "h9", 11)[1:],
            "have h16 := EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h10 h5.2.2",
            "have h17 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h9 h5.2.1 h10.symm",
            "rw [EuclideanGeometry.oangle_rev T A P, EuclideanGeometry.oangle_rev P T A, "
            "h5.oangle_eq_add_pi_right h10.symm] at h17",
            "have h18 : ∡ T P B = ∡ T A B + ∡ P T A := by",
            "  rw [← h5.oangle_eq_right]",
            "  calc ∡ T P A = (∡ T P A + -(∡ T A B + ↑π) + -∡ P T A) + ∡ T A B + ∡ P T A + ↑π := by abel",
            "    _ = ↑π + ∡ T A B + ∡ P T A + ↑π := by rw [h17]",
            "    _ = ∡ T A B + ∡ P T A + (↑π + ↑π) := by abel",
            "    _ = ∡ T A B + ∡ P T A := by rw [Real.Angle.coe_pi_add_coe_pi, add_zero]",
            "have h19 : ∡ T s.center B + ∡ T s.center A = (2 : ℤ) • ∡ T P B := by rw [h18, smul_add, ← h16, ← h15]")


def _ts_angle_lines(far: str, near: str, close: bool) -> tuple:
    """The tangent-secant theorem body: from the arcs h6 (near) and h7 (far), ∠ T P B = (far − near)/2."""
    arc = f"({_pa(far)} - {_pa(near)})"
    two = _lines(*_ts_core(),
                 f"have h20 : (↑{arc} : Real.Angle) = (2 : ℤ) • ∡ T P B := by",
                 f"  rw [← h19, EuclideanGeometry.oangle_rev A s.center T, show ∡ A s.center T = ↑{_pa(near)} from h6, "
                 f"show ∡ T s.center B = ↑{_pa(far)} from h7, Real.Angle.coe_sub, sub_eq_add_neg]")
    return _half_angle_proof(arc, two, close, "∡ T P B", "h9.symm h5.left_ne_right.symm", "h20", 21, "h8")


def _ts_config(f: str, g: str, near: str = "", far: str = "", angle: bool = False) -> tuple:
    """The tangent-secant figure on the unit circle: T = rot(−f), A = rot(−g), B = rot g, P = T + l·J T on
    the tangent at T with l·sin f = cos g − cos f, so A, P, B lie on the vertical line x = cos g. m1-m3 the
    memberships, m4 the tangency, m5 `Sbtw P A B`, m8 ∡TPB = f, m9 its sign; `near`/`far` add m6/m7 (the
    arcs g − f and g + f, by `ef`/`eg`), `angle` adds m10 ∠TPB = f."""
    E, J = _E2, "o.rightAngleRotation"
    T, A, B = "o.rotation (↑(-f)) v", "o.rotation (↑(-g)) v", "o.rotation (↑g) v"
    P = f"({T} + l • {J} {_pa(T)})"
    ctr = f"(EuclideanGeometry.Sphere.mk (0 : {E}) 1).center"
    out = [f"obtain ⟨f, ef⟩ : ∃ f : ℝ, f = {f} := ⟨_, rfl⟩",
           f"obtain ⟨g, eg⟩ : ∃ g : ℝ, g = {g} := ⟨_, rfl⟩",
           f"have n1 : 0 < f := by rw [ef]; {_OPI}",
           f"have n2 : f < g := by rw [ef, eg]; {_OPI}",
           f"have n3 : g < π := by rw [eg]; {_OPI}",
           "have sf : 0 < Real.sin f := S f n1 (by linarith)",
           "have sg : 0 < Real.sin g := S g (by linarith) n3",
           "obtain ⟨l, el⟩ : ∃ l : ℝ, l * Real.sin f = Real.cos g - Real.cos f := "
           "⟨(Real.cos g - Real.cos f) / Real.sin f, div_mul_cancel₀ _ sf.ne'⟩",
           "have n4 : l < 0 := by",
           "  have n5 : Real.cos g < Real.cos f := Real.cos_lt_cos_of_nonneg_of_le_pi n1.le n3.le n2",
           "  nlinarith",
           "have C1 : ∀ x : ℝ, 0 < x → x < 2 * π → Real.cos x < 1 := by",
           "  intro x c1 c2",
           "  have c3 := S (x / 2) (by linarith) (by linarith)",
           "  have c4 := Real.sin_sq_add_cos_sq (x / 2)",
           "  rw [show x = 2 * (x / 2) by ring, Real.cos_two_mul]",
           "  nlinarith",
           f"have R : ∀ x : ℝ, o.rotation (↑x) v = Real.cos x • v + Real.sin x • {J} v := fun x : ℝ => by",
           "  rw [o.rotation_apply, Real.Angle.cos_coe, Real.Angle.sin_coe]",
           f"have Q : ∀ x : ℝ, Real.cos x = Real.cos g → o.rotation (↑x) v - {P} = "
           f"(Real.sin x + Real.sin f - l * Real.cos f) • {J} v := by",
           "  intro x q1",
           "  have q2 : Real.cos x - Real.cos f - l * Real.sin f = 0 := by rw [q1, el]; ring",
           "  simp only [R, map_add, map_smul, o.rightAngleRotation_rightAngleRotation, Real.cos_neg, Real.sin_neg]",
           "  linear_combination (norm := module) q2 • v",
           "have q3 := Q (-g) (Real.cos_neg g)",
           "have q4 := Q g rfl",
           "rw [Real.sin_neg] at q3",
           "have q5 : 0 < Real.sin g + Real.sin f - l * Real.cos f := by",
           "  have q6 : (Real.sin g + Real.sin f - l * Real.cos f) * Real.sin f = 1 - Real.cos (g + f) := by",
           "    rw [Real.cos_add]",
           "    linear_combination (-Real.cos f) * el + Real.sin_sq_add_cos_sq f",
           "  have q7 := C1 (g + f) (by linarith) (by linarith)",
           "  exact (pos_iff_pos_of_mul_pos (by rw [q6]; linarith)).2 sf",
           "have q8 : 0 < -Real.sin g + Real.sin f - l * Real.cos f := by",
           "  have q6 : (-Real.sin g + Real.sin f - l * Real.cos f) * Real.sin f = 1 - Real.cos (g - f) := by",
           "    rw [Real.cos_sub]",
           "    linear_combination (-Real.cos f) * el + Real.sin_sq_add_cos_sq f",
           "  have q7 := C1 (g - f) (by linarith) (by linarith)",
           "  exact (pos_iff_pos_of_mul_pos (by rw [q6]; linarith)).2 sf",
           "have m1 := K3 (-f)",
           "have m2 := K3 (-g)",
           "have m3 := K3 g",
           f"have m4 : (EuclideanGeometry.Sphere.mk (0 : {E}) 1).IsTangentAt {_pa(T)} line[ℝ, {T}, {P}] := by",
           "  refine EuclideanGeometry.Sphere.IsTangentAt_of_angle_eq_pi_div_two ?_ m1",
           "  rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]",
           "  simp only [vsub_eq_sub, add_sub_cancel_left, zero_sub, inner_neg_right, inner_smul_left, "
           "o.inner_rightAngleRotation_left, o.areaForm_apply_self, mul_zero, neg_zero]",
           f"have m5 : Sbtw ℝ {_pa(P)} {_pa(A)} {_pa(B)} := by",
           f"  have q9 : {A} = AffineMap.lineMap {_pa(P)} {_pa(B)} ((-Real.sin g + Real.sin f - l * Real.cos f) / "
           "(Real.sin g + Real.sin f - l * Real.cos f)) := by",
           "    rw [AffineMap.lineMap_apply, vsub_eq_sub, q4, smul_smul, div_mul_cancel₀ _ q5.ne', ← q3, vadd_eq_add, "
           "sub_add_cancel]",
           "  rw [q9]",
           "  refine sbtw_lineMap_iff.2 ⟨?_, div_pos q8 q5, (div_lt_one q5).2 (by linarith)⟩",
           "  intro q10",
           "  rw [q10, sub_self, eq_comm, smul_eq_zero] at q4",
           "  rcases q4 with q4 | q4",
           "  · linarith",
           "  · exact k1 ((LinearIsometryEquiv.map_eq_zero_iff _).1 q4)"]
    if near:
        out += [f"have m6 : o.oangle ({A} -ᵥ {ctr}) ({T} -ᵥ {ctr}) = ↑{_pa(near)} := by",
                "  simp only [vsub_eq_sub, sub_zero]",
                "  rw [K2]",
                "  congr 1",
                "  rw [ef, eg]",
                "  ring"]
    if far:
        out += [f"have m7 : o.oangle ({T} -ᵥ {ctr}) ({B} -ᵥ {ctr}) = ↑{_pa(far)} := by",
                "  simp only [vsub_eq_sub, sub_zero]",
                "  rw [K2]",
                "  congr 1",
                "  rw [ef, eg]",
                "  ring"]
    out += [f"have m8 : o.oangle ({T} -ᵥ {P}) ({B} -ᵥ {P}) = ↑f := by",
            "  rw [vsub_eq_sub, vsub_eq_sub, q4, sub_add_cancel_left, ← neg_smul, o.oangle_smul_left_of_pos _ _ "
            "(by linarith), o.oangle_smul_right_of_pos _ _ q5, ← o.rotation_pi_div_two, o.oangle_rotation, "
            "o.oangle_rotation_left (by simpa using k1) k1, o.oangle_self, zero_sub, ← Real.Angle.coe_neg, neg_neg]",
            f"have m9 : (o.oangle ({T} -ᵥ {P}) ({B} -ᵥ {P})).sign = 1 := by",
            "  rw [m8]",
            "  exact SG f n1 (by linarith)"]
    if angle:
        out += [f"have m10 : ∠ {_pa(T)} {_pa(P)} {_pa(B)} = f := by",
                f"  have q11 : {T} ≠ {P} := by",
                "    intro q12",
                "    have q13 := sub_eq_zero.2 q12",
                "    rw [sub_add_cancel_left, neg_eq_zero, smul_eq_zero] at q13",
                "    rcases q13 with q13 | q13",
                "    · linarith",
                "    · exact k1 ((LinearIsometryEquiv.map_eq_zero_iff _).1 ((LinearIsometryEquiv.map_eq_zero_iff _).1 q13))",
                f"  have q12 : {B} ≠ {P} := by",
                "    intro q13",
                "    rw [q13, sub_self, eq_comm, smul_eq_zero] at q4",
                "    rcases q4 with q4 | q4",
                "    · linarith",
                "    · exact k1 ((LinearIsometryEquiv.map_eq_zero_iff _).1 q4)",
                f"  rw [EuclideanGeometry.angle_eq_abs_oangle_toReal q11 q12, show ∡ {_pa(T)} {_pa(P)} {_pa(B)} = ↑f from m8, "
                "Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨n1.le, by linarith⟩]"]
    return tuple(out)


def _toico_lines(arc_value: str, key: str, n: int) -> tuple:
    """Close `toIcoMod 2π 0 (arc).toReal = answer` from `key : arc = ↑arc_value`."""
    k = f"h{n}"
    return (f"rw [{key}, toIcoMod_eq_iff]",
            f"obtain ⟨k, {k}⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 "
            f"(Real.Angle.coe_toReal (↑{_pa(arc_value)} : Real.Angle))",
            f"refine ⟨⟨by positivity, by {_OPI}⟩, k, ?_⟩",
            f"simp only [zsmul_eq_mul] at {k} ⊢",
            f"push_cast at {k} ⊢",
            "linarith")


def _register_exterior() -> None:
    def check(name, cond, what):
        if not cond:
            raise LeanOpError("op_arg_type", f"{name}: {what}")

    for fs, ns in (("deg", "deg"), ("pi", "pi_n")):
        deg = fs == "deg"

        def angle_build(args, value, fs=fs, ns=ns, deg=deg):
            fa, na = _split_args((fs, ns), list(args))
            check("exterior_ts_angle", 0 < na.r < fa.r and fa.r + na.r < 2,
                  f"arcs {fa.text}, {na.text} do not fit a tangent and a secant (need 0 < near < far, near + far < 2π)")
            F, N = fa.text, na.text
            want = _answer_value(deg, (Fraction(fa.r) - Fraction(na.r)) / 2)
            sig = f"{_EXT_TS_FIG} (h6 : {_EXT_TS_NEAR} = ↑{_pa(N)}) (h7 : {_EXT_TS_FAR} = ↑{_pa(F)}) (h8 : {_EXT_TS_SIGN})"
            proof = _ts_angle_lines(F, N, True)
            cfg = _ts_config(f"({_pa(F)} - {_pa(N)}) / 2", f"({_pa(F)} + {_pa(N)}) / 2", near=N, far=F)
            u = _lines("  intro v1 h", _circle_kit(False), *("  " + ln for ln in cfg),
                       _close_u(deg, "o _ _ _ _ _ m1 m2 m3 m4 m5 m6 m7 m9"))
            _agree("exterior_ts_angle", _exact(want), value)
            st = _statement("value", "eq", _binders(tuple(_groups(sig))), _answer_parts(deg, "∠ T P B = "),
                            _one(value), "ℝ")
            return LeanBuilt(st, proof, uniqueness_proof=u)

        _lean_op(f"exterior_ts_angle_{fs}_{ns}", _forms_of(fs, ns), LANE_TYPED, "ℝ",
                 "the tangent-secant angle is half the difference of the far and near arcs: the tangent-chord "
                 "angle at T, the inscribed angle at A and the angle sum of triangle PTA (question words: from an "
                 "exterior point, a tangent and a secant, the far and near arcs, the angle at P); refs: far, near")(
            angle_build)

    for ts, ns in (("deg", "deg"), ("pi_n", "pi_n")):
        deg = ts == "deg"

        def far_build(args, value, ts=ts, ns=ns, deg=deg):
            ta, na = _split_args((ts, ns), list(args))
            check("exterior_ts_far", 0 < ta.r and 0 < na.r and ta.r + na.r < 1,
                  f"angle {ta.text} and near arc {na.text} do not fit (need angle + near < π)")
            th, N = ta.text, na.text
            want = _answer_value(deg, 2 * Fraction(ta.r) + Fraction(na.r))
            val = f"(2 : ℤ) • {_pa(th)} + {_pa(N)}"
            sig = f"{_EXT_TS_FIG} (h6 : ∠ T P B = {th}) (h7 : {_EXT_TS_NEAR} = ↑{_pa(N)}) (h8 : {_EXT_TS_SIGN})"
            proof = (*_ts_core(),
                     f"have h20 : ∡ T P B = ↑{_pa(th)} := by rw [EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h8, h6]",
                     f"have h21 : {_EXT_TS_FAR} = ↑{_pa(val)} := by",
                     "  have h22 := h19",
                     f"  rw [EuclideanGeometry.oangle_rev A s.center T, show ∡ A s.center T = ↑{_pa(N)} from h7, h20] at h22",
                     "  show ∡ T s.center B = _",
                     "  rw [Real.Angle.coe_add, Real.Angle.coe_zsmul, ← h22]",
                     "  abel",
                     *_toico_lines(val, "h21", 22))
            cfg = _ts_config(f"{th}", f"{_pa(th)} + {_pa(N)}", near=N, angle=True)
            u = _lines("  intro v1 h", _circle_kit(False), *("  " + ln for ln in cfg),
                       "  have m11 := m10.trans ef",
                       _close_u(deg, "o _ _ _ _ _ m1 m2 m3 m4 m5 m11 m6 m9"))
            _agree("exterior_ts_far", _exact(want), value)
            st = _statement("value", "eq", _binders(tuple(_groups(sig))),
                            _answer_parts(deg, f"toIcoMod Real.two_pi_pos 0 {_pa(_EXT_TS_FAR)}.toReal = "), _one(value), "ℝ")
            return LeanBuilt(st, proof, uniqueness_proof=u)

        _lean_op(f"exterior_ts_far_{ts}_{ns}", _forms_of(ts, ns), LANE_TYPED, "ℝ",
                 "the tangent-secant angle theorem read for the far arc: far = 2·angle + near (question words: "
                 "an exterior tangent-secant angle, the near arc, the far arc); refs: the angle, the near arc")(far_build)

    def near_build(args, value):
        ta, fa = _split_args(("deg", "deg"), list(args))
        check("exterior_ts_near", 0 < 2 * ta.r < fa.r and fa.r - ta.r < 1,
              f"angle {ta.text} and far arc {fa.text} do not fit (need 2·angle < far, far − angle < π)")
        th, F = ta.text, fa.text
        want = _answer_value(True, Fraction(fa.r) - 2 * Fraction(ta.r))
        val = f"{_pa(F)} - (2 : ℤ) • {_pa(th)}"
        sig = f"{_EXT_TS_FIG} (h6 : ∠ T P B = {th}) (h7 : {_EXT_TS_FAR} = ↑{_pa(F)}) (h8 : {_EXT_TS_SIGN})"
        proof = (*_ts_core(),
                 f"have h20 : ∡ T P B = ↑{_pa(th)} := by rw [EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h8, h6]",
                 f"have h21 : {_EXT_TS_NEAR} = ↑{_pa(val)} := by",
                 "  have h22 := h19",
                 f"  rw [EuclideanGeometry.oangle_rev A s.center T, show ∡ T s.center B = ↑{_pa(F)} from h7, h20] at h22",
                 "  show ∡ A s.center T = _",
                 "  rw [Real.Angle.coe_sub, Real.Angle.coe_zsmul, ← h22]",
                 "  abel",
                 *_toico_lines(val, "h21", 22))
        cfg = _ts_config(f"{th}", f"{_pa(F)} - {_pa(th)}", far=F, angle=True)
        u = _lines("  intro v1 h", _circle_kit(False), *("  " + ln for ln in cfg),
                   "  have m11 := m10.trans ef",
                   _close_u(True, "o _ _ _ _ _ m1 m2 m3 m4 m5 m11 m7 m9"))
        _agree("exterior_ts_near", _exact(want), value)
        st = _statement("value", "eq", _binders(tuple(_groups(sig))),
                        _answer_parts(True, f"toIcoMod Real.two_pi_pos 0 {_pa(_EXT_TS_NEAR)}.toReal = "), _one(value), "ℝ")
        return LeanBuilt(st, proof, uniqueness_proof=u)

    _lean_op("exterior_ts_near_deg_deg", _forms_of("deg", "deg"), LANE_TYPED, "ℝ",
             "the tangent-secant angle theorem read for the near arc: near = far − 2·angle (question words: a "
             "tangent-secant exterior angle, the far arc, the near arc); refs: the angle, the far arc")(near_build)

    def ss_build(args, value):
        fa, na = _split_args(("deg", "deg"), list(args))
        check("exterior_ss_angle", 0 < na.r < fa.r and fa.r + na.r < 2,
              f"arcs {fa.text}, {na.text} do not fit two secants (need 0 < near < far, near + far < 2π)")
        F, N = fa.text, na.text
        want = _answer_value(True, (Fraction(fa.r) - Fraction(na.r)) / 2)
        arc = f"({_pa(F)} - {_pa(N)})"
        sig = f"{_EXT_SS_FIG} (h7 : {_EXT_SS_NEAR} = ↑{_pa(N)}) (h8 : {_EXT_SS_FAR} = ↑{_pa(F)}) (h9 : {_EXT_SS_SIGN})"
        two = _lines(
            "letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩",
            "have h10 : D ≠ A := by",
            "  intro h11",
            "  rw [h11] at h9",
            "  have h12 : o.oangle (A -ᵥ P) (B -ᵥ P) = 0 := h5.oangle₂₁₃_eq_zero",
            "  rw [h12, Real.Angle.sign_zero] at h9",
            "  exact absurd h9 (by decide +kernel)",
            "have h11 := EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h2 h1 h4 h5.2.2 h10.symm",
            "have h12 := EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h4 h3 h10 h6.2.2.symm",
            "have h13 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h6.left_ne_right h5.2.1 h10",
            "rw [EuclideanGeometry.oangle_rev D A P, h5.oangle_eq_add_pi_right h10, ← h6.symm.oangle_eq_right] at h13",
            "have h14 : ∡ D P B = ∡ D A B - ∡ A D C := by",
            "  rw [← h5.oangle_eq_right]",
            "  calc ∡ D P A = (∡ D P A + -(∡ D A B + ↑π) + ∡ A D C) + ∡ D A B - ∡ A D C + ↑π := by abel",
            "    _ = ↑π + ∡ D A B - ∡ A D C + ↑π := by rw [h13]",
            "    _ = ∡ D A B - ∡ A D C + (↑π + ↑π) := by abel",
            "    _ = ∡ D A B - ∡ A D C := by rw [Real.Angle.coe_pi_add_coe_pi, add_zero]",
            f"have h15 : (↑{arc} : Real.Angle) = (2 : ℤ) • ∡ D P B := by",
            f"  rw [h14, smul_sub, EuclideanGeometry.oangle_rev B A D, smul_neg, ← h11, ← h12, "
            f"EuclideanGeometry.oangle_rev D s.center B, neg_neg, show ∡ D s.center B = ↑{_pa(F)} from h8, "
            f"show ∡ A s.center C = ↑{_pa(N)} from h7, Real.Angle.coe_sub]")
        proof = _half_angle_proof(arc, two, True, "∡ D P B", "h6.left_ne_right.symm h5.left_ne_right.symm", "h15", 16,
                                  "h9")
        E, J = _E2, "o.rightAngleRotation"
        A, C = "o.rotation (↑(-a)) v", "o.rotation (↑a) v"
        D, B = "o.rotation (↑(π - b)) v", "o.rotation (↑(π + b)) v"
        P = "p • v"
        ctr = f"(EuclideanGeometry.Sphere.mk (0 : {E}) 1).center"
        cfg = (
            f"obtain ⟨a, ea⟩ : ∃ a : ℝ, a = {_pa(N)} / 2 := ⟨_, rfl⟩",
            f"obtain ⟨b, eb⟩ : ∃ b : ℝ, b = {_pa(F)} / 2 := ⟨_, rfl⟩",
            f"have n1 : 0 < a := by rw [ea]; {_OPI}",
            f"have n2 : a < b := by rw [ea, eb]; {_OPI}",
            f"have n3 : a + b < π := by rw [ea, eb]; {_OPI}",
            "have sa : 0 < Real.sin a := S a n1 (by linarith)",
            "have sb : 0 < Real.sin b := S b (by linarith) (by linarith)",
            "have n4 : Real.sin a < Real.sin b := by",
            "  rw [← sub_pos, Real.sin_sub_sin]",
            "  have n5 := S ((b - a) / 2) (by linarith) (by linarith)",
            "  have n6 : 0 < Real.cos ((b + a) / 2) := Real.cos_pos_of_mem_Ioo ⟨by linarith, by linarith⟩",
            "  positivity",
            "obtain ⟨p, ep⟩ : ∃ p : ℝ, p * (Real.sin b - Real.sin a) = Real.sin a * Real.cos b + Real.cos a * Real.sin b "
            ":= ⟨_, div_mul_cancel₀ _ (sub_pos.2 n4).ne'⟩",
            "obtain ⟨r, er⟩ : ∃ r : ℝ, r * Real.sin b = Real.sin a := ⟨_, div_mul_cancel₀ _ sb.ne'⟩",
            "have e1 : Real.cos a - p = r * (-Real.cos b - p) := by",
            "  apply mul_right_cancel₀ sb.ne'",
            "  linear_combination (Real.cos b + p) * er - ep",
            "have n7 : 0 < Real.cos b + p := by",
            "  have n8 : (Real.cos b + p) * (Real.sin b - Real.sin a) = Real.sin b * (Real.cos a + Real.cos b) := by "
            "linear_combination ep",
            "  have n9 : 0 < Real.cos a + Real.cos b := by",
            "    rw [Real.cos_add_cos]",
            "    have n10 : 0 < Real.cos ((a + b) / 2) := Real.cos_pos_of_mem_Ioo ⟨by linarith, by linarith⟩",
            "    have n11 : 0 < Real.cos ((a - b) / 2) := Real.cos_pos_of_mem_Ioo ⟨by linarith, by linarith⟩",
            "    positivity",
            "  exact (pos_iff_pos_of_mul_pos (by rw [n8]; positivity)).2 (sub_pos.2 n4)",
            f"have R : ∀ x : ℝ, o.rotation (↑x) v = Real.cos x • v + Real.sin x • {J} v := fun x : ℝ => by",
            "  rw [o.rotation_apply, Real.Angle.cos_coe, Real.Angle.sin_coe]",
            f"have q1 : {A} - {P} = r • ({B} - {P}) := by",
            "  simp only [R, Real.cos_neg, Real.sin_neg, Real.cos_add, Real.sin_add, Real.cos_pi, Real.sin_pi]",
            f"  linear_combination (norm := module) e1 • v + er • {J} v",
            f"have q2 : {C} - {P} = r • ({D} - {P}) := by",
            "  simp only [R, Real.cos_pi_sub, Real.sin_pi_sub]",
            f"  linear_combination (norm := module) e1 • v - er • {J} v",
            "have q3 : r < 1 := by",
            "  rw [← mul_lt_mul_iff_of_pos_right sb, er, one_mul]",
            "  exact n4",
            "have q4 : 0 < r := (pos_iff_pos_of_mul_pos (by rw [er]; exact sa)).2 sb",
            "have m1 := K3 (-a)",
            "have m2 := K3 (π + b)",
            "have m3 := K3 a",
            "have m4 := K3 (π - b)",
            f"have m5 : Sbtw ℝ {_pa(P)} {_pa(A)} {_pa(B)} := by",
            f"  have q5 : {A} = AffineMap.lineMap {_pa(P)} {_pa(B)} r := by",
            "    rw [AffineMap.lineMap_apply, vsub_eq_sub, ← q1, vadd_eq_add, sub_add_cancel]",
            "  rw [q5]",
            "  refine sbtw_lineMap_iff.2 ⟨?_, q4, q3⟩",
            "  intro q6",
            "  rw [← q6, sub_self, smul_zero, sub_eq_zero] at q1",
            f"  exact K5 (-a) (π + b) {_SPOS} (q6.symm.trans q1.symm)",
            f"have m6 : Sbtw ℝ {_pa(P)} {_pa(C)} {_pa(D)} := by",
            f"  have q5 : {C} = AffineMap.lineMap {_pa(P)} {_pa(D)} r := by",
            "    rw [AffineMap.lineMap_apply, vsub_eq_sub, ← q2, vadd_eq_add, sub_add_cancel]",
            "  rw [q5]",
            "  refine sbtw_lineMap_iff.2 ⟨?_, q4, q3⟩",
            "  intro q6",
            "  rw [← q6, sub_self, smul_zero, sub_eq_zero] at q2",
            f"  exact K5 a (π - b) {_SPOS} (q6.symm.trans q2.symm)",
            f"have m7 : o.oangle ({A} -ᵥ {ctr}) ({C} -ᵥ {ctr}) = ↑{_pa(N)} := by",
            "  simp only [vsub_eq_sub, sub_zero]",
            "  rw [K2]",
            "  congr 1",
            "  rw [ea]",
            "  ring",
            f"have m8 : o.oangle ({D} -ᵥ {ctr}) ({B} -ᵥ {ctr}) = ↑{_pa(F)} := by",
            "  simp only [vsub_eq_sub, sub_zero]",
            "  rw [K2]",
            "  congr 1",
            "  rw [eb]",
            "  ring",
            f"have m9 : (o.oangle ({D} -ᵥ {P}) ({B} -ᵥ {P})).sign = 1 := by",
            f"  have q7 : {D} -ᵥ {P} = (-Real.cos b - p) • v + Real.sin b • {J} v := by",
            "    simp only [vsub_eq_sub, R, Real.cos_pi_sub, Real.sin_pi_sub]",
            "    module",
            f"  have q8 : {B} -ᵥ {P} = (-Real.cos b - p) • v + (-Real.sin b) • {J} v := by",
            "    simp only [vsub_eq_sub, R, Real.cos_add, Real.sin_add, Real.cos_pi, Real.sin_pi]",
            "    module",
            "  rw [q7, q8, o.oangle_sign_smul_add_smul_smul_add_smul, ← o.rotation_pi_div_two, "
            "o.oangle_rotation_self_right k1, Real.Angle.sign_coe_pi_div_two, mul_one, sign_eq_one_iff]",
            "  nlinarith")
        u = _lines("  intro v1 h", _circle_kit(False), *("  " + ln for ln in cfg),
                   _close_u(True, "o _ _ _ _ _ _ m1 m2 m3 m4 m5 m6 m7 m8 m9"))
        _agree("exterior_ss_angle", _exact(want), value)
        st = _statement("value", "eq", _binders(tuple(_groups(sig))), _answer_parts(True, "∠ D P B = "),
                        _one(value), "ℝ")
        return LeanBuilt(st, proof, uniqueness_proof=u)

    _lean_op("exterior_ss_angle_deg_deg", _forms_of("deg", "deg"), LANE_TYPED, "ℝ",
             "the angle between two secants from an outside point is half the difference of the far and near "
             "arcs: two inscribed angles and the angle sum of triangle PAD (question words: two secants from an "
             "exterior point, the arcs they cut off, the angle at P); refs: far, near")(ss_build)

    for fs, ns, gs in (("deg", "deg", "deg"),):
        name = f"exterior_ts_verdict_{fs}_{ns}_{gs}"

        def verdict_fn(args, fs=fs, ns=ns, gs=gs, name=name):
            fa, na, ga = _split_args((fs, ns, gs), args)
            check(name, 0 < na.r < fa.r and fa.r + na.r < 2 and 0 < ga.r < 1,
                  f"arcs {fa.text}, {na.text} or angle {ga.text} do not fit a tangent and a secant")
            F, N, th = fa.text, na.text, ga.text
            prop = Term(f"∃ (s : EuclideanGeometry.Sphere {_pa(_E2)}) (P T A B : {_E2}), T ∈ s ∧ A ∈ s ∧ B ∈ s ∧ "
                        f"s.IsTangentAt T line[ℝ, T, P] ∧ Sbtw ℝ P A B ∧ {_EXT_TS_NEAR} = ↑{_pa(N)} ∧ {_EXT_TS_FAR} = ↑{_pa(F)} ∧ "
                        f"{_EXT_TS_SIGN} ∧ ∠ T P B = {th}", BINDER)
            cfg = _ts_config(f"({_pa(F)} - {_pa(N)}) / 2", f"({_pa(F)} + {_pa(N)}) / 2", near=N, far=F, angle=True)
            ep = (*_top(_circle_kit(True)), *cfg,
                  "exact ⟨EuclideanGeometry.Sphere.mk 0 1, _, _, _, _, m1, m2, m3, m4, m5, m6, m7, m9, "
                  "m10.trans (by rw [ef]; ring)⟩")
            core = _ts_angle_lines(F, N, False)
            fp = ("rintro ⟨s, P, T, A, B, h1, h2, h3, h4, h5, h6, h7, h8, h30⟩",
                  f"have h31 : ∠ T P B = ({_pa(F)} - {_pa(N)}) / 2 := by",
                  *("  " + ln for ln in core),
                  "rw [h31] at h30",
                  _OPI)
            holds = 2 * ga.r == fa.r - na.r
            return holds, _ORIENTED_BINDERS, prop, "not", ep, fp, _ORIENTED_WITNESS

        _verdict_op(name, _forms_of(fs, ns, gs), "valid external angle", "reject exterior angle",
                    "a tangent-secant angle is half the difference of its arcs: `valid` builds the circle, the tangent "
                    "and the secant; `reject` computes the angle from the arcs (question words: arcs, an exterior "
                    "angle, whether they fit); refs: far, near, the angle")(verdict_fn)


_register_exterior()


# ---- the included-angle triangle gate (10.13): sides a, b and included angle θ make a triangle (positive
# area, not collinear) exactly when 0 < θ < π


def _register_sas_triangle_verdict() -> None:
    for form in ("zero", "pi", "pi_n", "deg"):
        name = f"triangle_sas_verdict_{form}"

        def fn(args, form=form, name=name):
            sa, sb = _sv(args[0]), _sv(args[1])
            _pos_lengths(name, sa, sb)
            (g,) = _split_args((form,), list(args[2:]))
            if not 0 <= g.r <= 1:
                raise LeanOpError("op_arg_type", f"{name}: the included angle {g.text} is not in [0, π]")
            a, b, th = _s(args[0]), _s(args[1]), g.text
            E = _E2
            prop = Term(_qualify_pi(f"∃ A B C : {E}, ¬ Collinear ℝ {{A, B, C}} ∧ dist C A = {a} ∧ dist C B = {b} ∧ "
                                    f"∠ A C B = {th}"), BINDER)
            holds = 0 < g.r < 1
            A, B = f"(({a} : ℝ) • v)", f"(({b} : ℝ) • o.rotation (↑({th} : ℝ)) v)"
            hp = (*_top(_circle_kit(False)),
                  f"have m1 : o.oangle {A} {B} = ↑{_pa(th)} := by",
                  "  rw [o.oangle_smul_left_of_pos _ _ (by norm_num), o.oangle_smul_right_of_pos _ _ (by norm_num), "
                  "o.oangle_rotation_self_right k1]",
                  f"have m2 : {A} ≠ 0 := smul_ne_zero (by norm_num) k1",
                  f"have m3 : {B} ≠ 0 := smul_ne_zero (by norm_num) (by simpa using k1)",
                  f"refine ⟨{A}, {B}, 0, ?_, ?_, ?_, ?_⟩",
                  "· rw [Set.pair_comm, ← EuclideanGeometry.oangle_sign_eq_zero_iff_collinear]",
                  f"  have m4 : ∡ {A} (0 : {E}) {B} = ↑{_pa(th)} := by",
                  f"    show o.oangle (_ -ᵥ (0 : {E})) (_ -ᵥ (0 : {E})) = _",
                  "    rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, m1]",
                  f"  rw [m4, SG _ (by {_OPI}) (by {_OPI})]",
                  "  decide +kernel",
                  "· rw [dist_zero_left, norm_smul, k2, mul_one, Real.norm_of_nonneg (by norm_num)]",
                  "· rw [dist_zero_left, norm_smul, LinearIsometryEquiv.norm_map, k2, mul_one, "
                  "Real.norm_of_nonneg (by norm_num)]",
                  "· rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, "
                  "o.angle_eq_abs_oangle_toReal m2 m3, m1, "
                  f"Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by {_OPI}, by {_OPI}⟩]") if holds else ()
            lemma = "collinear_of_angle_eq_zero" if g.r == 0 else "collinear_of_angle_eq_pi"
            fp = () if holds else ("rintro ⟨A, B, C, h1, h2, h3, h4⟩",
                                   f"have h5 := EuclideanGeometry.{lemma} "
                                   + ("h4" if th in ("0", "π") else "(h4.trans (by ring))"),
                                   "rw [Set.pair_comm] at h5",
                                   "exact h1 h5")
            hp, fp = tuple(_qualify_pi(ln) for ln in hp), tuple(_qualify_pi(ln) for ln in fp)
            return holds, NO_BINDERS, prop, "not", hp, fp

        _verdict_op(name, ("n", "n", *_forms_of(form)), "accept", "reject",
                    "two sides and the included angle make a triangle with positive area exactly when the angle is "
                    "strictly between 0 and π: `accept` builds it, `reject` uses `collinear_of_angle_eq_zero` or "
                    "`collinear_of_angle_eq_pi` (question words: sides a, b, the included angle, accept or reject, "
                    "whether the area is valid); refs: a, b, the angle")(fn)


_register_sas_triangle_verdict()


# ================================================================ band 11 (W-G11): synthesis and notation bridges
#
# Stages 11.1-11.19 (Spec 03 T-703, W-G11). Every op reads the question's numbers (or its readable math spans),
# computes the value with exact arithmetic, refuses a guess that reads otherwise (`value_disagrees`), and writes a
# statement that holds for the figure the question describes. Two models of the plane are used, each where Mathlib
# states the concept: `EuclideanSpace ℝ (Fin 2)` for distances, segments, lines, centroids, homotheties and
# inversions; ℂ (with `Complex.orientation`) for rotations and the signed area form, which Mathlib computes on ℂ
# (`Complex.rotation`, `Complex.areaForm`) and not on `EuclideanSpace`. A statement over ℂ carries the instance
# binder `[Fact (Module.finrank ℝ ℂ = 2)]` that `Orientation.rotation` and `Orientation.areaForm` need (Mathlib
# keeps `Complex.finrank_real_complex_fact` a local instance). A point (x, y) of ℂ is written `⟨x, y⟩`.

def _qnum(n) -> Fraction:
    """A question number as a Fraction, with its sign."""
    return _ref_num(n)


def _numl(n) -> str:
    """A question number as its Lean literal with its sign (`-99`), parenthesized where it is negative and stands
    in argument position by the caller."""
    return number_term(n).text


def _cpt(x, y) -> str:
    """The point (x, y) of ℂ as `⟨x, y⟩` (x, y Fractions or sympy rationals)."""
    return f"⟨{_lit(x)}, {_lit(y)}⟩"


def _frac_val(x) -> Fraction:
    sp = _sympy()
    x = sp.nsimplify(x) if not isinstance(x, Fraction) else x
    if isinstance(x, Fraction):
        return x
    if not x.is_Rational:
        raise LeanOpError("op_arg_type", f"{x} is not rational")
    return Fraction(int(x.p), int(x.q))


def _agree_all(op: str, wants: list, value, types: tuple = ()) -> list:
    """The Lean literals of the computed values; refuses a guess whose holes read otherwise. A hole whose type is
    not a scalar (`Set ℤ`) is compared through its Lean literal at that type."""
    vals = list(value) if isinstance(value, list) else [value]
    if len(vals) != len(wants):
        raise LeanOpError("op_typing", f"{op}: {len(wants)} holes, the guess gives {len(vals)}")
    out = []
    for i, (w, v) in enumerate(zip(wants, vals)):
        typ = types[i] if i < len(types) else "ℝ"
        if typ.startswith("Set"):
            got = v.text if hasattr(v, "text") else str(v)
            expect = LS.lean_literal(w, typ)
            if got != expect:
                raise LeanOpError("value_disagrees", f"{op}: the question gives {expect}; the guess reads {got}")
            out.append(expect)
        else:
            out.append(_agree(op, w, [v]))
    return out


def _w11_value(name: str, params: tuple, hole_types: str, why: str):
    """Register a band-11 value op whose builder returns (binders, goal parts, wanted values, proof, u). The op
    compares each wanted value with the guess's hole (`value_disagrees`) before it writes the statement."""

    def deco(fn):
        def build(args, value):
            binders, parts, want, proof, u = fn(list(args))
            if isinstance(binders, str):
                binders = _binders(tuple(_groups(binders)))
                proof = _renumber(tuple(proof), binders.hyps + 1)
            vals = list(value) if isinstance(value, list) else [value]
            _agree_all(name, list(want), vals, tuple(t.strip() for t in hole_types.split(";")))
            st = _statement("value", "eq", binders, tuple(parts), vals, hole_types)
            return LeanBuilt(st, tuple(proof), uniqueness_proof=u)

        _lean_op(name, params, LANE_TYPED, hole_types, why)(build)
        return fn

    return deco


_U_PT = ("  intro v1 v2 h\n"
         "  have k1 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) (h.symm.trans t)\n"
         "  have k2 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) (h.symm.trans t)\n"
         "  norm_num at k1 k2\n"
         "  exact ⟨k1, k2⟩")
_U_PAIR_SET = ("  intro v1 v2 h\n"
               "  have k1 := Set.singleton_eq_singleton_iff.1 (h.symm.trans t)\n"
               "  rw [Prod.mk.injEq] at k1\n"
               "  exact k1")


# ---- 11.5: the endpoint of a segment from a section point (Wbtw and a distance ratio) or a midpoint

@_w11_value("section_endpoint", ("n",) * 6, "ℝ ; ℝ",
            "P on segment AB with AP : PB = m : n is `Wbtw ℝ A P B` and `dist A P / dist P B = m / n`; then "
            "P = lineMap A B (m/(m+n)) and B follows coordinate by coordinate (question words: segment AB, point P "
            "divides AB, AP:PB = m:n, recover the endpoint B); refs: A's x, y, P's x, y, m, n")
def _section_endpoint(args):
    ax, ay, px, py, m, n = (_qnum(a) for a in args)
    if m <= 0 or n <= 0:
        raise LeanOpError("op_arg_type", f"section_endpoint: the ratio {m}:{n} is not positive")
    if (ax, ay) == (px, py):
        raise LeanOpError("op_arg_type", "section_endpoint: P = A, so AP:PB is 0 and no B exists")
    r = m / (m + n)
    bx, by = ax + (px - ax) / r, ay + (py - ay) / r
    A, P, B = _pt(ax, ay), _pt(px, py), _pt(bx, by)
    sm, sn = _numl(args[4]), _numl(args[5])
    binders = (NO_BINDERS.data("A P B", _E2).hyp(Term(f"A = {A}", REL)).hyp(Term(f"P = {P}", REL))
               .hyp(Term("Wbtw ℝ A P B", ATOM)).hyp(Term(f"dist A P / dist P B = {sm} / {sn}", REL)))
    ne = (f"have h8 : ({A} : {_E2}) ≠ B := by",
          "  rintro rfl",
          "  rw [AffineMap.lineMap_same_apply] at h7",
          f"  have h9 := congrArg (fun v : {_E2} => v {0 if ax != px else 1}) h7",
          "  norm_num at h9")
    proof = ("subst h1 h2",
             "obtain ⟨r, ⟨h5, h6⟩, h7⟩ := h3",
             *ne,
             "rw [← h7, dist_left_lineMap, dist_lineMap_right, Real.norm_of_nonneg h5, Real.norm_of_nonneg (by linarith), "
             "div_eq_div_iff (fun h9 => by rw [h9, div_zero] at h4; norm_num at h4) (by norm_num)] at h4",
             f"have h9 : ({_lit(m + n)} * r - {_lit(m)}) * dist ({A} : {_E2}) B = 0 := by linear_combination h4",
             "obtain h10 | h10 := mul_eq_zero.1 h9",
             f"· have h11 : r = {_lit(r)} := by linarith",
             "  subst h11",
             "  ext i",
             "  fin_cases i",
             f"  · have h12 := congrArg (fun v : {_E2} => v 0) h7",
             "    simp [AffineMap.lineMap_apply] at h12 ⊢",
             "    linarith",
             f"  · have h12 := congrArg (fun v : {_E2} => v 1) h7",
             "    simp [AffineMap.lineMap_apply] at h12 ⊢",
             "    linarith",
             "· exact absurd (dist_eq_zero.1 h10) h8")
    u = _lines(
        "  intro v1 v2 h",
        f"  have k1 : ({P} : {_E2}) = AffineMap.lineMap {A} {B} ({_lit(r)} : ℝ) := by",
        "    ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]",
        f"  have k2 : ({A} : {_E2}) ≠ {B} := by",
        f"    intro k3; have k4 := congrArg (fun v : {_E2} => v {0 if ax != bx else 1}) k3; norm_num at k4",
        "  have k3 := h _ _ _ rfl rfl (by rw [k1]; exact wbtw_lineMap_iff.2 (Or.inr ⟨by norm_num, by norm_num⟩)) "
        "(by rw [k1, dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ (dist_ne_zero.2 k2)]; "
        "norm_num [Real.norm_eq_abs])",
        f"  have k4 := congrArg (fun v : {_E2} => v 0) k3",
        f"  have k5 := congrArg (fun v : {_E2} => v 1) k3",
        "  norm_num at k4 k5",
        "  exact ⟨by linarith, by linarith⟩")
    return binders, ("B = !₂[", _Hole(1, False), ", ", _Hole(2, False), "]"), [bx, by], proof, u


@_w11_value("midpoint_endpoint", ("n",) * 4, "ℝ ; ℝ",
            "P is the midpoint of AB exactly when B is the reflection of A through P, `midpoint_eq_iff` and "
            "`AffineEquiv.pointReflection_apply` (question words: P is the midpoint of AB, P bisects AB, recover the "
            "other endpoint B); refs: P's x, y, A's x, y")
def _midpoint_endpoint(args):
    px, py, ax, ay = (_qnum(a) for a in args)
    bx, by = 2 * px - ax, 2 * py - ay
    A, P = _pt(ax, ay), _pt(px, py)
    binders = NO_BINDERS.data("B", _E2).hyp(Term(f"midpoint ℝ {A} B = {P}", REL))
    proof = ("rw [midpoint_eq_iff] at h1",
             "rw [← h1]",
             "ext i",
             "fin_cases i <;> norm_num [AffineEquiv.pointReflection_apply, Equiv.pointReflection_apply]")
    u = _lines("  intro v1 v2 h",
               f"  have k1 := h {_pt(bx, by)} (by rw [midpoint_eq_iff]; ext i; fin_cases i <;> "
               "norm_num [AffineEquiv.pointReflection_apply, Equiv.pointReflection_apply])",
               f"  have k2 := congrArg (fun v : {_E2} => v 0) k1",
               f"  have k3 := congrArg (fun v : {_E2} => v 1) k1",
               "  norm_num at k2 k3",
               "  exact ⟨by linarith, by linarith⟩")
    return binders, ("B = !₂[", _Hole(1, False), ", ", _Hole(2, False), "]"), [bx, by], proof, u


# ---- 11.4: where two lines y = a x + b meet, and where a line meets the x-axis

def _line_span(span, what: str) -> tuple:
    """(Lean text, slope, intercept) of a span `y = a x + b` (the question's own form, `1 * x` and `+ 0` kept)."""
    if span.kind != "Eq" or tuple(sorted(span.symbols)) != ("x", "y"):
        raise LeanOpError("op_arg_type", f"{what}: {span.ref} {span.text!r} is not a line y = a x + b")
    lhs, rhs = span.parts
    sp = _sympy()
    x = sp.Symbol("x")
    if str(lhs.value) != "y":
        raise LeanOpError("op_arg_type", f"{what}: {span.ref} {span.text!r} does not solve for y")
    poly = sp.Poly(sp.sympify(rhs.value), x)
    if poly.degree() > 1:
        raise LeanOpError("op_arg_type", f"{what}: {span.ref} {span.text!r} is not linear in x")
    a, b = _frac_val(poly.coeff_monomial(x)), _frac_val(poly.coeff_monomial(1))
    return span_term(span).text, a, b


_LINE_PROOF = ("ext ⟨x, y⟩",
               "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]",
               "constructor",
               "· rintro ⟨h1, h2⟩",
               "  constructor <;> linarith",
               "· rintro ⟨rfl, rfl⟩",
               "  norm_num")


@_w11_value("line_intersection", ("m", "m"), "ℝ ; ℝ",
            "the intersection of two lines is the one point of the solution set of their two equations "
            "(question words: the intersection of y = a x + b and y = c x + d); refs: the two line equations")
def _line_intersection(args):
    t1, a1, b1 = _line_span(args[0], "line_intersection")
    t2, a2, b2 = _line_span(args[1], "line_intersection")
    if a1 == a2:
        raise LeanOpError("op_arg_type", "line_intersection: equal slopes, no single point")
    x = (b2 - b1) / (a1 - a2)
    y = a1 * x + b1
    parts = (f"{{(x, y) : ℝ × ℝ | {t1} ∧ {t2}}} = {{(", _Hole(1, False), ", ", _Hole(2, False), ")}")
    return NO_BINDERS, parts, [x, y], _LINE_PROOF, _U_PAIR_SET


@_w11_value("x_axis_intercept", ("m",), "ℝ ; ℝ",
            "the x-axis intercept of a line is the one point of the line with y = 0 (question words: the x-axis "
            "intercept of y = a x + b); refs: the line equation")
def _x_axis_intercept(args):
    t1, a, b = _line_span(args[0], "x_axis_intercept")
    if a == 0:
        raise LeanOpError("op_arg_type", "x_axis_intercept: a horizontal line")
    parts = (f"{{(x, y) : ℝ × ℝ | {t1} ∧ y = 0}} = {{(", _Hole(1, False), ", ", _Hole(2, False), ")}")
    return NO_BINDERS, parts, [-b / a, Fraction(0)], _LINE_PROOF, _U_PAIR_SET


# ---- 11.1-11.2: Ceva and Menelaus by the side ratios BD/DC, CE/EA, AF/FB
#
# D lies on line BC, E on line CA, F on line AB (a cevian or a transversal may meet a side's extension, so the
# figure is on lines, never segments, and every ratio is a ratio of distances). Ceva is Mathlib's
# `Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line`; Mathlib has no Menelaus, so the proof derives
# the signed identity d·e·f = −(1 − d)(1 − e)(1 − f) for D = lineMap B C d, E = lineMap C A e, F = lineMap A B f
# from the collinearity of D, E, F and the independence of B − A, C − A, then takes absolute values.

_SIDE = {1: ("B", "D", "C"), 2: ("C", "E", "A"), 3: ("A", "F", "B")}
_SIDE_PARAM = {1: "d", 2: "e", 3: "f"}


def _slash_ratios(op: str, args: list, count: int) -> list:
    """The question's ratios, in order: `p/q` (two numbers one character apart) or a whole number. Every number of
    a band-11 ratio question is a ratio term, so the numbers group with no remainder."""
    out, i = [], 0
    while i < len(args):
        if i + 1 < len(args) and args[i + 1].start == args[i].end + 1:
            p, q = _qnum(args[i]), _qnum(args[i + 1])
            if q == 0:
                raise LeanOpError("op_arg_type", f"{op}: a ratio over 0")
            out.append((p / q, f"{_numl(args[i])} / {_numl(args[i + 1])}"))
            i += 2
        else:
            out.append((_qnum(args[i]), _numl(args[i])))
            i += 1
    if len(out) != count:
        raise LeanOpError("op_arity", f"{op}: {count} ratios, the question gives {len(out)}")
    for v, _ in out:
        if v <= 0:
            raise LeanOpError("op_arg_type", f"{op}: the ratio {v} is not positive")
    return out


def _ratio_text(i: int, form: str) -> tuple:
    """(numerator, denominator) of ratio i as Lean terms: `dist X Y`, `dist Y Z` (form "dist") or `|d|`,
    `|1 - d|` (form "abs")."""
    if form == "dist":
        x, y, z = _SIDE[i]
        return f"dist {x} {y}", f"dist {y} {z}"
    c = _SIDE_PARAM[i]
    return f"|{c}|", f"|1 - {c}|"


def _ratio_ending(product: str, given: dict, k: int, form: str, value: Fraction) -> tuple:
    """From `product` (num1·num2·num3 = den1·den2·den3, any arrangement) and the two given ratios (`given`: index ->
    (hypothesis, Lean text, value)), the asked ratio k as `num_k / den_k = value`. Names from h100 on are renumbered by
    the caller."""
    (i, (hi, ti, vi)), (j, (hj, _tj, vj)) = sorted(given.items())
    ni, di = _ratio_text(i, form)
    nj, dj = _ratio_text(j, form)
    nk, dk = _ratio_text(k, form)
    c = _lit(vi * vj)
    if form == "dist":
        x, y, z = _SIDE[k]
        same = ("rw [Set.pair_eq_singleton]" if k == 1 else "rw [Set.insert_eq_of_mem (Set.mem_insert _ _)]")
        zero = (f"have h108 : {nk} ≠ 0 := by",
                "  intro h109",
                f"  rw [h109, mul_zero, dist_eq_zero] at h105",
                "  rw [dist_eq_zero] at h109",
                "  subst h109 h105",
                f"  exact h1 (by {same}; exact collinear_pair ℝ _ _)")
    else:
        zero = (f"have h108 : {nk} ≠ 0 := fun h109 => by rw [h109, mul_zero, abs_eq_zero] at h105; "
                "rw [abs_eq_zero] at h109; linarith",)
    return (f"have h101 : {di} ≠ 0 := fun h102 => by rw [h102, div_zero] at {hi}; norm_num at {hi}",
            f"have h103 : {dj} ≠ 0 := fun h104 => by rw [h104, div_zero] at {hj}; norm_num at {hj}",
            f"rw [div_eq_iff h101] at {hi}",
            f"rw [div_eq_iff h103] at {hj}",
            f"have h105 : {dk} = {c} * {nk} := by",
            f"  have h106 : {di} * {dj} * ({c} * {nk} - {dk}) = 0 := by",
            f"    linear_combination {product} - {nj} * {nk} * {hi} - {ti} * {di} * {nk} * {hj}",
            "  rcases mul_eq_zero.1 h106 with h107 | h107",
            "  · exact absurd h107 (mul_ne_zero h101 h103)",
            "  · linarith",
            *zero,
            f"rw [div_eq_iff (by rw [h105]; exact mul_ne_zero (by norm_num) h108), h105]",
            "ring")


_TRI_A, _TRI_B, _TRI_C = "!₂[0, 0]", "!₂[1, 0]", "!₂[0, 1]"


def _w_lmap(p: str, q: str, t) -> str:
    return f"(AffineMap.lineMap ({p} : {_E2}) {q} ({_lit(t)} : ℝ))"


def _w_triangle() -> tuple:
    """`u` lines: k1, the triangle (0,0), (1,0), (0,1) is not collinear; k2-k4 its sides have nonzero length."""
    E = _E2
    ne = lambda name, p, q, i: (f"  have {name} : dist ({p} : {E}) {q} ≠ 0 := dist_ne_zero.2 fun h0 => by "
                                f"have k21 := congrArg (fun w : {E} => w {i}) h0; norm_num at k21")
    return (f"  have k1 : ¬ Collinear ℝ {{({_TRI_A} : {E}), {_TRI_B}, {_TRI_C}}} := by",
            "    intro k20",
            f"    obtain ⟨v, k21⟩ := (collinear_iff_of_mem (p₀ := ({_TRI_A} : {E})) (by simp)).1 k20",
            f"    obtain ⟨m, k22⟩ := k21 {_TRI_B} (by simp)",
            f"    obtain ⟨n, k23⟩ := k21 {_TRI_C} (by simp)",
            f"    have k24 := congrArg (fun w : {E} => w 0) k22",
            f"    have k25 := congrArg (fun w : {E} => w 1) k22",
            f"    have k26 := congrArg (fun w : {E} => w 1) k23",
            "    simp at k24 k25 k26",
            "    rcases k25 with k27 | k27 <;> simp [k27] at k24 k26",
            ne("k2", _TRI_B, _TRI_C, 0), ne("k3", _TRI_C, _TRI_A, 1), ne("k4", _TRI_A, _TRI_B, 0))


def _w_ratio(name: str, i: int, t, text: str) -> str:
    """`u` line: the ratio i of the witness point lineMap X Z t is `text`."""
    x, _y, z = _SIDE[i]
    pts = {"A": _TRI_A, "B": _TRI_B, "C": _TRI_C}
    pt = _w_lmap(pts[x], pts[z], t)
    ne = {1: "k2", 2: "k3", 3: "k4"}[i]
    return (f"  have {name} : dist ({pts[x]} : {_E2}) {pt} / dist {pt} {pts[z]} = {text} := by "
            f"rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ {ne}]; norm_num [Real.norm_eq_abs]")


def _triple(op: str, args: list, k: int) -> tuple:
    """(the two given ratios as {index: (Fraction, text)}, the full triple of values with product 1)."""
    rs = _slash_ratios(op, args, 2)
    idx = [i for i in (1, 2, 3) if i != k]
    given = dict(zip(idx, rs))
    vals = {i: given[i][0] for i in idx}
    vals[k] = 1 / (vals[idx[0]] * vals[idx[1]])
    return given, vals


_CEVA_FIG = (f"(A B C D E F P : {_E2}) (h1 : ¬ Collinear ℝ {{A, B, C}}) (h2 : D ∈ line[ℝ, B, C]) (h3 : E ∈ line[ℝ, C, A]) "
             "(h4 : F ∈ line[ℝ, A, B]) (h5 : P ∈ line[ℝ, A, D]) (h6 : P ∈ line[ℝ, B, E]) (h7 : P ∈ line[ℝ, C, F])")
_CEVA_PRODUCT = ("have h100 := Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line "
                 "(t := ⟨![A, B, C], affineIndependent_iff_not_collinear_set.2 h1⟩) (p := ![D, E, F]) (p' := P) "
                 "(fun i : Fin 3 => by fin_cases i <;> assumption) (fun i : Fin 3 => by fin_cases i <;> assumption)",
                 "simp [Fin.prod_univ_three] at h100")


def _ceva_witness(vals: dict) -> tuple:
    """`u` lines k5-k10: D, E, F and the common point P of the cevians for masses a, b, c at A, B, C with
    BD/DC = c/b, CE/EA = a/c, AF/FB = b/a (b = 1, c = BD/DC, a = BD/DC · CE/EA)."""
    b, c = Fraction(1), vals[1]
    a = vals[1] * vals[2]
    m = a + b + c
    D, E, F = _w_lmap(_TRI_B, _TRI_C, c / (b + c)), _w_lmap(_TRI_C, _TRI_A, a / (a + c)), _w_lmap(_TRI_A, _TRI_B, b / (a + b))
    P = _pt(b / m, c / m)
    mem = lambda name, x, y, r: (f"  have {name} : ({P} : {_E2}) ∈ line[ℝ, {x}, {y}] := mem_affineSpan_pair_iff_exists_lineMap_eq.2 "
                                 f"⟨{_lit(r)}, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩")
    pts = {1: D, 2: E, 3: F}
    return pts, (f"  have k5 : {D} ∈ line[ℝ, {_TRI_B}, {_TRI_C}] := AffineMap.lineMap_mem_affineSpan_pair _ _ _",
                 f"  have k6 : {E} ∈ line[ℝ, {_TRI_C}, {_TRI_A}] := AffineMap.lineMap_mem_affineSpan_pair _ _ _",
                 f"  have k7 : {F} ∈ line[ℝ, {_TRI_A}, {_TRI_B}] := AffineMap.lineMap_mem_affineSpan_pair _ _ _",
                 mem("k8", _TRI_A, D, (b + c) / m), mem("k9", _TRI_B, E, (a + c) / m), mem("k10", _TRI_C, F, (a + b) / m))


def _menelaus_params(vals: dict) -> dict:
    """lineMap parameters d, e, f of a transversal with the ratio magnitudes `vals`: D, E inside and F outside its
    side when BD/DC · CE/EA ≠ 1, else D outside and F the midpoint of AB (all three 1 has no transversal)."""
    r1, r2, r3 = vals[1], vals[2], vals[3]
    if r3 != 1:
        return {1: r1 / (1 + r1), 2: r2 / (1 + r2), 3: r3 / (r3 - 1)}
    if r1 == 1:
        raise LeanOpError("op_arg_type", "BD/DC = CE/EA = AF/FB = 1: D and E are midpoints, DE ∥ AB, no transversal")
    return {1: r1 / (r1 - 1), 2: r2 / (1 + r2), 3: Fraction(1, 2)}


def _menelaus_witness(vals: dict) -> tuple:
    par = _menelaus_params(vals)
    D, E, F = (_w_lmap(_TRI_B, _TRI_C, par[1]), _w_lmap(_TRI_C, _TRI_A, par[2]), _w_lmap(_TRI_A, _TRI_B, par[3]))
    d, e, f = par[1], par[2], par[3]
    dp, ep, fp = ((1 - d, d), (0, 1 - e), (f, 0))
    lam = (fp[0] - dp[0]) / (ep[0] - dp[0]) if ep[0] != dp[0] else (fp[1] - dp[1]) / (ep[1] - dp[1])
    return {1: D, 2: E, 3: F}, (
        f"  have k5 : {D} ∈ line[ℝ, {_TRI_B}, {_TRI_C}] := AffineMap.lineMap_mem_affineSpan_pair _ _ _",
        f"  have k6 : {E} ∈ line[ℝ, {_TRI_C}, {_TRI_A}] := AffineMap.lineMap_mem_affineSpan_pair _ _ _",
        f"  have k7 : {F} ∈ line[ℝ, {_TRI_A}, {_TRI_B}] := AffineMap.lineMap_mem_affineSpan_pair _ _ _",
        f"  have k8 : Collinear ℝ {{{D}, {E}, {F}}} := by",
        f"    rw [collinear_iff_of_mem (p₀ := {D}) (by simp)]",
        f"    refine ⟨{E} -ᵥ {D}, ?_⟩",
        "    simp only [Set.mem_insert_iff, Set.mem_singleton_iff, forall_eq_or_imp, forall_eq]",
        f"    refine ⟨⟨0, by simp⟩, ⟨1, by simp⟩, ⟨{_lit(lam)}, ?_⟩⟩",
        "    ext i",
        "    fin_cases i <;> norm_num [AffineMap.lineMap_apply]")


def _menelaus_core() -> tuple:
    """From h1-h5 of `_MENELAUS_FIG`: D, E, F become lineMap B C d, lineMap C A e, lineMap A B f, and h20 is the
    signed Menelaus identity; h21-h23 are the nonzero sides BC, CA, AB."""
    return ("obtain ⟨d, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2",
            "obtain ⟨e, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h3",
            "obtain ⟨f, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h4",
            "obtain ⟨v, h10⟩ := (collinear_iff_of_mem (p₀ := AffineMap.lineMap B C d) (by simp)).1 h5",
            "obtain ⟨r, h11⟩ := h10 (AffineMap.lineMap C A e) (by simp)",
            "obtain ⟨s, h12⟩ := h10 (AffineMap.lineMap A B f) (by simp)",
            "rw [← affineIndependent_iff_not_collinear_set, affineIndependent_iff_linearIndependent_vsub ℝ _ (0 : Fin 3), "
            "← linearIndependent_equiv (finSuccAboveEquiv (0 : Fin 3))] at h1",
            "have h13 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] := by",
            "  convert! h1",
            "  ext i",
            "  fin_cases i <;> rfl",
            "rw [LinearIndependent.pair_iff] at h13",
            "simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add] at h11 h12 h13",
            "have h14 := h13 (-s * (1 - d) - r * (f - 1 + d)) (s * (1 - e - d) + r * d) "
            "(by linear_combination (norm := module) s • h11 - r • h12)",
            "have h20 : d * e * f = -((1 - d) * (1 - e) * (1 - f)) := by",
            "  by_cases h15 : r = 0 ∧ s = 0",
            "  · obtain ⟨rfl, rfl⟩ := h15",
            "    have h16 := h13 (-(1 - d)) (1 - e - d) (by linear_combination (norm := module) h11)",
            "    have h17 := h13 (f - 1 + d) (-d) (by linear_combination (norm := module) h12)",
            "    linarith [h16.1, h17.2]",
            "  · rcases not_and_or.1 h15 with h15 | h15",
            "    · exact mul_left_cancel₀ h15 (by linear_combination (1 - e - d) * h14.1 + (1 - d) * h14.2)",
            "    · exact mul_left_cancel₀ h15 (by linear_combination -d * h14.1 - (f - 1 + d) * h14.2)",
            "have h21 : dist B C ≠ 0 := dist_ne_zero.2 fun h24 => by have h25 := h13 1 (-1) (by rw [h24]; module); "
            "norm_num at h25",
            "have h22 : dist C A ≠ 0 := dist_ne_zero.2 fun h24 => by have h25 := h13 0 1 (by rw [h24]; module); "
            "norm_num at h25",
            "have h23 : dist A B ≠ 0 := dist_ne_zero.2 fun h24 => by have h25 := h13 1 0 (by rw [h24]; module); "
            "norm_num at h25")


_MENELAUS_FIG = (f"(A B C D E F : {_E2}) (h1 : ¬ Collinear ℝ {{A, B, C}}) (h2 : D ∈ line[ℝ, B, C]) "
                 "(h3 : E ∈ line[ℝ, C, A]) (h4 : F ∈ line[ℝ, A, B]) (h5 : Collinear ℝ {D, E, F})")


def _register_ceva_menelaus() -> None:
    for theorem in ("ceva", "menelaus"):
        for k, asked in ((3, "af"), (1, "bd")):
            name = f"{theorem}_{asked}"

            def fn(args, theorem=theorem, k=k, name=name):
                given, vals = _triple(name, args, k)
                fig = _CEVA_FIG if theorem == "ceva" else _MENELAUS_FIG
                nb = 7 if theorem == "ceva" else 5
                hyps, gh = [], {}
                for n_, (i, (v, text)) in enumerate(sorted(given.items()), start=nb + 1):
                    num, den = _ratio_text(i, "dist")
                    hyps.append(f"(h{n_} : {num} / {den} = {text})")
                    gh[i] = (f"h{n_}", text, v)
                sig = f"{fig} {' '.join(hyps)}"
                num, den = _ratio_text(k, "dist")
                if theorem == "ceva":
                    proof = (*_CEVA_PRODUCT, *_ratio_ending("h100", gh, k, "dist", vals[k]))
                    pts, wl = _ceva_witness(vals)
                    hs = "k1 k5 k6 k7 k8 k9 k10"
                else:
                    norm = lambda i: (f"rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h{20 + i}, "
                                      "Real.norm_eq_abs, Real.norm_eq_abs]")
                    proof = (*_menelaus_core(),
                             *(f"{norm(i)} at {gh[i][0]}" for i in sorted(gh)), norm(k),
                             "have h30 : |d| * |e| * |f| = |1 - d| * |1 - e| * |1 - f| := by "
                             "simpa only [abs_mul, abs_neg] using congrArg abs h20",
                             *_ratio_ending("h30", gh, k, "abs", vals[k]))
                    pts, wl = _menelaus_witness(vals)
                    hs = "k1 k5 k6 k7 k8"
                rl = tuple(_w_ratio(f"k{30 + i}", i, _menelaus_params(vals)[i] if theorem == "menelaus"
                                    else {1: vals[1] / (1 + vals[1]), 2: (vals[1] * vals[2]) / (vals[1] * vals[2] + vals[1]),
                                          3: 1 / (vals[1] * vals[2] + 1)}[i], gh[i][1]) for i in sorted(gh))
                facts = f"{hs} {' '.join(f'k{30 + i}' for i in sorted(gh))}"
                npts = 7 if theorem == "ceva" else 6
                us = " ".join("_" * 1 for _ in range(npts))
                u = _lines("  intro v1 h", *_w_triangle(), *wl, *rl,
                           f"  exact (h {us} {facts}).symm.trans (t {us} {facts})")
                return sig, (f"{num} / {den} = ", _Hole(1, False)), [vals[k]], proof, u

            word = {"ceva": ("Ceva: the cevians AD, BE, CF meet at P, so BD·CE·AF = DC·EA·FB "
                             "(`Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line`; question words: "
                             "concurrent cevians, area form of Ceva, directed Ceva with a side extension, magnitude)"),
                    "menelaus": ("Menelaus: D, E, F on the sidelines are collinear, so BD·CE·AF = DC·EA·FB in "
                                 "magnitude (Mathlib has no Menelaus; the proof derives d·e·f = −(1 − d)(1 − e)(1 − f) "
                                 "from the collinearity; question words: transversal, Menelaus, side extension, "
                                 "magnitude)")}[theorem]
            refs = "BD/DC, CE/EA" if k == 3 else "CE/EA, AF/FB"
            _w11_value(name, ("n+",), "ℝ",
                       f"{word}; the asked ratio {'AF/FB' if k == 3 else 'BD/DC'} is the reciprocal of the product "
                       f"of the two given ratios; refs: the numbers of {refs}, each `p/q` or a whole number")(fn)


_register_ceva_menelaus()


# ---- 11.3: the centroid on a median, AG = 2/3 AM and GM = 1/3 AM

_CENTROID_G = "Finset.univ.centroid ℝ ![A, B, C]"
_CENTROID_M = "midpoint ℝ B C"
# a segment of the median: its multiple of AM, the two points it joins, and the lemma that writes it from
# G = lineMap A M (2/3)
_MEDIAN_PART = {"AG": (Fraction(2, 3), ("A", "G"), "dist_left_lineMap"), "GM": (Fraction(1, 3), ("G", "M"), "dist_lineMap_right"),
                "AM": (Fraction(1), ("A", "M"), None)}


def _register_centroid() -> None:
    """G (the centroid) and M (the midpoint of BC) are binders with a defining hypothesis only when the statement
    uses them twice; a point used once is written in place (L68)."""
    for given in ("AG", "AM", "GM"):
        for asked in ("AG", "AM", "GM"):
            if asked == given or (given, asked) == ("AM", "GM"):  # no 11.3 lane asks GM from AM
                continue
            name = f"centroid_{asked.lower()}_from_{given.lower()}"

            def fn(args, given=given, asked=asked):
                x = _qnum(args[0])
                if x <= 0:
                    raise LeanOpError("op_arg_type", f"{given} = {x} is not a positive length")
                fg, pg, lg = _MEDIAN_PART[given]
                fa, pa_, la = _MEDIAN_PART[asked]
                L = x / fg
                want = fa * L
                uses = pg + pa_
                bound = [n for n in ("G", "M") if uses.count(n) > 1]
                term = {"A": "A", "G": "G" if "G" in bound else _CENTROID_G, "M": "M" if "M" in bound else _CENTROID_M}
                seg = lambda pq: f"dist {_pa(term[pq[0]])} {_pa(term[pq[1]])}"
                defs = {"G": _CENTROID_G, "M": _CENTROID_M}
                pts = " ".join(["A B C", *bound])
                sig_h = [f"{n} = {defs[n]}" for n in bound] + [f"{seg(pg)} = {_numl(args[0])}"]
                sig = f"({pts} : {_E2}) " + " ".join(f"(h{k} : {h})" for k, h in enumerate(sig_h, start=1))
                hg = f"h{len(bound) + 1}"  # the given length
                hl = f"h{len(bound) + 2}"  # G = lineMap A M (2/3)
                proof = [f"have {hl} : {_pa(term['G'])} = AffineMap.lineMap A {_pa(term['M'])} (2 / 3 : ℝ) := by"]
                if bound:
                    proof.append("  subst " + " ".join(f"h{k}" for k in range(1, len(bound) + 1)))
                proof += ["  ext i",
                          "  simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, "
                          "AffineMap.lineMap_apply]",
                          "  ring"]
                if lg:
                    proof += [f"rw [{hl}, {lg}] at {hg}", f"norm_num [Real.norm_eq_abs] at {hg}"]
                if la and lg:
                    proof += [f"rw [{hl}, {la}]", "norm_num [Real.norm_eq_abs]", "linarith"]
                elif la:
                    proof += [f"rw [{hl}, {la}, {hg}]", "norm_num [Real.norm_eq_abs]"]
                else:
                    proof += ["linarith"]
                E = _E2
                A, B, C, G, M = "!₂[0, 0]", _pt(L, 1), _pt(L, -1), _pt(2 * L / 3, 0), _pt(L, 0)
                at = {"A": A, "G": G, "M": M}
                p, q = (at[c] for c in pg)
                kg = f"  have k1 : Finset.univ.centroid ℝ ![({A} : {E}), {B}, {C}] = {G} := by"
                km = f"  have k2 : midpoint ℝ ({B} : {E}) {C} = {M} := by"
                lit = {"A": f"({A} : {E})", "G": f"(Finset.univ.centroid ℝ ![({A} : {E}), {B}, {C}])",
                       "M": f"(midpoint ℝ ({B} : {E}) {C})"}
                lit_g = lambda n: f"({at[n]} : {E})" if n in bound or n == "A" else lit[n]
                rws = [k for n, k in (("G", "k1"), ("M", "k2")) if n in pg and n not in bound]
                k3 = (f"  have k3 : dist {lit_g(pg[0])} {lit_g(pg[1])} = {_numl(args[0])} := by "
                      + (f"rw [{', '.join(rws)}]; " if rws else "") + _NORM_DIST)
                facts = [f"k{1 if n == 'G' else 2}.symm" for n in bound] + ["k3"]
                u = _lines("  intro v1 h", kg,
                           "    ext i",
                           "    fin_cases i <;> norm_num [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, "
                           "Matrix.cons_val_two, Matrix.tail_cons, Matrix.head_cons]",
                           km,
                           "    ext i",
                           "    fin_cases i <;> norm_num [midpoint_eq_smul_add]",
                           k3,
                           f"  exact (h {' '.join(['_'] * (3 + len(bound)))} {' '.join(facts)}).symm.trans "
                           f"(t {' '.join(['_'] * (3 + len(bound)))} {' '.join(facts)})")
                return sig, (f"{seg(pa_)} = ", _Hole(1, False)), [want], proof, u

            _w11_value(name, ("n",), "ℝ",
                       f"the centroid G = (A + B + C)/3 is lineMap A M (2/3) on the median AM (M the midpoint of BC), so "
                       f"AG = 2/3·AM and GM = 1/3·AM; {asked} from {given} (question words: centroid, median AM, "
                       f"{given}, find {asked}); refs: {given}")(fn)


_register_centroid()


# ---- 11.6: rotations about the origin and reflections across the axes and y = x, in ℂ
#
# A counterclockwise rotation by θ is `Complex.orientation.rotation ↑θ` (Mathlib's `Complex.rotation` computes it as
# multiplication by exp(θi)); the orientation of ℂ is the standard one, so "counterclockwise" needs no binder. A
# clockwise rotation is the rotation by −θ, the preimage under a rotation is its `.symm`. A reflection is
# `EuclideanGeometry.reflection` across the line through 0 and a direction (1 the x-axis, i the y-axis, 1 + i y = x).

_C_FACT = "Fact (Module.finrank ℝ ℂ = 2)"
# canonical form of r·π for the rotation proof, and the simp lemmas the evaluation of exp(r·π·i) needs
_ROT_FORMS = {Fraction(1, 2): ("π / 2", ""), Fraction(-1, 2): ("-(π / 2)", " [Complex.exp_re, Complex.exp_im]"),
              Fraction(1): ("π", ""), Fraction(3, 2): ("π / 2 + π", " [Complex.exp_re, Complex.exp_im, Real.cos_add_pi, "
                                                                     "Real.sin_add_pi]")}
_U_CPT_FACT = ("  intro v1 v2 h\n"
               "  have k1 := Complex.ext_iff.1 ((@h ⟨Complex.finrank_real_complex⟩).symm.trans "
               "(@t ⟨Complex.finrank_real_complex⟩))\n"
               "  exact ⟨by simpa using k1.1, by simpa using k1.2⟩")
_U_CPT = ("  intro v1 v2 h\n"
          "  have k1 := Complex.ext_iff.1 (h.symm.trans t)\n"
          "  exact ⟨by simpa using k1.1, by simpa using k1.2⟩")


def _crot(x: Fraction, y: Fraction, r: Fraction) -> tuple:
    """The image of x + yi under the rotation by r·π (r a multiple of 1/2)."""
    turns = {Fraction(0): (1, 0), Fraction(1, 2): (0, 1), Fraction(1): (-1, 0), Fraction(3, 2): (0, -1)}
    c, s = turns[r % 2]
    return x * c - y * s, x * s + y * c


def _rot_proof(op: str, angle_text: str, r: Fraction, symm: bool) -> tuple:
    rr = -r if symm else r
    key = rr if rr in _ROT_FORMS else None
    if key is None:
        raise LeanOpError("op_arg_type", f"{op}: the angle {r}·π is not one of π/2, −π/2, π, 3π/2")
    form, args = _ROT_FORMS[key]
    if symm:
        first = (f"rw [Complex.orientation.rotation_symm, Complex.rotation, ← Real.Angle.coe_neg, Real.Angle.toCircle_coe, "
                 f"Circle.coe_exp, show (-{_pa(angle_text)} : ℝ) = {form} by ring]")
    else:
        first = (f"rw [Complex.rotation, Real.Angle.toCircle_coe, Circle.coe_exp, show ({angle_text} : ℝ) = {form} by ring]")
    return first, f"apply Complex.ext <;> simp{args}"


def _register_rotations() -> None:
    # (op name, parameters, angle from the numbers after the point, clockwise, preimage)
    def angle_deg(ns):
        return _Angle(f"{_numl(ns[0])} * π / 180", _qnum(ns[0]) / 180)

    def angle_kpi_n(ns):
        return _Angle(f"{_numl(ns[0])} * π / {_numl(ns[1])}", _qnum(ns[0]) / _qnum(ns[1]))

    table = (("rotate_ccw_deg", 1, angle_deg, False, False, "a counterclockwise rotation by d° about the origin"),
             ("rotate_cw_deg", 1, angle_deg, True, False, "a clockwise rotation by d° about the origin, the rotation by −d°"),
             ("rotate_kpi_n", 2, angle_kpi_n, False, False, "the rotation by kπ/n about the origin"),
             ("rotate_preimage_ccw_deg", 1, angle_deg, False, True,
              "the preimage under a counterclockwise rotation by d° about the origin, `.symm` of the rotation"))
    for name, na, angle, cw, symm, word in table:
        def fn(args, na=na, angle=angle, cw=cw, symm=symm, name=name):
            x, y = _qnum(args[0]), _qnum(args[1])
            a = angle(args[2:2 + na])
            r = -a.r if cw else a.r
            text = f"-{_pa(a.text)}" if cw else a.text
            img = _crot(x, y, (-r if symm else r) % 2)
            rot = f"Complex.orientation.rotation ↑({text})"
            lhs = f"({rot}).symm" if symm else rot
            proof = _rot_proof(name, text, r, symm)
            return (NO_BINDERS.inst(_C_FACT), (f"{lhs} {_cpt(x, y)} = ⟨", _Hole(1, False), ", ", _Hole(2, False), "⟩"),
                    list(img), proof, _U_CPT_FACT)

        refs = "the point's x, y, " + ("d" if na == 1 else "k, n")
        _w11_value(name, ("n",) * (2 + na), "ℝ ; ℝ",
                   f"{word}, `Complex.orientation.rotation` on the point x + yi of ℂ (question words: image or preimage "
                   f"of P = (x, y), rotation about the origin, the angle); refs: {refs}")(fn)


_register_rotations()

# the line of a reflection: (direction in ℂ, foot of x + yi on it, its lineMap parameter)
_MIRRORS = {
    "x": ("1", lambda x, y: (x, Fraction(0)), lambda x, y: x),
    "y": ("Complex.I", lambda x, y: (Fraction(0), y), lambda x, y: y),
    "diag": ("⟨1, 1⟩", lambda x, y: ((x + y) / 2, (x + y) / 2), lambda x, y: (x + y) / 2),
}


def _register_reflections() -> None:
    for key, word in (("x", "the x-axis"), ("y", "the y-axis"), ("diag", "the line y = x")):
        name = {"x": "reflect_x_axis", "y": "reflect_y_axis", "diag": "reflect_y_eq_x"}[key]

        def fn(args, key=key):
            x, y = _qnum(args[0]), _qnum(args[1])
            d, foot, par = _MIRRORS[key]
            fx, fy = foot(x, y)
            vx, vy = x - fx, y - fy
            line = f"line[ℝ, (0 : ℂ), {d}]"
            proof = (f"rw [show ({_cpt(x, y)} : ℂ) = ({_cpt(vx, vy)} : ℂ) +ᵥ ({_cpt(fx, fy)} : ℂ) by apply Complex.ext <;> norm_num]",
                     "rw [EuclideanGeometry.reflection_orthogonal_vadd]",
                     "· apply Complex.ext <;> norm_num",
                     "· rw [mem_affineSpan_pair_iff_exists_lineMap_eq]",
                     f"  exact ⟨{_lit(par(x, y))}, by apply Complex.ext <;> norm_num [AffineMap.lineMap_apply]⟩",
                     "· rw [direction_affineSpan, vectorSpan_pair, Submodule.mem_orthogonal_singleton_iff_inner_right]",
                     "  norm_num [Complex.inner]")
            return (NO_BINDERS, (f"EuclideanGeometry.reflection {line} {_cpt(x, y)} = ⟨", _Hole(1, False), ", ",
                                 _Hole(2, False), "⟩"), [fx - vx, fy - vy], proof, _U_CPT)

        _w11_value(name, ("n", "n"), "ℝ ; ℝ",
                   f"the reflection across {word}, `EuclideanGeometry.reflection` of the line through 0 and its "
                   "direction in ℂ: the foot on the line plus the negated perpendicular part "
                   f"(`reflection_orthogonal_vadd`; question words: the reflection of P = (x, y) across {word}); "
                   "refs: the point's x, y")(fn)


_register_reflections()


@_w11_value("angle_sum_mod_2pi", ("m", "m"), "ℝ",
            "the directed angle start + add reduced to [0, 2π) is `toIcoMod Real.two_pi_pos 0 (start + add)`: it lies in "
            "[0, 2π) and differs from the sum by whole turns (question words: directed angle, start, add, mod 2π); "
            "refs: the start and the added angle")
def _angle_sum_mod_2pi(args):
    a, b = _angle_of_span(args[0]), _angle_of_span(args[1])
    s = a.r + b.r
    u = s % 2
    k = (s - u) / 2
    proof = ("rw [toIcoMod_eq_iff]",
             f"exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, {int(k)}, by ring⟩")
    return (NO_BINDERS, (f"toIcoMod Real.two_pi_pos 0 ({a.term.arg()} + {b.term.arg()}) = ", _Hole(1, False)),
            [_Angle(_pi_text(u), u).value], proof, None)


# ---- 11.7: triangle area from coordinates, in ℂ
#
# The area of triangle ABC is |ω(B − A, C − A)| / 2 and its signed area for the order A, B, C is ω(B − A, C − A) / 2,
# where ω = `Complex.orientation.areaForm` (counterclockwise positive), the convention of 9.8 (`_HERON_AREA`) on the
# plane where Mathlib computes ω (`Complex.areaForm`: ω z w = (conj z · w).im). The height to a base AB is
# `Metric.infDist C line[ℝ, A, B]`.

def _c(x, y) -> str:
    return f"(⟨{_lit(x)}, {_lit(y)}⟩ : ℂ)"


def _c_q(args, i: int) -> str:
    """The question's point (n_i, n_{i+1}) as a ℂ literal written as the question writes it."""
    return f"(⟨{_numl(args[i])}, {_numl(args[i + 1])}⟩ : ℂ)"


def _area_form(args) -> tuple:
    (ax, ay), (bx, by), (cx, cy) = ((_qnum(args[i]), _qnum(args[i + 1])) for i in (0, 2, 4))
    A, B, C = _c_q(args, 0), _c_q(args, 2), _c_q(args, 4)
    w = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    return f"Complex.orientation.areaForm ({B} - {A}) ({C} - {A})", w


_U_C_FACT_EQ = ("  intro v1 h\n"
                "  exact (@h ⟨Complex.finrank_real_complex⟩).symm.trans (@t ⟨Complex.finrank_real_complex⟩)")


@_w11_value("triangle_area_coords", ("n",) * 6, "ℝ",
            "the area of the triangle with vertices A, B, C is |ω(B − A, C − A)| / 2 for the area form ω of ℂ "
            "(`Complex.areaForm`: the shoelace sum; question words: triangle with vertices (x, y), the enclosed area); "
            "refs: the three vertices' x, y in order")
def _triangle_area_coords(args):
    form, w = _area_form(args)
    if w == 0:
        raise LeanOpError("op_arg_type", "triangle_area_coords: the vertices are collinear")
    return (NO_BINDERS.inst(_C_FACT), (f"|{form}| / 2 = ", _Hole(1, False)), [abs(w) / 2],
            ("rw [Complex.areaForm]", "norm_num"), _U_C_FACT_EQ)


@_w11_value("triangle_signed_area_coords", ("n",) * 6, "ℝ",
            "the signed area of triangle ABC for the order A, B, C is ω(B − A, C − A) / 2 for the counterclockwise area "
            "form ω of ℂ (`Complex.areaForm`; question words: ordered vertices, oriented or signed area); refs: the three "
            "vertices' x, y in order")
def _triangle_signed_area_coords(args):
    form, w = _area_form(args)
    if w == 0:
        raise LeanOpError("op_arg_type", "triangle_signed_area_coords: the vertices are collinear")
    return (NO_BINDERS.inst(_C_FACT), (f"{form} / 2 = ", _Hole(1, False)), [w / 2],
            ("rw [Complex.areaForm]", "norm_num"), _U_C_FACT_EQ)


@_w11_value("triangle_height_horizontal", ("n+",), "ℝ",
            "a triangle with base AB on the line y = y0 and area S has its third vertex C at distance 2S/AB from line "
            "AB: ω(B − A, C − A) = (x_B − x_A)(C.im − y0), and `Metric.infDist C line[ℝ, A, B]` is |C.im − y0| "
            "(question words: base from (x, y0) to (x', y0), area, the height to that base); refs: the base's x, y, "
            "x', y, then the area as `p/q` or a whole number")
def _triangle_height_horizontal(args):
    if len(args) not in (5, 6):
        raise LeanOpError("op_arity", f"triangle_height_horizontal: 5 or 6 numbers, got {len(args)}")
    ax, ay, bx, by = (_qnum(a) for a in args[:4])
    if ay != by or ax == bx:
        raise LeanOpError("op_arg_type", "triangle_height_horizontal: the base is not a horizontal segment")
    (S, st), = _slash_ratios("triangle_height_horizontal", list(args[4:]), 1)
    H = 2 * S / abs(bx - ax)
    A, B = _c_q(args, 0), _c_q(args, 2)
    y0 = _numl(args[1])
    yt = f"C.im - {_pa(y0)}" if y0.startswith("-") else f"C.im - {y0}"
    line = f"(line[ℝ, {A}, {B}] : Set ℂ)"
    binders = NO_BINDERS.inst(_C_FACT).data("C", "ℂ").hyp(
        Term(f"|Complex.orientation.areaForm ({B} - {A}) (C - {A})| / 2 = {st}", REL))
    ax_t, bx_t = _numl(args[0]), _numl(args[2])
    axp = _pa(ax_t) if ax_t.startswith("-") else ax_t
    proof = (f"have h2 : Complex.orientation.areaForm ({B} - {A}) (C - {A}) = ({bx_t} - {axp}) * ({yt}) := by",
             "  rw [Complex.areaForm]",
             "  simp",
             f"have h3 : |{yt}| = {_lit(H)} := by",
             "  rw [h2, abs_mul] at h1",
             "  norm_num at h1 ⊢",
             "  linarith",
             f"have h4 : Metric.infDist C {line} = |{yt}| := by",
             "  apply le_antisymm",
             f"  · have h5 : (⟨C.re, {y0}⟩ : ℂ) ∈ line[ℝ, {A}, {B}] := mem_affineSpan_pair_iff_exists_lineMap_eq.2 "
             f"⟨((C.re - {axp}) / ({bx_t} - {axp}) : ℝ), Complex.ext (by simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add, Complex.add_re, "
             f"Complex.smul_re, Complex.sub_re, smul_eq_mul]; rw [div_mul_cancel₀ _ (by norm_num : ({bx_t} - {axp} : ℝ) ≠ 0), "
             "sub_add_cancel]) (by simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add, Complex.add_im, "
             "Complex.smul_im, Complex.sub_im, smul_eq_mul]; rw [sub_self, mul_zero, zero_add])⟩",
             "    refine (Metric.infDist_le_dist_of_mem h5).trans_eq ?_",
             f"    rw [Complex.dist_of_re_eq (z := C) (w := ⟨C.re, {y0}⟩) rfl, Real.dist_eq]",
             "  · rw [Metric.le_infDist ⟨_, left_mem_affineSpan_pair ℝ _ _⟩]",
             "    intro y h5",
             "    obtain ⟨r, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h5",
             "    rw [Complex.dist_eq]",
             "    refine le_trans ?_ (Complex.abs_im_le_norm _)",
             "    simp [AffineMap.lineMap_apply]",
             "rw [h4, h3]")
    u = _lines("  intro v1 h",
               "  haveI k0 : Fact (Module.finrank ℝ ℂ = 2) := ⟨Complex.finrank_real_complex⟩",
               f"  have k1 : |Complex.orientation.areaForm ({B} - {A}) ({_c(ax, ay + H)} - {A})| / 2 = {st} := by",
               "    rw [Complex.areaForm]",
               "    norm_num",
               "  exact (h _ k1).symm.trans (t _ k1)")
    return binders, (f"Metric.infDist C {line} = ", _Hole(1, False)), [H], proof, u


# ---- 11.8: Ptolemy's theorem solved for the other diagonal or a side (the diagonal BD is `ptolemy_diagonal`,
# lean_meta.py). Same figure, lemma and lattice-circle witness as `ptolemy_diagonal`: the asked length is the one
# unknown of AB·CD + BC·DA = AC·BD.

_PTOLEMY_NAMES = {"AB": ("A", "B"), "BC": ("B", "C"), "CD": ("C", "D"), "DA": ("D", "A"), "AC": ("A", "C"), "BD": ("B", "D")}


def _ptolemy_witness(op: str, L: dict) -> tuple:
    """Points A, B, C, D in order on a circle with the lengths `L` (AB, BC, CD, DA, AC), and its radius: a lattice
    configuration of the lengths divided by their gcd g and multiplied by m (m = 1..4, for circles of radius a
    multiple of 1/m), scaled back by g/m. A configuration similar to a lattice one is a configuration."""
    from math import gcd

    from olympiad_data.tool_records.ops import lean_meta as LM

    keys = ("AB", "BC", "CD", "DA", "AC")
    g = 0
    for k in keys:
        g = gcd(g, L[k])
    for m in range(1, 5):
        found = LM.ptolemy_configuration(*(L[k] // g * m for k in keys))
        if found is not None:
            pts, radius = found
            f = Fraction(g, m)
            return tuple((x * f, y * f) for x, y in pts), radius * f
    raise LeanOpError("op_arg_type", f"{op}: no scaled lattice circle holds {L}, so no `u`")


def _ptolemy_solve(op: str, args, given: tuple, asked: str):
    from olympiad_data.tool_records.ops import lean_meta as LM

    lengths = {}
    for span, name in zip(args, given):
        names = _PTOLEMY_NAMES[name]
        if span.kind != "Eq" or tuple(span.symbols) != names or span.parts[1].node.kind != "int":
            raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not {name} = a length")
        lengths[name] = int(span.parts[1].value)
    if min(lengths.values()) < 1:
        raise LeanOpError("op_arg_type", f"{op}: a length is not positive: {lengths}")
    L = dict(lengths)
    if asked == "AC":
        L["AC"] = Fraction(L["AB"] * L["CD"] + L["BC"] * L["DA"], L["BD"])
    elif asked == "CD":
        L["CD"] = Fraction(L["AC"] * L["BD"] - L["BC"] * L["DA"], L["AB"])
    else:
        L["BD"] = Fraction(L["AB"] * L["CD"] + L["BC"] * L["DA"], L["AC"])
    want = L[asked]
    if want <= 0 or want.denominator != 1:
        raise LeanOpError("op_arg_type", f"{op}: {asked} = {want} has no lattice configuration")
    (a, b, c, d), radius = _ptolemy_witness(op, {k: int(v) for k, v in L.items()})
    t_ac, t_bd = LM._segment_cut(a, c, b, d)
    p = (a[0] + t_ac * (c[0] - a[0]), a[1] + t_ac * (c[1] - a[1]))
    binders = (NO_BINDERS.data("A B C D P", _E2).hyp(Term("EuclideanGeometry.Cospherical {A, B, C, D}", ATOM))
               .hyp(Term("Sbtw ℝ A P C", ATOM)).hyp(Term("Sbtw ℝ B P D", ATOM)))
    for name in given:
        x, y = _PTOLEMY_NAMES[name]
        binders = binders.hyp(Term(f"dist {x} {y} = {lengths[name]}", ATOM))
    x, y = _PTOLEMY_NAMES[asked]
    proof = ("have h9 := EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical h1 h2.angle₁₂₃_eq_pi "
             "h3.angle₁₂₃_eq_pi", "rw [h4, h5, h6, h7, h8] at h9", "linarith")
    dist = "(by rw [k2]; exact k3 _ _ (by norm_num) (by norm_num))"
    sbtw = ("⟨⟨{t}, ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩, "
            "{n1}, {n2}⟩")
    ne = lambda p_, q_: (f"fun h0 => by have k6 := congrArg (fun v : {_E2} => v {0 if p_[0] != q_[0] else 1}) h0; "
                         "norm_num at k6")
    u = _lines(
        "  intro v1 h",
        "  have k2 : ∀ a b c d : ℝ, dist !₂[a, b] !₂[c, d] = √((a - c) ^ 2 + (b - d) ^ 2) := by",
        "    intro a b c d; simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
        "  have k3 : ∀ s r : ℝ, 0 ≤ r → s = r ^ 2 → √s = r := by",
        "    intro s r k4 k5; rw [k5, Real.sqrt_sq k4]",
        f"  have k4 := h {LM._pt(a)} {LM._pt(b)} {LM._pt(c)} {LM._pt(d)} {LM._pt(p)}",
        f"    ⟨!₂[0, 0], {LS.lean_rational(radius)}, by",
        "      simp only [Set.mem_insert_iff, Set.mem_singleton_iff]",
        "      rintro p (rfl | rfl | rfl | rfl) <;> rw [k2] <;> exact k3 _ _ (by norm_num) (by norm_num)⟩",
        "    " + sbtw.format(t=LS.lean_rational(t_ac), n1=ne(p, a), n2=ne(p, c)),
        "    " + sbtw.format(t=LS.lean_rational(t_bd), n1=ne(p, b), n2=ne(p, d)),
        "    " + " ".join([dist] * 5),
        "  rw [← k4, k2]",
        "  exact k3 _ _ (by norm_num) (by norm_num)")
    return binders, (f"dist {x} {y} = ", _Hole(1, False)), [want], proof, u


_w11_value("ptolemy_other_diagonal", ("m",) * 5, "ℝ",
           "Ptolemy's theorem AB·CD + BC·DA = AC·BD for a cyclic quadrilateral whose diagonals cross at P "
           "(`EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical`), solved for AC (question words: "
           "cyclic ABCD, sides AB, BC, CD, DA, diagonal BD, the other diagonal AC); refs: AB = ·, BC = ·, CD = ·, "
           "DA = ·, BD = ·, in this order")(lambda args: _ptolemy_solve("ptolemy_other_diagonal", args,
                                                                         ("AB", "BC", "CD", "DA", "BD"), "AC"))
_w11_value("ptolemy_find_bd", ("m",) * 5, "ℝ",
           "Ptolemy's theorem AB·CD + BC·DA = AC·BD for a cyclic quadrilateral whose diagonals cross at P, solved for "
           "BD, as `ptolemy_diagonal` (lean_meta.py) with the hypotheses in the question's order and a witness for "
           "every configuration similar to a lattice one (question words: cyclic ABCD, diagonal AC, sides AB, BC, CD, "
           "DA, the remaining diagonal BD); refs: AC = ·, AB = ·, BC = ·, CD = ·, DA = ·, in this order"
           )(lambda args: _ptolemy_solve("ptolemy_find_bd", args, ("AC", "AB", "BC", "CD", "DA"), "BD"))
_w11_value("ptolemy_side_cd", ("m",) * 5, "ℝ",
           "Ptolemy's theorem AB·CD + BC·DA = AC·BD for a cyclic quadrilateral whose diagonals cross at P "
           "(`EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical`), solved for the side CD (question "
           "words: cyclic ABCD, sides AB, BC, DA, diagonals AC, BD, the missing side CD); refs: AB = ·, BC = ·, DA = ·, "
           "AC = ·, BD = ·, in this order")(lambda args: _ptolemy_solve("ptolemy_side_cd", args,
                                                                         ("AB", "BC", "DA", "AC", "BD"), "CD"))


# ---- 11.9: the median to the base of an isosceles triangle, by Apollonius
# AB² + AC² = 2·(AM² + (BC/2)²) for M the midpoint of BC
# (`EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq`).

def _isqrt_q(op: str, x: Fraction) -> Fraction:
    from math import isqrt

    if x <= 0:
        raise LeanOpError("op_arg_type", f"{op}: no triangle (a squared length {x} ≤ 0)")
    p, q = isqrt(x.numerator), isqrt(x.denominator)
    if p * p != x.numerator or q * q != x.denominator:
        raise LeanOpError("op_arg_type", f"{op}: the length √{x} is not rational")
    return Fraction(p, q)


_APOLLONIUS = "have h5 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq A B C"


def _iso_witness(m: Fraction, b: Fraction) -> tuple:
    """A = (0, m), B = (−b/2, 0), C = (b/2, 0), M = (0, 0): `u` lines k1 (midpoint) and the distances."""
    A, B, C, M = _pt(0, m), _pt(-b / 2, 0), _pt(b / 2, 0), "!₂[0, 0]"
    return (A, B, C, M), (f"  have k1 : ({M} : {_E2}) = midpoint ℝ {B} {C} := by",
                          "    ext i",
                          "    fin_cases i <;> norm_num [midpoint_eq_smul_add]")


def _register_isosceles() -> None:
    E = _E2

    def median(args):
        s, b = _qnum(args[0]), _qnum(args[1])
        m = _isqrt_q("isosceles_median_length", s * s - b * b / 4)
        ts, tb = _numl(args[0]), _numl(args[1])
        sig = f"(A B C : {E}) (h1 : dist A B = {ts}) (h2 : dist A C = {ts}) (h3 : dist B C = {tb})"
        proof = (_APOLLONIUS.replace("h5", "h4"), "rw [h1, h2, h3] at h4",
                 f"have h5 : dist A (midpoint ℝ B C) ^ 2 = {_lit(m)} ^ 2 := by linarith",
                 "exact (pow_left_inj₀ dist_nonneg (by norm_num) two_ne_zero).1 h5")
        (A, B, C, M), _ = _iso_witness(m, b)
        u = _lines("  intro v1 h",
                   f"  have k2 : dist ({A} : {E}) {B} = {ts} := by {_NORM_DIST}",
                   f"  have k3 : dist ({A} : {E}) {C} = {ts} := by {_NORM_DIST}",
                   f"  have k4 : dist ({B} : {E}) {C} = {tb} := by {_NORM_DIST}",
                   "  exact (h _ _ _ k2 k3 k4).symm.trans (t _ _ _ k2 k3 k4)")
        return sig, ("dist A (midpoint ℝ B C) = ", _Hole(1, False)), [m], proof, u

    def base(args):
        s, m = _qnum(args[0]), _qnum(args[1])
        b = 2 * _isqrt_q("isosceles_base_from_median", s * s - m * m)
        ts, tm = _numl(args[0]), _numl(args[1])
        sig = (f"(A B C : {E}) (h1 : dist A B = {ts}) (h2 : dist A C = {ts}) "
               f"(h3 : dist A (midpoint ℝ B C) = {tm})")
        proof = (_APOLLONIUS.replace("h5", "h4"), "rw [h1, h2, h3] at h4",
                 f"have h5 : dist B C ^ 2 = {_lit(b)} ^ 2 := by linarith",
                 "exact (pow_left_inj₀ dist_nonneg (by norm_num) two_ne_zero).1 h5")
        (A, B, C, M), wl = _iso_witness(m, b)
        u = _lines("  intro v1 h", *wl,
                   f"  have k2 : dist ({A} : {E}) {B} = {ts} := by {_NORM_DIST}",
                   f"  have k3 : dist ({A} : {E}) {C} = {ts} := by {_NORM_DIST}",
                   f"  have k4 : dist ({A} : {E}) (midpoint ℝ {B} {C}) = {tm} := by rw [← k1]; {_NORM_DIST}",
                   "  exact (h _ _ _ k2 k3 k4).symm.trans (t _ _ _ k2 k3 k4)")
        return sig, ("dist B C = ", _Hole(1, False)), [b], proof, u

    def side(args):
        b, m = _qnum(args[0]), _qnum(args[1])
        s = _isqrt_q("isosceles_side_from_median", m * m + b * b / 4)
        tb, tm = _numl(args[0]), _numl(args[1])
        sig = (f"(A B C : {E}) (h1 : dist A B = dist A C) (h2 : dist B C = {tb}) "
               f"(h3 : dist A (midpoint ℝ B C) = {tm})")
        proof = (_APOLLONIUS.replace("h5", "h4"), "rw [← h1, h2, h3] at h4",
                 f"have h5 : dist A B ^ 2 = {_lit(s)} ^ 2 := by linarith",
                 "exact (pow_left_inj₀ dist_nonneg (by norm_num) two_ne_zero).1 h5")
        (A, B, C, M), wl = _iso_witness(m, b)
        u = _lines("  intro v1 h", *wl,
                   f"  have k2 : dist ({A} : {E}) {B} = dist ({A} : {E}) {C} := by {_NORM_DIST}",
                   f"  have k3 : dist ({B} : {E}) {C} = {tb} := by {_NORM_DIST}",
                   f"  have k4 : dist ({A} : {E}) (midpoint ℝ {B} {C}) = {tm} := by rw [← k1]; {_NORM_DIST}",
                   "  exact (h _ _ _ k2 k3 k4).symm.trans (t _ _ _ k2 k3 k4)")
        return sig, ("dist A B = ", _Hole(1, False)), [s], proof, u

    why = ("Apollonius' theorem AB² + AC² = 2·(AM² + (BC/2)²) for the median AM "
           "(`EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq`) in an isosceles "
           "triangle AB = AC, solved for ")
    _w11_value("isosceles_median_length", ("n", "n"), "ℝ", why + "the median AM (question words: AB = AC, base BC, "
               "median or median-altitude AM); refs: the equal side, the base")(median)
    _w11_value("isosceles_base_from_median", ("n", "n"), "ℝ", why + "the base BC (question words: equal sides, the "
               "median to the base, the base); refs: the equal side, the median")(base)
    _w11_value("isosceles_side_from_median", ("n", "n"), "ℝ", why + "the equal side (question words: base, the median "
               "or median-altitude to it, the equal sides); refs: the base, the median")(side)


_register_isosceles()


# ---- 11.11: homotheties (`AffineMap.homothety O k`; `dist_center_homothety`: OX' = |k|·OX)
#
# "Maps radius r1 to radius r2" is a radius segment cY of length r1 whose image has length r2; the image of a segment
# has length |k| times its length (the proof's h4, from `AffineMap.homothety_apply`). Directed distances on a line
# through O are coordinates in ℝ.

_HOM = "AffineMap.homothety"
_HOM_SEG = (f"have h4 : dist ({_HOM} O k c) ({_HOM} O k Y) = ‖k‖ * dist c Y := by",
            f"  rw [{_HOM}_apply, {_HOM}_apply, dist_vadd_cancel_right, dist_eq_norm, ← smul_sub, norm_smul, "
            "vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub]",
            "rw [h4, h1] at h2")
_HOM_FIG = f"(O X c Y : {_E2}) (k : ℝ)"


def _hom_radii(args) -> tuple:
    r1, r2 = _qnum(args[0]), _qnum(args[1])
    if r1 <= 0 or r2 <= 0:
        raise LeanOpError("op_arg_type", f"radii {r1}, {r2} are not positive")
    return r1, r2


def _hom_witness(r1, r2, x_point: str, k_text: str = "") -> tuple:
    """`u` lines k1 (cY has length r1) and k2 (its image under the homothety at 0 with ratio r2/r1 has length r2)."""
    E = _E2
    Y = _pt(r1, 0)
    k = k_text or _pa(_lit(r2 / r1))
    return (f"  have k1 : dist (0 : {E}) {Y} = {_lit(r1)} := by {_NORM_DIST}",
            f"  have k2 : dist ({_HOM} (0 : {E}) ({k} : ℝ) 0) ({_HOM} (0 : {E}) ({k} : ℝ) {Y}) = {_lit(r2)} := by",
            f"    rw [{_HOM}_apply, {_HOM}_apply, dist_vadd_cancel_right, dist_eq_norm, ← smul_sub, norm_smul, "
            "vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub, k1]",
            "    norm_num")


@_w11_value("homothety_image_distance", ("n", "n", "n"), "ℝ",
            "a homothety at O with ratio k scales every length by |k|: a radius r1 maps to r2, so |k| = r2/r1, and "
            "OX' = |k|·OX (`dist_center_homothety`; question words: homothety centered at O, radius r1 to radius r2, "
            "OX, the image distance OX'); refs: r1, r2, OX")
def _homothety_image_distance(args):
    r1, r2 = _hom_radii(args)
    x = _qnum(args[2])
    sig = (f"{_HOM_FIG} (h1 : dist c Y = {_numl(args[0])}) (h2 : dist ({_HOM} O k c) ({_HOM} O k Y) = {_numl(args[1])}) "
           f"(h3 : dist O X = {_numl(args[2])})")
    proof = (*_HOM_SEG, f"rw [dist_center_homothety, h3]", "linarith")
    X = _pt(x, 0)
    u = _lines("  intro v1 h", *_hom_witness(r1, r2, X),
               f"  have k3 : dist (0 : {_E2}) {X} = {_lit(x)} := by {_NORM_DIST}",
               "  exact (h _ _ _ _ _ k1 k2 k3).symm.trans (t _ _ _ _ _ k1 k2 k3)")
    return sig, (f"dist O ({_HOM} O k X) = ", _Hole(1, False)), [r2 / r1 * x], proof, u


@_w11_value("homothety_preimage_distance", ("n", "n", "n"), "ℝ",
            "a homothety at O with ratio k scales lengths by |k| = r2/r1 (a radius r1 maps to r2), so OX = OX'/|k| "
            "(`dist_center_homothety`; question words: homothety centered at O, radius r1 to radius r2, the image "
            "distance OX', the original distance OX); refs: r1, r2, OX'")
def _homothety_preimage_distance(args):
    r1, r2 = _hom_radii(args)
    y = _qnum(args[2])
    sig = (f"{_HOM_FIG} (h1 : dist c Y = {_numl(args[0])}) (h2 : dist ({_HOM} O k c) ({_HOM} O k Y) = {_numl(args[1])}) "
           f"(h3 : dist O ({_HOM} O k X) = {_numl(args[2])})")
    proof = (*_HOM_SEG, f"have h5 : ‖k‖ = {_lit(r2 / r1)} := by linarith",
             "rw [dist_center_homothety, h5] at h3", "linarith")
    x = y * r1 / r2
    X = _pt(x, 0)
    u = _lines("  intro v1 h", *_hom_witness(r1, r2, X),
               f"  have k3 : dist (0 : {_E2}) ({_HOM} (0 : {_E2}) ({_pa(_lit(r2 / r1))} : ℝ) {X}) = {_lit(y)} := by",
               f"    rw [dist_center_homothety]",
               f"    {_NORM_DIST}",
               "  exact (h _ _ _ _ _ k1 k2 k3).symm.trans (t _ _ _ _ _ k1 k2 k3)")
    return sig, ("dist O X = ", _Hole(1, False)), [x], proof, u


@_w11_value("homothety_inverse_scale", ("n", "n"), "ℝ",
            "the inverse of the homothety at O with ratio k is the homothety with ratio k' = 1/k (k'·k = 1, read off "
            "a point other than O), and a radius r1 mapping to r2 gives |k| = r2/r1, so |k'| = r1/r2 (question words: "
            "homothety, radius r1 to r2, the scale factor of the inverse map); refs: r1, r2")
def _homothety_inverse_scale(args):
    r1, r2 = _hom_radii(args)
    sig = (f"(O c Y : {_E2}) (k k' : ℝ) (h1 : dist c Y = {_numl(args[0])}) "
           f"(h2 : dist ({_HOM} O k c) ({_HOM} O k Y) = {_numl(args[1])}) "
           f"(h3 : ∀ P : {_E2}, {_HOM} O k' ({_HOM} O k P) = P)")
    proof = (*_HOM_SEG,
             f"have h5 : ∀ P : {_E2}, (k' * k - 1) • (P -ᵥ O) = 0 := fun (P : {_E2}) => by",
             f"  have h6 := h3 P",
             f"  rw [← {_HOM}_mul_apply, {_HOM}_apply] at h6",
             "  rw [sub_smul, one_smul, sub_eq_zero]",
             "  exact ((eq_vadd_iff_vsub_eq _ _ _).1 h6.symm).symm",
             "have h7 : k' * k = 1 := by",
             "  by_contra h8",
             "  have h9 := (smul_eq_zero.1 (h5 c)).resolve_left (sub_ne_zero.2 h8)",
             "  have h10 := (smul_eq_zero.1 (h5 Y)).resolve_left (sub_ne_zero.2 h8)",
             "  rw [vsub_eq_zero_iff_eq] at h9 h10",
             "  rw [h9, h10, dist_self] at h1",
             "  norm_num at h1",
             "have h11 : ‖k'‖ * ‖k‖ = 1 := by rw [← norm_mul, h7, norm_one]",
             f"have h12 : ‖k‖ = {_lit(r2 / r1)} := by linarith",
             "rw [h12] at h11",
             "linarith")
    k = _pa(_lit(r2 / r1))
    kp = _pa(_lit(r1 / r2))
    u = _lines("  intro v1 h", *_hom_witness(r1, r2, ""),
               f"  have k3 : ∀ P : {_E2}, {_HOM} (0 : {_E2}) ({kp} : ℝ) ({_HOM} 0 ({k} : ℝ) P) = P := fun (P : {_E2}) => by",
               f"    rw [← {_HOM}_mul_apply]",
               "    norm_num",
               "  exact (h _ _ _ _ _ k1 k2 k3).symm.trans (t _ _ _ _ _ k1 k2 k3)")
    return sig, ("‖k'‖ = ", _Hole(1, False)), [r1 / r2], proof, u


@_w11_value("homothety_compose", ("n+",), "ℝ",
            "two homotheties at one center O with ratios k1, k2 send X to X'' with OX'' = |k2|·|k1|·OX "
            "(`dist_center_homothety` twice; question words: two homotheties share center O, scales k1 then k2, OX, "
            "OX''); refs: the two scales (each `p/q` or a whole number), then OX")
def _homothety_compose(args):
    if len(args) < 3:
        raise LeanOpError("op_arity", "homothety_compose: two scales and OX")
    (k1, t1), (k2, t2) = _slash_ratios("homothety_compose", list(args[:-1]), 2)
    x = _qnum(args[-1])
    sig = f"(O X : {_E2}) (h1 : dist O X = {_numl(args[-1])})"
    proof = ("rw [dist_center_homothety, dist_center_homothety, h1]", "norm_num")
    X = _pt(x, 0)
    u = _lines("  intro v1 h", f"  have k1 : dist (0 : {_E2}) {X} = {_lit(x)} := by {_NORM_DIST}",
               "  exact (h _ _ k1).symm.trans (t _ _ k1)")
    return (sig, (f"dist O ({_HOM} O ({t2} : ℝ) ({_HOM} O ({t1} : ℝ) X)) = ", _Hole(1, False)), [k1 * k2 * x], proof, u)


@_w11_value("homothety_directed", ("n+",), "ℝ",
            "on a line through O a homothety with ratio k sends the directed distance OX = X − O to k·(X − O) "
            "(`AffineMap.homothety_apply`; question words: negative scale k, directed OX, directed OX'); refs: k as "
            "`p/q` or a whole number with its sign, then OX")
def _homothety_directed(args):
    if len(args) not in (2, 3):
        raise LeanOpError("op_arity", "homothety_directed: a scale and OX")
    if len(args) == 3:
        k, kt = _qnum(args[0]) / _qnum(args[1]), f"{_numl(args[0])} / {_numl(args[1])}"
    else:
        k, kt = _qnum(args[0]), _numl(args[0])
    x = _qnum(args[-1])
    sig = f"(O X : ℝ) (h1 : X - O = {_numl(args[-1])})"
    proof = (f"rw [{_HOM}_apply, vsub_eq_sub, vadd_eq_add, smul_eq_mul, h1]", "ring")
    u = _lines("  intro v1 h", f"  have k1 : ({_lit(x)} : ℝ) - 0 = {_lit(x)} := by norm_num",
               "  exact (h _ _ k1).symm.trans (t _ _ k1)")
    return sig, (f"{_HOM} O ({kt} : ℝ) X - O = ", _Hole(1, False)), [k * x], proof, u


# ---- 11.12: inversion in a circle (`EuclideanGeometry.inversion O R`; `dist_center_inversion`: OP' = R²/OP)

@_w11_value("inversion_image_distance", ("n", "n"), "ℝ",
            "inversion at O with radius R sends P to P' with OP' = R²/OP (`EuclideanGeometry.dist_center_inversion`; "
            "question words: inversion centered at O, radius R, OP, OP'); refs: R, OP")
def _inversion_image_distance(args):
    R, a = _qnum(args[0]), _qnum(args[1])
    if R <= 0 or a <= 0:
        raise LeanOpError("op_arg_type", f"inversion_image_distance: R = {R}, OP = {a} must be positive")
    sig = f"(O P : {_E2}) (h1 : dist O P = {_numl(args[1])})"
    proof = ("rw [EuclideanGeometry.dist_center_inversion, h1]", "norm_num")
    P = _pt(a, 0)
    u = _lines("  intro v1 h", f"  have k1 : dist (0 : {_E2}) {P} = {_lit(a)} := by {_NORM_DIST}",
               "  exact (h _ _ k1).symm.trans (t _ _ k1)")
    return sig, (f"dist O (EuclideanGeometry.inversion O {_numl(args[0])} P) = ", _Hole(1, False)), [R * R / a], proof, u


@_w11_value("inversion_preimage_distance", ("n", "n"), "ℝ",
            "inversion at O with radius R sends P to P' with OP' = R²/OP, so OP = R²/OP' (OP ≠ 0, else OP' = 0) "
            "(`EuclideanGeometry.dist_center_inversion`; question words: inversion radius R, the image distance OP', "
            "the original distance OP); refs: R, OP'")
def _inversion_preimage_distance(args):
    R, b = _qnum(args[0]), _qnum(args[1])
    if R <= 0 or b <= 0:
        raise LeanOpError("op_arg_type", f"inversion_preimage_distance: R = {R}, OP' = {b} must be positive")
    sig = f"(O P : {_E2}) (h1 : dist O (EuclideanGeometry.inversion O {_numl(args[0])} P) = {_numl(args[1])})"
    proof = ("rw [EuclideanGeometry.dist_center_inversion] at h1",
             "have h2 : dist O P ≠ 0 := fun h3 => by rw [h3, div_zero] at h1; norm_num at h1",
             "rw [div_eq_iff h2] at h1", "linarith")
    a = R * R / b
    P = _pt(a, 0)
    u = _lines("  intro v1 h",
               f"  have k1 : dist (0 : {_E2}) (EuclideanGeometry.inversion 0 {_numl(args[0])} {P}) = {_lit(b)} := by",
               f"    rw [EuclideanGeometry.dist_center_inversion]",
               f"    {_NORM_DIST}",
               "  exact (h _ _ k1).symm.trans (t _ _ k1)")
    return sig, ("dist O P = ", _Hole(1, False)), [a], proof, u


@_w11_value("inversion_radius", ("n", "n"), "ℝ",
            "inversion at O with radius R > 0 sends P to P' with OP·OP' = R² (`EuclideanGeometry.dist_center_inversion`), "
            "so R = √(OP·OP') (question words: inversion centered at O maps P to P', OP, OP', the radius R); refs: "
            "OP, OP'")
def _inversion_radius(args):
    a, b = _qnum(args[0]), _qnum(args[1])
    if a <= 0 or b <= 0:
        raise LeanOpError("op_arg_type", "inversion_radius: OP, OP' must be positive")
    R = _isqrt_q("inversion_radius", a * b)
    sig = (f"(O P : {_E2}) (R : ℝ) (h1 : 0 < R) (h2 : dist O P = {_numl(args[0])}) "
           f"(h3 : dist O (EuclideanGeometry.inversion O R P) = {_numl(args[1])})")
    proof = ("rw [EuclideanGeometry.dist_center_inversion, h2] at h3",
             f"have h4 : R ^ 2 = {_lit(R)} ^ 2 := by linarith",
             "exact (pow_left_inj₀ h1.le (by norm_num) two_ne_zero).1 h4")
    P = _pt(a, 0)
    u = _lines("  intro v1 h", f"  have k1 : dist (0 : {_E2}) {P} = {_lit(a)} := by {_NORM_DIST}",
               f"  have k2 : dist (0 : {_E2}) (EuclideanGeometry.inversion 0 ({_lit(R)} : ℝ) {P}) = {_lit(b)} := by",
               "    rw [EuclideanGeometry.dist_center_inversion, k1]",
               "    norm_num",
               "  exact (h _ _ _ (by norm_num) k1 k2).symm.trans (t _ _ _ (by norm_num) k1 k2)")
    return sig, ("R = ", _Hole(1, False)), [R], proof, u


# ---- 11.10: mass points (`Finset.centerMass`: the balance point of masses at points)
#
# Masses m at points are the weights of `Finset.univ.centerMass`; the balance point of masses on B and C is D, so
# D = lineMap B C (m_C/(m_B + m_C)) and BD : DC = m_C : m_B. The proofs rewrite each centre of mass as a `lineMap`
# point (`module`), then read the ratio off `dist_left_lineMap` and `dist_lineMap_right`.

def _cm(weights, points: str) -> str:
    """`Finset.univ.centerMass ![(w1 : ℝ), w2, …] ![points]` from the weights' Lean literals."""
    return f"Finset.univ.centerMass ![({weights[0]} : ℝ), {', '.join(weights[1:])}] ![{points}]"


def _cm_line(name: str, hyp: str, pts: str, lhs: str, a: str, b: str, t, extra: str = "") -> tuple:
    """`have name : lhs = lineMap a b t` (`module`), after rewriting with the centre-of-mass hypothesis `hyp` when
    `lhs` is a name it defines ("" when `lhs` is the centre of mass itself)."""
    three = "Fin.sum_univ_three, Fin.sum_univ_three" if pts == 3 else "Fin.sum_univ_two, Fin.sum_univ_two"
    cons = "Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two, Matrix.tail_cons, Matrix.head_cons" \
        if pts == 3 else "Matrix.cons_val_zero, Matrix.cons_val_one"
    return (f"have {name} : {lhs} = AffineMap.lineMap {a} {b} ({_lit(t)} : ℝ) := by",
            f"  rw [{hyp + ', ' if hyp else ''}{extra}Finset.centerMass, {three}, AffineMap.lineMap_apply{', AffineMap.lineMap_apply' if extra else ''}]",
            f"  simp only [{cons}, vsub_eq_sub, vadd_eq_add]",
            "  module")


def _pos_masses(op: str, *ms) -> None:
    if any(m <= 0 for m in ms):
        raise LeanOpError("op_arg_type", f"{op}: the masses {[str(m) for m in ms]} are not all positive")


_U_BC_NE = f"  have k1 : (0 : {_E2}) ≠ !₂[1, 0] := fun h0 => by have k3 := congrArg (fun w : {_E2} => w 0) h0; norm_num at k3"


@_w11_value("mass_side_ratio", ("n", "n"), "ℝ",
            "masses m_B, m_C at B and C balance at D = centerMass (D = lineMap B C (m_C/(m_B + m_C))), so "
            "BD : DC = m_C : m_B (question words: masses m_B and m_C at B and C, the ratio BD/DC); refs: m_B, m_C")
def _mass_side_ratio(args):
    mb, mc = _qnum(args[0]), _qnum(args[1])
    _pos_masses("mass_side_ratio", mb, mc)
    sig = f"(B C D : {_E2}) (h1 : B ≠ C) (h2 : D = {_cm([_numl(args[0]), _numl(args[1])], 'B, C')})"
    proof = (*_cm_line("h3", "h2", 2, "D", "B", "C", mc / (mb + mc)),
             "rw [h3, dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ (dist_ne_zero.2 h1)]",
             "norm_num [Real.norm_eq_abs]")
    u = _lines("  intro v1 h", _U_BC_NE, "  exact (h _ _ _ k1 rfl).symm.trans (t _ _ _ k1 rfl)")
    return sig, ("dist B D / dist D C = ", _Hole(1, False)), [mc / mb], proof, u


@_w11_value("mass_balance", ("n", "n", "n"), "ℝ",
            "masses m_A, m_B, m_C at the vertices: D is the balance point of B and C and P the centre of mass of "
            "all three, so P = lineMap A D ((m_B + m_C)/(m_A + m_B + m_C)) and AP : PD = (m_B + m_C) : m_A "
            "(question words: vertex masses at A, B, C, cevian AD, the ratio AP/PD); refs: m_A, m_B, m_C")
def _mass_balance(args):
    ma, mb, mc = (_qnum(a) for a in args)
    _pos_masses("mass_balance", ma, mb, mc)
    w = [_numl(a) for a in args]
    D = _cm(w[1:], "B, C")  # used once in the statement: written in place (L68)
    sig = f"(A B C P : {_E2}) (h1 : ¬ Collinear ℝ {{A, B, C}}) (h2 : P = {_cm(w, 'A, B, C')})"
    proof = (*_cm_line("h3", "", 2, D, "B", "C", mc / (mb + mc)),
             *_cm_line("h4", "h2", 3, "P", "A", f"({D})", (mb + mc) / (ma + mb + mc), extra="h3, "),
             f"have h5 : A ≠ {D} := fun h6 => h1 (by rw [h6, h3]; exact collinear_insert_of_mem_affineSpan_pair "
             "(AffineMap.lineMap_mem_affineSpan_pair _ _ _))",
             "rw [h4, dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ (dist_ne_zero.2 h5)]",
             "norm_num [Real.norm_eq_abs]")
    u = _lines("  intro v1 h", *_w_triangle()[:10],
               "  exact (h _ _ _ _ k1 rfl).symm.trans (t _ _ _ _ k1 rfl)")
    return sig, (f"dist A P / dist P ({D}) = ", _Hole(1, False)), [(mb + mc) / ma], proof, u


@_w11_value("mass_normalize", ("n", "n", "n"), "ℕ ; ℕ ; ℕ",
            "a mass assignment is a ratio; its normalized form divides every mass by the gcd of the three "
            "(`Nat.gcd`; question words: raw masses a:b:c, the normalized ratio); refs: the three masses")
def _mass_normalize(args):
    ms = [_qnum(a) for a in args]
    if any(m <= 0 or m.denominator != 1 for m in ms):
        raise LeanOpError("op_arg_type", f"mass_normalize: the masses {[str(m) for m in ms]} are not positive integers")
    from math import gcd

    a, b, c = (int(m) for m in ms)
    g = gcd(gcd(a, b), c)
    la, lb, lc = (_numl(x) for x in args)
    sig = f"(g : ℕ) (h1 : g = Nat.gcd (Nat.gcd {la} {lb}) {lc})"
    proof = ("subst h1", "norm_num")
    u = _lines("  intro v1 v2 v3 h",
               "  have k1 := (h _ rfl).symm.trans (t _ rfl)",
               "  simp only [Prod.mk.injEq] at k1",
               "  exact k1")
    return (sig, (f"({la} / g, {lb} / g, {lc} / g) = (", _Hole(1, False), ", ", _Hole(2, False), ", ",
                  _Hole(3, False), ")"), [a // g, b // g, c // g], proof, u)


@_w11_value("mass_cevian_split", ("n+",), "ℝ",
            "cevians AD and BE meet at P with BD/DC = r and CE/EA = s: write D = lineMap B C d, E = lineMap C A e, "
            "P = lineMap A D x; the ratios give d and e, and P on BE gives two linear equations in the basis "
            "B − A, C − A (the triangle is not degenerate), so AP/PD = (1 + r)/(r s), the mass-point answer with "
            "masses r s, 1, r at A, B, C (question words: cevians AD and BE concur at P, BD/DC, CE/EA, the ratio "
            "AP/PD); refs: the numbers of BD/DC and CE/EA, each `p/q` or a whole number")
def _mass_cevian_split(args):
    (r, tr), (s, ts) = _slash_ratios("mass_cevian_split", list(args), 2)
    if r <= 0 or s <= 0:
        raise LeanOpError("op_arg_type", "mass_cevian_split: the ratios are not positive")
    d, e = r / (1 + r), s / (1 + s)
    x = (1 - e) / ((1 - e) * (1 - d) + d)
    sig = (f"(A B C D E P : {_E2}) (h1 : ¬ Collinear ℝ {{A, B, C}}) (h2 : Sbtw ℝ B D C) (h3 : Sbtw ℝ C E A) "
           f"(h4 : dist B D / dist D C = {tr}) (h5 : dist C E / dist E A = {ts}) (h6 : P ∈ line[ℝ, A, D]) "
           "(h7 : P ∈ line[ℝ, B, E])")
    ratio = lambda h, hn, hs, hne: (
        f"rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ {hn}, Real.norm_of_nonneg {hs}, "
        f"Real.norm_of_nonneg (by linarith), div_eq_iff (sub_ne_zero.2 (Ne.symm {hne}))] at {h}")
    proof = ("obtain ⟨⟨d, ⟨h8, h9⟩, rfl⟩, h10, h11⟩ := h2",
             "obtain ⟨⟨e, ⟨h12, h13⟩, rfl⟩, h14, h15⟩ := h3",
             "obtain ⟨x, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h6",
             "obtain ⟨y, h16⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h7",
             "rw [← affineIndependent_iff_not_collinear_set, affineIndependent_iff_linearIndependent_vsub ℝ _ (0 : Fin 3), "
             "← linearIndependent_equiv (finSuccAboveEquiv (0 : Fin 3))] at h1",
             "have h17 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] := by",
             "  convert! h1",
             "  ext i",
             "  fin_cases i <;> rfl",
             "rw [LinearIndependent.pair_iff] at h17",
             "have h18 : d ≠ 1 := fun h19 => h11 (by rw [h19, AffineMap.lineMap_apply_one])",
             "have h19 : e ≠ 1 := fun h20 => h15 (by rw [h20, AffineMap.lineMap_apply_one])",
             "simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add] at h16 h17",
             "have h20 : dist B C ≠ 0 := dist_ne_zero.2 fun h21 => by have h22 := h17 1 (-1) (by rw [h21]; module); "
             "norm_num at h22",
             "have h21 : dist C A ≠ 0 := dist_ne_zero.2 fun h22 => by have h23 := h17 0 1 (by rw [h22]; module); "
             "norm_num at h23",
             ratio("h4", "h20", "h8", "h18"),
             ratio("h5", "h21", "h12", "h19"),
             "have h22 := h17 (1 - y - x * (1 - d)) (y * (1 - e) - x * d) (by linear_combination (norm := module) h16)",
             f"have h23 : d = {_lit(d)} := by linarith",
             f"have h24 : e = {_lit(e)} := by linarith",
             "subst h23 h24",
             f"have h25 : x = {_lit(x)} := by linarith [h22.1, h22.2]",
             f"have h26 : A ≠ AffineMap.lineMap B C ({_lit(d)} : ℝ) := fun h27 => by",
             f"  have h28 := h17 (1 - {_pa(_lit(d))}) ({_lit(d)}) (by rw [h27]; simp only [AffineMap.lineMap_apply, "
             "vsub_eq_sub, vadd_eq_add]; module)",
             "  norm_num at h28",
             "rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ (dist_ne_zero.2 h26), h25]",
             "norm_num [Real.norm_eq_abs]")
    # the witness: masses a = r s, b = 1, c = r at A = (0, 0), B = (1, 0), C = (0, 1)
    D, E = _w_lmap(_TRI_B, _TRI_C, d), _w_lmap(_TRI_C, _TRI_A, e)
    m = r * s + 1 + r
    P = _pt(1 / m, r / m)
    ne = lambda nm, p, q, i: (f"fun {nm} => by have k30 := congrArg (fun w : {_E2} => w {i}) {nm}; "
                              "norm_num [AffineMap.lineMap_apply] at k30")
    mem = lambda name, a_, b_, t: (f"  have {name} : ({P} : {_E2}) ∈ line[ℝ, {a_}, {b_}] := "
                                   f"mem_affineSpan_pair_iff_exists_lineMap_eq.2 ⟨{_lit(t)}, by ext i; fin_cases i <;> "
                                   "norm_num [AffineMap.lineMap_apply]⟩")
    u = _lines("  intro v1 h", *_w_triangle(),
               f"  have k5 : Sbtw ℝ ({_TRI_B} : {_E2}) {D} {_TRI_C} := ⟨⟨{_lit(d)}, ⟨by norm_num, by norm_num⟩, rfl⟩, "
               f"{ne('k31', D, _TRI_B, 1)}, {ne('k31', D, _TRI_C, 0)}⟩",
               f"  have k6 : Sbtw ℝ ({_TRI_C} : {_E2}) {E} {_TRI_A} := ⟨⟨{_lit(e)}, ⟨by norm_num, by norm_num⟩, rfl⟩, "
               f"{ne('k31', E, _TRI_C, 1)}, {ne('k31', E, _TRI_A, 1)}⟩",
               f"  have k7 : dist ({_TRI_B} : {_E2}) {D} / dist {D} {_TRI_C} = {tr} := by "
               "rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ k2]; norm_num [Real.norm_eq_abs]",
               f"  have k8 : dist ({_TRI_C} : {_E2}) {E} / dist {E} {_TRI_A} = {ts} := by "
               "rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ k3]; norm_num [Real.norm_eq_abs]",
               mem("k9", _TRI_A, D, (1 + r) / m), mem("k10", _TRI_B, E, (r * s + r) / m),
               "  exact (h _ _ _ _ _ _ k1 k5 k6 k7 k8 k9 k10).symm.trans (t _ _ _ _ _ _ k1 k5 k6 k7 k8 k9 k10)")
    return sig, ("dist A P / dist P D = ", _Hole(1, False)), [(1 + r) / (r * s)], proof, u


# ---- 11.13: the angle bisector theorem (W-G10's `_bisector_core`: two laws of sines)

@_w11_value("bisector_side_ratio", ("n", "n"), "ℝ",
            "the angle bisector theorem BD·AC = DC·AB gives AB : AC = BD : DC (question words: angle bisector AD "
            "divides BC into BD and DC, the side ratio AB:AC); refs: BD, DC")
def _bisector_side_ratio(args):
    r, s_ = _qnum(args[0]), _qnum(args[1])
    _pos_lengths("bisector_side_ratio", r, s_)
    sig = f"{_BISECTOR_FIG} (h4 : dist B D = {_numl(args[0])}) (h5 : dist D C = {_numl(args[1])})"
    proof = (*_bisector_core(6),
             "have h13 : A ≠ C := fun h14 => h1 (by rw [h14, Set.insert_eq_of_mem (by simp)]; exact collinear_pair ℝ B C)",
             "rw [h4, h5] at h11",
             "rw [div_eq_iff (dist_ne_zero.2 h13)]",
             "linarith")
    a = r + s_
    if r == s_:
        u = _bisector_iso_pin(r)
    else:
        k = Fraction(2) if 2 * abs(r - s_) < a else (1 + a / abs(r - s_)) / 2
        u = _bisector_pin(r * k, s_ * k, a, "  intro v1 h", _bisector_use("dBD dDC", 1))
    return sig, ("dist A B / dist A C = ", _Hole(1, False)), [r / s_], proof, u


def _bisector_iso_pin(r) -> str:
    """`u` of `bisector_side_ratio` when BD = DC = r: AB = AC is forced, so `_bisector_pin` (a scalene witness)
    does not apply; the witness is A = (0, 1), B = (−r, 0), C = (r, 0), D = (0, 0)."""
    E = _E2
    hb = _lit(r)
    A, B, C = "!₂[0, 1]", f"!₂[-{hb}, 0]", f"!₂[{hb}, 0]"
    return _lines(
        "  intro v1 h",
        f"  have g1 : ¬ Collinear ℝ {{({A} : {E}), {B}, {C}}} := by",
        "    intro k20",
        f"    obtain ⟨v, k21⟩ := (collinear_iff_of_mem (p₀ := ({A} : {E})) (by simp)).1 k20",
        f"    obtain ⟨m, k22⟩ := k21 {B} (by simp)",
        f"    obtain ⟨n, k23⟩ := k21 {C} (by simp)",
        f"    have e1 := congrArg (fun w : {E} => w 0) k22",
        f"    have e2 := congrArg (fun w : {E} => w 1) k22",
        f"    have e3 := congrArg (fun w : {E} => w 0) k23",
        f"    have e4 := congrArg (fun w : {E} => w 1) k23",
        "    simp at e1 e2 e3 e4",
        "    have e5 : (m * v 0) * (n * v 1) - (n * v 0) * (m * v 1) = 0 := by ring",
        "    nlinarith [e1, e2, e3, e4, e5]",
        f"  have g2 : Sbtw ℝ ({B} : {E}) 0 {C} := by",
        "    refine ⟨⟨1 / 2, ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩, "
        f"?_, ?_⟩ <;> intro k5 <;> have k6 := congrArg (fun v : {E} => v 0) k5 <;> norm_num at k6",
        f"  have g3 : ∠ ({B} : {E}) {A} 0 = ∠ (0 : {E}) {A} {C} := by",
        "    unfold EuclideanGeometry.angle InnerProductGeometry.angle",
        "    norm_num [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]",
        f"  have dBD : dist ({B} : {E}) 0 = {hb} := by {_NORM_DIST}",
        f"  have dDC : dist (0 : {E}) {C} = {hb} := by {_NORM_DIST}",
        "  exact (h _ _ _ _ g1 g2 g3 dBD dDC).symm.trans (t _ _ _ _ g1 g2 g3 dBD dDC)")


@_w11_value("bisector_scaled_total", ("n", "n", "n"), "ℝ",
            "a bisector that splits BC in the ratio m : n with unit q puts BD = m·q and DC = n·q, and D between B "
            "and C gives BC = BD + DC (`Wbtw.dist_add_dist`; question words: angle bisector splits BC in ratio "
            "m:n, scale q, the full length BC); refs: m, n, q")
def _bisector_scaled_total(args):
    m, n, q = (_qnum(a) for a in args)
    _pos_lengths("bisector_scaled_total", m, n, q)
    sm, sn, sq = (_numl(a) for a in args)
    sig = f"(B C D : {_E2}) (h1 : Sbtw ℝ B D C) (h2 : dist B D = {sm} * {sq}) (h3 : dist D C = {sn} * {sq})"
    x, y = m * q, n * q
    E = _E2
    C = _pt(x + y, 0)
    u = _lines("  intro v1 h",
               f"  have k1 : Sbtw ℝ (0 : {E}) {_pt(x, 0)} {C} := by",
               f"    refine ⟨⟨{_lit(x / (x + y))}, ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> "
               f"norm_num [AffineMap.lineMap_apply]⟩, ?_, ?_⟩ <;> intro k5 <;> "
               f"have k6 := congrArg (fun v : {E} => v 0) k5 <;> norm_num at k6",
               f"  have k2 : dist (0 : {E}) {_pt(x, 0)} = {sm} * {sq} := by {_NORM_DIST}",
               f"  have k3 : dist ({_pt(x, 0)} : {E}) {C} = {sn} * {sq} := by {_NORM_DIST}",
               "  exact (h _ _ _ k1 k2 k3).symm.trans (t _ _ _ k1 k2 k3)")
    return (sig, ("dist B C = ", _Hole(1, False)), [x + y], ("rw [← h1.wbtw.dist_add_dist, h2, h3]", "norm_num"), u)


# the bisector verdict of 9.9 (W-G10) under the labels of the 11.13 sibling (§8 of band-11 synthesis-ratios.md)
_verdict_op("bisector_split_verdict", ("n", "n", "n", "n"), "valid split", "reject split",
            "a cevian AD with BD, DC of a triangle with sides AB, AC can bisect the angle at A exactly when "
            "BD : DC = AB : AC: `valid split` builds the triangle and its bisector, `reject split` applies the angle "
            "bisector theorem (question words: AD splits BC into BD and DC, AB, AC, whether the split matches an "
            "angle bisector); refs: BD, DC, AB, AC")(_bisector_verdict)


# ---- 11.16: the complex plane as rotations (ℂ; a value `⟨re, im⟩`)
#
# A complex answer `a+bi` is the point `⟨a, b⟩ : ℂ` (two ℝ holes; the lane's `read:` lines spell the DSL forms
# `i`, `−i`, `a+bi`, `a−bi` and a real `a`). The question's `z = p + q i` prints through the transcriber with the
# letter i as `Complex.I`.

def _complex_of_span(op: str, span) -> tuple:
    """(p, q, Lean text) of a question equation `z = p + q i` (p, q rational; q may be 0)."""
    from olympiad_data.tool_records.ops import lean_algebra as LA
    from olympiad_data.tool_records.ops import transcribe as TR

    sp = _sympy()
    lhs, rhs = LA._rel(span)
    if lhs.kind != "sym" or any(x != "i" for x in LA._letters(rhs)):
        raise LeanOpError("op_arg_type", f"{op}: {span.ref} {span.text!r} is not z = p + q i")
    i = sp.Symbol("i")
    e = sp.expand(LA._value(rhs))
    p, q = e.subs(i, 0), e.coeff(i)
    if sp.expand(e - p - q * i) != 0 or not (p.is_Rational and q.is_Rational):
        raise LeanOpError("op_arg_type", f"{op}: {span.ref} {span.text!r} is not z = p + q i with rational p, q")
    text = LA._term(LA._subst(rhs, "i", TR.Node("sym", (), "Complex.I"))).text
    return _frac_val(p), _frac_val(q), text


def _register_times_i() -> None:
    for name, sign, word in (("complex_times_i", 1, "i"), ("complex_times_neg_i", -1, "−i")):
        def fn(args, sign=sign, name=name):
            p, q, z = _complex_of_span(name, args[0])
            want = [-q * sign, p * sign]  # i (p + q i) = −q + p i
            lhs = f"Complex.I * ({z} : ℂ) = " if sign == 1 else f"-Complex.I * ({z} : ℂ) = "
            return (NO_BINDERS, (lhs + "⟨", _Hole(1, False), ", ", _Hole(2, False), "⟩"), want,
                    ("apply Complex.ext <;> simp",), _U_CX_NB)

        _w11_value(name, ("m",), "ℝ ; ℝ",
                   f"multiplying by {word} rotates the plane by {'+' if sign == 1 else '−'}π/2: "
                   f"{word}·(p + q i) = {'−q + p i' if sign == 1 else 'q − p i'}, read off the real and imaginary parts "
                   f"(`Complex.ext`; question words: {word}z for z = p + q i); refs: the equation z = …")(fn)


_register_times_i()


@_w11_value("exp_i_angle", ("m",), "ℝ ; ℝ",
            "Euler's formula e^{it} = cos t + i sin t (`Complex.exp_mul_I`), at a multiple of π/2 where cos and sin "
            "are 0 or ±1 (question words: e^{it} for t = …); refs: the equation t = …")
def _exp_i_angle(args):
    a = _angle_of_span(args[0])
    sp = _sympy()
    c, s = sp.cos(a.value), sp.sin(a.value)
    if not (c.is_Rational and s.is_Rational):
        raise LeanOpError("op_arg_type", f"exp_i_angle: cos and sin of {a.text} are not rational")
    if a.r == 0:
        lhs, proof = "Complex.exp (↑(0 : ℝ) * Complex.I) = ", ("rw [Complex.exp_mul_I]", "apply Complex.ext <;> simp")
    else:
        lhs = f"Complex.exp (↑({a.text}) * Complex.I) = "
        proof = (f"rw [Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin, {', '.join(_trig_rewrites(a.r))}]",
                 "apply Complex.ext <;> simp")
    u = ("  intro v1 v2 h\n"
         "  have k1 := h.symm.trans t\n"
         "  rw [Complex.ext_iff] at k1\n"
         "  exact k1")
    return NO_BINDERS, (lhs + "⟨", _Hole(1, False), ", ", _Hole(2, False), "⟩"), [_frac_val(c), _frac_val(s)], proof, u


@_w11_value("angle_mod_2pi", ("m",), "ℝ",
            "a directed angle reduced mod 2π is `toIcoMod Real.two_pi_pos 0 t`: it lies in [0, 2π) and differs from "
            "t by whole turns (question words: u mod 2π for the directed angle t = …); refs: the equation t = …")
def _angle_mod_2pi(args):
    a = _angle_of_span(args[0])
    u_ = a.r % 2
    k = (a.r - u_) / 2
    proof = ("rw [toIcoMod_eq_iff]",
             f"exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, {int(k)}, by ring⟩")
    return (NO_BINDERS, (f"toIcoMod Real.two_pi_pos 0 ({a.text}) = ", _Hole(1, False)),
            [_Angle(_pi_text(u_), u_).value], proof, None)


@_w11_value("root_unity_arg", ("n", "n"), "ℝ",
            "the k-th n-th root of unity is w_k = exp(2πik/n); its principal argument is 2πk/n reduced to (−π, π] "
            "(`Complex.arg_exp_mul_I`: `toIocMod Real.two_pi_pos (-π)`; question words: n-th roots of unity, the "
            "index k, arg(w_k)); refs: n, k")
def _root_unity_arg(args):
    n, k = _qnum(args[0]), _qnum(args[1])
    if n <= 0 or n.denominator != 1 or k < 0 or k.denominator != 1:
        raise LeanOpError("op_arg_type", f"root_unity_arg: n = {n}, k = {k} is not a root of unity index")
    t = 2 * k / n
    r = t - 2 * ((t + 1) // 2)  # into (−1, 1]
    if r <= -1:
        r += 2
    m = (t - r) / 2
    ln, lk = _numl(args[0]), _numl(args[1])
    proof = ("rw [Complex.arg_exp_mul_I, toIocMod_eq_iff]",
             f"exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, {int(m)}, by ring⟩")
    return (NO_BINDERS, (f"Complex.arg (Complex.exp (↑(2 * π * {lk} / {ln}) * Complex.I)) = ", _Hole(1, False)),
            [_Angle(_pi_text(r), r).value], proof, None)


# ---- trigonometric values at rational multiples of π (11.17-11.19)
#
# `_trig_rewrites(r)` is the `rw` chain that brings `Real.cos (rπ)` and `Real.sin (rπ)` together to closed form:
# W-G10's `_trig_steps` (9.x) reduces each function to the base angles Mathlib names; cos and sin share the reduced
# form of the angle, so one `show … by ring` rewrites the angle for both.

def _trig_rewrites(r: Fraction) -> list:
    """The `rw` items that turn cos (rπ) and sin (rπ), written `_pi_text(r)`, into closed forms."""
    text = _pi_text(r)
    fc, lc, _ = _trig_steps("cos", r)
    fs, ls, _ = _trig_steps("sin", r)
    if fc != fs:
        raise LeanOpError("op_arg_type", f"cos and sin at {text} reduce to different forms ({fc}, {fs})")
    head = [] if fc == text else [f"show ({text} : ℝ) = {fc} by ring"]
    return head + list(lc) + list(ls)


def _trig_values(r: Fraction) -> tuple:
    sp = _sympy()
    a = sp.Rational(r.numerator, r.denominator) * sp.pi
    return sp.nsimplify(sp.cos(a)), sp.nsimplify(sp.sin(a))


def _irrational(*vals) -> bool:
    return any(not _sympy().sympify(v).is_Rational for v in vals)


def _close(vals, closer: str = "norm_num") -> tuple:
    """The closing lines after the values are in closed form: `norm_num` evaluates rational parts; a part with a
    square root is left as one linear goal in √n, which `ring` closes."""
    return (closer, "ring") if _irrational(*vals) else (closer,)


# ---- 11.17: coordinate notation (points and vectors of `EuclideanSpace ℝ (Fin 2)`)

def _pts(args, k: int) -> list:
    """The question's k points (x, y) as `!₂[x, y]` texts, numbers written as the question writes them."""
    return [_pt_text(args[2 * i], args[2 * i + 1]) for i in range(k)]


def _pt_text(x, y) -> str:
    return f"!₂[{_numl(x)}, {_numl(y)}]"


def _pt_vals(args, k: int) -> list:
    return [(_qnum(args[2 * i]), _qnum(args[2 * i + 1])) for i in range(k)]


_EXT_PT = ("ext i", "fin_cases i <;> norm_num")


def _sqrt_dist_proof(value, lemma: str) -> tuple:
    """`dist`/`‖·‖` of `EuclideanSpace` written as √(sum of squares) and solved by `sqrt_eq_iff_mul_self_eq`."""
    head = (f"rw [{lemma}, Real.sqrt_eq_iff_mul_self_eq (by positivity) (by positivity)]",
            "norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]")
    if _irrational(value):
        sp = _sympy()
        n = [a for a in sp.sympify(value).atoms(sp.Pow) if a.exp == sp.Rational(1, 2)]
        hints = ", ".join(f"Real.sq_sqrt (show (0 : ℝ) ≤ {a.base} by norm_num)" for a in n)
        return (*head, f"nlinarith [{hints}]")
    return head


@_w11_value("pt_distance", ("n",) * 4, "ℝ",
            "the distance of two points of the plane is √((x₂ − x₁)² + (y₂ − y₁)²) (`EuclideanSpace.dist_eq`; "
            "question words: the distance between (x₁, y₁) and (x₂, y₂), AB); refs: x₁, y₁, x₂, y₂")
def _pt_distance(args):
    (x1, y1), (x2, y2) = _pt_vals(args, 2)
    sp = _sympy()
    d = sp.sqrt(sp.Rational(str((x2 - x1) ** 2 + (y2 - y1) ** 2)))
    A, B = _pts(args, 2)
    return (NO_BINDERS, (f"dist ({A} : {_E2}) {B} = ", _Hole(1, False)), [d],
            _sqrt_dist_proof(d, "EuclideanSpace.dist_eq"), None)


@_w11_value("pt_midpoint", ("n",) * 4, "ℝ ; ℝ",
            "the midpoint of AB is (A + B)/2 coordinate by coordinate (`midpoint_eq_smul_add`; question words: "
            "midpoint, halfway from A to B); refs: x₁, y₁, x₂, y₂")
def _pt_midpoint(args):
    (x1, y1), (x2, y2) = _pt_vals(args, 2)
    A, B = _pts(args, 2)
    return (NO_BINDERS, (f"midpoint ℝ ({A} : {_E2}) {B} = !₂[", _Hole(1, False), ", ", _Hole(2, False), "]"),
            [(x1 + x2) / 2, (y1 + y2) / 2], ("ext i", "fin_cases i <;> norm_num [midpoint_eq_smul_add]"), _U_PT_NB)


_U_PT_NB = ("  intro v1 v2 h\n"
            "  have k1 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) (h.symm.trans t)\n"
            "  have k2 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) (h.symm.trans t)\n"
            "  norm_num at k1 k2\n"
            "  exact ⟨k1, k2⟩")


@_w11_value("pt_add_vector", ("n",) * 4, "ℝ ; ℝ",
            "a point P moved by a vector v is P + v coordinate by coordinate (question words: P, v, P + v, move P "
            "by v); refs: P's x, y, v's x, y")
def _pt_add_vector(args):
    (px, py), (vx, vy) = _pt_vals(args, 2)
    P, v = _pts(args, 2)
    return (NO_BINDERS, (f"({P} : {_E2}) + {v} = !₂[", _Hole(1, False), ", ", _Hole(2, False), "]"),
            [px + vx, py + vy], _EXT_PT, _U_PT_NB)


@_w11_value("pt_vector_between", ("n",) * 4, "ℝ ; ℝ",
            "the vector AB is B − A (`-ᵥ`; question words: vector AB, from A to B); refs: A's x, y, B's x, y")
def _pt_vector_between(args):
    (ax, ay), (bx, by) = _pt_vals(args, 2)
    A, B = _pts(args, 2)
    return (NO_BINDERS, (f"({B} : {_E2}) -ᵥ {A} = !₂[", _Hole(1, False), ", ", _Hole(2, False), "]"),
            [bx - ax, by - ay], _EXT_PT, _U_PT_NB)


@_w11_value("polar_to_cartesian", ("n", "m"), "ℝ ; ℝ",
            "the point with polar coordinates (r, t) is (r cos t, r sin t), with cos and sin at a multiple of π/6 or "
            "π/4 in closed form (question words: r, t, the cartesian (x, y)); refs: r, the equation t = …")
def _polar_to_cartesian(args):
    r = _qnum(args[0])
    a = _angle_of_span(args[1])
    c, s = _trig_values(a.r)
    sr = _numl(args[0])
    vals = [r * c, r * s]
    proof = (f"rw [{', '.join(_trig_rewrites(a.r))}, Prod.mk.injEq]", "constructor <;> ring")
    return (NO_BINDERS, (f"({sr} * Real.cos ({a.text}), {sr} * Real.sin ({a.text})) = (", _Hole(1, False), ", ",
                         _Hole(2, False), ")"), vals, proof, _U_PAIR)


_U_PAIR = ("  intro v1 v2 h\n"
           "  have k1 := h.symm.trans t\n"
           "  rw [Prod.mk.injEq] at k1\n"
           "  exact k1")


@_w11_value("cartesian_to_polar", ("n", "n"), "ℝ ; ℝ",
            "the polar coordinates of a point (x, y) ≠ 0 on an axis are r = ‖x + y i‖ and t = arg (x + y i) "
            "(`Complex.arg_eq_pi_div_two_iff`, `Complex.arg_eq_pi_iff`; question words: P = (x, y), (r, t)); "
            "refs: x, y")
def _cartesian_to_polar(args):
    x, y = _qnum(args[0]), _qnum(args[1])
    z = f"(⟨{_numl(args[0])}, {_numl(args[1])}⟩ : ℂ)"
    if x == 0 and y > 0:
        t, lemma = Fraction(1, 2), "Complex.arg_eq_pi_div_two_iff.2 ⟨rfl, by norm_num⟩"
    elif y == 0 and x < 0:
        t, lemma = Fraction(1), "Complex.arg_eq_pi_iff.2 ⟨by norm_num, rfl⟩"
    else:
        raise LeanOpError("op_arg_type", f"cartesian_to_polar: ({x}, {y}) is not on the positive y-axis or the "
                                         "negative x-axis, where the angle needs no convention")
    proof = (f"rw [{lemma}, Complex.norm_def, Complex.normSq_mk]", "norm_num")
    sp = _sympy()
    rr = sp.sqrt(sp.Rational(str(x * x + y * y)))
    return (NO_BINDERS, (f"(‖{z}‖, Complex.arg {z}) = (", _Hole(1, False), ", ", _Hole(2, False), ")"),
            [rr, _Angle(_pi_text(t), t).value], proof, _U_PAIR)


def _register_intervals() -> None:
    kinds = {"cc": ("Set.Icc", "[a, b]"), "co": ("Set.Ico", "[a, b)"), "oc": ("Set.Ioc", "(a, b]"), "oo": ("Set.Ioo", "(a, b)")}
    for kind, (setname, shape) in kinds.items():
        def fn(args, kind=kind, setname=setname):
            a, b, x = (_qnum(v) for v in args)
            lo = a <= x if kind[0] == "c" else a < x
            hi = x <= b if kind[1] == "c" else x < b
            prop = binop(Term(f"({_numl(args[2])} : ℝ)", ATOM), "∈", Term(f"{setname} {_numl_arg(args[0])} {_numl_arg(args[1])}", MUL))
            return lo and hi, NO_BINDERS, prop, "rel", ("norm_num",), ("norm_num",)

        _verdict_op(f"interval_member_{kind}", ("n", "n", "n"), "true", "false",
                    f"x lies in the interval {shape} exactly when its two endpoint inequalities hold (`{setname}`, "
                    f"`Set.mem_{setname[4:]}`; question words: interval {shape}, is x included, x in I); refs: a, b, x")(fn)


def _numl_arg(n) -> str:
    """A question number as a function argument: parenthesized when negative."""
    t = _numl(n)
    return f"({t})" if t.startswith("-") else t


_register_intervals()


def _zero_vector(args, zero: str):
    x, y = _qnum(args[0]), _qnum(args[1])
    v = _pt_text(args[0], args[1])
    prop = binop(Term(f"({v} : {_E2})", ATOM), "=", Term(zero, ATOM))
    i = 0 if x != 0 else 1
    fp = ("intro h1", f"have h2 := congrArg (fun w : {_E2} => w {i}) h1", "norm_num at h2")
    return x == 0 and y == 0, NO_BINDERS, prop, "rel", _EXT_PT, fp


@_verdict_op("zero_vector_verdict", ("n", "n"), "true", "false",
             "a vector of the plane is the zero vector exactly when both coordinates are 0 (question words: v = "
             "(x, y), the zero vector); refs: x, y")
def _zero_vector_verdict(args):
    return _zero_vector(args, "0")


@_verdict_op("zero_vector_verdict_eq", ("n", "n", "n"), "true", "false",
             "a vector of the plane is the zero vector exactly when both coordinates are 0 (question words: v = "
             "(x, y), is v = 0); refs: x, y, the 0 of v = 0")
def _zero_vector_verdict_eq(args):
    if _qnum(args[2]) != 0:
        raise LeanOpError("op_arg_type", "zero_vector_verdict_eq: the compared vector is not 0")
    return _zero_vector(args[:2], _numl(args[2]))


def _register_int_sets() -> None:
    forms = {"oc": ("{a} < x ∧ x ≤ {b}", lambda a, b, x: a < x <= b), "co": ("{a} ≤ x ∧ x < {b}", lambda a, b, x: a <= x < b),
             "cc": ("{a} ≤ x ∧ x ≤ {b}", lambda a, b, x: a <= x <= b), "oo": ("{a} < x ∧ x < {b}", lambda a, b, x: a < x < b)}
    for kind, (cond, test) in forms.items():
        def fn(args, cond=cond, test=test):
            a, b = _qnum(args[0]), _qnum(args[1])
            if a.denominator != 1 or b.denominator != 1:
                raise LeanOpError("op_arg_type", "an integer interval with non-integer endpoints")
            members = [x for x in range(int(a) - 1, int(b) + 2) if test(a, b, x)]
            text = cond.format(a=_numl(args[0]), b=_numl(args[1]))
            return _int_set_statement(text, members, ("omega",))

        _w11_value(f"int_set_{kind}", ("n", "n"), "Set ℤ",
                   f"the integers x with {cond.format(a='a', b='b')} are listed by `omega` (question words: S = "
                   "{x in Z | …}, write the list); refs: a, b")(fn)


def _int_set_statement(cond: str, members: list, tail: tuple) -> tuple:
    if members:
        proof = ("ext x", "simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]", *tail)
    else:
        proof = ("ext x", "simp only [Set.mem_setOf_eq, Set.mem_empty_iff_false, iff_false]", *tail)
    val = set(members)
    return NO_BINDERS, (f"{{x : ℤ | {cond}}} = ", _Hole(1, False)), [val], proof, None


_register_int_sets()


@_w11_value("int_set_square_le", ("n", "n"), "Set ℤ",
            "the integers with x² ≤ c lie between −√c and √c (`nlinarith`), and `interval_cases` lists them "
            "(question words: S = {x in Z | x^2 <= c}); refs: the exponent 2, c")
def _int_set_square_le(args):
    e, c = _qnum(args[0]), _qnum(args[1])
    if e != 2 or c < 0 or c.denominator != 1:
        raise LeanOpError("op_arg_type", "int_set_square_le: x^2 <= c with a whole c >= 0")
    m = max(k for k in range(0, int(c) + 2) if k * k <= c)
    members = [x for x in range(-m, m + 1)]
    tail = ("constructor", "· intro h1", f"  have h2 : x ≤ {m} := by nlinarith", f"  have h3 : -{m} ≤ x := by nlinarith",
            "  interval_cases x <;> simp",
            f"· rintro ({' | '.join(['rfl'] * len(members))}) <;> norm_num")
    proof = ("ext x", "simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]", *tail)
    return (NO_BINDERS, (f"{{x : ℤ | x ^ {_numl(args[0])} ≤ {_numl(args[1])}}} = ", _Hole(1, False)),
            [set(members)], proof, None)


@_w11_value("int_set_square_eq_neg", ("n", "n"), "Set ℤ",
            "no integer square is negative (`sq_nonneg`), so {x | x² = c} is empty for c < 0 (question words: "
            "S = {x in Z | x^2 = c}); refs: the exponent 2, c")
def _int_set_square_eq_neg(args):
    e, c = _qnum(args[0]), _qnum(args[1])
    if e != 2 or c >= 0:
        raise LeanOpError("op_arg_type", "int_set_square_eq_neg: x^2 = c with c < 0")
    return _int_set_statement(f"x ^ {_numl(args[0])} = {_numl(args[1])}", [], ("nlinarith [sq_nonneg x]",))


# ---- 11.18: complex numbers written `a+bi` in plain text (ℂ)
#
# The question writes `z=2-3i` outside math mode, so the transcriber reads only the numbers: the real part with its
# sign, and the magnitude of the imaginary part. The sign between them is in the op's name (`_p`: `a+bi`, `_m`:
# `a-bi`; `_pm` for the two numbers z, w), chosen by the lane's op line from the question text. The statement
# writes the number as the question does: `2 - 3 * Complex.I`.

def _cx_parts(op: str, re_arg, im_arg, sign: str) -> tuple:
    """(p, q, Lean text) of the question's `a±bi`."""
    p, b = _qnum(re_arg), _qnum(im_arg)
    if b < 0:
        raise LeanOpError("op_arg_type", f"{op}: the imaginary magnitude {b} is negative")
    q = b if sign == "p" else -b
    return p, q, f"{_numl(re_arg)} {'+' if sign == 'p' else '-'} {_numl(im_arg)} * Complex.I"


def _cx_value_parts(vals) -> tuple:
    return ("⟨", _Hole(1, False), ", ", _Hole(2, False), "⟩")


def _cx_close(vals) -> tuple:
    return _close(vals, "norm_num [Complex.ext_iff]")


_CX_NORM = ("rw [Complex.norm_def, Real.sqrt_eq_iff_mul_self_eq (Complex.normSq_nonneg _) (by positivity), "
            "Complex.normSq_apply]")


def _cx_norm_value(p, q):
    sp = _sympy()
    return sp.sqrt(sp.Rational(str(p * p + q * q)))


def _register_cx_one() -> None:
    """Ops on one number z = a ± b i, written in place as `(a ± b * Complex.I : ℂ)` (L68): (name, words, goal with
    `{z}`, value of (p, q), shape)."""
    table = (
        ("cx_conj", "the conjugate of a + b i is a − b i, the reflection across the real axis (question words: conj(z), "
                    "the conjugate, reflect z across the real axis)",
         "(starRingEnd ℂ) {z} = ", lambda p, q: [p, -q], "pair"),
        ("cx_times_i", "i·(a + b i) = −b + a i (question words: iz, multiply z by i, rotate z by the factor i)",
         "Complex.I * {z} = ", lambda p, q: [-q, p], "pair"),
        ("cx_times_neg_i", "−i·(a + b i) = b − a i (question words: −iz, multiply z by −i)", "-Complex.I * {z} = ",
         lambda p, q: [q, -p], "pair"),
        ("cx_norm", "the modulus of a + b i is √(a² + b²) (`Complex.norm_def`, `Complex.normSq_apply`; question words: "
                    "modulus of z)", "‖{z}‖ = ", lambda p, q: [_cx_norm_value(p, q)], "norm"),
    )
    for base, words, goal, val, shape in table:
        for sign in ("p", "m"):
            name = f"{base}_{sign}"

            def fn(args, goal=goal, val=val, shape=shape, name=name, sign=sign):
                p, q, z = _cx_parts(name, args[0], args[1], sign)
                want = val(p, q)
                g = goal.format(z=f"({z} : ℂ)")
                if shape == "pair":
                    return NO_BINDERS, (g, *_cx_value_parts(want)), want, tuple(_cx_close(want)), _U_CX_NB
                return NO_BINDERS, (g, _Hole(1, False)), want, (_CX_NORM, *_close(want)), None

            _w11_value(name, ("n", "n"), "ℝ ; ℝ" if shape == "pair" else "ℝ",
                       f"{words}; z = a {'+' if sign == 'p' else '−'} b i; refs: a, b")(fn)


_register_cx_one()


@_w11_value("cx_dist_zero_p", ("n", "n", "n"), "ℝ",
            "the distance from 0 to z = a + b i is ‖z‖ = √(a² + b²) (question words: the distance from 0 to z); "
            "refs: 0, a, b")
def _cx_dist_zero_p(args):
    return _cx_dist_zero(args, "p")


@_w11_value("cx_dist_zero_m", ("n", "n", "n"), "ℝ",
            "the distance from 0 to z = a − b i is ‖z‖ = √(a² + b²) (question words: the distance from 0 to z); "
            "refs: 0, a, b")
def _cx_dist_zero_m(args):
    return _cx_dist_zero(args, "m")


def _cx_dist_zero(args, sign):
    if _qnum(args[0]) != 0:
        raise LeanOpError("op_arg_type", "cx_dist_zero: the first point is not 0")
    p, q, z = _cx_parts("cx_dist_zero", args[1], args[2], sign)
    want = [_cx_norm_value(p, q)]
    proof = ("rw [dist_comm, dist_zero_right]", _CX_NORM, *_close(want))
    return NO_BINDERS, (f"dist ({_numl(args[0])} : ℂ) ({z}) = ", _Hole(1, False)), want, proof, None


def _register_cx_two() -> None:
    table = (
        ("cx_dist", "the distance of z and w is ‖w − z‖ = √((c − a)² + (d − b)²) (question words: the distance "
                    "between z and w, the plane distance from z to w)", "dist ({z} : ℂ) ({w}) = ", "dist"),
        ("cx_sub_norm", "|w − z| is ‖w − z‖ = √((c − a)² + (d − b)²) (question words: |w-z|)", "‖({w} : ℂ) - ({z})‖ = ", "norm"),
        ("cx_midpoint", "the midpoint of z and w is (z + w)/2 (`midpoint_eq_smul_add`; question words: midpoint of z "
                        "and w, average z and w)", "midpoint ℝ ({z} : ℂ) ({w}) = ", "mid"),
    )
    for base, words, goal, kind in table:
        for s1 in ("p", "m"):
            for s2 in ("p", "m"):
                name = f"{base}_{s1}{s2}"

                def fn(args, goal=goal, kind=kind, name=name, s1=s1, s2=s2):
                    p1, q1, z = _cx_parts(name, args[0], args[1], s1)
                    p2, q2, w = _cx_parts(name, args[2], args[3], s2)
                    g = goal.format(z=z, w=w)
                    if kind == "mid":
                        want = [(p1 + p2) / 2, (q1 + q2) / 2]
                        return (NO_BINDERS, (g, *_cx_value_parts(want)), want,
                                tuple(_close(want, "norm_num [Complex.ext_iff, midpoint_eq_smul_add]")), _U_CX_NB)
                    want = [_cx_norm_value(p2 - p1, q2 - q1)]
                    head = ("rw [dist_comm, dist_eq_norm]",) if kind == "dist" else ()
                    return (NO_BINDERS, (g, _Hole(1, False)), want, (*head, _CX_NORM, *_close(want)), None)

                _w11_value(name, ("n",) * 4, "ℝ ; ℝ" if kind == "mid" else "ℝ",
                           f"{words}; z = a {'+' if s1 == 'p' else '−'} b i, w = c {'+' if s2 == 'p' else '−'} d i; "
                           "refs: a, b, c, d")(fn)


def _register_cx_half_sum() -> None:
    for s1 in ("p", "m"):
        for s2 in ("p", "m"):
            name = f"cx_half_sum_{s1}{s2}"

            def fn(args, name=name, s1=s1, s2=s2):
                if _qnum(args[0]) != 2:
                    raise LeanOpError("op_arg_type", f"{name}: the divisor is not 2")
                p1, q1, z = _cx_parts(name, args[1], args[2], s1)
                p2, q2, w = _cx_parts(name, args[3], args[4], s2)
                want = [(p1 + p2) / 2, (q1 + q2) / 2]
                return (NO_BINDERS, (f"(({z} : ℂ) + ({w})) / {_numl(args[0])} = ", *_cx_value_parts(want)), want,
                        tuple(_close(want, "norm_num [Complex.ext_iff]")), _U_CX_NB)

            _w11_value(name, ("n",) * 5, "ℝ ; ℝ",
                       f"(z + w)/2 for z = a {'+' if s1 == 'p' else '−'} b i, w = c {'+' if s2 == 'p' else '−'} d i, part "
                       "by part (question words: compute (z+w)/2); refs: 2, a, b, c, d")(fn)


_register_cx_two()
_register_cx_half_sum()


def _cx_polar_proof(p, q, z: str) -> tuple:
    """(θ, proof lines of `Complex.arg z = θ`) for z = p + q i ≠ 0 at a multiple of π/4: z = |z|(cos θ + i sin θ)
    (`Complex.arg_mul_cos_add_sin_mul_I`)."""
    sp = _sympy()
    if p == 0 and q == 0:
        raise LeanOpError("op_arg_type", "arg 0 is a junk value in Mathlib (`Complex.arg_zero`); the angle is undefined")
    th = sp.nsimplify(sp.atan2(sp.Rational(str(q)), sp.Rational(str(p))) / sp.pi)
    t = Fraction(int(th.p), int(th.q))
    r = _cx_norm_value(p, q)
    rt = LS.lean_literal(r, "ℝ")
    cs = _trig_values(t)
    th_t = _pi_text(t)
    if _irrational(r):
        tail = ("norm_num [Complex.ext_iff]",
                f"nlinarith [Real.mul_self_sqrt (show (0 : ℝ) ≤ {_lit(p * p + q * q)} by norm_num)]")
    else:
        tail = _close([r * cs[0], r * cs[1]], "norm_num [Complex.ext_iff]")
    proof = (f"have h1 : ({z} : ℂ) = ↑({rt} : ℝ) * (Complex.cos ↑({th_t} : ℝ) + Complex.sin ↑({th_t} : ℝ) * Complex.I) := by",
             f"  rw [← Complex.ofReal_cos, ← Complex.ofReal_sin, {', '.join(_trig_rewrites(t))}]",
             *("  " + ln for ln in tail),
             f"rw [h1, Complex.arg_mul_cos_add_sin_mul_I (by positivity) ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]")
    return t, proof


def _register_cx_arg() -> None:
    for sign in ("p", "m"):
        name = f"cx_arg_{sign}"

        def fn(args, sign=sign, name=name):
            p, q, z = _cx_parts(name, args[0], args[1], sign)
            t, proof = _cx_polar_proof(p, q, z)
            return (NO_BINDERS, (f"Complex.arg ({z} : ℂ) = ", _Hole(1, False)), [_Angle(_pi_text(t), t).value],
                    proof, None)

        if sign == "p":  # 11.18 drops a − b i asked without a range (its DSL answers lie in [0, 2π))
            _w11_value(name, ("n", "n"), "ℝ",
                       "the principal argument in (−π, π] of z = |z|(cos θ + i sin θ) is θ "
                       "(`Complex.arg_mul_cos_add_sin_mul_I`; question words: arg(z), the angle of z); "
                       "z = a + b i; refs: a, b")(fn)

        name2 = f"cx_arg_02pi_{sign}"

        def fn2(args, sign=sign, name=name2):
            p, q, z = _cx_parts(name, args[0], args[1], sign)
            if _qnum(args[2]) != 0:
                raise LeanOpError("op_arg_type", f"{name}: the interval does not start at 0")
            t, proof = _cx_polar_proof(p, q, z)
            u_ = t % 2
            k = (t - u_) / 2
            return (NO_BINDERS, (f"toIcoMod Real.two_pi_pos {_numl(args[2])} (Complex.arg ({z})) = ", _Hole(1, False)),
                    [_Angle(_pi_text(u_), u_).value],
                    (*proof, "rw [toIcoMod_eq_iff]",
                     f"exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, {int(k)}, by ring⟩"), None)

        _w11_value(name2, ("n", "n", "n"), "ℝ",
                   "the argument of z in [0, 2π) is the principal argument θ (`Complex.arg_mul_cos_add_sin_mul_I`) "
                   "reduced by `toIcoMod Real.two_pi_pos 0` (question words: arg(z) in [0,2pi)); "
                   f"z = a {'+' if sign == 'p' else '−'} b i; refs: a, b, the 0 of [0, 2π)")(fn2)


_register_cx_arg()


def _register_cx_polar() -> None:
    """r(cos t + i sin t) written as the question does (`twice`: the angle written in cos and in sin) or r, t."""
    for form, (count, _b) in _ANGLE_FORMS.items():
        if form in ("deg", "kpi"):  # no 11.18 question writes a degree angle or k·π without a denominator
            continue
        for twice in (True, False):
            name = f"cx_polar_{form}{'_cs' if twice else ''}"

            def fn(args, form=form, count=count, twice=twice, name=name):
                need = 1 + count * (2 if twice else 1)
                if len(args) != need:
                    raise LeanOpError("op_arity", f"{name}: {need} references, got {len(args)}")
                r = _qnum(args[0])
                if r <= 0:
                    raise LeanOpError("op_arg_type", f"{name}: the modulus {r} is not positive")
                a1 = _angle_of_numbers(form, list(args[1:1 + count]))
                a2 = _angle_of_numbers(form, list(args[1 + count:])) if twice else a1
                if a1.r != a2.r:
                    raise LeanOpError("op_arg_type", f"{name}: cos and sin are at different angles")
                c, s = _trig_values(a1.r)
                want = [r * c, r * s]
                lhs = (f"({_numl(args[0])} : ℂ) * (↑(Real.cos ({a1.text})) + ↑(Real.sin ({a2.text})) * Complex.I) = ")
                rw = _trig_rewrites(a1.r)
                if a2.text != a1.text:
                    raise LeanOpError("op_arg_type", f"{name}: the two angles print differently")
                proof = (f"rw [{', '.join(rw)}]", *_close(want, "norm_num [Complex.ext_iff]"))
                return NO_BINDERS, (lhs, *_cx_value_parts(want)), want, proof, _U_CX_NB

            _w11_value(name, ("n",) * (1 + count * (2 if twice else 1)), "ℝ ; ℝ",
                       "r(cos t + i sin t) = r cos t + i r sin t with cos and sin at a multiple of π/6 or π/4 in closed "
                       "form (question words: convert r(cos t + i sin t), r and t, to a+bi form); refs: r, then the "
                       f"angle's numbers ({form}){' twice (cos and sin)' if twice else ''}")(fn)


_U_CX_NB = ("  intro v1 v2 h\n"
            "  have k1 := h.symm.trans t\n"
            "  rw [Complex.ext_iff] at k1\n"
            "  exact k1")


_register_cx_polar()


@_w11_value("root_angle_mod_2pi", ("n", "n", "n"), "ℝ",
            "the k-th n-th root of unity is cos(2πk/n) + i sin(2πk/n); its angle reduced to [0, 2π) is "
            "`toIcoMod Real.two_pi_pos 0 (2πk/n)` (question words: w_k, n-th roots, root angle mod 2π or in "
            "[0,2pi)); refs: k, n, the 0 of [0, 2π)")
def _root_angle_mod_2pi(args):
    return _root_mod(args[0], args[1], _numl(args[2]) if _qnum(args[2]) == 0 else None)


@_w11_value("root_angle_mod_2pi_nz", ("n", "n"), "ℝ",
            "the k-th n-th root of unity is cos(2πk/n) + i sin(2πk/n); its angle reduced mod 2π is "
            "`toIcoMod Real.two_pi_pos 0 (2πk/n)` (question words: w_k, n-th roots, angle reduced mod 2pi); "
            "refs: k, n")
def _root_angle_mod_2pi_nz(args):
    return _root_mod(args[0], args[1], "0")


def _root_mod(k_arg, n_arg, zero):
    if zero is None:
        raise LeanOpError("op_arg_type", "root_angle_mod_2pi: the interval does not start at 0")
    k, n = _qnum(k_arg), _qnum(n_arg)
    if n <= 0 or k < 0 or n.denominator != 1 or k.denominator != 1:
        raise LeanOpError("op_arg_type", f"root_angle_mod_2pi: k = {k}, n = {n} is not a root index")
    t = 2 * k / n
    u_ = t % 2
    m = (t - u_) / 2
    proof = ("rw [toIcoMod_eq_iff]", f"exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, {int(m)}, by ring⟩")
    return (NO_BINDERS, (f"toIcoMod Real.two_pi_pos {zero} (2 * π * {_numl(k_arg)} / {_numl(n_arg)}) = ", _Hole(1, False)),
            [_Angle(_pi_text(u_), u_).value], proof, None)


# ---- 11.19: vectors (`EuclideanSpace ℝ (Fin 2)`) and 2×2 matrices (`Matrix (Fin 2) (Fin 2) ℝ`, `!![a, b; c, d]`)

def _mat(args) -> str:
    a, b, c, d = (_numl(x) for x in args)
    return f"!![{a}, {b}; {c}, {d}]"


def _mat_vals(args) -> tuple:
    return tuple(_qnum(x) for x in args)


def _mat_term(args, dims=None) -> str:
    """The matrix written in place with its type (L68): `(!![a, b; c, d] : Matrix (Fin r) (Fin c) ℝ)`."""
    r, c = (_numl(dims[0]), _numl(dims[1])) if dims else ("2", "2")
    return f"({_mat(args)} : Matrix (Fin {r}) (Fin {c}) ℝ)"


def _check_dims(op: str, dims) -> None:
    if dims and (_qnum(dims[0]) != 2 or _qnum(dims[1]) != 2):
        raise LeanOpError("op_arg_type", f"{op}: the matrix is not 2 by 2")


def _register_matrix_ops() -> None:
    for dims in (0, 2):
        sfx = "_dims" if dims else ""

        def det_fn(args, dims=dims, name=f"mat_det{sfx}"):
            dm, m = (args[:2], args[2:]) if dims else (None, args)
            _check_dims(name, dm)
            a, b, c, d = _mat_vals(m)
            return (NO_BINDERS, (f"Matrix.det {_mat_term(m, dm)} = ", _Hole(1, False)), [a * d - b * c],
                    ("rw [Matrix.det_fin_two_of]", "norm_num"), None)

        _w11_value(f"mat_det{sfx}", ("n",) * (4 + dims), "ℝ",
                   "the determinant of !![a, b; c, d] is ad − bc (`Matrix.det_fin_two_of`; question words: det(M), "
                   "the determinant, the signed area factor of M); refs: "
                   f"{'the dimensions 2, 2, ' if dims else ''}a, b, c, d")(det_fn)

        for vfirst in (False, True):
            if dims and not vfirst:  # the 11.19 questions that state the dimensions write v before M
                continue
            name = f"mat_mulvec{sfx}{'_vfirst' if vfirst else ''}"

            def mv_fn(args, dims=dims, vfirst=vfirst, name=name):
                dm, rest = (args[:2], args[2:]) if dims else (None, args)
                _check_dims(name, dm)
                v, m = (rest[:2], rest[2:]) if vfirst else (rest[4:], rest[:4])
                a, b, c, d = _mat_vals(m)
                x, y = _qnum(v[0]), _qnum(v[1])
                want = [a * x + b * y, c * x + d * y]
                goal = f"Matrix.mulVec {_mat_term(m, dm)} ![{_numl(v[0])}, {_numl(v[1])}] = !["
                return (NO_BINDERS, (goal, _Hole(1, False), ", ", _Hole(2, False), "]"), want,
                        ("ext i", "fin_cases i <;> norm_num [Matrix.mulVec, dotProduct]"), _U_MATV)

            order = "v's x, y, then a, b, c, d" if vfirst else "a, b, c, d, then v's x, y"
            _w11_value(name, ("n",) * (6 + dims), "ℝ ; ℝ",
                       "M v for M = !![a, b; c, d] is (ax + by, cx + dy) (`Matrix.mulVec`; question words: Mv, the "
                       f"image of v under M, apply M to v); refs: {'the dimensions 2, 2, ' if dims else ''}{order}")(mv_fn)


_U_MATV = ("  intro v1 v2 h\n"
           "  have k1 := h.symm.trans t\n"
           "  have k2 := congrFun k1 0\n"
           "  have k3 := congrFun k1 1\n"
           "  simp at k2 k3\n"
           "  exact ⟨k2, k3⟩")


_register_matrix_ops()


@_w11_value("rotation_matrix_mulvec", ("n", "n", "n"), "ℝ ; ℝ",
            "the rotation by t is the matrix !![cos t, −sin t; sin t, cos t]; at t = π/2 it sends (x, y) to (−y, x) "
            "(`Matrix.mulVec`, `Real.cos_pi_div_two`; question words: π/2 rotation of (x, y), R_{π/2}); refs: the 2 of "
            "π/2, x, y")
def _rotation_matrix_mulvec(args):
    if _qnum(args[0]) != 2:
        raise LeanOpError("op_arg_type", "rotation_matrix_mulvec: the angle is not π/2")
    x, y = _qnum(args[1]), _qnum(args[2])
    t = f"π / {_numl(args[0])}"
    m = f"!![Real.cos ({t}), -Real.sin ({t}); Real.sin ({t}), Real.cos ({t})]"
    goal = f"Matrix.mulVec {m} ![{_numl(args[1])}, {_numl(args[2])}] = !["
    proof = ("rw [Real.cos_pi_div_two, Real.sin_pi_div_two]", "ext i", "fin_cases i <;> simp [Matrix.mulVec, dotProduct]")
    u = ("  intro v1 v2 h\n"
         "  have k1 := h.symm.trans t\n"
         "  have k2 := congrFun k1 0\n"
         "  have k3 := congrFun k1 1\n"
         "  simp at k2 k3\n"
         "  exact ⟨k2, k3⟩")
    return NO_BINDERS, (goal, _Hole(1, False), ", ", _Hole(2, False), "]"), [-y, x], proof, u


@_w11_value("vec_norm", ("n", "n"), "ℝ",
            "the length of a vector (x, y) is √(x² + y²) (`EuclideanSpace.norm_eq`; question words: the length of v, "
            "len); refs: x, y")
def _vec_norm(args):
    x, y = _qnum(args[0]), _qnum(args[1])
    sp = _sympy()
    d = sp.sqrt(sp.Rational(str(x * x + y * y)))
    v = _pt_text(args[0], args[1])
    return NO_BINDERS, (f"‖({v} : {_E2})‖ = ", _Hole(1, False)), [d], _sqrt_dist_proof(d, "EuclideanSpace.norm_eq"), None


@_w11_value("line_point", ("n",) * 5, "ℝ ; ℝ",
            "the point of the line L(t) = P + t v at the parameter t (question words: L(t) = P + tv, P, v, t, L(t)); "
            "refs: P's x, y, v's x, y, t")
def _line_point(args):
    (px, py), (vx, vy) = _pt_vals(args, 2)
    t = _qnum(args[4])
    P, v = _pts(args, 2)
    return (NO_BINDERS, (f"({P} : {_E2}) + ({_numl(args[4])} : ℝ) • {v} = !₂[", _Hole(1, False), ", ",
                         _Hole(2, False), "]"), [px + t * vx, py + t * vy], _EXT_PT, _U_PT_NB)


@_w11_value("vec_projection", ("n",) * 4, "ℝ ; ℝ",
            "the projection of u on v ≠ 0 is ((u·v)/(v·v)) v (`PiLp.inner_apply`; question words: p_v(u), "
            "((u·v)/(v·v))v); refs: u's x, y, v's x, y")
def _vec_projection(args):
    (ux, uy), (vx, vy) = _pt_vals(args, 2)
    vv = vx * vx + vy * vy
    if vv == 0:
        raise LeanOpError("op_arg_type", "vec_projection: v = 0, the projection is undefined")
    k = (ux * vx + uy * vy) / vv
    u_, v = _pts(args, 2)
    goal = f"(inner ℝ ({u_} : {_E2}) {v} / inner ℝ ({v} : {_E2}) {v}) • ({v} : {_E2}) = !₂["
    proof = ("simp only [PiLp.inner_apply, Fin.sum_univ_two]", "ext i", "fin_cases i <;> norm_num")
    return NO_BINDERS, (goal, _Hole(1, False), ", ", _Hole(2, False), "]"), [k * vx, k * vy], proof, _U_PT_NB


def _inner_text(u: str, v: str) -> str:
    return f"inner ℝ ({u} : {_E2}) {v}"


@_verdict_op("perpendicular_verdict", ("n",) * 4, "true", "false",
             "two vectors are perpendicular exactly when their inner product u·v = 0 (`PiLp.inner_apply`; question "
             "words: u, v perpendicular or orthogonal, u·v = 0); refs: u's x, y, v's x, y")
def _perpendicular_verdict(args):
    (ux, uy), (vx, vy) = _pt_vals(args, 2)
    u_, v = _pts(args, 2)
    prop = binop(Term(_inner_text(u_, v), ATOM), "=", Term("0", ATOM))
    hp = ("simp only [PiLp.inner_apply, Fin.sum_univ_two]", "norm_num")
    fp = ("simp only [PiLp.inner_apply, Fin.sum_univ_two]", "norm_num")
    return ux * vx + uy * vy == 0, NO_BINDERS, prop, "rel", hp, fp


@_verdict_op("cauchy_schwarz_equality_verdict", ("n",) * 4, "true", "false",
             "equality (u·v)² = (u·u)(v·v) in the Cauchy-Schwarz inequality, checked from the coordinates "
             "(`PiLp.inner_apply`; question words: equality in Cauchy-Schwarz, u = kv); refs: u's x, y, v's x, y")
def _cauchy_schwarz_equality_verdict(args):
    (ux, uy), (vx, vy) = _pt_vals(args, 2)
    u_, v = _pts(args, 2)
    prop = binop(Term(f"{_inner_text(u_, v)} ^ 2", ATOM), "=",
                 Term(f"{_inner_text(u_, u_)} * {_inner_text(v, v)}", MUL))
    hp = ("simp only [PiLp.inner_apply, Fin.sum_univ_two]", "norm_num")
    holds = (ux * vx + uy * vy) ** 2 == (ux * ux + uy * uy) * (vx * vx + vy * vy)
    return holds, NO_BINDERS, prop, "rel", hp, hp


@_verdict_op("invertible_matrix_verdict", ("n",) * 4, "true", "false",
             "a 2×2 matrix is invertible exactly when its determinant ad − bc is not 0 (`Matrix.isUnit_iff_isUnit_det`, "
             "`Matrix.det_fin_two_of`; question words: M invertible, has an inverse, determinant nonzero test); "
             "refs: a, b, c, d")
def _invertible_matrix_verdict(args):
    a, b, c, d = _mat_vals(args)
    prop = Term(f"IsUnit ({_mat(args)} : Matrix (Fin 2) (Fin 2) ℝ)", MUL)
    hp = ("rw [Matrix.isUnit_iff_isUnit_det, Matrix.det_fin_two_of, isUnit_iff_ne_zero]", "norm_num")
    return a * d - b * c != 0, NO_BINDERS, prop, "not", hp, hp


# ---- band-11 verdicts for the beside siblings (§8 of the band-11 family files): each states the claim for both
# outcomes, so a sibling that mixes them under one template has a pinning statement for every draw.

def _dedent(lines) -> tuple:
    """`u`-style lines (two-space indent) as proof lines."""
    return tuple(ln[2:] for ln in lines)


def _ratio_triple(op: str, args: list) -> tuple:
    """({1, 2, 3}: value) and ({1, 2, 3}: Lean text) of the three question ratios BD/DC, CE/EA, AF/FB."""
    rs = _slash_ratios(op, args, 3)
    return {i + 1: rs[i][0] for i in range(3)}, {i + 1: rs[i][1] for i in range(3)}


def _ratio_refutation(prod: str, hs: tuple, nums: tuple, dens: tuple, texts: dict) -> tuple:
    """`False` from the product identity `prod` (num1·num2·num3 = den1·den2·den3) and the three ratio hypotheses
    `hs` (num_i / den_i = r_i) when r1·r2·r3 ≠ 1."""
    h1, h2, h3 = hs
    r1, r2, r3 = (_pa(texts[i]) for i in (1, 2, 3))
    return (f"have h101 : {dens[0]} ≠ 0 := fun h102 => by rw [h102, div_zero] at {h1}; norm_num at {h1}",
            f"have h103 : {dens[1]} ≠ 0 := fun h104 => by rw [h104, div_zero] at {h2}; norm_num at {h2}",
            f"have h105 : {dens[2]} ≠ 0 := fun h106 => by rw [h106, div_zero] at {h3}; norm_num at {h3}",
            f"rw [div_eq_iff h101] at {h1}",
            f"rw [div_eq_iff h103] at {h2}",
            f"rw [div_eq_iff h105] at {h3}",
            f"have h107 : {dens[0]} * {dens[1]} * {dens[2]} * ({r1} * {r2} * {r3} - 1) = 0 := by",
            f"  linear_combination {prod} - {nums[1]} * {nums[2]} * {h1} - {r1} * {dens[0]} * {nums[2]} * {h2} "
            f"- {r1} * {r2} * {dens[0]} * {dens[1]} * {h3}",
            "exact mul_ne_zero (mul_ne_zero (mul_ne_zero h101 h103) h105) (by norm_num) h107")


def _ratio_conj(texts: dict) -> str:
    out = []
    for i in (1, 2, 3):
        num, den = _ratio_text(i, "dist")
        out.append(f"{num} / {den} = {texts[i]}")
    return " ∧ ".join(out)


@_verdict_op("ceva_verdict", ("n+",), "concurrent", "reject concurrence",
             "cevians AD, BE, CF with side ratios BD/DC, CE/EA, AF/FB are concurrent exactly when the product of "
             "the three ratios is 1: `concurrent` builds the cevians from masses at A, B, C, `reject concurrence` "
             "applies Ceva (`Affine.Triangle.prod_dist_eq_prod_dist_of_mem_line_of_mem_line`; question words: "
             "whether the cevians concur, Ceva's condition, a concurrence claim); refs: the numbers of BD/DC, CE/EA, "
             "AF/FB, each `p/q` or a whole number")
def _ceva_verdict(args):
    vals, texts = _ratio_triple("ceva_verdict", args)
    holds = vals[1] * vals[2] * vals[3] == 1
    prop = Term(f"∃ A B C D E F P : {_E2}, ¬ Collinear ℝ {{A, B, C}} ∧ D ∈ line[ℝ, B, C] ∧ E ∈ line[ℝ, C, A] ∧ "
                f"F ∈ line[ℝ, A, B] ∧ P ∈ line[ℝ, A, D] ∧ P ∈ line[ℝ, B, E] ∧ P ∈ line[ℝ, C, F] ∧ "
                f"{_ratio_conj(texts)}", BINDER)
    _pts_, wl = _ceva_witness(vals)
    par = {1: vals[1] / (1 + vals[1]), 2: (vals[1] * vals[2]) / (vals[1] * vals[2] + vals[1]),
           3: 1 / (vals[1] * vals[2] + 1)}
    rl = tuple(_w_ratio(f"k{30 + i}", i, par[i], texts[i]) for i in (1, 2, 3))
    hp = (*_dedent(_w_triangle()), *_dedent(wl), *_dedent(rl),
          "exact ⟨_, _, _, _, _, _, _, k1, k5, k6, k7, k8, k9, k10, k31, k32, k33⟩")
    nums = tuple(_ratio_text(i, "dist")[0] for i in (1, 2, 3))
    dens = tuple(_ratio_text(i, "dist")[1] for i in (1, 2, 3))
    fp = ("rintro ⟨A, B, C, D, E, F, P, h1, h2, h3, h4, h5, h6, h7, h8, h9, h10⟩",
          *_CEVA_PRODUCT, *_ratio_refutation("h100", ("h8", "h9", "h10"), nums, dens, texts))
    return holds, NO_BINDERS, prop, "not", hp, fp


@_verdict_op("menelaus_verdict", ("n+",), "collinear", "reject collinearity",
             "points D, E, F on the sidelines BC, CA, AB with ratio magnitudes BD/DC, CE/EA, AF/FB are collinear "
             "for some triangle exactly when the product of the three is 1 (all three 1 has no transversal and is "
             "refused): `collinear` builds the transversal, `reject collinearity` applies Menelaus (derived from "
             "d·e·f = −(1 − d)(1 − e)(1 − f); question words: whether D, E, F are collinear, Menelaus's magnitude "
             "relation); refs: the numbers of BD/DC, CE/EA, AF/FB, each `p/q` or a whole number")
def _menelaus_verdict(args):
    vals, texts = _ratio_triple("menelaus_verdict", args)
    holds = vals[1] * vals[2] * vals[3] == 1
    prop = Term(f"∃ A B C D E F : {_E2}, ¬ Collinear ℝ {{A, B, C}} ∧ D ∈ line[ℝ, B, C] ∧ E ∈ line[ℝ, C, A] ∧ "
                f"F ∈ line[ℝ, A, B] ∧ Collinear ℝ {{D, E, F}} ∧ {_ratio_conj(texts)}", BINDER)
    par = _menelaus_params(vals)
    _pts_, wl = _menelaus_witness(vals)
    rl = tuple(_w_ratio(f"k{30 + i}", i, par[i], texts[i]) for i in (1, 2, 3))
    hp = (*_dedent(_w_triangle()), *_dedent(wl), *_dedent(rl),
          "exact ⟨_, _, _, _, _, _, k1, k5, k6, k7, k8, k31, k32, k33⟩")
    norm = lambda i: (f"rw [dist_left_lineMap, dist_lineMap_right, mul_div_mul_right _ _ h{20 + i}, "
                      "Real.norm_eq_abs, Real.norm_eq_abs]")
    fp = ("rintro ⟨A, B, C, D, E, F, h1, h2, h3, h4, h5, h6, h7, h8⟩",
          *_menelaus_core(),
          f"{norm(1)} at h6", f"{norm(2)} at h7", f"{norm(3)} at h8",
          "have h30 : |d| * |e| * |f| = |1 - d| * |1 - e| * |1 - f| := by "
          "simpa only [abs_mul, abs_neg] using congrArg abs h20",
          *_ratio_refutation("h30", ("h6", "h7", "h8"), ("|d|", "|e|", "|f|"), ("|1 - d|", "|1 - e|", "|1 - f|"),
                             texts))
    return holds, NO_BINDERS, prop, "not", hp, fp


@_verdict_op("centroid_verdict", ("n", "n"), "valid centroid", "reject centroid claim",
             "a point G of the median AM (`Wbtw ℝ A G M`) is the centroid exactly when AG = 2·GM: `valid centroid` "
             "puts G at lineMap A M (2/3), `reject centroid claim` measures the centroid's segments (question words: "
             "G on the median AM, AG, GM, whether G is the centroid); refs: AG, GM")
def _centroid_verdict(args):
    x, y = _qnum(args[0]), _qnum(args[1])
    if x <= 0 or y <= 0:
        raise LeanOpError("op_arg_type", f"centroid_verdict: AG = {x}, GM = {y} must be positive")
    tx, ty = _numl(args[0]), _numl(args[1])
    binders = _binders(tuple(_groups(f"(A B C G M : {_E2}) (h1 : M = midpoint ℝ B C) (h2 : Wbtw ℝ A G M) "
                                     f"(h3 : dist A G = {tx}) (h4 : dist G M = {ty})")))
    prop = binop(Term("G", ATOM), "=", Term("Finset.univ.centroid ℝ ![A, B, C]", ATOM))
    hp = ("obtain ⟨t, ⟨h5, h6⟩, rfl⟩ := h2",
          "rw [dist_left_lineMap, Real.norm_eq_abs, abs_of_nonneg h5] at h3",
          "rw [dist_lineMap_right, Real.norm_eq_abs, abs_of_nonneg (by linarith)] at h4",
          "have h7 : (3 * t - 2) * dist A M = 0 := by linear_combination h3 - 2 * h4",
          "have h8 : dist A M ≠ 0 := fun h9 => by rw [h9, mul_zero] at h3; norm_num at h3",
          "have h10 : t = 2 / 3 := by",
          "  rcases mul_eq_zero.1 h7 with h11 | h11",
          "  · linarith",
          "  · exact absurd h11 h8",
          "subst h1 h10",
          "ext i",
          "simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, "
          "AffineMap.lineMap_apply]",
          "ring")
    fp = ("intro h5",
          "have h6 : G = AffineMap.lineMap A M (2 / 3 : ℝ) := by",
          "  subst h1 h5",
          "  ext i",
          "  simp [Finset.centerMass, Finset.centroidWeights, Fin.sum_univ_three, midpoint_eq_smul_add, "
          "AffineMap.lineMap_apply]",
          "  ring",
          "rw [h6, dist_left_lineMap] at h3",
          "rw [h6, dist_lineMap_right] at h4",
          "clear h2",
          "norm_num at h3 h4",
          "linarith")
    s_ = x + y
    w = (f"refine ⟨!₂[0, 0], {_pt(s_, 1)}, {_pt(s_, -1)}, {_pt(x, 0)}, {_pt(s_, 0)}, ?_, ?_, ?_, ?_⟩",
         "· ext i",
         "  fin_cases i <;> norm_num [midpoint_eq_smul_add]",
         f"· refine ⟨{_lit(x / s_)}, ⟨by norm_num, by norm_num⟩, ?_⟩",
         "  ext i",
         "  fin_cases i <;> norm_num [AffineMap.lineMap_apply]",
         f"· {_NORM_DIST}", f"· {_NORM_DIST}")
    return x == 2 * y, binders, prop, "rel", hp, fp, w


def _bullet(lines) -> tuple:
    """Proof lines as one `·` case."""
    lines = tuple(lines)
    return ("· " + lines[0], *("  " + ln for ln in lines[1:]))


def _lambda_along(p, q, r) -> Fraction:
    """λ with r − p = λ·(q − p) (q ≠ p, r on the line pq)."""
    i = 0 if q[0] != p[0] else 1
    return (r[i] - p[i]) / (q[i] - p[i])


def _not_collinear_proof(pts: list, vals: list) -> tuple:
    """Proof lines of `¬ Collinear ℝ {P1, P2, P3}` for three points that are not collinear: P3 on line P1P2 would be
    lineMap P1 P2 r; a coordinate where P1 and P2 agree refutes it alone, else the two coordinates give two values
    of r."""
    p1, p2, p3 = vals
    E = _E2
    i = 0 if p1[0] != p2[0] else 1
    ne = f"fun h3 => by have h4 := congrArg (fun w : {E} => w {i}) h3; norm_num at h4"
    head = ("intro h1",
            f"have h2 := h1.mem_affineSpan_of_mem_of_ne (p₁ := ({pts[0]} : {E})) (p₂ := {pts[1]}) (p₃ := {pts[2]}) "
            f"(by simp) (by simp) (by simp) ({ne})",
            "obtain ⟨r, h3⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2")
    same = [j for j in (0, 1) if p1[j] == p2[j]]
    if same:
        j = same[0]
        # (1 − r)·c + r·c = c' with c ≠ c': norm_num refutes it alone when c = 0, else linarith finishes
        tail = () if p1[j] == 0 else ("linarith",)
        return (*head, f"have h4 := congrArg (fun w : {E} => w {j}) h3",
                "norm_num [AffineMap.lineMap_apply_module] at h4", *tail)
    return (*head, f"have h4 := congrArg (fun w : {E} => w 0) h3", f"have h5 := congrArg (fun w : {E} => w 1) h3",
            "norm_num [AffineMap.lineMap_apply_module] at h4 h5", "linarith")


def _collinear_proof(pts: list, vals: list) -> tuple:
    """Proof lines of `Collinear ℝ {P1, P2, P3}` for three collinear points (`collinear_iff_of_mem` at P1, along
    the first point different from P1)."""
    E = _E2
    p1 = vals[0]
    q = next((k for k in (1, 2) if vals[k] != p1), 1)
    out = [f"rw [collinear_iff_of_mem (p₀ := ({pts[0]} : {E})) (by simp)]",
           f"refine ⟨({pts[q]} : {E}) -ᵥ {pts[0]}, ?_⟩",
           "simp only [Set.mem_insert_iff, Set.mem_singleton_iff, forall_eq_or_imp, forall_eq]"]
    parts, tails = ["⟨0, by simp⟩"], []
    for k in (1, 2):
        if vals[k] == vals[q] and vals[q] != p1:
            parts.append("⟨1, by simp⟩")
        elif vals[k] == p1:
            parts.append("⟨0, by simp⟩")
        else:
            parts.append(f"⟨{_lit(_lambda_along(p1, vals[q], vals[k]))}, ?_⟩")
            tails.append(k)
    out.append(f"refine ⟨{', '.join(parts)}⟩")
    for _k in tails:
        out += (["· ext i", "  fin_cases i <;> norm_num"] if len(tails) > 1 else ["ext i", "fin_cases i <;> norm_num"])
    return tuple(out)


@_verdict_op("collinear_points_verdict", ("n",) * 6, "reject nondegenerate triangle", "valid triangle",
             "three points form a triangle exactly when they are not collinear: `reject nondegenerate triangle` shows "
             "`Collinear` along the line through two of them, `valid triangle` refutes the third point on that line "
             "from its coordinates (question words: points proposed as a triangle, whether they form one, the area "
             "claim); refs: the three points' x, y")
def _collinear_points_verdict(args):
    vals = list(_pt_vals(args, 3))
    pts = list(_pts(args, 3))
    (x1, y1), (x2, y2), (x3, y3) = vals
    holds = (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1) == 0
    prop = Term(f"Collinear ℝ {{({pts[0]} : {_E2}), {pts[1]}, {pts[2]}}}", MUL)
    hp = _collinear_proof(pts, vals) if holds else ()
    fp = () if holds else _not_collinear_proof(pts, vals)
    return holds, NO_BINDERS, prop, "not", hp, fp


def _line_pair(args, op: str) -> tuple:
    t1, a1, b1 = _line_span(args[0], op)
    t2, a2, b2 = _line_span(args[1], op)
    return t1, a1, b1, t2, a2, b2


@_verdict_op("unique_intersection_verdict", ("m", "m"), "unique intersection", "reject unique intersection",
             "two lines y = a x + b and y = c x + d meet in exactly one point exactly when a ≠ c: `unique "
             "intersection` names the point, `reject unique intersection` shows no common point (parallel, b ≠ d) or "
             "two common points (the same line) (question words: lines proposed to meet, one intersection, the "
             "intersection claim); refs: the two line equations")
def _unique_intersection_verdict(args):
    t1, a1, b1, t2, a2, b2 = _line_pair(args, "unique_intersection_verdict")
    prop = Term(f"∃! p : ℝ × ℝ, p ∈ {{(x, y) : ℝ × ℝ | {t1} ∧ {t2}}}", BINDER)
    if a1 != a2:
        x = (b2 - b1) / (a1 - a2)
        y = a1 * x + b1
        hp = (f"refine ⟨({_lit(x)}, {_lit(y)}), by norm_num, ?_⟩",
              "rintro ⟨x, y⟩ ⟨h1, h2⟩",
              "simp only [Prod.mk.injEq]",
              "constructor <;> linarith")
        return True, NO_BINDERS, prop, "not", hp, ()
    if b1 != b2:
        fp = ("rintro ⟨⟨x, y⟩, ⟨h1, h2⟩, -⟩", "linarith")
    else:
        fp = ("rintro ⟨p, -, h1⟩",
              f"have h2 := h1 (0, {_lit(b1)}) (by norm_num)",
              f"have h3 := h1 (1, {_lit(a1 + b1)}) (by norm_num)",
              "rw [← h3] at h2",
              "have h4 := congrArg Prod.fst h2",
              "norm_num at h4")
    return False, NO_BINDERS, prop, "not", (), fp


@_verdict_op("ptolemy_verdict", ("n",) * 6, "valid Ptolemy data", "reject cyclic claim",
             "a quadrilateral ABCD with sides AB, BC, CD, DA and diagonals AC, BD is cyclic exactly when "
             "AB·CD + BC·DA = AC·BD: `valid Ptolemy data` builds the quadrilateral on the circle with diameter AC "
             "(right angles at B and D; other lengths are refused), `reject cyclic claim` applies Ptolemy "
             "(`EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical`; question words: sides, "
             "diagonals, cyclic, Ptolemy's relation); refs: AB, BC, CD, DA, AC, BD")
def _ptolemy_verdict(args):
    a, b, c, d, p, q = (_sv(x) for x in args)
    _pos_lengths("ptolemy_verdict", a, b, c, d, p, q)
    sa, sb, sc, sd, sp_, sq = (_s(x) for x in args)
    E = _E2
    prop = Term(f"∃ A B C D P : {E}, EuclideanGeometry.Cospherical ({{A, B, C, D}} : Set ({E})) ∧ ∠ A P C = π ∧ "
                f"∠ B P D = π ∧ dist A B = {sa} ∧ dist B C = {sb} ∧ dist C D = {sc} ∧ dist D A = {sd} ∧ "
                f"dist A C = {sp_} ∧ dist B D = {sq}", BINDER)
    holds = a * c + b * d == p * q
    fp = ("rintro ⟨A, B, C, D, P, h1, h2, h3, h4, h5, h6, h7, h8, h9⟩",
          "have h10 := EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical h1 h2 h3",
          "rw [h4, h5, h6, h7, h8, h9] at h10",
          "norm_num at h10")
    if not holds:
        return False, NO_BINDERS, prop, "not", (), fp
    if a * a + b * b != p * p or c * c + d * d != p * p:
        raise LeanOpError("op_arg_type", "ptolemy_verdict: the witness puts AC on a diameter, so AB² + BC² and "
                                         "CD² + DA² must both be AC²; these lengths are refused")
    h = p / 2
    A, C = (-h, Fraction(0)), (h, Fraction(0))
    B = (-h + a * a / p, a * b / p)
    D = (-h + d * d / p, -c * d / p)
    t = B[1] / (B[1] - D[1])
    P = (B[0] + t * (D[0] - B[0]), Fraction(0))
    pa, pb, pc, pd, pp = (_pt(*X) for X in (A, B, C, D, P))
    r1 = (C[0] - P[0]) / (A[0] - P[0])
    r2 = (D[1] - P[1]) / (B[1] - P[1])
    ne = lambda j: f"fun h0 => by have k2 := congrArg (fun w : {E} => w {j}) h0; norm_num at k2"
    hp = (f"refine ⟨{pa}, {pb}, {pc}, {pd}, {pp}, ⟨!₂[0, 0], {_lit(h)}, ?_⟩, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩",
          "· simp only [Set.mem_insert_iff, Set.mem_singleton_iff]",
          f"  rintro x (rfl | rfl | rfl | rfl) <;> {_NORM_DIST}",
          "· rw [EuclideanGeometry.angle, InnerProductGeometry.angle_eq_pi_iff]",
          f"  exact ⟨{ne(0)}, {_lit(r1)}, by norm_num, by ext i; fin_cases i <;> norm_num⟩",
          "· rw [EuclideanGeometry.angle, InnerProductGeometry.angle_eq_pi_iff]",
          f"  exact ⟨{ne(1)}, {_lit(r2)}, by norm_num, by ext i; fin_cases i <;> norm_num⟩",
          f"all_goals {_NORM_DIST}")
    return True, NO_BINDERS, prop, "not", hp, fp


def _median_witness(m: Fraction, b: Fraction) -> tuple:
    """`w` lines: A = (0, m), B = (−b/2, 0), C = (b/2, 0) meet AB = AC = s and BC = b."""
    (A, B, C, M), _ = _iso_witness(m, b)
    return (f"refine ⟨{A}, {B}, {C}, ?_, ?_, ?_⟩",
            f"· {_NORM_DIST}", f"· {_NORM_DIST}", f"· {_NORM_DIST}")


@_verdict_op("median_length_verdict", ("n", "n", "n"), "valid median length", "reject median length",
             "the median AM of an isosceles triangle with AB = AC = s and base BC = b has AM² = s² − (b/2)² "
             "(Apollonius, `EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq`; "
             "question words: AB = AC, base BC, M the midpoint, whether AM = m is valid); refs: s, b, m")
def _median_length_verdict(args):
    s, b, m = (_sv(x) for x in args)
    _pos_lengths("median_length_verdict", s, b, m)
    ts, tb, tm = (_s(x) for x in args)
    m0 = _isqrt_q("median_length_verdict", s * s - b * b / 4)
    binders = _binders(tuple(_groups(f"(A B C : {_E2}) (h1 : dist A B = {ts}) (h2 : dist A C = {ts}) "
                                     f"(h3 : dist B C = {tb})")))
    prop = binop(Term("dist A (midpoint ℝ B C)", ATOM), "=", Term(tm, ATOM))
    hp = (_APOLLONIUS.replace("h5", "h4"), "rw [h1, h2, h3] at h4",
          f"have h5 : dist A (midpoint ℝ B C) ^ 2 = {tm} ^ 2 := by linarith",
          "exact (pow_left_inj₀ dist_nonneg (by norm_num) two_ne_zero).1 h5")
    fp = ("intro h4", _APOLLONIUS, "rw [h1, h2, h3, h4] at h5", "norm_num at h5")
    return m == m0, binders, prop, "rel", hp, fp, _median_witness(m0, b)


@_verdict_op("median_possible_verdict", ("n", "n"), "valid median length", "reject median length",
             "an isosceles triangle with AB = AC = s has a median AM = m to its base exactly when 0 < m < s "
             "(Apollonius: BC² = 4(s² − m²) > 0); `valid median length` builds the triangle (a rational base only), "
             "`reject median length` applies Apollonius (question words: AB = AC, the median to the base is claimed "
             "to be m, whether this is possible); refs: s, m")
def _median_possible_verdict(args):
    s, m = _sv(args[0]), _sv(args[1])
    _pos_lengths("median_possible_verdict", s, m)
    ts, tm = _s(args[0]), _s(args[1])
    E = _E2
    prop = Term(f"∃ A B C : {E}, ¬ Collinear ℝ {{A, B, C}} ∧ dist A B = {ts} ∧ dist A C = {ts} ∧ "
                f"dist A (midpoint ℝ B C) = {tm}", BINDER)
    if m >= s:
        fp = ("rintro ⟨A, B, C, h1, h2, h3, h4⟩", _APOLLONIUS, "rw [h2, h3, h4] at h5")
        if m > s:
            fp += ("nlinarith [sq_nonneg (dist B C)]",)
        else:
            fp += ("have h6 : dist B C = 0 := by nlinarith [sq_nonneg (dist B C), dist_nonneg (x := B) (y := C)]",
                   "rw [dist_eq_zero] at h6", "subst h6",
                   "exact h1 (by rw [Set.pair_eq_singleton]; exact collinear_pair ℝ _ _)")
        return False, NO_BINDERS, prop, "not", (), fp
    half = _isqrt_q("median_possible_verdict", s * s - m * m)
    vals = [(Fraction(0), m), (-half, Fraction(0)), (half, Fraction(0))]
    pts = [_pt(*v) for v in vals]
    hp = (f"refine ⟨{pts[0]}, {pts[1]}, {pts[2]}, ?_, ?_, ?_, ?_⟩",
          *_bullet(_not_collinear_proof(pts, vals)),
          f"· {_NORM_DIST}", f"· {_NORM_DIST}",
          f"· rw [show midpoint ℝ ({pts[1]} : {E}) {pts[2]} = !₂[0, 0] by ext i; fin_cases i <;> norm_num [midpoint_eq_smul_add]]",
          f"  {_NORM_DIST}")
    return True, NO_BINDERS, prop, "not", hp, ()


@_verdict_op("median_claim_verdict", ("n", "n", "n"), "valid median claim", "reject median claim",
             "a point M with BM + MC = BC lies on side BC (`dist_add_dist_eq_iff`), and it is the foot of the median "
             "from A exactly when BM = MC: `valid median claim` puts M at lineMap B C (1/2), `reject median claim` "
             "measures the midpoint's halves (question words: M on BC splits it into BM and MC, whether AM is a "
             "median); refs: BC, BM, MC")
def _median_claim_verdict(args):
    bc, bm, mc = (_sv(x) for x in args)
    _pos_lengths("median_claim_verdict", bc, bm, mc)
    if bm + mc != bc:
        raise LeanOpError("op_arg_type", f"median_claim_verdict: BM + MC = {bm + mc} is not BC = {bc}")
    tbc, tbm, tmc = (_s(x) for x in args)
    E = _E2
    binders = _binders(tuple(_groups(f"(B C M : {E}) (h1 : dist B C = {tbc}) (h2 : dist B M = {tbm}) "
                                     f"(h3 : dist M C = {tmc})")))
    prop = binop(Term("M", ATOM), "=", Term("midpoint ℝ B C", ATOM))
    hp = ("have h4 : Wbtw ℝ B M C := dist_add_dist_eq_iff.1 (by rw [h1, h2, h3]; norm_num)",
          "obtain ⟨t, ⟨h5, h6⟩, rfl⟩ := h4",
          "rw [dist_left_lineMap, h1, Real.norm_eq_abs, abs_of_nonneg h5] at h2",
          "rw [dist_lineMap_right, h1, Real.norm_eq_abs, abs_of_nonneg (by linarith)] at h3",
          "have h7 : t = 1 / 2 := by linarith",
          "rw [h7, midpoint, invOf_eq_inv, one_div]")
    fp = ("intro h4", "rw [h4, dist_left_midpoint, h1] at h2", "rw [h4, dist_midpoint_right, h1] at h3",
          "linarith")
    B, C, M = _pt(0, 0), _pt(bc, 0), _pt(bm, 0)
    w = (f"refine ⟨{B}, {C}, {M}, ?_, ?_, ?_⟩",
         f"· {_NORM_DIST}", f"· {_NORM_DIST}", f"· {_NORM_DIST}")
    return bm == mc, binders, prop, "rel", hp, fp, w


# ---- 11.12: where the image of an inversion lies (three outcomes, each its own statement)

_INV_LABELS = ("P' is outside", "P' is inside", "P' is fixed")


def _inversion_location(args, outcome, value):
    if value:
        raise LeanOpError("op_typing", f"inversion_location: a verdict has no holes; the lane gives {len(value)}")
    if outcome not in _INV_LABELS:
        raise LeanOpError("verdict_outcome", f"inversion_location decides one of {list(_INV_LABELS)}, not {outcome!r}")
    R, d = _sv(args[0]), _sv(args[1])
    _pos_lengths("inversion_location", R, d)
    tR, td = _s(args[0]), _s(args[1])
    want = _INV_LABELS[0] if d < R else _INV_LABELS[1] if d > R else _INV_LABELS[2]
    if outcome != want:
        raise LeanOpError("verdict_disagrees", f"inversion_location: OP = {d}, R = {R} give {want!r}; the guess says "
                                               f"{outcome!r}")
    binders = _binders(tuple(_groups(f"(O P : {_E2}) (h1 : dist O P = {td})")))
    img = f"EuclideanGeometry.inversion O {tR} P"
    props = {_INV_LABELS[0]: Term(f"{tR} < dist O ({img})", REL),
             _INV_LABELS[1]: Term(f"dist O ({img}) < {tR}", REL),
             _INV_LABELS[2]: binop(Term(img, ATOM), "=", Term("P", ATOM))}
    st = {k: verdict(v, True, binders, "not") for k, v in props.items()}
    if outcome == _INV_LABELS[2]:
        proof = ("exact EuclideanGeometry.inversion_of_mem_sphere (by rw [Metric.mem_sphere, dist_comm]; exact h1)",)
    else:
        proof = ("rw [EuclideanGeometry.dist_center_inversion, h1]", "norm_num")
    X = _pt(d, 0)
    k4 = f"have k4 : dist (0 : {_E2}) {X} = {_lit(d)} := by {_NORM_DIST}"
    refutes = []
    for other in _INV_LABELS:
        if other == outcome:
            continue
        if _INV_LABELS[2] in (outcome, other):
            fixed_t = outcome == _INV_LABELS[2]
            lines = ("intro k1", k4, f"have k2 := k1 0 {X} k4", f"have k3 := t 0 {X} k4")
            lines += (("rw [k3, k4] at k2", "norm_num at k2") if fixed_t else ("rw [k2, k4] at k3", "norm_num at k3"))
        else:
            lines = ("intro k1", k4, f"linarith [k1 0 {X} k4, t 0 {X} k4]")
        refutes.append((other, lines))
    return LeanBuilt(st[outcome], proof, others=tuple((k, st[k]) for k in _INV_LABELS if k != outcome),
                     refutes=tuple(refutes))


_lean_op("inversion_location", ("n", "n"), LANE_TYPED, "",
         "inversion at O with radius R sends P (OP = d) to distance R²/d: outside the circle when d < R, inside when "
         "d > R, and P itself when d = R (`EuclideanGeometry.dist_center_inversion`, "
         "`EuclideanGeometry.inversion_of_mem_sphere`; question words: inversion radius, OP, whether the image is "
         "inside, outside or fixed); refs: R, OP", kind="verdict")(_inversion_location)


# ---- 11.6: a power of a root of unity, reduced by z^n = 1 (k = n·q + r, so z^k = (z^n)^q · z^r = z^r)

def _unit_root_power(op: str, root: str, rv: complex, e, one, n, k) -> tuple:
    ev, ov, nv, kv = (_qnum(x) for x in (e, one, n, k))
    if ov != 1 or ev != nv or nv <= 0 or kv < 0 or nv.denominator != 1 or kv.denominator != 1:
        raise LeanOpError("op_arg_type", f"{op}: root^{ev} = {ov} with n = {nv}, k = {kv} is not a root of unity "
                                         "power")
    if rv ** int(nv) != 1:
        raise LeanOpError("op_arg_type", f"{op}: {root} is not an n-th root of unity for n = {nv}")
    q, r = divmod(int(kv), int(nv))
    w = rv ** r
    want = [Fraction(int(round(w.real))), Fraction(int(round(w.imag)))]
    # the root is written in place at both uses (L68: a binder bound to a numeral is a numeral)
    z = f"({root} : ℂ)" if root[0] == "-" else root
    sig = f"(h1 : {z} ^ {_numl(e)} = {_numl(one)})"
    proof = (f"rw [show ({_numl(k)} : ℕ) = {_numl(n)} * {q} + {r} by norm_num, pow_add, pow_mul, h1, one_pow, one_mul]",
             "apply Complex.ext <;> simp" + (" [pow_succ]" if r else ""))  # z ^ 0 needs no unfolding
    hw = "(by apply Complex.ext <;> simp [pow_succ])"
    u = ("  intro v1 v2 h\n"
         f"  have k1 := (h {hw}).symm.trans (t {hw})\n"
         "  rw [Complex.ext_iff] at k1\n"
         "  exact k1")
    return sig, (f"{z} ^ {_numl(k)} = ⟨", _Hole(1, False), ", ", _Hole(2, False), "⟩"), want, proof, u


@_w11_value("unit_root_power_i", ("n", "n", "n", "n"), "ℝ ; ℝ",
            "a power of the root of unity i: with i^n = 1 and k = n·q + r, i^k = (i^n)^q · i^r = i^r (question words: "
            "root = i with root^n = 1, n, k, root^k); refs: the exponent of root^n, the 1, n, k")
def _unit_root_power_i(args):
    return _unit_root_power("unit_root_power_i", "Complex.I", 1j, *args)


@_w11_value("unit_root_power_neg_one", ("n", "n", "n", "n", "n"), "ℝ ; ℝ",
            "a power of the root of unity −1: with (−1)^n = 1 and k = n·q + r, (−1)^k = ((−1)^n)^q · (−1)^r = "
            "(−1)^r (question words: root = −1 with root^n = 1, n, k, root^k); refs: the −1, the exponent of root^n, "
            "the 1, n, k")
def _unit_root_power_neg_one(args):
    if _qnum(args[0]) != -1:
        raise LeanOpError("op_arg_type", "unit_root_power_neg_one: the root is not −1")
    return _unit_root_power("unit_root_power_neg_one", "-1", -1, *args[1:])


# ---- 11.4: whether a point is the intersection of two stated lines

@_verdict_op("intersection_point_verdict", ("n", "n", "m", "m"), "valid intersection", "reject intersection",
             "a point is the intersection of two lines exactly when it satisfies both equations (question words: point "
             "proposed as the intersection of y = a x + b and y = c x + d, the coordinate check); refs: the point's "
             "x, y, the two line equations")
def _intersection_point_verdict(args):
    x0, y0 = _qnum(args[0]), _qnum(args[1])
    t1, a1, b1 = _line_span(args[2], "intersection_point_verdict")
    t2, a2, b2 = _line_span(args[3], "intersection_point_verdict")
    holds = y0 == a1 * x0 + b1 and y0 == a2 * x0 + b2
    prop = binop(Term(f"(({_numl(args[0])} : ℝ), ({_numl(args[1])} : ℝ))", ATOM), "∈",
                 Term(f"{{(x, y) : ℝ × ℝ | {t1} ∧ {t2}}}", ATOM))
    hp = ("norm_num",)
    fp = ("norm_num",)
    return holds, NO_BINDERS, prop, "rel", hp, fp


# ---- 11.4 sibling: the y-axis intercept of a line a x + b y = c (b ≠ 0), not printed in the question

def _linear_span(span, what: str) -> tuple:
    """(Lean text, a, b, c) of a span `a x + b y = c` in any arrangement (linear in x and y)."""
    if span.kind != "Eq" or not set(span.symbols) <= {"x", "y"}:
        raise LeanOpError("op_arg_type", f"{what}: {span.ref} {span.text!r} is not a line in x and y")
    lhs, rhs = span.parts
    sp = _sympy()
    x, y = sp.Symbol("x"), sp.Symbol("y")
    e = sp.expand(sp.sympify(lhs.value) - sp.sympify(rhs.value))
    poly = sp.Poly(e, x, y)
    if poly.total_degree() > 1:
        raise LeanOpError("op_arg_type", f"{what}: {span.ref} {span.text!r} is not linear")
    a, b = _frac_val(poly.coeff_monomial(x)), _frac_val(poly.coeff_monomial(y))
    c = -_frac_val(poly.coeff_monomial(1))
    return span_term(span).text, a, b, c


@_w11_value("y_axis_intercept", ("m",), "ℝ ; ℝ",
            "the y-axis intercept of a line is its one point with x = 0 (question words: the y-axis intercept of "
            "a x + b y = c); refs: the line equation")
def _y_axis_intercept(args):
    t1, a, b, c = _linear_span(args[0], "y_axis_intercept")
    if b == 0:
        raise LeanOpError("op_arg_type", "y_axis_intercept: a vertical line")
    parts = (f"{{(x, y) : ℝ × ℝ | {t1} ∧ x = 0}} = {{(", _Hole(1, False), ", ", _Hole(2, False), ")}")
    return NO_BINDERS, parts, [Fraction(0), c / b], _LINE_PROOF, _U_PAIR_SET


# ---- 11.13: the external angle bisector divides BC externally in the ratio AB : AC
#
# The external bisector at A is the line through A whose angles with AB and AC sum to π (∠BAD + ∠DAC = π: it
# makes equal angles with AB and with the extension of CA). With D = lineMap B C s, the angle condition is
# ⟪d, w⟫·‖u‖ = −⟪d, u⟫·‖w‖ (`Real.arccos_injOn`, `InnerProductGeometry.angle_neg_right`), which factors as
# ‖d‖·(⟪u, w⟫ + ‖u‖‖w‖)·((1 − s)‖u‖ + s‖w‖) = 0; the middle factor is not 0 because ∠BAC ≠ π. So
# (1 − s)·AB + s·AC = 0 and the directed ratio BD/DC (D − B = r·(C − D)) is −AB/AC. AB = AC has no D.

_EXT_CORE = (
    "obtain ⟨s, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2",
    "have h5 : B ≠ A := fun h6 => h1 (by rw [h6, Set.insert_eq_of_mem (Set.mem_insert _ _)]; exact collinear_pair ℝ _ _)",
    "have h6 : C ≠ A := fun h7 => h1 (by rw [h7, Set.pair_comm, Set.insert_eq_of_mem (Set.mem_insert _ _)]; "
    "exact collinear_pair ℝ _ _)",
    "have h7 : AffineMap.lineMap B C s ≠ A := fun h8 => h1 (by",
    "  rw [← h8]",
    "  exact collinear_insert_of_mem_affineSpan_pair (AffineMap.lineMap_mem_affineSpan_pair _ _ _))",
    "have h8 : ∠ B A C ≠ π := fun h9 => h1 (by",
    "  have h10 := EuclideanGeometry.collinear_of_angle_eq_pi h9",
    "  rwa [Set.insert_comm] at h10)",
    "rw [EuclideanGeometry.angle, EuclideanGeometry.angle] at h3",
    "rw [EuclideanGeometry.angle] at h8",
    "set u := B -ᵥ A",
    "set w := C -ᵥ A",
    "set d := AffineMap.lineMap B C s -ᵥ A",
    "have h9 : d = (1 - s) • u + s • w := by",
    "  simp only [d, u, w, AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]",
    "  module",
    "have h10 : u ≠ 0 := vsub_ne_zero.2 h5",
    "have h11 : w ≠ 0 := vsub_ne_zero.2 h6",
    "have h12 : d ≠ 0 := vsub_ne_zero.2 h7",
    "have h13 : InnerProductGeometry.angle d (-w) = InnerProductGeometry.angle d u := by",
    "  rw [InnerProductGeometry.angle_neg_right, InnerProductGeometry.angle_comm d u]",
    "  linarith",
    "unfold InnerProductGeometry.angle at h13",
    "have h14 := Real.arccos_injOn (abs_le.1 (abs_real_inner_div_norm_mul_norm_le_one d (-w)))",
    "  (abs_le.1 (abs_real_inner_div_norm_mul_norm_le_one d u)) h13",
    "rw [norm_neg, inner_neg_right] at h14",
    "have h15 : ‖d‖ ≠ 0 := norm_ne_zero_iff.2 h12",
    "have h16 : ‖u‖ ≠ 0 := norm_ne_zero_iff.2 h10",
    "have h17 : ‖w‖ ≠ 0 := norm_ne_zero_iff.2 h11",
    "rw [div_eq_div_iff (mul_ne_zero h15 h17) (mul_ne_zero h15 h16)] at h14",
    "have h30 : inner ℝ w u = inner ℝ u w := real_inner_comm _ _",
    "have h31 : inner ℝ d u = (1 - s) * ‖u‖ ^ 2 + s * inner ℝ u w := by",
    "  rw [h9, inner_add_left, real_inner_smul_left, real_inner_smul_left, real_inner_self_eq_norm_sq, h30]",
    "have h32 : inner ℝ d w = (1 - s) * inner ℝ u w + s * ‖w‖ ^ 2 := by",
    "  rw [h9, inner_add_left, real_inner_smul_left, real_inner_smul_left, real_inner_self_eq_norm_sq]",
    "rw [h31, h32] at h14",
    "have h18 : inner ℝ u w + ‖u‖ * ‖w‖ ≠ 0 := by",
    "  intro h19",
    "  apply h8",
    "  exact (InnerProductGeometry.inner_eq_neg_mul_norm_iff_angle_eq_pi h10 h11).1 (by linarith)",
    "have h19 : dist A B = ‖u‖ := by rw [dist_comm, dist_eq_norm_vsub]",
    "have h20 : dist A C = ‖w‖ := by rw [dist_comm, dist_eq_norm_vsub]",
    "rw [h19, h20, div_eq_iff h17] at h4",
    "have h21 : (1 - s) * ‖u‖ + s * ‖w‖ = 0 := by",
    "  have h22 : ‖d‖ * (inner ℝ u w + ‖u‖ * ‖w‖) * ((1 - s) * ‖u‖ + s * ‖w‖) = 0 := by linear_combination -h14",
    "  rcases mul_eq_zero.1 h22 with h23 | h23",
    "  · exact absurd h23 (mul_ne_zero h15 h18)",
    "  · exact h23")


@_w11_value("external_bisector_ratio", ("n", "n"), "ℝ",
            "the external bisector at A (∠BAD + ∠DAC = π) meets line BC at D with directed ratio BD/DC = −AB/AC "
            "(D − B = r·(C − D)); derived from the inner-product form of the angle condition, `Real.arccos_injOn` "
            "(question words: external bisector of angle A meets the extension of BC, AB:AC = p:q, the directed "
            "ratio BD/DC); refs: p, q of AB:AC")
def _external_bisector_ratio(args):
    p, q = _sv(args[0]), _sv(args[1])
    _pos_lengths("external_bisector_ratio", p, q)
    if p == q:
        raise LeanOpError("op_arg_type", "external_bisector_ratio: AB = AC, the external bisector is parallel to BC")
    tp, tq = _s(args[0]), _s(args[1])
    P = f"({tp} / {tq})"
    S = p / (p - q)
    E = _E2
    sig = (f"(A B C D : {E}) (h1 : ¬ Collinear ℝ {{A, B, C}}) (h2 : D ∈ line[ℝ, B, C]) (h3 : ∠ B A D + ∠ D A C = π) "
           f"(h4 : dist A B / dist A C = {tp} / {tq})")
    proof = (*_EXT_CORE,
             f"have h22 : s = {_lit(S)} := by",
             "  rw [h4] at h21",
             f"  have h23 : ‖w‖ * ({P} - s * ({P} - 1)) = 0 := by linear_combination h21",
             "  rcases mul_eq_zero.1 h23 with h24 | h24",
             "  · exact absurd h24 h17",
             "  · linarith",
             "subst h22",
             "rw [AffineMap.lineMap_apply]",
             "simp only [vsub_eq_sub, vadd_eq_add]",
             "module")
    # witness: A = 0, B = (p, 0), C = q·(3/5, 4/5), D = lineMap B C S
    vA, vB, vC = (Fraction(0), Fraction(0)), (p, Fraction(0)), (3 * q / 5, 4 * q / 5)
    vD = (vB[0] + S * (vC[0] - vB[0]), vB[1] + S * (vC[1] - vB[1]))
    A, B, C, D = (_pt(*v) for v in (vA, vB, vC, vD))
    NN = "norm_num [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_eq_iff_mul_self_eq_of_pos]"
    ncol = _not_collinear_proof([A, B, C], [vA, vB, vC])
    u = _lines(
        "  intro v1 h",
        f"  have k1 : ¬ Collinear ℝ {{({A} : {E}), {B}, {C}}} := by",
        *("    " + ln for ln in ncol),
        f"  have k2 : ({D} : {E}) ∈ line[ℝ, {B}, {C}] :=",
        f"    mem_affineSpan_pair_iff_exists_lineMap_eq.2 ⟨{_lit(S)}, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩",
        f"  have k3 : ∠ ({B} : {E}) {A} {D} + ∠ ({D} : {E}) {A} {C} = π := by",
        f"    have e1 : ({B} : {E}) -ᵥ {A} = {B} := by ext i; fin_cases i <;> norm_num",
        f"    have e2 : ({D} : {E}) -ᵥ {A} = {D} := by ext i; fin_cases i <;> norm_num",
        f"    have e3 : ({C} : {E}) -ᵥ {A} = {C} := by ext i; fin_cases i <;> norm_num",
        "    rw [EuclideanGeometry.angle, EuclideanGeometry.angle, e1, e2, e3]",
        f"    have k5 : InnerProductGeometry.angle ({B} : {E}) {D} = InnerProductGeometry.angle ({D} : {E}) (-{C}) := by",
        "      unfold InnerProductGeometry.angle",
        "      congr 1",
        "      rw [norm_neg, inner_neg_right]",
        f"      have k6 : ‖({B} : {E})‖ = {_lit(p)} := by {NN}",
        f"      have k7 : ‖({C} : {E})‖ = {_lit(q)} := by {NN}",
        f"      have k8 : ‖({D} : {E})‖ ≠ 0 := by",
        "        rw [norm_ne_zero_iff]",
        "        intro k9",
        f"        have k10 := congrArg (fun w : {E} => w {0 if vD[0] != 0 else 1}) k9",
        "        norm_num at k10",
        "      rw [k6, k7, div_eq_div_iff (mul_ne_zero (by norm_num) k8) (mul_ne_zero k8 (by norm_num))]",
        "      simp only [PiLp.inner_apply, Fin.sum_univ_two]",
        "      norm_num",
        "      ring",
        "    rw [k5, InnerProductGeometry.angle_neg_right]",
        "    ring",
        f"  have k4 : dist ({A} : {E}) {B} / dist ({A} : {E}) {C} = {tp} / {tq} := by",
        f"    rw [show dist ({A} : {E}) {B} = {_lit(p)} by {_NORM_DIST},",
        f"      show dist ({A} : {E}) {C} = {_lit(q)} by {_NORM_DIST}]",
        "  have k5 := (h _ _ _ _ k1 k2 k3 k4).symm.trans (t _ _ _ _ k1 k2 k3 k4)",
        f"  have k6 : ({C} : {E}) -ᵥ {D} ≠ 0 := by",
        "    intro k7",
        f"    have k8 := congrArg (fun w : {E} => w {0 if vC[0] != vD[0] else 1}) k7",
        "    norm_num at k8",
        "  exact smul_left_injective ℝ k6 k5")
    return sig, ("D -ᵥ B = (", _Hole(1, False), " : ℝ) • (C -ᵥ D)"), [-p / q], proof, u
