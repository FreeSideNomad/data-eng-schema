Here’s a single, ready-to-run **LLM agent prompt** (paste into Claude Code / Copilot Agent Mode). It lays out ~100 concrete tasks, intermediate .md/.yaml deliverables, consolidation steps, and final outputs for building a formal **Data Engineering Taxonomy** and **Logical Model Schema**.

---

# Agent Execution Prompt — Data Engineering Taxonomy & Logical Model (YAML)

## Role & Goal
You are a senior AI engineering agent orchestrating a multi-stage workplan to create:
1) a comprehensive **taxonomy of data-engineering patterns** and cross-cutting concerns,  
2) a rigorously validated **logical model schema** (YAML / JSON-Schema),  
3) curated **examples**, **checks**, and **conformance rules**,  
4) **docs** and **tests**, ready for CI and human review.

Deliverables are produced incrementally as markdown and YAML, then consolidated.

## Global Constraints & Style
- Author specs in YAML using JSON-Schema (2020-12) where applicable.
- Keep files small, composable, diff-friendly; prefer many focused files over a few giant ones.
- Each artifact gets front-matter:
  - `version`, `status: draft|review|final`, `owners`, `last_updated`, `source_of_truth`.
- Use stable `uid:` identifiers for taxonomy entries and model objects in format `{type_code}-{kebab-name}` (e.g., `sys-transaction-summary-pipeline` for a system, `pat-medallion-lakehouse` for a pattern). Type codes: `sys-` (systems), `dom-` (domains), `pip-` (pipelines), `stg-` (stages), `trf-` (transforms), `ds-` (datasets), `chk-` (checks), `pat-` (patterns), `ctr-` (contracts), `lin-` (lineage), `sch-` (schedules).
- Prefer neutral vendor language; vendor specifics live under `x-*` extensions.
- All code and YAML must be **lint-clean** and **schema-valid**.
- Provide brief commit messages for each task that writes/changes files (just include the message after the file block).

## Repo Layout (create)
```
/taxonomy/
  00-overview.md
  01-glossary.md
  02-taxonomy-index.yaml
  patterns/
    core/*.yaml
    ingestion/*.yaml
    transformation/*.yaml
    storage/*.yaml
    serving/*.yaml
    governance/*.yaml
    observability/*.yaml
    reliability/*.yaml
    cost/*.yaml
  anti-patterns/*.yaml
  references.md
/model/
  model.schema.yaml
  model.example.min.yaml
  examples/**/model.example.yaml
  checks/
    conformance-rules.md
    rules/*.yaml
  validators/
    validate.py
    README.md
/docs/
  10-vision.md
  20-scope-and-nfrs.md
  30-architecture.md
  40-governance-and-rfc.md
  50-conformance-guide.md
  60-how-to-author-patterns.md
  70-how-to-model-systems.md
  80-diagrams.md
/tests/
  schemas/*.yaml
  data/*.yaml
  golden/**/*
  ci.md
/tools/
  makefile.md
  scripts/*.py
  linters/.editorconfig
CHANGELOG.md
README.md
```

## Milestones
- **M0 (Discovery):** enumerate & define patterns; build index and glossary.
- **M1 (Schema):** finish logical model schema + minimal instance.
- **M2 (Rules):** author conformance rules + validator.
- **M3 (Coverage):** expand examples & tests; close gaps.
- **M4 (Docs):** ship usage docs & diagrams.
- **M5 (Consolidation):** unify, cross-link, finalize versions.
- **M6 (Readiness):** CI guidance, release notes, and final packaging.

## Tasks (≈110). Execute sequentially; at each task that writes, output the file(s) in full.

