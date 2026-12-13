# Executable reasoning representations: PyRUA-Coder 1.0

What does a generated program tell us that a model’s explanation cannot? In PyRUA-Coder, a short cell can query state, express an ordering and leave an observable result for the next turn. Its comments can preserve context that the executable statements omit. Whether the task succeeded still depends on an independently observed outcome. The December study supplies evidence for the value of the comments under a controlled training comparison and much narrower evidence about latency.

## Four studies and their artifacts

| First submission (UTC) | Study | Contribution |
|---|---|---|
| December 10, 2026 | [PyRUA-Coder 1.0](https://arxiv.org/abs/2612.17172) | Si, Lv, Huang and colleagues trained a 27B policy in simulation and evaluated transfer to unseen suites. December 11 is the Hugging Face curation date. |
| November 5, 2026 | [Learning the Task or Learning the Verifier?](https://arxiv.org/abs/2611.08318) | A related author-group study separates gains under exposed benchmark criteria from instruction-faithful evaluation and transfer. |
| November 4, 2026 | [PyRUA-REAL](https://arxiv.org/abs/2611.06768) | Accumulates and refines reusable programmatic skills outside model weights. This gives a comparison for claims about what a policy internalized. |
| October 1, 2026 (v2 October 13) | [Fewer Tokens, Better Action](https://arxiv.org/abs/2610.01939) | Earlier PyRUA-Lean harness study. The public v0.1 4B model belongs to this predecessor. |

**Release correction, December 13.** The earlier inventory described the Coder branch and project page as forthcoming. Both are now public. The Apache-2.0 Coder branch contains a harness, evaluation materials and serving integrations. It documents a hosted model API and explicitly excludes the 27B weights, training code and data, physical station and FP8 stack used for the one-second result. Its December 13 revision adds documentation for AMD Instinct serving. This establishes neither a downloadable 27B model nor a measured consumer Radeon configuration. API availability and latency were not tested here. [Pinned Coder release](https://github.com/DAGroup-PKU/PyRUA-Lean/tree/577f7b40665104b4ea669e8349b27636476bcd9b) · [Project page](https://dagroup-pku.github.io/PyRUA-Lean/coder/)

The October harness and Apache-2.0 4B checkpoint are independently identifiable artifacts. The roughly 9.34 decimal GB file inventory includes a roughly 9.08 GB model shard. The full files already exceed 8 GiB before runtime allocations. Simulator dependencies, context lengths and perception components determine practical fit on larger devices. [Predecessor repository](https://github.com/DAGroup-PKU/PyRUA-Lean/tree/793606715c5c95c16f10a071f3b4e9b718df1461) · [Pinned 4B checkpoint](https://huggingface.co/DAGroup-PKU/PyRUA-Lean-Coder-v0.1-4B/tree/0f8014190d645392e9da2859f087e7b200849935)

## What was trained and what was scored

The policy emits short Python cells against a common twelve-function interface. Persistent interpreter state and returned observations carry information between turns. Environment metadata, segmentation, metric depth and calibration contribute to the result. Across five suites, 20.4% of cells took no simulator action, 49.3% took one and 30.3% took several. A cell therefore has no fixed equivalence to a tool call or a completed task. Residual Contextual Reasoning is the authors’ term for the line annotations. They explain the policy’s choices but supply no independent witness for them. [Architecture and evaluation](https://arxiv.org/html/2612.17172v1)

With the vision encoder frozen, supervised fine-tuning used 2,048 successful teacher trajectories split evenly between LIBERO and RoboDojo. Subsequent GRPO used 40 LIBERO tasks and 21 of 54 RoboDojo tasks. A positive training reward required both an explicit success report and a true hidden predicate at termination. Simulation evaluation instead counted benchmark success at any in-budget step. The authors report training reward rising from 0.53 to 0.75 over 390 optimizer steps, about 12,000 H100-equivalent GPU-hours, and mean success-claim precision rising from 66.2% to 74.0% after RL. [Training and scoring definitions](https://arxiv.org/html/2612.17172v1)

| Evaluated suite | Tasks / episodes | Author-reported outcome |
|---|---:|---|
| LIBERO | 40 / 200 | Full policy 88.5% |
| LIBERO-PRO | 160 / 800 | Full policy 80.6% |
| RoboDojo | 54 / 270 | Full policy 31.5 percentage points above PEAR |
| RoboTwin 2.0, unseen | 50 / 245 | Base 23.3%, SFT 48.6%, RL 57.1%. Five of 250 seeds failed the expert feasibility screen before comparison. |
| RoboLab-120, unseen | 120 / 240 | Base 20.0%, SFT 52.5%, RL 61.2% |

The most informative representation comparison holds the SFT data fixed. Including annotations raised RoboTwin success from 42.0% to 48.6% and RoboLab success from 40.4% to 52.5%. On jointly solved unseen episodes this approach used 10–25% fewer calls yet 13–66% more episode tokens than code alone. The headline 18–45× token reduction uses a different comparator, PEAR with extended reasoning, and changes several factors together. The 3.8× RoboTwin comparison with Dream-1 also uses different seed counts per task. These studies do not isolate a universal advantage for executable representations. [Controlled ablation and comparison settings](https://arxiv.org/html/2612.17172v1)

## Turn latency and task completion

The 0.91 s result measures one model turn on LIBERO using a **48 GB RTX 4090**, an FP8 backbone, BF16 KV and adapted speculative decoding. The study reports 154 generated tokens per turn versus 2,850 for PEAR under its own configuration. The 0.15 s result used two B300s and a different serving stack. Physical trials succeeded in 7/10 stacking and 8/10 search attempts. Successful trials averaged 99.6 and 108.8 s respectively, with final state assessed from video by the authors. Reported failures include interruption and a false success claim. Independent matched replication remains unverified. [Inference and physical evaluation](https://arxiv.org/html/2612.17172v1)

For 27 billion nominal parameters, raw weights require about 50.3 GiB at BF16, 25.1 GiB at FP8 or 12.6 GiB at four bits. Scales, vision, draft weights, KV, scratch and perception increase residency. The 16 GiB and 32 GiB classes therefore cannot inherit a complete-system fit or latency claim from those floors. PCIe Gen3 ×4 has an encoding ceiling of about 3.94 decimal GB/s per direction. Host staging incurs transfer time and independent cards retain separate memory. [Topology and transfer floors](inference-topology-kv-restart.md#representative-transfer-floors)

## Relationships and evidence

| Source | Relationship | Target | Evidence |
|---|---|---|---|
| PyRUA-Coder 1.0 | Potentially composes with | Agent Contract Protocol | Proposed. A bounded program can produce an observable receipt. Its annotations cannot independently validate the receipt. |
| PyRUA-Coder 1.0 | Potentially composes with | Machine-readable ontologies | Proposed. Typed vocabulary and constraints can narrow candidate programs. Transfer requires outcome evidence on benign fixtures. |

In a benign inventory simulator, an explanation, a typed proposed reservation, a recorded transition and an independently checked stock balance are four different artifacts. A fair representation comparison would hold checkpoint, feedback opportunities, task families and action budgets fixed across prose plus tools, typed programs and annotated typed programs. Relevant outcomes include false completions, retries, time per correct result and memory. No such software-engineering transfer experiment was run. PAN 2’s action-conditioned forecasts offer hypotheses about future observations, while an independent state check can validate the actual fixture outcome. [Ontology catalogue](machine-readable-ontologies.md) · [PAN 2](pan2.md) · [Combined research guide](december-11-12-research-synthesis.md)
