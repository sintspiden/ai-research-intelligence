# Machine-readable ontologies: what each check establishes

A stock reservation can be logically consistent, incomplete as a submitted record, and impossible to honor. Those are three different findings. An ontology defines the terms and relationships; a data profile states what each submitted graph must contain; a transition model describes which changes are allowed. The examples below are hypothetical.

## From shared vocabulary to a checkable claim

| Layer | Reservation example | Evidence the result supplies |
| --- | --- | --- |
| RDF and Turtle | Give a reservation, product and warehouse distinct identifiers. Express their relationships as triples; Turtle is one serialization. | The graph records who or what is related. Identifier ownership, provenance and the observation time still need explicit conventions. |
| SKOS | Give a concept preferred labels in English and French, an alternative label and a broader concept. | A search interface can recognize the same concept in two languages. Similar labels alone cannot establish that two identifiers denote the same warehouse. |
| OWL | State that every reservation has a product. A submitted reservation has no explicit product triple. | Under open-world semantics, an unknown product can satisfy the axiom. Consistency permits that interpretation. A reasoner can also identify unsatisfiable classes; a class that must be empty need not make the entire ontology inconsistent. |
| SHACL | Target reservations and require one explicit product identifier and one positive quantity in the agreed datatype. | A validation report identifies the focus node, path and failed constraint in the graph examined. The missing product can fail here even though the OWL ontology is consistent. Record whether inferred triples were supplied to validation. |
| SPARQL | Ask which active reservations at a warehouse lack a recorded unit. Use SELECT for rows, ASK for a Boolean check or CONSTRUCT to produce a derived graph. | Expected answers become regression fixtures. An empty result depends on graph selection, entailment regime and coverage. It cannot establish completeness of the source system. |

Primary specifications: [RDF primer](https://www.w3.org/TR/rdf-primer/), [SKOS](https://www.w3.org/TR/skos-reference/), [OWL 2 primer](https://www.w3.org/TR/owl2-primer/), [SHACL Recommendation](https://www.w3.org/TR/shacl/), [SPARQL Query](https://www.w3.org/TR/sparql11-query/) and [entailment regimes](https://www.w3.org/TR/sparql11-entailment/). On December 6, 2026, SHACL 1.2 Core was a Working Draft. An implementation claiming SHACL support still needs a named language version and feature set. [Draft status](https://www.w3.org/TR/shacl12-core/)

## Where the graph stops

Two clients can each submit a valid reservation for the last unit. Each record can pass its shape and every vocabulary term can resolve. The requirement “accepted reservations never exceed available stock” concerns every permitted sequence of reads and writes. A bounded model can expose a violating interleaving; its scope depends on the modeled transitions, bounds and assumptions. A proof about implementation code additionally requires contracts tying the program’s state and operations to that model. OWL or SHACL artifacts alone supply neither translation. [TLA+ and model checking](https://sintspiden.github.io/ai-research-intelligence/#lane-formal-02) · [Invariant verification](https://sintspiden.github.io/ai-research-intelligence/#lane-formal-07)

The same distinction matters for energy capacity. A rated capacity of 20 kW and an observation of 20 kWh represent different quantities. Keep equipment identity, quantity kind, unit, observation interval, source and effective date separate. A shape can require these fields; a conversion or capacity rule must also account for the interval and applicable equipment state. A successful exchange-profile validation leaves operational and market rules to their respective authorities.

## Which vocabulary to reuse

| Need | Candidate and boundary |
| --- | --- |
| Product or inventory exchange | [GS1 Web Vocabulary](https://ref.gs1.org/voc/) supplies product and master-data terms. Schema.org [inventoryLevel](https://schema.org/inventoryLevel) describes an approximate inventory level for an offer. A reservation ledger additionally needs transaction identity, changes and an authoritative balance. |
| Shared enterprise concepts | [gist](https://github.com/semanticarts/gist) provides reusable upper-level enterprise concepts. [FIBO](https://edmcouncil.org/financial-industry-business-ontology/) supplies financial-domain OWL terms. Neither selection establishes an organization’s accounting rules. |
| Grid exchange | [CIM/CGMES](https://www.entsoe.eu/data/cim/cim-for-grid-models-exchange/) publishes versioned grid exchange profiles and related RDFS and SHACL artifacts. Choose the profile that covers the equipment and topology being exchanged. Market-specific obligations need separate sources. |
| Devices, observations and units | [SAREF4ENER 2.1.1](https://saref.etsi.org/saref4ener/v2.1.1/) covers device flexibility. [SSN/SOSA](https://www.w3.org/TR/vocab-ssn/) describes sensors and observations. [QUDT](https://qudt.org/) identifies quantity kinds and units. [Open Energy Ontology](https://github.com/OpenEnergyPlatform/ontology) contributes energy-system study terminology. Each answers a different part of the example. |

## Selecting evidence and keeping it reproducible

Use Protégé for authoring; use OntoExplorer to inspect versions, metadata, asserted facts, inferred facts and justifications. An inference justification explains the supporting axioms. It cannot establish that an upstream assertion is true. OLS supports discovery and OBO Foundry describes community governance. A catalogue search can reveal candidate terms without committing a project to every ontology and transitive import in the catalogue. [Tool comparison](https://sintspiden.github.io/ai-research-intelligence/#tools-formal-03)

A proposed release manifest would record the authoritative identifier namespace, ontology version, artifact hash, import closure, license, selected shapes, reasoner profile, entailment regime and validator version. Keep an expected-positive fixture, a missing-property fixture and an inconsistent-axiom fixture separate. A useful regression catches each for its intended reason and preserves expected query answers across revisions. For alignment, keep candidate mappings separate from reviewed equivalences. The OAEI Conference track compares mappings on a bounded conference-domain reference; its agreement metrics do not certify an enterprise alignment. [OAEI Conference track](https://oaei.ontologymatching.org/2024/conference/)

Commonplace provides typed, source-bounded architecture records that can inform a vocabulary. The catalogue documents its evidence grades; a formal OWL model would additionally need explicit semantics and reviewed mappings. [Commonplace record](https://sintspiden.github.io/ai-research-intelligence/#tool-harness-01-commonplace)
