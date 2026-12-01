"""The tool program compiler (Spec 03): question transcriber, op table, compiler.

`transcribe.transcribe(question)` reads a question into typed references
(`m1..` math spans, `n1..` numbers, `v1..` letters, `d1..` structures, `f1..`
formulas). `registry` holds the typed ops (`Op`, `register`, `lookup`),
`printer` the canonical print of op results, and `compile.compile_lane`
turns an `op:` lane and a question into the program (STYLE §8.5). The op
modules `algebra`, `equations` and `discrete` register their ops when
`compile` is imported. Spec: `docs/specs/03-tool-program-compiler.md` §3.
"""
