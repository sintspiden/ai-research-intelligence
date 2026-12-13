# PAN 2 and FastPAN2: what a simulated plan demonstrates

PAN 2 depicts actions from text or an initial image plus instructions at 704 × 1248, 24 frames per second, for up to 20 seconds. In the paper’s evaluation, judges credited 75.1% of individual steps but only 34.0% of whole plans. A plausible frame can conceal a missed prerequisite several steps earlier. These scores assess visual depictions. Physical execution and formal plan validity require separate evidence. [Original study](https://arxiv.org/abs/2611.38268)

## Where reasoning happens

In the default study pipeline, Kimi K3 turns the inputs and proposed actions into time-grounded descriptions. A Qwen3.5-9B text encoder conditions a separate 29B BF16 multimodal diffusion transformer, with a Wan2.2 VAE handling the visual latent representation. Changing the language model changes the pipeline being evaluated. The authors report Physics-IQ Verified scores of 37.48 in the default comparison and 49.38 with Opus 5.5 in a different configuration. [Technical report](https://arxiv.org/html/2611.38268v1) · [Project explanation](https://ifm.ai/blog/pan2/)

The authors report 84.5% on their six-dimensional physical-intelligence evaluation. For the multi-step evaluation they wrote 100 plans with 456 annotated steps across the plan set. Each plan appeared once with text and once with a starting image, giving 200 simulations per model. The authors varied the conceptual descriptions and separately held captions fixed while shortening or respacing denoising. Multi-step scores deteriorated earlier than single-action scores as perceptual compute fell. The intentionally feasible plans test faithful depiction; they supply no benchmark of rejecting invalid dependency graphs. [Evaluation and ablations](https://arxiv.org/html/2611.38268v1) · [Graph planning catalogue](https://sintspiden.github.io/ai-research-intelligence/#lane-graph-planning)

## Distillation changes both speed and behavior

FastPAN2 is a separately released 29B BF16 student. The comparison uses eight transformer forwards versus 100 for the teacher, with roughly 90% block sparsity in the VSA2 path. The card reports the following paired results. [Student checkpoint and methods](https://huggingface.co/IFM/FastPAN2)

| Evaluation | Teacher → student | Scope |
| --- | --- | --- |
| Physics-IQ Verified | 50.41 → 48.24 | 198 clips × four seeds. Paired difference −2.17, 95% interval −3.97 to −0.32. |
| RBench | 54.71 → 56.97 | 650 tasks × three seeds. Reported paired gain +2.25, interval +0.72 to +3.80. |
| In-house capability and step completion | 84.48 → 83.95 and 75.10 → 74.17 | Three seeds. Motion and first-frame continuity remain important when inspecting image-conditioned clips. |

FastVideo reports 141 bit-identical decoded clips across two implementations of the student. That tests implementation agreement. Teacher–student quality is addressed by the paired evaluations above. [Backend comparison](https://github.com/hao-ai-lab/FastVideo/pull/2124)

## Deployment evidence

The teacher’s 29 billion BF16 parameters alone imply roughly 54 GiB before auxiliaries and working buffers. The vLLM-Omni example gives about 100 GiB at 313 frames under its default BF16 configuration. Offload changes placement and transfer costs. The student release totals roughly 78.6 decimal GB on disk, including 59.9 GB in twelve transformer shards. File sizes do not measure peak device allocation. [Teacher example](https://docs.vllm.ai/projects/vllm-omni/en/stable/user_guide/examples/offline_inference/text_to_video/) · [Teacher recipe](https://recipes.vllm.ai/IFM/PAN2) · [Student recipe](https://recipes.vllm.ai/IFM/FastPAN2)

On eight B300 GPUs, FastVideo reports warm times including MP4 output of 2.78–2.82 seconds for 121 frames and 4.76–4.96 seconds for 241 frames at the stated resolution and frame rate. Two single-B300 jobs took 108 and 52 seconds with different warmup and cache states. The documented fast kernel targets CUDA sm_100a and sm_103a. Neither those timings nor a generic hardware matrix qualifies a 16 GiB consumer card, AMD graphics backend or consumer quantization. Use the student-specific sampler documentation. Independent reproduction and consumer wall times remain unverified. [FastVideo integration](https://github.com/hao-ai-lab/FastVideo/pull/2124) · [Backend support matrix](https://docs.vllm.ai/projects/vllm-omni/en/latest/models/supported_models/)

## Release record

- December 9, 2026: FastVideo merged the student backend. [Integration](https://github.com/hao-ai-lab/FastVideo/pull/2124)
- December 2: the student’s initial Hub revision is timestamped 09:29 UTC. This records a checkpoint revision, distinct from backend availability. [FastPAN2 revision](https://huggingface.co/IFM/FastPAN2/commit/b2f91665df6f28e4427f21fcf3a6d01a71a2e8ae)
- November 27: the first preprint described the pipeline, benchmarks and ablations. [Paper](https://arxiv.org/abs/2611.38268)
- November 10: IFM announced PAN 2. The project code and both checkpoint cards identify Apache-2.0; dependencies retain their own terms. [Announcement](https://ifm.ai/pan2/press-release/) · [Source](https://github.com/ifm-ai/PAN2) · [Teacher checkpoint](https://huggingface.co/IFM/PAN2)

[Open-weight video models](https://sintspiden.github.io/ai-research-intelligence/#lane-video-01) · [Image-to-video and text-to-video](https://sintspiden.github.io/ai-research-intelligence/#lane-video-02) · [Memory-efficient video generation](https://sintspiden.github.io/ai-research-intelligence/#lane-video-11)
