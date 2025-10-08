# Meta‑Process: Creating a Formal Domain Taxonomy & Schema

> This document describes a **repeatable process** for building a formal taxonomy and logical model schema for any software engineering domain (e.g., Data Engineering, DDD, UX, QA, Data Science Pipelines, Real‑Time Systems). It focuses on the *process structure* and artifact flow rather than domain‑specific content.

---

## 1. Purpose

Establish a **formal, machine‑readable knowledge structure** for a domain, enabling:
- Precise shared language (taxonomy & glossary).
- Logical model schema for describing systems in YAML/JSON‑Schema.
- Patterns, anti‑patterns, and rules to validate conformance.
- Example systems, documentation, and tests.
- Reusability across tools, agents, and automation.

The result is a **versioned, structured repository** that can be iterated on collaboratively and programmatically.

---

## 2. Core Phases

### Phase 0 — Discovery & Ontology

**Goal:** Define the domain's concepts, boundaries, and structure.

**Key Activities:**
- Define the *vision*, *scope*, *non‑functional requirements*, and *personas*.
- Write a **glossary** with testable definitions for key concepts.
- Design a **taxonomy structure** (sections, categories, patterns, traits).
- Decide on **UID conventions**, versioning, and governance model.
- Create contribution templates and authoring guides.
- Establish the initial repo layout and conventions.

**Key Deliverables:**
- `docs/vision.md`, `docs/scope-and-nfrs.md`
- `taxonomy/glossary.md`
- `taxonomy/index.yaml` scaffold
- Governance policy and templates

---

### Phase 1 — Pattern and Concept Enumeration

**Goal:** Populate the taxonomy with *core patterns*, *anti‑patterns*, and *cross‑cutting concerns*.

**Key Activities:**
- Identify major categories (e.g., ingestion, transformation, governance — but domain‑specific).
- For each category, document patterns in a consistent YAML template.
- Add anti‑patterns highlighting common mistakes.
- Cross‑link related patterns and traits.
- Populate required fields: intent, context, problem, forces, solution, consequences, tradeoffs, applicability, known uses, checks, metrics.

**Key Deliverables:**
- Pattern files: `/taxonomy/patterns/<category>/*.yaml`
- Anti‑pattern files: `/taxonomy/anti-patterns/*.yaml`
- Updated `taxonomy/index.yaml`

---

### Phase 2 — Logical Model Schema Design

**Goal:** Design a **formal schema** to model real systems in the domain.

**Key Activities:**
- Define the logical structure of systems (e.g., domains → components → behaviors).
- Translate this structure into a **JSON‑Schema** (in YAML).
- Include `$defs` for reusable elements, enums, and references.
- Add extensibility via tags, traits, and `x-*` fields.
- Create minimal example instances.

**Key Deliverables:**
- `model/model.schema.yaml`
- `model/examples/<domain>/model.example.yaml`
- `model/examples/minimal.yaml`

---

### Phase 3 — Rule Definition & Conformance Checks

**Goal:** Define **rules** that enforce domain best practices using the schema + taxonomy.

**Key Activities:**
- Create rule packs in YAML, using selectors and assertions.
- Implement a validator script (e.g., Python) to evaluate rules against model instances.
- Write positive (golden) and negative examples for testing.
- Map patterns to required traits and checks.

**Key Deliverables:**
- `model/checks/rules/*.yaml`
- `model/validators/validate.py`
- `tests/data/*.yaml` (negative)
- `tests/golden/*.yaml` (positive)
- `docs/conformance-guide.md`

---

### Phase 4 — Expansion & Cross‑Cutting Concerns

**Goal:** Broaden coverage and refine taxonomy/schema.

**Key Activities:**
- Add advanced patterns, specialized subdomains, or lifecycle‑specific patterns.
- Introduce cross‑cutting concepts like governance, security, or cost depending on domain.
- Update glossary, index, coverage matrix.

