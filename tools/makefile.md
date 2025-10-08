# Makefile Targets

This document describes the available `make` targets for building, testing, and validating the Data Engineering Taxonomy & Logical Model project.

**Note**: This is a documentation-only file. To implement actual Makefile targets, create a `Makefile` in the repository root using this specification.

---

## Prerequisites

- Python 3.9+ (for validator and scripts)
- `pip` (for installing Python dependencies)
- `yamllint` (optional, for YAML linting)
- `graphviz` and `plantuml` (optional, for diagram generation)

---

## Installation

```bash
make install
```

**Description**: Installs all Python dependencies required for validation, testing, and scripting.

**Implementation**:
```makefile
install:
	pip install -r model/validators/requirements.txt
	pip install -r tests/requirements.txt  # If exists
	pip install yamllint
```

---

## Validation

### Validate All Examples

```bash
make validate
```

**Description**: Validates all model instances in `/model/examples/` against the schema and conformance rules.

**Implementation**:
```makefile
validate:
	python model/validators/validate.py model/examples/**/*.yaml
	@echo "✅ All examples validated successfully."
```

**Exit Code**: 0 if all pass, non-zero if any fail.

---

### Validate Single File

```bash
make validate-file FILE=model/examples/retail/model.example.yaml
```

**Description**: Validates a specific model file.

**Implementation**:
```makefile
validate-file:
	@if [ -z "$(FILE)" ]; then \
		echo "❌ Error: FILE not specified. Usage: make validate-file FILE=path/to/file.yaml"; \
		exit 1; \
	fi
	python model/validators/validate.py $(FILE)
```

---

### Validate Golden Tests

```bash
make validate-golden
```

**Description**: Validates all golden test examples in `/tests/golden/`.

**Implementation**:
```makefile
validate-golden:
	python model/validators/validate.py tests/golden/**/*.yaml
	@echo "✅ All golden examples validated successfully."
```

---

## Testing

### Run All Tests

```bash
make test
```

**Description**: Runs all unit tests, integration tests, and negative test cases.

**Implementation**:
```makefile
test:
	pytest tests/ -v
	@echo "✅ All tests passed."
```

**Test Coverage**:
- Schema validation tests
- Conformance rule tests
- UID uniqueness tests
- Cross-reference resolution tests
- Negative test cases (expected failures)

---

### Run Specific Test Suite

```bash
make test-suite SUITE=tests/test_schema.py
```

**Description**: Runs a specific test file.

**Implementation**:
```makefile
test-suite:
	@if [ -z "$(SUITE)" ]; then \
		echo "❌ Error: SUITE not specified. Usage: make test-suite SUITE=tests/test_schema.py"; \
		exit 1; \
	fi
	pytest $(SUITE) -v
```

---

## Linting

### Lint YAML Files

```bash
make lint
```

**Description**: Lints all YAML files for syntax and style issues.

**Implementation**:
```makefile
lint:
	yamllint taxonomy/ model/ tests/
	@echo "✅ YAML files are lint-clean."
```

**Configuration**: Uses `.yamllint` config file (to be created).

---

### Lint Python Files

```bash
make lint-python
```

**Description**: Lints Python scripts and validator code.

**Implementation**:
```makefile
lint-python:
	flake8 model/validators/ tools/scripts/ tests/
	@echo "✅ Python files are lint-clean."
```

---

## Link Checking

### Check Cross-References

```bash
make check-links
```

**Description**: Verifies that all UID cross-references in model instances and taxonomy files resolve correctly.

**Implementation**:
```makefile
check-links:
	python tools/scripts/check_links.py
	@echo "✅ All UID references resolve correctly."
```

**Checks**:
- `uses_patterns` references exist in taxonomy
- `dataset` references exist in model
- `related_patterns` UIDs are valid
- No orphan UIDs

---

## Documentation

### Build Documentation Site

```bash
make build-docs
```

**Description**: Generates static documentation site (if using MkDocs or similar).

**Implementation**:
```makefile
build-docs:
	mkdocs build
	@echo "✅ Documentation built successfully. Output: site/"
```

**Serve Locally**:
```bash
make serve-docs
```

**Implementation**:
```makefile
serve-docs:
	mkdocs serve
	@echo "📖 Docs served at http://localhost:8000"
```

---

## Diagram Generation

### Generate All Diagrams

```bash
make diagrams
```

**Description**: Generates lineage graphs, pipeline flows, and ER diagrams for all examples.

**Implementation**:
```makefile
diagrams:
	python tools/scripts/gen_diagrams.py all model/examples/ -o docs/diagrams/
	@echo "✅ Diagrams generated in docs/diagrams/"
```

---

### Generate Diagram for Specific Model

```bash
make diagram-lineage FILE=model/examples/retail/model.example.yaml
```

**Description**: Generates lineage diagram for a specific model.

**Implementation**:
```makefile
diagram-lineage:
	@if [ -z "$(FILE)" ]; then \
		echo "❌ Error: FILE not specified."; \
		exit 1; \
	fi
	python tools/scripts/gen_diagrams.py lineage $(FILE) -o docs/diagrams/
	dot -Tpng docs/diagrams/lineage.dot -o docs/diagrams/lineage.png
	@echo "✅ Lineage diagram generated: docs/diagrams/lineage.png"
```

