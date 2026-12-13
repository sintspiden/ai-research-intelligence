# Inference topology, KV hierarchy, and restart

December 11–12, 2026 was the discovery window. The studies below separate three decisions that can look identical on a throughput chart: where computation runs, which cached bytes can reach it before they are needed, and what survives when an engine stops. Ordinary session affinity and pinned host staging are useful comparators because they require fewer changes and preserve the meaning of an exact token prefix.

## Placement and communication

**DualCol TP, December 10.** Conventional tensor parallelism splits the expert's gate and up projections by output column, then sums partial down-projection dot products across ranks. Expert parallelism instead routes tokens to complete experts. DualCol gathers the sharded intermediate activation and assigns each rank complete dot products for its own output columns. It can overlap input gathering with routing and combine selected experts locally. This fixes the routed accumulation order within the studied implementation. Sampler, quantization and other engine operations still affect outputs. [Paper and appendices](https://arxiv.org/html/2612.16928v1)

At hidden width 6,144, intermediate width 2,048, top eight and eight ranks, the authors calculate 12.4 kB received per token for FP4 DualCol, including 8.1 kB between projections, versus 13.8 kB for their conventional TP and EP layouts. MXFP8 raises DualCol to 21.7 kB. The opportunity depends on overlapping communication with compute. Eight Blackwell GPUs shared one NVLink switch domain with measured peer writes/reads of 699/662 GB/s. Isolated layer speedups peaked at 1.4× versus EP and 2× versus conventional TP. On sixteen approximately 110K-token HY4 prompts with four-token speculative decoding and mean acceptance length around 3.2, the full serving evaluation reduced mean decode-step time by 8.1%, with a maximum of 10.1%. The isolated weights routed nearly uniformly. PCIe, skewed routing, narrower batches, different wire precision and occupied 256K quality remain separate questions. The integrated branch and study prompt bundle were unverified. [DualCol evaluation](https://arxiv.org/html/2612.16928v1)

**Refit, December 10.** Refit profiles serving instances and replays arrivals to select hardware, links and deployment jointly. Same-vendor collectives operate inside an instance. Cross-vendor communication moves KV between prefill and decode pools over TCP or RoCE. Across twelve model/workload/cluster settings its authors estimate 45% higher mean SLO-qualified lifetime tokens per dollar versus optimized deployment on unchanged clusters, 12% versus chips-only investment and 34% versus links-only. The cost model assumes three years and electricity at $0.15/kWh. Median prediction errors across 847 profiled configurations were 5.1% for throughput, 4.4% for time per output token and 8.0% for first-token latency. These results support screening candidate placements under explicit assumptions. They leave live migration and mixed-vendor tensor parallelism untested. The public transport components have separate releases. A Refit-specific replay and patch bundle was unverified. [Refit](https://arxiv.org/html/2612.15982v1) · [UCCL](https://github.com/uccl-project/uccl) · [OpenTela](https://github.com/eth-easl/OpenTela)

## Exact residency and approximate reuse

**BraidKV, December 10.** A block in slower memory can still arrive before a layer needs it. BraidKV predicts that deadline from the request's tool call and divides blocks among HBM, DRAM and SSD so transfers can proceed concurrently. Its eviction policy estimates additional stall under contention. Across two agentic workloads and three models the authors report up to 90.7% less GPU stall and 1.1–5.9× improvement in mean first-token latency. The NVLink H20 evidence leaves PCIe host-staged performance open. Public trace-replay and transfer foundations do not establish availability of the modified system. [BraidKV](https://arxiv.org/html/2612.16196v1) · [TraceLab release](https://github.com/uw-syfi/TraceLab/releases/tag/v0.0.2) · [Mooncake release](https://github.com/kvcache-ai/Mooncake/releases/tag/v0.3.14)

**CoRE and APP, December 10.** CoRE makes exact prefix blocks on different peers reachable as one logical prefix, reducing redundant copies. APP separately ranks suffixes for eviction using return gaps and context compaction. After compaction only tokens before the first divergence retain exact prefix identity. On four Ascend 910Bs with a 120 GB host pool and a 204,800-token configured limit, CoRE reduced mean first-token time from 24.73 to 15.31 s on the Codex trace and increased it from 0.423 to 0.464 s on SWE-agent. Ordinary session affinity alone reduced the mean by 14.6–41.2% across the tested workloads. APP alone reduced SWE-rebench from 4.21 to 2.76 s. Combining CoRE and APP slightly trailed CoRE on all four host-tier cells. Directory overhead, reachability and pressure determine whether reclaiming a copy helps. The modified serving artifact was unverified. [CoRE and APP](https://arxiv.org/html/2612.16206v1)

**DARIC, November 6, and independent comparison, November 30.** DARIC encodes chunks separately, adjusts rotary keys at new positions and recomputes selected boundary tokens. Rotation leaves missing cross-chunk attention unresolved. On four H20s and the first 500 SWE-bench test tasks, full prefill and DARIC achieved 68.60% and 68.40% task success, respectively, while mean first-token time fell from 2,923 to 1,417 ms. The authors released CUDA and vLLM code. A top-level reuse license was unverified, and the documented connector version differs from the paper environment. [DARIC](https://arxiv.org/html/2611.09109v1) · [Author repository](https://github.com/Lenovo-ICI/DARIC)

Xie and colleagues independently reimplemented the selector on four reasoning models and three QA benchmarks. Compared with fresh prefill, answers grew longer and accuracy fell in eleven of twelve cells at both the 32-token average repair budget and the 20% recomputation setting. This measures a different workload from the SWE-bench trial. First-token savings can coexist with more work per correct answer. [Independent comparison, appendices A and D](https://arxiv.org/html/2611.41720v1)

BasinKV addresses another boundary: a bounded sparse-attention working set backed by host or storage, with a separate prefix-cache option. Its author-reported H100 comparison at 16 × 64K reduced first-token time from 20.00 to 15.57 s and wall time from 40.51 to 37.19 s. Passkey retrieval measures a narrower outcome than code completion or exact long-context reasoning. [BasinKV implementation and report](https://github.com/zellige-ai/basinkv)

## Restart and custody

**SwiftReboot, December 10.** A live owner keeps device resources while an engine client exits. Restart fences the previous client, checks model and materialization identity, layout, capacity and dependencies, then reattaches compatible objects and rebuilds others. In five-run H100 TP8 means, same-layout post-fault first-token time for Qwen at 256K was 22.3 s versus Dynamo's 49.8 s. For DeepSeek at 1M it was 48.1 versus 128.4 s. Dynamo was faster for unchanged restart, and a full layout change approached cold start. Fixed-prompt output hashes check a limited case. Public Anchor and Dynamo artifacts are baseline systems. Availability of the SwiftReboot patches was unverified. [SwiftReboot](https://arxiv.org/html/2612.16000v1) · [Anchor](https://github.com/thustorage/Anchor) · [Dynamo](https://github.com/ai-dynamo/dynamo)

A full device lease relinquishes the very GPU owner that makes this warm path possible. A VRAM-only lease may permit host file cache or explicitly exported KV. A whole-machine lease can also reclaim host RAM, leaving durable request state and permitted disk artifacts. Export and import each incur transfer and staging costs. Exact restoration depends on matching tokens, positions, model and adapter revision, attention semantics, KV encoding and layout, and authorized session and generation. Durable session history allows recomputation when these conditions fail. Drain-to-free, resume-to-health and first correct response measure different intervals.

## Representative transfer floors

The table assumes one direction, one hop, 128/130 encoding and continuous line-rate transfer. A GiB contains 2³⁰ bytes. No operating configuration or achieved application bandwidth is assumed. [PCI-SIG bandwidth reference](https://pcisig.com/sites/default/files/files/PCI-SIG-Seamless_Transition_to_PCIe_5.0_in_System_Implementations_FINAL.pdf)

| Link class | Encoding ceiling, GB/s | Approximate floor for 1 GiB | Approximate floor for 4 GiB |
|---|---:|---:|---:|
| PCIe Gen3 ×1 | 0.985 | 1.09 s | 4.36 s |
| PCIe Gen3 ×4 | 3.94 | 273 ms | 1.09 s |
| PCIe Gen4 ×4 | 7.88 | 136 ms | 0.545 s |
| PCIe Gen5 ×8 | 31.51 | 34 ms | 0.136 s |
| PCIe Gen5 ×16 | 63.02 | 17 ms | 0.068 s |

Dual-channel DDR5-3600 has a nominal aggregate ceiling of 57.6 GB/s. Advertised local memory bandwidth is 640 GB/s for the R9700, 448 GB/s for the 5060 Ti and up to 614 GB/s inside the 40-core M5 Max configuration. Ordinary 10 GbE has a 1.25 GB/s line ceiling across hosts. A peer reached through RAM pays the slow leg and potentially both copies. Two ×8 links do not double peer end-to-end speed. A peer tier helps when its effective queue, transfer and conversion time after overlap beats pinned RAM, or when RAM pressure would otherwise force SSD access or fresh prefill. Independent replicas and coarse request routing avoid frequent cross-device transfers. [AMD](https://www.amd.com/en/products/graphics/workstations/radeon-ai-pro/ai-9000-series/amd-radeon-ai-pro-r9700.html) · [NVIDIA](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5060-family/) · [Apple](https://support.apple.com/en-us/126319)

## Relationships and evidence

| Source | Relationship | Target | Evidence |
|---|---|---|---|
| Refit | Could evaluate | DualCol placement | Proposed combination after link and kernel qualification |
| Refit | Informs | Heterogeneous placement | Measured profiles and simulated search at datacenter scale |
| CoRE and APP | Could complement | BraidKV | Proposed combination of exact reachability, eviction and deadlines |
| BraidKV | Complements | Sparse working-set tiering | Different cache operations with independent costs |
| CoRE | Applies to | Compacted session history | Exact prefix ends at first divergence |
| Fast to Start, Slow to Finish | Independently qualifies | DARIC | Measured QA comparison across twelve model/task cells |
| DARIC | Contrasts with | CoRE | Approximate repositioning versus exact prefix identity |
| SwiftReboot | Constrains | Full device leasing | Warm recovery requires a surviving device owner |

A placement comparison is interpretable at matched output quality, occupied context and concurrency. A configured 256K limit alone supplies no evidence for a filled 256K Q8 cache. Relevant comparisons separate occupied 131K and 256K Q8 inputs, one versus two or four concurrent requests, speculative acceptance, prefill and decode, peak bytes in each tier, median and tail time to a correct result. A 512K claim requires its own observed workload. Stable single-device serving, ordinary affinity and pinned host staging provide baselines for a coarse split or peer tier. A proposed planner could rank legal configurations on held-out demand, with resource ownership and promotion checked independently. None of the studies establishes that combined system on consumer hardware.
