"""Run controlled bookstore mutations in a disposable checkout copy."""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


MUTANTS = (
    ("M01", "pricing.py", "premium and subtotal >= 10000", "premium and subtotal > 10000"),
    ("M02", "pricing.py", "return 5\n", "return 6\n"),
    ("M03", "pricing.py", "subtotal >= 15000", "subtotal > 15000"),
    ("M04", "pricing.py", "return 1000\n", "return 1001\n"),
    ("M05", "pricing.py", "subtotal - discount", "subtotal + discount"),
    ("M06", "orders.py", "quantity > self.stock[sku]", "quantity >= self.stock[sku]"),
    ("M07", "orders.py", "self.stock[sku] -= quantity", "self.stock[sku] += quantity"),
    ("M08", "orders.py", "self.stock[order['sku']] += order['quantity']", "self.stock[order['sku']] -= order['quantity']"),
    ("M09", "orders.py", "unit_price <= 0", "unit_price <= 1"),
)

SUITES = {"starter": "tests/test_starter.py", "expanded": "tests"}


def run_suite(root, selection):
    try:
        result = subprocess.run(
            [sys.executable, "-B", "-m", "pytest", "-q", "--color=no",
             "-p", "no:cacheprovider", selection],
            cwd=root, capture_output=True, text=True, timeout=30, check=False,
        )
    except subprocess.TimeoutExpired:
        return {"outcome": "timeout"}
    failures = re.findall(r"^FAILED (\S+)", result.stdout, re.MULTILINE)
    if result.returncode == 0:
        passed = re.search(r"(\d+) passed", result.stdout)
        if passed:
            return {"outcome": "passed", "tests": int(passed[1])}
    if result.returncode == 1 and failures:
        return {"outcome": "killed", "tests": failures}
    return {"outcome": "invalid", "output": result.stdout + result.stderr}


def experiment(source, root):
    for directory in ("bookstore", "tests"):
        shutil.copytree(source / directory, root / directory, ignore=shutil.ignore_patterns("__pycache__"))

    baseline = {name: run_suite(root, selection) for name, selection in SUITES.items()}
    if any(result["outcome"] != "passed" for result in baseline.values()):
        raise SystemExit(json.dumps(baseline, indent=2))

    records = []
    for mutant_id, filename, original, replacement in MUTANTS:
        path = root / "bookstore" / filename
        original_source = path.read_text(encoding="utf-8")
        if original_source.count(original) != 1:
            raise SystemExit(f"{mutant_id} must match exactly once in {filename}")
        line = original_source[:original_source.index(original)].count("\n") + 1
        path.write_text(original_source.replace(original, replacement), encoding="utf-8")
        try:
            outcomes = {name: run_suite(root, selection) for name, selection in SUITES.items()}
        finally:
            path.write_text(original_source, encoding="utf-8")
        for result in outcomes.values():
            if result["outcome"] == "passed":
                result["outcome"] = "survived"
        records.append({
            "id": mutant_id,
            "file": f"bookstore/{filename}",
            "line": line,
            "original": original.strip(),
            "replacement": replacement.strip(),
            **outcomes,
        })
    return {"baseline": baseline, "mutants": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path.cwd())
    args = parser.parse_args()
    with TemporaryDirectory(prefix="bookstore-mutation-") as directory:
        report = experiment(args.source.resolve(), Path(directory))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
