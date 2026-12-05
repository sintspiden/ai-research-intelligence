# Local generative AI baseline

Last updated: 2026-12-05. Primary sources demonstrate supported workflows, not tested speed or fit on the owner’s workstation.

| Area | First practical comparison | Higher capability or emerging lane | Fit gate |
|---|---|---|---|
| Image and edit | [FLUX 3 Image Klein 5.6B](https://blog.comfy.org/p/flux-3-image-klein-in-comfyui-56b): distilled for iteration, base for fidelity/fine-tuning. [Qwen-Image-2.1](https://blog.comfy.org/p/qwen-image-21-in-comfyui-open-weight): multi-reference editing and genuine RGBA output. | [MiniMax H3 Image](https://blog.comfy.org/p/minimax-h3-image-is-now-available): high-resolution editing candidate. | 16 GiB target, identical source and masks; separate text encoders and activation spikes. Assess identity, change isolation, alpha edges and latency. No 4K no-offload guarantee. |
| Video | [LTX-2.5 distilled](https://blog.comfy.org/p/ltx-25-day-0-support-in-comfyui), short image-to-video with fixed seed. | LTX dev and [MiniMax H3](https://blog.comfy.org/sitemap/2026) for consistency/native audio; [Wan 3.0 integration](https://blog.comfy.org/p/wan-30-in-comfyui-native-30-second) is a capability comparator, not evidence of downloadable local weights. | Start with ~480p and a short clip as an experiment. Determine whether text encoder, transformer or decoding needs offload; no verified 5060 Ti runtime or quality equivalence. |
| Music and audio | [ACE-Step 1.5 2B Turbo/SFT](https://github.com/ace-step/ACE-Step-1.5) is the practical 16 GiB starting point. | [MiniMax Music 3](https://huggingface.co/MiniMaxAI/MiniMax-Music3) for section and vocal control; ACE-Step XL for fidelity. | [ACE-Step official compatibility](https://github.com/ace-step/ACE-Step-1.5/blob/main/docs/en/GPU_COMPATIBILITY.md) points to offload or quantization for XL at 16 GiB; measure full-song structure, peak memory, elapsed time, and verify licenses for intended use. |
| 3D | Owner-reported trellis.cpp 1536 High on RTX 5060 Ti, ~20 minutes/run. | [Native TRELLIS.2 and Pixal3D in ComfyUI](https://blog.comfy.org/p/trellis2-and-pixal3d-are-now-native): compare against incumbent mesh pipeline, not assume a speedup. | Fix views and export format; compare topology, identity, normal/texture artifacts, rig readiness and actual elapsed time. |

For each current claim, track variant, license link, source and snapshot revision, GPU/runtime, peak GiB, offload, output length or resolution, quality and reproducibility. Hosted Partner Nodes do not count as local execution.

### P2 video lead: full-BF16 weight streaming

The [NoiraDEVIL developer validation](https://github.com/NoiraDEVIL/NoiraDEVILNodes/blob/main/VALIDATION.md) describes a ~61.7 GiB H3 diffusion checkpoint running on a 16 GiB RTX 4070 Ti SUPER on a [Windows-pinned stack](https://github.com/NoiraDEVIL/NoiraDEVILNodes/blob/main/INSTALL.md), with host streaming and cached transformer forwards. This is not a no-offload or quality-parity result. Revisit once there is a Linux path and measured PCIe traffic; on a Gen3 x4 eGPU, per-forward host transfers could dominate. Compare against stock ComfyUI using matched scene, duration, resolution and audio.
