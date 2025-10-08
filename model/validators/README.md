# Model Validator

Python-based validator for data engineering model instances.

## Installation

```bash
pip install pyyaml
```

## Usage

### Validate Single File

```bash
python validate.py ../model.example.min.yaml
```

### Validate Example

```bash
python validate.py ../examples/retail/model.example.yaml
```

### CI Integration

```bash
# Exit code 0 if valid, non-zero if errors
python validate.py model.example.yaml
echo $?  # 0 = pass, 1 = fail
```

## Validation Checks

### 1. UID Format
- Ensures all IDs follow `{type_code}-{kebab-name}` pattern
- Type codes: `sys-`, `dom-`, `pip-`, `stg-`, `trf-`, `ds-`, `chk-`, `ctr-`, `lin-`, `sch-`

### 2. UID Uniqueness
- Verifies all UIDs are globally unique within the model
- Detects duplicate IDs across all entity types

### 3. Cross-Reference Resolution
- Validates stage inputs/outputs reference existing datasets
- Validates lineage upstream/downstream references
- Validates contract and check dataset references

### 4. Required Fields
- Checks presence of mandatory fields (system.id, system.name, etc.)

## Output

```
==========================================================
Validating: model.example.yaml
==========================================================

✅ PASSES:
   System ID format valid: sys-retail-order-processing
   Domain ID format valid: dom-orders
   Pipeline ID format valid: pip-ingest-orders
   Stage ID format valid: stg-cdc-capture
   ... and 25 more

❌ ERRORS:
   Stage stg-silver-clean references non-existent input dataset: ds-missing

==========================================================
Summary: 30 passes, 0 warnings, 1 errors
==========================================================
```

## Future Enhancements

- JSON-Schema validation (requires `jsonschema` library)
- Conformance rule evaluation
- Pattern usage validation (ensure `uses_patterns` references exist in taxonomy)
- Schema evolution compatibility checks
- Performance profiling for large models
