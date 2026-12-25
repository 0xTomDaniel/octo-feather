"""The scenarios of tests/gate/kit/test_lane_start.py (its items), this file their command
(testkit.main): `octo-feather-lane start`, the director's lane start (issue-lifecycle spec
#acceptance-lane-start; issue 1155), offline.

Seam (ticket #1155, recorded before any test): `octo-feather-lane start` run as a command, the
testkit's herdr and gh stand-ins first on PATH (testkit/herdr.py's FAKE_HERDR world,
testkit/gh.py's store holding repo o/r and its open issue 905), the real octo-feather-start and
herdr-spawn behind it. The target is a scratch clone of a local origin whose main moved after the
clone, so the lane branch must come from origin's main as fetched, not the checkout's stale main.

  started  run from the director's pane w0:p1 in the checkout: the lane workspace labelled gh905
           holds one tab, the supervisor gh905 (tab supervisor), and the director's workspace w0
           reads as before (`herdr workspace list` entry, `pane list`); the worktree
           <checkout>-gh905 is on branch gh905 at origin's main; lanes/gh905.toml holds exactly
           comms #lane-record's keys at launch; the supervisor received the goal, then the brief
           (its generated header, then the file's text) and nothing else; the director log holds one
           prod line for the lane (beside the spawn line herdr-spawn writes for the director's
           spawn); it printed `key=gh905 pane=<pane> issue=905`; Herdr names the supervisor's
           working directory that worktree. Each observation printed, for the qc demo.
  unicode_title  options before the ticket and in `--opt=value` form (argparse's grammar), a title
           with an emoji, a quote and a backslash: the record parses (tomllib) and its goal is the
           title exactly.
  refused  each exits 1 naming what it rejects and makes nothing (no worktree, branch, workspace,
           record or prompt): a missing --brief-file (argparse's usage error); `gh repo view`
           printing nameWithOwner null and an unknown field; issue-view printing a title that is no
           string (each edge validated before anything is made).

Seam (ticket #1735, recorded before any test): roles#acceptance-supervise-layout-linear,
`octo-feather-lane start`, the same Herdr stand-in, the testkit's Linear one (testkit/linear.py)
and GitHub the real recording TAPE's `repo view` only, never the store.

  linear_started  ENG-123 in a Linear target (its main's .octo-feather.toml): ENG-123 read from
           Linear, no GitHub issue; Herdr shows workspace eng-123 holding one tab, supervisor, its
           agent's cwd a worktree of the checkout on branch eng-123; the director's workspace w0
           reads as before (clause map: the scenario's docstring).

Seams (ticket #1156, recorded before any test): the same command and stand-ins.

  files    with --new TITLE --body-file FILE instead of a ticket (issue-lifecycle
           #acceptance-lane-start-files): the gh log holds one `issue create` with that title and
           body file and no --parent; issue-view 906 reads back that title and body and no parent;
           the lane started under gh906 (its record, its worktree); `filed=906` printed before
           `key=gh906 ...`.
  filed_stopped  a --new start that stops after filing (the goal's delivery failing once, the
           stand-in's prompt-down) printed `filed=906` all the same; rerun naming 906, the lane
           starts under gh906 and no second issue is filed.
  sub_issue  ticket 907, a sub-issue of 905 (issue-lifecycle #acceptance-lane-start-sub-issue):
           exit 1 naming 905; no worktree, branch, workspace, record or prompt for gh907, no issue
           filed.
  behind_kit  OCTO_FEATHER_KIT_INSTALL a scratch kit clone one commit behind its origin's main
           (issue 1158, #acceptance-lane-start-current-kit): exit 1 naming the install, its commit,
           main's, that it is behind main and its one fix, `octo-feather-lane kit-refresh` (issue
           1522; no `merge --ff-only`); no gh or herdr call, so no ticket read or filed, and
           no worktree, branch, workspace, record or prompt.

The other scenarios' kit install is a scratch kit clone at its origin's main, never the real
kit's origin (the command fetches the install's origin first).

Seams (ticket #1157, recorded before any test): issue-lifecycle#acceptance-lane-start-exists and
#acceptance-lane-start-rerun, `octo-feather-lane start` run as a command, the same stand-ins.

  exists   each of a lane record lanes/gh905.toml, a worktree <checkout>-gh905 (on branch gh905),
           a branch gh905 alone, and a Herdr workspace labelled gh905, there before a start: it
           exits 1 naming that one, leaves it as it was and starts no supervisor (no workspace,
           tab or agent started, no prompt, no record, no worktree it did not find).
  rerun    the stand-in refusing the goal's delivery once (its file prompt-down: Herdr's
           agent_blocked, nothing typed): the first run exits 1 naming step goal and that it was
           not delivered; the same start run again prints the first run's pane, and
           the lane has one worktree, one supervisor gh905 (one workspace create), one record,
           the goal then the brief once each, one spawn line and one prod line in the director
           log, and nothing kept of the start; a third run exits 1 naming the record.
  unknown_send  the stand-in timing out the goal's send once (its file prompt-timeout: the goal
           submitted, Herdr never seeing a turn; herdr-say exit 124): the first run exits 1
           naming step goal, delivery unknown and --shown/--absent; the same start again exits 1
           naming the unknown send, the supervisor's pane and what to look at, and sends nothing
           (the goal once in the pane); `--absent brief` is refused, no brief send being unknown;
           with `--shown goal` the start finishes: the goal and the brief once each.

Seam (ticket #1857, recorded before any test): rule `octo-feather-lane start` (docs/adr/0024,
#1813), the same Herdr stand-in, GitHub the real recording TAPE only (taped_world; issue 1457, key
gh1457); the start killed (its process group, SIGKILL, as the director's timeout killed #1813's)
while its supervisor's spawn waits at its memory admission (`octo-feather-scratch agent --pane`,
testkit.held_at_stat at python3, kill): Herdr lists workspace gh1457, two tabs, no agent, and
lanes/gh1457.start.json is kept.

  stopped_spawn  the same start run again continues: the stopped start's panes are gone, Herdr
           lists one gh1457 workspace, one tab, its one agent the supervisor gh1457; one worktree
           at origin's main, one record, nothing kept of the start; the goal, then the brief sent.
  stopped_refused  that workspace holding a live agent (another, working), then Herdr's agent list
           malformed (a name no string), then the start's file as a start kept before it recorded
           its supervisor step begun (#1813's: its ask and main): the same start exits 1 each time
           naming the workspace or the malformed list; the workspace stays as left, its two panes,
           no agent, nothing sent.

Seam (ticket #1159, recorded before any test): `octo-feather-lane start`, as above.

  help_    `start --help` and `start -h`, the kit install behind its origin's main: exit 0, stdout
           the start entry of `octo-feather-lane --help` alone (every step agents/director.md points
           to it for: the parent filed or taken, the worktree and branch, the supervisor, the lane
           record, the goal, the brief, the director log line, the refusals, the rerun, the
           brake: issues 1346, 1348, and the --spec input with its Lane facts lines, the
           prototype's among them: #1465's demo); no gh or herdr call and nothing made. Then
           `--help` and no arguments: exit 64, nothing on stdout, stderr the whole help, its
           header first, its footer last and each command's usage line in it (ticket #1336, the
           split's pin; seam rule `scripts/octo-feather-lane`, recorded before this test).

Seams (ticket #1346, recorded before any test): issue-lifecycle#acceptance-lane-start-clear and
#acceptance-lane-start-unread, `octo-feather-lane start`, the same stand-ins; every scenario's Pi
config (PI_CODING_AGENT_DIR) and state (XDG_STATE_HOME) in its scratch, so none reaches the box's
route or readings, the route there none unless a scenario names one (route) and the start saying
so. The brake's cases ride the scenarios above, adding no gh store entry:

  started  the route testkit/provider.py replaying the real route's recorded answers
           (fixtures/lane-brake/, scripts/lane_brake.py record): before `key=...` the usage line
           (window, the week's bar, share, share of the week elapsed, pace line, room, reset, the
           answer's Date, the route's host, worked by hand in CLEAR); usage-readings.jsonl holds
           that one reading, its time and window's share and reset only, after the busy hour's
           (#1902, below).
  unicode_title  the route at a closed port: `usage: not read (... Connection refused)` and no
           reading this week, then the lane starts; nothing stored.
  files    the route replaying the real recorded 401: `usage: not read (... answered 401)`, then
           filed=906 and the lane; nothing stored.
  rerun    its first run with baseUrl `not-a-url` (no request can be built): `usage: not read
           (... unknown url type ...)`, the supervisor started (code review on c973ad51).
  filed_stopped  its first run with the route replaying the recorded 401 cut short (provider.py
           --truncated: the error body's read fails): `usage: not read (... IncompleteRead ...)`,
           the supervisor started, nothing stored.
  unknown_send  its first run with apiKey a `!command` printing byte 0xff (no UTF-8, so no key
           an HTTP header carries): `usage: not read (... no printable ASCII key)`, the supervisor
           started, nothing stored (final review on 7a5fad8d).
  sub_issue  the route replaying the recording with its 7d utilization NaN (provider.py --header):
           `usage: not read (... 'NaN': no share of the limit ...)`, nothing stored, then refused
           as a sub-issue as before.
  Each of these: the dummy key in no output and no state or Herdr file.

Seams (ticket #1348, recorded before any test): issue-lifecycle#acceptance-lane-start-usage and
#acceptance-lane-start-carried, `octo-feather-lane start`, the same stand-ins and scratch Pi config
and state. They ride `refused` (usage_carried), adding no gh store entry: the brake refuses before
the ticket is read.

  refused  then the box's usage_reserve 0.7 (the scratch kit install's gate-budget.toml, a setting,
           not an edited answer), the route replaying the same real recording, its 19% over the
           16.1% pace line (#1902): exit 1, stderr the week's bar, the share used, the share of
           the week elapsed, the line, how far over it, the reset, the time the line reaches the
           use and usage_reserve's file to change (worked by hand in USAGE); nothing on stdout, no
           ticket read, nothing made, no supervisor; the reading stored as the clear start stores
           it. Then the route at a closed port and OCTO_FEATHER_NOW an hour after the recorded
           Date: exit 1, stderr the clock override, then the last reading, its time, the burn it
           is carried at and the use carried to now (19.4%, over the line 16.2%), why it was not
           read now and the time the line reaches that use (CARRIED); nothing made, no
           supervisor, nothing more stored; the key nowhere.

Seam (ticket #1347, recorded before any test): issue-lifecycle#acceptance-lane-start-room,
`octo-feather-lane start`, the same stand-ins; the limit lane_limit in the scratch kit install's
gate-budget.toml, none there (usage_carried's usage_reserve alone), so 10 (#1863).

  started  nine open lane records there before (lanes(): seven in the top state dir, two in a
           session's, beside an archived one and a stopped start's file, neither open): `room: 9
           of 10 lanes open` printed first, then the usage line, and the lane starts.
  refused  last, ten open lane records (lanes(): eight in the top dir, two in session s2's),
           the route the replaying provider logging each request (full): exit 1 naming the
           count, the limit, gate-budget.toml, each open lane's key and the fix, though the usage
           would refuse too (room first); nothing printed on stdout, no request to the provider,
           nothing more stored, no gh call but the repository's (no ticket read, the stored
           issue still the malformed one), no Herdr call, nothing made.

Seams (ticket #1667, recorded before any test): issue-lifecycle#acceptance-lane-start-room and
#acceptance-lane-start-parked, `octo-feather-lane start`, the same stand-ins. The room counts
working lanes only (the room line `room: <n> of 10 lanes working, <p> parked`); which is parked:
`octo-feather-lane --help`, start. lanes() makes gh10 a resumed lane, its log's supervisor parked
line naming an older pane than its record's, so working; parked() makes parked lanes, each its
record's pane in its log's parked line (a top dir one named for its lane, a session's with no
name), beside a worker's parked line.

  started  besides its nine working lanes, ten parked (the limit's worth): `room: 9 of 10 lanes
           working, 10 parked` printed first, and the lane starts.
  refused  besides its ten working lanes (gh10 the resumed one among them), two parked: the
           refusal names 10 of 10 working and the working lanes' keys only, then `2 parked, not
           counted`; nothing made, as before.

Seam (ticket #1465, recorded before any test): prototyping#acceptance-build-context,
`octo-feather-lane start`, the same Herdr stand-in; GitHub a tape, never the store: the start's
reads (its repository, then open top-level issue 54 by issue-view) as realcase's gh answered
them (testkit/recordings/lane-start-realcase.json, captured by testkit/capture.py). The
target's origin holds every ref of testkit/recordings/prototype-realcase.bundle (realcase main
after spec PR #62, which accepted gh1459-demo at a prototype candidate and removed it, and #61's
gh275-demo, accepted with none), the route at a closed port. The director's checkout holds
gh1459-demo's review spool (<spec>.review/, Spec Chat's, untracked) and the shaper's Pi session
sits in the scratch Pi config, each with a line of its own.

  build_context  `--spec docs/specs/gh1459-demo.spec.html`: the brief's Lane facts header, after
           the main commit, names the spec, its accepted commit from its status file on main
           (50429368a030, the tag accepted) and the prototype: that candidate, the removing commit
           on main (2b3ff66bafec, `Prototype-Removed:` it) and `octo-feather-lane promote
           gh1459-demo`; the spool's and the session's lines in no prompt.
  build_context_none  first `--spec docs/specs/none.spec.html`, on no main: exit 1 naming it,
           nothing made; then `--spec docs/specs/gh275-demo.spec.html`: the header names the spec
           and its accepted commit (8074386d74a2) and `Prototype: none`, no candidate or promote.

Seams (ticket #1456, recorded before any test): issue-lifecycle#acceptance-lane-start-usage-off,
#acceptance-lane-start-usage-off-ended and rule `octo-feather-lane start` (owner ruling
2026-12-04, #1450), the same stand-ins and scratch Pi config and state. refused_off_ended and
started_off start where `refused` stands after its room refusal (after_room: its usage_carried
start and reading, its seven lane records, two of them removed, five open), GitHub the real
recording TAPE only (no gh store entry; started_off starts its issue, 1457), then set the
install's gate-budget.toml usage_reserve 0.7 (the recording's 19% over the 16.1% pace line, USAGE)
and usage_brake_off_until. They were `refused`'s tail, split off so each item keeps to the CPU
budget (issue 1523, quality #acceptance-test-cpu-budget):

  refused  the key set to the owner's date before the room refusal (full): refused on the room
           all the same.
  refused_off_ended  the key 2026-11-28T07:00:00Z, the route at a closed port and
           OCTO_FEATHER_NOW (NOW) after it: refused exactly as with no key (CARRIED), the line
           ending that the key passed (PASSED); nothing stored. The route replaying: the key
           `2026-12-10 03:00 UTC` (no ISO time) refused as with no key (USAGE), the line naming the
           key and that its value is no time (MALFORMED; #acceptance-lane-start-usage-off-no-time);
           the key the recording's Date itself, passed; the key
           0001-01-01T00:00:00+01:00, before year 1 in UTC, refused naming it (RANGE: review B1 on
           f7039a67, the brake had failed open). Each: nothing made, no supervisor.
  started_off  the key the owner's date, 2026-12-10T03:00:00Z, after the recording's Date: the lane
           starts, stdout the room line, the usage line over the line ending `usage brake off until
           2026-12-10T03:00:00Z (gate-budget.toml usage_brake_off_until)` (OFF_LINE), then
           key=gh1457; the reading stored.
  sub_issue  then (usage_off_forms) usage_reserve 0.7 and the recording's reading stored, each
           start of 907 past the brake to its sub-issue refusal: a TOML date-time
           2026-12-10T04:00:00+01:00, said as 2026-12-10T03:00:00Z (OFF_LINE);
           `2026-12-10T03:00:00` (no zone, so UTC) with the route closed and NOW: carried over the
           line, not refused (OFF_CARRIED); the value bare, so no TOML: the file named unreadable
           and the key not read, usage_reserve's default (0.1) putting the carried 19.4% under the
           34.9% line. The key nowhere.

Every room and usage line, and the room and usage refusals, name each setting's source
(#1690): with no box file and no key in the scratch install's gate-budget.toml, `kit default
(#lanes-start; none in <install>/gate-budget.toml)`; the fix to change a setting names the box
file, ${XDG_CONFIG_HOME:-~/.config}/octo-feather/box.toml (the scratch HOME's: testkit clears
XDG_CONFIG_HOME).

Seams (ticket #1690, recorded on it before any test): issue-lifecycle
#acceptance-lane-start-settings-file, -template, -bad and -logged, `octo-feather-lane start`, the
same Herdr stand-in and scratch Pi config and state, GitHub the real recording TAPE only (no gh
store entry; each start of its issue, 1457), the route replaying the recording (CLEAR's reading,
19% used, 30.6% of the week elapsed) unless named, the box file in the scratch config dir:

  settings_file  XDG_CONFIG_HOME set, its box file usage_reserve 0.2 and the owner's edit,
           lane_limit 12: the start prints each change (0.1 -> 0.2, 10 -> 12, logged), then the
           room line `0 of 12` and the usage line's pace line 31.4% (reserve 20%; its mark and the
           time's in one cell, set side by side), each from the box file, and starts.
  settings_logged  the box file (HOME's .config) lane_limit 12, a count no earlier start saw, the
           route at a closed port: the start says the change and starts; the same start
           again (refused as existing, after the brake) says none; the director log holds
           exactly one setting line: lane_limit, value 12, previous 10, the file.
  settings_template  the scratch install's gate-budget.toml the kit's own, box.template.toml
           copied into place unchanged (HOME's .config, XDG_CONFIG_HOME unset): the start goes
           on, its room and usage lines today's committed defaults as worked literals (TEMPLATE_*:
           `0 of 10`, CLEAR's pace line, reserve 10%, off until 2026-12-13T12:00:00Z), each named
           `kit default <install>/gate-budget.toml`; nothing logged. Then the template with every
           setting line uncommented: exactly the same lines, but one lane more and each source the
           box file; nothing logged: the template's keys are the ones the start reads and its
           values gate-budget.toml's.
  settings_bad  a box file whose lane_limit is "ten" (no count), then -1, usage_reserve 1.5,
           usage_reserve 0.9 (with the head start 0.1, no pace line: #1902), usage_brake_off_until
           "Sunday", an unknown setting lane_limt and a file that is no TOML: each exit 1, one
           line naming the file, the setting and the fix (the template's path), nothing on stdout;
           nothing made, no supervisor, no ticket read, the route asked nothing, nothing stored or
           logged.

Seams (ticket #1902, recorded on it before any test): issue-lifecycle
#acceptance-lane-start-busy-hour, -head-start and -usage-off-no-time, `octo-feather-lane start`,
the same stand-ins and scratch Pi config and state; every expected figure worked by hand from the
spec's formula (#lanes-start-pace-formula), each beside its constant. The start is decided on the
pace line, the week shown as one bar:

  started  a stored reading of the same window an hour before the recording's, 10% used (BUSY):
           a last hour's rate that would pass the limit before the reset, the use under the line;
           the lane starts, its usage line the room under the line (CLEAR).
  head_start  the route replaying the recording with its 7d reset 151.2 h after its Date (10% of
           the week elapsed) and 15% used, the spec's reading A: the lane starts, the bar showing
           the time's mark, then the end of the use, then the line's mark (HEAD_START). Then 95%
           used, over 1 less the reserve: refused, the reset the wait (BEYOND).
  refused_off_ended  carries #acceptance-lane-start-usage-off-no-time (MALFORMED), as built.

Seam (ticket #1903, recorded on it before any test): issue-lifecycle
#acceptance-lane-start-settings-head-start, `octo-feather-lane start`, the #1690 seams' stand-ins:

  settings_head_start  a box file usage_head_start 0.2: the start says the change (0.1 -> 0.2,
           logged) and starts, its usage line the line drawn from it (HEAD_SET), the head start
           from the box file. Then head starts 1.0 and "0.2" (no share), 0.95 (with the reserve
           0.1, under 1 no more) and 0.5 beside a reserve 0.5: each refused in one line naming both
           values, each source and the fix, nothing logged. Then 0.2 again: the start (refused as
           existing) says no change; the director log holds one setting line, usage_head_start.
"""

