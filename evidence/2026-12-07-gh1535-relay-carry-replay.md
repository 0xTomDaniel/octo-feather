# Relay carry rule replay (#1607, lane gh1535)

Built by `evidence/2026-12-07-gh1535-relay-carry-replay.py` (its docstring says how), at kit commit a4e46c5f5687 (the tree of f3ea9dc3, its message amended after the run), read-only: no relay recorded.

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

carried: ea3e92823131 to 9d0d17565efe: qc status commits 9d0d17565efe change only docs/specs/comms.status.json, docs/specs/issue-lifecycle.status.json, docs/specs/quality.status.json, docs/specs/roles.status.json, docs/specs/skills.status.json, docs/specs/templates.status.json; clean merge of main a14a68400ed9: lane hunks identical (77 files, sha256 46157aa65747); wrapper 78f2cc5d5489 of a14a68400ed9 carries it (tree equal); resolution of merge 0b1add9179ec (docs/specs/issue-lifecycle.spec.html, scripts/merge_ask.py, scripts/octo-feather-spec-status) inside the regions that conflicted, reviewed clear: https://github.com/0xTomDaniel/octo-feather/pull/1506#issuecomment-7464371830; gate, CI and qc green on 9d0d17565efe, no spec call added

commits that do not carry, for the owner:
- `none`

against the director's call: agrees

### PR #1501: 8b086833331b to 1583e904ea75 (base 66a4ad1ddbff)

refused:

commits that do not carry, for the owner:
- `9a726716e04d commit "fix(qc): a picture comparison's record id no longer overwrites a prior row's proof kind": scripts/octo-feather-qc, tests/gate/kit/qc_prototype_compare.py, tests/gate/kit/test_qc_prototype_compare.py`
- `3b1a066ca274 lane merge "Merge branch 'gh1478-main' into gh1478"; it brings in 9a726716e04d, neither held by the relayed head nor carried`

against the director's call: agrees

### PR #1537: ffdfb05ed8f4 to e8a37e01385f (base f5b1abff2bea)

carried: ffdfb05ed8f4 to e8a37e01385f: qc status commits e8a37e01385f change only docs/specs/issue-lifecycle.status.json, docs/specs/prototyping.status.json, docs/specs/quality.status.json, docs/specs/templates.status.json; wrapper e7e3ba4bcb2a of 29f1c304694a carries it (tree equal); resolution of merge 29f1c304694a (scripts/octo-feather-qc) inside the regions that conflicted, reviewed clear: https://github.com/0xTomDaniel/octo-feather/pull/1537#issuecomment-7472035400; gate, CI and qc green on e8a37e01385f, no spec call added

commits that do not carry, for the owner:
- `none`

against the director's call: agrees

### PR #1516: 745e5045ad47 to 602748f74199 (base 3e5bba78cce9)

refused:

commits that do not carry, for the owner:
- `3c80c9e436b4 commit "fix(testkit): semantic conflict of the merge 774afc86: main #1512's test x lane's run root": tests/gate/kit/testkit/systemd.py`
- `10000ae0cebb commit "fix(verify): merge-ask-proof brownfield-full checks expect the hand-in's covers line first (#1537)": .agents/skills/verify-octo-feather/scripts/verify-octo-feather`
- `72f78588d2d7 lane merge "Merge branch 'gh694-main' into gh694"; it brings in 10000ae0cebb, neither held by the relayed head nor carried`
- `4fa02612614b commit 'fix(scratch): every scratch root path within a 24-byte budget, so unix sockets under TMPDIR fit sun_path (#694)': .agents/skills/verify-octo-feather/features/scratch-roots.md, .agents/skills/verify-octo-feather/scripts/verify-octo-feather, scripts/octo-feather-scratch, tests/gate/kit/gate_scratch.py, tests/gate/kit/gate_untouched.py, tests/gate/kit/parity_lever.py, tests/gate/kit/scratch_need.py, tests/gate/kit/scratch_roots.py, tests/gate/kit/scratch_runs.py, tests/gate/kit/test_scratch_roots.py`
- `9600a9f18328 commit "fix(test): qa-kit-ref's sandbox proof line matches a root of any name (#694, after 4fa02612)": tests/gate/kit/qa_sections.py`
- `39a00aebb2dd lane merge "Merge branch 'gh694-main' into gh694"; it brings in 4fa02612614b, 9600a9f18328, neither held by the relayed head nor carried`
- `d6f1b1c6e70b commit "fix(test): read a scratch root's kind and state from `octo-feather-scratch list`, not its marker; test_short covers kept and checkout roots (#694)": .agents/skills/verify-octo-feather/scripts/verify-octo-feather, tests/gate/kit/parity_lever.py, tests/gate/kit/scratch_roots.py`
- `636ea4d8181c lane merge "Merge branch 'gh694-main' into gh694"; it brings in d6f1b1c6e70b, neither held by the relayed head nor carried`