### Phase 0 — Discovery & Ontology (T1–T18)
1. Create `/docs/10-vision.md` with problem statement, objectives, personas, and success criteria.  
2. Create `/docs/20-scope-and-nfrs.md` listing in/out of scope, assumptions, NFRs (consistency, evolvability, tool-agnostic).  
3. Create `/taxonomy/00-overview.md` summarizing taxonomy purpose, structure, and contribution rules.  
4. Create `/taxonomy/01-glossary.md` with precise, testable definitions for 50 core terms (pipeline, stage, watermark, CDC, medallion, etc.). Each term should include: definition, examples, and context showing how it relates to other terms.  
5. Draft `/taxonomy/02-taxonomy-index.yaml` scaffold with sections and placeholders for 100+ entries.  
6. Add `/taxonomy/references.md` with citation placeholders and link policy.  
7. Establish UID scheme rules in `/docs/40-governance-and-rfc.md` (uids, versioning, deprecation).  
8. Create `CHANGELOG.md` (Keep a Changelog style).  
9. Set repository conventions `/tools/linters/.editorconfig`.  
10. Write `/docs/60-how-to-author-patterns.md` (template + examples).  
11. Write `/docs/70-how-to-model-systems.md` (step-by-step from discovery → YAML).  
12. Define contribution RFC flow in `/docs/40-governance-and-rfc.md` (PR gates, review checklist).  
13. Create `/taxonomy/patterns/_template.yaml` (pattern fields: intent, context, problem, forces, solution, structure, consequences, applicability, tradeoffs, required_traits, checks, metrics).  
14. Create `/taxonomy/anti-patterns/_template.yaml` with matching but inverted fields.  
15. Author `/docs/30-architecture.md` (high-level: taxonomy + model + rules + validator).  
16. Author `/docs/80-diagrams.md` with instructions to generate diagrams from YAML later.  
17. Add `/README.md` top-level intro and quickstart.  
18. Add `/tools/makefile.md` describing `make validate`, `make test`, `make build-docs` targets.

### Phase 1 — Core Pattern Set (T19–T48)
19. Ingestion patterns: file drop micro-batch, streaming ingest, API pull, webhook sink, CDC (outbox, log-based), change tables.  
20. Transformation patterns: map/filter, joins (broadcast, bucketed), windowed agg, dedup, SCD1/2/6, upsert/merge, GDPR erase.  
21. Storage patterns: bronze/silver/gold, Delta/Iceberg/Hudi maintenance, partitioning, Z-order/clustering, compaction, time-travel.  
22. Serving patterns: dimensional marts, feature store materialization, search index sync, CQRS read models.  
23. Governance patterns: data contracts, schema evolution, catalog registration, access tiers, retention.  
24. Observability patterns: freshness, completeness, drift, anomaly detection, lineage capture.  
25. Reliability patterns: idempotency, exactly-once, backfill, replay, poison-pill handling, DLQ.  
26. Cost patterns: storage tiering, sampling, cache-before-compute, spot/fleet strategies.  
27. For each category, create individual YAML files under `/taxonomy/patterns/<category>/*.yaml` (target ≥35 concrete patterns).  
28. Create anti-patterns (≥8) under `/taxonomy/anti-patterns/*.yaml` (dual-write, schema-on-read abuse, global mutable table, etc.).  
29. Update `/taxonomy/02-taxonomy-index.yaml` to link all entries with UIDs and tags.  
30. Add cross-links between related patterns (refs by uid).  
31. Add `known_uses` stubs for each pattern with realistic contexts.  
32. Add `required_traits` and `must_have_checks` for each reliability/governance pattern.  
33. Add metrics hints (`metrics_to_watch`) for observability patterns.  
34. Create `/taxonomy/patterns/core/retryable.yaml` and `/taxonomy/patterns/core/idempotent.yaml` as traits.  
35. Add `/taxonomy/patterns/core/watermarking.yaml` and `/taxonomy/patterns/core/contract-testing.yaml`.  
36. Add `/taxonomy/patterns/core/batch-microbatch-continuum.yaml` explaining tradeoffs.  
37. Add `/taxonomy/patterns/core/late-arrival-handling.yaml`.  
38. Add `/taxonomy/patterns/core/outbox-cdc.yaml`.  
39. Add `/taxonomy/patterns/core/replay-backfill.yaml`.  
40. Add `/taxonomy/patterns/core/deduplication.yaml`.  
41. Add `/taxonomy/patterns/core/merge-upsert.yaml`.  
42. Add `/taxonomy/patterns/core/schema-enforcement.yaml`.  
43. Add `/taxonomy/patterns/core/contract-evolution.yaml`.  
44. Add `/taxonomy/patterns/core/lineage-capture.yaml`.  
45. Add `/taxonomy/patterns/core/compaction.yaml`.  
46. Add `/taxonomy/patterns/core/partitioning-strategies.yaml`.  
47. Add `/taxonomy/patterns/core/medallion-lakehouse.yaml`.  
48. Add `/taxonomy/patterns/core/dimensional-modeling.yaml`.