---

## CI/CD

### Full CI Workflow

```bash
make ci
```

**Description**: Runs all checks required for CI (validation, testing, linting, link checking).

**Implementation**:
```makefile
ci: lint validate test check-links
	@echo "✅ All CI checks passed. Ready to merge."
```

**Exit Code**: 0 if all pass, non-zero if any fail.

---

### Pre-Commit Hook

```bash
make pre-commit
```

**Description**: Runs lightweight checks before committing (lint + validate changed files).

**Implementation**:
```makefile
pre-commit:
	@echo "Running pre-commit checks..."
	yamllint $(shell git diff --cached --name-only --diff-filter=ACM | grep -E '\.(yaml|yml)$$')
	@echo "✅ Pre-commit checks passed."
```

---

## Cleanup

### Clean Generated Files

```bash
make clean
```

**Description**: Removes generated diagrams, build artifacts, and test outputs.

**Implementation**:
```makefile
clean:
	rm -rf docs/diagrams/*.png
	rm -rf docs/diagrams/*.svg
	rm -rf site/  # MkDocs output
	rm -rf __pycache__/
	rm -rf .pytest_cache/
	@echo "✅ Cleaned generated files."
```

---

## Release

### Tag and Prepare Release

```bash
make release VERSION=0.1.0
```

**Description**: Tags the repository and updates CHANGELOG for release.

**Implementation**:
```makefile
release:
	@if [ -z "$(VERSION)" ]; then \
		echo "❌ Error: VERSION not specified. Usage: make release VERSION=0.1.0"; \
		exit 1; \
	fi
	@echo "Tagging release $(VERSION)..."
	git tag -a v$(VERSION) -m "Release v$(VERSION)"
	@echo "✅ Tagged v$(VERSION). Push with: git push --tags"
```

---

### Build Release Bundle

```bash
make bundle
```

**Description**: Creates a distributable archive with all artifacts.

**Implementation**:
```makefile
bundle:
	mkdir -p release/
	tar -czf release/data-eng-taxonomy-v0.1.0.tar.gz \
		taxonomy/ model/ docs/ CHANGELOG.md README.md
	@echo "✅ Release bundle created: release/data-eng-taxonomy-v0.1.0.tar.gz"
```

---

## Help

### Show Available Targets

```bash
make help
```

**Implementation**:
```makefile
help:
	@echo "Available targets:"
	@echo "  install          - Install dependencies"
	@echo "  validate         - Validate all examples"
	@echo "  validate-file    - Validate specific file (FILE=path)"
	@echo "  test             - Run all tests"
	@echo "  lint             - Lint YAML files"
	@echo "  check-links      - Verify UID cross-references"
	@echo "  build-docs       - Build documentation site"
	@echo "  diagrams         - Generate all diagrams"
	@echo "  ci               - Run full CI workflow"
	@echo "  clean            - Remove generated files"
	@echo "  release          - Tag release (VERSION=x.y.z)"
	@echo "  help             - Show this message"
```

---

## Example Makefile

Save this as `Makefile` in the repository root:

```makefile
.PHONY: help install validate validate-file test lint check-links build-docs diagrams ci clean release

help:
	@echo "Available targets:"
	@echo "  install          - Install dependencies"
	@echo "  validate         - Validate all examples"
	@echo "  test             - Run all tests"
	@echo "  lint             - Lint YAML files"
	@echo "  check-links      - Verify UID cross-references"
	@echo "  ci               - Run full CI workflow"
	@echo "  clean            - Remove generated files"

install:
	pip install -r model/validators/requirements.txt
	pip install yamllint pytest

validate:
	python model/validators/validate.py model/examples/**/*.yaml

validate-file:
	python model/validators/validate.py $(FILE)

test:
	pytest tests/ -v

lint:
	yamllint taxonomy/ model/ tests/

check-links:
	python tools/scripts/check_links.py

build-docs:
	mkdocs build

diagrams:
	python tools/scripts/gen_diagrams.py all model/examples/ -o docs/diagrams/

ci: lint validate test check-links
	@echo "✅ All CI checks passed."

clean:
	rm -rf docs/diagrams/*.png docs/diagrams/*.svg site/ __pycache__/ .pytest_cache/

release:
	@if [ -z "$(VERSION)" ]; then echo "Usage: make release VERSION=x.y.z"; exit 1; fi
	git tag -a v$(VERSION) -m "Release v$(VERSION)"
	@echo "Tagged v$(VERSION). Push with: git push --tags"
```

---

## CI Integration Example

### GitHub Actions

```yaml
# .github/workflows/ci.yml
name: CI
on: [push, pull_request]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      - name: Install dependencies
        run: make install
      - name: Run CI checks
        run: make ci
```

---

**Next**: See `/tests/ci.md` (TBD) for detailed CI pipeline configuration and `/docs/40-governance-and-rfc.md` for release process.
