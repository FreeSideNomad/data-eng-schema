#!/usr/bin/env python3
"""
Validation Runner — Automated Test Suite for Data Engineering Models

Runs validator against:
1. All example models (should pass)
2. All golden test cases (should pass)
3. All negative test cases (should fail with expected errors)

Generates summary report for CI/CD integration.

Usage:
    python tools/scripts/run_all_validations.py
    python tools/scripts/run_all_validations.py --strict
    python tools/scripts/run_all_validations.py --output-dir reports/
"""

import sys
import json
import subprocess
from pathlib import Path
from typing import List, Dict, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import argparse


@dataclass
class TestResult:
    """Result of a single validation test."""
    file_path: str
    test_type: str  # "example" | "golden" | "negative"
    expected_result: str  # "pass" | "fail"
    actual_result: str  # "pass" | "fail"
    exit_code: int
    error_count: int
    warning_count: int
    output: str
    passed: bool = False

    def __post_init__(self):
        self.passed = self.expected_result == self.actual_result


@dataclass
class TestSuite:
    """Complete test suite results."""
    timestamp: datetime = field(default_factory=datetime.now)
    results: List[TestResult] = field(default_factory=list)
    total_tests: int = 0
    passed_tests: int = 0
    failed_tests: int = 0

    def add_result(self, result: TestResult):
        """Add test result and update counters."""
        self.results.append(result)
        self.total_tests += 1
        if result.passed:
            self.passed_tests += 1
        else:
            self.failed_tests += 1

    def get_summary(self) -> Dict:
        """Get summary statistics."""
        return {
            'timestamp': self.timestamp.isoformat(),
            'total_tests': self.total_tests,
            'passed': self.passed_tests,
            'failed': self.failed_tests,
            'pass_rate': f"{(self.passed_tests / self.total_tests * 100):.1f}%" if self.total_tests > 0 else "N/A"
        }


