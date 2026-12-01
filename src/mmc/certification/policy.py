"""Certification policy for generated curriculum data."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

from mmc.certification.levels import (
    CertificationLevel,
    min_level,
    parse_certification_level,
)


@dataclass(frozen=True, slots=True)
class CertificationPolicy:
    """Declarative minimum levels by stage and problem type."""

    name: str
    stage_min_levels: Mapping[str, CertificationLevel] = field(default_factory=dict)
    problem_type_min_levels: Mapping[str, CertificationLevel] = field(default_factory=dict)
    required_backends: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    allow_uncertified_stages: frozenset[str] = frozenset()

    def required_level_for(
        self,
        *,
        stage: int | str,
        problem_type: str,
        default: CertificationLevel = CertificationLevel.C0_SHAPE_VALID,
    ) -> CertificationLevel:
        """Return the stricter configured level for a problem."""

        stage_key = _stage_key(stage)
        required = self.stage_min_levels.get(stage_key, default)
        substage_override = self.stage_min_levels.get(str(stage))
        if substage_override is not None:
            # An explicit per-substage entry is authoritative: it is more
            # specific than a problem_type pattern, so problem_type escalation
            # does not raise the floor above it. Used for GateFix honest
            # reclassifications where a legacy problem_type would otherwise
            # re-escalate (e.g. 29.10's retired-C4 ``c4_proof_assembly`` type
            # must not force C3 now that the ``formal_artifact:`` path grants no
            # tier). No non-dotted parent keys are affected.
            return parse_certification_level(substage_override)
        for pattern, level in self.problem_type_min_levels.items():
            if pattern in problem_type:
                required = min_level(required, level)
        return parse_certification_level(required)


def _stage_key(stage: int | str) -> str:
    """Use parent-stage policy for dotted substages."""

    text = str(stage)
    return text.split(".", 1)[0]


LEGACY_DEFAULT_POLICY = CertificationPolicy(name="legacy_default")


CURRICULUM_CERTIFIED_POLICY = CertificationPolicy(
    name="curriculum_certified",
    stage_min_levels={
        "12": CertificationLevel.C1_ANSWER_ORACLE,
        "13": CertificationLevel.C2_PROOF_LEAF,
        "14": CertificationLevel.C2_PROOF_LEAF,
        "15": CertificationLevel.C1_ANSWER_ORACLE,
        "16": CertificationLevel.C2_PROOF_LEAF,
        "17": CertificationLevel.C2_PROOF_LEAF,
        "18": CertificationLevel.C2_PROOF_LEAF,
        "19": CertificationLevel.C2_PROOF_LEAF,
        "20": CertificationLevel.C2_PROOF_LEAF,
        "21": CertificationLevel.C2_PROOF_LEAF,
        "22": CertificationLevel.C2_PROOF_LEAF,
        "23": CertificationLevel.C2_PROOF_LEAF,
        "28": CertificationLevel.C2_PROOF_LEAF,
        # Band 85 (typed-IR bridge over real NL datasets). C1 is a real floor
        # here, not a formality: the band's only route to C1 is the IR battery
        # re-executing the DAG and perturbing every live fact. Leaving it at the
        # C0 default would let a shape-valid trace with an unverified answer
        # ship, which is the whole failure mode this band has to avoid.
        "85": CertificationLevel.C1_ANSWER_ORACLE,
        # GateFix (2026-07-20): honest reclassifications after the C3/C4 gate
        # holes were closed (AuditD). These substages were tier-inflated by a
        # closed hole; their honest, independently-earned tier is set here and
        # they are carved out of structural C3 escalation in certifier
        # ._requires_proof_assembly_level. They are REDESIGN CANDIDATES for a
        # real higher tier -- NOT to be faked back up.
        #   19.8  C3->C1: two parity branches, both decorative (nothing consumes
        #                 the split) + no independent recompute leaf -> only C1.
        #   24.14 C3->C2: two parallel branch coverages off P0, nothing consumes
        #                 them (structurally identical to the decorative fake).
        #   28.9  C3->C2: same pure-parallel-branch pattern (mod 2 & mod k).
        #   28.14 C4->C1: single leaf verified only by a self-attested artifact.
        #   28.15 C4->C1: same (imo_lite_full_trace, artifact was the only proof).
        "19.8": CertificationLevel.C1_ANSWER_ORACLE,
        "24.14": CertificationLevel.C2_PROOF_LEAF,
        "28.9": CertificationLevel.C2_PROOF_LEAF,
        "28.14": CertificationLevel.C1_ANSWER_ORACLE,
        "28.15": CertificationLevel.C1_ANSWER_ORACLE,
        # Stage 29 (formal bridge) certified C4 ONLY via self-attested offline
        # artifacts -- the retired path (maintainer ruling). Each 29.x has a single
        # leaf verified solely by that artifact, so its honest tier is C1. 29.10
        # additionally carries a legacy ``c4_proof_assembly`` problem_type (see
        # required_level_for) that must not re-escalate it to C3.
        "29": CertificationLevel.C1_ANSWER_ORACLE,
        "29.10": CertificationLevel.C1_ANSWER_ORACLE,
        # Stage 30 base level is C2 (2026-07-20 honest-C3 reclassification). The
        # IMO-lite per-domain substages (30.1-6/10/11) are GENUINELY single-leaf
        # proofs -> honest C2 (maintainer FINAL: single-leaf assembly = C2, not C3;
        # forcing C3 left them uncertifiable, required C3 / achieved C2). The
        # genuine multi-leaf assemblies (30.7/8/9/12) are escalated to C3
        # structurally via _requires_proof_assembly_level (root 30 in its set),
        # exactly like the stage-40 pattern above. See ImplB7 vlt note.
        "30": CertificationLevel.C2_PROOF_LEAF,
        "31": CertificationLevel.C2_PROOF_LEAF,
        "32": CertificationLevel.C2_PROOF_LEAF,
        "33": CertificationLevel.C2_PROOF_LEAF,
        "34": CertificationLevel.C2_PROOF_LEAF,
        "35": CertificationLevel.C2_PROOF_LEAF,
        "36": CertificationLevel.C2_PROOF_LEAF,
        "37": CertificationLevel.C2_PROOF_LEAF,
        "38": CertificationLevel.C2_PROOF_LEAF,
        "39": CertificationLevel.C2_PROOF_LEAF,
        # Stage 40 base level is C2 (executed-theorem computed atoms, 2026-07-19
        # F38-40 redesign). Only 40.12 is a genuine 2-leaf assembly; it is
        # escalated to C3 structurally via _requires_proof_assembly_level.
        "40": CertificationLevel.C2_PROOF_LEAF,
        "41": CertificationLevel.C2_PROOF_LEAF,
        "42": CertificationLevel.C2_PROOF_LEAF,
        "43": CertificationLevel.C2_PROOF_LEAF,
        "44": CertificationLevel.C2_PROOF_LEAF,
        "45": CertificationLevel.C2_PROOF_LEAF,
        "46": CertificationLevel.C2_PROOF_LEAF,
        "47": CertificationLevel.C2_PROOF_LEAF,
        "48": CertificationLevel.C2_PROOF_LEAF,
        "49": CertificationLevel.C2_PROOF_LEAF,
        "50": CertificationLevel.C2_PROOF_LEAF,
        "51": CertificationLevel.C2_PROOF_LEAF,
        "52": CertificationLevel.C2_PROOF_LEAF,
        "53": CertificationLevel.C2_PROOF_LEAF,
        "54": CertificationLevel.C2_PROOF_LEAF,
        "55": CertificationLevel.C2_PROOF_LEAF,
        "56": CertificationLevel.C2_PROOF_LEAF,
        "57": CertificationLevel.C2_PROOF_LEAF,
        "58": CertificationLevel.C2_PROOF_LEAF,
        "59": CertificationLevel.C2_PROOF_LEAF,
        "60": CertificationLevel.C2_PROOF_LEAF,
        "61": CertificationLevel.C2_PROOF_LEAF,
        "62": CertificationLevel.C2_PROOF_LEAF,
        # Exact computational bridge stages use compact symbolic traces rather
        # than proof-strategy traces. C1 requires both their dedicated shape
        # verifier and the generator's answer-oracle metadata to agree.
        "63": CertificationLevel.C1_ANSWER_ORACLE,
        "64": CertificationLevel.C1_ANSWER_ORACLE,
        "65": CertificationLevel.C1_ANSWER_ORACLE,
        "66": CertificationLevel.C1_ANSWER_ORACLE,
        "67": CertificationLevel.C1_ANSWER_ORACLE,
        "68": CertificationLevel.C1_ANSWER_ORACLE,
        "69": CertificationLevel.C1_ANSWER_ORACLE,
        "70": CertificationLevel.C1_ANSWER_ORACLE,
    },
    problem_type_min_levels={
        "proof_assembly": CertificationLevel.C3_PROOF_ASSEMBLY,
        "multi_lemma_assembly": CertificationLevel.C3_PROOF_ASSEMBLY,
        "full_trace": CertificationLevel.C3_PROOF_ASSEMBLY,
        # NOTE (2026-07-20 honest-C3 reclassification): the blanket "imo_lite"
        # -> C3 pattern was removed. It caught the stage-30 problem_types
        # ("imo_lite_algebra_proof", ...) unconditionally, forcing the GENUINELY
        # single-leaf IMO-lite substages (30.1-6/10/11) to require an unreachable
        # C3. Those are honest C2 (maintainer FINAL). The genuine multi-leaf IMO-lite
        # assemblies (30.7/8/9/12) still require C3 -- via structural escalation
        # in _requires_proof_assembly_level (root 30 + assemble:), exactly like
        # the stage-28 assemblies, NOT via a problem_type blanket. The imo_lite
        # problem_types stay (they route oracles, e.g. combinatorics.py:297).
        # Rounded-closure .6 lanes (43/45/46/47/48/49 band-C rebuilt as honest
        # C2 fact-chains; 51_6 band-D is still a legacy SINGLE-leaf b64 assembly).
        # None of them is >=2 independently-recomputed leaves, so the FINAL
        # honest-C3 policy (proof_graph.py) earns them only C2 — forcing C3 here
        # left every one UNCERTIFIABLE (required C3, achieved C2). Per the maintainer's
        # ruling (single-leaf C3->C2 is not a regression) they certify at their
        # root C2 level; 58-62 is the dedicated multi-leaf C3 band. The band-D
        # rebuild may re-escalate 51_6 if it becomes a genuine 2-leaf assembly.
    },
)


_POLICIES: dict[str, CertificationPolicy] = {
    LEGACY_DEFAULT_POLICY.name: LEGACY_DEFAULT_POLICY,
    CURRICULUM_CERTIFIED_POLICY.name: CURRICULUM_CERTIFIED_POLICY,
}


def get_certification_policy(policy: CertificationPolicy | str | None) -> CertificationPolicy:
    """Resolve a policy object or registered policy name."""

    if policy is None:
        return LEGACY_DEFAULT_POLICY
    if isinstance(policy, CertificationPolicy):
        return policy
    from mmc.legacy_names import LEGACY_POLICY_NAMES

    try:
        return _POLICIES[LEGACY_POLICY_NAMES.get(policy, policy)]
    except KeyError as exc:
        raise ValueError(f"unknown certification policy {policy!r}") from exc
