# Data Engineering Model Validator

Production-ready validator for data engineering model instances with JSON Schema validation, UID checking, cross-reference resolution, and custom conformance rules.

---

## Features

- ✅ **JSON Schema Validation** — Validates models against `/model/model.schema.yaml` (JSON Schema 2020-12)
- ✅ **UID Format & Uniqueness** — Enforces `{type-code}-{kebab-name}` convention across all entities
- ✅ **Cross-Reference Resolution** — Detects broken references (datasets, stages, lineage, contracts)
- ✅ **Conformance Rules Engine** — Evaluates custom rules from `/model/checks/rules/*.yaml`
- ✅ **Multiple Output Formats** — Text (human-readable), JSON (CI parsing), JUnit XML (test reporting)
- ✅ **CI/CD Integration** — Proper exit codes (0=pass, 1=error, 2=warning)
- ✅ **Strict Mode** — Treat warnings as errors for zero-tolerance enforcement

---

## Installation

### Requirements

- Python 3.9+
- Dependencies listed in `requirements.txt`

### Install Dependencies

```bash
cd model/validators
pip install -r requirements.txt
```

**Dependencies:**

| Package        | Version  | Purpose                          | Required? |
|----------------|----------|----------------------------------|-----------|
| `pyyaml`       | ≥6.0     | Parse YAML files                 | ✅ Yes    |
| `jsonschema`   | ≥4.17.0  | JSON Schema validation           | ✅ Yes    |
| `jsonpath-ng`  | ≥1.5.3   | Advanced JSONPath selectors      | ⚠️ Recommended |
| `colorama`     | ≥0.4.6   | Enhanced terminal output         | Optional  |

**Without optional dependencies:**
- Without `jsonschema`: JSON Schema validation is skipped (only custom rules run)
- Without `jsonpath-ng`: Rule selectors fall back to root-level evaluation

---

## Quick Start

### Validate a Single Model

```bash
python validate.py --model ../model.example.min.yaml
```

### Validate with Strict Mode (Warnings → Errors)

```bash
python validate.py --model ../examples/retail/model.example.yaml --strict
```

### JSON Output for CI

```bash
python validate.py --model ../examples/retail/model.example.yaml --output json
```

### JUnit XML Output for Test Reporting

```bash
python validate.py --model ../examples/retail/model.example.yaml --output junit > results.xml
```

---

## Usage

### Command-Line Options

```bash
python validate.py [OPTIONS]
```

| Option        | Description                                             | Default                     | Required |
|---------------|---------------------------------------------------------|-----------------------------|----------|
| `--model`     | Path to model YAML file to validate                     | —                           | ✅ Yes    |
| `--schema`    | Path to JSON schema file                                | `model/model.schema.yaml`   | No       |
| `--rules`     | Path to conformance rules directory                     | `model/checks/rules/`       | No       |
| `--strict`    | Treat warnings as errors (exit code 1)                  | `False`                     | No       |
| `--output`    | Output format: `text`, `json`, `junit`                  | `text`                      | No       |

### Examples

#### Example 1: Basic Validation

```bash
python validate.py --model ../examples/retail/model.example.yaml
```

**Output:**

```
================================================================================
Validation Report: model/examples/retail/model.example.yaml
Timestamp: 2025-10-08 14:23:45
================================================================================

PASSED CHECKS:
  ✓ JSON Schema validation passed
  ✓ UID format validation passed for 23 entities
  ✓ All UIDs are unique (23 total)
  ✓ All cross-references resolve correctly
  ✓ Required fields validation passed
  ✓ Evaluated 47 conformance rules

WARNINGS:
  ⚠  Dataset ds-customer-pii (rul-retention-required): PII dataset missing retention policy

================================================================================
SUMMARY: 6 passed, 0 suggestions, 1 warnings, 0 errors
================================================================================
Result: PASSED
```

**Exit Code:** `2` (warnings found, but not fatal in non-strict mode)

---

#### Example 2: Strict Mode (Fail on Warnings)

```bash
python validate.py --model ../examples/retail/model.example.yaml --strict
echo "Exit code: $?"
```

**Output:**

```
Result: FAILED (strict mode - warnings treated as errors)
Exit code: 1
```

