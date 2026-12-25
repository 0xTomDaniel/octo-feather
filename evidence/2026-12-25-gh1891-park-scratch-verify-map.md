# gh1891: the scratch-roots verify map drives a park's bound and the closed-lane sweep

Change: .agents/skills/verify-octo-feather/features/scratch-roots.md names comms spec #roles-park and #1891 among its rules, how a user reaches the park's trim and the sweep (`octo-feather-scratch --help`, park), and four cases the helper's drive_park_roots runs (`park-spawn`, `park`, `park-list`, `park-swept`) in the agent cases' testkit Herdr world.

Smoke: .agents/skills/verify-octo-feather/features/scratch-roots.md (verify-octo-feather run scratch-roots, below)

## Run on this checkout at 2ed625700, scratch run and evidence dirs

- `verify-octo-feather run scratch-roots`: exit 0, all 25 cases PASS, the four new ones among them: `herdr-close --park w1:p5` stderr `octo-feather-scratch: parked <root> (session <s>): held 24.0 MB; dropped repo-copy (24.0 MB); keeps 12 KB: notes.md`; `list` the root `parked` in KB; lane gh7 moved to lanes/archive/, `sweep` stderr `removed <root> (12 KB, agent; parked, its lane gh7 closed: session <s> in its archived hand-off log, in no open lane's or the director's)`. Evidence record 20261225T080840Z-66881748 (quality#acceptance-verify-map-current).

No live Herdr, GitHub or model route.

## Rerun at 629e1094e (only the sweep command removes closed lanes' parked roots)

- `verify-octo-feather run scratch-roots`: exit 0, all 25 cases PASS, `park-swept` (the sweep command) removing the archived lane's parked root as before; evidence record 20261225T083243Z-dd703b91.

## Rerun at 8c0eb55fc (every sweep applies the closed-lane rule once the lane's teardown is done)

- `verify-octo-feather run scratch-roots`: exit 0, all 25 cases PASS (`park-swept`: the lane has no post-merge record, so its root goes); evidence record 20261225T090006Z-7c13421f.

## Rerun at the gh1800 merge (#1896) plus the logged removals

- `verify-octo-feather run scratch-roots`, OCTO_FEATHER_SCRATCH and XDG_STATE_HOME of my own (never the box's): exit 0, all 26 cases PASS, `park-swept` naming `closed lane gh7 (the closed-lane rule, --help park)`; evidence record 20261225T121646Z-377e9b3c.
