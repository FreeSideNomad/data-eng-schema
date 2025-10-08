# CI/CD Validation Guide

This document describes how to run validations in CI/CD pipelines for the Data Engineering Taxonomy project.

## Overview

The validation suite ensures that:
1. Model YAML files conform to the JSON Schema
2. Models follow conformance rules (governance, reliability, observability)
3. Pattern references are valid
4. ID uniqueness constraints are satisfied
5. Contracts match their SLAs with corresponding checks

## Test Structure

```
tests/
├── schemas/           # Test schemas for validation
│   └── schema-roundtrip.yaml
├── golden/            # Known-good examples (should pass all validations)
│   ├── retail.yaml
│   ├── payments.yaml
│   └── iot.yaml
├── data/              # Test cases (good and bad)
│   ├── bad-missing-retention.yaml
│   ├── bad-non-idempotent-stream.yaml
│   ├── bad-missing-contract.yaml
│   └── bad-missing-freshness.yaml
└── ci.md              # This file
```

## Validation Levels

### Level 1: Schema Validation

Validates that YAML files conform to the JSON Schema defined in `model/model.schema.yaml`.

**Run with:**
```bash
# Using Python jsonschema
python tools/validate_schema.py model/model.schema.yaml tests/golden/retail.yaml

# Or using a YAML validator
yq eval '.' tests/golden/retail.yaml | \
  ajv validate -s model/model.schema.yaml -d -
```

**Expected results:**
- ✅ All files in `tests/golden/` should pass
- ✅ `tests/schemas/schema-roundtrip.yaml` should pass
- ❌ Files in `tests/data/bad-*.yaml` may pass schema validation (they violate conformance rules, not schema)

### Level 2: Conformance Rule Validation

Validates that models follow best practices defined in conformance rule packs.

**Rule packs location:** `model/checks/rules/`

**Run with:**
```bash
# Validate against all rule packs
python tools/validate_conformance.py \
  --rules model/checks/rules/ \
  --model tests/golden/retail.yaml

# Validate against specific rule pack
python tools/validate_conformance.py \
  --rules model/checks/rules/governance.yaml \
  --model tests/golden/retail.yaml
```

**Expected results:**
- ✅ All files in `tests/golden/` should pass all conformance rules
- ❌ `tests/data/bad-missing-retention.yaml` should fail governance rules
- ❌ `tests/data/bad-non-idempotent-stream.yaml` should fail reliability rules
- ❌ `tests/data/bad-missing-contract.yaml` should fail contract rules
- ❌ `tests/data/bad-missing-freshness.yaml` should fail observability rules

### Level 3: Pattern Reference Validation

Validates that pattern UIDs referenced in models exist in the taxonomy.

**Run with:**
```bash
python tools/validate_patterns.py \
  --taxonomy taxonomy/patterns/ \
  --model tests/golden/retail.yaml
```

**Expected results:**
- ✅ All pattern references should resolve to valid patterns
- ❌ Invalid pattern UIDs should be flagged

### Level 4: Integration Tests

End-to-end validation of complete model files.

**Run with:**
```bash
# Run all validations on a model
python tools/validate_all.py tests/golden/retail.yaml

# Run test suite
pytest tests/
```

