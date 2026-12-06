# The bitter lesson for agent memory — analysis

The article is "The bitter lesson for agent memory" ([https://hatchery.build/blog/the-bitter-lesson-for-agent-memory](https://hatchery.build/blog/the-bitter-lesson-for-agent-memory)), published by Hatchery on December 2, 2026.

Its central finding is that giving agents the ability to search their own unmodified historical event logs using SQL and full-text search can outperform sophisticated, dedicated memory systems.

Moreover, the approach becomes more effective as the underlying model becomes more intelligent.

## 1. Benchmark results

DolphinBench — memory accuracy

600 tasks, same underlying model.

| Approach | Accuracy | Benchmark cost |
| --- | --- | --- |
| Raw logs + agentic search | 85.7% | $4.73 |
| Graphon | 84% | $11.84 |
| Mem0 | 70.7% | $96.21 |

The raw-log approach also performed strongly across other benchmarks:

| Benchmark | Accuracy |
| --- | --- |
| LongMemEval V1-S | 94.6% |
| LongMemEval V1-M | 92.2% |
| LongMemEval V2 | 79.8% |
| BEAM | Reported leader across 100K–10M token histories |

These are the authors' reported results, rather than an independently replicated comparison.

## 2. The architecture

The proposed architecture should look extremely familiar to anyone with a background in distributed systems: event sourcing with materialized views and indexes.

| Layer | Responsibility |
| --- | --- |
| Agent | Access memory |
| L0 — Hot cache | Frequently needed facts |
| L1 — Search indexes | FTS5 · SQL · Episode summaries |
| L2 — Immutable event log | Messages · Tool calls · Results · Feedback. Lossless source of truth |

Increasing capacity and decreasing access frequency at each layer.

The important principle is to defer lossy compression until the information is actually needed. You cannot reliably predict today which detail from an execution trajectory will be important three months from now.

## 3. Dreaming helps weaker models more

This is arguably the most interesting finding for local inference.

The authors tested whether offline reflection and wiki generation improved performance beyond searchable raw logs.

Additional reward from dreaming

Continual Learning Bench — database exploration.

| Model | Additional reward |
| --- | --- |
| Sonnet 5.5 | +0.227 |
| Haiku 5.5 | +0.134 |
| GPT-6 Luna | +0.118 |
| GPT-6.1 Sol | +0.039 |
| GPT-6.1 Terra | −0.004 |
| Opus 5.5 | −0.011 |

This reinforces your hypothesis that optimal harness complexity depends on the capabilities the model has yet to internalize.

For Qwen4-35B-A3B, I would not assume that dreaming is unnecessary. That's something we can now empirically determine.

## 4. The benchmark infrastructure is available

They have published the implementation, benchmark runners and evaluation trajectories.

- "GitHub — agent-memory-benchmarks" ([https://github.com/clavia-labs/agent-memory-benchmarks](https://github.com/clavia-labs/agent-memory-benchmarks))
- "Hugging Face — evaluation trajectories and results" ([https://huggingface.co/datasets/clavia-labs/agent-memory-benchmarks](https://huggingface.co/datasets/clavia-labs/agent-memory-benchmarks))
- "Tardigrade — agent harness" ([https://tardigrade.sh/](https://tardigrade.sh/))
- "Tardigrade — event log documentation" ([https://tardigrade.sh/docs/concepts/libraries](https://tardigrade.sh/docs/concepts/libraries))

The benchmark runners support OpenAI-compatible inference endpoints through configurable environment variables. That makes testing against your Radiance deployment plausible, although some official graders require external API access and would need adapting for fully local evaluation.

## 5. What I'd build on your machine

Rather than bringing Hindsight back online, I'd investigate a shared SQLite-based memory MCP server for OpenCode and DeepSeek Harness.

Initially, it would expose just four tools:

| Tool | Responsibility |
| --- | --- |
| "sessions_list" | Discover historical sessions |
| "sessions_search" | Full-text search across transcripts |
| "sessions_read" | Retrieve original events |
| "sessions_query" | Execute read-only analytical SQL |

No dedicated GPU, embedding model or continuous background inference required for this initial implementation.

Then benchmark progressively more sophisticated configurations:

| Configuration | Purpose |
| --- | --- |
| No memory | Control group |
| Raw logs + FTS5 | Minimal baseline |
| Logs + semantic search | Measure embedding value |
| Logs + dreaming | Measure consolidation value |
| Logs + hierarchical indexes | Measure retrieval efficiency |
| Logs + learned retrieval policy | Explore RL post-training |

Measure task success, inference tokens, latency and GPU-seconds per successful task.

## 6. Memory versus actual learning

Several people in the "HN discussion" ([https://news.ycombinator.com/item?id=50779419](https://news.ycombinator.com/item?id=50779419)) make an important distinction between retaining experience and improving future behaviour.

I think that distinction is fundamental to your self-improving harness project.

| Step | Stage | Description |
| --- | --- | --- |
| 1 | Experience | Immutable execution trajectories |
| 2 | Memory | Retrieve relevant historical evidence |
| 3 | Learning | Detect recurring failures and generalize |
| 4 | Adaptation | Modify harness, skills, tools or model weights |
| 5 | Verification | Measure improvement against held-out tasks |

↻ Feed outcomes back into experience

The immutable event log becomes the foundation not only for memory, but also for:

- Synthetic training data generation.
- Systemic failure detection.
- Automated harness optimization.
- Skill discovery and consolidation.
- RL credit assignment.
- Continual learning and distillation.

Store experience losslessly. Learn from it selectively. Verify adaptations empirically.

I'd prioritize cataloguing both Tardigrade and its benchmark repository in your research database. The principal remaining uncertainty is how well the reported results transfer from frontier proprietary models to smaller local models. The proposed three-tier architecture itself also hasn't yet been benchmarked in full by the authors.

## Companion note

[Source verification and benchmark scope](agent-memory-verification.md)
