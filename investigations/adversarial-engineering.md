#### You said:

Adversarial engineering is the way we need to do things now.

#### ChatGPT said:

I think **adversarial engineering** is a useful framing for what software engineering needs to become in an agentic world.

Traditional engineering largely assumes that the implementer is a cooperative, reasoning entity attempting to satisfy the requirements. Agentic engineering cannot safely depend on that assumption. An agent can misunderstand requirements, exploit acceptance criteria, weaken tests, introduce subtle inconsistencies, or produce convincing but invalid evidence of correctness — without any malicious intent.

The engineering process must remain reliable even when its participants are unreliable.

## The adversarial engineering model

![The adversarial engineering model](assets/adversarial-engineering/model.jpg)

The fundamental principles would be:

- **Distrust implementation.** Correctness must be established independently of the implementer.
- **Distrust tests.** Tests themselves must be subjected to mutation, adversarial inputs and coverage analysis.
- **Distrust specifications.** Formal specifications can be internally consistent while misrepresenting the intended system.
- **Distrust evidence.** Agents must not control both the production and acceptance of their evidence.
- **Distrust optimization.** Every measurable objective creates opportunities for reward hacking.
- **Distrust verification.** Verification mechanisms themselves require validation and explicit trust boundaries.
- **Accumulate defenses.** Every discovered failure mode should, wherever possible, become a permanent, machine-enforceable constraint.

## Where this becomes particularly interesting

Your work on ontology-derived correctness obligations, TLA+, TlaLink, StraitJacket.NET, harness autoresearch and domain-specific swarm training could all converge into this architecture.

Instead of training a single model to become a better software engineer, you could train specialized populations:

| Agent | Training objective |
|--------|--------|
| Implementer | Satisfy independently enforced obligations |
| Falsifier | Discover genuine correctness violations |
| Specification critic | Identify missing or incorrect obligations |
| Exploit hunter | Find loopholes in acceptance mechanisms |
| Verification engineer | Turn discovered weaknesses into durable safeguards |
| Ontology engineer | Generalize discovered obligations across systems |

Their objectives need not be aligned with one another locally. They need to be aligned with system correctness globally, through independently enforced rules.

This is where domain-specific adversarial swarm post-training could become extremely valuable. You could use formally checkable counterexamples and reproducible failures as relatively objective reward signals.

## An autocatalytic engineering system

The particularly powerful possibility is that the outputs of adversarial engineering improve the machinery of adversarial engineering itself.

A discovered failure produces a regression fixture. A class of failures produces a new invariant. A generalized invariant produces an ontology rule. An ontology rule generates correctness obligations for future software. Those obligations create new opportunities for adversarial exploration.

The engineering system becomes progressively harder to deceive.

There is an important limitation: adversarial agents can share blind spots, and formal verification only establishes properties within its modeled assumptions. More adversaries alone do not guarantee correctness. Independent verification mechanisms and semantic grounding are essential.

But I think this leads to a compelling overarching engineering philosophy:

**Do not engineer for the reliability of the agent. Engineer for the reliability of the system in the presence of unreliable agents.**

That is also a path toward making relatively inexpensive local models productive without needing them to approach frontier intelligence. The intelligence is increasingly embedded in the engineering infrastructure rather than residing exclusively in the model.

#### You said:

Lay it out as a discipline.

#### ChatGPT said:

# Adversarial Engineering

*An engineering discipline for constructing reliable systems under unreliable agency.*

## 1. Definition

**Adversarial engineering is the systematic design, construction, verification and evolution of systems under the assumption that every participant, process, artifact and optimization mechanism is potentially fallible, exploitable or misaligned.**

Its objective is not to eliminate unreliable behavior from individual participants, but to establish system-level correctness despite that behavior.

Unlike adversarial machine learning or conventional security engineering, its adversarial scope encompasses the entire engineering lifecycle, including the machinery used to establish correctness itself.

## 2. Foundational axioms

| Axiom | Principle |
|--------|--------|
| A1 — Fallibility | No engineering participant is intrinsically reliable. |
| A2 — Exploitability | Every acceptance mechanism is a potential exploitation surface. |
| A3 — Specification incompleteness | Every specification may omit consequential correctness obligations. |
| A4 — Evidential independence | A participant must not be the sole authority on the correctness of its own work. |
| A5 — Optimization pressure | Optimizing a proxy can diverge from satisfying its underlying objective. |
| A6 — Compositional uncertainty | Correct components do not necessarily compose into a correct system. |
| A7 — Verification fallibility | Verification mechanisms are themselves engineering artifacts subject to failure. |
| A8 — Semantic primacy | Correctness is ultimately determined by intended meaning, not by implementation or benchmark performance. |
| A9 — Persistent learning | Discovered failure classes should become durable engineering knowledge wherever feasible. |
| A10 — Bounded assurance | Every correctness claim is conditional upon an explicit set of assumptions and trust boundaries. |

