# Agent instructions

Read [CLAUDE.md](CLAUDE.md) for the working order and [the implementer rules](.claude/agents/implementer.md); both apply to every agent. Run the checks in its "Before pushing" section, including the style check.

The hooks in `.claude/settings.json` (`tooling/guards/auditor-guard.py`) run only in Claude Code. Under other agents nothing enforces read-only auditors; the maintainer's review does.

No agent reads, copies or asks for real prices, the price source's key, the results of real ideas or a portfolio: they sit in a folder outside the repository (`plan.md`, rules 4 and 5).
