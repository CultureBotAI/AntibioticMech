#!/usr/bin/env python3
"""Retired historical projection command. Use just refresh-text-map."""

import sys


def main() -> int:
    print(
        "Legacy text generation is retired. Use just refresh-text-map. "
        "See docs/TEXT_MAP_INPUTS.md and conf/embedding-runtime/README.md.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