class ValidationRunner:
    """Orchestrates validation test suite."""

    def __init__(self, strict: bool = False, verbose: bool = False, output_dir: Path = None):
        self.strict = strict
        self.verbose = verbose
        self.output_dir = output_dir or Path("reports")
        self.validator_path = Path("model/validators/validate.py")
        self.suite = TestSuite()

        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def run_validator(self, model_path: Path, strict: bool = None) -> Tuple[int, str]:
        """
        Run validator on a single model file.

        Returns:
            (exit_code, output)
        """
        cmd = [
            sys.executable,
            str(self.validator_path),
            "--model", str(model_path),
            "--output", "json"
        ]

        if strict or (strict is None and self.strict):
            cmd.append("--strict")

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.returncode, result.stdout
        except subprocess.TimeoutExpired:
            return 124, json.dumps({"error": "Validation timeout after 30s"})
        except Exception as e:
            return 125, json.dumps({"error": f"Validation runner error: {e}"})

    def test_example_models(self):
        """Test all example models (should pass)."""
        print("\n" + "=" * 80)
        print("Testing Example Models (Expected: PASS)")
        print("=" * 80)

        example_dir = Path("model/examples")
        if not example_dir.exists():
            print(f"⚠️  Example directory not found: {example_dir}")
            return

        example_files = list(example_dir.glob("**/model.example.yaml"))
        example_files.append(Path("model/model.example.min.yaml"))

        for model_file in example_files:
            if not model_file.exists():
                continue

            print(f"\n📄 Testing: {model_file}")
            exit_code, output = self.run_validator(model_file)

            try:
                result_data = json.loads(output)
                error_count = result_data.get('summary', {}).get('errors', 0)
                warning_count = result_data.get('summary', {}).get('warnings', 0)
            except json.JSONDecodeError:
                error_count = -1
                warning_count = -1

            # Exit code 0 = success, exit code 2 = warnings only (still passes)
            actual_result = "pass" if exit_code in [0, 2] else "fail"
            result = TestResult(
                file_path=str(model_file),
                test_type="example",
                expected_result="pass",
                actual_result=actual_result,
                exit_code=exit_code,
                error_count=error_count,
                warning_count=warning_count,
                output=output
            )

            self.suite.add_result(result)

            if result.passed:
                print(f"   ✅ PASS (errors: {error_count}, warnings: {warning_count})")
            else:
                print(f"   ❌ FAIL (exit code: {exit_code}, errors: {error_count})")
                if self.verbose:
                    print(f"\n{output}\n")

    def test_golden_models(self):
        """Test all golden test cases (should pass)."""
        print("\n" + "=" * 80)
        print("Testing Golden Test Cases (Expected: PASS)")
        print("=" * 80)

        golden_dir = Path("tests/golden")
        if not golden_dir.exists():
            print(f"⚠️  Golden directory not found: {golden_dir}")
            return

        golden_files = list(golden_dir.glob("**/*.yaml"))

        for model_file in golden_files:
            print(f"\n📄 Testing: {model_file}")
            exit_code, output = self.run_validator(model_file)

            try:
                result_data = json.loads(output)
                error_count = result_data.get('summary', {}).get('errors', 0)
                warning_count = result_data.get('summary', {}).get('warnings', 0)
            except json.JSONDecodeError:
                error_count = -1
                warning_count = -1

            # Exit code 0 = success, exit code 2 = warnings only (still passes)
            actual_result = "pass" if exit_code in [0, 2] else "fail"
            result = TestResult(
                file_path=str(model_file),
                test_type="golden",
                expected_result="pass",
                actual_result=actual_result,
                exit_code=exit_code,
                error_count=error_count,
                warning_count=warning_count,
                output=output
            )

            self.suite.add_result(result)

            if result.passed:
                print(f"   ✅ PASS (errors: {error_count}, warnings: {warning_count})")
            else:
                print(f"   ❌ FAIL (exit code: {exit_code}, errors: {error_count})")
                if self.verbose:
                    print(f"\n{output}\n")

    def test_negative_cases(self):
        """Test all negative test cases (should fail)."""
        print("\n" + "=" * 80)
        print("Testing Negative Test Cases (Expected: FAIL)")
        print("=" * 80)

        negative_dir = Path("tests/data")
        if not negative_dir.exists():
            print(f"⚠️  Negative test directory not found: {negative_dir}")
            return

        negative_files = list(negative_dir.glob("bad-*.yaml"))

        for model_file in negative_files:
            print(f"\n📄 Testing: {model_file}")
            exit_code, output = self.run_validator(model_file)

            try:
                result_data = json.loads(output)
                error_count = result_data.get('summary', {}).get('errors', 0)
                warning_count = result_data.get('summary', {}).get('warnings', 0)
            except json.JSONDecodeError:
                error_count = -1
                warning_count = -1

            actual_result = "fail" if exit_code != 0 else "pass"
            result = TestResult(
                file_path=str(model_file),
                test_type="negative",
                expected_result="fail",
                actual_result=actual_result,
                exit_code=exit_code,
                error_count=error_count,
                warning_count=warning_count,
                output=output
            )

            self.suite.add_result(result)

            if result.passed:
                print(f"   ✅ PASS (correctly failed with {error_count} errors)")
            else:
                print(f"   ❌ FAIL (expected failure but passed!)")
                if self.verbose:
                    print(f"\n{output}\n")

    def generate_report(self):
        """Generate and save summary report."""
        print("\n" + "=" * 80)
        print("Validation Test Suite Summary")
        print("=" * 80)

        summary = self.suite.get_summary()

        print(f"\nTimestamp: {summary['timestamp']}")
        print(f"Total Tests: {summary['total_tests']}")
        print(f"Passed: {summary['passed']} ✅")
        print(f"Failed: {summary['failed']} ❌")
        print(f"Pass Rate: {summary['pass_rate']}")

        # Breakdown by test type
        print("\nBreakdown by Test Type:")
        for test_type in ["example", "golden", "negative"]:
            type_results = [r for r in self.suite.results if r.test_type == test_type]
            passed = sum(1 for r in type_results if r.passed)
            total = len(type_results)
            print(f"  {test_type.capitalize()}: {passed}/{total} passed")

        # List failures
        failures = [r for r in self.suite.results if not r.passed]
        if failures:
            print("\n" + "=" * 80)
            print("Failed Tests:")
            print("=" * 80)
            for failure in failures:
                print(f"\n❌ {failure.file_path}")
                print(f"   Type: {failure.test_type}")
                print(f"   Expected: {failure.expected_result}, Actual: {failure.actual_result}")
                print(f"   Exit Code: {failure.exit_code}")
                print(f"   Errors: {failure.error_count}, Warnings: {failure.warning_count}")

        # Save detailed JSON report
        report_file = self.output_dir / f"validation-report-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
        report_data = {
            'summary': summary,
            'results': [
                {
                    'file_path': r.file_path,
                    'test_type': r.test_type,
                    'expected': r.expected_result,
                    'actual': r.actual_result,
                    'passed': r.passed,
                    'exit_code': r.exit_code,
                    'errors': r.error_count,
                    'warnings': r.warning_count
                }
                for r in self.suite.results
            ]
        }

        with open(report_file, 'w') as f:
            json.dump(report_data, f, indent=2)

        print(f"\n📄 Detailed report saved to: {report_file}")

        # Save last run log
        last_run_file = Path("tests/last-run.txt")
        with open(last_run_file, 'w') as f:
            f.write(f"Validation Test Suite Run\n")
            f.write(f"{'=' * 80}\n")
            f.write(f"Timestamp: {summary['timestamp']}\n")
            f.write(f"Total Tests: {summary['total_tests']}\n")
            f.write(f"Passed: {summary['passed']}\n")
            f.write(f"Failed: {summary['failed']}\n")
            f.write(f"Pass Rate: {summary['pass_rate']}\n")
            f.write(f"\n")

            if failures:
                f.write(f"Failed Tests:\n")
                f.write(f"{'-' * 80}\n")
                for failure in failures:
                    f.write(f"{failure.file_path} ({failure.test_type})\n")
                    f.write(f"  Expected: {failure.expected_result}, Actual: {failure.actual_result}\n")
                    f.write(f"  Errors: {failure.error_count}, Warnings: {failure.warning_count}\n")
                    f.write(f"\n")
            else:
                f.write(f"All tests passed! ✅\n")

        print(f"📄 Last run log saved to: {last_run_file}")

        print("\n" + "=" * 80)
        if self.suite.failed_tests == 0:
            print("🎉 All validation tests passed!")
            print("=" * 80)
            return 0
        else:
            print(f"⚠️  {self.suite.failed_tests} test(s) failed")
            print("=" * 80)
            return 1

    def run_all(self) -> int:
        """
        Run complete test suite.

        Returns:
            Exit code (0 = success, 1 = failures)
        """
        print("=" * 80)
        print("Data Engineering Model Validation Test Suite")
        print("=" * 80)
        print(f"Strict Mode: {self.strict}")
        print(f"Verbose: {self.verbose}")
        print(f"Output Directory: {self.output_dir}")

        # Run all test categories
        self.test_example_models()
        self.test_golden_models()
        self.test_negative_cases()

        # Generate report and return exit code
        return self.generate_report()


def main():
    parser = argparse.ArgumentParser(
        description='Run validation test suite for data engineering models',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s
  %(prog)s --strict --verbose
  %(prog)s --output-dir build/reports/

Exit Codes:
  0 - All tests passed
  1 - One or more tests failed
        """
    )

    parser.add_argument(
        '--strict',
        action='store_true',
        help='Run validator in strict mode (warnings treated as errors)'
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Show detailed output for each test'
    )

    parser.add_argument(
        '--output-dir',
        type=Path,
        default=Path('reports'),
        help='Output directory for reports (default: reports/)'
    )

    args = parser.parse_args()

    # Check that validator exists
    validator_path = Path("model/validators/validate.py")
    if not validator_path.exists():
        print(f"Error: Validator not found at {validator_path}")
        print("Please run this script from the repository root.")
        sys.exit(1)

    # Run test suite
    runner = ValidationRunner(
        strict=args.strict,
        verbose=args.verbose,
        output_dir=args.output_dir
    )

    exit_code = runner.run_all()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
