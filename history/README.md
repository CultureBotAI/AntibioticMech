# Curation history

Append-only provenance for curation sessions. **One record per change** — per
target for hand curation, per *migration* for a bulk edit. Written once and
**never edited afterwards**; corrections go in a new record that references the
old one in its `details`.

```
history/<kind-dir>/<slug>/<TIMESTAMP>-<actor>-<shortid>.yaml
```

The schema (`src/antibioticmech/schema/history.yaml`) and the scaffolder's
contract are vendored from culturebotai-claw; the scaffolder and validator were
ported from CellStructureMech. The conventions below are this repository's.

## Why this exists

Per-record `curation_history` — the `CurationEvent` list that
`record_curation_event` appends inside an `AntibioticRecord` — says what changed
inside one record. It cannot say that a source's licence was re-read at the
source, that a gate was adopted and what it found, or that a review found an
issue requiring later curation. Git says a commit happened; it does not say
which model, using which tool, changed what, why, and under which issue. That
gap matters more as agents do the changing. The two layers complement each
other: a record mutation still appends its `CurationEvent`, and the session that
made it also writes one record here.

## Why the layout looks like that

Directory-per-slug plus a `shortid` hashed from the record's target, summary and
details (claw's own scaffolder draws a random one): two agents working the same
compound concurrently write different files unless they write an identical record
in the same second, so this layer has **no merge-conflict surface**. A shared
changelog would conflict on every parallel PR.

## Writing a record

Set `harness` and `model` to the values for this session, then scaffold the record.

```bash
just new-history --kind record --slug erythromycin-a \
  --target-root data/antibiotics/antibacterial \
  --event EDIT --outcome changed \
  --sections causal_graphs \
  --summary "Add a primary-paper causal graph for ribosomal binding" \
  --actor-name "$harness" --model "$model" --agent-tool "$harness" \
  --issue https://github.com/CultureBotAI/AntibioticMech/issues/<n> \
  --details "What was done, what evidence was used, how it was validated."
```

Omit `--details` and you get a TODO placeholder — `just validate-history`
**fails** while it is still there, so an unfilled record cannot slip through.
The command prints the record path as its final stdout line.

**Name the actor that actually ran.** `--actor-name` defaults to `claude-code`,
and that name is also the filename's actor token. Pass it explicitly — `codex`
for a Codex session, a GitHub login with `--actor-type human` — together with
`--model` and `--agent-tool`, so the three agree. The writer and validator check explicit and
default harness names for contradictions with the tool and model. Verify
`session.actors` before committing.

Use the same actor in both layers. For a successful edit, append the inline
event, write the validated record, then use `just new-history` for the session.

| Session | Inline `CurationEvent.curator` | Sidecar `session.actors[].name` and `agent_tool` |
|---|---|---|
| Claude Code | `claude` | `claude-code` |
| Codex | `codex` | `codex` |

For a human edit use the human's identifier in both places and set
`--actor-type human`. Omit the model and agent tool for a human actor.

A record's slug is its filename stem: the `slug` column of
`data/antibiotics/PATHS.tsv`, verbatim, Greek letters included (`β-punicalagin`
and `punicalagin` are different records with different history directories).
`--target-root` is the record's class directory, `data/antibiotics/<class-dir>`.
For edits the slug and class directory must agree with `PATHS.tsv` and the
file must exist. Use `unspecified` for `ANTIMICROBIAL_UNSPECIFIED`. Only an
explicit `--event CREATE` can introduce a new path.
Only a record can derive its YAML path from `--slug` and `--target-root`.
For every other kind, give an explicit repository-relative `--path`. Use one
selector per invocation. Absolute paths and parent traversal are refused.

Then validate and stage:

```bash
just validate-history history/records/erythromycin-a/<file>.yaml
git add history/
```

## The vocabulary

`event`: `CREATE` · `EDIT` · `REVIEW` · `AUDIT` · `GENERAL`

`outcome`: `changed` · `no_change` · `needs_followup` · `blocked`

An authorized curation session can end with a blocked `EDIT`. In that case
use `blocked` and explain the obstacle in `details`.

`kind`: `record` · `schema` · `mapping` · `report` · `infrastructure` · `other`
(`other` requires an explicit `--path`).

### Standalone reviews and audits

Save the structured pair under `reviews/structured/<timestamp>-<slug>/`.
The authoritative `review.yaml` supplies the generated `review.md`. A clean
review and a review with findings follow the same [review rules](../docs/record-reviews.md).
Leave the target, status and inline history unchanged. Do not add a sidecar,
including a `REVIEW` with outcome `no_change`, when a review validates.

### Separately authorized curation

If a later session edits the record, append its inline curation event and
write an `EDIT` sidecar for that change. Use `CREATE` for a new record.

## One record per CHANGE, not per file

For hand curation the session and the target coincide: one compound is reasoned
about and one record is written. For a mechanical change across many records —
a re-seed, an upstream refresh, a re-render, a schema migration — write **one
record for the migration**, with `--kind infrastructure` or `--kind schema` and
the script as the target. A record per touched file would bury the reasoning in
copies of itself.

`data/antibiotics/` is generated, so a change to it usually starts in a curated
input. Record the session against what it was about:

| what happened | `--kind` | target |
|---|---|---|
| one record's curated fields — targets, mechanism, causal graph, resistant taxa | `record` | that record's YAML |
| a new curated structure in `curation/curator_antibiotics.tsv` | `record` (`--event CREATE`) | the record the seeder emits for it |
| a grounding or exclusion decision | `mapping` | `curation/decisions.tsv`, with `--slug` naming the record it concerns |
| a bulk edit, re-seed or upstream refresh | `infrastructure` | the script that made it |
| a schema change | `schema` | the schema file |
| a source adopted or re-ranked | `other` | `curation/source_queue.tsv` |
| a research note | `other` | the note under `research/` |

## What is checked

`just validate-history` — also a step of `just qc`, so CI runs it — validates
every `.yaml` or `.yml` file under `history/` against the vendored schema, and
checks that issue and PR links are absolute URLs. **Validity is blocking**: a
record that exists must pass. **Presence is advisory**: nothing fails when a
change arrives without a record; the expectation is stated in `CLAUDE.md`.
Records are append-only by convention, not by a gate; a corrected record is a
new record that names the old one.
