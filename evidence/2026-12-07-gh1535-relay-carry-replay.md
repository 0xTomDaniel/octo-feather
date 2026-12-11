# Relay carry rule replay (#1607, lane gh1535)

Built by `evidence/2026-12-07-gh1535-relay-carry-replay.py` (its docstring says how: the public relay command as the director, in an isolated state dir and clone per PR), at kit commit 88a78134dc77. No relay recorded in the box's state. PR #1556's section regenerated alone at 499f568c (`--pr 1556`), condition 1 naming each line.

| PR | approved | head | base | the rule | commits needing the owner | the director's call | against it |
|---|---|---|---|---|---|---|---|
| #1506 | ea3e92823131 | 9d0d17565efe | 2b23aaad053c | carries by the tool alone | none | the ruling applied by hand | agrees |
| #1501 | 8b086833331b | 1583e904ea75 | 66a4ad1ddbff | needs the owner | 9a726716e04d, 3b1a066ca274 | the owner's word (https://github.com/0xTomDaniel/octo-feather/issues/1478#issuecomment-7469970829) | agrees |
| #1537 | ffdfb05ed8f4 | e8a37e01385f | f5b1abff2bea | carries by the tool alone | none | the ruling applied by hand | agrees |
| #1516 | 745e5045ad47 | 602748f74199 | 3e5bba78cce9 | needs the owner | 3c80c9e436b4, 10000ae0cebb, 72f78588d2d7, 4fa02612614b, 9600a9f18328, 39a00aebb2dd, d6f1b1c6e70b, 636ea4d8181c | the owner's word (https://github.com/0xTomDaniel/octo-feather/issues/694#issuecomment-7487327785) | agrees |
| #1561 | 2f18919d1148 | 221f034c6f23 | 8454f3f713f2 | carries by the tool alone | none | the ruling applied by hand | agrees |
| #1525 | d33cd283c212 | 50598faaeba8 | f2dd8d329894 | carries by the tool alone | none | the ruling applied by hand | agrees |
| #1556 | 7f354113a060 | b7336fe6b308 | fbdc6d416740 | needs the owner | 746663d45b57, 9239d516db42 | the ruling applied by hand | differs |

### PR #1506: ea3e92823131 to 9d0d17565efe (base 2b23aaad053c)

`$ octo-feather-lane relay 1506 9d0d17565efe704bf21d571a16732b40a307e86a --approved ea3e92823131855fcaf9df514c19b3369fa6439e` (exit 0)

```text
relayed: PR #1506 at head 9d0d17565efe (lane gh1460); recorded in <scratch>/xdg/octo-feather/director.handoffs.jsonl
approved head: ea3e92823131 (--approved), carried: ea3e92823131 to 9d0d17565efe: qc status commits 9d0d17565efe change only docs/specs/comms.status.json, docs/specs/issue-lifecycle.status.json, docs/specs/quality.status.json, docs/specs/roles.status.json, docs/specs/skills.status.json, docs/specs/templates.status.json; clean merge of main a14a68400ed9: lane hunks identical (77 files, sha256 46157aa65747); wrapper 78f2cc5d5489 of a14a68400ed9 carries it (tree equal); resolution of merge 0b1add9179ec (docs/specs/issue-lifecycle.spec.html, scripts/merge_ask.py, scripts/octo-feather-spec-status) inside the regions that conflicted, reviewed clear: https://github.com/0xTomDaniel/octo-feather/pull/1506#issuecomment-7464371830; gate, CI and qc green on 9d0d17565efe, no spec call added
```

Against the director's call: agrees

### PR #1501: 8b086833331b to 1583e904ea75 (base 66a4ad1ddbff)

`$ octo-feather-lane relay 1501 1583e904ea7542c721f85a192b757c8cbbb17662 --approved 8b086833331bc7a0133a0ab1cc179c28734b32c4` (exit 1)

