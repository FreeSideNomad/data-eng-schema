# Data Engineering Taxonomy & Logical Model

A comprehensive, machine-readable catalog of data engineering patterns and a formal schema for modeling data systems holistically.

---

## Overview

This project provides:

1. **Taxonomy**: 65 proven patterns and 13 anti-patterns across ingestion, transformation, storage, serving, governance, observability, reliability, and cost optimization.
2. **Logical Model Schema**: A vendor-neutral YAML/JSON-Schema specification for describing data systems, pipelines, datasets, contracts, lineage, and governance.
3. **Conformance Framework**: Automated validator with 55+ rules across 6 rule packs to enforce best practices and flag anti-patterns.
4. **Documentation & Examples**: Authoring guides, 4 realistic examples, conformance guide, FAQ, and production-ready tooling.

**Key Features**:
- **Tool-Agnostic**: Patterns work across Spark, Flink, dbt, Airflow, and other modern data stacks.
- **UID-Based**: Every entity has a unique identifier (e.g., `sys-order-processing`, `pat-cdc-outbox`).
- **Composable**: Patterns, checks, and traits can be combined to describe complex systems.
- **CI-Ready**: Validator runs in CI pipelines to enforce quality gates.
- **LLM-Friendly**: Structured for code generation and collaboration with AI agents.

---

## Quick Start

### Get Started in 5 Minutes

```bash
# 1. Install validator dependencies
cd model/validators
pip install -r requirements.txt

# 2. Validate an example model
python validate.py --model ../examples/retail/model.example.yaml

# Expected output:
# ✅ Schema validation: PASS
# ✅ UID validation: PASS
# ✅ Cross-reference validation: PASS
# ✅ Conformance rules: PASS (47 rules evaluated)
#
# Summary: 15 passes, 0 warnings, 0 errors
```

### Quick Start Steps

**1. Browse the Taxonomy**

Explore 65+ patterns across 9 categories:

```bash
# View pattern catalog
cat taxonomy/02-taxonomy-index.yaml

# Browse patterns by category
ls taxonomy/patterns/ingestion/
ls taxonomy/patterns/transformation/
ls taxonomy/patterns/storage/

# Search for specific patterns
grep -r "cdc" taxonomy/patterns/
grep -r "streaming" taxonomy/patterns/
```

**2. Review Example Models**

See realistic end-to-end system models:

```bash
# List all examples
ls model/examples/

# View retail e-commerce example (medallion architecture, CDC, SCD Type 2)
cat model/examples/retail/model.example.yaml

# View payments example (exactly-once, outbox pattern, compliance)
cat model/examples/payments/model.example.yaml

# View IoT example (streaming, watermarking, windowing)
cat model/examples/iot/model.example.yaml
```

**3. Validate Models**

Run the validator with multiple output formats:

```bash
# Basic validation
python model/validators/validate.py --model ../examples/retail/model.example.yaml

# Strict mode (treat warnings as errors)
python model/validators/validate.py --model my-model.yaml --strict

# JSON output for CI/CD integration
python model/validators/validate.py --model my-model.yaml --output json

# JUnit XML for test reporting
python model/validators/validate.py --model my-model.yaml --output junit > results.xml
```

**4. Create Your Own Model**

Copy the minimal template and customize:

```bash
# Copy template
cp model/model.example.min.yaml my-system.yaml

# Edit model (add domains, pipelines, datasets)
# See /docs/70-how-to-model-systems.md for walkthrough

# Validate your model
python model/validators/validate.py --model my-system.yaml --strict

# Fix any violations
# See /docs/50-conformance-guide.md for remediation examples
```

### Validation Commands Reference

| Command | Purpose | Exit Code |
|---------|---------|-----------|
| `python validate.py --model model.yaml` | Basic validation | 0=pass, 1=error, 2=warning |
| `python validate.py --model model.yaml --strict` | Fail on warnings | 0=pass, 1=fail |
| `python validate.py --model model.yaml --output json` | JSON output for CI | Same |
| `python validate.py --model model.yaml --output junit` | JUnit XML for reporting | Same |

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

## v0.2.0 Highlights

**NEW in this release:**

- **Enhanced Glossary**: 76 terms (up from 50) with examples, context, and pattern cross-references
- **65 Patterns + 13 Anti-Patterns**: 20 new advanced patterns across all categories
- **Fully Functional Validator**: JSON Schema validation, UID checking, cross-reference resolution, 55+ conformance rules
- **Production-Ready Conformance Framework**: 6 rule packs (reliability, governance, observability, contracts, patterns, custom)
- **Comprehensive Documentation**: Conformance guide with 8 common violations and remediation examples
- **CI/CD Ready**: Multiple output formats (text, JSON, JUnit XML), proper exit codes, strict mode

