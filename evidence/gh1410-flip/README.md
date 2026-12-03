# Built means proven: the covers and the flip (#1423)

Rule: docs/adr/0034. Owner ruling: https://github.com/0xTomDaniel/octo-feather/issues/1410#issuecomment-7363744583.
`flip.py` (its docstring owns the classes A, B1, B2, B3, R) recounts every built row of docs/specs/*.status.json at
the working tree against qc.toml and the tagged tests the gate collects there; it never reuses a count. Run from the
kit root under the kit's uv venv:

    F="uv run --locked --offline --no-sync python3 evidence/gh1410-flip/flip.py"
    $F count          # the class counts, read-only

## Commit 1: covers for B2 rows (record, tagged test, no qc.toml entry)

    just fast-map     # a clean tree; the coverage map for HEAD (exit 1 on a failed item: the map is still written)
    $F covers         # append the entries to qc.toml (covers only: a tagged test proves them), write covers-list
    $F covers         # a second run changes nothing

Covers come from evidence/gh1274-split/covers/covers.py (its `tags`, `run_items`, the fast map's reading, imported):
the files the coverage of the criterion's tagged items names; an item the map lacks runs under the same coverage
configuration. A row no measure names a file for gets no entry; covers-list lists it with the reason (columns: spec,
anchor, pr, covers count or `-`, source items or reason). Each generated entry sits under a `# flip.py covers (#1423):
tests ...` comment naming its items, which covers-list is rebuilt from.

## Commit 2: the flip of built rows with no record (B1, B3) to planned

    $F list           # flip-list: spec, anchor, pr, class, reason; prints it with the counts
    $F apply          # only on the supervisor's go: spec-status planned per row, then spec-status check docs/specs
    $F list           # after apply: nothing to flip; flip-list kept as committed

`apply` recounts at the head it runs on (a newer main included), never the committed list; rerun `list` first on a
newer main and diff flip-list to see what changed. Status files change only through
`scripts/octo-feather-spec-status planned`. A second `apply` finds no row and only runs check.

Demo: `scripts/octo-feather-spec-status show docs/specs/quality.status.json` shows no built row without a record.