from __future__ import annotations

import contextlib
import json
import re
import shutil
import socket
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple, TypeVar, cast

import tomllib
from testkit import HERE, ROOT, Ran, Scratch, held_at_stat, kit, kit_locked, main, unroute
from testkit.jsonwalk import at, seq

if TYPE_CHECKING:
    from collections.abc import Generator

TITLE = "Lane start as one command"
OUTCOME = "a scratch proof"
BRIEF = "Build the lane start.\nSpec: docs/specs/issue-lifecycle.spec.html\n"
DIRECTOR = {"OCTO_FEATHER_ROLE": "director", "HERDR_PANE_ID": "w0:p1", "HERDR_WORKSPACE_ID": "w0"}
# Real gh 2.102.0's answers to start's two reads (`repo view`, `issue view 1457` on
# 0xTomDaniel/octo-feather, 2026-12-06; testkit/recordings/lane-kit-refresh.json, lane_kit_refresh's
# tape): refused_off_ended's and started_off's GitHub, the fake gh's store being frozen.
TAPE = HERE / "recordings" / "lane-kit-refresh.json"
TAPE_ISSUE = "1457"
TAPE_KEY = f"gh{TAPE_ISSUE}"
# The brake's route (issue 1346): a dummy key that must show nowhere, and the real route's answers
# recorded by scripts/lane_brake.py record (each file's note), replayed by testkit/provider.py.
KEY = "testkit-dummy-anthropic-key-1346"
RECORDED = Path(__file__).resolve().parent / "fixtures" / "lane-brake"
# The realcase demo's git history (prototype_promote.py's docstring): specs gh1459-demo, accepted
# at candidate ACCEPTED (the tag accepted) and removed by REMOVING on main, and gh275-demo, accepted
# at a commit that is no candidate.
BUNDLE = HERE / "recordings" / "prototype-realcase.bundle"
ACCEPTED = "50429368a030ad7ef48fd948591bfe614215562e"
REMOVING = "2b3ff66bafec861066568840e6e6f25291e59b90"
PLAIN = "8074386d74a2750d4136de7022a469358c295a0e"
# The start's gh reads in a clone of realcase (scenarios/lane-start-realcase.json, captured by
# testkit/capture.py): its repository, then open top-level issue 54, whose title and URL these are.
REALCASE_TAPE = HERE / "recordings" / "lane-start-realcase.json"
REALCASE_54 = (
    "Veto: revert or repair PR #52 [gh1337] digest recording: a tier 2 merge, one clarifies call"
    " (#1339) (https://github.com/0xTomDaniel/octo-feather-realcase/issues/54)"
)
SPOOL = "owner note in the spool: trim the name before greeting"
SESSION = "shaper session: the owner and I settled on greet v2"
# The recording's reading as a person reads it: Date Sat, 28 Nov 2026 06:19:36 GMT; 7d utilization
# 0.19, reset 1796266800 (2026-12-03T03:00:00Z). Worked by hand from the spec's formula, at
# #lanes-start-pace-formula, the head start and the reserve a tenth each: the week began
# 2026-11-26T03:00Z, 51.33 h of 168 in, so 30.6% elapsed; the line 0.1 + 0.8 x 0.306 is 34.4%,
# 15.4 points over the 19% used. The bar, 50 cells of 2%: 19% fills 9, the time's mark in cell 15,
# the line's in 17.
LEGEND = "(= used, | time, ^ pace line)"
BAR_CLEAR = "=========......|.^" + "." * 32
WEEK = "reset 2026-12-03T03:00:00Z"
CLEAR = (
    f"usage: 7d [{BAR_CLEAR}] {LEGEND} 19% used, 30.6% of the week elapsed, pace line 34.4%"
    " (head start 10%, reserve 10%, usage_head_start from {source}, usage_reserve from {source}),"
    " 15.4 points of room under it,"
    f" {WEEK}, read at 2026-11-28T06:19:36Z ({{host}})"
)
NOT_READ = "usage: not read ({why}); no reading this week: the brake did not stop this start"
# The same reading against the reserve 0.7: the line 0.1 + 0.2 x 0.306 = 16.1%, the 19% used 2.9
# points over it; the line reaches 19% at (0.19 - 0.1) / 0.2 = 0.45 of the week, 75.6 h after
# 2026-11-26T03:00Z. The bar: the line's mark in cell 8, among the 9 filled.
RESERVE_HIGH = "usage_reserve = 0.7\n"
HEAD_UNSET = "usage_head_start from kit default (#lanes-start; none in {budget})"  # the spec's 0.1
BAR_OVER = "========^......|" + "." * 34
OVER = (
    "the pace line reaches the use at {reach}; no lane started, nothing made: wait until then, or"
    " change usage_reserve in {box}"
)
FIGURES = (
    f"7d [{BAR_OVER}] {LEGEND} 19% used, 30.6% of the week elapsed, pace line 16.1% (head start"
    f" 10%, reserve 70%, {HEAD_UNSET}, usage_reserve from kit default {{budget}}), 2.9 points over"
    f" it, {WEEK},"
    " read at 2026-11-28T06:19:36Z ({host})"
)
USAGE = "refused (usage): " + FIGURES + "; " + OVER.replace("{reach}", "2026-11-29T06:36:00Z")
# Carried from that stored reading to NOW, an hour on, at its burn: 19% over 51.33 h, 0.37%/h, so
# 19.4% at 52.33 h of 168, 31.1% elapsed; the line 0.1 + 0.2 x 0.311 = 16.2%, 3.1 points under the
# use; it reaches 19.37% at 0.4685 of the week, 78.71 h after the week began.
NOW = "2026-11-28T07:19:36Z"
THEN = (
    "last reading 7d 19% at 2026-11-28T06:19:36Z, carried to now at its burn 0.37%/h (week average"
    " 0.37%/h, last 6h none)"
)
CARRIED_FIGURES = (
    f"{THEN}: 7d [{BAR_OVER}] {LEGEND} 19.4% used, 31.1% of the week elapsed, pace line 16.2%"
    f" (head start 10%, reserve 70%, {HEAD_UNSET}, usage_reserve from kit default {{budget}}), 3.1"
    " points over it,"
    f" {WEEK}"
)
CARRIED = (
    f"clock overridden: OCTO_FEATHER_NOW={NOW}; refused (usage, carried): usage not read now"
    " ({why}); " + CARRIED_FIGURES + "; " + OVER.replace("{reach}", "2026-11-29T09:42:34Z")
)


# The owner's dated switch (issue 1456): usage_brake_off_until in the install's gate-budget.toml.
OFF_LINE = (
    "usage: " + FIGURES + "; usage brake off until 2026-12-10T03:00:00Z (usage_brake_off_until from"
    " kit default {budget})"
)
PASSED = (
    "; usage brake off until 2026-11-28T07:00:00Z passed (usage_brake_off_until from kit default"
    " {budget}): the brake applies"
)
RANGE = (
    "; usage_brake_off_until '0001-01-01T00:00:00+01:00' in {budget} is no time in UTC's range:"
    " the brake applies"
)
OFF_CARRIED = (
    f"clock overridden: OCTO_FEATHER_NOW={NOW}; usage: not read ({{why}}); "
    + CARRIED_FIGURES
    + ": the brake did not stop this start; usage brake off until 2026-12-10T03:00:00Z"
    " (usage_brake_off_until from kit default {budget})"
)
MALFORMED = (
    "; usage_brake_off_until '2026-12-10 03:00 UTC' in {budget} is no ISO 8601 time"
    " (as 2026-12-10T03:00:00Z): the brake applies"
)


def show(line: str) -> None:
    """One observation on stdout, for the qc demo's output."""
    sys.stdout.write(line + "\n")


def world(s: Scratch) -> tuple[Path, Path, str]:
    """S's Herdr and state (herdr_world), GitHub (repo o/r, open issue 905) and the target: origin
    with main moved past the director's clone. The Herdr world dir, the checkout and origin's
    main."""
    d, checkout, main_ = herdr_world(s)
    s.gh.store("repo.json", {"nameWithOwner": "o/r"})
    none: list[object] = []
    issue: dict[str, object] = {"number": 905, "title": TITLE, "body": "b", "state": "OPEN"}
    issue |= {"url": "https://github.com/o/r/issues/905", "parent": None}
    issue |= {"blockedBy": {"nodes": none}, "subIssues": {"totalCount": 0, "nodes": none}}
    s.gh.store("issue/905.json", issue)
    return d, checkout, main_


