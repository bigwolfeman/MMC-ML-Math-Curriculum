"""Transplant verification gates, runnable against real checkpoints.

Gates (Spec.md §5, calibrated by tests/growth/test_transplant_e2e.py):
  G1  seen-logit fidelity   max |logit_grown - logit_seed| over compact rows
  G2  greedy parity         full-vocab argmax == mapped seed argmax (hard);
                            unseen softmax mass reported (informational —
                            MORPH's tied head has no bias, so unseen rows sit
                            at ~0 logits until continued pretraining pushes
                            them down)
  G3  KL(seed || grown)     over the compact support

Usage (module API): verify(seed_model, grown_model, compact_to_full, batches)
-> dict of metrics. Both models in eval mode; batches are compact-id tensors.
"""
from __future__ import annotations

import numpy as np
import torch
import torch.nn.functional as F

DEFAULT_GATES = {"g1_max_logit_diff": 1e-2, "g2_greedy_parity": 1.0,
                 "g3_max_kl": 1e-3}


@torch.no_grad()
def verify(seed_model, grown_model, compact_to_full: np.ndarray,
           batches: list[torch.Tensor], gates: dict | None = None) -> dict:
    gates = {**DEFAULT_GATES, **(gates or {})}
    c2f = torch.from_numpy(compact_to_full.astype(np.int64))
    v_full = grown_model.cfg.vocab_size if hasattr(grown_model, "cfg") else None

    g1, g3, parity_num, parity_den, mass = 0.0, 0.0, 0, 0, 0.0
    for ids_c in batches:
        ids_f = c2f[ids_c]
        a = seed_model(ids_c)["logits"].float()
        bf = grown_model(ids_f)["logits"].float()
        b = bf[..., c2f]
        g1 = max(g1, (a - b).abs().max().item())
        kl = F.kl_div(b.log_softmax(-1), a.log_softmax(-1),
                      log_target=True, reduction="none").sum(-1)
        g3 = max(g3, kl.max().item())
        am_seed = c2f[a.argmax(-1)]
        am_grown = bf.argmax(-1)
        parity_num += (am_seed == am_grown).sum().item()
        parity_den += am_seed.numel()
        if v_full is not None:
            p = bf.softmax(-1)
            unseen = torch.ones(v_full, dtype=torch.bool, device=p.device)
            unseen[c2f] = False
            mass = max(mass, p[..., unseen].sum(-1).max().item())

    metrics = {
        "g1_max_logit_diff": g1,
        "g2_greedy_parity": parity_num / max(parity_den, 1),
        "g2_unseen_mass_max": mass,
        "g3_max_kl": g3,
    }
    metrics["pass"] = (
        metrics["g1_max_logit_diff"] < gates["g1_max_logit_diff"]
        and metrics["g2_greedy_parity"] >= gates["g2_greedy_parity"]
        and metrics["g3_max_kl"] < gates["g3_max_kl"]
    )
    return metrics
