"""Extract a small NCBI lookup for both MIBiG and PHI-base without editing reviewed rows."""

from __future__ import annotations

import argparse
import csv
import hashlib
import zipfile
from array import array
from pathlib import Path

import yaml

INVENTORY = "inventory_taxonomy.tsv"


class TaxdumpError(ValueError):
    """The supplied NCBI archive is unavailable or differs from the pinned input."""


def normalized_taxon_name(value: str) -> str:
    return " ".join(value.casefold().split())


def read_taxonomy(taxdump: Path, selected: set[int]) -> tuple[dict[int, str], array, set[int]]:
    """Read scientific names for selected IDs and a compact index for lineage walks."""
    names = {}
    parents = array("I", [0])
    genera = set()
    with zipfile.ZipFile(taxdump) as archive:
        with archive.open("names.dmp") as handle:
            for line in handle:
                parts = line.rstrip(b"\r\n\t|").split(b"\t|\t")
                if len(parts) >= 4 and parts[3] == b"scientific name" and int(parts[0]) in selected:
                    names[int(parts[0])] = parts[1].decode("utf-8")
        with archive.open("nodes.dmp") as handle:
            for line in handle:
                fields = line.split(b"\t|\t", 3)
                taxid = int(fields[0])
                if taxid >= len(parents):
                    parents.extend([0] * (taxid + 1 - len(parents)))
                parents[taxid] = int(fields[1])
                if fields[2].rstrip(b"\r\n\t|") == b"genus":
                    genera.add(taxid)
    return names, parents, genera


def rank_check(taxid: int, parents: array, genera: set[int]) -> str:
    seen = set()
    while 0 < taxid < len(parents) and taxid not in seen:
        if taxid in genera:
            return "genus_or_below"
        if taxid == 1:
            return "no_genus"
        seen.add(taxid)
        taxid = parents[taxid]
    return "unknown"


def extract(root: Path, archive: Path, *, dry_run: bool) -> None:
    raw = root / "data/raw"
    conf = yaml.safe_load((root / "conf/sources.yaml").read_text(encoding="utf-8"))
    pin = conf["bindingdb"]["taxdump_archive_name"]
    manifest_path = raw / "MANIFEST.yaml"
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    entry = manifest["downloads"][pin]
    expected = entry["sha256"]
    hint = (f"Expected {pin} (SHA-256 {expected}).\n"
            f"See docs/CURATION.md for the NCBI download ({entry.get('url', 'data/raw/MANIFEST.yaml')}).")
    try:
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    except OSError as exc:
        raise TaxdumpError(f"Cannot read {archive} ({exc.strerror}). {hint}") from exc
    if digest != expected:
        raise TaxdumpError(f"Checksum mismatch for {archive}. {hint}")

    labels = set()
    for source in ("mibig_producers.tsv", "phibase_amr.tsv"):
        with (raw / source).open(encoding="utf-8", newline="") as handle:
            labels.update((r["taxon_id"], r["taxon_label"]) for r in csv.DictReader(handle, delimiter="\t"))
    ids = {i for i, _ in labels if i.isdecimal()}
    names, parents, genera = read_taxonomy(archive, {int(i) for i in ids})
    checks = {i: (names.get(int(i), ""), rank_check(int(i), parents, genera)) for i in sorted(ids)}
    flagged = sum(taxon_refusal(i, label, checks) is not None for i, label in labels)
    print(f"{len(ids)} taxon IDs, {flagged} of {len(labels)} ID/label pairs need review")
    if dry_run:
        return

    path = raw / INVENTORY
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["taxon_id", "taxon_scientific_name", "taxon_rank_check"])
        for taxid, (name, verdict) in checks.items():
            writer.writerow([taxid, name, verdict])
    manifest.setdefault("inventories", {})[INVENTORY] = {
        "rows": len(checks), "bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "source": f"NCBI {pin} (SHA-256 {digest}) for MIBiG and PHI-base taxon IDs",
    }
    manifest_path.write_text(yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True), encoding="utf-8")


def taxon_refusal(taxid: str, label: str, checks: dict[str, tuple[str, str]]) -> str | None:
    name, verdict = checks.get(taxid, ("", "unknown"))
    if verdict != "genus_or_below":
        return f"NCBITaxon:{taxid} ({label!r}) lacks verified genus ancestry ({verdict})."
    if not name or normalized_taxon_name(name) != normalized_taxon_name(label):
        return f"NCBITaxon:{taxid} has scientific name {name!r}, supplied label {label!r}."
    return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--taxdump", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        extract(Path(__file__).resolve().parents[1], args.taxdump, dry_run=args.dry_run)
    except TaxdumpError as exc:
        parser.exit(1, f"{exc}\n")
