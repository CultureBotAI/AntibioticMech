#!/usr/bin/env python3
"""Validate repository history records against the vendored claw schema.

One implementation, called by both `just validate-history` and `scripts/run_qc.py`,
so the gate does not depend on the task runner being installed — CI runs qc with
uv alone, and a `just` shell-out failed there with exit 127 (CellStructureMech#54,
where this script was ported from).

    python scripts/validate_history.py                 # everything under history/
    python scripts/validate_history.py history/records/x/y.yaml
"""

from __future__ import annotations

import sys
from pathlib import Path

from new_history_record import SCHEMA, history_validation_errors

REPO_ROOT = Path(__file__).resolve().parents[1]
# Both extensions, as claw's validator does: the scaffolder writes .yaml, but a
# record saved as .yml would otherwise be skipped, and validity is the half of
# this layer that is supposed to be hard.
SUFFIXES = {".yaml", ".yml"}


def records(target: Path) -> list[Path]:
    if target.is_dir():
        return sorted(p for p in target.rglob("*") if p.suffix in SUFFIXES and p.is_file())
    return [target]


def main() -> int:
    if len(sys.argv) > 2:
        # Refused rather than validating only the first: a gate that silently
        # skips what it was given reports green for records it never read.
        print("validate-history: pass one record or one directory", file=sys.stderr)
        return 2
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO_ROOT / "history"
    if not target.exists():
        print(f"validate-history: {target} does not exist", file=sys.stderr)
        return 2
    paths = records(target)
    if not paths:
        print(f"No history records under {target}.")
        return 0

    invalid = False
    for path in paths:
        for error in history_validation_errors(path, check_layout=True):
            print(f"{path}: {error}", file=sys.stderr)
            invalid = True
    if invalid:
        return 1
    print(f"{len(paths)} history record(s) valid against {SCHEMA.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