```text
octo-feather-lane relay: PR #1501 at 1583e904ea75: the approval of 8b086833331b (--approved) does not carry, nothing recorded:
  commit 9a726716e04d "fix(qc): a picture comparison's record id no longer overwrit" after the relayed head 8b086833331b changes scripts/octo-feather-qc, tests/gate/kit/qc_prototype_compare.py, tests/gate/kit/test_qc_prototype_compare.py, not only the status files qc writes (docs/specs/comms.status.json, docs/specs/index.status.json, docs/specs/issue-lifecycle.status.json, docs/specs/judgment.status.json, docs/specs/overview.status.json, docs/specs/prototyping.status.json, docs/specs/quality.status.json, docs/specs/remote.status.json, docs/specs/roles.status.json, docs/specs/skills.status.json, docs/specs/spend.status.json, docs/specs/templates.status.json): send a new merge ask for 1583e904ea75
  lane merge 3b1a066ca274 "Merge branch 'gh1478-main' into gh1478" after the relayed head 8b086833331b: it brings in 9a726716e04d, neither held by the relayed head nor carried
commits after 8b086833331b that do not carry, for the owner:
  9a726716e04d commit "fix(qc): a picture comparison's record id no longer overwrites a prior row's proof kind": scripts/octo-feather-qc, tests/gate/kit/qc_prototype_compare.py, tests/gate/kit/test_qc_prototype_compare.py
  3b1a066ca274 lane merge "Merge branch 'gh1478-main' into gh1478"; it brings in 9a726716e04d, neither held by the relayed head nor carried
once the owner approves them: octo-feather-lane relay 1501 1583e904ea7542c721f85a192b757c8cbbb17662 --approved 8b086833331b --owner-approved <link to the owner's word>
```

Against the director's call: agrees

### PR #1537: ffdfb05ed8f4 to e8a37e01385f (base f5b1abff2bea)

`$ octo-feather-lane relay 1537 e8a37e01385fb1c05187d19e5ffd51c1b27b3695 --approved ffdfb05ed8f4c4a5d3c2f947db97cd6c13bb23f5` (exit 0)

```text
relayed: PR #1537 at head e8a37e01385f (lane gh1519); recorded in <scratch>/xdg/octo-feather/director.handoffs.jsonl
approved head: ffdfb05ed8f4 (--approved), carried: ffdfb05ed8f4 to e8a37e01385f: qc status commits e8a37e01385f change only docs/specs/issue-lifecycle.status.json, docs/specs/prototyping.status.json, docs/specs/quality.status.json, docs/specs/templates.status.json; wrapper e7e3ba4bcb2a of 29f1c304694a carries it (tree equal); resolution of merge 29f1c304694a (scripts/octo-feather-qc) inside the regions that conflicted, reviewed clear: https://github.com/0xTomDaniel/octo-feather/pull/1537#issuecomment-7472035400; gate, CI and qc green on e8a37e01385f, no spec call added
```

Against the director's call: agrees

### PR #1516: 745e5045ad47 to 602748f74199 (base 3e5bba78cce9)

`$ octo-feather-lane relay 1516 602748f7419908257314e6b8af4a8715e593b12f --approved 745e5045ad4731aa4e321d968d4d18f178a86bcf` (exit 1)

