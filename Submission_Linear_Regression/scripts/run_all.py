#!/usr/bin/env python3
"""Chạy hai bài toán và lưu kết quả."""

import argparse
import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from ml_assignment.data import download_all
from ml_assignment.problem1 import run as run_problem1
from ml_assignment.problem2 import run as run_problem2


parser = argparse.ArgumentParser()
parser.add_argument("--quick", action="store_true")
args = parser.parse_args()

download_all(PROJECT_ROOT)
results = {
    "problem1": run_problem1(PROJECT_ROOT, quick=args.quick),
    "problem2": run_problem2(PROJECT_ROOT, quick=args.quick),
}
print(json.dumps(results, indent=2, ensure_ascii=False))
