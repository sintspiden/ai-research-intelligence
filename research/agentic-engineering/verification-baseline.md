# Verification baseline for an autonomous software factory

2026-12-05. Start with a falsifiable design: can a local model recover from an invalid inventory reservation implementation using only machine-checkable counterexamples? Separate model quality from harness scaffolding and evaluate on held-out business rules.

1. Use a small vocabulary for SKU, warehouse, on-hand and reservation. A machine-readable ontology defines types and relationships; [SHACL](https://www.w3.org/TR/shacl/) can validate graph data shapes. It does not prove concurrent application behavior.
2. Encode reserve, release, fulfill and retry transitions in [TLA+](https://github.com/tlaplus/tlaplus). Check nonnegative available quantity, reservation conservation, and idempotency through allowed interleavings. Require the verifier to reject intentionally wrong specifications; passing an overconstrained or vacuous model earns no credit.
3. Generate implementation and state-machine conformance tests from accepted traces and counterexamples. TLA+ proving properties of its model is not a proof that a C# implementation refines the model. Keep independent conformance checks and failure artifacts.
4. Compare one-shot generation, verifier feedback, and adaptive harness repair against equal budgets. Record pass@budget, failures repaired, new regressions, verifier latency, and cost per successful task. Change the harness only on repeated failure classes and require no loss on a known-good set.

Watch [EnvOpt](https://microsoft.github.io/EnvOpt/) and adjacent research for reusable environment optimization methodology, not as proof this specific pipeline works. Priority: run one bounded, mutation-checked cloud prototype before designing a general platform.

## Extending verification to performance changes

When the search moves across a component boundary, repeat the acceptance check at the user-facing boundary. For the reservation example, pair a faster transition check with a complete trace through persistence, retry and the final inventory read. A candidate that returns success sooner by omitting persistence must fail even if its modeled transitions pass. Preserve the original per-component results to identify where time moved. This is a proposed extension informed by the [Mesm TTS case study](../../investigations/mesm-tts-hill-climbing.md), where runtime costs dominated a smaller model and listening exposed failures the automated checks admitted.
