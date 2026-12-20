# Anneal case study: who decides what a Rust proof proves?

A proof producer can solve the wrong problem perfectly. Anneal’s most useful design choice is to have trusted code construct the statement that must be proved from compiler output, the selected scope and a declared specification. A reviewer still has to decide whether that specification expresses the intended behavior. This is the catalogue’s application of [Adversarial Engineering](adversarial-engineering.md) to a Rust verifier. The Anneal maintainers describe their own principles and make a conditional assurance claim. [Project overview](https://anneal.rs/) · [Principles](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/PRINCIPLES.md) · [Meta-principles](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/META_PRINCIPLES.md)

## Diagram 1. Authority flow

| Inputs → | Decision → | Output |
| --- | --- | --- |
| Stakeholder intent and stated property | Human judges whether the property captures intent | Reviewed specification and scope |
| Pinned rustc Runtime(PostCleanup) MIR, compilation configuration, specification | Trusted capture and framework assemble the obligation | A particular theorem about selected MIR |
| Candidate proof, tactics and lowering lemmas | Check term against that theorem and audit its dependency closure | Scoped verdict and receipt |

Read left to right within each row and top to bottom across rows. Capturing MIR after borrow checking and drop elaboration matters: changing compiler options or selecting another unit can change what the theorem describes. A proof about captured MIR applies to a shipped artifact only insofar as its identity, build configuration and compiler-to-code correspondence hold. A filename or matching source revision alone cannot identify those bytes. [Design](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/docs/design.md) · [Capture implementation](https://github.com/google/anneal/tree/694bbfacf0d2e21181de4801a125525951070bff/trusted/rustc-capture) · [Verification pipeline](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/trusted/cargo-anneal/src/verify.rs)

## Diagram 2. Trusted computing boundary

| Outside the decision boundary → | Checked crossing → | Residual trust |
| --- | --- | --- |
| Theory, proof scripts and tactics propose terms | Syntax preflight, elaboration, target audit and exported proof checking | Statement assembly, admitted imports, runtime and checker implementations |
| Retained files and a reported verdict | Receipt schema, scope and artifact-digest checks | Trusted producer, filesystem and provenance of the report |
| External caller and deployment | Declared interface and caller obligations | Actual foreign caller, ABI conditions and deployed build |

The boundary follows dependencies, including specification helpers, macros and elaboration context. A proof tactic can be untrusted as a producer while a helper that determines a property’s meaning belongs on the human review surface. Linux isolates Lean processing by default with bubblewrap or Landlock/seccomp. Unavailable containment fails closed on the ordinary path. A degraded run is disclosed as such. Rust compilation and input production remain outside that sandbox. [Syntax preflight](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/trusted/audit/SpecPreflight.lean) · [Threat model](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/THREAT_MODEL.md) · [Alpha scope](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/docs/alpha.md)

**Which checker actually decides?** The README describes independent kernels as an opt-in for newer Lean versions. At this revision the pinned toolchain admission code requires the comparator tools. Full pinned verification combines TrustedBoundary replay/target audit with the independent NDJSON export comparator. Ordinarily con-ron checks the exported proof. The disclosed placeholder-permitting case uses nanoda for a proof relying on sorryAx. The additional multi-kernel quorum is optional. Reconciliation tests check agreement about declarations and preserve disclosures found by replay. Lean elaboration produces the candidate proof; elaboration success alone is insufficient for this full verdict. The checkers still share the statement, encoded semantics and artifact-binding assumptions. [README](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/README.md) · [Tool admission](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/trusted/cargo-anneal/src/toolchain.rs) · [Comparator](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/trusted/cargo-anneal/src/ndjson_comparator.rs) · [Target audit and reconciliation tests](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/trusted/cargo-anneal/src/target.rs)

**What can a clean receipt mean?** Within the admitted profile, scope and assumptions, the checked term establishes the stated property under the modeled semantics. The structured envelope rejects refutations and fatal findings such as unsatisfiable safety conditions or a truncated vacuity check. Ordinary inspection distinguishes failed, tainted and warn-mode results; passive inspection and abbreviated checks convey less assurance. Receipt v3 records configuration, selected scope, input digests, containment and assumptions. Offline inspection can compare retained artifacts and detect inconsistent fields. A fabricated report from an untrusted host is a separate provenance problem. [Receipt checks](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/trusted/cargo-anneal/src/core/inspect/schema.rs) · [Receipt regression cases](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/tests/cargo-anneal/tests/suite/receipt_and_bindings.rs) · [Alpha guide](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/docs/alpha.md)

Profile v2 extends coverage experimentally. For example, signatures with two-level reference parameters are refused, and general bodies mixing references with raw pointers exceed its aliasing model. Its limited correspondence evidence carries a disclosed assumption. Admitted foreign exports leave residual caller contracts, including initialized argument bytes. A safety judgment that permits abort does not imply progress or successful return. The project describes its trusted computing base as awaiting independent audit. [Profile boundaries, foreign contracts and receipt limitations](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/docs/alpha.md)

## Diagram 3. Checking the checks

| Baseline → | Deliberate variation → | Independent observation → | Durable result |
| --- | --- | --- | --- |
| Accepted positive fixture and a known refutation | Curated synthetic substitution for one verifier guard | Does the witness distinguish the changed guard from the baseline? | Record detected, surviving or inconclusive case |
| Model prediction for an admitted example | Same program evaluated by reference machinery | Compare selected observable outcomes | Preserve a disagreement for review |

The first row measures whether a regression test notices a particular enforcement change. The second asks whether the model describes external behavior. CI’s guard driver selects catalogues, then invokes the mutation runner; the fixtures include positive sanity cases and refutations. The runner reports killed, survived and error counts over the results returned, and records skipped suites separately. A broken baseline or infrastructure error cannot establish detection. CI wiring is inspectable, and the exact revision has a successful trusted CI run. That run’s overall status alone supplies neither a fresh mutation denominator nor independent reproduction of every fixture. This case study executed no upstream code. [CI checks](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/ci/checks.toml) · [Driver](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/ci/checks/guard_mutation.py) · [Runner](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/ci/check_guard_mutation.py) · [Catalogues](https://github.com/google/anneal/tree/694bbfacf0d2e21181de4801a125525951070bff/ci/guard_mutation) · [Fixtures](https://github.com/google/anneal/tree/694bbfacf0d2e21181de4801a125525951070bff/ci/fixtures/guard_mutation) · [Trusted CI run](https://github.com/google/anneal/actions/runs/50449891331)

## Ten axioms applied to the pinned implementation

| Framework axiom | Evidence and limit |
| --- | --- |
| A1 — Fallibility | A tactic can fail or generate a bad term. The checker can reject it; the checker itself remains reviewable. |
| A2 — Exploitability | Default-deny specification admission constrains the meaning-bearing surface. Containment has host and platform assumptions. |
| A3 — Specification incompleteness | Vacuity checks can catch some inadequate contracts. An omitted stakeholder requirement can still pass them. |
| A4 — Evidential independence | The framework supplies the statement and audits the proof’s closure. One person could still author both program and spec. |
| A5 — Optimization pressure | A faster development check can omit full replay. Its receipt must disclose the smaller claim. |
| A6 — Compositional uncertainty | Reused terms have admitted dependencies. System liveness and external caller obligations require additional reasoning. |
| A7 — Verification fallibility | Independent kernel implementations and differential tests can disagree with a producer. They may share a mistaken model. |
| A8 — Semantic primacy | Miri comparisons give external observations for selected executions; humans still choose the intended property. |
| A9 — Persistent learning | A maintained guard fixture preserves a known failure class. The source shows human-maintained regression knowledge, with no demonstrated autonomous improvement loop. |
| A10 — Bounded assurance | A receipt specifies scope, toolchain and residual assumptions. A downstream build needs its own identity check. |

Three kinds of evidence answer different questions. A formal proof ranges over behaviors admitted by its semantics. Differential comparisons against rustc and Miri check selected observable values, control flow or fault categories. Research on correspondence with a reference semantics such as MiniRust is bounded by its domain and correspondence assumptions. Rust tests exercise particular capture, receipt and error-handling paths. Passing any one of these cannot substitute for the others. [Trust argument](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/docs/how-anneal-earns-trust.md) · [Correspondence strategy](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/docs/mir-correspondence-strategy.md) · [Differential tests](https://github.com/google/anneal/tree/694bbfacf0d2e21181de4801a125525951070bff/tests/differential) · [Receipt tests](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/tests/cargo-anneal/tests/suite/receipt_and_bindings.rs)

## Six authorities and their limits

| Authority | Concrete responsibility in this reading |
| --- | --- |
| Semantic authority | Human reviewers judge declared properties and transitive meaning dependencies against intended behavior. |
| Constructive authority | Rust authors and Lean proof producers propose programs and witnesses. Their output remains subject to admission. |
| Adversarial authority | Boundary-audit guidance calls for fresh-context, read-only challenge and subsequent investigation. A review instruction alone grants no mechanical isolation. |
| Verification authority | Capture, theorem assembly, replay and comparator code decide specified technical questions. Their own correctness remains conditional. |
| Acceptance authority | A downstream reviewer or CI policy decides whether the receipt, scope, warnings and residual risks justify acceptance. |
| Constitutional authority | Maintainers and repository governance control changes to trusted machinery and review policy. Owner checks cover specified paths and cases. |

For PR planning, the pinned workflow invokes a versioned reusable implementation and passes the fetched base and candidate to the planner. The planner combines base and candidate CODEOWNERS classifications. Its manifest can come from disk or the candidate tree; treating every CI input as base-owned would overstate the guarantee. [Planner source](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/ci/engine/crates/cli/src/plan.rs)

Fork approval separately obtains its checker and owner list from the live base branch and binds approval to the fork head. CODEOWNERS and a boundary checker define protected surfaces including trusted code and CI policy. This is more specific than a request for a second reviewer. Branch configuration, actual reviewer independence and the host still matter. The agent instructions and fresh-context audit skill describe manual process; they are not runtime enforcement. [PR workflow](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/.github/workflows/ci-pr.yml) · [Planner invocation](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/.github/workflows/_ci-pr-impl.yml) · [Fork approval](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/.github/workflows/anneal-pr-hygiene.yml) · [Owner scope](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/.github/CODEOWNERS) · [Agent review guidance](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/AGENTS.md) · [Boundary audit](https://github.com/google/anneal/blob/694bbfacf0d2e21181de4801a125525951070bff/skills/boundary-audit/SKILL.md)

## Patterns that travel beyond Rust

| Failure | Mechanism | Authority | Concrete evidence | Residual assumption | Other application |
| --- | --- | --- | --- | --- | --- |
| Correct answer to a different question | Independently assemble the obligation | Semantic reviewer and verifier | Captured MIR, declared spec and audited target | Spec captures intent | Bind a TLA+ property to a particular model and configuration |
| Candidate changes its own grading rule | Separate policy origin from candidate | Constitutional authority | Base-owned fork checks and head-specific approval | Protected policy owner and host | Evaluate a proposed harness with incumbent acceptance rules |
| Old success attached to new output | Bind receipt to artifact and scope | Verification and acceptance authorities | Schema v3 digest checks | Trusted producer and transport | Bind a build/test receipt to the artifact actually shipped |
| Guard stops discriminating | Exercise paired positive and refutation fixtures | Independent test owner | Curated mutation catalogue and survivor accounting | Fixture represents the failure | Check a QA gate with benign synthetic substitutions |

Anneal supplies a case for [theorem proving](https://sintspiden.github.io/ai-research-intelligence/#lane-formal-01), [software factories](https://sintspiden.github.io/ai-research-intelligence/#lane-harness-14) and [automated QA](https://sintspiden.github.io/ai-research-intelligence/#lane-harness-13). A broader discipline would also need stakeholder requirements, ontology-derived obligations, progress guarantees across components, and held-out evidence of generalization. Whether verified failures improve post-training or make an engineering system durably better at improving itself remains an empirical question.
