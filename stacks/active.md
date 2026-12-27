# Stack profile: Python (active)

Verified during `/bootstrap` on 2026-08-19. Copied from `stacks/python.md` and adjusted to
match this repo's actual layout: there is no application package here, only tooling
(`.claude/hooks/`, `tools/`). Runtime deps: none — everything is stdlib. Dev deps
(`pytest`, `ruff`, `mypy`) are installed globally in this environment; a `pyproject.toml`
pinning them is still missing (tracked in T-0007, not created here to avoid bootstrap scope
creep).

## Identity

| Field | Value |
| --- | --- |
| Language | Python 3.11+ (CI: 3.11; installed in the last checked session: 3.13.18) |
| Package manager | uv (fallback: pip + venv) — no `pyproject.toml` yet, see note above |
| Verified on | 2026-12-27 |

## Commands

| Purpose | Command |
| --- | --- |
| Install dependencies | none yet (stdlib only); once `pyproject.toml` exists: `uv sync` |
| Run all tests | `uv run pytest` (or plain `pytest` until `pyproject.toml` exists) |
| Run one test file | `pytest tests/hooks/test_known_errors.py -x` |
| Coverage | `pytest --cov=.claude/hooks --cov=tools --cov-report=term-missing` (needs `pytest-cov`, not installed) |
| Lint | `ruff check .` — rule set and reasons in `ruff.toml`; CI pins the ruff release in `.github/workflows/rules.yml` |
| Auto-fix | `ruff check --fix .` — no `ruff format`: never adopted here, it would rewrite nearly every file |
| Type check | `mypy .claude/hooks tools` |
| Dependency audit | `pip-audit` (no third-party deps currently, so low-value until any are added) |
| Build | n/a — this repo ships as a template, not a package |

## Layout

| What | Where |
| --- | --- |
| Source | `.claude/hooks/`, `tools/` |
| Tests | `tests/hooks/`, `tests/tools/`, mirroring the source tree |
| Test file naming | `test_<module>.py` |
| Test function naming | `test_<behaviour>` — behaviour, not method name |

## Documentation standard

- Docstring style: **Google** (`Args:`, `Returns:`, `Raises:`)
- Rendering tool: none set up (no Sphinx) — not needed for internal tooling scripts
- Enforced by: `ruff` rule set `D` (pydocstyle), convention `google`, in CI. `D103` (missing
  function docstring) is off for tooling and tests, on for product code

## Contract comment syntax

```python
# @contract
# provides:   parse_token(raw: str) -> Token; raises TokenError on malformed input
# depends-on: src/crypto/verify.py#verify_signature
# consumers:  src/api/auth.py#require_user
# invariants: pure; never logs the raw token
# updated:    2026-08-19
```

Note: `.claude/hooks/_common.py` is explicitly exempt from `@contract` (tooling, not
project source) per its own header — this is intentional, not a gap.

## Security defaults

| Concern | Vetted choice |
| --- | --- |
| Password hashing | `argon2-cffi`, never `hashlib` directly |
| Tokens / JWT | `pyjwt` with an explicit algorithm allowlist |
| HTTP client | `httpx` with a timeout on every call |
| Input validation | `pydantic` at the process boundary |
| Secrets from environment | `os.environ["NAME"]` — fail loudly if missing |

None of these currently apply — the repo has no auth, network, or password code. Kept for
when a downstream project (or `T-0009` example project) needs them.

## Notes

- `ruff` replaces flake8, isort, pyupgrade and black in one tool — do not add those separately.
- Set `pytest` to `--strict-markers` and `-W error` so warnings cannot rot unnoticed, once a
  `pyproject.toml`/`pytest.ini` exists.
- Mutable default arguments are the classic Python trap. `None` plus an in-body default.
- Installed toolchain on 2026-12-27: `uv`, `pytest` 9.1.1, `ruff` 0.16.9, `mypy` 2.3.1 (clean).
  Not installed: `pytest-cov`, `pip-audit`.