## CI Pipeline Configuration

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
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install jsonschema pyyaml pytest

      - name: Validate Schema - Golden Files
        run: |
          python tools/validate_schema.py \
            model/model.schema.yaml \
            tests/golden/*.yaml

      - name: Validate Conformance - Golden Files
        run: |
          for file in tests/golden/*.yaml; do
            python tools/validate_conformance.py \
              --rules model/checks/rules/ \
              --model "$file"
          done

      - name: Validate Bad Examples Fail
        run: |
          # These should fail - we expect non-zero exit codes
          ! python tools/validate_conformance.py \
            --rules model/checks/rules/governance.yaml \
            --model tests/data/bad-missing-retention.yaml

          ! python tools/validate_conformance.py \
            --rules model/checks/rules/reliability.yaml \
            --model tests/data/bad-non-idempotent-stream.yaml

      - name: Run Test Suite
        run: pytest tests/ -v
```

### GitLab CI Example

```yaml
stages:
  - validate
  - test

validate-schema:
  stage: validate
  image: python:3.11
  script:
    - pip install jsonschema pyyaml
    - python tools/validate_schema.py model/model.schema.yaml tests/golden/*.yaml

validate-conformance:
  stage: validate
  image: python:3.11
  script:
    - pip install pyyaml
    - python tools/validate_conformance.py --rules model/checks/rules/ --model tests/golden/retail.yaml
    - python tools/validate_conformance.py --rules model/checks/rules/ --model tests/golden/payments.yaml
    - python tools/validate_conformance.py --rules model/checks/rules/ --model tests/golden/iot.yaml

test-bad-examples:
  stage: test
  image: python:3.11
  script:
    - pip install pyyaml
    # Expect these to fail
    - "! python tools/validate_conformance.py --rules model/checks/rules/governance.yaml --model tests/data/bad-missing-retention.yaml"
    - "! python tools/validate_conformance.py --rules model/checks/rules/reliability.yaml --model tests/data/bad-non-idempotent-stream.yaml"
```

## Pre-commit Hooks

Add to `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: local
    hooks:
      - id: validate-model-schema
        name: Validate Model Schema
        entry: python tools/validate_schema.py model/model.schema.yaml
        language: python
        files: \\.yaml$
        pass_filenames: true
        additional_dependencies: [jsonschema, pyyaml]

      - id: validate-conformance
        name: Validate Conformance Rules
        entry: python tools/validate_conformance.py --rules model/checks/rules/
        language: python
        files: model/examples/.*\\.yaml$
        pass_filenames: true
        additional_dependencies: [pyyaml]
```

## Test Categories

### Golden Tests
Files in `tests/golden/` are known-good examples that:
- Pass schema validation
- Pass all conformance rules
- Demonstrate best practices
- Serve as regression tests

### Bad Examples
Files in `tests/data/bad-*.yaml` are intentionally broken to test validators:
- Each tests a specific validation rule
- Should fail specific conformance checks
- Help verify validator correctness

### Schema Tests
Files in `tests/schemas/` test schema features:
- Reference resolution
- Pattern validation
- ID format checking

## Writing New Tests

### Adding a Golden Example
1. Create a complete, valid model in `tests/golden/`
2. Ensure it passes schema validation
3. Ensure it passes all conformance rules
4. Add documentation comments

### Adding a Bad Example
1. Create a model that violates a specific rule
2. Name it `bad-{violation}.yaml`
3. Add comments explaining the violation
4. Update CI to verify it fails the expected check

### Adding a Conformance Rule
1. Define the rule in `model/checks/rules/`
2. Create a bad example that violates it
3. Create or update a golden example that satisfies it
4. Update CI to test both cases

## Validation Tools

### Required Tools
- `jsonschema` - JSON Schema validation
- `pyyaml` - YAML parsing
- `pytest` - Test framework
- `yq` - YAML query tool (optional)

### Custom Validators
Located in `model/validators/`:
- Schema validator
- Conformance rule validator
- Pattern reference validator
- ID uniqueness validator

## Exit Codes

Validators should use these exit codes:
- `0` - All validations passed
- `1` - Validation failures found
- `2` - Invalid arguments or configuration
- `3` - File not found or parse error

## Continuous Monitoring

For production use:
1. Run schema validation on all model changes
2. Run conformance validation nightly on all models
3. Track validation metrics over time
4. Alert on new violations

## Troubleshooting

### Common Issues

**Schema validation fails with "required property missing"**
- Check that all required fields are present in the YAML
- Verify YAML structure matches schema expectations

**Conformance validation fails unexpectedly**
- Review the rule definition in `model/checks/rules/`
- Check if the selector is too broad
- Verify the assertion logic

**Pattern references can't be resolved**
- Ensure patterns exist in `taxonomy/patterns/`
- Check pattern UID format (must be `pat-{kebab-case}`)
- Verify pattern YAML is valid

**Bad examples are passing when they should fail**
- Check the validator is applying the correct rule
- Verify the rule selector matches the bad example
- Ensure the assertion is checking the right field

## References

- Model Schema: `model/model.schema.yaml`
- Conformance Rules: `model/checks/rules/`
- Validation Tools: `tools/`
- Pattern Taxonomy: `taxonomy/patterns/`
