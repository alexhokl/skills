# AGENTS.md

This repository is a public collection of agent skills and slash commands.
It is not a buildable project and has no tests.

## Public repository

Everything here is published under the MIT licence. Never add credentials,
API keys, internal hostnames or IP addresses, employer-specific details,
mailbox addresses or other personal data. A skill that
needs any of these does not belong in this repository.

## Layout

- `skills/` — one directory per skill, each containing a `SKILL.md`. Skill
  names are kebab-case (e.g. `convert-csv-to-json`).
- `SKILL.md` front matter has `name` (must equal the directory name) and a
  quoted one-line `description`.
- Supporting files sit beside `SKILL.md` and are referenced from it by
  relative path, e.g. `queries/*.sql`, `scripts/*.sh`, `scripts/*.py`.
  Supporting file names are snake_case.
- `commands/` — slash commands, one `*.md` file per command. Helper scripts
  sit in `commands/scripts/`, named after their command.
- `commands/.gitkeep` keeps the directory in git while it is empty.

## SKILL.md structure

Use these sections: `# Pre-requisites` (CLI tools with `brew install`
hints, authentication needs), `# Restrictions`, `# Basics`, then usage and
catalogue sections.

When adding a query or script, also list it in the skill's `SKILL.md`
catalogue so the agent can find it.

When adding, renaming or removing a skill or command, update the list in
`README.md`.

## Safety rules

- State in `# Restrictions` whether a skill is read-only or what it writes.
  A skill that creates, modifies or deletes anything must do so only after
  the user has approved the exact change.
- Reads of logs or other unbounded sources must be bounded (limit and time
  range).

## Installing

- `task link` symlinks every directory under `skills/` containing a
  `SKILL.md` into `~/.agents/skills` and `~/.claude/skills`, and every
  `commands/*.md` (except `README.md`) into `~/.claude/commands`;
  `task unlink` removes only the symlinks pointing into this repository.
  Commands are skipped while `~/.claude/commands` is itself a symlink.
- This repository does not link `commands/` as
  `~/.config/opencode/commands`, since another repository owns that symlink.
- Run `task link` after adding a skill or command.

## Commits

Past-tense subject naming the skill or command, e.g. `Added skill
<name>`, `Updated skill <name>` or `Added command <name>`.