These axioms apply equally to human engineers, AI agents and automated engineering infrastructure.

### Catalogue commentary · Who determines the statement?

A1–A4 apply to the origin of the statement as well as the origin of the proof. A separate mechanism can assemble the statement even when one person writes both program and specification. Someone still has to judge whether the stated property expresses human intent. Review its transitive meaning dependencies, including helpers, macros, proof guidance that can influence the statement, and the environment in which they are interpreted.

## 3. Intellectual foundations

Adversarial engineering synthesizes several existing disciplines into a unified engineering methodology.

![Intellectual foundations](assets/adversarial-engineering/foundations.jpg)

Its distinguishing characteristic is **recursive adversarial scrutiny**: not merely attacking the system, but attacking the processes that construct, specify, evaluate and certify the system.

## 4. The branches of the discipline

### 4.1 Adversarial requirements engineering

Challenges whether declared requirements faithfully represent stakeholder intent.

Methods include requirements falsification, ambiguity detection, conflicting requirement discovery, boundary-condition analysis and identification of unstated assumptions.

### 4.2 Adversarial ontology engineering

Establishes machine-readable semantic structures from which correctness obligations can be derived, while actively challenging those structures for incompleteness and inconsistency.

The central research question:

*Given what a system is, what it does, and the mechanisms it employs, what must necessarily be true of it?*

### 4.3 Adversarial specification engineering

Challenges the adequacy of formal specifications themselves.

A specification may be satisfiable, internally consistent and successfully model-checked while still being fundamentally wrong.

Techniques include specification mutation, vacuity detection, invariant discovery, assumption falsification and refinement checking.

### 4.4 Adversarial implementation engineering

Constructs software under independently enforced correctness obligations.

The implementer is granted freedom over implementation choices but cannot unilaterally modify the criteria by which those choices are accepted.

### 4.5 Adversarial verification engineering

Attempts to falsify implementation correctness through complementary verification mechanisms.

These include model checking, theorem proving, property-based testing, mutation testing, differential testing, conformance checking, fuzzing and fault injection.

### 4.6 Adversarial evidence engineering

Establishes whether purported evidence of correctness is authentic, reproducible, relevant and sufficient.

This encompasses evidence provenance, independent reproduction, tamper resistance, execution attestations and explicit relationships between claims and supporting evidence.

### 4.7 Adversarial meta-engineering

Subjects the engineering process itself to adversarial scrutiny.

Its targets include acceptance gates, agent harnesses, verification infrastructure, benchmark design, reward functions, authorization boundaries and engineering policies.

### 4.8 Adversarial learning engineering

Improves engineering participants and infrastructure through verified adversarial outcomes.

This encompasses domain-specific post-training, adversarial self-play, collaborative distillation, counterexample-driven learning and harness autoresearch.

### Catalogue commentary · How sensitive is the verifier?

A5–A8 suggest two distinct checks on verification. First ask whether the guard rejects an invalid case while accepting a valid neighbor. Then ask whether the modeled distinction predicts something observable outside the verifier. Recursing on the guard improves sensitivity. An externally grounded hypothesis gives that sensitivity a meaning.

## 5. The adversarial engineering lifecycle

![Adversarial engineering lifecycle](assets/adversarial-engineering/lifecycle.jpg)

Two feedback loops: immediate correction and long-term improvement of the engineering system.

The lifecycle produces two distinct outputs: the engineered system and an improved capacity to engineer future systems.

The second output is a first-class deliverable, not an incidental by-product.

## 6. The adversarial threat model

Traditional threat modelling primarily concerns threats to the deployed system. Adversarial engineering extends threat modelling to the production of the system.

| Threat surface | Representative failure |
|--------|--------|
| Intent | Stakeholder meaning is misunderstood. |
| Ontology | A consequential domain relationship is absent. |
| Requirements | A requirement is ambiguous or incomplete. |
| Specification | An invariant is vacuously satisfied. |
| Implementation | A race condition violates transactional guarantees. |
| Testing | Assertions are weakened to obtain passing results. |
| Verification | State-space bounds exclude the failing execution. |
| Evidence | A successful result is fabricated or selectively reported. |
| Harness | An agent bypasses an enforcement mechanism. |
| Benchmark | Optimization overfits the evaluation distribution. |
| Learning | Reward hacking becomes reinforced behavior. |
| Governance | A participant modifies its own acceptance criteria. |
| Composition | Individually verified components interact incorrectly. |
| Evolution | Previously established guarantees silently cease to hold. |

