# Open-weight models for agentic engineering

Last updated: 2026-12-05.

| Model | Role | Decision |
|---|---|---|
| Qwen3.8-Flash-Next UD-Q4 | Current owner-reported R9700/Strata reference | Keep as control; compare same tasks and reasoning, not just tok/s. |
| Qwen4-35B-A3B | Highest-priority challenger in this baseline; sparse, visual, local GGUF support | Test calibrated IQ4R-V4 with Radiance first for throughput. Keep UD-IQ4_XS as the Vulkan control. Official card references Terminal-Bench 4.1, FrontierCode-AA 2.0 and APEX-Agents v1.1; do not transfer served/full-precision benchmark scores to local quantized deployments. |
| Qwen3.8-27B UD-Q6_K_XL | Dense quality and stability comparison | Compare when accuracy or long-context regressions matter more than raw speed. |
| DeepSeek-V4.1-Flash-1017 | Capability comparator; hardware fit and mixed-offload performance are not established here | Compare quality only on common harness/version/budget; no low-bit local recommendation without matched evidence. |
| Inkling2-mini AD-IQ3_S | Owner-reported fast secondary option on 5060 Ti CUDA | Keep in the queue for 131k+ harness comparison; do not treat speed alone as replacing the main reader. |

Candidate order optimizes relevance, not a global leaderboard. Score actual task completion, tool/schema correctness, recovery after tool failure and context pressure, and wall time per successful task. Compare equal reasoning effort first; retain uncensored variants as a separate quality axis rather than assuming parity.

Sources: [Qwen4](https://huggingface.co/Qwen/Qwen4-35B-A3B), [Unsloth GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF), [DeepSeek](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017).
