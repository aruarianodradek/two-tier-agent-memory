#!/usr/bin/env python3
"""Mechanical checks for two-tier agent memory.

Reports file names for secret-like matches, never the matched values.
"""
from __future__ import annotations

import argparse
import re
from collections import Counter
from datetime import date
from pathlib import Path

SECRET_PATTERNS = [
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"(?i)(api[_-]?key|access[_-]?token|password)\s*[:=]\s*\S+"),
]
DATE_RE = re.compile(r"\b(20\d{2})-(\d{2})-(\d{2})\b")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("main", type=Path)
    parser.add_argument("secondary", type=Path)
    parser.add_argument("--threshold-kb", type=int, default=25)
    args = parser.parse_args()

    if not args.main.is_file():
        print(f"missing_main={args.main}")
        return 1
    if not args.secondary.exists():
        print(f"missing_secondary={args.secondary}")
        return 1
    main_text = read(args.main)
    secondary_files = [args.secondary] if args.secondary.is_file() else sorted(
        path for path in args.secondary.rglob("*") if path.is_file()
    )
    secondary_text = "\n".join(read(path) for path in secondary_files)
    size = len(main_text.encode("utf-8"))
    print(f"main_size_bytes={size}")
    print(f"threshold_bytes={args.threshold_kb * 1024}")
    print(f"over_threshold={size > args.threshold_kb * 1024}")
    estimated_tokens = round(sum(0.25 if ord(ch) < 128 else 1.2 for ch in main_text))
    print(f"estimated_main_tokens={estimated_tokens}")
    long_items = 0
    current = 0
    for line in main_text.splitlines():
        if line.startswith("- "):
            if current > 3:
                long_items += 1
            current = 1
        elif current and (line.startswith("  ") or line.startswith("\t")):
            current += 1
        elif current and line.strip():
            if current > 3:
                long_items += 1
            current = 0
    if current > 3:
        long_items += 1
    print(f"main_items_over_3_lines={long_items}")

    lines = [line.strip() for line in (main_text + "\n" + secondary_text).splitlines()]
    duplicates = [line for line, count in Counter(lines).items() if line and count > 1]
    print(f"exact_duplicate_lines={len(duplicates)}")

    secret_found = False
    for path in [args.main, *secondary_files]:
        if any(pattern.search(read(path)) for pattern in SECRET_PATTERNS):
            print(f"secret_like_pattern_in={path}")
            secret_found = True

    today = date.today()
    past = []
    for year, month, day in DATE_RE.findall(main_text):
        try:
            value = date(int(year), int(month), int(day))
        except ValueError:
            continue
        if value < today:
            past.append(value.isoformat())
    print(f"past_dates_in_main={len(past)}")
    if secret_found:
        print("backup=stop")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