against the director's call: agrees

### PR #1561: 2f18919d1148 to 221f034c6f23 (base 8454f3f713f2)

carried: 2f18919d1148 to 221f034c6f23: qc status commits 221f034c6f23 change only docs/specs/comms.status.json, docs/specs/issue-lifecycle.status.json, docs/specs/quality.status.json, docs/specs/roles.status.json; resolution of merge 160bf9b56b58 (qc.toml, tests/gate/kit/testkit/herdr.py) inside the regions that conflicted, reviewed clear: https://github.com/0xTomDaniel/octo-feather/pull/1561#issuecomment-7490323067; gate, CI and qc green on 221f034c6f23, no spec call added; eval repin 8f78db14ec0d moves qc's demos to run 20261207T155154Z-d6954c, evidence evidence/2026-12-07-gh1541-1557-main-merge-repin.md; lane merge 50eca75bed53, git's own merge, brings in only commits the relayed head holds or that carry (2 commits)

commits that do not carry, for the owner:
- `none`

against the director's call: agrees

### PR #1525: d33cd283c212 to 50598faaeba8 (base f2dd8d329894)

carried: d33cd283c212 to 50598faaeba8: qc status commits 50598faaeba8 change only docs/specs/comms.status.json, docs/specs/issue-lifecycle.status.json, docs/specs/prototyping.status.json, docs/specs/quality.status.json, docs/specs/roles.status.json, docs/specs/skills.status.json, docs/specs/templates.status.json; wrapper 69c85fbbff7c of 3c4febfaa0af carries it (tree equal); resolution of merge 3c4febfaa0af (scripts/post_merge.py, tests/gate/kit/lane_start.py) inside the regions that conflicted, reviewed clear: https://github.com/0xTomDaniel/octo-feather/pull/1525#issuecomment-7494124398; gate, CI and qc green on 50598faaeba8, no spec call added

commits that do not carry, for the owner:
- `none`

against the director's call: agrees

### PR #1556: 7f354113a060 to b7336fe6b308 (base fbdc6d416740)

