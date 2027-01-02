# Text map

Open [the text map](../pages/text-map/index.html) and enter a compound name or
identifier. A point or a search result opens the current record. The map groups
descriptions, including class labels. Use the [chemical map](../pages/chemical-map.html)
for structural similarity. The [historical map](../pages/map.html) keeps its old
address and coordinates.

## Publishing ordinary edits

Run `just render`. Publication needs no model, network or vector cache. It checks
the saved generation in `data/text_map/` and joins points to current records by
identifier. A renamed or moved record keeps its position and gets its current
name and link. Removed records disappear. New records can be found in the results
under “Not yet mapped”. The page reports the UTC map date, coverage, additions
and changes to the embedded description or class. Edits outside those inputs
do not count as changes to the map.

At least 95% of current records must have a point. A broken generation or an
incompatible encoder also stops publication. Restore the intact snapshot or
refresh it. Leave `data/embeddings/corpus_map.json` as the historical projection.

## Refreshing the positions

Refresh when coverage approaches the minimum, many descriptions have changed
or new records need positions. With the [locked runtime](../conf/embedding-runtime/README.md)
and weights available, run these commands from the repository root.

```sh
just refresh-text-map
just render
just qc
```

The first command exports all records, reuses compatible cached vectors, embeds
the remaining texts and fits PaCMAP. It checks the new snapshot against the full
input. Use `just refresh-text-map mps` for Apple GPU acceleration. Commit the new
`current.json`, its named generation and the rendered pages together. Remove the
superseded generation from version control after checking the replacement.
The scratch export, vector cache and profile in `.temp/text-map/` stay local.

## Inspecting the input

The adapter uses the [domain document builder](../scripts/embed_records.py).
These commands do not run the model.

```sh
just text-map-inputs --limit 5
just text-map-inputs --record data/antibiotics/antibacterial/erythromycin-a.yaml
just text-map-inputs --output ".temp/map review/all.jsonl"
```

Without `--output` the command reports a preview. With it the command writes
JSON Lines atomically. A quoted `--root` can select another repository directory.
Use subsets only for inspection. The old generation commands are retired.
