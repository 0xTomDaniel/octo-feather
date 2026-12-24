#!/usr/bin/env bash
# gate: e2e
# Integration test for `just install-check`, its box facts section (#508; setup tests/gate/kit/testkit/install_check.py):
#   Box facts (#461), each probe a stub on PATH (uname -r, unshare, agent-browser doctor, ffmpeg) or a folder the test
#     makes (XDG_STATE_HOME, OCTO_FEATHER_KIT_INSTALL), never this box's values: kernel 6.12 ok, 6.1 TOO OLD naming the
#     upgrade; unshare -rm ok, refused FAILED naming its error; the state folder's lanes/ ok, absent MISSING naming
#     mkdir -p; the kit install clone on main ok (detached on main too), on another branch NOT ON MAIN naming git switch
#     main, no clone named with the fix; a detached worktree at main ok (the box's layout, also with
#     OCTO_FEATHER_KIT_INSTALL unset: the kit dir, octo-feather-lane's kit_install()), on a branch or off main NOT ON MAIN;
#     the owner's login shell (#1837): no octo-feather-inbox found MISSING naming the fix, the fix run as printed ok and
#     octo-feather-inbox list runs there, another one found first NOT THE KIT'S naming the link; agent-browser's Chrome outside the cache folder ok, under it
#     UNREADABLE IN THE QC SANDBOX, none MISSING, both naming agent-browser install; ffmpeg ok, absent OPTIONAL with
#     exit 0; the sharing MANUAL step always. herdr, gh, jq and git absent: MISSING with each install command, exit 1.
#   gh by the account it acts as (#1521), the testkit's gh over tapes of real gh (testkit/recordings/install-check-*-dead.json):
#     two saved github.com accounts, the active one working, the other dead: ok naming the active one and a WARNING
#     naming the dead one and gh auth logout for it, exit 0; the active one dead: FAILED naming it and gh auth refresh,
#     exit 1; GH_TOKEN a token GitHub refuses (no login): FAILED naming GH_TOKEN and its fix, exit 1. An answer
#     schemas/gh-auth-status.schema.json rejects: UNREADABLE naming the field rejected and the fix, exit 1.
# Run by `just check`: its scenario `box` in tests/gate/kit/install_check.py, whose box is tests/gate/kit/testkit/install_check.py.
# Each install-check fact runs once per platform (#1200): on Linux tests/user-mise-ic-box.sh runs this item inside the
# user-mise fixture (USER_MISE_FIXTURE set), so here it skips (exit 77); on macOS, where user-mise skips, it runs here.
[[ "$(uname -s)" == Darwin || -n "${USER_MISE_FIXTURE:-}" ]] || { echo "install-check-box: skipped on Linux, tests/user-mise-ic-box.sh runs it inside the user-mise fixture"; exit 77; }
exec python3 "$(dirname "$0")/gate/kit/install_check.py" box
