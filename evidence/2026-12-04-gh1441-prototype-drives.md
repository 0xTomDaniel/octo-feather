# gh1441 prototype drives: verify-octo-feather drive prototype-state, prototype-freeze

Smoke: .agents/skills/verify-octo-feather/SKILL.md .agents/skills/verify-octo-feather/features/README.md .agents/skills/verify-octo-feather/features/prototype-freeze.md .agents/skills/verify-octo-feather/features/prototype-state.md (each drive the files name, run by `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive prototype-state` and `drive prototype-freeze` at 3189b9d8), a scratch copy of tests/fixtures/prototype-target, the real Spec Chat at the kit's pin on loopback in a scratch XDG_STATE_HOME. Every process stopped (`octo-feather-prototype stop`, `review-host stop`); none left after.

Removed: nothing.

```
prototype-state @ rev 3189b9d8, 2026-12-04T02:07:11Z
PASS start: sh -c 'cd "$1" && shift && exec octo-feather-prototype "$@"' sh /tmp/verify-octo-feather.1000.1356408944/run/scratch/prototype-state/shape start screen docs/specs/screen.spec.html --owner w1:p1 
PASS state-started: sh -c 'cd "$1" && shift && exec octo-feather-prototype "$@"' sh /tmp/verify-octo-feather.1000.1356408944/run/scratch/prototype-state/shape state screen 
PASS freeze: sh -c 'cd "$1" && shift && exec octo-feather-prototype "$@"' sh /tmp/verify-octo-feather.1000.1356408944/run/scratch/prototype-state/shape freeze screen 
PASS state-frozen: sh -c 'cd "$1" && shift && exec octo-feather-prototype "$@"' sh /tmp/verify-octo-feather.1000.1356408944/run/scratch/prototype-state/shape state screen 
PASS note-draft: curl -fsS -X POST -H 'Content-Type: application/json' --data '{"id": "u1", "event": "comment", "anchorId": "value", "target": null, "quote": null, "text": "Make the value bold", "createdAt": "2026-12-04T
PASS state-draft: sh -c 'cd "$1" && shift && exec octo-feather-prototype "$@"' sh /tmp/verify-octo-feather.1000.1356408944/run/scratch/prototype-state/shape state screen 
PASS note-sent: curl -fsS -X POST -H 'Content-Type: application/json' --data '{"id": "h1", "event": "handoff", "events": ["u1"], "anchorId": "", "target": null, "text": "", "createdAt": "2026-12-04T02:07:18Z", "schemaVer
PASS state-live: sh -c 'cd "$1" && shift && exec octo-feather-prototype "$@"' sh /tmp/verify-octo-feather.1000.1356408944/run/scratch/prototype-state/shape state screen 
PASS stop: sh -c 'cd "$1" && shift && exec octo-feather-prototype "$@"' sh /tmp/verify-octo-feather.1000.1356408944/run/scratch/prototype-state/shape stop screen 
PASS review-host-stop: review-host stop 
PASS prototype-state
verify-octo-feather: evidence record 20261204T020721Z-ba9c1c18 (criterion prototyping#acceptance-unfreeze; commit 3189b9d8)
prototype-freeze @ rev 3189b9d8, 2026-12-04T02:07:22Z
PASS help: octo-feather-prototype --help 
PASS start: sh -c 'cd "$1" && shift && exec octo-feather-prototype "$@"' sh /tmp/verify-octo-feather.1000.1356408944/run/scratch/prototype-freeze/shape start screen docs/specs/screen.spec.html --owner w1:p1 
PASS note: curl -fsS -X POST -H 'Content-Type: application/json' --data '{"id": "u1", "event": "comment", "anchorId": "value", "target": null, "quote": null, "text": "Make the title say Candidate one", "createdAt": "2026
PASS note-sent: curl -fsS -X POST -H 'Content-Type: application/json' --data '{"id": "h1", "event": "handoff", "events": ["u1"], "anchorId": "", "target": null, "text": "", "createdAt": "2026-12-04T02:07:26Z", "schemaVer
PASS acknowledge: sh /tmp/verify-octo-feather.1000.1356408944/run/scratch/prototype-freeze/sc/skill/review-spec/scripts/emit-reply.sh /tmp/verify-octo-feather.1000.1356408944/run/scratch/prototype-freeze/shape/docs/specs
PASS open-note: sh -c 'cd "$1" && shift && exec octo-feather-prototype "$@"' sh /tmp/verify-octo-feather.1000.1356408944/run/scratch/prototype-freeze/shape freeze screen 
PASS resolve: curl -fsS -X POST -H 'Content-Type: application/json' --data '{"id": "s1", "event": "status", "respondsTo": "u1", "status": "resolved", "createdAt": "2026-12-04T02:07:28Z", "schemaVersion": 1}' 'http://127.
PASS freeze: sh -c 'cd "$1" && shift && exec octo-feather-prototype "$@"' sh /tmp/verify-octo-feather.1000.1356408944/run/scratch/prototype-freeze/shape freeze screen 
PASS page: curl -sS -o /dev/null -D - http://127.0.0.1:35933/screen/docs/specs/mockups/screen/01-screen.mockup.html 
PASS screen: curl -sS -H 'Host: screen-prototype.localhost:35933' http://127.0.0.1:35933/ 
PASS stop: sh -c 'cd "$1" && shift && exec octo-feather-prototype "$@"' sh /tmp/verify-octo-feather.1000.1356408944/run/scratch/prototype-freeze/shape stop screen 
PASS review-host-stop: review-host stop 
PASS prototype-freeze
verify-octo-feather: evidence record 20261204T020738Z-76352616 (criterion prototyping#acceptance-freeze; commit 3189b9d8)
verify-octo-feather: evidence record 20261204T020739Z-4d16e611 (criterion prototyping#acceptance-freeze-open-note; commit 3189b9d8)
```
