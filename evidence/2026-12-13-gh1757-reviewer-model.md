# gh1757: code reviewer and reflector on openai/gpt-6.3-astra, medium

Owner's ruling 2026-12-13 (#1757; https://github.com/0xTomDaniel/octo-feather/issues/1681#issuecomment-7681846932): "use gpt-6.3-astra medium for review and reflection". Frontmatter only (model, thinking); no body text changed. One live run (owner: usage over course, lean).

Smoke: agents/code-reviewer.md: `scripts/pi-role agents/code-reviewer.md -p "Reply with the single word ok."` from worktree gh1681-1757, 2026-12-13T22:43Z: stdout `ok`, exit 0. pi-role's launch (`pi-role --json`): `--model openai/gpt-6.3-astra --thinking medium`. Pi's session record (~/.pi/agent/sessions/--home-exedev-src-octo-feather-gh1681-1757--/2026-12-13T22-43-08-566Z_01a27192-fe96-715a-a8f9-a706b9c11911.jsonl): model_change provider `exe-dev-openai`, modelId `gpt-6.3-astra@llm`, thinkingLevel `off`.

Smoke: agents/reflector.md: no live run (lean); same frontmatter values as the code reviewer, so the same launch resolution applies. Deterministic: tests/gate/kit/lane_reflect.py and director_reflect.py assert the reflector's argv carries openai/gpt-6.3-astra and medium (stub pi).

Removed: `model: openai/gpt-6.1-sol`, `thinking: high` from both role files, and openai/gpt-6.1-sol from scripts/check-roles MODELS: the box's provider refuses it (503 auth_unavailable model_not_found, #1757).

Finding (box, not kit): Pi 1.3.0 lists no `openai/gpt-6.3-astra` (`pi --list-models`), and the openai provider's proxy (cliproxy, ~/.pi/agent/models.json) does not serve it (its /v1/models lists no gpt-6.3-astra, 2026-12-13). Pi's fuzzy `--model` match took `exe-dev-openai/gpt-6.3-astra@llm`, which Pi lists with no thinking support, so `--thinking medium` was clamped to off. The kit owns no Pi model config; a model entry for the reflection level lives in the box's ~/.pi (out of this ticket's scope).