def herdr_world(s: Scratch) -> tuple[Path, Path, str]:
    """S's Herdr (director w0:p1, idle), its state dir with director.toml, a scratch kit install
    at its origin's main (OCTO_FEATHER_KIT_INSTALL) and the target: origin with main moved past
    the director's clone; no GitHub. The Herdr world dir, the checkout and origin's main."""
    d = s.root / "herdr"
    d.mkdir()
    director = {"name": "director", "pane_id": "w0:p1", "workspace_id": "w0", "tab_id": "w0:t1"}
    (d / "agents.json").write_text(json.dumps({"w0:p1": director | {"agent_status": "idle"}}))
    unroute(s)
    s.env["FAKE_HERDR"] = str(d)
    s.env["PI_CODING_AGENT_DIR"] = str(s.root / "pi-agent")  # never the box's route
    s.env["XDG_STATE_HOME"] = str(s.home / ".local" / "state")  # never the box's readings
    state = s.home / ".local" / "state" / "octo-feather"
    state.mkdir(parents=True)
    (state / "director.toml").write_text('pane = "w0:p1"\n')
    s.identity()
    kit_origin, kit_install = s.root / "kit-origin.git", s.root / "kit-install"
    s.run(["git", "init", "-q", "--bare", "-b", "main", str(kit_origin)])
    s.run(["git", "clone", "-q", str(kit_origin), str(kit_install)])
    kit_locked(s, kit_install)
    s.git(kit_install, "commit", "-q", "-m", "kit")
    s.git(kit_install, "push", "-q", "origin", "main")
    s.env["OCTO_FEATHER_KIT_INSTALL"] = str(kit_install)
    origin, seed = s.root / "origin.git", s.root / "seed"
    s.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)])
    s.run(["git", "clone", "-q", str(origin), str(seed)])
    s.git(seed, "commit", "-q", "--allow-empty", "-m", "first")
    s.git(seed, "push", "-q", "origin", "main")
    checkout = s.root / "src" / "target"
    s.run(["git", "clone", "-q", str(origin), str(checkout)])
    s.git(seed, "commit", "-q", "--allow-empty", "-m", "main moved")
    s.git(seed, "push", "-q", "origin", "main")
    return d, checkout, s.git(seed, "rev-parse", "HEAD")


def route(s: Scratch, base: str, key: str = KEY) -> None:
    """S's Pi config: providers.anthropic at BASE with KEY (the dummy one by default)."""
    agent = Path(s.env["PI_CODING_AGENT_DIR"])
    agent.mkdir(parents=True, exist_ok=True)
    anthropic = {"baseUrl": base, "apiKey": key}
    (agent / "models.json").write_text(json.dumps({"providers": {"anthropic": anthropic}}))


@contextlib.contextmanager
def replaying(s: Scratch, recorded: Path, *flags: str) -> Generator[str]:
    """The route at testkit/provider.py replaying RECORDED with FLAGS (its header; route); its host
    while it serves."""
    p = subprocess.Popen(
        [sys.executable, str(HERE / "provider.py"), "--replay", str(recorded), *flags],
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert p.stdout is not None
        host = f"127.0.0.1:{p.stdout.readline().strip()}"
        route(s, f"http://{host}")
        yield host
    finally:
        p.kill()
        p.wait()


def closed(s: Scratch) -> str:
    """The route at a port no one listens on (bound, then closed); its host."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        host = f"127.0.0.1:{sock.getsockname()[1]}"
    route(s, f"http://{host}")
    return host


def supervised(d: Path, key: str) -> str:
    """The pane of the supervisor KEY the start started (testkit Herdr's agents), else fail."""
    agents = json.loads((d / "agents.json").read_text())
    panes = [p for p, g in agents.items() if g["name"] == key]
    assert len(panes) == 1, agents
    return panes[0]


def readings(s: Scratch) -> Path:
    return s.home / ".local" / "state" / "octo-feather" / "usage-readings.jsonl"


def keyless(s: Scratch, *outs: str) -> None:
    """The dummy KEY in none of OUTS, the readings, the state dir's files or the Herdr world's."""
    # paths, not files: check-fake-gh attributes by name, and files is a store-using scenario
    paths = [p for d in (s.home / ".local" / "state", s.root / "herdr") for p in d.rglob("*")]
    for text in [*outs, *(p.read_text() for p in paths if p.is_file())]:
        assert KEY not in text, text
    show(f"the key in no output and none of {len(paths)} state and Herdr files")


def kit_budget(s: Scratch) -> Path:
    """The scratch kit install's gate-budget.toml, the kit's default settings."""
    return s.root / "kit-install" / "gate-budget.toml"


def box(s: Scratch) -> Path:
    """The box's settings file: under XDG_CONFIG_HOME when a scenario sets it, else the scratch
    HOME's .config (testkit clears XDG_CONFIG_HOME)."""
    base = Path(s.env["XDG_CONFIG_HOME"]) if "XDG_CONFIG_HOME" in s.env else s.home / ".config"
    return base / "octo-feather" / "box.toml"


def unset(s: Scratch, why: str = "none in {budget}") -> str:
    """A setting's source with no box file and no usable kit default: the spec's, WHY said."""
    return f"kit default (#lanes-start; {why.format(budget=kit_budget(s))})"


def room_line(s: Scratch, n: int, parked: int = 0, source: str = "") -> str:
    """The room line, N of 10 working, PARKED parked, the limit from SOURCE (unset by default)."""
    return f"room: {n} of 10 lanes working, {parked} parked (lane_limit from {source or unset(s)})"


def lanes(s: Scratch, n: int) -> list[str]:
    """N open lane records in S's state (all but two in the top dir's lanes/, two in session s2's),
    beside an archived record and a stopped start's file, neither open; each open lane as the
    refusal names it."""
    state = s.home / ".local" / "state" / "octo-feather"
    top, session = state / "lanes", state / "sessions" / "s2" / "lanes"
    for d in (top / "archive", session):
        d.mkdir(parents=True, exist_ok=True)
    (top / "archive" / "gh1.toml").write_text('supervisor = "w9:p1"\n')
    (top / "gh2.start.json").write_text("{}")
    keys = [f"gh{10 + i}" for i in range(n - 2)]
    for k in keys:
        (top / f"{k}.toml").write_text('supervisor = "w9:p2"\n')
    # gh10 resumed: parked at w9:p1, its record repointed since (octo-feather-start --resume)
    old = {"at": "2026-12-01T00:00:00Z", "kind": "parked", "pane": "w9:p1", "name": "gh10"}
    (top / "gh10.handoffs.jsonl").write_text(json.dumps(old | {"role": "supervisor"}) + "\n")
    for k in ("gh50", "gh51"):
        (session / f"{k}.toml").write_text('supervisor = "w9:p3"\n')
    return [*keys, "gh50 (session s2)", "gh51 (session s2)"]


def parked(s: Scratch, n: int) -> None:
    """N parked lanes in S's state (all but one in the top dir's lanes/, the last in session s2's),
    each its supervisor's latest parked line naming its record's pane (the module's docstring, the
    #1667 seams)."""
    state = s.home / ".local" / "state" / "octo-feather"
    for i in range(n):
        top, k, pane = i < n - 1, f"gh{60 + i}", f"w8:p{i}"
        d = state / "lanes" if top else state / "sessions" / "s2" / "lanes"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{k}.toml").write_text(f'supervisor = "{pane}"\n')
        line = {"at": "2026-12-09T00:00:00Z", "kind": "parked", "pane": pane, "role": "supervisor"}
        worker = {"at": "2026-12-09T01:00:00Z", "kind": "parked", "pane": "w8:p99"}
        worker |= {"name": "implementer-1", "role": "implementer"}
        lines = [line | {"name": k} if top else line, worker]
        (d / f"{k}.handoffs.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines))


# Readings a start stores when its director reflection is due (comms #reflection-director): the
# brake's own, and the factory report's the reflection reads, the brake taking and keeping a fresh
# reading for the report (comms #report-usage), the same replayed answer, so the same line twice.
TWICE = 2


# A busy hour (issue-lifecycle #acceptance-lane-start-busy-hour): a stored reading of the same
# window an hour before the recording's, 10% used, so the last hour burned 9 points, a rate that
# passes the whole limit within 10 h of the 116.67 h to the reset; the use, 19%, still under the
# line, 34.4% (CLEAR).
BUSY = {
    "at": "2026-11-28T05:19:36Z",
    "windows": {"7d": {"used": 0.1, "reset": "2026-12-03T03:00:00Z"}},
}


def clear(s: Scratch, r: Ran, host: str) -> str:
    """R, a start on the replayed recording at HOST after the busy hour (BUSY stored), nine lanes
    working and ten parked, printed the room line, then the usage line (CLEAR), and stored that
    reading after BUSY twice (TWICE), the key nowhere; its other line."""
    room, usage, out = r.out.split("\n")
    assert room == room_line(s, 9, 10), room
    show(f"printed first: {room}")
    assert usage == CLEAR.format(host=host, source=unset(s)), usage
    show(f"then: {usage}")
    stored = [json.loads(x) for x in readings(s).read_text().splitlines()]
    window = {"used": 0.19, "reset": "2026-12-03T03:00:00Z"}
    read = {"at": "2026-11-28T06:19:36Z", "windows": {"7d": window}}
    assert stored == [BUSY, *[read] * TWICE], stored
    show(f"usage-readings.jsonl: {stored}")
    keyless(s, r.out, r.err)
    return out


def started(s: Scratch) -> None:  # noqa: PLR0915 (one start, each observation shown in order)
    d, checkout, main_ = world(s)
    lanes(s, 9)
    parked(s, 10)
    brief = s.root / "brief.md"
    brief.write_text(BRIEF)
    cmd = [kit("octo-feather-lane"), "start", "905", "--goal", TITLE, "--outcome", OUTCOME]
    readings(s).write_text(json.dumps(BUSY) + "\n")
    show(f"stored before, the busy hour: {BUSY}")
    director_before = workspace_view(s, "w0")
    with replaying(s, RECORDED) as host:
        r = s.run([*cmd, "--brief-file", str(brief)], cwd=checkout, env=DIRECTOR)
    out = clear(s, r, host)
    m = re.fullmatch(r"key=gh905 pane=(\S+) issue=905", out)
    assert m, out
    pane = m.group(1)
    show(f"printed: {out}")

    agents = json.loads((d / "agents.json").read_text())
    sup = agents[pane]
    wt = checkout.with_name("target-gh905")
    got_agent = json.loads(s.run(["herdr", "agent", "get", "gh905"]).out)["result"]["agent"]
    assert (got_agent["pane_id"], got_agent["cwd"]) == (pane, str(wt)), got_agent
    show(f"herdr agent get gh905: pane {pane}, cwd {got_agent['cwd']}")
    calls = (d / "log").read_text().splitlines()
    assert [c for c in calls if c.startswith("workspace create ")] == [
        c for c in calls if c.startswith("workspace create --label gh905 ")
    ], calls
    assert len([c for c in calls if c.startswith("workspace create ")]) == 1, calls
    assert (sup["name"], sup["label"]) == ("gh905", "supervisor"), sup
    assert sup["env"]["OCTO_FEATHER_ROLE"] == "supervisor", sup
    assert [p for p, g in agents.items() if g["workspace_id"] == sup["workspace_id"]] == [pane]
    lane_ws = workspace_view(s, sup["workspace_id"])[0]
    assert [(w.label, w.tab_count) for w in lane_ws] == [("gh905", 1)], lane_ws
    show(
        f"workspace gh905 ({sup['workspace_id']}) holds supervisor gh905 at {pane}, tab supervisor"
    )
    director_after = workspace_view(s, "w0")
    assert director_after == director_before, (director_before, director_after)
    show(f"director's workspace w0 unchanged: {director_after}")

    assert s.git(wt, "rev-parse", "--abbrev-ref", "HEAD") == "gh905"
    assert s.git(wt, "rev-parse", "HEAD") == main_, "the branch is not at origin's main"
    show(f"worktree {wt.name} on branch gh905 at origin's main {main_[:12]}")

    state = s.home / ".local" / "state" / "octo-feather"
    rec = tomllib.loads((state / "lanes" / "gh905.toml").read_text())
    at = rec.pop("started_at")
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", at), at
    want = {"supervisor": pane, "repository": "o/r", "issue": "gh905", "goal": TITLE}
    assert rec == want | {"waiting_on": ""}, rec
    show(f"lanes/gh905.toml: {rec | {'started_at': at}}")

    goal = (
        f"/goal {OUTCOME} for gh905, delivered through implement-spec; done when an owner gate"
        " is pending (review link or merge ask sent) or PR merged and lane torn down"
    )
    head = (
        "Lane facts (octo-feather-lane start):\nLane key: gh905\n"
        f"Parent issue: 905 {TITLE} (https://github.com/o/r/issues/905)\n"
        f"Director pane: w0:p1\nWorktree: {wt}\nBranch: gh905\nMain commit: {main_}\n\n"
    )
    got = (d / "prompts").read_text()
    assert got == f"{pane}\t{goal}\n{pane}\t{head}{BRIEF}\n", got
    show(f"{pane} received the goal, then the brief: {got!r}")

    log = [json.loads(x) for x in (state / "director.handoffs.jsonl").read_text().splitlines()]
    prods = [x for x in log if x["kind"] == "prod"]
    assert [x for x in log if x not in prods] == [x for x in log if x["kind"] == "spawn"], log
    assert [(x["name"], x["pane"]) for x in log if x["kind"] == "spawn"] == [("gh905", pane)]
    assert len(prods) == 1, prods
    assert prods[0]["issue"] == "gh905", prods
    assert set(prods[0]) == {"at", "kind", "issue", "note"}, prods
    assert pane in prods[0]["note"], prods
    show(f"director log: one prod line {prods[0]}")


class Space(NamedTuple):
    """One `herdr workspace list` entry."""

    workspace_id: str
    label: str
    tab_count: int


class Pane(NamedTuple):
    """One `herdr pane list` pane: PaneInfo's required fields."""

    pane_id: str
    tab_id: str
    workspace_id: str
    agent_status: str
    terminal_id: str
    focused: bool
    revision: int


X = TypeVar("X", str, int, bool)


def typed(v: object, t: type[X], where: str) -> X:
    """V, a JSON value of type T exactly (a bool is no int); else fails naming WHERE."""
    assert type(v) is t, f"{where}: not a JSON {t.__name__}: {v!r}"
    return cast("X", v)


def workspace_view(s: Scratch, w: str) -> tuple[list[Space], list[Pane]]:
    """Herdr's view of workspace W, through `herdr`, each answer walked and typed
    (testkit.jsonwalk): its `workspace list` entry and its panes."""
    where = "herdr workspace list"
    out = json.loads(s.run(["herdr", "workspace", "list"]).out)
    spaces = [
        Space(
            typed(at(x, "workspace_id", where=where), str, where),
            typed(at(x, "label", where=where), str, where),
            typed(at(x, "tab_count", where=where), int, where),
        )
        for x in seq(at(out, "result", "workspaces", where=where))
    ]
    where = f"herdr pane list --workspace {w}"
    out = json.loads(s.run(["herdr", "pane", "list", "--workspace", w]).out)
    panes = [
        Pane(
            typed(at(x, "pane_id", where=where), str, where),
            typed(at(x, "tab_id", where=where), str, where),
            typed(at(x, "workspace_id", where=where), str, where),
            typed(at(x, "agent_status", where=where), str, where),
            typed(at(x, "terminal_id", where=where), str, where),
            typed(at(x, "focused", where=where), bool, where),
            typed(at(x, "revision", where=where), int, where),
        )
        for x in seq(at(out, "result", "panes", where=where))
    ]
    assert all(p.workspace_id == w for p in panes), panes
    return [x for x in spaces if x.workspace_id == w], panes


def unicode_title(s: Scratch) -> None:
    _, checkout, _ = world(s)
    brief = s.root / "brief.md"
    brief.write_text(BRIEF)
    title = 'Ship \U0001f680 "quoted" back\\slash'
    cmd = [kit("octo-feather-lane"), "start", f"--goal={title}", f"--brief-file={brief}"]
    host = closed(s)
    r = s.run([*cmd, "--outcome", OUTCOME, "905"], cwd=checkout, env=DIRECTOR)
    why = f"GET {host}/v1/models: [Errno 111] Connection refused"
    assert r.out.split("\n")[:2] == [room_line(s, 0), NOT_READ.format(why=why)], r.out
    assert re.fullmatch(r"key=gh905 pane=\S+ issue=905", r.out.split("\n")[2]), r.out
    assert not readings(s).exists()
    show(f"route at a closed port: printed {r.out!r}, nothing stored")
    keyless(s, r.out, r.err)
    state = s.home / ".local" / "state" / "octo-feather"
    rec = tomllib.loads((state / "lanes" / "gh905.toml").read_text(encoding="utf-8"))
    assert rec["goal"] == title, rec
    show(f"lanes/gh905.toml goal reads back {rec['goal']!r}")


def nothing_made(s: Scratch, d: Path, checkout: Path, key: str = "gh905") -> None:
    """No worktree, branch, workspace, record or prompt for KEY."""
    assert not checkout.with_name(f"target-{key}").exists()
    assert s.git(checkout, "branch", "--list", key) == ""
    calls = (d / "log").read_text().splitlines() if (d / "log").exists() else []
    assert not [c for c in calls if c.startswith(("workspace create", "tab create"))], calls
    assert not (d / "prompts").exists()
    assert not (s.home / ".local" / "state" / "octo-feather" / "lanes" / f"{key}.toml").exists()


def refused(s: Scratch) -> None:
    d, checkout, _ = world(s)
    brief = s.root / "brief.md"
    brief.write_text(BRIEF)
    cmd = [kit("octo-feather-lane"), "start", "905", "--goal", TITLE, "--outcome", OUTCOME]
    err = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1).err
    assert "the following arguments are required: --brief-file" in err, err
    nothing_made(s, d, checkout)
    show(f"no --brief-file: exit 1, {err}")

    cmd += ["--brief-file", str(brief)]
    s.gh.store("repo.json", {"nameWithOwner": None, "unexpected": True})
    err = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1).err
    assert "gh repo view printed" in err, err
    assert "want exactly nameWithOwner" in err, err
    nothing_made(s, d, checkout)
    show(f"gh repo view malformed: exit 1, {err}")

    s.gh.store("repo.json", {"nameWithOwner": "o/r"})
    issue = json.loads((s.gh.dir / "issue" / "905.json").read_text()) | {"title": 7}
    s.gh.store("issue/905.json", issue)
    err = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1).err
    assert "issue-view 905 printed title is no string" in err, err
    nothing_made(s, d, checkout)
    show(f"issue-view malformed: exit 1, {err}")
    usage_carried(s, d, checkout)
    budget = s.root / "kit-install" / "gate-budget.toml"
    budget.write_text(RESERVE_HIGH + 'usage_brake_off_until = "2026-12-10T03:00:00Z"\n')
    full(s, d, checkout, cmd)  # the room refusal, whatever the key says


