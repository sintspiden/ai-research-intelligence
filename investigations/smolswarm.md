# SmolSwarm: training a small model to work in a team

In its December 17, 2026 UTC research report, Hugging Face compared four fine-tuned 9B math agents with sixteen agents using the base weights. On AoPS, the smaller trained team reached 76.0% mean individual correctness using about 75,600 output tokens. The larger base team reached 74.6% using about 360,000. That is roughly 4.8 times as many tokens for the base team in this comparison. The model card reports 4.7× in a separate team-size sweep. Team@4 averages the four agents’ individual answers, so an application that must return one answer still needs a selection rule. [Research report](https://huggingface.co/blog/smolswarm) · [Model card](https://huggingface.co/HuggingFaceSwarms/SmolSwarm-9B)

## Which interactions became training data?

Four agents with identical weights each worked in a separate sandbox and exchanged partial results through a shared board. Early sharing let peers check each other’s steps while continuing independent work. The generation stage needed no stronger teacher. The math experiments used the Legion rollout framework with a Pi harness. [Legion](https://github.com/huggingface/legion) · [Rollout, filtering, training and evaluation recipes](https://github.com/huggingface/smol-swarm)

From 4,703 training problems and 18,098 completed trajectories, the filter retained 4,119 trajectories spanning 1,953 problems. Selection required a correct focal answer, team success, clean execution and actual interaction. Exact matching accounted for 1,919 accepted traces and an LLM judge for 2,200. This success-only sample captures behavior rewarded by that particular setup. The Apache-2.0 dataset card also credits CC BY 4.0 AoPS-derived problems. [FineSwarms-Math](https://huggingface.co/datasets/HuggingFaceSwarms/FineSwarms-Math)

Of 102.4 million tokens, 52.6 million contributed to the loss. Only the focal agent’s assistant turns supplied supervision. The released Apache-2.0 BF16 checkpoint is Qwen3.5-9B after full supervised fine-tuning, step 387. Using TRL and FSDP2, the authors trained for three epochs at a maximum sequence length of 131,072 in about 13 hours on one B300. Thinking mode was disabled in training and evaluation. A separate preliminary GRPO run using team-average reward stalled after roughly 20 steps. [Checkpoint](https://huggingface.co/HuggingFaceSwarms/SmolSwarm-9B) · [Apache-2.0 recipe](https://github.com/huggingface/smol-swarm)

## What the math evaluations measured

| Evaluation asset | Scoring and results |
| --- | --- |
| [AoPS-400](https://huggingface.co/datasets/HuggingFaceSwarms/aops-math-bench) | Structured answers can fall back to an LLM judge. The model and dataset cards give base Team@4 as 67.7%. The report’s Solo-SFT comparison gives 69.8%. These belong to their respective comparisons. A token-matched trained serial run reached 65.0% versus 76.0% for trained teams. |
| [SmallMath-600](https://huggingface.co/datasets/HuggingFaceSwarms/SmallMath) | Exact integer grading. Base Team@4 reached 80.5% and trained Team@4 reached 85.2%. The token-matched trained serial result was 80.3%. |

The report’s solo-training control improved solo accuracy from 50.5% to 54.2%, while team accuracy fell from 69.8% to 60.6%. Swarm training reached 58% solo and 76% in teams. The solo dataset supplied about 25% more supervised tokens, so the comparison does not isolate training format at equal supervision. With sixteen agents the trained team exceeded 82% overall. The reported trained-over-base advantage on the hard subset was 7.8 percentage points with four agents and 11.2 with sixteen. [Research report](https://huggingface.co/blog/smolswarm)

The card derives critical-path times of 10.5 versus 25.8 minutes on AoPS and 7.7 versus 17.9 minutes on SmallMath for team versus serial execution. These estimates combine recorded tool durations with fixed simulated rates of 15,000 prefill and 50 decode tokens per second. Shared-GPU wall time, queueing and throughput require separate measurement. No independent end-to-end replication was identified. [Evaluation conditions](https://huggingface.co/HuggingFaceSwarms/SmolSwarm-9B)

## Coding integration and serving limits

Pi Swarm is a separate Apache-2.0 coding extension. An approved plan guides a coordinator, workers and a verifier. Worktrees isolate edits, while a board and mention-triggered wakeups carry handoffs. Verifier sign-off records a workflow decision. Formal correctness and security isolation require their own evidence. The extension specifies Node 22.19 or later and Pi 1.9 or later. Its authors document llama.cpp’s OpenAI-compatible serving interface. [Pi Swarm](https://github.com/huggingface/pi-swarm)

The official GGUF files are 5.68 GB for Q4_K_M, 9.53 GB for Q8_0 and 17.92 GB for the BF16 language model, with an optional projector. Several agent processes can share one server and one resident copy of the weights. Each active sequence still consumes cache and buffers, shares the server’s context budget, and competes for compute. A 32 GiB R9700 or 16 GiB NVIDIA card is a plausible bounded-context quantized serving candidate. An 8 GiB card has tight headroom. The release establishes neither full-training feasibility on these cards nor their four-agent context, speed or task accuracy. [Official GGUF files](https://huggingface.co/HuggingFaceSwarms/SmolSwarm-9B-GGUF)

## Engineering evaluation

A proposed engineering comparison would preserve each role’s evidence at handoff and score final task correctness and wall time on paired tasks at matched hardware and token budgets. A held-out specification and independent oracle could qualify a Lean proof, a bounded TLC result or a build receipt for trace selection. Negative controls would need to fail as expected. A passing tool result establishes only the obligation or test it actually checked. Engineering transfer and formal post-training remain open questions for this release.

Related catalogue entries cover [coordination](https://sintspiden.github.io/ai-research-intelligence/#lane-multi-agent-systems-coordination), [multi-agent evaluation](https://sintspiden.github.io/ai-research-intelligence/#lane-multi-agent-systems-evaluation), [harness tools](https://sintspiden.github.io/ai-research-intelligence/#lane-harness-09), [distillation](https://sintspiden.github.io/ai-research-intelligence/#lane-training-05), [post-training](https://sintspiden.github.io/ai-research-intelligence/#lane-training-08), [verifiable rewards](https://sintspiden.github.io/ai-research-intelligence/#lane-training-02), [theorem proving](https://sintspiden.github.io/ai-research-intelligence/#lane-formal-01) and [TLA+ model checking](https://sintspiden.github.io/ai-research-intelligence/#lane-formal-02).
