#!/usr/bin/env python3
"""Tải dữ liệu cần dùng từ UCI."""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from ml_assignment.data import download_all


paths = download_all(PROJECT_ROOT)
for name, path in paths.items():
    print(name + ":", path)
