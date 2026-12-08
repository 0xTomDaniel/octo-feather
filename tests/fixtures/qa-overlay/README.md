A target that keeps its own eval suites and ignores its review spool (*.review/, as Spec Chat does)
(tests/gate/kit/qa_sections.py overlay): its case replays this repository at a commit, naming it `self`, with an
overlay mapping tree paths to fixture dirs: spool at the root (its review skill's copy, tracked) and spool-pending at
spec.review (a spool file the tree ignores). No committed path carries .review.
