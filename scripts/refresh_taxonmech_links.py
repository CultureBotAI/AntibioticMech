"""Refresh the offline producer links from a published TaxonMech Git revision."""

from __future__ import annotations

import argparse
import gzip
import io
import re
import subprocess
from collections.abc import Iterable
from pathlib import Path

import ijson
from render_pages import TAXONMECH_IDS_PATH, load_records


def producer_ids(records: Iterable[tuple[Path, dict]]) -> set[str]:
    """Only the first producer supplies the record page's exploration link."""
    candidates = set()
    for _, record in records:
        producers = record.get("producer_organisms")
        if producers:
            identifier = producers[0].get("taxon_id") or ""
            if re.fullmatch(r"NCBITaxon:[0-9]+", identifier):
                candidates.add(identifier)
    return candidates


def published_ids(rows: Iterable[dict], candidates: set[str]) -> set[str]:
    """Require the exact detail route as well as a matching identifier."""
    return {
        row["identifier"]
        for row in rows
        if row["identifier"] in candidates and row["page"] == f"taxon.html?id={row['identifier']}"
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="local TaxonMech checkout with the published index")
    parser.add_argument("revision", help="full commit SHA of the published TaxonMech site")
    args = parser.parse_args()
    if not re.fullmatch("[0-9a-f]{40}", args.revision):
        parser.error("supply the full lowercase commit SHA")

    git = ["git", "--no-lazy-fetch", "--no-replace-objects", "-C", str(args.checkout)]
    source = f"{args.revision}^{{commit}}:pages/index.json.gz"
    blob = subprocess.check_output([*git, "rev-parse", "--verify", source], text=True).strip()
    compressed = subprocess.check_output([*git, "cat-file", "blob", blob])
    candidates = producer_ids(load_records())
    with gzip.open(io.BytesIO(compressed), "rb") as stream:
        published = published_ids(ijson.items(stream, "item"), candidates)
    if not published:
        parser.error("no published producers matched, leaving the existing list unchanged")

    header = (
        "# Published TaxonMech IDs used by AntibioticMech producer links.\n"
        f"# Source: CultureBotAI/TaxonMech {args.revision}, pages/index.json.gz\n"
        f"# Git blob: {blob}\n"
        f"# Refresh: uv run python scripts/refresh_taxonmech_links.py path/to/TaxonMech {args.revision}\n"
    )
    TAXONMECH_IDS_PATH.write_text(header + "".join(f"{key}\n" for key in sorted(published)), encoding="utf-8")
    print(f"{len(published)} published IDs among {len(candidates)} distinct producer IDs")


if __name__ == "__main__":
    main()
