"""Verify the saved map independently of ordinary edits, then join by stable ID."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import yaml

from antibioticmech.text_map_inputs import iter_inputs
from scripts import embedding_pipeline as pipeline

MIN_COVERAGE_PERCENT = 95


def load_snapshot(root: Path) -> tuple[list[dict], str] | None:
    """Validate the entire saved generation without a cache, model or current input file."""
    config = yaml.safe_load((root / "conf/text_map.yaml").read_bytes())
    if not isinstance(config, dict) or type(config.get("enabled")) is not bool:
        raise ValueError("conf/text_map.yaml must specify enabled: true or false")
    if not config["enabled"]:
        return None

    source = root / "data/text_map"
    if source.is_symlink():
        raise ValueError("text map source must not be a symbolic link")
    bundle = pipeline.current_bundle(source)
    manifest = pipeline.validate_bundle(bundle)
    profile = manifest["encoder"]
    if (
        profile["model"] != pipeline.MODEL
        or profile["revision"] != pipeline.MODEL_REVISION
        or profile["dimension"] != pipeline.MODEL_DIMENSION
        or profile["max_seq_length"] != pipeline.MAX_SEQ_LENGTH
    ):
        raise ValueError("the text map requires the pinned BGE encoder")
    if manifest["projection"]["implementation"] != "pacmap.PaCMAP":
        raise ValueError("the saved projection must use PaCMAP")
    points = json.loads((bundle / "points.json").read_bytes())
    viewer = pipeline.render_html("Semantic text map", points, manifest["coverage"]["total"])
    if (bundle / "index.html").read_bytes() != viewer.encode():
        raise ValueError("the saved viewer differs from the verified points")
    return points, datetime.fromisoformat(manifest["generated_at_utc"]).date().isoformat()


def reconcile(saved, current):
    """Positions come from the snapshot. Only live records can supply links or labels."""
    by_id = {row["identifier"]: row for row in current}
    total = len(by_id)
    points = []
    changed = 0
    for old in saved:
        row = by_id.pop(old["identifier"], None)
        if row is None:
            continue
        if old["text_sha256"] != row["text_sha256"] or old["category"] != row["category"]:
            changed += 1
        points.append(dict(row, x=old["x"], y=old["y"]))
    if not total or 100 * len(points) < MIN_COVERAGE_PERCENT * total:
        raise ValueError(
            f"text map coverage {len(points)}/{total} is below {MIN_COVERAGE_PERCENT}%. "
            "Run just refresh-text-map."
        )
    return {
        "points": points,
        "added": list(by_id.values()),
        "removed": len(saved) - len(points),
        "changed": changed,
        "total": total,
    }


def prepare_text_map(root: Path) -> dict | None:
    snapshot = load_snapshot(root)
    if snapshot is None:
        return None
    saved, date = snapshot
    joined = reconcile(saved, iter_inputs(root))
    print(
        f"Text map made {date}: {len(joined['points']):,}/{joined['total']:,} records, "
        f"{joined['changed']} changed, {len(joined['added'])} added, {joined['removed']} removed"
    )

    def compact(row):
        return [row["identifier"], row["label"], row["page"], row["category"]]

    return {
        "date": date,
        "total": joined["total"],
        "changed": joined["changed"],
        "points": [compact(row) + [row["x"], row["y"]] for row in joined["points"]],
        "added": [compact(row) for row in joined["added"]],
    }
