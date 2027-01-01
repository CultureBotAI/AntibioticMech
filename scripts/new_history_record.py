#!/usr/bin/env python3
"""Scaffold a history record without a claw checkout.

Ported from CellStructureMech's scripts/new_history_record.py, which is where the
reasoning below was worked out; issue numbers written CellStructureMech#N refer
to that repository. `just new-history` uses this repository-local scaffolder so
its output does not depend on whether a `culturebotai-claw` checkout happens to
be present. Both edits in CellStructureMech#294 were hand-authored when the old
recipe required claw, and the history README's own worked example was the issue
that PR was closing (CellStructureMech#296).

The schema is already vendored at `src/antibioticmech/schema/history.yaml`, which is
what `just validate-history` and CI check against, so nothing about writing a
record actually requires claw. This local implementation keeps the same
arguments and output contract (the record path is the last stdout line), and
validates against that vendored schema before writing.

The argument surface and record shape intentionally stay compatible with claw,
but bare issue and PR numbers are normalized to full URLs here because the
vendored schema declares those fields as URIs.

Usage:
    python scripts/new_history_record.py --kind record --slug erythromycin-a \\
        --target-root data/antibiotics/antibacterial --event EDIT --outcome changed \\
        --summary "..." --details "..." --issue 205
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import re
import sys
from pathlib import Path, PureWindowsPath
from urllib.parse import urlsplit

import yaml
from linkml.validator import Validator
from linkml.validator.plugins import JsonschemaValidationPlugin
from linkml.validator.report import Severity

REPO_ROOT = Path(__file__).resolve().parent.parent
HISTORY_ROOT = REPO_ROOT / "history"

# The layout is history/<kind-dir>/<slug>/, not history/records/<slug>/ for
# everything — history/infrastructure/session-history-sidecars/ is a live example.
# The schema does not constrain the path, so writing to the wrong directory
# validates clean and nothing downstream notices (CellStructureMech#296 review).
#
# COPIED FROM claw's kg_microbe_history/scaffold.py KIND_DIRS, not inferred. The
# pluralisation is genuinely uneven (mappings/reports but schema/other), which is
# exactly why guessing it was the wrong move — and confirmed empirically by
# scaffolding all six kinds through claw and listing the directories.
KIND_DIRS = {"record": "records", "schema": "schema", "mapping": "mappings",
             "report": "reports", "infrastructure": "infrastructure",
             "other": "other"}

# Claw's placeholder, byte-for-byte. It has to be this exact string: the vendored
# schema carries `pattern: '^(?!TODO: replace this placeholder)'` specifically so
# a plain linkml-validate catches an unfilled record, and any OTHER wording — a
# near-miss like "TODO: fill in..." — slips past the negative lookahead and makes
# an unfilled record permanently committable.
CLAW_PLACEHOLDER = (
    "TODO: replace this placeholder before committing.\n"
    "What was done, what evidence or provider was used, how it was validated, "
    "and anything deliberately left undone.")
SCHEMA = REPO_ROOT / "src" / "antibioticmech" / "schema" / "history.yaml"
REPO_URL = "https://github.com/CultureBotAI/AntibioticMech"

EVENTS = ("GENERAL", "CREATE", "EDIT", "REVIEW", "AUDIT")
OUTCOMES = ("changed", "no_change", "needs_followup", "blocked")
KINDS = ("record", "schema", "mapping", "report", "infrastructure", "other")

# claw's default actor. It is only true of an ai_agent session run in Claude
# Code, and it is also the filename's actor token, so a wrong default is
# permanent in an append-only directory. CellStructureMech and HabitatMech both
# carry records named claude-code whose agent_tool is codex and whose model is
# GPT: the caller set those two and left the name at its default.
DEFAULT_ACTOR = "claude-code"

_VALIDATOR: Validator | None = None


def _safe_component(value: str) -> bool:
    """Preserve Unicode slugs verbatim while rejecting empty or nested paths."""
    return bool(value.strip().strip(".")) and "/" not in value and "\\" not in value and "\0" not in value


def _actor_token(name: str) -> str:
    return re.sub(r"[^\w-]+", "-", name.lower()).strip("-")


def session_id(timestamp: str, tool: str, seed: str) -> str:
    """`<compact-timestamp>-<tool>-<6 hex>`, matching the existing records.

    The suffix disambiguates two sessions that start in the same second; it is
    derived from the content rather than random so a re-run with identical
    arguments produces an identical id instead of a duplicate record.
    """
    # Date hyphens kept, time colons stripped — claw's `%Y-%m-%dT%H%M%SZ` stamp,
    # as in CellStructureMech's `2026-08-03T230903Z-claude-code-90a277` — rather
    # than inventing a variant.
    date, _, clock = timestamp.partition("T")
    stamp = f"{date}T{clock.replace(':', '')}"
    digest = hashlib.sha256(seed.encode()).hexdigest()[:6]
    return f"{stamp}-{tool}-{digest}"


def _link(value: str, kind: str) -> str:
    """Expand a bare issue/PR number to a URL; pass a URL through unchanged.

    A DELIBERATE divergence from claw, which writes `--issue 296` through as the
    string "296". The schema declares these `range: uri`, and CellStructureMech's
    committed records carry full URLs — so a bare number is both schema-wrong and
    unlike that corpus. Accepting either form means the same command produces a
    valid record through this path whichever way the caller writes it
    (CellStructureMech#296).
    """
    number = value.removeprefix("#")
    if number.isascii() and number.isdecimal():
        return f"{REPO_URL}/{kind}/{number}"
    # Keep every other input intact for the same check used by both history gates.
    return value


def _check_record_target(target: Path, slug: str, event: str) -> None:
    """Validate at write time. Historical records may move in a later seed."""
    from seed_from_sources import CLASS_DIRS, CORPUS_DIR, read_lockfile_paths

    if (target.name != f"{slug}.yaml" or target.parent.parent != CORPUS_DIR
            or target.parent.name not in CLASS_DIRS.values()):
        raise SystemExit("error: expected data/antibiotics/<class-dir>/<slug>.yaml")
    locked = next((p for p in read_lockfile_paths().values() if p.stem == slug), None)
    if locked is None and event == "CREATE":
        return
    if target != locked:
        raise SystemExit("error: record target does not match PATHS.tsv")
    if event != "CREATE" and not target.is_file():
        raise SystemExit("error: record target does not exist")


def build(args: argparse.Namespace, timestamp: str) -> tuple[dict, Path]:
    if args.target_root is not None:
        if args.kind != "record" or not args.slug or not args.target_root:
            raise SystemExit("error: --target-root requires --kind record and --slug")
        target_path = f"{args.target_root.rstrip('/')}/{args.slug}.yaml"
    else:
        target_path = args.path
    if (not target_path or not Path(target_path).name or Path(target_path).is_absolute()
            or PureWindowsPath(target_path).drive or "\\" in target_path
            or ".." in Path(target_path).parts):
        raise SystemExit("error: expected a repository-relative target path without '..'")

    slug = args.slug or Path(target_path).stem
    if not _safe_component(slug):
        raise SystemExit("error: slug must be one non-dot path component")
    if args.kind == "record":
        _check_record_target(REPO_ROOT / target_path, slug, args.event)
    token = _actor_token(args.actor_name)
    if not _safe_component(args.actor_name) or not token or not _safe_component(timestamp):
        raise SystemExit("error: unsafe actor name or timestamp")
    sid = session_id(timestamp, token,
                     f"{target_path}|{args.summary}|{args.details}")
    actor = {"type": args.actor_type, "name": args.actor_name}
    for field, value in (("model", args.model), ("agent_tool", args.agent_tool),
                         ("agent_version", args.agent_version)):
        if value:
            actor[field] = value

    record: dict = {
        "history_version": 1,
        "target": {"kind": args.kind, "path": target_path},
        "session": {"id": sid, "timestamp": timestamp, "actors": [actor]},
        "events": [{
            "type": args.event,
            "outcome": args.outcome,
            # `sections` sits between outcome and summary: that is the schema's
            # declaration order and the order claw writes. Appending it after
            # `details` instead put the documented invocation (history/README's
            # headline example passes --sections) on the divergent path.
            **({"sections": [x.strip() for x in args.sections.split(",") if x.strip()]}
               if args.sections else {}),
            "summary": args.summary,
            # Claw writes a placeholder rather than refusing, because a record is
            # scaffolded then edited. Matching it exactly, so the record FAILS
            # `just validate-history` until filled — which is what
            # history/README promises and what a near-miss string would break.
            "details": args.details or CLAW_PLACEHOLDER,
        }],
    }
    if args.slug:
        record["target"]["slug"] = args.slug
    links: dict = {}
    if args.issue:
        links["issues"] = [_link(i, "issues") for i in args.issue]
    if args.pr:
        links["prs"] = [_link(p, "pull") for p in args.pr]
    if args.url:
        links["urls"] = list(args.url)
    if links:
        # Between session and events, matching the existing records' field order
        # so a diff against a claw-written one is empty rather than a reshuffle.
        record = {"history_version": record["history_version"],
                  "target": record["target"], "session": record["session"],
                  "links": links, "events": record["events"]}

    out_dir = Path(args.history_root) / KIND_DIRS[args.kind] / slug
    if not out_dir.resolve().is_relative_to(Path(args.history_root).resolve()):
        raise SystemExit("error: history path leaves the history root")
    return record, out_dir / f"{sid}.yaml"


def _get_validator() -> Validator:
    """Build the closed-schema validator once per scaffolder process."""
    global _VALIDATOR
    if _VALIDATOR is None:
        _VALIDATOR = Validator(
            schema=str(SCHEMA),
            validation_plugins=[JsonschemaValidationPlugin(closed=True)],
        )
    return _VALIDATOR


def history_link_errors(instance: object) -> list[str]:
    """Return errors for link values that are not absolute usable URIs.

    LinkML's runtime validator currently accepts bare strings for ``range: uri``.
    The corpus policy is stricter and intentionally explicit: history links must
    be directly usable URLs, not issue/PR numbers that require repository context.
    """
    if not isinstance(instance, dict):
        return []
    links = instance.get("links")
    if not isinstance(links, dict):
        return []
    errors: list[str] = []
    for field in ("issues", "prs", "urls"):
        values = links.get(field)
        if not isinstance(values, list):
            continue
        for index, value in enumerate(values):
            parsed = urlsplit(value) if isinstance(value, str) else None
            has_whitespace = isinstance(value, str) and any(
                char.isspace() for char in value
            )
            if field in {"issues", "prs"}:
                invalid = (
                    parsed is None
                    or parsed.scheme not in {"http", "https"}
                    or not parsed.hostname
                    or has_whitespace
                )
                requirement = "an absolute HTTP(S) URL"
            else:
                invalid = (
                    parsed is None
                    or not parsed.scheme
                    or (parsed.scheme in {"http", "https"} and not parsed.hostname)
                    or has_whitespace
                )
                requirement = "an absolute URI"
            if invalid:
                errors.append(
                    f"links.{field}[{index}] must be {requirement}; got {value!r}"
                )
    return errors


def _layout_errors(path: Path, instance: dict) -> list[str]:
    target = instance["target"]
    slug = target.get("slug") or Path(target["path"]).stem
    parent = path.parent.resolve()
    # Paths outside this repository may be checked individually or in a separate tree.
    folders = (
        parent.relative_to(HISTORY_ROOT).parts if parent.is_relative_to(HISTORY_ROOT) else parent.parts[-2:]
    )
    if not _safe_component(slug) or folders != (KIND_DIRS[target["kind"]], slug):
        return ["history directory does not match target kind and slug"]
    if target["kind"] == "record" and Path(target["path"]).name != f"{slug}.yaml":
        return ["record target filename does not match its slug"]
    if path.stem != instance["session"]["id"]:
        return ["filename must match session.id"]
    for actor in instance["session"]["actors"]:
        if not _safe_component(actor["name"]) or not _actor_token(actor["name"]):
            return ["unsafe actor name"]
    return []


def _event_text_error(value: str) -> str | None:
    text = value.strip()
    if not text:
        return "must not be blank"
    if text.startswith("TODO: replace this placeholder"):
        return "still contains TODO: replace this placeholder"
    return None


def history_validation_errors(path: Path, *, check_layout: bool = False) -> list[str]:
    """Return ERROR messages for one history record, or an empty list."""
    try:
        instance = yaml.safe_load(path.read_text())
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        return [f"{type(exc).__name__}: {exc}"]
    if not isinstance(instance, dict):
        return [f"top level must be one record (a mapping); got {type(instance).__name__}"]

    try:
        report = _get_validator().validate(instance, target_class="HistoryRecord")
    except Exception as exc:  # noqa: BLE001 -- turn validator failures into refusal
        return [f"{type(exc).__name__}: {exc}"]
    errors = [result.message for result in report.results
              if result.severity == Severity.ERROR]
    if not errors:
        for index, event in enumerate(instance["events"]):
            for field in ("summary", "details"):
                if problem := _event_text_error(event[field]):
                    errors.append(f"events[{index}].{field} {problem}")
        for actor in instance["session"]["actors"]:
            if actor["type"] == "ai_agent":
                conflict = actor_conflict(actor["name"], actor.get("agent_tool", ""),
                                          actor.get("model", ""))
                if conflict:
                    errors.append(conflict)
    if check_layout and not errors:
        errors.extend(_layout_errors(path, instance))
    return [*errors, *history_link_errors(instance)]


def actor_conflict(name: str, tool: str, model: str, *, default: bool = False) -> str | None:
    """Check known AI harnesses, leaving human names and unknown tools alone."""
    harness = _actor_token(name)
    if harness not in {"claude-code", "codex"}:
        return None
    if tool and _actor_token(tool) != harness:
        qualifier = "the default " if default else ""
        return f"--agent-tool {tool} contradicts {qualifier}--actor-name {name}"
    if model:
        claude = model.strip().lower().startswith("claude")
        if harness == "claude-code" and not claude:
            return f"--model {model} is not a Claude model for --actor-name {name}"
        if harness == "codex" and claude:
            return f"--model {model} contradicts --actor-name {name}"
    return None


def validate(path: Path) -> None:
    """Validate before announcing success.

    A scaffolder that writes an invalid record is worse than none: CI's
    validate-history would fail on a file the author believed was generated
    correctly, in a directory that is append-only by policy.
    """
    errors = history_validation_errors(path)
    if errors:
        path.unlink(missing_ok=True)  # the temp file, never the target
        for error in errors[:10]:
            print(f"  - {error}", file=sys.stderr)
        if len(errors) > 10:
            print(f"  ... + {len(errors) - 10} more", file=sys.stderr)
        raise SystemExit(
            f"error: generated record failed validation; not written ({path.name})")


def main(argv: list[str] | None = None) -> int:
    # The argument surface mirrors claw's `kg_microbe_history new` EXACTLY,
    # including which options are required and which have defaults. A fallback
    # that takes different arguments reproduces the original trap in a new form:
    # a command that works on a machine with claw fails on one without. This was
    # caught by running `just new-history` on a machine that HAS claw and
    # watching the two interfaces disagree (CellStructureMech#296).
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kind", required=True, choices=sorted(KINDS))
    ap.add_argument("--slug", default="", help="target identifier / directory name")
    target = ap.add_mutually_exclusive_group(required=True)
    target.add_argument("--path", help="repository-relative target path")
    target.add_argument("--target-root", help="record class directory, requires --slug")
    ap.add_argument("--event", default="EDIT", choices=EVENTS)
    ap.add_argument("--outcome", default="changed", choices=OUTCOMES)
    ap.add_argument("--summary", required=True, help="one short line")
    ap.add_argument("--details",
                    help="the substance; if omitted a TODO placeholder is written "
                         "for you to edit")
    ap.add_argument("--sections", default="", help="comma-separated")
    # None rather than DEFAULT_ACTOR, so we can distinguish a name
    # the caller gave from one they left unset. Resolved to the default below.
    ap.add_argument("--actor-name", default=None,
                    help=f"defaults to {DEFAULT_ACTOR}, which is refused when "
                         "--actor-type, --agent-tool or --model contradicts it")
    ap.add_argument("--actor-type", default="ai_agent",
                    choices=("human", "ai_agent", "automation", "other"))
    ap.add_argument("--model", default="")
    ap.add_argument("--agent-tool", default="")
    ap.add_argument("--agent-version", default="")
    ap.add_argument("--issue", action="append", default=[])
    ap.add_argument("--pr", action="append", default=[])
    ap.add_argument("--url", action="append", default=[])
    ap.add_argument("--history-root", default=str(HISTORY_ROOT))
    ap.add_argument("--force", action="store_true",
                    help="overwrite an existing record; records are append-only, "
                         "so this is for correcting a mis-scaffolded one")
    ap.add_argument("--timestamp", default="",
                    help="ISO-8601 UTC; defaults to now. Set it for a reproducible id.")
    args = ap.parse_args(argv)
    for field in ("summary", "details"):
        value = getattr(args, field)
        if value is not None:
            if problem := _event_text_error(value):
                raise SystemExit(f"error: --{field} {problem}")
            setattr(args, field, value.strip())
    args.details = args.details or ""
    default = not args.actor_name
    if default and args.actor_type != "ai_agent":
        raise SystemExit(f"error: --actor-type {args.actor_type} needs an explicit --actor-name")
    args.actor_name = args.actor_name or DEFAULT_ACTOR
    if args.actor_type == "ai_agent":
        conflict = actor_conflict(args.actor_name, args.agent_tool, args.model, default=default)
        if conflict:
            raise SystemExit(f"error: {conflict}")

    timestamp = args.timestamp or _dt.datetime.now(
        _dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    record, out_path = build(args, timestamp)

    if out_path.exists() and not args.force:
        # Append-only: never silently overwrite. Identical arguments produce an
        # identical id, so this is the "already recorded" case, not a collision.
        raise SystemExit(f"error: {out_path} already exists; records are append-only")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    text = yaml.safe_dump(record, sort_keys=False, allow_unicode=True,
                          default_flow_style=False, width=88)

    # Validate a TEMP file, then move into place. Writing first and unlinking on
    # failure destroys whatever --force was overwriting, in a directory whose
    # entire policy is append-only (CellStructureMech#296 review).
    # Keep the .yaml suffix so scratch files remain easy to inspect if the
    # process is interrupted before cleanup.
    scratch = out_path.with_name(f".{out_path.stem}.scratch.yaml")
    try:
        scratch.write_text(text)
        if args.details:
            validate(scratch)
        else:
            # The placeholder is SUPPOSED to fail the schema until edited, so
            # validating it directly would delete the record the caller asked
            # for. Validate a COPY with `details` substituted instead, so every
            # other field is still checked — otherwise `--timestamp nonsense`
            # writes a malformed record and exits 0 on this path.
            probe = dict(record)
            probe["events"] = [{**record["events"][0], "details": "placeholder probe"}]
            probe_path = out_path.with_name(f".{out_path.stem}.probe.yaml")
            try:
                probe_path.write_text(yaml.safe_dump(probe, sort_keys=False,
                                                     allow_unicode=True, width=88))
                validate(probe_path)
            finally:
                probe_path.unlink(missing_ok=True)
            print("note: --details omitted, so a placeholder was written. "
                  "`just validate-history` will fail until you replace it.",
                  file=sys.stderr)
        scratch.replace(out_path)
    finally:
        # A validation failure raises out of here, and an orphaned scratch file
        # in an append-only directory is its own small mess.
        scratch.unlink(missing_ok=True)
    # Path last on stdout, which is the contract `just new-history` documents.
    # Repo-relative when it can be, absolute otherwise: --history-root may point
    # outside the repo (the tests do), and relative_to() raises there.
    try:
        printable = out_path.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        printable = out_path.as_posix()
    print(printable)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
