#!/usr/bin/env python3
"""
Data Engineering Model Validator

Production-ready validator for data engineering model instances.

Validates model instances against:
1. JSON-Schema (model.schema.yaml)
2. UID format and uniqueness
3. Cross-reference resolution
4. Conformance rules (from model/checks/rules/*.yaml)

Features:
- JSON Schema validation with detailed error reporting
- Custom conformance rule evaluation engine
- JSONPath-based selectors for rule targeting
- Multiple output formats (text, json, junit)
- CI/CD integration with proper exit codes
- Comprehensive error messages with file:line references

Usage:
    python validate.py --model model.example.yaml
    python validate.py --model model.yaml --strict --output json
    python validate.py --model model.yaml --rules custom-rules/ --output junit
"""

import sys
import yaml
import json
import re
import argparse
from pathlib import Path
from typing import Dict, List, Set, Tuple, Any, Optional
from dataclasses import dataclass, field
from enum import IntEnum
from datetime import datetime

# Optional dependencies with graceful fallback
try:
    import jsonschema
    from jsonschema import Draft202012Validator, RefResolver
    JSONSCHEMA_AVAILABLE = True
except ImportError:
    JSONSCHEMA_AVAILABLE = False

try:
    from jsonpath_ng import parse as jsonpath_parse
    JSONPATH_AVAILABLE = True
except ImportError:
    JSONPATH_AVAILABLE = False


class ExitCode(IntEnum):
    """Exit codes for CI integration."""
    SUCCESS = 0
    ERRORS = 1
    WARNINGS = 2


class Severity(IntEnum):
    """Severity levels for validation issues."""
    ERROR = 3
    WARNING = 2
    SUGGESTION = 1
    INFO = 0


