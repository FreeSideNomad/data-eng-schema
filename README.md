# Data Engineering Taxonomy & Logical Model

A comprehensive, machine-readable catalog of data engineering patterns and a formal schema for modeling data systems holistically.

---

## Overview

This project provides:

1. **Taxonomy**: 45+ proven patterns and 8+ anti-patterns across ingestion, transformation, storage, serving, governance, observability, reliability, and cost optimization.
2. **Logical Model Schema**: A vendor-neutral YAML/JSON-Schema specification for describing data systems, pipelines, datasets, contracts, lineage, and governance.
3. **Conformance Framework**: Automated validation rules to enforce best practices and flag anti-patterns.
4. **Documentation & Examples**: Authoring guides, examples, and tooling for immediate adoption.

**Key Features**:
- **Tool-Agnostic**: Patterns work across Spark, Flink, dbt, Airflow, and other modern data stacks.
- **UID-Based**: Every entity has a unique identifier (e.g., `sys-order-processing`, `pat-cdc-outbox`).
- **Composable**: Patterns, checks, and traits can be combined to describe complex systems.
- **CI-Ready**: Validator runs in CI pipelines to enforce quality gates.
- **LLM-Friendly**: Structured for code generation and collaboration with AI agents.

---

## Quick Start

### 1. Browse the Taxonomy

Explore patterns by category:

```bash
cat taxonomy/02-taxonomy-index.yaml
```

Or browse individual patterns:

```bash
ls taxonomy/patterns/core/
ls taxonomy/patterns/ingestion/
```

### 2. Review Example Models

See realistic system models:

```bash
ls model/examples/
cat model/examples/retail/model.example.yaml
```

### 3. Validate a Model

Run the validator (Python required):

```bash
python model/validators/validate.py model/examples/retail/model.example.yaml
```

Expected output:
```
✅ Schema validation: PASS
✅ UID validation: PASS
✅ Cross-reference validation: PASS
✅ Conformance rules: PASS

Summary: 15 passes, 0 warnings, 0 errors
```

### 4. Create Your Own Model

Copy the minimal example and adapt:

```bash
cp model/model.example.min.yaml my-system.yaml
# Edit my-system.yaml
python model/validators/validate.py my-system.yaml
```

---

## Repository Structure

```
/taxonomy/
  00-overview.md              # Taxonomy purpose and structure
  01-glossary.md              # 50+ term definitions
  02-taxonomy-index.yaml      # Master catalog of patterns
  patterns/                   # Pattern YAML files by category
    core/
    ingestion/
    transformation/
    storage/
    serving/
    governance/
    observability/
    reliability/
    cost/
  anti-patterns/              # Anti-pattern YAML files
  references.md               # Citations and sources

/model/
  model.schema.yaml           # JSON-Schema for logical model
  model.example.min.yaml      # Minimal valid example
  examples/                   # Realistic end-to-end models
    retail/
    payments/
    iot/
    ml-features/
  checks/
    conformance-rules.md      # Rule philosophy
    rules/                    # Rule packs (YAML)
  validators/
    validate.py               # Validation CLI
    README.md                 # Validator usage

/docs/
  10-vision.md                # Problem statement, objectives, personas
  20-scope-and-nfrs.md        # Scope, assumptions, NFRs
  30-architecture.md          # System design
  40-governance-and-rfc.md    # UID scheme, versioning, RFC process
  50-conformance-guide.md     # How to interpret validation results (TBD)
  60-how-to-author-patterns.md # Pattern authoring guide
  70-how-to-model-systems.md  # System modeling walkthrough
  80-diagrams.md              # Diagram generation guide

/tests/
  schemas/                    # Schema validation tests
  data/                       # Test data (positive/negative cases)
  golden/                     # Golden example models
  ci.md                       # CI guidance (TBD)

/tools/
  makefile.md                 # Makefile targets
  scripts/                    # Utility scripts
  linters/                    # .editorconfig

CHANGELOG.md                  # Version history
README.md                     # This file
```

---

## Use Cases

### For Data Engineers

- **Design Guidance**: Browse patterns to solve common problems (CDC, SCD2, backfill, DLQ).
- **Formal Documentation**: Model your systems in YAML for lineage, governance, and knowledge transfer.
- **Validation**: Catch anti-patterns and missing best practices before production.

### For Data Architects

- **ADRs**: Reference patterns in Architecture Decision Records.
- **Standards Enforcement**: Use conformance rules in design reviews.
- **Technology Selection**: Compare patterns across tools (Spark vs. Flink, Delta vs. Iceberg).

### For Governance Leads

