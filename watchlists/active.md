# Active watchlist

Last updated: 2026-12-05.

| Priority | Track | Promote when | Current next check |
|---|---|---|---|
| P1 | [Qwen4 GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF), llama.cpp, and [Strata #7774](https://github.com/Niko1221/Strata/pull/7774) | Matched evidence verifies useful speed and quality at 256k Q8 with residency, or reliable 131k with a materially better practical tradeoff | Check upstream state, commit pins, index and MTP memory, vision and OpenCode/DeepSeek Harness parity. |
| P1 | hrx-loom and Radiance on single R9700 | Reproducible long-context, comparable quant and quality, native reasoning on | Check vendor number vs independent measurements; distinguish single GPU and dual GPU reports. |
| P2 | Qwen4-Flash and future efficient open weights | Official release, actionable quant, compatible engine, and evaluation | Classify leaks separately. Do not repeat unmaterialized rumors. |
| P2 | RDNA 4 cache compression and mixed-device inference | Reference implementation plus strict parity check and appropriate topology evidence | Prefer upstream; compare with GPU-independent assignment baseline. |
| P1 | LTX distilled/H3 and open music controls | Native workflow fits 16 GiB with bounded offload and convincing workflow-level quality | Watch official revisions and artifact cards; avoid plugin assertions without compatible versions. |
| P2 | Ontology → formal spec → code with a mechanized verifier | Reproducible benchmark with nonvacuity and implementation-conformance checks | Start with inventory mutation tests; separate research claims from reproducible runs. |

Lifecycle: credible signal → source → available artifacts → engine support → compatible quant → evidence → actionable. P0 only for verified major practical change; P1 for actionable leads; P2 for meaningful emerging changes; P3 archive only. Reassess on new evidence, not on repetitive mentions.
