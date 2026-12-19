# Dual-RTN and Unbound: which edits survive quantization?

A small update to a weight can disappear when rounding sends it back to its original four-bit code. NoKeepAI studies a different question from training or cross-model transfer: can a collection of representable changes preserve an intended direction on the same checkpoint’s existing grid?

## Research record

| Release | Method and evidence | Limits |
| --- | --- | --- |
| December 16, 2026 · Nikshep Saravanan and nokeep labs · [Four-Bit Surgery: Unbinding a 550B Frontier MoE](https://huggingface.co/nokeepai/DeepSeek-V4.1-Flash-1214-Unbound/resolve/main/DeepSeek_V41_1214_Unbound_Research_Report.pdf) · [release DOI](https://doi.org/10.57967/hf/12482) | Joint projection onto a fixed-scale grid preserves low-rank directional changes that coordinate-wise rounding largely erases. On DeepSeek routed MXFP4 experts the authors report 99.48% directional survival versus 0.04% with ordinary rounding. | Survival measures the retained directional edit. It does not measure the percentage of weights changed, arbitrary delta reconstruction, or held-out task accuracy. The PDF itself says 550B in the title and 763B total with about 16B active in the body. The discrepancy remains unresolved. |

## Solver and overlay

The [MIT PyTorch solver](https://github.com/nokeepai/dual-rtn) iterates sign-damped multipliers to reconcile the directional constraints with discrete representable values. Its examples expose rank-k projection for MXFP4 and FP8 and a low-rank delta fold-in for FP8. They do not demonstrate a general MXFP4 LoRA merge or certify a globally optimal solution. The authors report FP8 attention survival of about 99.9% versus 48.9%, and shared-expert survival of 99.9% versus 51.6%. A synthetic tensor matching an expert’s shape can illustrate the rounding effect on CPU or GPU without loading a model. In-place output means the final codes occupy the packed format with unchanged scales. Intermediate unpacked buffers can still consume memory. Eliminating a separate inference adapter leaves end-to-end latency an empirical question.

The [DeepSeek release](https://nokeep.ai/labs/models/deepseek-v41-1214-unbound/) is a separate, checkpoint-specific artifact. The authors describe a first-stage behavioral projection and router changes, followed by training small late-layer additions over the quantized base using self-generated transcripts and a separate behavioral grader. They then fold the additions into the checkpoint. The second-stage trainer, prompt data and settings are proprietary. The public artifact supports rebuilding the released weights; it does not reproduce training or establish full-weight training, QLoRA or RLVR. [Author report](https://nokeep.ai/blog/deepseek-v41-1214-unbound)

The [model repository](https://huggingface.co/nokeepai/DeepSeek-V4.1-Flash-1214-Unbound) lists a 22.65 MB overlay, checksums and applier. The overlay is Apache-2.0 with NOTICE, the applier is MIT, and the upstream base has its own MIT terms. The authors’ roughly 2.5 minutes on one GPU measures patching a 510.3 GB stock checkpoint. Their serving setup used two B300s with 576 GB in total, 313.3 GB of GPU weights and 197 GB of offloaded Engram tables. The reported $552 is total research compute expenditure. None of these figures specifies a consumer training budget.

The [package metadata](https://github.com/nokeepai/dual-rtn/blob/main/pyproject.toml) identifies beta version 0.2.0 and declares Python 3.10 or later and PyTorch 2.3 or later. These are dependency floors; the metadata does not validate a GPU or backend.

## Outcome evidence

| Author comparison | Reported outcome | Interpretation |
| --- | --- | --- |
| Stock versus edited checkpoint | MMLU 82.3→83.7 (300 items), GPQA Diamond 87.9→88.4 (198), GSM8K 98→99 (100) | Authors describe the differences as within error. These samples do not establish a general capability gain. |
| [Matched author ablation](https://github.com/nokeepai/dual-rtn/blob/main/benchmarks/all_8_models_shootout.json): stage 1 only (1.90 MB) versus both stages (22.65 MB) | Bison/Jev lecturing fell from 26.7%/34.6% to 13.8%/22.9%. Delivery scores rose from 82.87/76.19 to 83.79/77.60. GPQA fell from 89.9% to 88.4%, versus 87.9% for stock. | The published JSON confirms the aggregate comparison and shows that the measures moved in different directions. It supplies no independent per-example replication. |
| Vendor unboundBench | Bison 83.79 and Jev 77.60. Bison classified 13.8% as lecturing versus 25.4–37.1% for five derivatives. | Grader-specific behavioral assessments on a vendor benchmark. Per-example receipts were not independently validated. Neither engineering outcomes nor coding parity were tested here. |
| [Separate Qwen4 adapter release](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound-LoRA) | The 110.17 MB q4lora adapter reconstructs Unbound 1.4 BF16 from Unbound 1.3 BF16 with CUDA-enabled PyTorch. The authors report hash verification across 250 modified tensors and 33 shards, and Tool-Eval-Bench 87.0→91.7 across three matched BF16 runs. | This requires the earlier edited checkpoint. It is neither stock-to-Unbound reconstruction nor evidence for Dual-RTN on FP4 or for accuracy in a quantized runtime. |

The [publisher’s model listing](https://huggingface.co/nokeepai) confirms the separate Qwen release. The [creator’s Glimmer, Mistral and new Qwen plans](https://www.reddit.com/r/LocalLLaMA/comments/1yonecj/muse_glimmer_15_30b_unbound_and_mistral_5_nano/) provide no evidence that those planned models ship with this training method.

## Benign specialization

A useful comparison would start with one adapter that improves tool-schema validity or formal specification quality. On the same checkpoint and format, compare retaining the adapter, a conventional merge followed by requantization, and a native-format fold-in. Use a held-out verifier and record collateral regressions, accuracy at occupied context, peak memory and latency. A synthetic CPU rounding comparison and a small compatible FP8 tensor are feasible starting points. Neither establishes a local trainer or whole-model fit.

The relationship to low-memory training concerns deployment after training: a small distributable update may still need a large base and substantial reconstruction memory. Packing rules and scale layouts limit portability. Compatibility with GGUF, Radiance, Basalt, Strata, R9700/ROCm and native CUDA on Turing remains unverified for this solver path. No small-to-large model transfer follows from editing one checkpoint’s grid. This review ran no model, solver or training experiment and established no independent replication.