def after_room(s: Scratch, issue: str = "905", reads: int = 0) -> tuple[Path, Path, list[str]]:
    """S's world as `refused` leaves it after its room refusal (the module's docstring, the #1456
    seams): the start of ISSUE (CMD) refused on the brake (usage_carried: usage_reserve 0.7, the
    recording's reading stored), seven open lane records (lanes), two of them removed, five open.
    GitHub is a real recording only (TAPE, its answers to start's two reads), never the store:
    each start's `repo view` answered, READS ticket reads. The Herdr world dir, the checkout and
    CMD."""
    d, checkout, _ = herdr_world(s)
    taped = {str(r["request"]).split(" ")[0]: r for r in json.loads(TAPE.read_text())}
    s.gh.store("tape.json", [taped["repo"]] * 8 + [taped["issue"]] * reads)
    brief = s.root / "brief.md"
    brief.write_text(BRIEF)
    cmd = [kit("octo-feather-lane"), "start", issue, "--goal", TITLE, "--outcome", OUTCOME]
    cmd += ["--brief-file", str(brief)]
    usage_carried(s, d, checkout)
    lanes(s, 7)
    state = s.home / ".local" / "state" / "octo-feather"
    for k in ("gh10", "gh11"):
        (state / "lanes" / f"{k}.toml").unlink()
    return d, checkout, cmd


def refused_off_ended(s: Scratch) -> None:
    usage_off_ended(s, *after_room(s))


def started_off(s: Scratch) -> None:
    usage_off(s, *after_room(s, TAPE_ISSUE, reads=1))


NEW = "Scratch lane"
BODY = "The scratch lane's parent.\nIt has two lines.\n"


def new_start(s: Scratch) -> tuple[list[str], Path]:
    """The --new start's command (title NEW, body file BODY) and the body file."""
    brief, body = s.root / "brief.md", s.root / "body.md"
    brief.write_text(BRIEF)
    body.write_text(BODY)
    cmd = [kit("octo-feather-lane"), "start", "--new", NEW, "--body-file", str(body)]
    return [*cmd, "--goal", NEW, "--outcome", OUTCOME, "--brief-file", str(brief)], body


def creates(s: Scratch) -> list[str]:
    """The gh log's issue create calls."""
    return [c for c in s.gh.log() if c.startswith("issue create")]


def files(s: Scratch) -> None:
    _, checkout, _ = world(s)
    cmd, body = new_start(s)
    with replaying(s, RECORDED / "unauthorized") as host:
        r = s.run(cmd, cwd=checkout, env=DIRECTOR)
    out = r.out.splitlines()
    assert out[:2] == [room_line(s, 0), NOT_READ.format(why=f"GET {host}/v1/models answered 401")]
    assert out[2] == "filed=906", out
    assert re.fullmatch(r"key=gh906 pane=\S+ issue=906", out[3]), out
    assert len(out) == 4, out
    assert not readings(s).exists()
    show(f"printed: {out}")
    keyless(s, r.out, r.err)
    assert creates(s) == [f"issue create --title {NEW} --body-file {body}"], s.gh.log()
    show(f"gh log: {creates(s)}")
    view = json.loads(
        s.run(
            [str(ROOT / ".agents" / "skills" / "github-issues" / "scripts" / "issue-view"), "906"]
        ).out
    )
    assert (view["title"], view["body"], view["parent"]) == (NEW, BODY, None), view
    show(f"issue-view 906: title {view['title']!r}, body {view['body']!r}, parent None")
    state = s.home / ".local" / "state" / "octo-feather"
    rec = tomllib.loads((state / "lanes" / "gh906.toml").read_text())
    assert (rec["issue"], rec["goal"]) == ("gh906", NEW), rec
    wt = checkout.with_name("target-gh906")
    assert s.git(wt, "rev-parse", "--abbrev-ref", "HEAD") == "gh906"
    show(f"lane started under gh906: record {rec}, worktree {wt.name} on gh906")


def filed_stopped(s: Scratch) -> None:
    d, checkout, _ = world(s)
    cmd, _ = new_start(s)
    (d / "prompt-down").write_text("")
    with replaying(s, RECORDED / "unauthorized", "--truncated") as host:
        r = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1)
    why = f"GET {host}/v1/models: IncompleteRead(27 bytes read, 100 more expected)"
    assert r.out.split("\n") == [room_line(s, 0), NOT_READ.format(why=why), "filed=906"], r.out
    assert "step goal (made so far: " in r.err, r.err
    show(f"the 401's body cut short: printed {r.out!r}, supervisor {supervised(d, 'gh906')}")
    assert not readings(s).exists()
    keyless(s, r.out, r.err)
    show(f"stopped after filing: exit 1, printed {r.out!r}, {r.err}")
    rerun = [kit("octo-feather-lane"), "start", "906", *cmd[cmd.index("--goal") :]]
    out = s.run(rerun, cwd=checkout, env=DIRECTOR).out
    assert re.fullmatch(r"key=gh906 pane=\S+ issue=906", out), out
    assert len(creates(s)) == 1, s.gh.log()
    show(f"rerun naming 906: {out}; one issue filed")


def sub_issue(s: Scratch) -> None:
    d, checkout, _ = world(s)
    brief = s.root / "brief.md"
    brief.write_text(BRIEF)
    none: list[object] = []
    issue: dict[str, object] = {"number": 907, "title": "A child", "body": "b", "state": "OPEN"}
    issue |= {"url": "https://github.com/o/r/issues/907", "parent": {"number": 905}}
    issue |= {"blockedBy": {"nodes": none}, "subIssues": {"totalCount": 0, "nodes": none}}
    s.gh.store("issue/907.json", issue)
    cmd = [kit("octo-feather-lane"), "start", "907", "--goal", "A child", "--outcome", OUTCOME]
    nan = "anthropic-ratelimit-unified-7d-utilization"
    with replaying(s, RECORDED, "--header", f"{nan}=NaN") as host:
        r = s.run([*cmd, "--brief-file", str(brief)], cwd=checkout, env=DIRECTOR, want=1)
    assert "ticket 907 is a sub-issue of 905" in r.err, r.err
    room, usage = r.out.split("\n")
    assert room == room_line(s, 0), r.out
    why = f"{host} sent {nan} 'NaN': no share of the limit (0 to 2.0)"
    assert usage == NOT_READ.format(why=why), r.out
    assert not readings(s).exists()
    show(f"utilization NaN: printed {usage!r}, nothing stored")
    keyless(s, r.out, r.err)
    nothing_made(s, d, checkout, "gh907")
    assert not creates(s), s.gh.log()
    show(f"sub-issue 907: exit 1, {r.err}")
    usage_off_forms(s, checkout, [*cmd, "--brief-file", str(brief)])


def full(s: Scratch, d: Path, checkout: Path, cmd: list[str]) -> None:
    """CMD, a start of 905 in CHECKOUT (Herdr world D), refused at ten working lanes and two
    parked besides (the module's docstring, refused)."""
    keys = lanes(s, 10)
    parked(s, 2)
    asked, calls, before = s.root / "provider.log", len(s.gh.log()), readings(s).read_text()
    with replaying(s, RECORDED, "--log", str(asked)):
        r = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1)
    want = (
        f"refused (room): 10 of 10 lanes working (lane_limit 10 from {unset(s)}):"
        f" {', '.join(keys)}; 2 parked, not counted; nothing made: archive a lane"
        " (octo-feather-lane archive NAME) or"
        f" raise lane_limit in {box(s)}, then rerun"
    )
    assert want in r.err, r.err
    assert "\n" not in r.err.strip(), r.err
    assert r.out == "", r.out
    show(f"ten lanes working, two parked: exit 1, {r.err.strip()}")
    assert not asked.exists(), asked.read_text()
    assert readings(s).read_text() == before
    show("the provider received no request; nothing more stored")
    assert s.gh.log()[calls:] == ["repo view --json nameWithOwner"], s.gh.log()  # no ticket read
    nothing_made(s, d, checkout)
    assert not (d / "log").exists(), (d / "log").read_text()
    show("no ticket read or filed, no herdr call; no worktree, branch, workspace, record or prompt")


def no_supervisor(d: Path) -> None:
    """No workspace, tab or agent started, no prompt sent."""
    calls = (d / "log").read_text().splitlines() if (d / "log").exists() else []
    made = ("workspace create", "tab create", "agent start")
    assert not [c for c in calls if c.startswith(made)], calls
    assert not (d / "prompts").exists()


def exists(s: Scratch) -> None:
    d, checkout, main_ = world(s)
    brief = s.root / "brief.md"
    brief.write_text(BRIEF)
    cmd = [kit("octo-feather-lane"), "start", "905", "--goal", TITLE, "--outcome", OUTCOME]
    cmd += ["--brief-file", str(brief)]
    lanes = s.home / ".local" / "state" / "octo-feather" / "lanes"
    wt = checkout.with_name("target-gh905")

    lanes.mkdir()
    record = lanes / "gh905.toml"
    record.write_text('supervisor = "w7:p7"\nissue = "gh905"\n')
    err = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1).err
    assert f"lane gh905 exists: lane record {record};" in err, err
    assert record.read_text() == 'supervisor = "w7:p7"\nissue = "gh905"\n'
    assert not wt.exists()
    assert s.git(checkout, "branch", "--list", "gh905") == ""
    no_supervisor(d)
    show(f"record there: exit 1, {err}")
    record.unlink()

    s.git(checkout, "worktree", "add", "-q", "-b", "gh905", str(wt))
    head = s.git(wt, "rev-parse", "HEAD")
    err = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1).err
    assert f"lane gh905 exists: worktree {wt}, branch gh905;" in err, err
    assert s.git(wt, "rev-parse", "--abbrev-ref", "HEAD") == "gh905"
    assert s.git(wt, "rev-parse", "HEAD") == head != main_
    assert not record.exists()
    no_supervisor(d)
    show(f"worktree there: exit 1, {err}")
    s.git(checkout, "worktree", "remove", str(wt))

    err = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1).err
    assert "lane gh905 exists: branch gh905;" in err, err
    assert s.git(checkout, "rev-parse", "gh905") == head
    assert not wt.exists()
    no_supervisor(d)
    show(f"branch there: exit 1, {err}")
    s.git(checkout, "branch", "-q", "-D", "gh905")

    agents = json.loads((d / "agents.json").read_text())
    other = {"name": "gh905", "pane_id": "w5:p9", "workspace_id": "w5", "tab_id": "w5:t9"}
    agents["w5:p9"] = other | {"agent_status": "working"}
    (d / "agents.json").write_text(json.dumps(agents))
    (d / "workspaces.json").write_text(json.dumps({"w5": "gh905"}))
    err = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1).err
    assert "lane gh905 exists: Herdr workspace gh905 (w5);" in err, err
    assert json.loads((d / "agents.json").read_text()) == agents
    assert not wt.exists()
    assert s.git(checkout, "branch", "--list", "gh905") == ""
    assert not record.exists()
    no_supervisor(d)
    show(f"workspace there: exit 1, {err}")