```text
octo-feather-lane relay: PR #1516 at 602748f74199: the approval of 745e5045ad47 (--approved) does not carry, nothing recorded:
  commit 3c80c9e436b4 'fix(testkit): semantic conflict of the merge 774afc86: main ' after the relayed head 745e5045ad47 changes tests/gate/kit/testkit/systemd.py, not only the status files qc writes (docs/specs/comms.status.json, docs/specs/index.status.json, docs/specs/issue-lifecycle.status.json, docs/specs/judgment.status.json, docs/specs/overview.status.json, docs/specs/prototyping.status.json, docs/specs/quality.status.json, docs/specs/remote.status.json, docs/specs/roles.status.json, docs/specs/skills.status.json, docs/specs/spend.status.json, docs/specs/templates.status.json): send a new merge ask for 602748f74199
  commit 10000ae0cebb 'fix(verify): merge-ask-proof brownfield-full checks expect t' after the relayed head 745e5045ad47 changes .agents/skills/verify-octo-feather/scripts/verify-octo-feather, not only the status files qc writes (docs/specs/comms.status.json, docs/specs/index.status.json, docs/specs/issue-lifecycle.status.json, docs/specs/judgment.status.json, docs/specs/overview.status.json, docs/specs/prototyping.status.json, docs/specs/quality.status.json, docs/specs/remote.status.json, docs/specs/roles.status.json, docs/specs/skills.status.json, docs/specs/spend.status.json, docs/specs/templates.status.json): send a new merge ask for 602748f74199
  commit 4fa02612614b 'fix(scratch): every scratch root path within a 24-byte budge' after the relayed head 745e5045ad47 changes .agents/skills/verify-octo-feather/features/scratch-roots.md, .agents/skills/verify-octo-feather/scripts/verify-octo-feather, scripts/octo-feather-scratch, tests/gate/kit/gate_scratch.py, tests/gate/kit/gate_untouched.py, tests/gate/kit/parity_lever.py, tests/gate/kit/scratch_need.py, tests/gate/kit/scratch_roots.py, tests/gate/kit/scratch_runs.py, tests/gate/kit/test_scratch_roots.py, not only the status files qc writes (docs/specs/comms.status.json, docs/specs/index.status.json, docs/specs/issue-lifecycle.status.json, docs/specs/judgment.status.json, docs/specs/overview.status.json, docs/specs/prototyping.status.json, docs/specs/quality.status.json, docs/specs/remote.status.json, docs/specs/roles.status.json, docs/specs/skills.status.json, docs/specs/spend.status.json, docs/specs/templates.status.json): send a new merge ask for 602748f74199
  commit 9600a9f18328 "fix(test): qa-kit-ref's sandbox proof line matches a root of" after the relayed head 745e5045ad47 changes tests/gate/kit/qa_sections.py, not only the status files qc writes (docs/specs/comms.status.json, docs/specs/index.status.json, docs/specs/issue-lifecycle.status.json, docs/specs/judgment.status.json, docs/specs/overview.status.json, docs/specs/prototyping.status.json, docs/specs/quality.status.json, docs/specs/remote.status.json, docs/specs/roles.status.json, docs/specs/skills.status.json, docs/specs/spend.status.json, docs/specs/templates.status.json): send a new merge ask for 602748f74199
  commit d6f1b1c6e70b "fix(test): read a scratch root's kind and state from `octo-f" after the relayed head 745e5045ad47 changes .agents/skills/verify-octo-feather/scripts/verify-octo-feather, tests/gate/kit/parity_lever.py, tests/gate/kit/scratch_roots.py, not only the status files qc writes (docs/specs/comms.status.json, docs/specs/index.status.json, docs/specs/issue-lifecycle.status.json, docs/specs/judgment.status.json, docs/specs/overview.status.json, docs/specs/prototyping.status.json, docs/specs/quality.status.json, docs/specs/remote.status.json, docs/specs/roles.status.json, docs/specs/skills.status.json, docs/specs/spend.status.json, docs/specs/templates.status.json): send a new merge ask for 602748f74199
  lane merge 72f78588d2d7 "Merge branch 'gh694-main' into gh694" after the relayed head 745e5045ad47: it brings in 10000ae0cebb, neither held by the relayed head nor carried
  lane merge 39a00aebb2dd "Merge branch 'gh694-main' into gh694" after the relayed head 745e5045ad47: it brings in 4fa02612614b, 9600a9f18328, neither held by the relayed head nor carried
  lane merge 636ea4d8181c "Merge branch 'gh694-main' into gh694" after the relayed head 745e5045ad47: it brings in d6f1b1c6e70b, neither held by the relayed head nor carried
