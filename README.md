# Trading workflow

A small app that tests trading ideas and gives each an honest verdict. The goal is to find out
whether the workflow works, not to earn money: it is given ideas whose answer is already known, on
invented prices, and must get them right. [`plan.md`](plan.md) says what is built and why.

Nothing of the app exists yet. The day specs in [`specs/`](specs/) describe Days 1 to 8, up to the
plan's main stopping point.

## What is never in this repository

Real prices, the price source's key, the results of real ideas and a portfolio stay in a folder
outside the repository, on the maintainer's computer (`plan.md`, rules 4 and 5). The code, the plan
and invented prices are here.

## The workflow files

The app is built one day spec at a time by
[agentic-workflow-driver](https://github.com/Yusuprozimemet/agentic-workflow-driver), one pull
request per step. The rules and checks it runs on (`tooling/`, `dashboard/`, `specs/`, `docs/`,
`.claude/`, `.github/`, `CLAUDE.md`, `AGENTS.md`) started as a copy of the
[agentic-workflow-kit](https://github.com/Yusuprozimemet/agentic-workflow-kit) at its tag
`kit-v3.1`, set up here for Python. [`specs/README.md`](specs/README.md) has the workflow's rules.

- **Tests:** `python -m unittest discover -s tests`, on Python 3.12 with `numpy`
  (`python -m pip install -r requirements.txt`). CI runs the same command.
- **Style:** `ruff check . && ruff format --check .`, check-only.
- **Test count:** a pull request that leaves fewer tests than it found fails "Frozen files stay
  unedited" (`test_count` in `dashboard/config.json`).
- **GitHub's settings:** `python tooling/start/setup-check.py` reports what they still lack, one
  line per item, `ok` or `FAIL`.
