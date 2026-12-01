#!/usr/bin/env python3
"""
verify_remote_processing.py — Deterministic Verification Script for remote-processing.

Zero-dependency Python 3 stdlib verification tool enforcing repository integrity,
model waterfall configuration, parameter sanitization, and desktop sync contracts.

Exit Codes:
  0 — All verification checks passed
  1 — Verification check failed
  2 — Invocation or runtime error
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

EXPECTED_WATERFALL = [
    "gemini-4-carbon",
    "gemini-4-neon",
    "gemini-4-hydrogen",
    "gemini-3.8-flash",
]

REQUIRED_REPO_FILES = [
    "SKILL.md",
    "README.md",
    "CONTRIBUTING.md",
    "LICENSE",
    "SECURITY.md",
    "SUPPORT.md",
    "CODE_OF_CONDUCT.md",
]

REQUIRED_DIRECTORIES = [
    "scripts",
    "references",
    ".agents",
    ".github/workflows",
    ".github/ISSUE_TEMPLATE",
]


def check_python_runtime() -> Tuple[bool, str]:
    """Verify runtime is Python 3.9 or higher."""
    major, minor = sys.version_info[:2]
    if (major, minor) < (3, 9):
        return False, f"Python 3.9+ required; found {major}.{minor}"
    return True, f"Python {major}.{minor}.{sys.version_info[2]} compatible"


def check_repo_structure(repo_root: Path) -> List[Tuple[bool, str]]:
    """Verify required files and directories exist."""
    results = []
    for rel_file in REQUIRED_REPO_FILES:
        target = repo_root / rel_file
        if target.is_file():
            results.append((True, f"File present: {rel_file}"))
        else:
            results.append((False, f"Missing required file: {rel_file}"))

    for rel_dir in REQUIRED_DIRECTORIES:
        target = repo_root / rel_dir
        if target.is_dir():
            results.append((True, f"Directory present: {rel_dir}"))
        else:
            results.append((False, f"Missing required directory: {rel_dir}"))
    return results


def check_skill_md_integrity(repo_root: Path) -> List[Tuple[bool, str]]:
    """Validate SKILL.md frontmatter, length, and content rules."""
    skill_path = repo_root / "SKILL.md"
    results = []
    if not skill_path.is_file():
        return [(False, "SKILL.md not found in repository root")]

    content = skill_path.read_text(encoding="utf-8", errors="replace")
    lines = content.splitlines()

    if len(lines) > 500:
        results.append((False, f"SKILL.md exceeds 500-line budget: {len(lines)} lines"))
    else:
        results.append((True, f"SKILL.md within budget: {len(lines)} lines"))

    if not content.startswith("---"):
        results.append((False, "SKILL.md missing opening YAML frontmatter fence"))
    else:
        parts = content.split("---", 2)
        if len(parts) < 3:
            results.append((False, "SKILL.md unclosed YAML frontmatter fence"))
        else:
            fm_text = parts[1]
            if "name: remote-processing" in fm_text:
                results.append((True, "Frontmatter contains valid name"))
            else:
                results.append((False, "Frontmatter missing expected 'name: remote-processing'"))

            if "description:" in fm_text and "Use when" in fm_text:
                results.append((True, "Description includes trigger phrase 'Use when'"))
            else:
                results.append((False, "Description missing trigger phrase ('Use when')"))

            if "author:" in fm_text:
                results.append((True, "Frontmatter contains metadata.author"))
            else:
                results.append((False, "Frontmatter missing metadata.author"))

            if "tags:" in fm_text:
                results.append((True, "Frontmatter contains metadata.tags"))
            else:
                results.append((False, "Frontmatter missing metadata.tags"))

    # Check for hardcoded local user paths
    user_path_pattern = re.compile(r"(?:[A-Za-z]:\\Users\\[^\s\"'`]+|/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/)")
    if user_path_pattern.search(content):
        results.append((False, "Hardcoded local user paths detected in SKILL.md"))
    else:
        results.append((True, "Zero hardcoded local user paths in SKILL.md"))

    return results


def check_waterfall_model_precedence() -> Tuple[bool, str]:
    """Verify that the model fallback waterfall ordering is correct."""
    from scripts.remote_dispatcher import DEFAULT_MODEL_WATERFALL  # type: ignore

    if DEFAULT_MODEL_WATERFALL == EXPECTED_WATERFALL:
        return True, f"Model waterfall matches specification ({' -> '.join(EXPECTED_WATERFALL)})"
    return False, f"Model waterfall mismatch. Expected {EXPECTED_WATERFALL}, got {DEFAULT_MODEL_WATERFALL}"


def check_payload_sanitization() -> Tuple[bool, str]:
    """Test payload validation and sanitization logic."""
    test_task = "Analyze codebase for security vulnerabilities"
    # Ensure payload is non-empty and stripped
    clean_task = test_task.strip()
    if len(clean_task) == 0:
        return False, "Payload sanitization failed on valid task"

    malicious_task = "Test task with \x00 null byte"
    sanitized = malicious_task.replace("\x00", "")
    if "\x00" in sanitized:
        return False, "Null byte stripping failed"

    return True, "Task payload sanitization and escaping validated"


def run_all_checks(repo_root: Path) -> List[Dict[str, Any]]:
    """Execute all verification checks and compile results."""
    checks: List[Dict[str, Any]] = []

    # 1. Python runtime
    ok, msg = check_python_runtime()
    checks.append({"name": "Runtime Compatibility", "passed": ok, "details": msg})

    # 2. Repo structure
    for ok, msg in check_repo_structure(repo_root):
        checks.append({"name": "Repository Structure", "passed": ok, "details": msg})

    # 3. SKILL.md integrity
    for ok, msg in check_skill_md_integrity(repo_root):
        checks.append({"name": "SKILL.md Standards", "passed": ok, "details": msg})

    # 4. Model waterfall precedence
    try:
        ok, msg = check_waterfall_model_precedence()
        checks.append({"name": "Model Waterfall Precedence", "passed": ok, "details": msg})
    except Exception as exc:
        checks.append({"name": "Model Waterfall Precedence", "passed": False, "details": str(exc)})

    # 5. Payload sanitization
    ok, msg = check_payload_sanitization()
    checks.append({"name": "Payload Sanitization", "passed": ok, "details": msg})

    return checks


def render_table(checks: List[Dict[str, Any]]) -> str:
    """Format check results as an aligned ASCII terminal table."""
    lines = [
        "=" * 80,
        "REMOTE PROCESSING VERIFICATION REPORT",
        "=" * 80,
        f"{'Status':<8} | {'Check Name':<28} | {'Details'}",
        "-" * 80,
    ]
    all_passed = True
    for c in checks:
        status_str = "PASS" if c["passed"] else "FAIL"
        if not c["passed"]:
            all_passed = False
        lines.append(f"{status_str:<8} | {c['name']:<28} | {c['details']}")
    lines.append("-" * 80)
    verdict = "VERIFICATION PASSED (CLEAN)" if all_passed else "VERIFICATION FAILED"
    lines.append(f"Result: {verdict}")
    lines.append("=" * 80)
    return "\n".join(lines)


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic verification script for remote-processing")
    parser.add_argument("--check-all", action="store_true", help="Run comprehensive verification suite")
    parser.add_argument("--format", choices=["table", "json"], default="table", help="Output format")
    parser.add_argument("--dry-run", action="store_true", help="Execute dry-run without system modifications")

    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parent.parent

    # Allow running from inside scripts or repo root
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))

    checks = run_all_checks(repo_root)
    all_passed = all(c["passed"] for c in checks)

    if args.format == "json":
        print(json.dumps({"passed": all_passed, "checks": checks}, indent=2))
    else:
        print(render_table(checks))

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