commits after 745e5045ad47 that do not carry, for the owner:
  3c80c9e436b4 commit "fix(testkit): semantic conflict of the merge 774afc86: main #1512's test x lane's run root": tests/gate/kit/testkit/systemd.py
  10000ae0cebb commit "fix(verify): merge-ask-proof brownfield-full checks expect the hand-in's covers line first (#1537)": .agents/skills/verify-octo-feather/scripts/verify-octo-feather
  72f78588d2d7 lane merge "Merge branch 'gh694-main' into gh694"; it brings in 10000ae0cebb, neither held by the relayed head nor carried
  4fa02612614b commit 'fix(scratch): every scratch root path within a 24-byte budget, so unix sockets under TMPDIR fit sun_path (#694)': .agents/skills/verify-octo-feather/features/scratch-roots.md, .agents/skills/verify-octo-feather/scripts/verify-octo-feather, scripts/octo-feather-scratch, tests/gate/kit/gate_scratch.py, tests/gate/kit/gate_untouched.py, tests/gate/kit/parity_lever.py, tests/gate/kit/scratch_need.py, tests/gate/kit/scratch_roots.py, tests/gate/kit/scratch_runs.py, tests/gate/kit/test_scratch_roots.py
  9600a9f18328 commit "fix(test): qa-kit-ref's sandbox proof line matches a root of any name (#694, after 4fa02612)": tests/gate/kit/qa_sections.py
  39a00aebb2dd lane merge "Merge branch 'gh694-main' into gh694"; it brings in 4fa02612614b, 9600a9f18328, neither held by the relayed head nor carried
  d6f1b1c6e70b commit "fix(test): read a scratch root's kind and state from `octo-feather-scratch list`, not its marker; test_short covers kept and checkout roots (#694)": .agents/skills/verify-octo-feather/scripts/verify-octo-feather, tests/gate/kit/parity_lever.py, tests/gate/kit/scratch_roots.py
  636ea4d8181c lane merge "Merge branch 'gh694-main' into gh694"; it brings in d6f1b1c6e70b, neither held by the relayed head nor carried