@dataclass
class ValidationIssue:
    """Represents a single validation issue."""
    severity: Severity
    message: str
    rule_id: Optional[str] = None
    file_path: Optional[str] = None
    line_number: Optional[int] = None
    entity_type: Optional[str] = None
    entity_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON output."""
        return {
            'severity': self.severity.name,
            'message': self.message,
            'rule_id': self.rule_id,
            'file_path': self.file_path,
            'line_number': self.line_number,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id
        }

    def format_text(self) -> str:
        """Format for text output."""
        parts = []
        if self.file_path:
            if self.line_number:
                parts.append(f"{self.file_path}:{self.line_number}")
            else:
                parts.append(f"{self.file_path}")
        if self.entity_id:
            parts.append(f"[{self.entity_id}]")
        if self.rule_id:
            parts.append(f"({self.rule_id})")

        location = " ".join(parts) if parts else ""
        prefix = location + ": " if location else ""
        return f"{prefix}{self.message}"


@dataclass
class ValidationReport:
    """Comprehensive validation report."""
    model_file: str
    timestamp: datetime = field(default_factory=datetime.now)
    errors: List[ValidationIssue] = field(default_factory=list)
    warnings: List[ValidationIssue] = field(default_factory=list)
    suggestions: List[ValidationIssue] = field(default_factory=list)
    passes: List[str] = field(default_factory=list)

    def add_error(self, message: str, **kwargs):
        """Add an error issue."""
        self.errors.append(ValidationIssue(Severity.ERROR, message, **kwargs))

    def add_warning(self, message: str, **kwargs):
        """Add a warning issue."""
        self.warnings.append(ValidationIssue(Severity.WARNING, message, **kwargs))

    def add_suggestion(self, message: str, **kwargs):
        """Add a suggestion issue."""
        self.suggestions.append(ValidationIssue(Severity.SUGGESTION, message, **kwargs))

    def add_pass(self, message: str):
        """Add a pass message."""
        self.passes.append(message)

    def has_errors(self) -> bool:
        """Check if there are errors."""
        return len(self.errors) > 0

    def has_warnings(self) -> bool:
        """Check if there are warnings."""
        return len(self.warnings) > 0

    def get_summary(self) -> Dict[str, int]:
        """Get summary statistics."""
        return {
            'errors': len(self.errors),
            'warnings': len(self.warnings),
            'suggestions': len(self.suggestions),
            'passes': len(self.passes)
        }


class ConformanceRule:
    """Represents a conformance rule."""

    def __init__(self, rule_data: Dict, source_file: str):
        self.id = rule_data.get('id', 'unknown')
        self.name = rule_data.get('name', 'Unnamed Rule')
        self.description = rule_data.get('description', '')
        self.severity = rule_data.get('severity', 'warning').upper()
        self.selector = rule_data.get('selector', '$')
        self.conditions = rule_data.get('conditions', [])
        self.message = rule_data.get('message', 'Rule validation failed')
        self.enabled = rule_data.get('enabled', True)
        self.source_file = source_file

    def evaluate(self, model: Dict, jsonpath_available: bool = True) -> List[ValidationIssue]:
        """Evaluate rule against model."""
        issues = []

        if not self.enabled:
            return issues

        if not jsonpath_available:
            # Fallback: evaluate against root only
            targets = [model]
        else:
            # Use JSONPath to select targets
            try:
                jsonpath_expr = jsonpath_parse(self.selector)
                matches = jsonpath_expr.find(model)
                targets = [match.value for match in matches]
            except Exception as e:
                issues.append(ValidationIssue(
                    Severity.WARNING,
                    f"Failed to evaluate selector '{self.selector}': {e}",
                    rule_id=self.id
                ))
                return issues

        # Evaluate conditions for each target
        for target in targets:
            for condition in self.conditions:
                if not self._evaluate_condition(condition, target):
                    severity = Severity[self.severity] if self.severity in Severity.__members__ else Severity.WARNING
                    issues.append(ValidationIssue(
                        severity,
                        self.message.format(**target) if isinstance(target, dict) else self.message,
                        rule_id=self.id
                    ))

        return issues

    def _evaluate_condition(self, condition: Dict, target: Any) -> bool:
        """Evaluate a single condition."""
        condition_type = condition.get('type')

        if condition_type == 'required_field':
            field = condition.get('field')
            return isinstance(target, dict) and field in target and target[field] is not None

        elif condition_type == 'pattern':
            field = condition.get('field')
            pattern = condition.get('pattern')
            if not isinstance(target, dict) or field not in target:
                return False
            value = target[field]
            return isinstance(value, str) and re.match(pattern, value) is not None

        elif condition_type == 'enum':
            field = condition.get('field')
            allowed = condition.get('allowed', [])
            if not isinstance(target, dict) or field not in target:
                return False
            return target[field] in allowed

        elif condition_type == 'min_length':
            field = condition.get('field')
            min_len = condition.get('min', 0)
            if not isinstance(target, dict) or field not in target:
                return False
            value = target[field]
            if isinstance(value, (list, str, dict)):
                return len(value) >= min_len
            return False

        elif condition_type == 'custom':
            # Custom Python expression evaluation (use with caution)
            expression = condition.get('expression')
            try:
                # Limited safe evaluation
                return eval(expression, {"__builtins__": {}}, {"target": target})
            except Exception:
                return False

        # Unknown condition type - fail safe
        return True


class ModelValidator:
    """Production-ready validator for data engineering model instances."""

    def __init__(self,
                 schema_path: str = None,
                 rules_dir: str = None,
                 strict: bool = False,
                 output_format: str = "text"):
        """
        Initialize the validator.

        Args:
            schema_path: Path to JSON schema file
            rules_dir: Directory containing conformance rule YAML files
            strict: Treat warnings as errors
            output_format: Output format (text, json, junit)
        """
        self.schema_path = schema_path or "model/model.schema.yaml"
        self.rules_dir = rules_dir or "model/checks/rules"
        self.strict = strict
        self.output_format = output_format
        self.schema = None
        self.rules: List[ConformanceRule] = []
        self.report: Optional[ValidationReport] = None

        # Load schema
        self._load_schema()

        # Load rules
        self._load_rules()

    def _load_schema(self):
        """Load and parse JSON schema."""
        schema_file = Path(self.schema_path)
        if not schema_file.exists():
            print(f"Warning: Schema file not found: {self.schema_path}")
            return

        try:
            with open(schema_file, 'r') as f:
                self.schema = yaml.safe_load(f)
        except Exception as e:
            print(f"Warning: Failed to load schema: {e}")

    def _load_rules(self):
        """Load conformance rules from YAML files."""
        rules_path = Path(self.rules_dir)
        if not rules_path.exists():
            return

        for rule_file in rules_path.glob("*.yaml"):
            try:
                with open(rule_file, 'r') as f:
                    rules_data = yaml.safe_load(f)

                # Support both single rule and array of rules
                if isinstance(rules_data, dict):
                    if 'rules' in rules_data:
                        # Multiple rules in one file
                        for rule_data in rules_data['rules']:
                            self.rules.append(ConformanceRule(rule_data, str(rule_file)))
                    else:
                        # Single rule
                        self.rules.append(ConformanceRule(rules_data, str(rule_file)))
                elif isinstance(rules_data, list):
                    # Array of rules
                    for rule_data in rules_data:
                        self.rules.append(ConformanceRule(rule_data, str(rule_file)))

            except Exception as e:
                print(f"Warning: Failed to load rule file {rule_file}: {e}")

    def validate_file(self, filepath: str) -> ValidationReport:
        """
        Validate a single model file.

        Args:
            filepath: Path to model YAML file

        Returns:
            ValidationReport with all issues found
        """
        self.report = ValidationReport(model_file=filepath)

        try:
            # Load model with line number tracking
            with open(filepath, 'r') as f:
                model_content = f.read()
                # Handle multi-document YAML (e.g., frontmatter + model)
                documents = list(yaml.safe_load_all(model_content))

                if len(documents) == 0:
                    self.report.add_error("Empty or invalid YAML file", file_path=filepath)
                    return self.report
                elif len(documents) == 1:
                    model = documents[0]
                else:
                    # Multiple documents: assume first is frontmatter, second is model
                    model = documents[1]

            if model is None:
                self.report.add_error("Empty or invalid YAML file", file_path=filepath)
                return self.report

            # Run validation checks in order
            self._validate_json_schema(model, filepath)
            self._validate_uid_format(model, filepath)
            self._validate_uid_uniqueness(model, filepath)
            self._validate_cross_references(model, filepath)
            self._validate_required_fields(model, filepath)
            self._validate_conformance_rules(model, filepath)

        except yaml.YAMLError as e:
            line_num = getattr(e, 'problem_mark', None)
            line = line_num.line + 1 if line_num else None
            self.report.add_error(
                f"YAML parsing error: {e}",
                file_path=filepath,
                line_number=line
            )
        except FileNotFoundError:
            self.report.add_error(f"File not found: {filepath}")
        except Exception as e:
            self.report.add_error(
                f"Unexpected error during validation: {e}",
                file_path=filepath
            )

        return self.report

    def _validate_json_schema(self, model: Dict, filepath: str):
        """Validate model against JSON Schema."""
        if not JSONSCHEMA_AVAILABLE:
            self.report.add_warning(
                "jsonschema library not installed. Install with: pip install jsonschema",
                rule_id="schema-validation"
            )
            return

        if self.schema is None:
            return

        try:
            # Create validator with proper schema resolution
            schema_dir = Path(self.schema_path).parent.absolute()
            resolver = RefResolver(
                base_uri=f"file://{schema_dir}/",
                referrer=self.schema
            )
            validator = Draft202012Validator(self.schema, resolver=resolver)

            # Validate and collect errors
            errors = sorted(validator.iter_errors(model), key=lambda e: e.path)

            for error in errors:
                path = ".".join(str(p) for p in error.path) if error.path else "root"
                self.report.add_error(
                    f"Schema validation failed at '{path}': {error.message}",
                    rule_id="json-schema",
                    file_path=filepath
                )

            if not errors:
                self.report.add_pass("JSON Schema validation passed")

        except Exception as e:
            self.report.add_warning(
                f"Schema validation error: {e}",
                rule_id="schema-validation"
            )

    def _validate_uid_format(self, model: Dict, filepath: str):
        """Validate UID format: {type_code}-{kebab-name}."""
        uid_patterns = {
            'system': r'^sys-[a-z0-9-]+$',
            'domain': r'^dom-[a-z0-9-]+$',
            'pipeline': r'^pip-[a-z0-9-]+$',
            'stage': r'^stg-[a-z0-9-]+$',
            'transform': r'^trf-[a-z0-9-]+$',
            'dataset': r'^ds-[a-z0-9-]+$',
            'check': r'^chk-[a-z0-9-]+$',
            'contract': r'^ctr-[a-z0-9-]+$',
            'lineage': r'^lin-[a-z0-9-]+$',
            'schedule': r'^sch-[a-z0-9-]+$',
        }

        valid_count = 0

        # Check system ID
        if 'system' in model and 'id' in model['system']:
            sys_id = model['system']['id']
            if not re.match(uid_patterns['system'], sys_id):
                self.report.add_error(
                    f"Invalid system ID format: '{sys_id}'. Expected pattern: sys-{{kebab-name}}",
                    rule_id="uid-format",
                    entity_type="system",
                    entity_id=sys_id,
                    file_path=filepath
                )
            else:
                valid_count += 1

        # Check domains
        for idx, domain in enumerate(model.get('domains', [])):
            if 'id' in domain:
                dom_id = domain['id']
                if not re.match(uid_patterns['domain'], dom_id):
                    self.report.add_error(
                        f"Invalid domain ID format: '{dom_id}'. Expected pattern: dom-{{kebab-name}}",
                        rule_id="uid-format",
                        entity_type="domain",
                        entity_id=dom_id,
                        file_path=filepath
                    )
                else:
                    valid_count += 1

        # Check pipelines and stages
        for pipeline in model.get('pipelines', []):
            if 'id' in pipeline:
                pip_id = pipeline['id']
                if not re.match(uid_patterns['pipeline'], pip_id):
                    self.report.add_error(
                        f"Invalid pipeline ID format: '{pip_id}'. Expected pattern: pip-{{kebab-name}}",
                        rule_id="uid-format",
                        entity_type="pipeline",
                        entity_id=pip_id,
                        file_path=filepath
                    )
                else:
                    valid_count += 1

            for stage in pipeline.get('stages', []):
                if 'id' in stage:
                    stg_id = stage['id']
                    if not re.match(uid_patterns['stage'], stg_id):
                        self.report.add_error(
                            f"Invalid stage ID format: '{stg_id}'. Expected pattern: stg-{{kebab-name}}",
                            rule_id="uid-format",
                            entity_type="stage",
                            entity_id=stg_id,
                            file_path=filepath
                        )
                    else:
                        valid_count += 1

                for transform in stage.get('transforms', []):
                    if 'id' in transform:
                        trf_id = transform['id']
                        if not re.match(uid_patterns['transform'], trf_id):
                            self.report.add_error(
                                f"Invalid transform ID format: '{trf_id}'. Expected pattern: trf-{{kebab-name}}",
                                rule_id="uid-format",
                                entity_type="transform",
                                entity_id=trf_id,
                                file_path=filepath
                            )
                        else:
                            valid_count += 1

        # Check datasets
        for dataset in model.get('datasets', []):
            if 'id' in dataset:
                ds_id = dataset['id']
                if not re.match(uid_patterns['dataset'], ds_id):
                    self.report.add_error(
                        f"Invalid dataset ID format: '{ds_id}'. Expected pattern: ds-{{kebab-name}}",
                        rule_id="uid-format",
                        entity_type="dataset",
                        entity_id=ds_id,
                        file_path=filepath
                    )
                else:
                    valid_count += 1

        # Check checks
        for check in model.get('checks', []):
            if 'id' in check:
                chk_id = check['id']
                if not re.match(uid_patterns['check'], chk_id):
                    self.report.add_error(
                        f"Invalid check ID format: '{chk_id}'. Expected pattern: chk-{{kebab-name}}",
                        rule_id="uid-format",
                        entity_type="check",
                        entity_id=chk_id,
                        file_path=filepath
                    )
                else:
                    valid_count += 1

        # Check contracts
        for contract in model.get('contracts', []):
            if 'id' in contract:
                ctr_id = contract['id']
                if not re.match(uid_patterns['contract'], ctr_id):
                    self.report.add_error(
                        f"Invalid contract ID format: '{ctr_id}'. Expected pattern: ctr-{{kebab-name}}",
                        rule_id="uid-format",
                        entity_type="contract",
                        entity_id=ctr_id,
                        file_path=filepath
                    )
                else:
                    valid_count += 1

        # Check lineage
        for lineage in model.get('lineage', []):
            if 'id' in lineage:
                lin_id = lineage['id']
                if not re.match(uid_patterns['lineage'], lin_id):
                    self.report.add_error(
                        f"Invalid lineage ID format: '{lin_id}'. Expected pattern: lin-{{kebab-name}}",
                        rule_id="uid-format",
                        entity_type="lineage",
                        entity_id=lin_id,
                        file_path=filepath
                    )
                else:
                    valid_count += 1

        if valid_count > 0:
            self.report.add_pass(f"UID format validation passed for {valid_count} entities")

    def _validate_uid_uniqueness(self, model: Dict, filepath: str):
        """Ensure all UIDs are unique across the model."""
        all_uids: Dict[str, List[str]] = {}  # uid -> [entity_types]

        def collect_uid(uid: str, entity_type: str):
            if uid in all_uids:
                all_uids[uid].append(entity_type)
            else:
                all_uids[uid] = [entity_type]

        # Collect all UIDs
        if 'system' in model and 'id' in model['system']:
            collect_uid(model['system']['id'], 'system')

        for domain in model.get('domains', []):
            if 'id' in domain:
                collect_uid(domain['id'], 'domain')

        for pipeline in model.get('pipelines', []):
            if 'id' in pipeline:
                collect_uid(pipeline['id'], 'pipeline')
            for stage in pipeline.get('stages', []):
                if 'id' in stage:
                    collect_uid(stage['id'], 'stage')
                for transform in stage.get('transforms', []):
                    if 'id' in transform:
                        collect_uid(transform['id'], 'transform')

        for dataset in model.get('datasets', []):
            if 'id' in dataset:
                collect_uid(dataset['id'], 'dataset')

        for check in model.get('checks', []):
            if 'id' in check:
                collect_uid(check['id'], 'check')

        for contract in model.get('contracts', []):
            if 'id' in contract:
                collect_uid(contract['id'], 'contract')

        for lineage in model.get('lineage', []):
            if 'id' in lineage:
                collect_uid(lineage['id'], 'lineage')

        # Report duplicates
        duplicates = {uid: types for uid, types in all_uids.items() if len(types) > 1}

        if duplicates:
            for uid, entity_types in duplicates.items():
                self.report.add_error(
                    f"Duplicate UID '{uid}' found in {len(entity_types)} entities: {', '.join(entity_types)}",
                    rule_id="uid-uniqueness",
                    entity_id=uid,
                    file_path=filepath
                )
        else:
            self.report.add_pass(f"All UIDs are unique ({len(all_uids)} total)")

    def _validate_cross_references(self, model: Dict, filepath: str):
        """Validate that all UID references resolve."""
        # Collect all IDs by type
        dataset_ids = {ds['id'] for ds in model.get('datasets', []) if 'id' in ds}
        stage_ids = set()
        pipeline_ids = {p['id'] for p in model.get('pipelines', []) if 'id' in p}
        transform_ids = set()

        for pipeline in model.get('pipelines', []):
            for stage in pipeline.get('stages', []):
                if 'id' in stage:
                    stage_ids.add(stage['id'])
                for transform in stage.get('transforms', []):
                    if 'id' in transform:
                        transform_ids.add(transform['id'])

        issues_found = 0

        # Check stage inputs/outputs
        for pipeline in model.get('pipelines', []):
            for stage in pipeline.get('stages', []):
                stage_id = stage.get('id', 'unknown')

                for input_ds in stage.get('inputs', []):
                    if input_ds not in dataset_ids:
                        self.report.add_error(
                            f"Stage '{stage_id}' references non-existent input dataset: '{input_ds}'",
                            rule_id="cross-reference",
                            entity_type="stage",
                            entity_id=stage_id,
                            file_path=filepath
                        )
                        issues_found += 1

                for output_ds in stage.get('outputs', []):
                    if output_ds not in dataset_ids:
                        self.report.add_error(
                            f"Stage '{stage_id}' references non-existent output dataset: '{output_ds}'",
                            rule_id="cross-reference",
                            entity_type="stage",
                            entity_id=stage_id,
                            file_path=filepath
                        )
                        issues_found += 1

                # Check depends_on references
                for dep_stage in stage.get('depends_on', []):
                    if dep_stage not in stage_ids:
                        self.report.add_error(
                            f"Stage '{stage_id}' depends on non-existent stage: '{dep_stage}'",
                            rule_id="cross-reference",
                            entity_type="stage",
                            entity_id=stage_id,
                            file_path=filepath
                        )
                        issues_found += 1

        # Check lineage references
        for lineage in model.get('lineage', []):
            lineage_id = lineage.get('id', 'unknown')
            upstream = lineage.get('upstream')
            downstream = lineage.get('downstream')
            transform = lineage.get('transform')

            if upstream and upstream not in dataset_ids:
                self.report.add_error(
                    f"Lineage '{lineage_id}' references non-existent upstream dataset: '{upstream}'",
                    rule_id="cross-reference",
                    entity_type="lineage",
                    entity_id=lineage_id,
                    file_path=filepath
                )
                issues_found += 1

            if downstream and downstream not in dataset_ids:
                self.report.add_error(
                    f"Lineage '{lineage_id}' references non-existent downstream dataset: '{downstream}'",
                    rule_id="cross-reference",
                    entity_type="lineage",
                    entity_id=lineage_id,
                    file_path=filepath
                )
                issues_found += 1

            if transform and transform not in transform_ids:
                self.report.add_warning(
                    f"Lineage '{lineage_id}' references non-existent transform: '{transform}'",
                    rule_id="cross-reference",
                    entity_type="lineage",
                    entity_id=lineage_id,
                    file_path=filepath
                )

        # Check contracts
        for contract in model.get('contracts', []):
            contract_id = contract.get('id', 'unknown')
            dataset_ref = contract.get('dataset')
            if dataset_ref and dataset_ref not in dataset_ids:
                self.report.add_error(
                    f"Contract '{contract_id}' references non-existent dataset: '{dataset_ref}'",
                    rule_id="cross-reference",
                    entity_type="contract",
                    entity_id=contract_id,
                    file_path=filepath
                )
                issues_found += 1

        # Check checks
        for check in model.get('checks', []):
            check_id = check.get('id', 'unknown')
            dataset_ref = check.get('dataset')
            if dataset_ref and dataset_ref not in dataset_ids:
                self.report.add_error(
                    f"Check '{check_id}' references non-existent dataset: '{dataset_ref}'",
                    rule_id="cross-reference",
                    entity_type="check",
                    entity_id=check_id,
                    file_path=filepath
                )
                issues_found += 1

        # Check domain pipeline references
        for domain in model.get('domains', []):
            domain_id = domain.get('id', 'unknown')
            for pipeline_ref in domain.get('pipelines', []):
                if pipeline_ref not in pipeline_ids:
                    self.report.add_error(
                        f"Domain '{domain_id}' references non-existent pipeline: '{pipeline_ref}'",
                        rule_id="cross-reference",
                        entity_type="domain",
                        entity_id=domain_id,
                        file_path=filepath
                    )
                    issues_found += 1

        if issues_found == 0:
            self.report.add_pass("All cross-references resolve correctly")

    def _validate_required_fields(self, model: Dict, filepath: str):
        """Validate that required fields are present."""
        if 'system' not in model:
            self.report.add_error(
                "Missing required top-level field: 'system'",
                rule_id="required-fields",
                file_path=filepath
            )
            return

        system = model['system']
        required_system_fields = ['id', 'name', 'domains']

        for field in required_system_fields:
            if field not in system:
                self.report.add_error(
                    f"System missing required field: '{field}'",
                    rule_id="required-fields",
                    entity_type="system",
                    file_path=filepath
                )

        # Check domain required fields
        for domain in model.get('domains', []):
            domain_id = domain.get('id', 'unknown')
            if 'name' not in domain:
                self.report.add_error(
                    f"Domain '{domain_id}' missing required field: 'name'",
                    rule_id="required-fields",
                    entity_type="domain",
                    entity_id=domain_id,
                    file_path=filepath
                )

        # Check pipeline required fields
        for pipeline in model.get('pipelines', []):
            pipeline_id = pipeline.get('id', 'unknown')
            required_pipeline_fields = ['name', 'mode', 'stages']
            for field in required_pipeline_fields:
                if field not in pipeline:
                    self.report.add_error(
                        f"Pipeline '{pipeline_id}' missing required field: '{field}'",
                        rule_id="required-fields",
                        entity_type="pipeline",
                        entity_id=pipeline_id,
                        file_path=filepath
                    )

        # Check dataset required fields
        for dataset in model.get('datasets', []):
            dataset_id = dataset.get('id', 'unknown')
            required_dataset_fields = ['name', 'type', 'format']
            for field in required_dataset_fields:
                if field not in dataset:
                    self.report.add_error(
                        f"Dataset '{dataset_id}' missing required field: '{field}'",
                        rule_id="required-fields",
                        entity_type="dataset",
                        entity_id=dataset_id,
                        file_path=filepath
                    )

        if not self.report.errors:
            self.report.add_pass("Required fields validation passed")

    def _validate_conformance_rules(self, model: Dict, filepath: str):
        """Evaluate custom conformance rules."""
        if not self.rules:
            return

        rules_evaluated = 0
        for rule in self.rules:
            issues = rule.evaluate(model, JSONPATH_AVAILABLE)
            for issue in issues:
                issue.file_path = filepath
                if issue.severity == Severity.ERROR:
                    self.report.errors.append(issue)
                elif issue.severity == Severity.WARNING:
                    self.report.warnings.append(issue)
                elif issue.severity == Severity.SUGGESTION:
                    self.report.suggestions.append(issue)
            rules_evaluated += 1

        if rules_evaluated > 0:
            self.report.add_pass(f"Evaluated {rules_evaluated} conformance rules")

    def format_output(self, report: ValidationReport) -> str:
        """Format validation report based on output format."""
        if self.output_format == "json":
            return self._format_json(report)
        elif self.output_format == "junit":
            return self._format_junit(report)
        else:
            return self._format_text(report)

    def _format_text(self, report: ValidationReport) -> str:
        """Format report as human-readable text."""
        lines = []
        lines.append("")
        lines.append("=" * 80)
        lines.append(f"Validation Report: {report.model_file}")
        lines.append(f"Timestamp: {report.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 80)
        lines.append("")

        # Passes
        if report.passes:
            lines.append("PASSED CHECKS:")
            for msg in report.passes[:10]:
                lines.append(f"  ✓ {msg}")
            if len(report.passes) > 10:
                lines.append(f"  ... and {len(report.passes) - 10} more")
            lines.append("")

        # Suggestions
        if report.suggestions:
            lines.append("SUGGESTIONS:")
            for issue in report.suggestions:
                lines.append(f"  💡 {issue.format_text()}")
            lines.append("")

        # Warnings
        if report.warnings:
            lines.append("WARNINGS:")
            for issue in report.warnings:
                lines.append(f"  ⚠  {issue.format_text()}")
            lines.append("")

        # Errors
        if report.errors:
            lines.append("ERRORS:")
            for issue in report.errors:
                lines.append(f"  ✗ {issue.format_text()}")
            lines.append("")

        # Summary
        summary = report.get_summary()
        lines.append("=" * 80)
        lines.append(f"SUMMARY: {summary['passes']} passed, {summary['suggestions']} suggestions, "
                    f"{summary['warnings']} warnings, {summary['errors']} errors")
        lines.append("=" * 80)

        if report.has_errors():
            lines.append("Result: FAILED")
        elif report.has_warnings() and self.strict:
            lines.append("Result: FAILED (strict mode - warnings treated as errors)")
        else:
            lines.append("Result: PASSED")

        lines.append("")
        return "\n".join(lines)

    def _format_json(self, report: ValidationReport) -> str:
        """Format report as JSON."""
        output = {
            'model_file': report.model_file,
            'timestamp': report.timestamp.isoformat(),
            'summary': report.get_summary(),
            'errors': [issue.to_dict() for issue in report.errors],
            'warnings': [issue.to_dict() for issue in report.warnings],
            'suggestions': [issue.to_dict() for issue in report.suggestions],
            'passes': report.passes,
            'result': 'FAILED' if report.has_errors() or (report.has_warnings() and self.strict) else 'PASSED'
        }
        return json.dumps(output, indent=2)

    def _format_junit(self, report: ValidationReport) -> str:
        """Format report as JUnit XML."""
        summary = report.get_summary()
        total_tests = summary['passes'] + summary['errors'] + summary['warnings']
        failures = summary['errors'] + (summary['warnings'] if self.strict else 0)

        lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<testsuite name="Model Validation" tests="{total_tests}" failures="{failures}" '
            f'errors="{summary["errors"]}" time="0">',
        ]

        # Add passed checks as test cases
        for pass_msg in report.passes:
            lines.append(f'  <testcase name="{self._xml_escape(pass_msg)}" classname="ModelValidation"/>')

        # Add errors as failed test cases
        for issue in report.errors:
            lines.append(f'  <testcase name="{self._xml_escape(issue.message)}" classname="ModelValidation">')
            lines.append(f'    <failure message="{self._xml_escape(issue.message)}" type="ERROR">')
            lines.append(f'      {self._xml_escape(issue.format_text())}')
            lines.append('    </failure>')
            lines.append('  </testcase>')

        # Add warnings as failed test cases (if strict mode)
        if self.strict:
            for issue in report.warnings:
                lines.append(f'  <testcase name="{self._xml_escape(issue.message)}" classname="ModelValidation">')
                lines.append(f'    <failure message="{self._xml_escape(issue.message)}" type="WARNING">')
                lines.append(f'      {self._xml_escape(issue.format_text())}')
                lines.append('    </failure>')
                lines.append('  </testcase>')

        lines.append('</testsuite>')
        return '\n'.join(lines)

    def _xml_escape(self, text: str) -> str:
        """Escape XML special characters."""
        return (text
                .replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;')
                .replace("'", '&apos;'))

    def get_exit_code(self, report: ValidationReport) -> int:
        """Determine exit code based on validation results."""
        if report.has_errors():
            return ExitCode.ERRORS
        elif report.has_warnings() and self.strict:
            return ExitCode.ERRORS
        elif report.has_warnings():
            return ExitCode.WARNINGS
        else:
            return ExitCode.SUCCESS


def main():
    parser = argparse.ArgumentParser(
        description='Validate data engineering model instances',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --model model.example.yaml
  %(prog)s --model model.yaml --strict --output json
  %(prog)s --model model.yaml --rules custom-rules/ --output junit

Exit Codes:
  0 - Validation passed (no errors)
  1 - Validation failed (errors found)
  2 - Warnings found (only when not in strict mode)
        """
    )

    parser.add_argument(
        '--model',
        required=True,
        help='Path to model YAML file to validate'
    )

    parser.add_argument(
        '--schema',
        default='model/model.schema.yaml',
        help='Path to JSON schema file (default: model/model.schema.yaml)'
    )

    parser.add_argument(
        '--rules',
        default='model/checks/rules',
        help='Path to conformance rules directory (default: model/checks/rules/)'
    )

    parser.add_argument(
        '--strict',
        action='store_true',
        help='Treat warnings as errors'
    )

    parser.add_argument(
        '--output',
        choices=['text', 'json', 'junit'],
        default='text',
        help='Output format (default: text)'
    )

    args = parser.parse_args()

    # Check for optional dependencies
    if not JSONSCHEMA_AVAILABLE:
        print("Warning: jsonschema library not installed. Schema validation will be skipped.")
        print("Install with: pip install jsonschema")
        print()

    if not JSONPATH_AVAILABLE:
        print("Warning: jsonpath-ng library not installed. Advanced rule selectors will be limited.")
        print("Install with: pip install jsonpath-ng")
        print()

    # Validate file exists
    if not Path(args.model).exists():
        print(f"Error: Model file not found: {args.model}")
        sys.exit(ExitCode.ERRORS)

    # Run validation
    validator = ModelValidator(
        schema_path=args.schema,
        rules_dir=args.rules,
        strict=args.strict,
        output_format=args.output
    )

    report = validator.validate_file(args.model)

    # Output results
    output = validator.format_output(report)
    print(output)

    # Exit with appropriate code
    exit_code = validator.get_exit_code(report)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
