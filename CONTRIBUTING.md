# Contributing to Data Engineering Taxonomy & Logical Model

Thank you for your interest in contributing! This guide will help you add patterns, conformance rules, glossary terms, and system models to the project.

---

## Table of Contents

- [Quick Links](#quick-links)
- [Getting Started](#getting-started)
- [How to Add a Pattern](#how-to-add-a-pattern)
- [How to Add a Conformance Rule](#how-to-add-a-conformance-rule)
- [How to Add Glossary Terms](#how-to-add-glossary-terms)
- [Code Style & Naming Conventions](#code-style--naming-conventions)
- [Testing Requirements](#testing-requirements)
- [Documentation Requirements](#documentation-requirements)
- [PR Submission Process](#pr-submission-process)
- [RFC Process for Major Changes](#rfc-process-for-major-changes)

---

## Quick Links

- **Vision & Objectives**: [/docs/10-vision.md](/docs/10-vision.md)
- **Governance & UID Scheme**: [/docs/40-governance-and-rfc.md](/docs/40-governance-and-rfc.md)
- **Pattern Authoring Guide**: [/docs/60-how-to-author-patterns.md](/docs/60-how-to-author-patterns.md)
- **System Modeling Guide**: [/docs/70-how-to-model-systems.md](/docs/70-how-to-model-systems.md)
- **Conformance Guide**: [/docs/50-conformance-guide.md](/docs/50-conformance-guide.md)
- **Quick Reference**: [/docs/quick-reference.md](/docs/quick-reference.md)
- **Test Suite Docs**: [/tests/README.md](/tests/README.md)

---

## Getting Started

### Prerequisites

1. **Read the documentation**:
   - Start with [/docs/10-vision.md](/docs/10-vision.md) for project overview
   - Review [/taxonomy/00-overview.md](/taxonomy/00-overview.md) for taxonomy structure
   - Understand [/docs/40-governance-and-rfc.md](/docs/40-governance-and-rfc.md) for UID scheme

2. **Install dependencies**:
   ```bash
   cd model/validators
   pip install -r requirements.txt
   ```

3. **Familiarize yourself with existing patterns**:
   ```bash
   # Browse pattern catalog
   cat taxonomy/02-taxonomy-index.yaml

   # Explore patterns by category
   ls taxonomy/patterns/ingestion/
   ls taxonomy/patterns/transformation/
   ```

---

## How to Add a Pattern

Patterns are reusable solutions to recurring data engineering problems. Follow these steps to contribute a new pattern.

### Step 1: Check for Duplicates

Before creating a pattern, verify it doesn't already exist:

```bash
# Search taxonomy index
grep -i "your-pattern-name" taxonomy/02-taxonomy-index.yaml

# Search pattern files
grep -r "your-pattern-concept" taxonomy/patterns/
```

### Step 2: Choose Pattern Category

Patterns belong to one of these categories:

| Category        | Description                                | Example Patterns           |
|-----------------|--------------------------------------------|-----------------------------|
| `core`          | Fundamental, cross-cutting concepts        | `pat-idempotent`, `pat-retryable` |
| `ingestion`     | Data acquisition patterns                  | `pat-cdc-log-based`, `pat-full-refresh` |
| `transformation`| Data processing patterns                   | `pat-scd-type2`, `pat-dedupe` |
| `storage`       | Storage and table design patterns         | `pat-medallion-lakehouse`, `pat-partitioning` |
| `serving`       | Data serving and access patterns          | `pat-api-facade`, `pat-reverse-etl` |
| `governance`    | Data governance and compliance            | `pat-pii-masking`, `pat-retention-policy` |
| `observability` | Monitoring and data quality               | `pat-freshness-check`, `pat-drift-detection` |
| `reliability`   | Fault tolerance and recovery              | `pat-dlq`, `pat-exactly-once` |
| `cost`          | Cost optimization                          | `pat-auto-stop`, `pat-spot-instances` |

### Step 3: Create Pattern File

1. **Assign a UID**: Must follow `pat-{kebab-case-name}` format
   - Example: `pat-outbox-cdc`, `pat-windowed-aggregation`
   - Must be globally unique

2. **Copy template**:
   ```bash
   cp taxonomy/patterns/_template.yaml taxonomy/patterns/{category}/{your-pattern}.yaml
   ```

3. **Fill in required fields**:
   ```yaml
   ---
   uid: pat-your-pattern
   name: Human-Readable Pattern Name
   category: core|ingestion|transformation|storage|serving|governance|observability|reliability|cost
   version: 0.1.0
   status: draft
   maturity: foundational|intermediate|advanced
   tags: [tag1, tag2, tag3]
   ---

   intent: |
     What does this pattern achieve? (1-2 sentences)

   context: |
     When and where is this pattern applicable? (1-2 paragraphs)

   problem: |
     What specific challenge does this pattern address? (1-2 paragraphs)

   forces:
     - Constraint or consideration 1
     - Constraint or consideration 2

   solution: |
     Core mechanism and approach (2-3 paragraphs)

   structure:
     - Component A
     - Component B interacts with A

   consequences:
     benefits:
       - Benefit 1
       - Benefit 2
     drawbacks:
       - Drawback 1
       - Drawback 2

   applicability:
     use_when:
       - Scenario 1
       - Scenario 2
     avoid_when:
       - Scenario 3
       - Scenario 4

   tradeoffs:
     - latency: high|medium|low
     - complexity: high|medium|low
     - reliability: high|medium|low
     - cost: high|medium|low

   required_traits:
     - pat-idempotent  # UIDs of related patterns

   must_have_checks:
     - chk-freshness  # UIDs of required checks

   metrics_to_watch:
     - metric_name_1
     - metric_name_2

   known_uses:
     - context: Real-world example 1
       outcome: Result achieved
     - context: Real-world example 2
       outcome: Result achieved

   related_patterns:
     - uid: pat-other-pattern
       relationship: alternative|complements|solves|extends

   references:
     - title: Reference Title
       url: https://example.com
       relevance: Why this reference is useful
   ```

### Step 4: Update Taxonomy Index

Add your pattern to `/taxonomy/02-taxonomy-index.yaml`:

```yaml
patterns:
  {category}:
    - uid: pat-your-pattern
      name: Your Pattern Name
      status: draft
      maturity: foundational|intermediate|advanced
      tags: [tag1, tag2, tag3]
      file: patterns/{category}/your-pattern.yaml
```

### Step 5: Validate

```bash
# Validate pattern file
python model/validators/validate.py --model taxonomy/patterns/{category}/{your-pattern}.yaml

# Check UID uniqueness
grep -r "pat-your-pattern" taxonomy/
```

### Step 6: Add Example (Recommended)

Create a minimal model demonstrating your pattern in `/model/examples/`:

```yaml
# /model/examples/your-pattern-demo/model.example.yaml
system:
  id: sys-your-pattern-demo
  name: Your Pattern Demo
  version: 0.1.0

pipelines:
  - id: pip-demo
    name: Demo Pipeline
    mode: batch
    stages:
      - id: stg-demo
        name: Demo Stage
        type: transform
        uses_patterns:
          - pat-your-pattern
```

### Step 7: Update CHANGELOG

Add entry to `CHANGELOG.md`:

```markdown
### Added
- Pattern `pat-your-pattern`: {One-sentence description}
```

---

## How to Add a Conformance Rule

Conformance rules enforce best practices and organizational standards. See [/model/checks/conformance-rules.md](/model/checks/conformance-rules.md) for philosophy.

### Step 1: Identify the Need

- What problem does this rule solve?
- Which entities does it apply to? (pipelines, datasets, contracts, etc.)
- What severity? (error, warning, info)

### Step 2: Choose Rule Pack

Rules are organized in `/model/checks/rules/`:

| Rule Pack          | Purpose                                      | File                |
|--------------------|----------------------------------------------|---------------------|
| Reliability        | Idempotency, DLQ, exactly-once               | `reliability.yaml`  |
| Governance         | Retention, PII classification, contracts     | `governance.yaml`   |
| Observability      | Freshness, completeness, drift               | `observability.yaml`|
| Contracts          | Schema evolution, SLA enforcement            | `contracts.yaml`    |
| Patterns           | Pattern-specific checks                      | `patterns.yaml`     |
| Custom             | Organization-specific rules                  | `custom.yaml`       |

### Step 3: Define the Rule

Add to appropriate rule pack YAML file:

```yaml
rules:
  - id: rul-your-rule-unique-id
    name: Human-Readable Rule Name
    description: |
      What this rule checks and why it matters.
      Be specific and provide context.

    severity: error|warning|info
    enabled: true

    selector:
      type: pipeline|dataset|contract|check|stage
      conditions:
        - field: mode
          equals: streaming
        # OR
        - field: classification
          equals: pii

    assertions:
      - type: field_exists
        path: governance.retention
        # OR
      - type: field_contains
        path: traits
        value: idempotent
      # OR
      - type: related_exists
        entity: check
        where:
          dataset: $dataset_id
          type: freshness

    message: |
      {entity_type} {entity_id}: Specific error message

      Explanation: Why this is a problem

      Remediation: Step-by-step fix

      Example:
        {code_example}

    autofix:
      suggestion: |
        Add this to your model:
        {suggested_fix}
```

### Step 4: Create Test Cases

1. **Create failing test** (`tests/data/bad-*.yaml`):
   ```yaml
   # tests/data/bad-your-rule.yaml
   # This model SHOULD FAIL your rule
   system:
     id: sys-test-bad-your-rule
     # ... model that violates the rule
   ```

2. **Update passing test** (`tests/golden/*.yaml`):
   - Ensure golden examples satisfy your rule

### Step 5: Validate

```bash
# Test rule on failing example (expect failure)
python model/validators/validate.py --model tests/data/bad-your-rule.yaml

# Test rule on passing example (expect success)
python model/validators/validate.py --model tests/golden/retail.yaml --strict
```

### Step 6: Document in Conformance Guide

Add remediation example to `/docs/50-conformance-guide.md`:

```markdown
### Rule: {rule-name} (`rul-your-rule-id`)

**Severity:** ERROR|WARNING|INFO

**Problem:** Description of what triggers this rule

**Example Violation:**
{code_block_showing_violation}

**Remediation:**
{code_block_showing_fix}

**See Also:** Related patterns, docs, references
```

---

## How to Add Glossary Terms

Glossary terms provide standard definitions for data engineering concepts.

### Step 1: Check for Duplicates

```bash
# Search glossary
grep -i "your-term" taxonomy/01-glossary.md
```

### Step 2: Add Definition

Edit `/taxonomy/01-glossary.md` and add under appropriate letter section:

```markdown
### Your Term Name

**Definition:** Clear, concise definition in 1-2 sentences. Avoid jargon; define the term as if explaining to someone new to the concept.

**Examples:**
- Real-world example 1 (concrete, specific)
- Real-world example 2 (different context)
- Real-world example 3 (edge case or variation)

**Context:** How this term relates to other concepts. Related to **pattern-name**, **other-term**. Contrast with **opposite-term**.

**Pattern References:** `pat-related-pattern-1`, `pat-related-pattern-2` (if applicable)

**Model Schema:** How this term is represented in model YAML (e.g., field name, enum value, section). Example: `mode: streaming` or `classification: pii`.

---
```

### Template Structure

- **Definition**: What is it? (1-2 sentences, no examples)
- **Examples**: 3 concrete, diverse examples
- **Context**: How it relates to other terms and patterns
- **Pattern References**: UIDs of related patterns (optional)
- **Model Schema**: How to use in YAML models (optional)

### Step 3: Cross-Reference

Update related sections:
- Add term to pattern `references` if applicable
- Link from related glossary terms
- Update `README.md` if introducing a new category

---

## Code Style & Naming Conventions

### UID Format Rules

All entity IDs MUST follow `{type-code}-{kebab-case-name}` format:

| Entity Type     | Type Code | Pattern              | Example                    |
|-----------------|-----------|----------------------|----------------------------|
| System          | `sys-`    | `^sys-[a-z0-9-]+$`   | `sys-order-processing`     |
| Domain          | `dom-`    | `^dom-[a-z0-9-]+$`   | `dom-payments`             |
| Pipeline        | `pip-`    | `^pip-[a-z0-9-]+$`   | `pip-ingest-orders`        |
| Stage           | `stg-`    | `^stg-[a-z0-9-]+$`   | `stg-cdc-capture`          |
| Transform       | `trf-`    | `^trf-[a-z0-9-]+$`   | `trf-dedupe-orders`        |
| Dataset         | `ds-`     | `^ds-[a-z0-9-]+$`    | `ds-orders-silver`         |
| Check           | `chk-`    | `^chk-[a-z0-9-]+$`   | `chk-freshness-orders`     |
| Pattern         | `pat-`    | `^pat-[a-z0-9-]+$`   | `pat-cdc-outbox`           |
| Anti-Pattern    | `apn-`    | `^apn-[a-z0-9-]+$`   | `apn-dual-write`           |
| Contract        | `ctr-`    | `^ctr-[a-z0-9-]+$`   | `ctr-orders-v1`            |
| Conformance Rule| `rul-`    | `^rul-[a-z0-9-]+$`   | `rul-retention-required`   |

**Rules**:
- **Lowercase only**: `pip-ingest-orders` ✅ | `PIP-Ingest-Orders` ❌
- **Hyphens for word separation**: `pat-scd-type2` ✅ | `pat_scd_type2` ❌
- **No special characters**: `ds-orders-v1` ✅ | `ds-orders@v1` ❌
- **Descriptive but concise**: `pat-exactly-once-delivery` ✅ | `pat-eod` ❌

### YAML Formatting

- **Indentation**: 2 spaces (no tabs)
- **String values**: Use plain strings when possible; quote when necessary
- **Arrays**: Use block style for readability
  ```yaml
  # Good
  tags:
    - streaming
    - real-time
    - kafka

  # Avoid (unless single item)
  tags: [streaming, real-time, kafka]
  ```
- **Multiline strings**: Use `|` for literal blocks, `>` for folded
  ```yaml
  description: |
    This is a multi-line description.
    Each line is preserved.
  ```

### File Naming

- **Pattern files**: `{kebab-case-name}.yaml` (matches UID without prefix)
  - `pat-cdc-outbox` → `/taxonomy/patterns/ingestion/cdc-outbox.yaml`
- **Test files**: `bad-{violation-description}.yaml` or `good-{scenario}.yaml`
  - `/tests/data/bad-missing-retention.yaml`
  - `/tests/golden/retail.yaml`
- **Documentation**: `{number}-{kebab-case-title}.md`
  - `/docs/60-how-to-author-patterns.md`

### Version Format

Use **Semantic Versioning** (SemVer):

```
MAJOR.MINOR.PATCH
```

- **MAJOR**: Breaking changes (remove fields, change UID format)
- **MINOR**: New features (add patterns, optional fields)
- **PATCH**: Bug fixes (typos, clarifications)

All files include version front-matter:

```yaml
---
version: 0.1.0
status: draft|review|final
last_updated: YYYY-MM-DD
---
```

---

## Testing Requirements

### Before Submitting PR

All contributions MUST pass validation:

```bash
# Validate pattern file
python model/validators/validate.py --model taxonomy/patterns/{category}/{your-pattern}.yaml

# Validate example model
python model/validators/validate.py --model model/examples/{your-example}/model.example.yaml --strict

# Run full test suite
python tools/scripts/run_all_validations.py
```

### Test Coverage Requirements

| Contribution Type       | Required Tests                                                     |
|-------------------------|--------------------------------------------------------------------|
| **New Pattern**         | 1+ example model demonstrating usage                               |
| **New Conformance Rule**| 1 failing test (`bad-*.yaml`) + update 1 passing test (`golden/`) |
| **Schema Change**       | Update all affected examples + validation tests                    |
| **New Example Model**   | Must pass all conformance rules in strict mode                     |

### Test Types

1. **Example Tests** (`/model/examples/*.yaml`): Should pass all validations
2. **Golden Tests** (`/tests/golden/*.yaml`): Known-good regression tests
3. **Negative Tests** (`/tests/data/bad-*.yaml`): Should fail specific rules

See [/tests/README.md](/tests/README.md) for complete test suite documentation.

---

## Documentation Requirements

### For New Patterns

- [ ] Pattern YAML file with all required sections
- [ ] Entry in `/taxonomy/02-taxonomy-index.yaml`
- [ ] At least one example in `/model/examples/`
- [ ] Glossary entries for new terms (if any)
- [ ] CHANGELOG entry

### For New Conformance Rules

- [ ] Rule definition in appropriate rule pack
- [ ] Test case in `/tests/data/bad-*.yaml`
- [ ] Remediation example in `/docs/50-conformance-guide.md`
- [ ] CHANGELOG entry

### For New Example Models

- [ ] Complete model with all required sections
- [ ] Inline documentation (comments explaining choices)
- [ ] README in example directory explaining scenario
- [ ] Passes validation with `--strict` flag

### Documentation Style

- **Be specific**: Use concrete examples, not abstract descriptions
- **Be actionable**: Provide clear remediation steps
- **Be concise**: Respect reader's time; avoid unnecessary verbosity
- **Cross-reference**: Link to related patterns, docs, and examples
- **Use examples**: Show, don't just tell

---

## PR Submission Process

### 1. Before Opening PR

**Checklist**:
- [ ] Code follows UID and naming conventions
- [ ] All validations pass (`python model/validators/validate.py --strict`)
- [ ] Tests added/updated as needed
- [ ] Documentation updated (glossary, conformance guide, etc.)
- [ ] CHANGELOG.md updated
- [ ] No sensitive data (credentials, PII) in examples

### 2. Create PR

**Title Format**:
- `feat: Add pattern pat-{name}` (new pattern)
- `feat: Add conformance rule rul-{name}` (new rule)
- `fix: Correct validation logic for {issue}` (bug fix)
- `docs: Update {doc-name}` (documentation)
- `test: Add test for {scenario}` (test only)

**Description Template**:
```markdown
## Summary
Brief description of changes (1-2 sentences)

## Type of Change
- [ ] New pattern
- [ ] New conformance rule
- [ ] Bug fix
- [ ] Documentation
- [ ] Test coverage
- [ ] Example model

## Related Issues
Fixes #{issue_number}

## Checklist
- [ ] Follows UID conventions
- [ ] Passes validation (`--strict`)
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] CHANGELOG updated
- [ ] No breaking changes (or RFC filed if breaking)

## Testing
Describe how you tested this change:
```bash
python model/validators/validate.py --model {file} --strict
```
```

### 3. Review Process

**Review Gates**:

1. **Automated Checks** (CI):
   - Schema validation
   - UID format validation
   - Cross-reference validation
   - Conformance rules
   - Test suite

2. **Peer Review**:
   - 1+ approvals from maintainers
   - Pattern clarity and applicability
   - Documentation completeness
   - No unresolved comments

3. **Final Approval**:
   - Governance lead (for schema/breaking changes)
   - Pattern maintainer (for new patterns)

**Response Times**:
- Initial review: 2-3 business days
- Follow-up reviews: 1-2 business days

### 4. After Merge

- PR merged to `main`
- Status updated (`draft` → `review` → `final`)
- Version incremented as appropriate
- Release notes updated (if part of upcoming release)

---

## RFC Process for Major Changes

For significant changes, file an RFC before implementation.

### When to File RFC

- Adding new pattern category
- Changing logical model schema (new entity types, required fields)
- Modifying UID scheme rules
- Breaking changes to existing APIs
- Deprecating widely-used patterns

### RFC Workflow

1. **Create RFC**:
   ```bash
   cp docs/rfcs/rfc-template.md docs/rfcs/rfc-NNNN-{title}.md
   ```

2. **Fill in template**:
   ```markdown
   ---
   rfc: rfc-NNNN
   title: Brief Title
   status: draft
   authors: [name1, name2]
   created: YYYY-MM-DD
   ---

   # RFC-NNNN: Title

   ## Problem Statement
   What problem are we solving?

   ## Proposed Solution
   Detailed description of the change.

   ## Alternatives Considered
   What other approaches were evaluated?

   ## Impact Analysis
   - Who is affected?
   - Breaking changes?
   - Migration effort?

   ## Migration Plan
   Step-by-step guide for users to adapt.
   ```

3. **Open PR for discussion**:
   - Tag stakeholders
   - Allow 1-2 weeks for feedback
   - Address comments and iterate

4. **Decision**:
   - **Accepted**: Merge RFC, proceed with implementation
   - **Rejected**: Close with rationale
   - **Deferred**: Table for future

5. **Implementation**:
   - Create implementation PR referencing RFC
   - Update CHANGELOG with RFC summary

See [/docs/40-governance-and-rfc.md](/docs/40-governance-and-rfc.md) for complete RFC process.

---

## Getting Help

**Resources**:
- **Documentation**: [/docs/](/docs/)
- **FAQ**: [/docs/90-faq.md](/docs/90-faq.md)
- **Quick Reference**: [/docs/quick-reference.md](/docs/quick-reference.md)
- **Examples**: [/model/examples/](/model/examples/)

**Community**:
- GitHub Issues: [Report bugs or request features](https://github.com/your-org/data-eng-schema/issues)
- GitHub Discussions: [Ask questions, share ideas](https://github.com/your-org/data-eng-schema/discussions)
- Internal Slack: #data-platform

**Maintainers**:
- Data Platform Team
- Pattern Library Maintainers
- Governance Leads

---

## Code of Conduct

- Be respectful and professional
- Provide constructive feedback
- Assume good intent
- Focus on technical merit
- Welcome diverse perspectives

---

## License

By contributing, you agree that your contributions will be licensed under the same license as the project (see [LICENSE](LICENSE)).

---

**Thank you for contributing to the Data Engineering Taxonomy!**

For quick reference, see [/docs/quick-reference.md](/docs/quick-reference.md).
