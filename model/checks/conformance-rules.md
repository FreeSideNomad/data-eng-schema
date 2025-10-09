# Conformance Rules Philosophy

## Purpose

Conformance rules enforce best practices, governance policies, and operational standards across data engineering models. Unlike schema validation (which checks structure), conformance rules validate **semantic correctness** and **operational readiness**.

## Why Conformance Rules?

### Beyond Schema Validation

JSON Schema validation ensures models are syntactically correct but doesn't guarantee they follow best practices:

- **Schema says:** "A dataset can have a retention policy"
- **Conformance says:** "A dataset with PII **must** have a retention policy"

- **Schema says:** "A pipeline can be streaming"
- **Conformance says:** "A streaming pipeline **must** use idempotent patterns"

- **Schema says:** "A contract can specify an SLA"
- **Conformance says:** "If a contract specifies freshness SLA, there **must** be a corresponding freshness check"

### Enforce Organizational Standards

Different organizations have different requirements:
- Financial services: Strict PII handling, audit trails, exactly-once semantics
- Healthcare: HIPAA compliance, data lineage, retention policies
- E-commerce: High availability, low latency, observability
- IoT: Late arrival handling, watermarking, anomaly detection

Conformance rules let you codify **your organization's** standards.

## Rule Categories

### 1. Reliability Rules
Ensure data pipelines are reliable, recoverable, and deterministic.

**Examples:**
- Streaming pipelines must use idempotent patterns
- Pipelines with DLQ patterns must have error handling
- Exactly-once pipelines must use transactional patterns
- Deduplication must specify dedup keys

### 2. Governance Rules
Ensure compliance with data governance policies.

**Examples:**
- Datasets with PII must have retention policies
- Datasets with PII must have masking/encryption
- Confidential datasets must have access controls
- All datasets must have classification levels

### 3. Observability Rules
Ensure data quality and operational visibility.

**Examples:**
- Datasets with SLA must have freshness checks
- Critical datasets must have completeness checks
- Streaming pipelines must have watermark lag metrics
- Anomaly detection pipelines must have drift checks

### 4. Contract Rules
Ensure data contracts are complete and enforceable.

**Examples:**
- Published datasets must have contracts
- Contracts must specify evolution policies
- Contracts with SLAs must have corresponding checks
- Contract versions must follow semantic versioning

### 5. Pattern Rules
Ensure correct usage of taxonomy patterns.

**Examples:**
- CDC patterns must include deduplication
- Medallion patterns must use bronze/silver/gold layers
- SCD Type 2 must track effective dates
- Windowed aggregations must specify watermarks

## Rule Structure

Each conformance rule has:

```yaml
rules:
  - id: rule-unique-id
    name: Human-Readable Rule Name
    description: What this rule checks and why
    severity: error | warning | info

    selector:
      # Which models/pipelines/datasets to apply this rule to
      type: pipeline | dataset | contract | check
      conditions:
        - field: mode
          equals: streaming

    assertions:
      # What must be true for the rule to pass
      - type: field_exists
        path: traits
        contains: idempotent

    message: |
      Helpful error message explaining:
      - What's wrong
      - Why it matters
      - How to fix it

    autofix:
      # Optional: How to automatically fix this issue
      action: add_trait
      value: idempotent
```

### Selectors

Selectors determine **which entities** a rule applies to:

```yaml
# Apply to all streaming pipelines
selector:
  type: pipeline
  conditions:
    - field: mode
      equals: streaming

# Apply to datasets containing PII
selector:
  type: dataset
  conditions:
    - field: contains_pii
      equals: true

# Apply to contracts with freshness SLA
selector:
  type: contract
  conditions:
    - field: sla.freshness_minutes
      exists: true

# Apply to pipelines using specific patterns
selector:
  type: pipeline
  conditions:
    - field: stages[*].uses_patterns
      contains: pat-cdc-log-based
```

### Assertions

Assertions define **what must be true**:

```yaml
# Field must exist
assertions:
  - type: field_exists
    path: governance.retention[?dataset == '$dataset_id']

# Field must have specific value
assertions:
  - type: field_equals
    path: traits
    contains: idempotent

# Related entity must exist
assertions:
  - type: related_exists
    entity: check
    where:
      dataset: $dataset_id
      type: freshness

# Count must meet threshold
assertions:
  - type: count_check
    path: checks[?dataset == '$dataset_id']
    min: 1

# Custom validation logic
assertions:
  - type: custom
    validator: validate_scd_type2_fields
    params:
      required_fields: [effective_from, effective_to, is_current]
```

### Severity Levels

**Error:** Must be fixed before deployment
- Violates regulatory requirements
- Creates data loss risk
- Breaks core guarantees

**Warning:** Should be fixed soon
- Violates best practices
- Creates operational risk
- Reduces reliability

**Info:** Nice to have
- Suggestions for improvement
- Optional optimizations
- Documentation reminders

### Messages

Good messages are:
1. **Specific:** "Dataset ds-customers contains PII but has no retention policy"
2. **Explanatory:** "GDPR requires retention policies for personal data"
3. **Actionable:** "Add a retention entry under governance.retention for ds-customers"

Bad messages are:
- Generic: "Validation failed"
- Vague: "Missing required field"
- Unhelpful: "Rule R-123 violated"

