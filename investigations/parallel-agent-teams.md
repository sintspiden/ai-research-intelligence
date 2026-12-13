# Parallel agent teams under a shared time limit

Ten teams of ten Qwen3.8-27B agents outscored 100 independent agents on 9 of the 11 tasks in the authors’ public comparison. Each agent had 12 hours. That result supports sharing intermediate findings on some tasks where a grader can identify a strong candidate. Token use and the cost of selecting a winner matter when applying it elsewhere. [Release overview](https://github.com/modal-projects/parallel-agent-teams-scaling/blob/30a2de7f3a0219d1ba40d06c49210be3488792fe/README.md)

## What changed between conditions?

Independent agents explored separately. In the team condition each member retained its own workspace and could exchange notes through a flat forum visible to its teammates. Different teams remained independent. A task-specific evaluator scored candidate outputs, allowing the comparison to use the best available result. The published overview also describes a manager variant. The headline result concerns groups of ten in this comparison; the preferred group size varies with the task. [Original study](https://arxiv.org/abs/2611.09798)

| At 100 agents | Teams | Independent agents | How to read it |
| --- | --- | --- | --- |
| Average normalized score, released 11-task comparison | 1.58× | 1.19× | Both use the best of ten independent agents as baseline. These are score ratios. |
| Carleson formalization | 54.8 | 19.0 | Progress on a 100-point Lean metric. The team still had work left to complete the formalization. |
| Active learning | 0.550 | 0.560 | The independent pool had a slight advantage on this reward. |

The task rows come from Table 4. Appendix J reports team members consuming 1.0–2.2 times the tokens of independent agents, depending on the task. Equal headcount and time therefore leave inference spend open. A useful comparison for another workload would include the cost and reliability of scoring all candidates, especially when selecting the winner requires expert review. [Paper and appendices](https://arxiv.org/html/2611.09798v1)

## What the release establishes

The paper describes a Codex harness. The narrower public implementation documents Claude Code with compatible endpoints for some models and Codex CLI for GPT. It supports teams and resumption on Modal; the documented local Docker scope is one agent for one turn. Team results on consumer hardware and end-to-end independent replication remain unverified. Apache-2.0 covers the released code. Third-party benchmark rights are separate, and trace contents were not independently verified. [Release overview](https://github.com/modal-projects/parallel-agent-teams-scaling/blob/30a2de7f3a0219d1ba40d06c49210be3488792fe/README.md)

[Multi-agent evaluation](https://sintspiden.github.io/ai-research-intelligence/#lane-multi-agent-systems-evaluation) · [Autoresearch](https://sintspiden.github.io/ai-research-intelligence/#lane-autoresearch) · [Autoformalization](https://sintspiden.github.io/ai-research-intelligence/#lane-formal-04)