refused:
- t
- h
- e
-  
- d
- i
- r
- e
- c
- t
- o
- r
-  
- c
- a
- r
- r
- i
- e
- d
-  
- t
- h
- e
-  
- r
- e
- l
- a
- y
-  
- u
- n
- d
- e
- r
-  
- t
- h
- e
-  
- r
- u
- l
- i
- n
- g
- ,
-  
- n
- a
- m
- i
- n
- g
-  
- 6
- e
- 9
- 3
- 1
- 5
- a
- 5
- ,
-  
- 4
- 7
- 9
- f
- 9
- 7
- 1
- d
-  
- a
- n
- d
-  
- 9
- 2
- 3
- 9
- d
- 5
- 1
- 6
- ;
-  
- t
- h
- e
-  
- l
- a
- n
- d
- i
- n
- g
-  
- 9
- 2
- 3
- 9
- d
- 5
- 1
- 6
-  
- a
- l
- s
- o
-  
- b
- r
- i
- n
- g
- s
-  
- i
- n
-  
- 7
- 4
- 6
- 6
- 6
- 3
- d
- 4
- ,
-  
- t
- h
- e
-  
- w
- o
- r
- k
- e
- r
- '
- s
-  
- e
- a
- r
- l
- i
- e
- r
-  
- m
- e
- r
- g
- e
-  
- o
- f
-  
- m
- a
- i
- n
-  
- (
- f
- 2
- d
- d
- 8
- d
- 3
- 2
- )
-  
- t
- h
- a
- t
-  
- t
- h
- e
-  
- a
- p
- p
- r
- o
- v
- e
- d
-  
- h
- e
- a
- d
-  
- 7
- f
- 3
- 5
- 4
- 1
- 1
- 3
-  
- d
- o
- e
- s
-  
- n
- o
- t
-  
- h
- o
- l
- d
- .
-  
- I
- t
- s
-  
- r
- e
- s
- o
- l
- u
- t
- i
- o
- n
-  
- a
- d
- d
- s
-  
- a
-  
- l
- i
- n
- e
-  
- t
- o
-  
- t
- e
- s
- t
- s
- /
- g
- a
- t
- e
- /
- k
- i
- t
- /
- a
- g
- e
- n
- t
- _
- s
- c
- o
- p
- e
- .
- p
- y
-  
- (
- `
- g
- i
- t
-  
- s
- h
- o
- w
-  
- -
- -
- r
- e
- m
- e
- r
- g
- e
- -
- d
- i
- f
- f
-  
- 7
- 4
- 6
- 6
- 6
- 3
- d
- 4
-  
- -
- -
-  
- t
- e
- s
- t
- s
- /
- g
- a
- t
- e
- /
- k
- i
- t
- /
- a
- g
- e
- n
- t
- _
- s
- c
- o
- p
- e
- .
- p
- y
- `
- :
-  
- l
- i
- n
- e
-  
- 1
- 9
- 9
- ,
-  
- a
-  
- c
- o
- m
- m
- a
- n
- d
-  
- t
- y
- p
- e
- d
-  
- a
- f
- t
- e
- r
-  
- t
- h
- e
-  
- s
- p
- a
- w
- n
- )
- ,
-  
- a
-  
- f
- i
- l
- e
-  
- w
- i
- t
- h
-  
- n
- o
-  
- c
- o
- n
- f
- l
- i
- c
- t
-  
- i
- n
-  
- t
- h
- a
- t
-  
- m
- e
- r
- g
- e
- :
-  
- a
-  
- f
- i
- x
-  
- w
- i
- t
- h
-  
- n
- o
-  
- t
- e
- x
- t
-  
- c
- o
- n
- f
- l
- i
- c
- t
- ,
-  
- w
- h
- i
- c
- h
-  
- t
- h
- e
-  
- r
- u
- l
- i
- n
- g
-  
- n
- e
- v
- e
- r
-  
- c
- a
- r
- r
- i
- e
- s
- .
-  
- T
- h
- e
-  
- r
- u
- l
- e
-  
- r
- i
- g
- h
- t
- l
- y
-  
- s
- e
- n
- d
- s
-  
- i
- t
-  
- t
- o
-  
- t
- h
- e
-  
- o
- w
- n
- e
- r
- .

commits that do not carry, for the owner:
- `746663d45b57 resolved main merge 'Merge origin/main (f2dd8d32, #1561 gh1541) into gh1542-w10': tests/gate/kit/agent_scope.py, tests/gate/kit/testkit/herdr.py; resolution verdict: https://github.com/0xTomDaniel/octo-feather/pull/1556#issuecomment-7497267387; condition 1 fails: its resolution changes lines outside any region that conflicted (against git's automatic merge): tests/gate/kit/agent_scope.py (lines after 198, no conflict in it)`
- `9239d516db42 lane merge "Merge branch 'gh1542-w10' into gh1542"; it brings in 746663d45b57, neither held by the relayed head nor carried`

against the director's call: differs: the director carried the relay under the ruling, naming 6e9315a5, 479f971d and 9239d516; the landing 9239d516 also brings in 746663d4, the worker's earlier merge of main (f2dd8d32) that the approved head 7f354113 does not hold. Its resolution adds a line to tests/gate/kit/agent_scope.py (`git show --remerge-diff 746663d4 -- tests/gate/kit/agent_scope.py`: line 199, a command typed after the spawn), a file with no conflict in that merge: a fix with no text conflict, which the ruling never carries. The rule rightly sends it to the owner.