once the owner approves them: octo-feather-lane relay 1516 602748f7419908257314e6b8af4a8715e593b12f --approved 745e5045ad47 --owner-approved <link to the owner's word>
```

Against the director's call: agrees

### PR #1561: 2f18919d1148 to 221f034c6f23 (base 8454f3f713f2)

`$ octo-feather-lane relay 1561 221f034c6f232d97b0c5b0c96c315e5618f01cd3 --approved 2f18919d11488e314adc832f64f527d30917b8da` (exit 0)

```text
relayed: PR #1561 at head 221f034c6f23 (lane gh1541); recorded in <scratch>/xdg/octo-feather/director.handoffs.jsonl
approved head: 2f18919d1148 (--approved), carried: 2f18919d1148 to 221f034c6f23: qc status commits 221f034c6f23 change only docs/specs/comms.status.json, docs/specs/issue-lifecycle.status.json, docs/specs/quality.status.json, docs/specs/roles.status.json; resolution of merge 160bf9b56b58 (qc.toml, tests/gate/kit/testkit/herdr.py) inside the regions that conflicted, reviewed clear: https://github.com/0xTomDaniel/octo-feather/pull/1561#issuecomment-7490323067; gate, CI and qc green on 221f034c6f23, no spec call added; eval repin 8f78db14ec0d moves qc's demos to run 20261207T155154Z-d6954c, evidence evidence/2026-12-07-gh1541-1557-main-merge-repin.md (run 20261207T155154Z-d6954c); lane merge 50eca75bed53, git's own merge, brings in only commits the relayed head holds or that carry (2 commits)
```

Against the director's call: agrees

### PR #1525: d33cd283c212 to 50598faaeba8 (base f2dd8d329894)

`$ octo-feather-lane relay 1525 50598faaeba8d04a5b412d2c0919b995979f9ce7 --approved d33cd283c21234493c5f027c513d0d49de6bff72` (exit 0)

```text
relayed: PR #1525 at head 50598faaeba8 (lane gh1457); recorded in <scratch>/xdg/octo-feather/director.handoffs.jsonl
approved head: d33cd283c212 (--approved), carried: d33cd283c212 to 50598faaeba8: qc status commits 50598faaeba8 change only docs/specs/comms.status.json, docs/specs/issue-lifecycle.status.json, docs/specs/prototyping.status.json, docs/specs/quality.status.json, docs/specs/roles.status.json, docs/specs/skills.status.json, docs/specs/templates.status.json; wrapper 69c85fbbff7c of 3c4febfaa0af carries it (tree equal); resolution of merge 3c4febfaa0af (scripts/post_merge.py, tests/gate/kit/lane_start.py) inside the regions that conflicted, reviewed clear: https://github.com/0xTomDaniel/octo-feather/pull/1525#issuecomment-7494124398; gate, CI and qc green on 50598faaeba8, no spec call added
```

Against the director's call: agrees

### PR #1556: 7f354113a060 to b7336fe6b308 (base fbdc6d416740)

`$ octo-feather-lane relay 1556 b7336fe6b308249dbfd0139d3416b1791be84e7c --approved 7f354113a060d815b1e540f2189395fcca1d08d9` (exit 1)

```text
octo-feather-lane relay: PR #1556 at b7336fe6b308: the approval of 7f354113a060 (--approved) does not carry, nothing recorded:
  resolved main merge 746663d45b57 'Merge origin/main (f2dd8d32, #1561 gh1541) into gh1542-w10' after the relayed head 7f354113a060: condition 1 fails: its resolution changes lines outside any region that conflicted (`git show --remerge-diff 746663d45b57`: - numbered in git's automatic merge, + in the merge): tests/gate/kit/agent_scope.py (no conflict in it): tests/gate/kit/agent_scope.py:199 +            (d / f"run-{pane}").write_text("exec sleep 60\n")  # a command typed after the spawn
  lane merge 9239d516db42 "Merge branch 'gh1542-w10' into gh1542" after the relayed head 7f354113a060: it brings in 746663d45b57, neither held by the relayed head nor carried
commits after 7f354113a060 that do not carry, for the owner:
  746663d45b57 resolved main merge 'Merge origin/main (f2dd8d32, #1561 gh1541) into gh1542-w10': tests/gate/kit/agent_scope.py, tests/gate/kit/testkit/herdr.py; resolution verdict: https://github.com/0xTomDaniel/octo-feather/pull/1556#issuecomment-7497267387; condition 1 fails: its resolution changes lines outside any region that conflicted (`git show --remerge-diff 746663d45b57`: - numbered in git's automatic merge, + in the merge): tests/gate/kit/agent_scope.py (no conflict in it): tests/gate/kit/agent_scope.py:199 +            (d / f"run-{pane}").write_text("exec sleep 60\n")  # a command typed after the spawn
  9239d516db42 lane merge "Merge branch 'gh1542-w10' into gh1542"; it brings in 746663d45b57, neither held by the relayed head nor carried
once the owner approves them: octo-feather-lane relay 1556 b7336fe6b308249dbfd0139d3416b1791be84e7c --approved 7f354113a060 --owner-approved <link to the owner's word>
```

Against the director's call: differs. the director carried the relay under the ruling, naming 6e9315a5, 479f971d and 9239d516; the landing 9239d516 also brings in 746663d4, the worker's earlier merge of main (f2dd8d32) that the approved head 7f354113 does not hold. Its resolution adds a line to tests/gate/kit/agent_scope.py (`git show --remerge-diff 746663d4 -- tests/gate/kit/agent_scope.py`: a command typed after the spawn), a file with no conflict in that merge: a fix with no text conflict, which the ruling never carries. The rule rightly sends it to the owner.
