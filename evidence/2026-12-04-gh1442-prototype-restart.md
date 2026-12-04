# gh1442 prototype restart: verify-octo-feather drive prototype-restart

Smoke: .agents/skills/verify-octo-feather/SKILL.md .agents/skills/verify-octo-feather/features/README.md .agents/skills/verify-octo-feather/features/prototype-restart.md .agents/skills/verify-octo-feather/scripts/verify-octo-feather (the drive the feature file names, run as `.agents/skills/verify-octo-feather/scripts/verify-octo-feather drive prototype-restart` at 1a5205ce, clean tree), a scratch copy of tests/fixtures/prototype-target, the pinned Spec Chat on loopback, every process stopped. Evidence record 20261204T020613Z-d1c33f8b (criterion prototyping#acceptance-fixture-write).

Removed: nothing.

Also driven by hand in a browser (agent-browser, own session): the screen's form saved "owner typed this" at the address restart printed; after `octo-feather-prototype restart screen` and a reload the value read "fixture value", also through Spec Chat's prototype origin. The same form submitted through Spec Chat's prototype origin got HTTP 405 (Spec Chat at its pin carries only reads to a prototype).

Observed facts (`<case>.obs.<key>`, `<HTTP status> <screen value>`):

```
restart-again.obs.screen: 200 fixture value
restart-first.obs.save: 303
restart-first.obs.screen: 200 fixture value
restart-first.obs.screen-after-save: 200 owner saved this
stop.obs.answers: 0
```

```
PASS start: ... env -C /tmp/vof1442/run/scratch/prototype-restart/shape octo-feather-prototype start screen docs/specs/screen.spec.html --owner w1:p1 
    stdout: checkout: /tmp/vof1442/run/scratch/prototype-restart/target-prototype-screen
    stdout: branch: prototype/screen at 49c0b02866210b2400ada633d8b27c959f8d1bad
    stdout: review: http://127.0.0.1:42419/screen/docs/specs/screen.spec.html
    exit: 0
PASS restart-first: ... env -C /tmp/vof1442/run/scratch/prototype-restart/shape octo-feather-prototype restart screen 
    stdout: prototype: http://127.0.0.1:48853 from /tmp/vof1442/run/scratch/prototype-restart/target-prototype-screen
    exit: 0
PASS restart-again: ... env -C /tmp/vof1442/run/scratch/prototype-restart/shape octo-feather-prototype restart screen 
    stdout: prototype: http://127.0.0.1:48853 from /tmp/vof1442/run/scratch/prototype-restart/target-prototype-screen
    exit: 0
PASS stop: ... env -C /tmp/vof1442/run/scratch/prototype-restart/shape octo-feather-prototype stop screen 
    stdout: stopped: http://127.0.0.1:48853 (/tmp/vof1442/run/scratch/prototype-restart/target-prototype-screen)
    exit: 0
verify-octo-feather: prototype-restart evidence: /tmp/vof1442/ev/prototype-restart
verify-octo-feather: drive prototype-restart PASS
verify-octo-feather: evidence record 20261204T020613Z-d1c33f8b (criterion prototyping#acceptance-fixture-write; read: octo-feather-evidence read --criterion prototyping#acceptance-fixture-write --commit 1a5205ce)
```