**Key Deliverables:**
- Additional patterns and anti‑patterns
- Coverage matrix (patterns × concerns × examples)
- Extended glossary

---

### Phase 5 — Consolidation & Authoring Experience

**Goal:** Improve usability, visualization, and authoring flow.

**Key Activities:**
- Generate diagrams from YAML (PlantUML, Graphviz).
- Build pattern indexes (by traits, lifecycle, category).
- Consolidate fields and cross-links across all patterns.
- Add FAQs, quickstart, and authoring UX documentation.

**Key Deliverables:**
- `/docs/diagrams.md`
- `/tools/scripts/gen_diagrams.py`
- Pattern indexes
- `/docs/faq.md`, `/README.md` quickstart

---

### Phase 6 — Finalization & Release

**Goal:** Package the schema and taxonomy for release and long‑term use.

**Key Activities:**
- Perform full validation across examples.
- Ensure coverage and cross‑link integrity.
- Prepare release notes, manifest, and version tags.
- Define deprecation and migration policies.

**Key Deliverables:**
- `/release/index.yaml` manifest
- `CHANGELOG.md`
- `/docs/release-notes.md`
- `/docs/deprecation-policy.md`

---

## 3. Recommended Repository Layout

```
/taxonomy/
  glossary.md
  index.yaml
  patterns/<category>/*.yaml
  anti-patterns/*.yaml
/model/
  model.schema.yaml
  examples/**/*.yaml
  checks/rules/*.yaml
  validators/validate.py
/docs/
  vision.md
  scope-and-nfrs.md
  conformance-guide.md
  diagrams.md
  authoring-guides.md
/tests/
  golden/
  data/
  schemas/
/tools/
  scripts/
  linters/
release/
CHANGELOG.md
README.md
```

---

## 4. Execution Guidance for LLM Agents

When applying this process through an LLM Agent (e.g., Claude Code, Copilot Agent Mode):

1. **Instantiate this meta‑prompt** with the target domain name and domain‑specific subtopics.
2. Generate a *domain‑specific execution plan* by adapting the pattern categories and schema structure.
3. Execute tasks sequentially (or in batches), outputting each file completely.
4. Use schema validation and link checking at each milestone to ensure structural integrity.
5. Periodically consolidate, update coverage matrices, and version the work.

---

## 5. Reusability Across Domains

| Domain | Likely Pattern Categories | Logical Model Structure | Notable Cross‑Cutting Concerns |
|--------|-----------------------------|---------------------------|--------------------------------|
| DDD | entities, aggregates, repositories, policies | bounded contexts → aggregates → services | ubiquitous language, integration, versioning |
| UX | interaction patterns, layout, navigation | flows → screens → components | accessibility, responsiveness, localization |
| QA | test types, coverage, failure patterns | suites → tests → assertions | reproducibility, environment parity |
| Data Science | ingestion, modeling, training, serving | pipelines → stages → models | reproducibility, lineage, governance |
| Real‑Time Systems | event processing, scheduling, concurrency | actors → channels → schedulers | determinism, fault tolerance, timing guarantees |

---

## 6. Key Principles

- **Taxonomy first, schema second.** Concepts must be clear before formalizing structure.  
- **YAML all the way down.** Keep specs text‑based, versionable, agent‑friendly.  
- **Pattern consistency.** One template, many entries — easier to validate and maintain.  
- **Schema + Rules + Examples = Complete System.** Schema alone is not enough.  
- **Iterate and expand.** Start with core patterns, then broaden coverage in later phases.  
- **Cross‑link aggressively.** Traits, patterns, and rules should reference each other explicitly.

---

## 7. Outcome

By following this meta‑process, you get:
- A **formalized body of knowledge** for the domain.
- A **shared language** usable by humans and LLM agents.
- A **schema + rule system** for validation and generation.
- Reusable **documentation and structure** applicable to other domains.

This process can be directly instantiated via LLM agent prompts to bootstrap domain‑specific formalizations rapidly.
