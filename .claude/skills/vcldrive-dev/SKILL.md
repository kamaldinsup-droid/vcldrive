---
name: vcldrive-dev
description: >-
  Work with the vcldrive repository — understand its structure, run the test
  suite locally, add new control wrappers or backends, update the README, check
  for errors (tests + strict types), and publish a release to GitHub and PyPI.
  Use whenever developing, debugging, documenting, or releasing vcldrive.
---

# vcldrive-dev

vcldrive is a Python library that drives legacy Delphi/VCL + DevExpress Windows
desktop apps by relative control order, with write-and-read-back verification.
This skill lets Claude Code pick up the project in a fresh environment and work
on it the same way the author does.

## Repository layout

```
vcldrive/
├── src/vcldrive/
│   ├── geometry.py      # Rect + reading-order sort (pure logic)
│   ├── mapping.py       # map_roles, row-cluster detection (pure logic)
│   ├── verify.py        # write → read-back → retry (pure logic)
│   ├── dialogs.py       # modal/validation-dialog matching (pure logic)
│   ├── controls.py      # ComboBox / NumericEdit / Button wrappers
│   ├── keys.py          # win32 key events (cxCalcEdit commit, F4 dropdown)
│   ├── forms.py         # Form.connect facade
│   ├── protocols.py     # ControlHandle protocol (bring-your-own backend)
│   └── backends/
│       └── pywinauto_backend.py   # win32 backend (lazy import)
├── tests/               # 15 unit tests on in-memory fakes — run on any OS
├── examples/erp_accessory_form.py # runnable anonymised ERP walkthrough
├── .github/workflows/ci.yml       # pytest matrix + strict mypy
├── pyproject.toml       # PEP 621, src-layout, MIT, strict mypy
└── README.md
```

The **pure-logic core** (geometry, mapping, verify, dialogs) has no runtime
dependencies and imports on any OS, so it is fully unit-tested in CI without a
desktop. The **win32 layer** (keys, backends) is an optional `[win32]` extra.

## Set up and run locally

```bash
# from the repo root
python -m pip install -e ".[dev]"   # editable install + pytest, mypy
python -m pytest -q                 # expect: 15 passed
```

To actually drive a Windows app, install the backend too:
`python -m pip install -e ".[win32]"` (pulls pywinauto + pywin32; Windows only).

## Check for errors before any commit

Two gates, both must be green — CI runs the same two:

```bash
python -m pytest -q            # all tests pass
python -m mypy src/vcldrive    # Success: no issues found
```

If mypy complains about `win32api` / `win32con` / `pywinauto`, that is the
expected stub-less FFI boundary — it is already exempted via
`[[tool.mypy.overrides]]` in `pyproject.toml` and typed as `Any`. Do **not**
relax `strict = true` for the pure-logic core.

## Make changes

- **New control wrapper** (e.g. a date editor): add a class in `controls.py`
  that talks to the `ControlHandle` protocol, plus a unit test in
  `tests/` using the in-memory fake from `tests/conftest.py`.
- **New backend** (e.g. UIAutomation): implement the small `ControlHandle`
  protocol from `protocols.py` in `src/vcldrive/backends/` and import it lazily
  so the core stays importable without it.
- Keep every new piece of logic covered by a test; the fakes make this cheap.

## Update the README

The README follows the Google technical-writing style: present tense, short
sentences, "Why this exists" → "What it gives you" → Quickstart → How it works.
Match that structure when documenting a new capability, and update the
`## What it gives you` table.

## Publish a release

1. Bump `version` in `pyproject.toml` and add a `CHANGELOG.md` entry.
2. `python -m build` then `python -m twine check dist/*`.
3. `python -m twine upload dist/*` (token in `~/.pypirc`, project-scoped).
4. `git tag -a vX.Y.Z -m "vcldrive X.Y.Z" && git push --follow-tags`.
5. Create a GitHub Release from the tag with install + highlights notes.

Repo: https://github.com/kamaldinsup-droid/vcldrive ·
PyPI: https://pypi.org/project/vcldrive/
