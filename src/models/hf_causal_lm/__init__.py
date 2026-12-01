"""Pretrained HF causal LMs in the model registry (``hf_causal_lm``; Spec 02 §7.1).

``wrapper`` loads, resizes and wraps the model; ``source_manifest`` digests
what was loaded (§2.4 step 1); ``identity_gate`` is G-01 (§2.4) and the run
manifest it binds to.
"""
from .wrapper import HFCausalLMConfig, HFCausalLMWrapper, create_hf_causal_lm

__all__ = ["HFCausalLMConfig", "HFCausalLMWrapper", "create_hf_causal_lm"]
