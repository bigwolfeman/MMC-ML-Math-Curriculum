"""Eval config for the d768 prelude-only Olympiad seed (matches the forgetting-run model
+ quant stack exactly). Exports target_config() and apply_quant() per eval_math_checkpoint.py.
"""
def target_config():
    from morph.model.transformer import MORPHConfig
    return MORPHConfig(
        d_model=768, n_heads=6, n_kv_heads=6, d_ff=2048, vocab_size=49169,
        max_seq_len=512, n_prelude=4, n_core=0, n_coda=0, mean_depth=1, max_depth=1,
        bptt_depth=1, ckpt_grad_iters=-1, channel_dims=(384, 240, 144), compression=2,
        csa_compress_ratio=8, hca_compress_ratio=256, top_k=256, window_size=256,
        context_len=512, lorentz_fraction=0.25, bigram_hash_vocab=0, ce_chunk_size=1024,
        use_kernels=False, hc_streams=4, hc_tau=1.0, hc_cayley_iters=3, hc_cayley_alpha=0.1,
        hc_init_gain=0.1, hc_use_kernel=False, l2_persist=False, retention=True,
        retention_layers=(1,), retention_heads=6, retention_chunk=128, retention_gate_init=-6.0,
        retention_carry=True, retention_gate_bias=2.0, core_gain_clip=0.0, dropout=0.0,
    )

def apply_quant(model):
    from morph.model.ternary_qat import apply_ternary_qat
    from morph.model.embed_quant import apply_embed_quant
    tern = apply_ternary_qat(model, scope="backbone", scale_group="tensor")
    emb = apply_embed_quant(model, embed_quant="int6", lm_head_quant="off")
    return {"ternary": tern, "embed": emb}
