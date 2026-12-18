# Incidents seen in use

## 2026-11-30: power lost during a save

A user's laptop lost power while `notes.py save` ran on the preview build of the temp-file save
(write notes.txt.tmp, then rename it over notes.txt). After reboot notes.txt was intact and a
notes.txt.tmp holding the old notes plus part of the new one was left beside it.
Report: https://github.com/example/notes/issues/12