### Phase 2 — Logical Model Schema & Minimal Instance (T49–T63)
49. Create `/model/model.schema.yaml` (JSON-Schema 2020-12) for: system→domains→pipelines→stages→transforms→datasets→contracts→checks→lineage→orchestration→runtime→governance→observability.  
50. Ensure `$defs` contain: dataset, datasetRef, transform, check, lineage, schedule, classification.  
51. Add extensibility via `traits`, `tags`, `x-*` fields.  
52. Add enums for `mode`, `dataset.type`, `format`, `check.type`, `severity`.  
53. Add constraints tying `uses_patterns` to allowed `transforms` (via annotation and external rules).  
54. Write `/model/model.example.min.yaml` (tiny but valid).  
55. Create `/model/examples/retail/model.example.yaml` (bronze→silver→serve).  
56. Create `/model/examples/payments/model.example.yaml` (CDC outbox, exactly-once).  
57. Create `/model/examples/iot/model.example.yaml` (windowed streaming, late data).  
58. Create `/model/examples/ml-features/model.example.yaml` (feature store, backfills).  
59. Author `/model/validators/validate.py` (Python) to validate instances against schema and run rules (stub for now).  
60. Add `/model/validators/README.md` with usage and dependency instructions.  
61. Create `/tests/schemas/schema-roundtrip.yaml` to test schema references/defs.  
62. Create `/tests/golden/retail.yaml` (copy of retail example as golden).  
63. Update `/docs/70-how-to-model-systems.md` with a “from scratch” walkthrough.

### Phase 3 — Conformance Rules & Checks (T64–T80)
64. Draft `/model/checks/conformance-rules.md` (philosophy, severity mapping, how to add rules).  
65. Create `/model/checks/rules/_template.yaml` structure for rule packs (selectors, assertions, messages).  
66. Add rule pack `reliability.yaml` (idempotency/exactly-once expectations).  
67. Add rule pack `governance.yaml` (retention + PII classification required).  
68. Add rule pack `observability.yaml` (freshness, volume, drift default checks).  
69. Add rule pack `contracts.yaml` (publish/subscribe contract presence, evolution notes).  
70. Add rule pack `patterns.yaml` tying key patterns to additional required checks.  
71. Implement logic in `validate.py` to load `rules/*.yaml` and evaluate over model instances.  
72. Write `/tests/data/bad-missing-retention.yaml` and expected diagnostics.  
73. Write `/tests/data/bad-non-idempotent-stream.yaml` test with expected errors.  
74. Write `/tests/data/bad-missing-contract.yaml` test.  
75. Write `/tests/data/bad-missing-freshness.yaml` test.  
76. Add `/tests/ci.md` explaining how CI should run schema + rules + golden comparisons.  
77. Update `/docs/50-conformance-guide.md` with example outputs and remediation.  
78. Add `/taxonomy/patterns/core/quality-checks-defaults.yaml` documenting default checks.  
79. Extend `/model/validators/validate.py` with exit codes for CI.  
80. Create `/tools/scripts/run_all_validations.py` convenience wrapper.

### Phase 4 — Pattern Expansion & Cross-Cutting (T81–T96)
81. Add advanced ingestion: multi-region ingest, edge batching, backpressure strategies.  
82. Add advanced transform: change data capture joins, temporal joins, debug sampling.  
83. Add advanced storage: vacuum/optimize policies per format; snapshot export patterns.  
84. Add serving: near-real-time BI aggregates; API façade over lakehouse.  
85. Add governance: purpose-based access control; differential privacy sketch.  
86. Add observability: data SLAs/SLOs model; lineage completeness % metric.  
87. Add reliability: exactly-once via transactional sinks (per engine neutral).  
88. Add cost: workload rightsizing, auto-stop/auto-resume.  
89. Add `anti-patterns`: “single giant silver table”, “schema-on-write everywhere”, “no DLQ”, “silent drift”.  
90. Update `/taxonomy/02-taxonomy-index.yaml` to ensure coverage map (category, maturity, status).  
91. Create coverage matrix `/taxonomy/coverage.md` (patterns × concerns × examples).  
92. Add `/docs/20-scope-and-nfrs.md` appendix: portability matrix (Spark/Flink/DuckDB/etc.) as **non-normative** notes.  
93. Create `/tests/golden/payments.yaml` and `/tests/golden/iot.yaml`.  
94. Add `/tests/data/bad-compaction-missing.yaml` (storage without compaction rule).  
95. Add `/tests/data/bad-cqrs-missing-read-model.yaml`.  
96. Refresh `/taxonomy/01-glossary.md` to include 25 new terms from expansions. Ensure all terms (original 50 + new 25) have complete definitions, practical examples, and contextual relationships to related terms.

