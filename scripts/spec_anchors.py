#!/usr/bin/env python3
"""spec_anchors: the kit's one reader of a spec's anchors (moved out of
scripts/octo-feather-spec-status, #1452).

  anchors(html) -> {anchor: own content}   each data-anchor element's own content, each nested
      anchored element replaced by a placeholder naming it (its identity, order and parentage),
      whitespace normalized; text outside any anchor under PAGE
  anchors_words(html) -> (anchors(html), {anchor: own words})   the same pass, with each anchor's
      own text as a reader sees it (character references decoded, tags and nested anchors left
      out, whitespace normalized): the owner's inbox shows a call's anchors so (scripts/inbox.py)

Readers: scripts/octo-feather-spec-status (a criterion changed since its accepted commit, the
spec-call guard) and the factory evals' spec_anchors fact (scripts/eval_grading.py,
scripts/check-evals). It sits beside them in scripts/, found as eval_grading is (its docstring,
How it is found). Python stdlib only, as every kit script.
"""

from html.parser import HTMLParser

VOID = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "source",
    "track",
    "wbr",
}
PAGE = "(page)"
Attrs = list[tuple[str, str | None]]


class _Anchors(HTMLParser):
    """Each data-anchor element's own content, each nested anchored element replaced by a
    placeholder naming it."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, str | None]] = []
        self.parts: dict[str, list[str]] = {PAGE: []}
        self.words: dict[str, list[str]] = {PAGE: []}  # the data alone, before tags join it

    def _owner(self) -> str:
        return next((a for _, a in reversed(self.stack) if a is not None), PAGE)

    def _tag(self, tag: str, attrs: Attrs, close: str = "") -> str:
        a = " ".join(f'{k}="{v}"' if v is not None else k for k, v in attrs)
        return f"<{tag}{' ' + a if a else ''}{close}>"

    def _child(self, anchor: str | None) -> None:
        """Mark an anchored child's place in its parent's own content: identity, order,
        parentage."""
        if anchor is not None:
            self.parts.setdefault(self._owner(), []).append(f"<{{anchor {anchor}}}>")

    def handle_starttag(self, tag: str, attrs: Attrs) -> None:
        anchor = dict(attrs).get("data-anchor")
        self._child(anchor)
        if tag in VOID:
            self.parts.setdefault(anchor or self._owner(), []).append(self._tag(tag, attrs))
            return
        self.stack.append((tag, anchor))
        self.parts.setdefault(self._owner(), []).append(self._tag(tag, attrs))

    def handle_startendtag(self, tag: str, attrs: Attrs) -> None:
        anchor = dict(attrs).get("data-anchor")
        self._child(anchor)
        self.parts.setdefault(anchor or self._owner(), []).append(self._tag(tag, attrs, "/"))

    def handle_endtag(self, tag: str) -> None:
        if not any(t == tag for t, _ in self.stack):
            return
        owner = self._owner()
        while self.stack:
            t, a = self.stack.pop()
            if t == tag:
                self.parts.setdefault(a or owner, []).append(f"</{tag}>")
                return

    def handle_data(self, data: str) -> None:
        self.parts[self._owner()].append(data)
        self.words.setdefault(self._owner(), []).append(data)


def anchors_words(html: str) -> tuple[dict[str, str], dict[str, str]]:
    p = _Anchors()
    p.feed(html)
    p.close()
    words = {k: " ".join("".join(p.words.get(k, [])).split()) for k in p.parts}
    return {k: " ".join("".join(v).split()) for k, v in p.parts.items()}, words


def anchors(html: str) -> dict[str, str]:
    return anchors_words(html)[0]