def rerun(s: Scratch) -> None:
    d, checkout, main_ = world(s)
    brief = s.root / "brief.md"
    brief.write_text(BRIEF)
    cmd = [kit("octo-feather-lane"), "start", "905", "--goal", TITLE, "--outcome", OUTCOME]
    cmd += ["--brief-file", str(brief)]
    state = s.home / ".local" / "state" / "octo-feather"
    wt = checkout.with_name("target-gh905")

    (d / "prompt-down").write_text("")
    route(s, "not-a-url")
    r = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1)
    why = "GET not-a-url/v1/models: unknown url type: 'not-a-url/v1/models'"
    assert r.out == f"{room_line(s, 0)}\n{NOT_READ.format(why=why)}", r.out
    show(f"baseUrl not-a-url: printed {r.out!r}, supervisor {supervised(d, 'gh905')}")
    keyless(s, r.out, r.err)
    err = r.err
    assert "step goal (made so far: " in err, err
    assert " exit 75 (" in err, err
    assert "not delivered; rerun once the cause is fixed" in err, err
    assert not (d / "prompts").exists()
    show(f"first run: exit 1, {err}")

    out = s.run(cmd, cwd=checkout, env=DIRECTOR).out
    m = re.fullmatch(r"key=gh905 pane=(\S+) issue=905", out)
    assert m, out
    pane = m.group(1)
    show(f"second run: {out}")

    trees = s.git(checkout, "worktree", "list", "--porcelain").splitlines()
    assert [x for x in trees if x.startswith("worktree ")] == [
        f"worktree {checkout}",
        f"worktree {wt}",
    ], trees
    assert s.git(wt, "rev-parse", "HEAD") == main_
    agents = json.loads((d / "agents.json").read_text())
    assert [p for p, g in agents.items() if g["name"] == "gh905"] == [pane], agents
    calls = (d / "log").read_text().splitlines()
    assert len([c for c in calls if c.startswith("workspace create ")]) == 1, calls
    assert len([c for c in calls if c.startswith("agent start ")]) == 1, calls
    lanes = state / "lanes"
    assert sorted(p.name for p in lanes.iterdir()) == ["gh905.toml"], list(lanes.iterdir())
    rec = tomllib.loads((lanes / "gh905.toml").read_text())
    assert (rec["supervisor"], rec["goal"]) == (pane, TITLE), rec
    show(f"one worktree {wt.name}, one supervisor gh905 at {pane}, one record {rec}")

    goal = (
        f"/goal {OUTCOME} for gh905, delivered through implement-spec; done when an owner gate"
        " is pending (review link or merge ask sent) or PR merged and lane torn down"
    )
    head = (
        "Lane facts (octo-feather-lane start):\nLane key: gh905\n"
        f"Parent issue: 905 {TITLE} (https://github.com/o/r/issues/905)\n"
        f"Director pane: w0:p1\nWorktree: {wt}\nBranch: gh905\nMain commit: {main_}\n\n"
    )
    got = (d / "prompts").read_text()
    assert got == f"{pane}\t{goal}\n{pane}\t{head}{BRIEF}\n", got
    show(f"{pane} received the goal, then the brief, once each")
    log = [json.loads(x) for x in (state / "director.handoffs.jsonl").read_text().splitlines()]
    assert [(x["kind"], x.get("name") or x.get("issue")) for x in log] == [
        ("spawn", "gh905"),
        ("prod", "gh905"),
    ], log
    show("director log: one spawn line, one prod line")

    err = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1).err
    assert f"lane gh905 exists: lane record {lanes / 'gh905.toml'}, " in err, err
    assert (d / "prompts").read_text() == got
    show(f"third run: exit 1, {err}")


# The supervisor's spawn at its memory admission (`octo-feather-scratch agent SESSION --pane P
# --role R`, its --help: Memory admission), its tab made, no agent started: where #1813's start was
# killed. Held where `env python3` runs that command, python3 first on PATH.
ADMISSION = '[ "${1##*/}" = octo-feather-scratch ] && [ "$2" = agent ] && [ "$4" = --pane ]'


def lane_space(s: Scratch) -> tuple[Space, list[Pane]]:
    """The one workspace Herdr lists labelled TAPE_KEY, and its panes (workspace_view)."""
    out = json.loads(s.run(["herdr", "workspace", "list"]).out)
    ids = [w["workspace_id"] for w in out["result"]["workspaces"] if w["label"] == TAPE_KEY]
    assert len(ids) == 1, out
    spaces, panes = workspace_view(s, ids[0])
    return spaces[0], panes


def agents_named(s: Scratch, space: str) -> list[str]:
    """The names of the agents `herdr agent list` shows in workspace SPACE."""
    got = json.loads(s.run(["herdr", "agent", "list"]).out)["result"]["agents"]
    return [a["name"] for a in got if a["workspace_id"] == space and a["name"]]


def killed_in_spawn(s: Scratch, checkout: Path, cmd: list[str]) -> tuple[str, list[str]]:
    """CMD, a lane start of TAPE_ISSUE, killed (its process group, SIGKILL) while its supervisor's
    spawn waits at its memory admission: its workspace made, labelled its key, with two tabs and no
    agent, as #1813 saw it. That workspace's id and its panes."""
    r = held_at_stat(
        s, cmd, lambda: None, cwd=checkout, env=DIRECTOR, prog="python3", when=ADMISSION, kill=True
    )
    assert r.rc == -9, r
    space, panes = lane_space(s)
    assert space.tab_count == 2, space
    assert len(panes) == 2, panes
    assert agents_named(s, space.workspace_id) == []
    kept = s.home / ".local" / "state" / "octo-feather" / "lanes" / f"{TAPE_KEY}.start.json"
    assert kept.exists()
    w = space.workspace_id
    show(f"killed at the spawn's memory admission: workspace {TAPE_KEY} ({w}), two tabs, no agent")
    return w, [x.pane_id for x in panes]


def stopped_spawn(s: Scratch) -> None:
    d, checkout = taped_world(s, reads=2)
    cmd = lane_cmd(s, TAPE_ISSUE)
    lanes = s.home / ".local" / "state" / "octo-feather" / "lanes"
    wt = checkout.with_name(f"target-{TAPE_KEY}")
    _, left = killed_in_spawn(s, checkout, cmd)

    out = s.run(cmd, cwd=checkout, env=DIRECTOR).out
    m = re.fullmatch(rf"key={TAPE_KEY} pane=(\S+) issue={TAPE_ISSUE}", out.splitlines()[-1])
    assert m, out
    pane = m.group(1)
    assert supervised(d, TAPE_KEY) == pane
    show(f"the same start again: {out.splitlines()[-1]}")
    now, panes = lane_space(s)
    assert now.tab_count == 1, now
    assert [x.pane_id for x in panes] == [pane], panes
    assert agents_named(s, now.workspace_id) == [TAPE_KEY]
    gone = json.loads(s.run(["herdr", "pane", "list"]).out)["result"]["panes"]
    assert not [x for x in gone if x["pane_id"] in left], gone
    show(
        f"its panes {', '.join(left)} gone; {TAPE_KEY} lists one tab, supervisor {TAPE_KEY} {pane}"
    )
    trees = s.git(checkout, "worktree", "list", "--porcelain").splitlines()
    assert [x for x in trees if x.startswith("worktree ")] == [
        f"worktree {checkout}",
        f"worktree {wt}",
    ], trees
    assert s.git(wt, "rev-parse", "HEAD") == s.git(checkout, "rev-parse", "origin/main")
    assert sorted(p.name for p in lanes.iterdir()) == [f"{TAPE_KEY}.toml"], list(lanes.iterdir())
    goal = (
        f"/goal {OUTCOME} for {TAPE_KEY}, delivered through implement-spec; done when an owner gate"
        " is pending (review link or merge ask sent) or PR merged and lane torn down"
    )
    sent = (d / "prompts").read_text().splitlines()
    assert sent[0] == f"{pane}\t{goal}", sent
    assert sent[1] == f"{pane}\tLane facts (octo-feather-lane start):", sent
    show(f"one worktree {wt.name}, one record; {pane} received the goal, then the brief")


def stopped_refused(s: Scratch) -> None:
    d, checkout = taped_world(s, reads=4)
    cmd = lane_cmd(s, TAPE_ISSUE)
    kept = s.home / ".local" / "state" / "octo-feather" / "lanes" / f"{TAPE_KEY}.start.json"
    space, left = killed_in_spawn(s, checkout, cmd)

    agents = json.loads((d / "agents.json").read_text())
    other = {"name": "other", "pane_id": f"{space}:p9", "workspace_id": space}
    agents[f"{space}:p9"] = other | {"tab_id": f"{space}:t9", "agent_status": "working"}
    (d / "agents.json").write_text(json.dumps(agents))
    err = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1).err
    assert f"lane {TAPE_KEY} exists: Herdr workspace {TAPE_KEY} ({space});" in err, err
    assert json.loads((d / "agents.json").read_text()) == agents
    show(f"a live agent in it: exit 1, {err}")
    del agents[f"{space}:p9"]
    (d / "agents.json").write_text(json.dumps(agents))

    # Herdr's agent list malformed: an entry in that workspace whose name is no string.
    odd = {"pane_id": f"{space}:p9", "workspace_id": space, "name": 7, "agent": None}
    (d / "list-answer").write_text(json.dumps({"id": "1", "result": {"agents": [odd]}}))
    err = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1).err
    assert "step exists: herdr agent list printed " in err, err
    assert "name and agent each a string or null" in err, err
    show(f"herdr agent list malformed: exit 1, {err}")
    (d / "list-answer").unlink()

    # What a start kept before it recorded its supervisor step begun (#1813's file: its ask and
    # main): the workspace there is none it made.
    facts = json.loads(kept.read_text())
    begun = [k for k in facts if k not in ("ticket", "goal", "outcome", "brief_sha256", "main")]
    kept.write_text(json.dumps({k: v for k, v in facts.items() if k not in begun}))
    err = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1).err
    assert f"lane {TAPE_KEY} exists: Herdr workspace {TAPE_KEY} ({space});" in err, err
    assert json.loads((d / "agents.json").read_text()) == agents
    show(f"a stopped start that made no workspace: exit 1, {err}")
    now, panes = lane_space(s)
    assert (now.workspace_id, [x.pane_id for x in panes]) == (space, left), (now, panes)
    assert agents_named(s, space) == []
    assert not (d / "prompts").exists()
    show(f"after each refusal: workspace {space} as left, panes {', '.join(left)}, no agent")


def unknown_send(s: Scratch) -> None:
    d, checkout, main_ = world(s)
    brief = s.root / "brief.md"
    brief.write_text(BRIEF)
    cmd = [kit("octo-feather-lane"), "start", "905", "--goal", TITLE, "--outcome", OUTCOME]
    cmd += ["--brief-file", str(brief)]
    wt = checkout.with_name("target-gh905")
    goal = (
        f"/goal {OUTCOME} for gh905, delivered through implement-spec; done when an owner gate"
        " is pending (review link or merge ask sent) or PR merged and lane torn down"
    )

    (d / "prompt-timeout").write_text("")
    route(s, "http://127.0.0.1:9", "!printf '\\377'")  # the key command prints no UTF-8
    r = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1)
    models = Path(s.env["PI_CODING_AGENT_DIR"]) / "models.json"
    why = f"providers.anthropic apiKey in {models} resolved to no printable ASCII key"
    assert r.out.split("\n") == [room_line(s, 0), NOT_READ.format(why=why)], r.out
    pane = supervised(d, "gh905")
    show(f"a key command printing byte 0xff: printed {r.out!r}, supervisor {pane}")
    assert not readings(s).exists()
    err = r.err
    assert f"step goal (made so far: worktree {wt}" in err, err
    assert f"herdr-say {pane} exit 124 (" in err, err
    assert "delivery unknown, not sent again blind" in err, err
    assert (d / "prompts").read_text() == f"{pane}\t{goal}\n"
    show(f"first run, the goal's send timed out: exit 1, {err}")

    err = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1).err
    assert f"step goal: the goal send to {pane} is unknown (herdr-say {pane} exit 124" in err, err
    assert "not sent again blind (comms spec #delivery-unknown)" in err, err
    assert f"look at supervisor pane {pane} (herdr pane read {pane})" in err, err
    assert "rerun this start with --shown goal" in err, err
    assert "with --absent goal (sent once more)" in err, err
    assert (d / "prompts").read_text() == f"{pane}\t{goal}\n"
    show(f"second run, not sent again: exit 1, {err}")

    err = s.run([*cmd, "--absent", "brief"], cwd=checkout, env=DIRECTOR, want=1).err
    assert "--absent brief, but no unknown send of it is kept" in err, err
    assert (d / "prompts").read_text() == f"{pane}\t{goal}\n"

    out = s.run([*cmd, "--shown", "goal"], cwd=checkout, env=DIRECTOR).out
    assert out == f"key=gh905 pane={pane} issue=905", out
    head = (
        "Lane facts (octo-feather-lane start):\nLane key: gh905\n"
        f"Parent issue: 905 {TITLE} (https://github.com/o/r/issues/905)\n"
        f"Director pane: w0:p1\nWorktree: {wt}\nBranch: gh905\nMain commit: {main_}\n\n"
    )
    got = (d / "prompts").read_text()
    assert got == f"{pane}\t{goal}\n{pane}\t{head}{BRIEF}\n", got
    show(f"--shown goal: {out}; {pane} holds the goal, then the brief, once each")