- **Automated Compliance**: Enforce retention, PII classification, and access controls via conformance rules.
- **Audit Trails**: Validate systems against governance policies in CI.

### For SREs & Observability Engineers

- **SLA Codification**: Define freshness, completeness, and drift checks in model YAML.
- **Pattern-Based Monitoring**: Apply observability patterns consistently across systems.

### For LLM Agents

- **Code Generation**: Generate pipeline definitions, schemas, and conformance checks from natural language requirements.
- **Pattern Selection**: Query taxonomy by tags to suggest appropriate patterns.
- **Validation**: Validate generated artifacts before presenting to engineers.

---

## Key Concepts

### UID Scheme

All entities use `{type_code}-{kebab-name}` format:

| Type Code | Entity         | Example                     |
|-----------|----------------|-----------------------------|
| `sys-`    | System         | `sys-order-processing`      |
| `pip-`    | Pipeline       | `pip-ingest-orders`         |
| `ds-`     | Dataset        | `ds-orders-silver`          |
| `pat-`    | Pattern        | `pat-cdc-outbox`            |
| `chk-`    | Check          | `chk-freshness-orders`      |

### Pattern Maturity

- **Foundational**: Core, widely applicable, low complexity (e.g., `pat-idempotent`).
- **Intermediate**: Requires infrastructure or expertise (e.g., `pat-scd-type2`).
- **Advanced**: Complex, niche, deep understanding required (e.g., `pat-outbox-cdc`).

### Conformance Rules

Rules enforce best practices. Example:

```yaml
- rule_id: rul-freshness-required
  description: All datasets must have a freshness check.
  severity: high
```

---

## Getting Started Guides

- **New to the Project?** Start with `/docs/10-vision.md` and `/taxonomy/00-overview.md`.
- **Want to Author Patterns?** Read `/docs/60-how-to-author-patterns.md`.
- **Want to Model a System?** Read `/docs/70-how-to-model-systems.md`.
- **Want to Contribute?** See `/docs/40-governance-and-rfc.md` for the RFC process.

---

## Installation & Dependencies

### Validator

```bash
cd model/validators
pip install -r requirements.txt  # (TBD: pyyaml, jsonschema, click)
```

### Diagram Generation (Optional)

```bash
# macOS
brew install graphviz plantuml

# Linux
sudo apt-get install graphviz plantuml
```

---

## Validation Examples

### Valid Model

```bash
python model/validators/validate.py model/examples/retail/model.example.yaml
# ✅ All checks pass
```

### Invalid Model (Missing Retention Policy)

```bash
python model/validators/validate.py model/examples/bad-example.yaml
# ❌ Conformance rule rul-retention-required: FAIL
# Dataset ds-customer-pii has no retention policy.
```

---

## Roadmap

- **M0 (Discovery)**: ✅ Taxonomy index, glossary, docs (Completed)
- **M1 (Schema)**: 🔄 Logical model schema + minimal instance (In Progress)
- **M2 (Rules)**: ⏳ Conformance rules + validator (Pending)
- **M3 (Coverage)**: ⏳ Expand examples & tests (Pending)
- **M4 (Docs)**: ⏳ Usage docs & diagrams (Pending)
- **M5 (Consolidation)**: ⏳ Unify, cross-link, finalize (Pending)
- **M6 (Readiness)**: ⏳ CI guidance, release notes (Pending)

---

## Contributing

We welcome contributions! Please:

1. Read `/docs/40-governance-and-rfc.md` for the RFC process.
2. Follow the UID scheme and versioning rules.
3. Submit PRs with new patterns, examples, or bug fixes.
4. Ensure all validations pass before submitting.

---

## License

TBD (Placeholder: MIT, Apache 2.0, or organization-specific license)

---

## Contact

- **Maintainers**: Data Platform Team
- **Issues**: [GitHub Issues](https://github.com/your-org/data-eng-schema/issues) (Placeholder)
- **Discussions**: [GitHub Discussions](https://github.com/your-org/data-eng-schema/discussions) (Placeholder)

---

**Version**: 0.1.0 (Draft)

**Last Updated**: 2025-10-08

---

## Quick Links

- [Vision & Objectives](/docs/10-vision.md)
- [Scope & NFRs](/docs/20-scope-and-nfrs.md)
- [Taxonomy Index](/taxonomy/02-taxonomy-index.yaml)
- [Glossary](/taxonomy/01-glossary.md)
- [How to Model Systems](/docs/70-how-to-model-systems.md)
- [How to Author Patterns](/docs/60-how-to-author-patterns.md)
- [Governance & RFC](/docs/40-governance-and-rfc.md)
