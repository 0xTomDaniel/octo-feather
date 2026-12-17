# inbox-stale

Criteria:

- [inbox#acceptance-answer-stale](../../../../docs/specs/inbox.spec.html#acceptance-answer-stale)
- [inbox#acceptance-stale-not-listed](../../../../docs/specs/inbox.spec.html#acceptance-stale-not-listed)
- [inbox#acceptance-ask-replaced](../../../../docs/specs/inbox.spec.html#acceptance-ask-replaced)

Drive criterion: `inbox#acceptance-answer-stale`
Drive criterion: `inbox#acceptance-stale-not-listed`
Drive criterion: `inbox#acceptance-ask-replaced`

## Sub-features

- `octo-feather-inbox list`, `answer ID CHOICE`, `answer ID --words` and `show ID` on a merge ask whose PR head moved since the ask, and the director's `octo-feather-lane ruling` on it.
- `octo-feather-lane merge-ask PR` passing at tier 3 at a later head of a PR whose merge ask is open.
- `octo-feather-inbox show ID` on a withdrawn ask: `withdrawn` and its reason.

What each does to the ask: scripts/inbox.py, its docstring (the owner of the rule).

## How to get to it (user POV)

- The supervisor, in the lane's checkout: `octo-feather-lane merge-ask PR --status FILE`; the lane record must name the PR (`pr = N`).
- The owner, in any terminal on the factory's box: `octo-feather-inbox list`, `answer ID merge`, `show ID` (`octo-feather-inbox --help`).

## Driving it with verify-octo-feather

Preconditions: `verify-octo-feather launch` printed `ready`; `verify-octo-feather doctor` exits 0.

Run all cases: `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive inbox-stale`. Evidence: `$VERIFY_OCTO_FEATHER_EVIDENCE_DIR/inbox-stale/`.

The world, under `scratch/inbox-stale/`: a clone of `tests/gate/kit/testkit/recordings/realcase-tiers.bundle`, a full gate pass recorded at the judged head J, then realcase fixture PR #99's heads rebuilt byte for byte on `gh1255-1675-stale`: H1 (`773f03e22235`, J plus qc's status commit for PR #99) and later H2 (`11ab7afcf27d`, qc's status-only commit again); its section `Failed:` lists a criterion (tier 3). Six scratch factories (`listed`, `answered`, `words-stale`, `show-stale`, `ruling-stale`, `replaced`), each lane gh98 naming `pr = 99`, supervisor `zs1:p1`, issue `gh98` and the realcase, the director at `zd1:p1`, in the testkit's Herdr; the testkit's gh answering only real gh's recordings (`inbox-stale-99.json`: asked_h, moved, asked_h2, listed_h2, ruled_h1); the testkit's clock.

- **Stale not listed** (`ask-listed`, `stale-not-listed`, `stale-shown`). The merge ask at H1 raises gh98-1; with the PR at H2, `list` prints `inbox: nothing needs the owner`; `show gh98-1` says `withdrawn`, `> head moved`.
- **Answer stale** (`ask-answered`, `answer-stale`, `answer-stale-list`). The same ask answered merge by the owner: exit 1, `ask gh98-1: PR #99's head moved since the ask (asked at 773f03e22235, now 11ab7afcf27d); ask gh98-1 is withdrawn (head moved): a fresh ask: rerun octo-feather-lane merge-ask 99 at the PR's head; nothing recorded`; no prompt but the raises' to `zd1:p1` ([inbox#raise-director-told](../../../../docs/specs/inbox.spec.html#raise-director-told)), no issue comment; the list then empty.
- **Words and show stale** (`ask-words-stale`, `words-stale`, `ask-show-stale`, `show-stale`). Each in a factory of its own, the same ask: the owner's `answer gh98-1 --words "merge it"`, and `show gh98-1`, each exit 1 with that refusal, ending `nothing recorded` and `nothing shown`; zs1:p1 gets nothing ([inbox#life-stale](../../../../docs/specs/inbox.spec.html#life-stale)).
- **Ruling stale** (`ask-ruling-stale`, `ruling-stale`). In a factory of its own, the same ask; the director's `octo-feather-lane ruling 99 773f03e22235 --words "merge it"` (from zd1:p1): exit 1, `octo-feather-lane ruling: <that refusal> no comment posted`, no issue comment, zs1:p1 gets nothing.
- **Replaced** (`ask-h1`, `ask-h2`, `replaced-list`, `replaced-shown`). Merge asks at H1 (gh98-1) then H2 (gh98-2): `list` shows the one line of gh98-2, offering merge, send back and more info; `show gh98-1` says `withdrawn`, `> head moved` (the raise at H2 checks gh98-1's head first, as every entry point does: [inbox#ask-life](../../../../docs/specs/inbox.spec.html#ask-life)).

## Gotchas

- H1 and H2 are rebuilt with the realcase recording's identity and dates; another date makes other shas, and merge-ask reads a head the tapes do not hold.
- The driving agent carries `PI_CODING_AGENT`: the answer case unsets it, or it is refused like an agent's.