def behind_kit(s: Scratch) -> None:
    d, checkout, _ = world(s)
    kit_install = s.root / "kit-install"
    head = s.git(kit_install, "rev-parse", "HEAD")
    seed = s.root / "kit-seed"
    s.run(["git", "clone", "-q", str(s.root / "kit-origin.git"), str(seed)])
    s.git(seed, "commit", "-q", "--allow-empty", "-m", "kit moved")
    s.git(seed, "push", "-q", "origin", "main")
    main_ = s.git(seed, "rev-parse", "HEAD")
    brief = s.root / "brief.md"
    brief.write_text(BRIEF)
    cmd = [kit("octo-feather-lane"), "start", "905", "--goal", TITLE, "--outcome", OUTCOME]
    err = s.run([*cmd, "--brief-file", str(brief)], cwd=checkout, env=DIRECTOR, want=1).err
    assert f"kit install {kit_install} at {head} is behind main on its origin ({main_}" in err, err
    assert "refresh it with octo-feather-lane kit-refresh, then rerun" in err, err
    assert "merge --ff-only" not in err, err
    assert s.gh.log() == [], s.gh.log()
    nothing_made(s, d, checkout)
    assert not (d / "log").exists(), (d / "log").read_text()
    show(f"kit install one commit behind: exit 1, {err}")


def usage_carried(s: Scratch, d: Path, checkout: Path) -> None:
    """In S's world (Herdr world D, CHECKOUT), the install's usage_reserve 0.7: a start on the
    replayed recording refused (USAGE), its reading stored; then the route at a closed port and
    OCTO_FEATHER_NOW at NOW, refused carried (CARRIED). Each: nothing made, no supervisor, no ticket
    read, the key nowhere."""
    budget = s.root / "kit-install" / "gate-budget.toml"
    budget.write_text(RESERVE_HIGH)
    gh = len(s.gh.log())
    cmd = [kit("octo-feather-lane"), "start", "905", "--goal", TITLE, "--outcome", OUTCOME]
    cmd += ["--brief-file", str(s.root / "brief.md")]
    with replaying(s, RECORDED) as host:
        r = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1)
    assert USAGE.format(host=host, budget=budget, box=box(s)) in r.err, r.err
    assert r.out == "", r.out
    assert not [c for c in s.gh.log()[gh:] if c.startswith("issue")], s.gh.log()
    nothing_made(s, d, checkout)
    no_supervisor(d)
    stored = [json.loads(x) for x in readings(s).read_text().splitlines()]
    window = {"used": 0.19, "reset": "2026-12-03T03:00:00Z"}
    assert stored == [{"at": "2026-11-28T06:19:36Z", "windows": {"7d": window}}], stored
    keyless(s, r.out, r.err)
    show(f"usage_reserve 0.7: exit 1, {r.err}")
    show(f"nothing made, no supervisor, no ticket read; usage-readings.jsonl: {stored}")

    before = readings(s).read_text()
    host = closed(s)
    r = s.run(cmd, cwd=checkout, env=DIRECTOR | {"OCTO_FEATHER_NOW": NOW}, want=1)
    why = f"GET {host}/v1/models: [Errno 111] Connection refused"
    assert CARRIED.format(why=why, budget=budget, box=box(s)) in r.err, r.err
    assert r.out == "", r.out
    assert not [c for c in s.gh.log()[gh:] if c.startswith("issue")], s.gh.log()
    nothing_made(s, d, checkout)
    no_supervisor(d)
    assert readings(s).read_text() == before
    keyless(s, r.out, r.err)
    show(f"route at a closed port, OCTO_FEATHER_NOW={NOW}: exit 1, {r.err}")
    show("nothing made, no supervisor, nothing more stored")


def usage_off_ended(s: Scratch, d: Path, checkout: Path, cmd: list[str]) -> None:
    """CMD, a start of 905 in CHECKOUT (Herdr world D), five lanes open, refused with
    usage_brake_off_until past, at the Date, malformed or past UTC's range (the module's docstring,
    refused)."""
    budget = s.root / "kit-install" / "gate-budget.toml"
    budget.write_text(RESERVE_HIGH + 'usage_brake_off_until = "2026-11-28T07:00:00Z"\n')
    before = readings(s).read_text()
    host = closed(s)
    r = s.run(cmd, cwd=checkout, env=DIRECTOR | {"OCTO_FEATHER_NOW": NOW}, want=1)
    why = f"GET {host}/v1/models: [Errno 111] Connection refused"
    carried = CARRIED.format(why=why, budget=budget, box=box(s))
    assert carried + PASSED.format(budget=budget) in r.err, r.err
    assert r.out == "", r.out
    assert readings(s).read_text() == before
    nothing_made(s, d, checkout)
    no_supervisor(d)
    show(f"key 2026-11-28T07:00:00Z, OCTO_FEATHER_NOW={NOW}: exit 1, {r.err}")
    keyless(s, r.out, r.err)

    ended(s, checkout, cmd, '"2026-12-10 03:00 UTC"', MALFORMED)
    at_date = PASSED.replace("2026-11-28T07:00:00Z", "2026-11-28T06:19:36Z")
    ended(s, checkout, cmd, '"2026-11-28T06:19:36Z"', at_date)  # the Date itself: passed
    ended(s, checkout, cmd, '"0001-01-01T00:00:00+01:00"', RANGE)  # before 1 AD in UTC


def ended(s: Scratch, checkout: Path, cmd: list[str], value: str, tail: str) -> None:
    """CMD in CHECKOUT with usage_brake_off_until VALUE (TOML), the route replaying: refused as
    with no key (USAGE), the line ending TAIL; nothing made, no supervisor (S's Herdr world, as
    world made it), the key nowhere."""
    d = s.root / "herdr"
    budget = s.root / "kit-install" / "gate-budget.toml"
    budget.write_text(RESERVE_HIGH + f"usage_brake_off_until = {value}\n")
    with replaying(s, RECORDED) as host:
        r = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1)
    usage = USAGE.format(host=host, budget=budget, box=box(s))
    assert usage + tail.format(budget=budget) in r.err, r.err
    assert r.out == "", r.out
    nothing_made(s, d, checkout)
    no_supervisor(d)
    show(f"key {value}: exit 1, {r.err}")
    keyless(s, r.out, r.err)


def usage_off(s: Scratch, d: Path, checkout: Path, cmd: list[str]) -> None:
    """CMD, a start of an issue in CHECKOUT (Herdr world D), started with usage_brake_off_until
    the owner's date (the module's docstring, started_off)."""
    budget = s.root / "kit-install" / "gate-budget.toml"
    budget.write_text(RESERVE_HIGH + 'usage_brake_off_until = "2026-12-10T03:00:00Z"\n')
    before = readings(s).read_text()
    with replaying(s, RECORDED) as host:
        r = s.run(cmd, cwd=checkout, env=DIRECTOR)
    room, usage, out = r.out.split("\n")
    assert room == room_line(s, 5), r.out
    assert usage == OFF_LINE.format(host=host, budget=budget), r.out
    n = cmd[2]  # the issue started
    assert re.fullmatch(rf"key=gh{n} pane=\S+ issue={n}", out), r.out
    show(f"key 2026-12-10T03:00:00Z, the use over the pace line: printed {r.out!r}")
    show(f"supervisor gh{n} at {supervised(d, f'gh{n}')}")
    added = [json.loads(x) for x in readings(s).read_text()[len(before) :].splitlines()]
    window = {"used": 0.19, "reset": "2026-12-03T03:00:00Z"}
    assert added == [{"at": "2026-11-28T06:19:36Z", "windows": {"7d": window}}] * TWICE, added
    show(f"usage-readings.jsonl added: {added}")
    keyless(s, r.out, r.err)


def usage_off_forms(s: Scratch, checkout: Path, cmd: list[str]) -> None:
    """CMD, a start of the sub-issue 907 in CHECKOUT, usage_reserve 0.7 and a stored reading
    (the recording's), against forms of usage_brake_off_until, each past the brake to the
    sub-issue refusal (the module's docstring, sub_issue)."""
    window = {"used": 0.19, "reset": "2026-12-03T03:00:00Z"}
    line = {"at": "2026-11-28T06:19:36Z", "windows": {"7d": window}}
    readings(s).write_text(json.dumps(line) + "\n")
    # A TOML date-time at +01:00: the same time, said in UTC.
    with replaying(s, RECORDED) as host:
        usage = past_brake(s, checkout, cmd, "2026-12-10T04:00:00+01:00", {})
    assert usage == OFF_LINE.format(host=host, budget=kit_budget(s)), usage
    # No zone, so UTC; the route at a closed port, so carried, over the line, and not refused.
    host = closed(s)
    usage = past_brake(s, checkout, cmd, '"2026-12-10T03:00:00"', {"OCTO_FEATHER_NOW": NOW})
    why = f"GET {host}/v1/models: [Errno 111] Connection refused"
    assert usage == OFF_CARRIED.format(why=why, budget=kit_budget(s)), usage
    # Bare, so no TOML: usage_reserve and lane_limit unread too (0.1, 10), the carried 19.4% under
    # the line 0.1 + 0.8 x 0.311 = 34.9% by 15.5 points, each source naming the file unreadable.
    unread = unset(s, "{budget} unreadable")
    usage = past_brake(
        s, checkout, cmd, "2026-12-10 03:00 UTC", {"OCTO_FEATHER_NOW": NOW}, limit=unread
    )
    want = (
        f"pace line 34.9% (head start 10%, reserve 10%, usage_head_start from {unread},"
        f" usage_reserve from {unread}), 15.5 points"
    )
    assert f"{want} of room under it, {WEEK}: the brake did not stop" in usage, usage
    assert f"; {kit_budget(s)} unreadable (" in usage, usage
    assert usage.endswith("): usage_brake_off_until not read, the brake applies"), usage


def past_brake(  # noqa: PLR0913 (the start, the key's value, its env and the limit's source)
    s: Scratch, checkout: Path, cmd: list[str], value: str, env: dict[str, str], *, limit: str = ""
) -> str:
    """CMD (a start of 907) with usage_brake_off_until VALUE (TOML) and ENV: the brake let it by
    (the room line, the limit from LIMIT, unset's by default; one usage line), the start refused on
    907 being a sub-issue; that usage line, the key nowhere."""
    budget = s.root / "kit-install" / "gate-budget.toml"
    budget.write_text(RESERVE_HIGH + f"usage_brake_off_until = {value}\n")
    r = s.run(cmd, cwd=checkout, env=DIRECTOR | env, want=1)
    room, usage = r.out.split("\n")
    assert room == room_line(s, 0, source=limit), r.out
    assert "ticket 907 is a sub-issue of 905" in r.err, r.err
    show(f"key {value}: printed {r.out!r}, then {r.err}")
    keyless(s, r.out, r.err)
    return usage


# The box's settings file (#1690; the module's docstring, the #1690 seams): the recording's reading
# (CLEAR) against the reserve each start reads, said with its source.
# The box's reserve 0.2: the line 0.1 + 0.7 x 0.306 = 31.4%, 12.4 points over the 19% used; its
# mark and the time's both in cell 15, set side by side in their order (time 30.6% first).
SETTINGS_USAGE = (
    "usage: 7d [=========......|^" + "." * 33 + f"] {LEGEND} 19% used, 30.6% of the week elapsed,"
    " pace line 31.4% (head start 10%, reserve 20%, usage_head_start from {head}, usage_reserve"
    f" from {{source}}), 12.4 points of room under it, {WEEK}, read at 2026-11-28T06:19:36Z"
    " ({host})"
)


def settings_start(s: Scratch, checkout: Path, cmd: list[str], want: int = 0) -> list[str]:
    """CMD in CHECKOUT, the route replaying the recording, exit WANT: its stdout lines, the key
    nowhere; each line shown."""
    with replaying(s, RECORDED) as host:
        r = s.run(cmd, cwd=checkout, env=DIRECTOR, want=want)
    keyless(s, r.out, r.err)
    out = [x.replace(host, "{host}") for x in r.out.split("\n")]
    for x in out:
        show(f"printed: {x}")
    if want:
        show(f"exit {want}: {r.err.strip()}")
    return out


def settings_lines(s: Scratch) -> list[dict[str, object]]:
    """The director log's setting lines, each without its time."""
    log = s.home / ".local" / "state" / "octo-feather" / "director.handoffs.jsonl"
    lines = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
    return [{k: v for k, v in x.items() if k != "at"} for x in lines if x["kind"] == "setting"]


def lane_cmd(s: Scratch, issue: str) -> list[str]:
    """The start of ISSUE (TITLE, OUTCOME, BRIEF)."""
    brief = s.root / "brief.md"
    brief.write_text(BRIEF)
    cmd = [kit("octo-feather-lane"), "start", issue, "--goal", TITLE, "--outcome", OUTCOME]
    return [*cmd, "--brief-file", str(brief)]


def taped_world(s: Scratch, reads: int) -> tuple[Path, Path]:
    """herdr_world(S), GitHub the real recording TAPE only (its answers to the start's two reads):
    each start's `repo view` answered, READS ticket reads of TAPE_ISSUE. The Herdr world dir and
    the checkout."""
    d, checkout, _ = herdr_world(s)
    taped = {str(r["request"]).split(" ")[0]: r for r in json.loads(TAPE.read_text())}
    s.gh.store("tape.json", [taped["repo"]] * 8 + [taped["issue"]] * reads)
    return d, checkout