## Auto-fix Capabilities

Rules can suggest or apply automatic fixes:

```yaml
autofix:
  # Suggest a fix (manual application)
  suggestion: |
    Add to governance section:
    retention:
      - dataset: ds-customers
        policy: delete-after-days
        days: 90

  # Apply automatic fix (where safe)
  action: add_retention_policy
  params:
    dataset: $dataset_id
    policy: delete-after-days
    days: 90  # Conservative default
```

**When to auto-fix:**
- Adding missing metadata (tags, descriptions)
- Setting conservative defaults (retention policies)
- Formatting fixes (ID patterns, naming conventions)

**When NOT to auto-fix:**
- Business logic decisions (retention periods)
- Architecture choices (pipeline modes)
- Security settings (access controls)

## Rule Development Process

### 1. Identify the Need
- Review incidents and operational issues
- Analyze model quality metrics
- Collect team feedback
- Review compliance requirements

### 2. Define the Rule
- Write clear description
- Specify precise selectors
- Define unambiguous assertions
- Choose appropriate severity

### 3. Test the Rule
- Create positive examples (should pass)
- Create negative examples (should fail)
- Verify message clarity
- Test auto-fix if applicable

### 4. Roll Out Gradually
1. **Info severity:** Gather data, no enforcement
2. **Warning severity:** Alert but allow, track violations
3. **Error severity:** Enforce for new models
4. **Error severity:** Enforce for all models

### 5. Monitor and Refine
- Track violation rates
- Collect feedback on messages
- Adjust selectors for edge cases
- Update documentation

## Best Practices

### Writing Rules

**Do:**
- Start with clear business requirements
- Use specific, measurable assertions
- Provide helpful error messages
- Include examples in documentation
- Test with real-world models

**Don't:**
- Create overly strict rules that block valid use cases
- Write vague or generic messages
- Auto-fix without user consent
- Enforce rules retroactively without migration path
- Duplicate schema validation in conformance rules

### Organizing Rules

**By domain:**
- `reliability.yaml` - Idempotency, error handling, recovery
- `governance.yaml` - PII, retention, access control
- `observability.yaml` - Checks, metrics, SLOs
- `contracts.yaml` - Schema evolution, SLAs, versioning
- `patterns.yaml` - Pattern-specific requirements

**By severity:**
- Critical rules in core rule packs
- Team-specific rules in separate packs
- Experimental rules in beta packs

### Versioning Rules

Rules evolve over time:

```yaml
# Rule metadata
version: 0.2.0
changelog:
  - version: 1.2.0
    date: 2025-10-08
    changes: Added support for archive-after-years policy
  - version: 1.1.0
    date: 2025-09-15
    changes: Relaxed requirement for non-PII datasets
  - version: 1.0.0
    date: 2025-08-01
    changes: Initial release
```

## Integration with CI/CD

### Pre-commit Validation
```bash
# Validate against all rules before commit
python tools/validate_conformance.py \
  --rules model/checks/rules/ \
  --model model/examples/retail/model.yaml \
  --severity error
```

### Pull Request Validation
```bash
# Check only changed files
python tools/validate_conformance.py \
  --rules model/checks/rules/ \
  --changed-files \
  --severity warning \
  --report-format markdown > pr-comment.md
```

### Deployment Gate
```bash
# Block deployment on errors
python tools/validate_conformance.py \
  --rules model/checks/rules/ \
  --all-models \
  --severity error \
  --fail-fast
```

### Continuous Monitoring
```bash
# Track violations over time
python tools/validate_conformance.py \
  --rules model/checks/rules/ \
  --all-models \
  --severity info \
  --metrics-output prometheus.txt
```

## Example Workflow

### Scenario: Adding a PII Retention Rule

**Step 1: Define the requirement**
```
Requirement: GDPR Article 5(1)(e) - Storage limitation
All datasets containing PII must have defined retention policies
```

**Step 2: Create the rule**
```yaml
rules:
  - id: gov-pii-retention-required
    name: PII Datasets Must Have Retention Policy
    severity: error
    selector:
      type: dataset
      conditions:
        - field: contains_pii
          equals: true
    assertions:
      - type: related_exists
        entity: governance.retention
        where:
          dataset: $dataset_id
    message: |
      Dataset {dataset.id} contains PII but has no retention policy.

      GDPR requires retention policies for personal data. Add a retention
      policy under governance.retention:

      retention:
        - dataset: {dataset.id}
          policy: delete-after-days | archive-after-years | retain-indefinitely
          days: 90  # Example
```

**Step 3: Create test cases**
- Create `tests/data/bad-missing-retention.yaml` (should fail)
- Update `tests/golden/retail.yaml` to include retention (should pass)

**Step 4: Roll out**
1. Deploy as `severity: info` for 2 weeks
2. Review violations, update rule if needed
3. Escalate to `severity: warning` for 2 weeks
4. Provide migration path for existing violations
5. Escalate to `severity: error` for new models only
6. After 1 month, enforce for all models

## References

- Rule packs: `model/checks/rules/`
- Test cases: `tests/data/bad-*.yaml`
- Validation tool: `tools/validate_conformance.py`
- CI guide: `tests/ci.md`
