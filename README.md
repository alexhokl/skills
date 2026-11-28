# skills

Agent skills and slash commands for Claude Code and other agents that read
`SKILL.md` skills.

## Layout

- `skills/<name>/SKILL.md` — one directory per skill, with any supporting
  files beside `SKILL.md`.
- `commands/<name>.md` — one file per slash command.

## Installing

Requires [Task](https://taskfile.dev) (`brew install go-task`).

```sh
task link    # symlink skills into ~/.agents/skills and ~/.claude/skills,
             # and commands into ~/.claude/commands
task unlink  # remove those symlinks
```

## Licence

[MIT](LICENSE)