def settings_file(s: Scratch) -> None:
    _, checkout = taped_world(s, reads=1)
    s.env["XDG_CONFIG_HOME"] = str(s.root / "config")  # the box file under it, not HOME's
    f = box(s)
    f.parent.mkdir(parents=True)
    # The box's reserve 0.2, then the owner's edit: lane_limit 12.
    f.write_text("usage_reserve = 0.2\nlane_limit = 12\n")
    log = s.home / ".local" / "state" / "octo-feather" / "director.handoffs.jsonl"
    out = settings_start(s, checkout, lane_cmd(s, TAPE_ISSUE))
    mine = f"box file {f}"
    assert out[:2] == [
        f"setting changed: usage_reserve 0.1 -> 0.2 ({mine}), logged in {log}",
        f"setting changed: lane_limit 10 -> 12 ({mine}), logged in {log}",
    ], out
    assert out[2] == f"room: 0 of 12 lanes working, 0 parked (lane_limit from {mine})", out
    usage = SETTINGS_USAGE.format(host="{host}", head=unset(s), source=mine)
    assert out[3] == usage, out
    assert re.fullmatch(rf"key=gh{TAPE_ISSUE} pane=\S+ issue={TAPE_ISSUE}", out[4]), out
    show(f"the room line 0 of 12, the usage line's pace line 31.4% (reserve 20%), each from {mine}")


def settings_logged(s: Scratch) -> None:
    _, checkout = taped_world(s, reads=2)
    f = box(s)
    f.parent.mkdir(parents=True)
    f.write_text("lane_limit = 12\n")  # a count no earlier start saw
    log = s.home / ".local" / "state" / "octo-feather" / "director.handoffs.jsonl"
    closed(s)
    first = s.run(lane_cmd(s, TAPE_ISSUE), cwd=checkout, env=DIRECTOR).out.split("\n")
    assert first[0] == f"setting changed: lane_limit 10 -> 12 (box file {f}), logged in {log}"
    assert first[1] == f"room: 0 of 12 lanes working, 0 parked (lane_limit from box file {f})"
    assert re.fullmatch(rf"key=gh{TAPE_ISSUE} pane=\S+ issue={TAPE_ISSUE}", first[-1]), first
    show(f"first start: {first[0]}")
    r = s.run(
        lane_cmd(s, TAPE_ISSUE), cwd=checkout, env=DIRECTOR, want=1
    )  # after the brake: exists
    second = r.out.split("\n")
    assert second[0] == f"room: 1 of 12 lanes working, 0 parked (lane_limit from box file {f})"
    assert not [x for x in second if x.startswith("setting changed")], second
    assert f"lane gh{TAPE_ISSUE} exists: " in r.err, r.err
    show(f"second start, the same file: no change said, then {r.err.strip()}")
    got = settings_lines(s)
    want = {"kind": "setting", "key": "lane_limit", "value": 12, "previous": 10, "file": str(f)}
    assert got == [want], got
    show(f"after two starts the director log holds one setting line: {got}")


# The kit's committed defaults today (gate-budget.toml: lane_limit 10, usage_reserve 0.1,
# usage_brake_off_until 2026-12-13T12:00:00Z), worked by hand against the recording's reading:
# the reserve 10%, so the pace line CLEAR's, the switch-off said as the same UTC time.
TEMPLATE_ROOM = "room: 0 of 10 lanes working, 0 parked (lane_limit from {source})"
TEMPLATE_OFF = "; usage brake off until 2026-12-13T12:00:00Z (usage_brake_off_until from {source})"


def settings_template(s: Scratch) -> None:
    _, checkout = taped_world(s, reads=2)
    shutil.copy(ROOT / "gate-budget.toml", kit_budget(s))  # the kit's defaults, as committed
    f = box(s)
    f.parent.mkdir(parents=True)
    shutil.copy(ROOT / "box.template.toml", f)  # copied into place unchanged
    kit_default = f"kit default {kit_budget(s)}"
    out = settings_start(s, checkout, lane_cmd(s, TAPE_ISSUE))
    usage = CLEAR.format(host="{host}", source=kit_default)
    assert out[:2] == [
        TEMPLATE_ROOM.format(source=kit_default),
        usage + TEMPLATE_OFF.format(source=kit_default),
    ], out
    assert re.fullmatch(rf"key=gh{TAPE_ISSUE} pane=\S+ issue={TAPE_ISSUE}", out[2]), out
    assert settings_lines(s) == [], settings_lines(s)
    show(f"the template copied unchanged: each setting from {kit_default}")

    # Every setting the template lists uncommented: the start reads each (none unknown) from the
    # box file, and each value is the kit default's: the same lines as the copy's, but the room's
    # count (one lane more) and each source the box file; none logged as changed.
    lines = (ROOT / "box.template.toml").read_text().splitlines()
    f.write_text("".join(re.sub(r"^# (\w+ = )", r"\1", x) + "\n" for x in lines))
    again = settings_start(s, checkout, lane_cmd(s, TAPE_ISSUE), want=1)
    mine = f"box file {f}"
    want = [x.replace(kit_default, mine) for x in out[:2]]
    want[0] = want[0].replace("room: 0 of", "room: 1 of")
    assert again == want, (again, want)
    assert settings_lines(s) == [], settings_lines(s)
    show("the template uncommented: each setting from the box file, at the kit's default value")


def settings_bad(s: Scratch) -> None:
    d, checkout = taped_world(s, reads=0)
    f = box(s)
    f.parent.mkdir(parents=True)
    template = s.root / "kit-install" / "box.template.toml"
    keys = f"then rerun (the settings, their defaults and meanings: {template})"
    fix = "or remove it for the kit default, " + keys
    cases = (
        (
            'lane_limit = "ten"\n',
            (
                f"refused (settings): {f}: lane_limit 'ten' is no count (a whole number, 0 or"
                f" more); nothing made: set it as lane_limit = 10, {fix}"
            ),
        ),
        ("lane_limit = -1\n", f"{f}: lane_limit '-1' is no count"),
        ("usage_reserve = 1.5\n", f"{f}: usage_reserve '1.5' is no share"),
        (
            "usage_reserve = 0.9\n",
            (
                f"refused (settings): usage_head_start 0.1 from {unset(s)} and usage_reserve 0.9"
                f" from box file {f} leave no pace line, the two together under 1; nothing made:"
                f" set usage_head_start under 0.1 or usage_reserve under 0.9 in {f}, {keys}"
            ),
        ),
        ('usage_brake_off_until = "Sunday"\n', f"{f}: usage_brake_off_until 'Sunday' is no time"),
        (
            "lane_limt = 12\n",
            (
                f"refused (settings): {f}: unknown setting 'lane_limt'; nothing made: remove it or"
                " correct its name (usage_reserve, usage_head_start, lane_limit,"
                f" usage_brake_off_until, compaction_points), {keys}"
            ),
        ),
        ("lane_limit = \n", f"refused (settings): {f} is no TOML settings file (TOMLDecodeError: "),
    )
    asked, calls = s.root / "provider.log", len(s.gh.log())
    for text, want in cases:
        f.write_text(text)
        with replaying(s, RECORDED, "--log", str(asked)):
            r = s.run(lane_cmd(s, TAPE_ISSUE), cwd=checkout, env=DIRECTOR, want=1)
        assert want in r.err, r.err
        assert "\n" not in r.err.strip(), r.err
        assert r.out == "", r.out
        show(f"box file {text.strip()!r}: exit 1, {r.err.strip()}")
    assert not asked.exists(), asked.read_text()
    assert not readings(s).exists()
    assert not [c for c in s.gh.log()[calls:] if c.startswith("issue")], s.gh.log()
    nothing_made(s, d, checkout, f"gh{TAPE_ISSUE}")
    no_supervisor(d)
    assert settings_lines(s) == [], settings_lines(s)
    show("each: nothing made, no supervisor, no ticket read, the route asked nothing, none logged")


# The box's head start 0.2 against the recording's reading (CLEAR's): the line 0.2 + 0.7 x 0.306 =
# 41.4%, 22.4 points over the 19% used; the bar's 9 cells filled, the time's mark in cell 15, the
# line's in 20 (0.414 x 50 = 20.7).
HEAD_SET = (
    f"usage: 7d [=========......|....^{'.' * 29}] {LEGEND} 19% used, 30.6% of the week elapsed,"
    " pace line 41.4% (head start 20%, reserve 10%, usage_head_start from {mine}, usage_reserve"
    f" from {{unset}}), 22.4 points of room under it, {WEEK}, read at 2026-11-28T06:19:36Z"
    " ({host})"
)


def settings_head_start(s: Scratch) -> None:
    d, checkout = taped_world(s, reads=2)
    f = box(s)
    f.parent.mkdir(parents=True)
    f.write_text("usage_head_start = 0.2\n")
    log = s.home / ".local" / "state" / "octo-feather" / "director.handoffs.jsonl"
    mine, kit_ = f"box file {f}", unset(s)
    out = settings_start(s, checkout, lane_cmd(s, TAPE_ISSUE))
    assert out[:3] == [
        f"setting changed: usage_head_start 0.1 -> 0.2 ({mine}), logged in {log}",
        room_line(s, 0),
        HEAD_SET.format(host="{host}", mine=mine, unset=kit_),
    ], out
    assert re.fullmatch(rf"key=gh{TAPE_ISSUE} pane=\S+ issue={TAPE_ISSUE}", out[3]), out
    show(f"supervisor gh{TAPE_ISSUE} at {supervised(d, f'gh{TAPE_ISSUE}')}")

    template = s.root / "kit-install" / "box.template.toml"
    keys = f"then rerun (the settings, their defaults and meanings: {template})"
    share = "is no share (a number from 0 to below 1); nothing made: set it as usage_head_start ="
    no_line = "leave no pace line, the two together under 1; nothing made: set usage_head_start"
    cases = (
        ("usage_head_start = 1.0\n", f"{f}: usage_head_start '1.0' {share} 0.1, or remove it"),
        ('usage_head_start = "0.2"\n', f"{f}: usage_head_start '0.2' {share} 0.1, or remove it"),
        (
            "usage_head_start = 0.95\n",
            (
                f"refused (settings): usage_head_start 0.95 from {mine} and usage_reserve 0.1 from"
                f" {kit_} {no_line} under 0.9 or usage_reserve under 0.05 in {f}, {keys}"
            ),
        ),
        (
            "usage_head_start = 0.5\nusage_reserve = 0.5\n",
            (
                f"refused (settings): usage_head_start 0.5 from {mine} and usage_reserve 0.5 from"
                f" {mine} {no_line} under 0.5 or usage_reserve under 0.5 in {f}, {keys}"
            ),
        ),
    )
    for text, want in cases:
        f.write_text(text)
        r = s.run(lane_cmd(s, TAPE_ISSUE), cwd=checkout, env=DIRECTOR, want=1)
        assert want in r.err, r.err
        assert "\n" not in r.err.strip(), r.err
        assert r.out == "", r.out
        show(f"box file {text.strip()!r}: exit 1, {r.err.strip()}")

    f.write_text("usage_head_start = 0.2\n")
    again = settings_start(s, checkout, lane_cmd(s, TAPE_ISSUE), want=1)
    assert not [x for x in again if x.startswith("setting changed")], again
    got = settings_lines(s)
    want_ = {"kind": "setting", "key": "usage_head_start", "value": 0.2, "previous": 0.1}
    assert got == [want_ | {"file": str(f)}], got
    show(f"the director log holds one setting line: {got}")


# Early in the week (issue-lifecycle #acceptance-lane-start-head-start): the recording's answer with
# its 7d reset 1796391096 (2026-12-04T13:31:36Z), 151.2 h after its Date, so 16.8 h of 168, 10% of
# the week, elapsed, and 15% used: the spec's reading A (#lanes-start-pace-examples), the line
# 0.1 + 0.8 x 0.1 = 18%, 3 points of room. The bar: the time's mark in cell 5, 15% filling 7 cells
# (to cell 6), the line's mark in cell 9: time, then use, then line.
EARLY = "anthropic-ratelimit-unified-7d-reset=1796391096"
USED = "anthropic-ratelimit-unified-7d-utilization"
HEAD_START = (
    f"usage: 7d [=====|=..^{'.' * 40}] {LEGEND} 15% used, 10% of the week elapsed, pace line 18%"
    " (head start 10%, reserve 10%, usage_head_start from {source}, usage_reserve from {source}), 3"
    " points of room under it, reset"
    " 2026-12-04T13:31:36Z, read at 2026-11-28T06:19:36Z ({host})"
)
# The same week, 95% used: over 1 less the reserve, 90%, which no line reaches before the reset, so
# the reset is the wait; 77 points over the line, the bar filled to cell 46.
BEYOND = (
    f"refused (usage): 7d [=====|===^{'=' * 37}...] {LEGEND} 95% used, 10% of the week elapsed,"
    " pace line 18% (head start 10%, reserve 10%, usage_head_start from {source}, usage_reserve"
    " from {source}), 77 points over it,"
    " reset 2026-12-04T13:31:36Z, read at 2026-11-28T06:19:36Z ({host}); the use is over 90% (1"
    " less the reserve), which no pace line reaches before the reset; no lane started, nothing"
    " made: wait for the reset at 2026-12-04T13:31:36Z, or change usage_reserve in {box}"
)


def head_start(s: Scratch) -> None:
    d, checkout = taped_world(s, reads=1)
    cmd = lane_cmd(s, TAPE_ISSUE)
    with replaying(s, RECORDED, "--header", EARLY, "--header", f"{USED}=0.15") as host:
        r = s.run(cmd, cwd=checkout, env=DIRECTOR)
    room, usage, out = r.out.split("\n")
    assert room == room_line(s, 0), r.out
    assert usage == HEAD_START.format(host=host, source=unset(s)), usage
    bar = usage.split("[")[1].split("]")[0]
    assert bar.index("|") < bar.rindex("=") < bar.index("^"), bar  # time, use, line
    assert re.fullmatch(rf"key=gh{TAPE_ISSUE} pane=\S+ issue={TAPE_ISSUE}", out), r.out
    show(f"10% of the week elapsed, 15% used: printed {usage}")
    show(f"supervisor gh{TAPE_ISSUE} at {supervised(d, f'gh{TAPE_ISSUE}')}")
    keyless(s, r.out, r.err)

    with replaying(s, RECORDED, "--header", EARLY, "--header", f"{USED}=0.95") as host:
        r = s.run(cmd, cwd=checkout, env=DIRECTOR, want=1)
    assert BEYOND.format(host=host, source=unset(s), box=box(s)) in r.err, r.err
    assert r.out == "", r.out
    show(f"95% used, over 90%: exit 1, {r.err.strip()}")
    keyless(s, r.out, r.err)


