"""Reconstruct the pinned pre-holomycin source queue for offline review replay."""

from pathlib import Path


def historical_source_queue(path: Path) -> bytes:
    """Undo the recorded MIBiG count and the three licence spellings from #188."""
    raw = path.read_bytes().replace(
        b"the seeder's structure gate matches 189, of which it publishes 184: five",
        b"the seeder's structure gate matches the same 66, of which it publishes 64: two",
        1,
    )
    # The pin covers the entire file, including which three sources changed.
    # Revert #188 as a unit so a partially changed queue still fails the pin.
    if raw.count(b"\tNONCOMMERCIAL\t") == 3:
        raw = raw.replace(b"\tNONCOMMERCIAL\t", b"\tNON_COMMERCIAL\t")
    return raw
