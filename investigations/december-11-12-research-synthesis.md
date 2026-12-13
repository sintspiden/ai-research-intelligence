# December 11–12 research guide: inference, post-training and verified software

The most broadly applicable proposal in this batch is an independent way to decide whether a change improved a real outcome. A faster first token can precede a slower or less accurate answer. A passing oracle can express the wrong requirement. An annotation can explain a program that fails. A frozen incumbent, replayable fixtures, independently scored effects and recorded resource costs make these differences visible.

## Four technical records

| Investigation | Decision it informs |
|---|---|
| [Inference topology, KV hierarchy and restart](inference-topology-kv-restart.md) | When a cache placement or restart strategy saves time to a correct result |
| [Efficient post-training and resource-aware recursive improvement](resource-aware-post-training.md) | Which costs belong to the learner, rollout policy, generator and evaluator |
| [Mechanically constrained software factories](mechanically-constrained-software-factories.md) | Which component authorizes an effect and what evidence can justify accepting it |
| [Executable reasoning and PyRUA-Coder](executable-reasoning.md) | What controlled annotation ablations show, what the released harness contains and what remains unverified |

## Heterogeneous inference

Ordinary session affinity and exact prefix reuse are inexpensive baselines. CoRE made distributed prefixes reachable, yet one measured trace became slower. BraidKV addresses whether transfers finish before a layer needs its data. DARIC takes a different risk by reusing approximate chunks. In an independent reasoning evaluation, eleven of twelve cells produced longer answers and lower accuracy. An optimizer therefore needs end-to-end quality and time per correct answer alongside cache hits and first-token latency. [Mechanisms and measured relationships](inference-topology-kv-restart.md#relationships-and-evidence)

Refit’s profiled search suggests a way to rank legal placements on a measured topology. DualCol’s 8.1% mean decode-step improvement used eight Blackwell GPUs within an NVLink domain. SwiftReboot’s fastest recovery depended on a live GPU owner. A full lease requires genuinely relinquishing the device and measuring recovery from that different state. Comparing cold, host-warm and interrupted cases at occupied 131K and 256K Q8 context would answer a different question from quoting a configured context ceiling. A Gen3 ×4 path tops out at 3.94 GB/s one way before overhead. Faster links change the transfer floor but cannot establish cross-engine KV compatibility. Whole-request routing and independent replicas provide useful comparisons for more frequent transfers. [Transfer floors and restart evidence](inference-topology-kv-restart.md#representative-transfer-floors)

## Resource-efficient improvement

One proposed cycle separates a reproducible failure, a change to an external skill or model weights, policy-bound rollouts, independent evaluation and a rollback decision. A harness-only control distinguishes accumulated tools and evidence from learning inside weights. Sequential adapter generations provide a baseline when concurrency is low. CoRoll’s savings require sparse changes across adjacent policy versions and enough overlapping rollout work. SC-dLLM’s release offers a real small inference artifact, while the original conversion trained all parameters. Neither establishes consumer-scale conversion or transfer to a larger model. [Post-training relationships](resource-aware-post-training.md#relationships-and-promotion-evidence)

DISCERN used a median 185 versus 1,320 labels in one archived comparison. Both paired predictions were still required. A frozen EvidenceQuest-style fixture can support cheaper judgments when scored agreement guarantees the same loss. Matching final words cannot certify identical actions or provenance. Fresh held-out families, an error budget across repeated decisions, critical checks and comparison to a frozen ancestor keep the meaning of a promotion decision stable. Useful measures include verifier calls saved, whole-cycle time, GPU-hours and outcomes on held-out tasks. [DISCERN](https://arxiv.org/abs/2609.17560) · [EvidenceQuest](https://arxiv.org/abs/2612.16826)

## Mechanically constrained software

A proposed action, an observed effect and an independently accepted result are distinct records. A protective decision may be unavailable, and a safe refusal can still leave a session stalled. ACP’s zero false-completion result under deterministic oracles needs its completion denominator. An always-reject system could achieve the same figure. A benign fixture should admit useful positive behavior and visibly reject invalid transitions. A receipt can identify the exact artifact without establishing that its contract captures the intended behavior. [Factory relationships](mechanically-constrained-software-factories.md#relationships-and-evidence)

The Elixir study’s 150 laws constrain selected translated production operations. Their applicability depends on source correspondence as well as proof checking. Kernel qualification likewise depends on precision, shapes and downstream output: across six workloads a 10.3× geometric mean became 2.24× against a matched BF16 baseline. A candidate verifier could be compared against an independent reference before adoption, with an external rollback path retained. A failure might implicate the fixture or oracle rather than the candidate implementation. [Lynx catalogue](lynx-elixir-lean.md) · [Beyond Speedups](https://arxiv.org/abs/2612.15895)

## Available artifacts and remaining priorities

| Asset | What is available | Boundary |
|---|---|---|
| SC-dLLM | [Code](https://github.com/xyangzhou/SC-dLLM), [1.5B and 7B exports](https://huggingface.co/xyangzhou/SC-dLLM) | 6.18 and 30.5 decimal GB of transformer shards. Runtime memory is additional. Derivative-weight terms were unverified. |
| EvidenceQuest and Lynx | [Benchmark harness](https://github.com/Polygl0t/EvidenceQuest), [pinned snapshot](https://huggingface.co/datasets/Polygl0t/EvidenceQuest/tree/c11b05d17b179e9253e289e6dfda588cfd165693), [Elixir proof tree](https://github.com/josevalim/lynx_stt) | Frozen fixtures, source terms and proof assumptions each require separate review. |
| BasinKV and DARIC | [BasinKV](https://github.com/zellige-ai/basinkv), [DARIC](https://github.com/Lenovo-ICI/DARIC) | Specific cache integrations. DARIC’s top-level reuse license was unverified. |
| PyRUA | [December Coder branch](https://github.com/DAGroup-PKU/PyRUA-Lean/tree/577f7b40665104b4ea669e8349b27636476bcd9b), [October 4B weights](https://huggingface.co/DAGroup-PKU/PyRUA-Lean-Coder-v0.1-4B) | December 13 correction: the 27B harness is public and documents hosted inference. The release excludes the weights and measured FP8 stack. |
| DISCERN, CoRoll, ACP and the cluster-serving prototypes | Primary studies in the linked investigations | Public dependencies or statistical primitives alone cannot reproduce the reported systems. |

The proposed work is ordered by what each comparison needs. First comes a versioned evidence record for fixture, candidate, incumbent, verifier, outcome and cost. Next are paired checks with meaningful positive cases and a held-out rejection rule. Ordinary affinity and restart baselines precede peer-cache decisions. Serial policy-bound evaluation precedes concurrent rollout optimization. A bounded simulator comparison could then distinguish prose, typed programs and annotations by their observed outcomes. Multi-device kernels and larger model conversions require separate artifact, correctness and capacity evidence. These are prospective comparisons; the research intake involved no experiments.