def help_(s: Scratch) -> None:
    d, checkout, _ = world(s)
    seed = s.root / "kit-seed"
    s.run(["git", "clone", "-q", str(s.root / "kit-origin.git"), str(seed)])
    s.git(seed, "commit", "-q", "--allow-empty", "-m", "kit moved")
    s.git(seed, "push", "-q", "origin", "main")
    steps = (
        "issue-create with that title and FILE, a top-level issue, never --parent",
        "adds the worktree `<checkout>-<key>` beside the checkout",
        "new branch `<key>` from origin's main",
        "starts the supervisor with the octo-feather-start",
        "writes lanes/<supervisor name>.toml",
        "sends the supervisor with herdr-say `/goal TEXT for <key>",
        "then the brief: a header",
        "appends one director log line",
        "It refuses a lane that exists",
        "the same start run again",
        "The brake (spec issue-lifecycle #lanes-start",
        "models.json providers.anthropic baseUrl and apiKey",
        "max_tokens 1",
        "anthropic-ratelimit-unified-7d*-utilization and -reset headers",
        "its Date header is now",
        "${XDG_STATE_HOME:-~/.local/state}/octo-feather/usage-readings.jsonl",
        "no less than its first 6 hours",
        "usage_reserve (the box's settings, above; each 0.1 when unset)",
        "route to another provider",
        "head start + (1 - usage_reserve - head start) x the share of the week elapsed",
        "The window with the least room under its line decides; the rate of use takes no part.",
        "`refused (usage): ",
        "the pace line reaches the use at <time>; no lane started, nothing made: wait until then",
        "wait for the reset at <time>, or\nchange usage_reserve in <box file>",
        "carried forward from its last reading",
        "`refused (usage,",
        "OCTO_FEATHER_NOW (an ISO time",
        "the override is ignored",
        "lane_limit (the box's settings, above; 10 when unset)",
        "`room: <n> of <limit> lanes working, <p> parked (lane_limit from <source>)`",
        "the latest parked line for its supervisor",
        "`refused (room): ",
        "[--spec SPEC]...",
        "  Spec: <path>\n  Accepted commit: <sha> (<status file> on main)\n",
        "  Prototype: candidate <sha>, removed on main by <sha>; the lane's first ticket",
        "else `Prototype: none`",
        "The owner's dated switch-off (owner ruling 2026-12-04, #1450): usage_brake_off_until",
        "; usage brake off until <time> (usage_brake_off_until from <source>)`",
        "(usage_brake_off_until from <source>): the brake applies`; a kit default",
        "the box file ${XDG_CONFIG_HOME:-~/.config}/octo-feather/box.toml",
        "else the kit install's\ngate-budget.toml (the kit's defaults)",
        "The kit's template, <install>/box.template.toml",
        "`refused (settings): <box",
        '{"at", "kind": "setting", "key", "value", "previous", "file"}',
    )
    for flag in ("--help", "-h"):
        out = s.run([kit("octo-feather-lane"), "start", flag], cwd=checkout, env=DIRECTOR).out
        assert out.startswith("  octo-feather-lane start TICKET|--new TITLE"), out
        assert out.rstrip().endswith("otherwise the start goes on."), out
        for step in steps:
            assert step in out, (step, out)
    usages = (
        "archive NAME ",
        "reflect NAME ",
        "verdict PR HEAD ",
        "fields REPORT|- ",
        "merge-ask PR ",
        "ci-start PR ",
        "resolution MERGE",
        "judge PR QUESTION ",
        "tickets PARENT ",
        "done PARENT ",
        "ticket FILE|- ",
        "seam TICKET ",
        "skills TICKET ",
        "spend ",
        "report ",
        "intake ",
        "merge PR HEAD ",
        "relay PR HEAD ",
        "post-merge PR HEAD ",
        "stale ",
        "start TICKET",
        "digest [DAY] ",
        "veto PR --said ",
    )
    for args in (["--help"], []):
        r = s.run([kit("octo-feather-lane"), *args], cwd=checkout, env=DIRECTOR, want=64)
        assert r.out == "", r.out
        assert r.err.startswith(
            "octo-feather-lane: lane bookkeeping in this Herdr session's state dir"
        ), r.err
        assert r.err.endswith(
            "\n\nOne subcommand per function, listed in COMMANDS; add a subcommand there."
        ), r.err
        for usage in usages:
            assert f"\n  octo-feather-lane {usage}" in r.err, (usage, r.err)
        what = " ".join(args) or "no arguments"
        show(f"{what}: exit 64, {len(r.err.splitlines())} lines, every usage line")
    assert s.gh.log() == [], s.gh.log()
    nothing_made(s, d, checkout)
    assert not (d / "log").exists(), (d / "log").read_text()
    show(f"start --help, kit behind: exit 0, {len(out.splitlines())} lines, the start entry")


def realcase(s: Scratch, starts: int = 1) -> tuple[Path, Path, str]:
    """herdr_world(S), GitHub realcase's answers to the start's reads (REALCASE_TAPE, issue
    54), once per start of STARTS, and its origin holding every ref of BUNDLE (main its realcase
    main); a review spool beside gh1459-demo's spec in the checkout and a shaper's Pi session in
    the scratch Pi config, each holding its line (SPOOL, SESSION); the route at a closed port. The
    Herdr world dir, the checkout and origin's main."""
    s.gh.store("tape.json", json.loads(REALCASE_TAPE.read_text()) * starts)
    d, checkout, _ = herdr_world(s)
    origin = s.root / "origin.git"
    s.git(origin, "fetch", "-q", "--force", str(BUNDLE), "+refs/*:refs/*")
    spool = checkout / "docs" / "specs" / "gh1459-demo.spec.html.review" / "spool.jsonl"
    spool.parent.mkdir(parents=True)
    spool.write_text(json.dumps({"kind": "note", "text": SPOOL}) + "\n")
    session = Path(s.env["PI_CODING_AGENT_DIR"]) / "sessions" / "shaper" / "session.jsonl"
    session.parent.mkdir(parents=True)
    session.write_text(json.dumps({"role": "assistant", "text": SESSION}) + "\n")
    closed(s)
    return d, checkout, s.git(origin, "rev-parse", "main")


def spec_start(s: Scratch, checkout: Path, spec: str, want: int = 0) -> Ran:
    brief = s.root / "brief.md"
    brief.write_text(BRIEF)
    cmd = [kit("octo-feather-lane"), "start", "54", "--goal", TITLE, "--outcome", OUTCOME]
    cmd += ["--brief-file", str(brief), "--spec", spec]
    return s.run(cmd, cwd=checkout, env=DIRECTOR, want=want)


def lane_facts(s: Scratch, d: Path, checkout: Path, main_: str, facts: str) -> str:
    """The brief the supervisor of gh54 received: the Lane facts header with FACTS after the main
    commit, then BRIEF; the prompts as they are."""
    pane = supervised(d, "gh54")
    wt = checkout.with_name("target-gh54")
    head = (
        f"Lane facts (octo-feather-lane start):\nLane key: gh54\nParent issue: 54 {REALCASE_54}\n"
        f"Director pane: w0:p1\nWorktree: {wt}\nBranch: gh54\nMain commit: {main_}\n{facts}\n"
    )
    got = (d / "prompts").read_text()
    assert got.endswith(f"{pane}\t{head}{BRIEF}\n"), got
    assert s.git(wt, "rev-parse", "HEAD") == main_
    return got


def build_context(s: Scratch) -> None:
    d, checkout, main_ = realcase(s)
    spec = "docs/specs/gh1459-demo.spec.html"
    r = spec_start(s, checkout, spec)
    assert re.fullmatch(r"key=gh54 pane=\S+ issue=54", r.out.splitlines()[-1]), r.out
    facts = (
        f"Spec: {spec}\n"
        f"Accepted commit: {ACCEPTED} (docs/specs/gh1459-demo.status.json on main)\n"
        f"Prototype: candidate {ACCEPTED}, removed on main by {REMOVING}; the lane's first"
        " ticket promotes it: octo-feather-lane promote gh1459-demo\n"
    )
    got = lane_facts(s, d, checkout, main_, facts)
    show(f"the brief's Lane facts name the spec, its accepted commit and its prototype: {facts!r}")
    for line in (SPOOL, SESSION):
        assert line not in got, got
    show("the review spool's line and the shaper session's line in no prompt")


def build_context_none(s: Scratch) -> None:
    d, checkout, main_ = realcase(s, starts=2)
    err = spec_start(s, checkout, "docs/specs/none.spec.html", want=1).err
    assert "step spec: docs/specs/none.spec.html is not on main" in err, err
    assert "nothing made" in err, err
    nothing_made(s, d, checkout, "gh54")
    show(f"a spec on no main: exit 1, {err.strip()}")
    spec = "docs/specs/gh275-demo.spec.html"
    spec_start(s, checkout, spec)
    facts = (
        f"Spec: {spec}\n"
        f"Accepted commit: {PLAIN} (docs/specs/gh275-demo.status.json on main)\n"
        "Prototype: none\n"
    )
    got = lane_facts(s, d, checkout, main_, facts)
    assert "promote" not in got, got
    assert "candidate" not in got, got
    show(f"a spec accepted with no prototype: {facts!r}, no candidate, no promote")


# The Linear stand-in's tape (testkit/linear.py): ENG-123 open, top-level, as issue-view reads it
# (that tape's source says how it was built: no Linear key in the factory, #921).
LINEAR_TAPE = ROOT / "tests" / "fixtures" / "linear-lane-done" / "close" / "tape.json"


def linear_started(s: Scratch) -> None:
    """roles #acceptance-supervise-layout-linear, one assertion per clause (map posted on #1735):
    - Given the director with a lane in a Linear target whose parent ticket is ENG-123: the
      target's main holds `tracker = "linear"` (.octo-feather.toml), the start run from the
      director's pane w0:p1 in its checkout; the ticket read through the linear tracker skill (its
      issue-view, ENG-123, once, on the Linear stand-in), GitHub asked for no issue;
    - When it starts that lane's supervisor: `octo-feather-lane start ENG-123`, exit 0, printing
      `key=eng-123 pane=<pane> issue=ENG-123`;
    - Then Herdr shows a workspace eng-123: one workspace created, labelled eng-123, and
      `herdr workspace list` shows it so;
    - holding one tab: its tab_count 1, one pane (`herdr pane list`);
    - supervisor: that tab's label (`herdr tab get`) supervisor, its pane the agent eng-123's;
    - working on branch eng-123: that agent's cwd (`herdr agent get`) the top of a worktree of
      the checkout (`git worktree list`) on branch eng-123;
    - the director's workspace is unchanged: w0's `workspace list` entry and `pane list` as
      before the start.
    Each observation printed, for the demo."""
    d, checkout, _ = herdr_world(s)
    seed = s.root / "seed"
    (seed / ".octo-feather.toml").write_text('tracker = "linear"\n')
    s.git(seed, "add", ".octo-feather.toml")
    s.git(seed, "commit", "-q", "-m", "Linear target")
    s.git(seed, "push", "-q", "origin", "main")
    s.git(checkout, "pull", "-q", "--ff-only")
    taped = {str(r["request"]).split(" ")[0]: r for r in json.loads(TAPE.read_text())}
    s.gh.store("tape.json", [taped["repo"]])  # real gh's `repo view`, the start's one gh read
    fl = s.root / "linear"
    fl.mkdir()
    (fl / "tape.json").symlink_to(LINEAR_TAPE)
    s.env |= {"FAKE_LINEAR": str(fl), "PATH": f"{s.bin}:{HERE / 'linear'}:{s.env['PATH']}"}
    closed(s)
    brief = s.root / "brief.md"
    brief.write_text(BRIEF)
    director_before = workspace_view(s, "w0")
    cmd = [kit("octo-feather-lane"), "start", "ENG-123", "--goal", TITLE, "--outcome", OUTCOME]
    r = s.run([*cmd, "--brief-file", str(brief)], cwd=checkout, env=DIRECTOR)
    out = r.out.split("\n")[-1]
    m = re.fullmatch(r"key=eng-123 pane=(\S+) issue=ENG-123", out)
    assert m, r.out
    pane = m.group(1)
    show(f"octo-feather-lane start ENG-123 from the director's pane w0:p1: exit 0, printed {out}")

    read = [json.loads(x)[0] for x in (fl / "log").read_text().splitlines()]
    assert [a[:4] for a in read] == [["api", "--no-input", "--variable", "id=ENG-123"]], read
    assert not [x for x in s.gh.log() if x.startswith("issue")], s.gh.log()
    show("ENG-123 read from Linear (linear issue-view, once); GitHub asked for no issue")

    calls = (d / "log").read_text().splitlines()
    made = [c.split(" ")[:4] for c in calls if c.startswith("workspace create ")]
    assert made == [["workspace", "create", "--label", "eng-123"]], calls
    got = json.loads(s.run(["herdr", "agent", "get", "eng-123"]).out)["result"]["agent"]
    w = got["workspace_id"]
    spaces, panes = workspace_view(s, w)
    assert [(x.label, x.tab_count) for x in spaces] == [("eng-123", 1)], spaces
    show(f"herdr workspace list: workspace eng-123 ({w}), {spaces[0].tab_count} tab")
    assert [p.pane_id for p in panes] == [pane] == [got["pane_id"]], (panes, got)
    tab = json.loads(s.run(["herdr", "tab", "get", panes[0].tab_id]).out)["result"]["tab"]
    assert tab["label"] == "supervisor", tab
    show(f"its one tab {tab['tab_id']}: label {tab['label']}, pane {pane}, agent eng-123")

    wt = Path(got["cwd"])
    assert s.git(wt, "rev-parse", "--show-toplevel") == str(wt), wt
    trees = s.git(checkout, "worktree", "list", "--porcelain").split("\n\n")
    linked = {t.split("\n")[0]: t.split("\n")[-1] for t in trees[1:]}  # the main one first
    assert linked.get(f"worktree {wt}") == "branch refs/heads/eng-123", trees
    show(f"herdr agent get eng-123: cwd {wt}, a worktree of the checkout on branch eng-123")

    director_after = workspace_view(s, "w0")
    assert director_after == director_before, (director_before, director_after)
    show(f"director's workspace w0 unchanged: {director_after}")


if __name__ == "__main__":
    main(
        settings_file,
        settings_head_start,
        head_start,
        settings_logged,
        settings_template,
        settings_bad,
        build_context,
        build_context_none,
        started,
        linear_started,
        unicode_title,
        refused,
        refused_off_ended,
        started_off,
        files,
        filed_stopped,
        sub_issue,
        exists,
        unknown_send,
        rerun,
        stopped_spawn,
        stopped_refused,
        behind_kit,
        help_,
    )