**Exit Code:** `1` (warnings treated as errors in strict mode)

---

#### Example 3: JSON Output for CI

```bash
python validate.py --model ../examples/retail/model.example.yaml --output json | jq .
```

**Output:**

```json
{
  "model_file": "model/examples/retail/model.example.yaml",
  "timestamp": "2025-10-08T14:23:45.123Z",
  "summary": {
    "errors": 0,
    "warnings": 1,
    "suggestions": 0,
    "passes": 6
  },
  "errors": [],
  "warnings": [
    {
      "severity": "WARNING",
      "message": "PII dataset missing retention policy",
      "rule_id": "rul-retention-required",
      "entity_type": "dataset",
      "entity_id": "ds-customer-pii",
      "file_path": "model/examples/retail/model.example.yaml",
      "line_number": null
    }
  ],
  "suggestions": [],
  "passes": [
    "JSON Schema validation passed",
    "UID format validation passed for 23 entities"
  ],
  "result": "PASSED"
}
```

**Use Case:** Parse JSON in CI scripts for custom reporting, dashboards, or metrics.

---

#### Example 4: JUnit XML for CI Test Reporting

```bash
python validate.py --model ../examples/retail/model.example.yaml --output junit > results.xml
```

**Output (results.xml):**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="Model Validation" tests="7" failures="1" errors="0" time="0">
  <testcase name="JSON Schema validation passed" classname="ModelValidation"/>
  <testcase name="UID format validation passed for 23 entities" classname="ModelValidation"/>
  <testcase name="PII dataset missing retention policy" classname="ModelValidation">
    <failure message="PII dataset missing retention policy" type="WARNING">
      Dataset ds-customer-pii (rul-retention-required): PII dataset missing retention policy
    </failure>
  </testcase>
</testsuite>
```

**Use Case:** Integrate with CI tools (Jenkins, GitLab CI, GitHub Actions) for test result visualization.

---

## Validation Checks

The validator runs the following checks in order:

### 1. JSON Schema Validation

**What:** Validates model structure against `/model/model.schema.yaml` (JSON Schema 2020-12).

**Checks:**
- Required fields (`system`, `domains`, `pipelines`, etc.)
- Field types (string, array, object, integer, etc.)
- Enum values (`mode: batch|streaming|micro-batch|continuous`)
- Pattern constraints (UID format, etc.)
- Array constraints (minItems, etc.)

**Example Error:**

```
✗ Schema validation failed at 'pipelines.0.mode': 'real-time' is not one of ['batch', 'streaming', 'micro-batch', 'continuous']
```

**Remediation:** Fix field value to match allowed enum.

---

### 2. UID Format Validation

**What:** Ensures all entity IDs follow `{type_code}-{kebab-name}` convention.

**Type Codes:**

| Entity      | Prefix  | Pattern                | Example                  |
|-------------|---------|------------------------|--------------------------|
| System      | `sys-`  | `^sys-[a-z0-9-]+$`     | `sys-order-processing`   |
| Domain      | `dom-`  | `^dom-[a-z0-9-]+$`     | `dom-payments`           |
| Pipeline    | `pip-`  | `^pip-[a-z0-9-]+$`     | `pip-ingest-orders`      |
| Stage       | `stg-`  | `^stg-[a-z0-9-]+$`     | `stg-cdc-capture`        |
| Transform   | `trf-`  | `^trf-[a-z0-9-]+$`     | `trf-dedupe-orders`      |
| Dataset     | `ds-`   | `^ds-[a-z0-9-]+$`      | `ds-orders-silver`       |
| Check       | `chk-`  | `^chk-[a-z0-9-]+$`     | `chk-freshness-orders`   |
| Contract    | `ctr-`  | `^ctr-[a-z0-9-]+$`     | `ctr-orders-v1`          |
| Lineage     | `lin-`  | `^lin-[a-z0-9-]+$`     | `lin-orders-flow`        |
| Schedule    | `sch-`  | `^sch-[a-z0-9-]+$`     | `sch-daily-rollup`       |

**Example Error:**

```
✗ Invalid pipeline ID format: 'ingest_orders'. Expected pattern: pip-{kebab-name}
```

**Remediation:** Change `ingest_orders` → `pip-ingest-orders`.

---

### 3. UID Uniqueness

**What:** Ensures all UIDs are globally unique within the model.

**Example Error:**

```
✗ Duplicate UID 'ds-orders-silver' found in 2 entities: dataset, dataset
```

**Remediation:** Rename one of the duplicate entities.

---

### 4. Cross-Reference Resolution

**What:** Validates that all UID references point to existing entities.

**Checks:**
- Stage `inputs` → dataset IDs exist
- Stage `outputs` → dataset IDs exist
- Stage `depends_on` → stage IDs exist
- Lineage `upstream`/`downstream` → dataset IDs exist
- Lineage `transform` → transform IDs exist
- Contract `dataset` → dataset ID exists
- Check `dataset` → dataset ID exists
- Domain `pipelines` → pipeline IDs exist

**Example Error:**

```
✗ Stage 'stg-transform' references non-existent input dataset: 'ds-orders-unknown'
```

**Remediation:** Fix typo or add missing dataset definition.

---

### 5. Required Fields

**What:** Ensures required fields are present per JSON Schema.

**Example Error:**

```
✗ Dataset 'ds-orders-bronze' missing required field: 'format'
```

**Remediation:** Add missing field:

```yaml
datasets:
  - id: ds-orders-bronze
    name: Orders Bronze
    type: landing
    format: json  # Add this field
