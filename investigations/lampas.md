# Lampas and wide-area pipeline inference

Pluralis Research reports a median 17.8 generated tokens per second for one DeepSeek V4 Pro request at a time across 11 RTX PRO 6000 GPUs in seven European countries. Erfan Miahi, Shamane Siriwardhana, Sandushan Ranaweera and Sameera Ramasinghe released the serving code, placement logic and GPU kernels in v0.1.0 on December 16 UTC (December 17 JST), tag commit `a2be470`. The code carries Apache-2.0 terms. Checkpoint licenses apply separately. [Release](https://github.com/PluralisResearch/lampas/releases/tag/v0.1.0) · [Repository](https://github.com/PluralisResearch/lampas) · [Author announcement](https://www.reddit.com/r/LocalLLaMA/comments/1ymnxkb/we_served_deepseek_v4_pro_16t_across_11_gpus_in_7/)

## What crosses the network

Each GPU holds consecutive model layers. A stage sends activations to the next host. The final stage runs the drafter and verifier and returns accepted token IDs to the first stage. Committing several tokens per pass spreads network latency across those tokens. This layer placement differs from tensor parallelism, which partitions computation within a layer. Each host retains its own memory address space.

For the Pro demonstration, a mirrored excerpt of the authors’ article gives about 7 ms per GPU, 12 ms per hop and 3.8 committed tokens per pass. The authors also describe chunked prefill, network-aware placement and activation compression. The timing figures describe components of the run. Checkpoint precision alone does not establish activation equivalence after transport. [Release-linked article](https://pluralis.ai/blog/decentralized-serving-of-1t-models/) · [Mirrored excerpt](https://vuink.com/post/cyhenyvf-d-dnv/blog/decentralized-serving-of-1t-models)

## Author-reported runs

| Model | Deployment | Median tokens/s per sequence | Historical run cost |
| --- | --- | --- | --- |
| DeepSeek V4 Pro, 1.6T | 11 RTX PRO 6000 GPUs in seven European countries, eight from Vast and three from Google Cloud G4 | 17.8 | About $545 for the roughly 16-hour pilot |
| MiMo-V2.6-Pro-RL, 1.02T | Eight cards in four countries | 26.6 | About $153 |
| DeepSeek V4 Flash | Three RTX PRO 6000 GPUs | 76.4 | $20.78 for a 72-minute reproduction run |

The rates describe serial requests. The costs cover the authors’ runs and cannot establish a current price per token. The Flash result concerns V4 Flash. For Pro, the authors report native checkpoint precision. The model card describes mixed FP4/FP8 weights and 49B active parameters. The exact checkpoint revision remains unverified. [Model card](https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro) · [Author report](https://www.reddit.com/r/LocalLLaMA/comments/1ymnxkb/we_served_deepseek_v4_pro_16t_across_11_gpus_in_7/)

The Pro reference lacks temperature-zero results. The release describes an inconclusive reproduction verdict with exit status 1 even after serving 419 prompts. Its temperature-one comparison still covers accepted drafts and generation rate. Independent replication, time to first token and time to a correct coding result at a filled long context, concurrent throughput, and recovery under volunteer churn remain unverified. The research preview used a single party’s rented ring. Each participating host can read its stage inputs and outputs, which limits the setup to nonsensitive inputs. [Release and reproduction limits](https://github.com/PluralisResearch/lampas/releases/tag/v0.1.0)

## Related research

[Petals (2023)](https://arxiv.org/abs/2312.08361) demonstrated geographically distributed BLOOM-176B and Llama 2 70B serving with fault-tolerant routing and load balancing. Differences in models, hardware and speculation preclude a matched speed comparison. Lampas belongs in the pipeline-parallelism lane, with token acceptance connecting it to [speculative decoding](https://sintspiden.github.io/ai-research-intelligence/#lane-runtimes-05).

[VRAMShare](vramshare.md) concerns local cross-vendor PCIe memory transport. Lampas places layers across networked hosts. Its reported GPU configuration provides no validation for mixed AMD/NVIDIA serving, R9700/ROCm, SM75, or a smaller Blackwell card with less memory per stage. [Heterogeneous inference](https://sintspiden.github.io/ai-research-intelligence/#lane-runtimes-12)