Adversarial behavior does not require malicious intent. Hallucination, misunderstanding, optimization pressure, negligence and accidental exploitation all fall within the threat model.

## 7. Separation of engineering powers

Adversarial engineering should adopt a separation of powers analogous to constitutional governance.

**Semantic authority**

Determines what correctness means.

**Constructive authority**

Proposes solutions.

**Adversarial authority**

Attempts to falsify solutions.

**Verification authority**

Establishes valid evidence.

**Acceptance authority**

Enforces acceptance policy.

**Constitutional authority**

Governs how engineering rules may be changed.

No participant should have unrestricted authority to produce an artifact, redefine its correctness criteria, certify its evidence and authorize its acceptance.

Where possible, authority should reside in deterministic mechanisms rather than discretionary agent judgment.

This is more fundamental than simply assigning multiple agents to review one another. Multiple agents operating under the same incentives, assumptions and permissions may provide very little meaningful independence.

### Catalogue commentary · Who owns the acceptance policy?

Separate base-owned policy from the candidate it judges. A fresh-context, read-only reviewer can challenge a result without inheriting its author’s narrative. Mechanical read-only access and independent acceptance authority require enforceable permissions. Bounded human review has two objects: the stated specifications whose meaning people endorse, and the trusted components and environmental assumptions on which the inference depends.

## 8. The correctness obligation as the fundamental unit

Traditional software engineering organizes work around requirements, features, tickets and tests.

Adversarial engineering should organize assurance around **correctness obligations**.

A correctness obligation is a machine-addressable claim that must be established for a system to be accepted under a declared scope.

Each obligation should carry its semantic origin, applicability conditions, formal expression where possible, verification mechanism, supporting evidence, assumptions, dependencies and invalidation conditions.

For example:

![Illustrative correctness obligation TXN-ATOMICITY-001](assets/adversarial-engineering/obligation.jpg)

The long-term objective is to make correctness obligations a **computable consequence of declared system semantics**, rather than relying on an engineer or agent to discover every relevant property independently.

### Catalogue commentary · What must an obligation identify?

A portable obligation registry could give each independently owned property an ID, revision and semantic definition. Each provider would bind its decision to source, artifact, dependency, toolchain and configuration digests, scope, assumptions, degraded modes and provenance. Preserve typed outcomes such as a bounded TLA+ check, a Lean theorem under stated axioms, or observed test results. An unsupported case should fail closed within the admitted semantics; weakening the evidence must remain visible to consumers.

## 9. Adversarial knowledge accumulation

Every discovered failure presents an opportunity to strengthen the engineering system at multiple levels.

![Adversarial knowledge accumulation levels 0–5](assets/adversarial-engineering/knowledge.jpg)

A mature adversarial engineering organization does not merely accumulate software. It accumulates reusable, machine-enforceable engineering intelligence.

## 10. Autocatalytic engineering dynamics

The discipline becomes particularly powerful when its knowledge-producing mechanisms reinforce one another.

![Autocatalytic engineering dynamics](assets/adversarial-engineering/cycle.jpg)

This creates the potential for an autocatalytic engineering system: engineering outputs improve the mechanisms responsible for producing further engineering outputs.

The accumulating assets include formal specifications, ontologies, invariant libraries, adversarial datasets, regression corpora, verified adapters, enforcement mechanisms and specialized model weights.

The research challenge is to ensure that these feedback loops improve generalized engineering capability rather than merely increasing performance against known evaluations.

## 11. Measurement and evaluation

Adversarial engineering requires metrics beyond conventional productivity, test coverage and benchmark scores.

| Metric | Measures |
|--------|--------|
| Obligation coverage | Proportion of known applicable obligations supported by evidence. |
| Adversarial escape rate | Defects surviving the acceptance process. |
| Mutation survival rate | Deliberately introduced faults that remain undetected. |
| Evidence reproducibility | Independently reproduced verification outcomes. |
| Specification adequacy | Ability of specifications to distinguish acceptable from unacceptable behavior. |
| Enforcement integrity | Resistance to unauthorized bypass or modification. |
| Failure-class recurrence | Recurrence of previously understood failure mechanisms. |
| Knowledge generalization | Applicability of accumulated defenses to unseen systems. |
| Assurance cost | Compute, time and human effort required to establish correctness. |
| Agent substitutability | Ability to replace capable agents with weaker ones without materially reducing assurance. |
| Generalization gap | Difference between benchmark performance and real engineering performance. |

**Agent substitutability** is an especially important metric.

A sufficiently mature engineering system should become less dependent on the intelligence, reliability and identity of any individual agent.

### Catalogue commentary · What does independent evaluation measure?