```

---

### 6. Conformance Rules

**What:** Evaluates custom rules from `/model/checks/rules/*.yaml`.

**Rule Categories:**

| Rule Pack          | File                  | Rules | Purpose                                  |
|--------------------|-----------------------|-------|------------------------------------------|
| Reliability        | `reliability.yaml`    | 10+   | Idempotency, DLQ, exactly-once           |
| Governance         | `governance.yaml`     | 8+    | Retention, PII classification, contracts |
| Observability      | `observability.yaml`  | 10+   | Freshness, completeness, drift           |
| Contracts          | `contracts.yaml`      | 12+   | Schema evolution, SLA enforcement        |
| Patterns           | `patterns.yaml`       | 15+   | Pattern-specific checks                  |

**Example Warning:**

```
⚠  Dataset ds-customer-pii (rul-retention-required): PII dataset missing retention policy
```

**Remediation:** Add `governance.retention_policy` to dataset.

**See:** [`/docs/50-conformance-guide.md`](/docs/50-conformance-guide.md) for complete rule reference and remediation.

---

## Exit Codes

| Exit Code | Meaning                              | When                                 |
|-----------|--------------------------------------|--------------------------------------|
| **0**     | Success (no errors)                  | All validations passed               |
| **1**     | Errors found                         | Schema errors, broken refs, or warnings in strict mode |
| **2**     | Warnings found (non-strict mode)     | Best practice violations (non-strict mode only) |

**CI Usage:**

```bash
python validate.py --model model.yaml --strict
if [ $? -eq 0 ]; then
  echo "✅ Validation passed"
else
  echo "❌ Validation failed"
  exit 1
fi
```

---

## CI/CD Integration

### GitHub Actions

```yaml
name: Validate Models
on: [pull_request]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'

      - name: Install dependencies
        run: pip install -r model/validators/requirements.txt

      - name: Validate models
        run: |
          python model/validators/validate.py \
            --model model/examples/retail/model.example.yaml \
            --strict \
            --output json > validation-report.json

      - name: Upload report
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: validation-report
          path: validation-report.json
```

### GitLab CI

```yaml
validate-models:
  stage: test
  image: python:3.10
  before_script:
    - pip install -r model/validators/requirements.txt
  script:
    - python model/validators/validate.py --model model.yaml --strict --output junit > results.xml
  artifacts:
    reports:
      junit: results.xml
```

### Pre-Commit Hook

```bash
#!/bin/bash
# .git/hooks/pre-commit

MODELS=$(git diff --cached --name-only --diff-filter=ACM | grep 'model.*\.yaml$')

for model in $MODELS; do
  python model/validators/validate.py --model "$model" --strict --output text
  if [ $? -ne 0 ]; then
    echo "❌ Validation failed for $model"
    exit 1
  fi
done
```

---

## Automated Test Suite

Run all validations (examples, golden tests, negative tests) with the runner script:

```bash
cd /path/to/repo
python tools/scripts/run_all_validations.py
```

**Features:**
- Validates all example models (should pass)
- Validates all golden test cases (should pass)
- Validates all negative test cases (should fail)
- Generates summary report with pass/fail counts
- Saves detailed JSON report to `reports/` directory
- Updates `tests/last-run.txt` with latest results

**Options:**

```bash
# Strict mode
python tools/scripts/run_all_validations.py --strict

# Verbose output
python tools/scripts/run_all_validations.py --verbose

# Custom output directory
python tools/scripts/run_all_validations.py --output-dir build/reports/
```

**See:** [`/docs/50-conformance-guide.md`](/docs/50-conformance-guide.md) for complete CI/CD integration guide.

---

## Troubleshooting

### Issue: "jsonschema library not installed"

**Solution:**

```bash
pip install jsonschema
```

Without `jsonschema`, JSON Schema validation is skipped.

---

### Issue: "jsonpath-ng library not installed"

**Solution:**

```bash
pip install jsonpath-ng
```

Without `jsonpath-ng`, rule selectors fall back to root-level evaluation (advanced selectors won't work).

---

### Issue: Validation fails but model looks correct

**Debug:**

```bash
# Validate YAML syntax
python -c "import yaml; yaml.safe_load(open('model.yaml'))"

# Check JSON output for details
python validate.py --model model.yaml --output json | jq .
```

---

### Issue: Custom rule not triggering

**Checklist:**
- [ ] Rule file in `/model/checks/rules/` directory
- [ ] Rule file has `.yaml` extension
- [ ] Rule `enabled: true`
- [ ] Selector matches target entities
- [ ] Condition type is correct

**Test selector:**

```bash
python -c "
import yaml
from jsonpath_ng import parse

model = yaml.safe_load(open('model.yaml'))
selector = parse('$.datasets[?(@.classification == \"pii\")]')
matches = [m.value for m in selector.find(model)]
print(f'Matched {len(matches)} entities')
"
```

---

## Output Examples

### Text Output (Human-Readable)

```
================================================================================
Validation Report: model/examples/retail/model.example.yaml
Timestamp: 2025-10-08 14:23:45
================================================================================

PASSED CHECKS:
  ✓ JSON Schema validation passed
  ✓ UID format validation passed for 23 entities

WARNINGS:
  ⚠  Dataset ds-customer-pii: PII dataset missing retention policy

ERRORS:
  ✗ Pipeline pip-ingest: Invalid ID format

================================================================================
SUMMARY: 2 passed, 0 suggestions, 1 warnings, 1 errors
================================================================================
Result: FAILED
```

### JSON Output (CI Parsing)

```json
{
  "model_file": "model.yaml",
  "timestamp": "2025-10-08T14:23:45.123Z",
  "summary": {
    "errors": 1,
    "warnings": 1,
    "suggestions": 0,
    "passes": 2
  },
  "result": "FAILED"
}
```

### JUnit XML Output (Test Reporting)

```xml
<testsuite name="Model Validation" tests="4" failures="2" errors="1">
  <testcase name="JSON Schema validation passed"/>
  <testcase name="UID format validation failed">
    <failure message="Invalid ID format" type="ERROR"/>
  </testcase>
</testsuite>
```

---

## Additional Resources

- **Conformance Guide:** [`/docs/50-conformance-guide.md`](/docs/50-conformance-guide.md) — Complete guide with remediation examples
- **Modeling Guide:** [`/docs/70-how-to-model-systems.md`](/docs/70-how-to-model-systems.md) — How to create valid models
- **Governance Guide:** [`/docs/40-governance-and-rfc.md`](/docs/40-governance-and-rfc.md) — UID scheme and versioning rules
- **Conformance Rules:** [`/model/checks/rules/`](/model/checks/rules/) — All rule definitions
- **JSON Schema:** [`/model/model.schema.yaml`](/model/model.schema.yaml) — Model schema specification

---

## Version

**Validator Version:** 0.1.0
**Schema Version:** 0.1.0
**Last Updated:** 2025-10-08

---

## License

TBD (Placeholder: MIT, Apache 2.0, or organization-specific license)
