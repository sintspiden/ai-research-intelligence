# Agent memory — source verification and benchmark scope

[Read the original analysis](agent-memory.md). The figures in its tables match Arjun Kumar’s December 2, 2026 article. This check covers the published record. Independent replication and transfer to Qwen4 remain open. [Hatchery’s article](https://hatchery.build/blog/the-bitter-lesson-for-agent-memory)

## What the comparisons measure

DolphinBench used 600 tasks, GPT-5.6 Luna at high effort and a GPT-5.6 Sol judge. The raw-log run reported zero ingest cost. Comparator provenance varies, including self-reported Graphon V1 and Supermemory figures. A common underlying model still leaves differences in ingest and cost accounting. [DolphinBench](https://github.com/mem0ai/dolphinbench)

On LongMemEval V2 small, AgentRunbook-C reached 81.2% using another raw-transcript search approach, ahead of the reported 79.8%. On BEAM, the authors report a lead at all four lengths. They tuned the prompt on 20 BEAM-100K items and used it at 100K, 500K and 1M. Interpret those comparisons with the tuning exposure in mind. [LongMemEval](https://arxiv.org/abs/2410.10813) · [LongMemEval V2](https://arxiv.org/abs/2605.12493) · [BEAM](https://arxiv.org/abs/2510.27246)

The dreaming figures are differences in mean reward over 40 database exploration episodes with a mid-run migration. Sol’s +0.039 lies within the reported spread. The small negative differences for Terra and Opus do not establish meaningful harm. The pattern applies to the tested model ladder. [Continual Learning Bench](https://github.com/pgasawa/continual-learning-bench)

## What was implemented

The article proposes zero-hop materialized views at L0, one-hop full-text indexes, pointers and episodes at L1, and a lossless event log at L2. The experiments cover searchable logs and sessions plus a wiki ablation. Performance of the full three-tier architecture remains unmeasured. In the evaluated stack, sessions_query addresses the global sessions/turns index. A single-session log query has a different scope. The four-tool interface in the original analysis is a proposed design. [Tardigrade libraries](https://tardigrade.sh/docs/concepts/libraries)

The repository documents configurable OpenAI-compatible Chat Completions through MODEL_BASE_URL and MODEL_PROTOCOL. Multiple official graders require OpenAI API access, and the V2 reader uses OpenRouter. Local generation alone would leave those evaluation dependencies. The release includes grades, predictions, trajectories and cost records. [Benchmark repository](https://github.com/clavia-labs/agent-memory-benchmarks) · [Published dataset](https://huggingface.co/datasets/clavia-labs/agent-memory-benchmarks)

Using logged experience to generate synthetic examples, update skills or train a retrieval policy is a proposed application. Each requires its own held-out outcome measure. The linked discussion supplies community interpretation. [Discussion](https://news.ycombinator.com/item?id=50779419)