**See**: [CHANGELOG.md](CHANGELOG.md) for full v0.2.0 release notes

---

## Troubleshooting

### Common Issues

#### Issue: "jsonschema library not installed"

**Solution:**

```bash
cd model/validators
pip install jsonschema
```

Without `jsonschema`, JSON Schema validation is skipped (only conformance rules run).

---

#### Issue: Validation fails with "Invalid UID format"

**Solution:** Ensure all entity IDs follow `{type-code}-{kebab-name}` format:

```yaml
# ❌ WRONG
pipelines:
  - id: Ingest_Orders       # Capital letters not allowed
  - id: pip_ingest_orders   # Underscores not allowed
  - id: ingest-orders       # Missing prefix

# ✅ CORRECT
pipelines:
  - id: pip-ingest-orders   # Lowercase, kebab-case, with pip- prefix
```

**UID Type Codes:**
- `sys-*` — System
- `dom-*` — Domain
- `pip-*` — Pipeline
- `stg-*` — Stage
- `ds-*` — Dataset
- `chk-*` — Check
- `ctr-*` — Contract

**See**: `/docs/40-governance-and-rfc.md` for complete UID scheme

---

#### Issue: "Cross-reference resolution failed"

**Solution:** Check that all referenced UIDs exist:

```yaml
# ❌ WRONG
stages:
  - id: stg-transform
    inputs: [ds-orders-unknown]  # This dataset doesn't exist!

# ✅ CORRECT
datasets:
  - id: ds-orders-bronze  # Define dataset first

stages:
  - id: stg-transform
    inputs: [ds-orders-bronze]  # Reference existing dataset
```

**Debug:**

```bash
# Verbose output shows which references are broken
python model/validators/validate.py --model model.yaml --output json | jq .
```

---

#### Issue: Validation warnings in CI fail the build

**Solution:** Choose one of these approaches:

**Option 1: Non-Strict Mode** (warnings don't fail build)

```bash
python validate.py --model model.yaml  # Exit code 2 (warning) is non-fatal
```

**Option 2: Fix Warnings** (recommended)

```bash
# See conformance guide for remediation
cat docs/50-conformance-guide.md

# Common fixes:
# - Add retention policies to PII datasets
# - Add DLQ config to streaming stages
# - Add freshness checks to near-real-time datasets
```

**Option 3: Disable Specific Rule**

```yaml
# /model/checks/rules/custom.yaml
rules:
  - id: rul-problematic-rule
    enabled: false  # Temporarily disable
```

---

#### Issue: "Module not found" errors

**Solution:** Ensure you're running from correct directory:

```bash
# Validator expects to be run from /model/validators/ directory
cd /path/to/repo/model/validators
python validate.py --model ../examples/retail/model.example.yaml

# Or use absolute paths
python /path/to/repo/model/validators/validate.py \
  --model /path/to/repo/model/examples/retail/model.example.yaml
```

---

#### Issue: Need help or found a bug?

**Resources:**

1. **Documentation**:
   - [FAQ](/docs/90-faq.md) — 15+ common questions and answers
   - [Conformance Guide](/docs/50-conformance-guide.md) — Validation troubleshooting
   - [Modeling Guide](/docs/70-how-to-model-systems.md) — Step-by-step walkthrough
   - [Glossary](/taxonomy/01-glossary.md) — 76 term definitions

2. **Examples**:
   - `/model/examples/retail/` — E-commerce example
   - `/model/examples/payments/` — Payments processing
   - `/model/examples/iot/` — Streaming IoT
   - `/model/examples/ml-features/` — ML feature engineering

3. **Community**:
   - [GitHub Issues](https://github.com/your-org/data-eng-schema/issues) (Placeholder)
   - [GitHub Discussions](https://github.com/your-org/data-eng-schema/discussions) (Placeholder)
   - Internal Slack: #data-platform

---

## Roadmap

- **M0 (Discovery)**: ✅ Taxonomy index, glossary, docs (Completed)
- **M1 (Schema)**: ✅ Logical model schema + minimal instance (Completed)
- **M2 (Rules)**: ✅ Conformance rules + validator (Completed)
- **M3 (Coverage)**: 🔄 Expand examples & tests (In Progress)
- **M4 (Docs)**: 🔄 Usage docs & diagrams (In Progress)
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

**Version**: 0.2.0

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
