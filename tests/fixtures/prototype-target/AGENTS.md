# prototype-target

A fixture target repository of the kit's tests, kit-only: no template and no realcase target serves a web screen, and
a target with an evolutionary prototype needs one (prototyping spec #interfaces-web). It is the smallest target with
every part prototyping spec #boundary-target and #safety-target ask of one: the prototype command below, fixture data
(`fixtures/value.json`), a screen that saves a value (`app.py`), and a prototype mockup in its spec
(`docs/specs/mockups/screen/01-screen.mockup.html`). Tests copy it into a scratch git repository; it is never run in
place. Its spec needs Spec Chat's runtime at `docs/specs/.viz/runtime.js`, which a test copies from the pinned Spec
Chat (`check-vendored --extract spec-chat`).

Prototype command: python3 app.py

It serves the screen as the kit asks of a prototype command (`octo-feather-prototype --help`), reading only
`fixtures/value.json`. A saved value lives in the process's memory alone: nothing it writes reaches a file, real data
or a real service, and a restart shows the fixture's own value again.
