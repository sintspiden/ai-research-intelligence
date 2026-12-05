# Hardware-specific inference frontier

Last updated: 2026-12-05. Baselines are intentionally not a single speed ranking.

| Tier / configuration | Evidence | What it establishes | What it does not establish |
|---|---|---|---|
| R9700, Qwen3.8-Flash-Next UD-Q4, Strata | Owner-reported ~50 tok/s decode, newer than an older ~27 tok/s observation | Live daily-driver reference | Matched Qwen4 comparison; occupied context and build not pinned |
| R9700, Qwen3.8-27B UD-Q6_K_XL, Vulkan, f16/f16 | Owner-reported 47–54 tok/s decode; 200,704 configured | High-fidelity dense alternative | Matched Qwen4 task quality or high-fill decode |
| Single R9700 eGPU, Radiance 2.5.0 IQ4R-V4, one sequence, int8 KV | [Tester report](https://www.reddit.com/r/LocalLLM/comments/1yd7nq2/qwen4_35b_compared_to_qwen38_27b_on_1xr9700_egpu/) gives 222 tok/s and 27.8 s to first token at nominal 256k input | First throughput trial against Flash-Next | Exact token count, 256k retrieval, expert residency and coding parity remain unverified |
| Single R9700, Qwen4 UD-IQ4_XS, llama.cpp b12969 Vulkan | Independent evaluator measurement 95.62 decode / 1,061.13 prefill tok/s with 239 prompt tokens, one slot | Strong short-context comparison target; thinking on | 256k Q8, MTP/vision configuration, or same-workload quality equivalence |
| Single R9700, Qwen4 Q4_K_M, hrx-loom 0.3.0, MTP 3 | AMD preliminary vendor measurement: 191 tok/s | A serious accelerator candidate | Occupied context, Q8, separate prefill/TTFT, tool reliability or same-quality replacement |
| Single R9700, Qwen4 UD-IQ4_XS, experimental Strata HIP | [Community](https://lcz.me/topic/3510): 81.0 single-stream / 143.2 aggregate across four | Short-prompt concurrency and separate ~188k single-request retrieval | Four occupied 256k slots, fully resident experts, functioning MTP, or task quality |
| RTX 5060 Ti, Qwen3.8-27B IQ3_S, llama.cpp CUDA | Owner-reported ~30 tok/s empty, ~18 full; 131–133k configured, K=q8_0/V=q5_1 | Useful long-context secondary baseline | Like-for-like Q8/Q8 or Qwen4 quality |
| Quadro RTX 4000, Ling3.0-Tiny | Owner-reported ~129 tok/s, 131k configured | Useful small auxiliary tier | Large-model replacement or value of an always-on service |

[WumboLabs benchmark and provenance](https://wumbolabs.dev/evaluations/qwen4-35b-a3b/) · [AMD measurement and footnote](https://www.amd.com/en/blogs/2026/run-qwen4-35b-a3b-on-amd-ryzen-ai-max-agentic-and-pcs-radeon-gpus.html) · [Qwen4 investigation](../investigations/qwen4-r9700.md)

Record configured and occupied context separately. At a minimum include throughput (prefill, single-stream decode, aggregate), latency, peak VRAM/RAM, weight residency, quality, errors, and whether reasoning was preserved. Unknowns stay unknown.