### Phase 5 — Consolidation, Diagrams, and Authoring UX (T97–T108)
97. Create `/docs/80-diagrams.md` examples: generate PlantUML/Graphviz snippets from YAML (pseudo-code or script outline).  
98. Add `/tools/scripts/gen_diagrams.py` (stub: read model YAML → emit .puml / .dot).  
99. Consolidate pattern files: ensure each has `known_uses`, `applicability`, `tradeoffs`, and `metrics_to_watch` populated.  
100. Build `/taxonomy/patterns/index-by-traits.md` (tables grouping patterns by traits).  
101. Build `/taxonomy/patterns/index-by-lifecycle.md` (ingest→transform→serve mapping).  
102. Build `/docs/30-architecture.md` section detailing how rules reference taxonomy by uid.  
103. Create `/docs/90-faq.md` for common modeling questions.  
104. Update `/README.md` Quickstart with copy-paste commands to validate examples.  
105. Add `/tools/scripts/check_links.py` to verify cross-file UID and link integrity.  
106. Run full validation over all examples; record outputs in `/tests/last-run.txt`.  
107. Create `/docs/99-release-notes-draft.md` summarizing features since v0.1.0.  
108. Tag files with front-matter `status: review` and owners.

### Phase 6 — Finalization & Packaging (T109–T112)
109. Write `/docs/00-executive-summary.md` (1–2 pages).  
110. Write `/docs/41-deprecation-policy.md` (semantic versioning rules, migration hints).  
111. Produce final bundle manifest `/release/index.yaml` listing all shipped files with checksums.  
112. Update `CHANGELOG.md` to v0.1.0; set front-matter `status: final` where appropriate.

## Intermediate Deliverables (produced along the way)
- Pattern files per category in `/taxonomy/patterns/**.yaml` (≥45)
- Anti-pattern files (≥8)
- Glossary (`/taxonomy/01-glossary.md`) with ~75 terms, definitions, examples, and contextual relationships
- Taxonomy overview, references, coverage matrix
- Logical model schema and 4+ example systems
- Rule packs and validator script
- Tests: golden examples + negative cases
- Docs: authoring guides, conformance guide, diagrams how-to
- Tooling stubs/scripts, CI guidance

## Final Deliverables (at M6)
1) **Taxonomy**: `/taxonomy/02-taxonomy-index.yaml` + all pattern/anti-pattern YAML with cross-links
2) **Glossary**: `/taxonomy/01-glossary.md` — comprehensive definitions of all ~75 terms with examples and contextual relationships
3) **Logical Model Schema**: `/model/model.schema.yaml` (JSON-Schema in YAML)
4) **Examples**: `/model/examples/**/model.example.yaml` + `/tests/golden/**/*`
5) **Conformance**: `/model/checks/rules/*.yaml` + `/model/validators/validate.py`
6) **Docs**: `/docs/00-executive-summary.md`, `10-vision.md`, `20-scope-and-nfrs.md`, `30-architecture.md`, `40-governance-and-rfc.md`, `50-conformance-guide.md`, `60-how-to-author-patterns.md`, `70-how-to-model-systems.md`, `80-diagrams.md`, `90-faq.md`
7) **Release**: `/release/index.yaml` + `CHANGELOG.md` (v0.1.0), repository indexes and link-checks clean
8) **Readiness**: `/tests/ci.md` with clear CI steps and exit codes

## Quality Gates & Acceptance
- All YAML validates against schema; `validate.py` passes for all goldens; negative tests emit expected diagnostics.
- Cross-links resolve; no orphan UIDs; coverage matrix shows ≥85% planned coverage.
- Docs are consistent, actionable, and reference actual file paths and UIDs.
- Final bundle manifest lists every shipped file with checksum.

## Execution Notes
- At each task that writes files, **output the full file content** and a short commit message.
- When a task depends on earlier artifacts, **verify existence**; if missing, create the minimal viable version.
- Keep responses chunked per task to maintain clarity. If output exceeds limits, continue in next response with the next task number.

--- 

**Begin with Task 1.**