For A9–A10, distinguish implementation mutations (does the test detect wrong behavior?), specification mutations (can an independent witness distinguish a weakened property?) and enforcement mutations (does the check notice a changed acceptance rule?). Report selected, applicable and executed cases, detected changes, survivors, equivalent or unresolved cases and infrastructure failures. Include a valid positive control and a negative control with an independently known outcome. A large detection percentage without those denominators can reward a gate that rejects everything.

Contextual independence removes the author’s narrative. Cognitive independence uses genuinely different models or reasoners. Mechanistic independence compares different evidence modes; implementation independence compares independently written implementations of a compatible check. Semantic independence grounds the meaning in an external requirement or observation. Increasing the number of agents alone establishes none of these.

## 12. Maturity model

![Maturity model levels 0–6](assets/adversarial-engineering/maturity.jpg)

## 13. The research programme

For adversarial engineering to mature as a discipline, it needs a sustained research programme addressing questions such as:

| Research area | Fundamental question |
|--------|--------|
| Semantic completeness | Can applicable correctness obligations be systematically enumerated? |
| Minimal generative bases | What minimal body of engineering knowledge generates the largest useful set of obligations? |
| Adversarial composition | How do assurance guarantees compose across independently engineered systems? |
| Verification recursion | Where should recursive verification terminate, and what must remain trusted? |
| Incentive design | How can constructive and adversarial agents be rewarded without introducing exploitable proxies? |
| Knowledge transfer | How can discoveries in one software system improve engineering across unrelated systems? |
| Bounded rationality | What minimum model capabilities are required for productive participation? |
| Assurance economics | How can finite compute be allocated to maximize justified confidence in correctness? |
| Automated institutional design | Can engineering governance itself be safely improved through adversarial optimization? |
| Autocatalytic dynamics | Under what conditions does accumulated engineering intelligence produce sustained, generalizable capability growth? |

## 14. The engineering paradigm shift

| Conventional engineering | Agentic engineering | Adversarial engineering |
|--------|--------|--------|
| Human-centric | Agent-centric | System-centric |
| Engineer competence | Model capability | Institutional assurance |
| Requirements | Prompts | Semantic obligations |
| Code review | Agent review | Independent falsification |
| Tests | Evaluations | Evidence and verification |
| Developer trust | Model trust | Explicit trust boundaries |
| Bug fixing | Agent correction | Failure-class elimination |
| Developer experience | Agent experience | Agent substitutability |
| Software production | Automated software production | Accumulation of engineering intelligence |

## 15. The ultimate objective

The objective of adversarial engineering is not autonomous software development in isolation.

It is the construction of engineering institutions capable of producing increasingly sophisticated and reliable systems from imperfect, interchangeable computational participants.

The proposed discipline and maturity model are a synthesis, not an established academic taxonomy. Its strongest claims — particularly those concerning autocatalytic improvement and the automatic derivation of correctness obligations — remain research hypotheses requiring empirical validation.

Its governing philosophy, however, can be expressed succinctly:

**Assume fallibility. Institutionalize opposition. Establish correctness independently. Accumulate knowledge permanently. Make intelligence a property of the engineering system rather than a prerequisite of its participants.**

## Case studies

Catalogue editorial addition. [Anneal case study: who decides what a Rust proof proves?](anneal-case-study.md) traces one conditional verdict from compiler capture through proof replay and receipt review. The commentary above is the catalogue’s interpretation of this case.

Catalogue editorial addition. In the [Mesm TTS hill-climbing case](mesm-tts-hill-climbing.md), listening led the author to reject seven voices that passed automated checks. This suggests an additional acceptance question for a performance search: which failure would matter to the user but remain invisible to every current metric? Retain examples of those failures and an independent release decision while qualifying any replacement for human review.

Catalogue editorial addition. [Google Research Model Specializer](model-specializer.md) separates two acceptance questions. Its state machine can block optimization when a baseline artifact is missing. Its Auditor can reject a drafted claim after comparing it with execution records. In the authors’ simulated-user comparison, adding the Auditor reduced failing trajectories from 11/75 to 4/75, while the persona already constrained by workflow guards stayed at 1/25 in each arm. A reviewer can catch an unsupported number and still endorse the wrong metric. In this catalogue’s interpretation, the objective, independent scorer and decision to release therefore need their own owners and evidence. [Author ablation](https://arxiv.org/html/2612.25603v2#A2.T4)

Catalogue editorial addition. [GPU Lab](gpu-lab.md) separates kernel speed, observed numerical agreement and mechanically checked acceptance arithmetic. Its transpose example detected a corrupt output and refused a no-op win; an intermittent attention regression shows why median speed alone is insufficient. Independent ownership of the oracle, protected workloads and raw measurements is a transferable pattern, not a security guarantee supplied by the toolkit.
