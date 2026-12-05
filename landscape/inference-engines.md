# Engine landscape

Last updated: 2026-12-05.

| Path | Why it matters | Evidence needed before promotion |
|---|---|---|
| Radiance 2.5.0 with calibrated IQ4R-V4 | First single-R9700 throughput trial | Validate occupied context, expert residency and coding quality against Flash-Next. See the [decision note](../investigations/qwen4-r9700.md). |
| [llama.cpp](https://github.com/ggml-org/llama.cpp), Vulkan then HIP | Upstream Vulkan sanity control on one R9700. Also a mature CUDA control for the 5060 Ti. | Same quant; 131k and 256k occupied context, Q8/Q8, MTP and mmproj memory; structured tool-call and vision parity. |
| [Strata Qwen4 upstream PR #7774](https://github.com/Niko1221/Strata/pull/7774) | Track upstream engine support; Strata is the Qwen3.8-Flash-Next reference. | Pin a released or clearly identified upstream revision and confirm RDNA 4 Linux path, parity, Q8 and single-stream results. A CUDA result is not AMD validation. |
| [hrx-loom reported by AMD](https://www.amd.com/en/blogs/2026/run-qwen4-35b-a3b-on-amd-ryzen-ai-max-agentic-and-pcs-radeon-gpus.html) | Large preliminary vendor decode number on the exact GPU model. | Long-context behavior, VRAM, MTP acceptance, visual/model quality and tool runtime behavior. |
| [SGLang](https://github.com/sgl-project/sglang) and [vLLM](https://github.com/vllm-project/vllm) | Model card documents serving routes; useful for concurrency and dedicated decision-model investigations. | Hardware-specific kernel and precision support, full residency, single vs batched throughput, actual project-specific build. |
| [ik_llama.cpp](https://github.com/ikawrakow/ik_llama.cpp), ninfer-all | CPU/quant, CUDA secondary and AMD acceleration watch lanes | Reproducible single-R9700 or 5060 Ti evidence. Dual-R9700 or another unrelated card is not comparable. |

Prefer one model per GPU to start. Heterogeneous layer, tensor, or expert splitting needs measured transfer topology and matched quality, not a claim based on VRAM arithmetic.
