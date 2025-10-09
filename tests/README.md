---
version: 0.1.0
status: final
owners: [data-platform-team]
last_updated: 2025-10-08
---

# Test Suite Documentation — Data Engineering Taxonomy

Comprehensive testing framework for validating patterns, models, and conformance rules.

---

## Table of Contents

- [Overview](#overview)
- [Test Types](#test-types)
- [How to Run Tests](#how-to-run-tests)
- [How to Add New Tests](#how-to-add-new-tests)
- [Test Coverage Summary](#test-coverage-summary)
- [CI Integration](#ci-integration)
- [Troubleshooting](#troubleshooting)

---

## Overview

The test suite validates three critical aspects:

1. **Schema Compliance**: Models conform to `/model/model.schema.yaml` (JSON Schema)
2. **Conformance Rules**: Models follow best practices defined in `/model/checks/rules/*.yaml`
3. **Pattern References**: All pattern UIDs resolve to valid taxonomy entries

### Test Philosophy

- **Golden Tests**: Known-good examples that MUST pass all validations (regression prevention)
- **Example Tests**: Realistic scenarios demonstrating patterns (should pass all checks)
- **Negative Tests**: Intentionally broken models that MUST fail specific rules (validator correctness)

---

## Test Types

### 1. Golden Tests (`/tests/golden/`)

**Purpose**: Canonical examples representing best practices and serving as regression tests.

**Location**: `/tests/golden/*.yaml`

**Examples**:
- `retail.yaml` — E-commerce medallion architecture with CDC, SCD Type 2, governance
- `payments.yaml` — Payment processing with exactly-once, outbox pattern, compliance
- `iot.yaml` — IoT streaming with watermarking, windowing, late arrival handling

**Requirements**:
- MUST pass JSON Schema validation
- MUST pass ALL conformance rules (strict mode)
- MUST have complete metadata (contracts, checks, governance)
- MUST demonstrate realistic patterns and use cases

**How to validate**:
```bash
python model/validators/validate.py \
  --model tests/golden/retail.yaml \
  --strict
```

**Expected result**: ✅ All checks pass, exit code 0

---

### 2. Example Tests (`/model/examples/`)

**Purpose**: Realistic end-to-end system models demonstrating patterns in context.

**Location**: `/model/examples/{scenario}/model.example.yaml`

**Examples**:
- `/model/examples/retail/` — E-commerce order processing
- `/model/examples/payments/` — Payment gateway integration
- `/model/examples/iot/` — IoT sensor data pipeline
- `/model/examples/ml-features/` — ML feature store

**Requirements**:
- MUST pass JSON Schema validation
- SHOULD pass all conformance rules (warnings allowed, but minimal)
- MUST include inline documentation (comments explaining design choices)
- MUST have accompanying README explaining scenario

**How to validate**:
```bash
# All examples
for f in model/examples/*/model.example.yaml; do
  python model/validators/validate.py --model "$f"
done

# Single example (strict mode)
python model/validators/validate.py \
  --model model/examples/retail/model.example.yaml \
  --strict
```

**Expected result**: ✅ Pass with minimal or no warnings

---

### 3. Negative Tests (`/tests/data/bad-*.yaml`)

**Purpose**: Verify validator correctly detects specific violations.

**Location**: `/tests/data/bad-{violation}.yaml`

**Examples**:
- `bad-missing-retention.yaml` — PII dataset without retention policy (governance violation)
- `bad-non-idempotent-stream.yaml` — Streaming pipeline without idempotent patterns (reliability violation)
- `bad-missing-contract.yaml` — Published dataset without contract (contract violation)
- `bad-missing-freshness.yaml` — Dataset with SLA but no freshness check (observability violation)

**Requirements**:
- MUST fail specific conformance rule(s)
- MUST include comments explaining the violation
- File name MUST describe the violation (`bad-{issue}.yaml`)
- SHOULD be minimal (only include fields needed to trigger violation)

**How to validate**:
```bash
# Expect failure (non-zero exit code)
python model/validators/validate.py \
  --model tests/data/bad-missing-retention.yaml

# Verify specific rule triggers
python model/validators/validate.py \
  --model tests/data/bad-missing-retention.yaml \
  --output json | jq '.errors[] | select(.rule_id == "rul-retention-required")'
```

**Expected result**: ❌ Fail with specific error, non-zero exit code

---

### 4. Schema Tests (`/tests/schemas/`)

**Purpose**: Test JSON Schema features (references, patterns, constraints).

**Location**: `/tests/schemas/*.yaml`

**Examples**:
- `schema-roundtrip.yaml` — Validates all schema features work together

**Requirements**:
- MUST exercise all schema constructs
- MUST validate against `/model/model.schema.yaml`

**How to validate**:
```bash
python model/validators/validate.py \
  --model tests/schemas/schema-roundtrip.yaml
```

---

## How to Run Tests

### Prerequisites

Install test dependencies:

```bash
cd model/validators
pip install -r requirements.txt
```

**Required packages**:
- `pyyaml` (YAML parsing)
- `jsonschema` (schema validation)
- `jsonpath-ng` (rule selectors, optional)

### Run All Tests

**Automated test runner**:
```bash
python tools/scripts/run_all_validations.py
```

**Output**:
```
================================================================================
Validation Test Suite
================================================================================

[GOLDEN TESTS]
✓ tests/golden/retail.yaml (PASS)
✓ tests/golden/payments.yaml (PASS)
✓ tests/golden/iot.yaml (PASS)

[EXAMPLE TESTS]
✓ model/examples/retail/model.example.yaml (PASS)
✓ model/examples/payments/model.example.yaml (PASS)
✓ model/examples/iot/model.example.yaml (PASS)
✓ model/examples/ml-features/model.example.yaml (PASS)

[NEGATIVE TESTS]
✓ tests/data/bad-missing-retention.yaml (EXPECTED FAIL - rul-retention-required)
✓ tests/data/bad-non-idempotent-stream.yaml (EXPECTED FAIL - rul-idempotent-streaming)
✓ tests/data/bad-missing-contract.yaml (EXPECTED FAIL - rul-contract-required)
✓ tests/data/bad-missing-freshness.yaml (EXPECTED FAIL - rul-freshness-check-sla)

================================================================================
SUMMARY: 11 passed, 0 failed, 0 skipped
================================================================================
```

### Run Individual Test Categories

**Golden tests only**:
```bash
for f in tests/golden/*.yaml; do
  python model/validators/validate.py --model "$f" --strict || exit 1
done
```

**Example tests only**:
```bash
for f in model/examples/*/model.example.yaml; do
  python model/validators/validate.py --model "$f"
done
```

**Negative tests only**:
```bash
# Expect failures
! python model/validators/validate.py --model tests/data/bad-missing-retention.yaml
! python model/validators/validate.py --model tests/data/bad-non-idempotent-stream.yaml
```

### Run Single Test

**Basic validation**:
```bash
python model/validators/validate.py \
  --model tests/golden/retail.yaml
```

**Strict mode (warnings = errors)**:
```bash
python model/validators/validate.py \
  --model tests/golden/retail.yaml \
  --strict
```

**JSON output for parsing**:
```bash
python model/validators/validate.py \
  --model tests/golden/retail.yaml \
  --output json > report.json
```

**JUnit XML for CI**:
```bash
python model/validators/validate.py \
  --model tests/golden/retail.yaml \
  --output junit > results.xml
```

---

## How to Add New Tests

### Adding a Golden Test

Golden tests are canonical examples demonstrating best practices.

**Steps**:

1. **Create model file**:
   ```bash
   touch tests/golden/{scenario}.yaml
   ```

2. **Write complete, valid model**:
   ```yaml
   # tests/golden/{scenario}.yaml
   system:
     id: sys-{scenario}
     name: {Scenario Name}
     version: 0.1.0

   domains:
     - id: dom-{domain}
       name: {Domain Name}

   pipelines:
     - id: pip-{pipeline}
       name: {Pipeline Name}
       mode: batch|streaming|micro-batch
       stages:
         - id: stg-{stage}
           type: ingestion|transform|serving
           uses_patterns:
             - pat-{pattern}

   datasets:
     - id: ds-{dataset}
       name: {Dataset Name}
       type: landing|staging|curated|published
       format: parquet|delta|iceberg

   contracts:
     - id: ctr-{contract}
       dataset: ds-{dataset}
       version: 1.0.0
       schema_evolution: backward|forward|full

   checks:
     - id: chk-{check}
       type: freshness|completeness|drift
       dataset: ds-{dataset}

   governance:
     retention:
       - dataset: ds-{dataset}
         policy: delete-after-days
         days: 90
   ```

3. **Validate**:
   ```bash
   python model/validators/validate.py \
     --model tests/golden/{scenario}.yaml \
     --strict
   ```

4. **Ensure zero errors/warnings**:
   - Fix any validation issues
   - Add missing metadata (contracts, checks, governance)
   - Verify all references resolve

5. **Add inline documentation**:
   ```yaml
   # This model demonstrates:
   # - Pattern: Medallion architecture with CDC
   # - Governance: PII handling with retention
   # - Observability: Freshness and completeness checks
   ```

6. **Update test runner** (if needed):
   - Most golden tests are auto-discovered
   - Update `tools/scripts/run_all_validations.py` if special handling needed

---

### Adding a Negative Test

Negative tests verify validator detects specific violations.

**Steps**:

1. **Identify rule to test**:
   ```bash
   # List all rules
   grep -r "id: rul-" model/checks/rules/

   # Example: rul-retention-required from governance.yaml
   ```

2. **Create failing model**:
   ```bash
   touch tests/data/bad-{violation-description}.yaml
   ```

3. **Write minimal model that violates rule**:
   ```yaml
   # tests/data/bad-missing-retention.yaml
   # This model SHOULD FAIL rule: rul-retention-required
   # Reason: Dataset has PII classification but no retention policy

   system:
     id: sys-test-bad-retention
     name: Test Bad Retention
     version: 0.1.0

   datasets:
     - id: ds-customer-pii
       name: Customer PII
       type: curated
       format: parquet
       classification: pii  # <-- PII dataset

   # Missing: governance.retention for ds-customer-pii
   ```

4. **Test that it fails correctly**:
   ```bash
   # Should fail with specific rule
   python model/validators/validate.py \
     --model tests/data/bad-missing-retention.yaml \
     --output json | \
     jq '.errors[] | select(.rule_id == "rul-retention-required")'
   ```

5. **Verify exit code**:
   ```bash
   python model/validators/validate.py \
     --model tests/data/bad-missing-retention.yaml
   echo "Exit code: $?"  # Should be 1 (error)
   ```

6. **Add to CI** (see [CI Integration](#ci-integration) section):
   ```yaml
   # .github/workflows/test.yml
   - name: Verify bad examples fail
     run: |
       ! python model/validators/validate.py \
         --model tests/data/bad-missing-retention.yaml
   ```

---

### Adding an Example Test

Example tests demonstrate realistic scenarios.

**Steps**:

1. **Create example directory**:
   ```bash
   mkdir -p model/examples/{scenario}
   ```

2. **Create model file**:
   ```bash
   touch model/examples/{scenario}/model.example.yaml
   ```

3. **Write realistic model**:
   - Model a complete end-to-end system
   - Use realistic UIDs and naming
   - Include multiple patterns, datasets, contracts
   - Add inline comments explaining design decisions

4. **Create README**:
   ```bash
   touch model/examples/{scenario}/README.md
   ```

   ```markdown
   # {Scenario Name} Example

   ## Overview
   Brief description of the scenario

   ## Architecture
   - Pattern: {primary pattern}
   - Key features: {list features}

   ## Patterns Used
   - `pat-{pattern-1}`: {why}
   - `pat-{pattern-2}`: {why}

   ## Running Validation
   {bash}
   python model/validators/validate.py \
     --model model/examples/{scenario}/model.example.yaml --strict
   {/bash}
   ```

5. **Validate**:
   ```bash
   python model/validators/validate.py \
     --model model/examples/{scenario}/model.example.yaml \
     --strict
   ```

6. **Fix warnings** (or document why they're acceptable):
   - Strive for zero warnings in examples
   - If warnings exist, add comment explaining trade-offs

---

## Test Coverage Summary

### Current Coverage (v0.2.0)

| Category | Count | Files | Coverage |
|----------|-------|-------|----------|
| **Golden Tests** | 3 | `tests/golden/*.yaml` | Core patterns, governance, observability |
| **Example Tests** | 4 | `model/examples/*/model.example.yaml` | Retail, payments, IoT, ML features |
| **Negative Tests** | 4 | `tests/data/bad-*.yaml` | Retention, idempotency, contracts, freshness |
| **Schema Tests** | 1 | `tests/schemas/*.yaml` | Schema feature validation |

### Coverage by Rule Pack

| Rule Pack | Covered Rules | Total Rules | Coverage |
|-----------|---------------|-------------|----------|
| Reliability | 4/10+ | 10+ | 40% |
| Governance | 2/8+ | 8+ | 25% |
| Observability | 2/10+ | 10+ | 20% |
| Contracts | 1/12+ | 12+ | 8% |
| Patterns | 3/15+ | 15+ | 20% |

### Coverage Gaps

**High Priority**:
- [ ] Add negative test for missing DLQ (`rul-dlq-required`)
- [ ] Add negative test for schema evolution (`rul-schema-evolution`)
- [ ] Add golden test for advanced patterns (lambda architecture, CQRS)

**Medium Priority**:
- [ ] Add example test for reverse ETL
- [ ] Add negative test for SCD Type 2 without effective dates
- [ ] Add schema test for lineage validation

**Low Priority**:
- [ ] Add performance tests (large models, deep nesting)
- [ ] Add fuzz tests (invalid YAML, edge cases)

---

## CI Integration

### GitHub Actions Example

```yaml
name: Validate Models

on: [push, pull_request]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'

      - name: Install dependencies
        run: |
          cd model/validators
          pip install -r requirements.txt

      - name: Validate Golden Tests
        run: |
          for f in tests/golden/*.yaml; do
            python model/validators/validate.py --model "$f" --strict || exit 1
          done

      - name: Validate Example Tests
        run: |
          for f in model/examples/*/model.example.yaml; do
            python model/validators/validate.py --model "$f" || exit 1
          done

      - name: Validate Negative Tests (Expect Failures)
        run: |
          # These should fail
          ! python model/validators/validate.py --model tests/data/bad-missing-retention.yaml
          ! python model/validators/validate.py --model tests/data/bad-non-idempotent-stream.yaml
          ! python model/validators/validate.py --model tests/data/bad-missing-contract.yaml
          ! python model/validators/validate.py --model tests/data/bad-missing-freshness.yaml

      - name: Generate Test Report
        if: always()
        run: |
          python tools/scripts/run_all_validations.py --output-dir reports/

      - name: Upload Test Report
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: validation-report
          path: reports/
```

### GitLab CI Example

```yaml
stages:
  - validate
  - test

validate-golden:
  stage: validate
  image: python:3.10
  before_script:
    - pip install -r model/validators/requirements.txt
  script:
    - for f in tests/golden/*.yaml; do python model/validators/validate.py --model "$f" --strict || exit 1; done

validate-examples:
  stage: validate
  image: python:3.10
  before_script:
    - pip install -r model/validators/requirements.txt
  script:
    - for f in model/examples/*/model.example.yaml; do python model/validators/validate.py --model "$f" || exit 1; done

test-negative:
  stage: test
  image: python:3.10
  before_script:
    - pip install -r model/validators/requirements.txt
  script:
    - "! python model/validators/validate.py --model tests/data/bad-missing-retention.yaml"
    - "! python model/validators/validate.py --model tests/data/bad-non-idempotent-stream.yaml"
  allow_failure: false
```

### Pre-Commit Hooks

Add to `.git/hooks/pre-commit`:

```bash
#!/bin/bash

echo "Running model validations..."

# Find changed YAML files
MODELS=$(git diff --cached --name-only --diff-filter=ACM | grep '\.yaml$')

if [ -z "$MODELS" ]; then
  echo "No YAML files changed, skipping validation"
  exit 0
fi

# Validate each model
for model in $MODELS; do
  echo "Validating: $model"

  # Golden and example tests must pass strict validation
  if [[ "$model" == tests/golden/* ]] || [[ "$model" == model/examples/* ]]; then
    python model/validators/validate.py --model "$model" --strict
    if [ $? -ne 0 ]; then
      echo "❌ Strict validation failed for $model"
      exit 1
    fi
  else
    # Other models just need basic validation
    python model/validators/validate.py --model "$model"
    if [ $? -ne 0 ]; then
      echo "❌ Validation failed for $model"
      exit 1
    fi
  fi
done

echo "✅ All validations passed"
exit 0
```

### Makefile Targets

Add to `Makefile`:

```makefile
.PHONY: test test-golden test-examples test-negative test-all

# Run all tests
test-all:
	python tools/scripts/run_all_validations.py

# Golden tests (strict mode)
test-golden:
	@for f in tests/golden/*.yaml; do \
		python model/validators/validate.py --model "$$f" --strict || exit 1; \
	done

# Example tests
test-examples:
	@for f in model/examples/*/model.example.yaml; do \
		python model/validators/validate.py --model "$$f" || exit 1; \
	done

# Negative tests (expect failures)
test-negative:
	@! python model/validators/validate.py --model tests/data/bad-missing-retention.yaml
	@! python model/validators/validate.py --model tests/data/bad-non-idempotent-stream.yaml
	@! python model/validators/validate.py --model tests/data/bad-missing-contract.yaml
	@! python model/validators/validate.py --model tests/data/bad-missing-freshness.yaml

# Single test
test-one:
	python model/validators/validate.py --model $(MODEL) --strict
```

Usage:
```bash
make test-all          # Run full test suite
make test-golden       # Run golden tests only
make test-one MODEL=tests/golden/retail.yaml
```

---

## Troubleshooting

### Issue: Test Suite Hangs

**Possible causes**:
- Large model files causing parser issues
- Infinite loop in custom validator logic
- Network calls in rule selectors (should never happen)

**Solutions**:
```bash
# Run with timeout
timeout 30s python model/validators/validate.py --model model.yaml

# Debug with verbose output
python model/validators/validate.py --model model.yaml --verbose

# Check for large files
find tests/ model/ -name "*.yaml" -size +1M
```

### Issue: Negative Test Passes (Should Fail)

**Possible causes**:
- Rule not enabled
- Selector doesn't match test case
- Assertion logic incorrect

**Solutions**:
```bash
# Verify rule is enabled
grep -A 5 "id: rul-{rule-id}" model/checks/rules/*.yaml

# Test selector manually
python -c "
from jsonpath_ng import parse
import yaml
model = yaml.safe_load(open('tests/data/bad-{test}.yaml'))
selector = parse('$.datasets[?(@.classification == \"pii\")]')
print(f'Matched: {len([m for m in selector.find(model)])} entities')
"

# Run with JSON output to see what triggered
python model/validators/validate.py \
  --model tests/data/bad-{test}.yaml \
  --output json | jq .
```

### Issue: Golden Test Fails After Rule Change

**Expected behavior**: Golden tests must always pass.

**Solutions**:

1. **Fix the model**:
   ```bash
   # Update golden test to satisfy new rule
   vim tests/golden/{test}.yaml
   ```

2. **Adjust the rule**:
   ```bash
   # If rule is too strict, relax selector or assertion
   vim model/checks/rules/{pack}.yaml
   ```

3. **Disable rule temporarily**:
   ```yaml
   # model/checks/rules/{pack}.yaml
   - id: rul-{rule-id}
     enabled: false  # TODO: Re-enable after fixing golden tests
   ```

### Issue: CI Timeout on Test Suite

**Solutions**:

1. **Parallelize tests**:
   ```yaml
   # .github/workflows/test.yml
   strategy:
     matrix:
       test-suite: [golden, examples, negative]
   ```

2. **Cache dependencies**:
   ```yaml
   - uses: actions/cache@v3
     with:
       path: ~/.cache/pip
       key: ${{ runner.os }}-pip-${{ hashFiles('**/requirements.txt') }}
   ```

3. **Run only changed tests**:
   ```bash
   # Get changed YAML files
   git diff --name-only HEAD~1 | grep '\.yaml$' | \
     xargs -I {} python model/validators/validate.py --model {}
   ```

---

## Additional Resources

- **Validator Documentation**: [/model/validators/README.md](/model/validators/README.md)
- **Conformance Guide**: [/docs/50-conformance-guide.md](/docs/50-conformance-guide.md)
- **CI/CD Guide**: [/tests/ci.md](/tests/ci.md)
- **Contributing Guide**: [/CONTRIBUTING.md](/CONTRIBUTING.md)
- **Quick Reference**: [/docs/quick-reference.md](/docs/quick-reference.md)

---

## Version

**Test Suite Version**: 0.1.0
**Last Updated**: 2025-10-08

---

**Questions?** See [/docs/90-faq.md](/docs/90-faq.md) or open an issue.
