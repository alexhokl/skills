# skills

Agent skills and slash commands for Claude Code and other agents that read
`SKILL.md` skills.

## Skills

- [`create-annotated-japanese-sentences`](skills/create-annotated-japanese-sentences/SKILL.md)
  — turns Japanese sentences into a self-contained HTML page with
  colour-coded word types, furigana, per-word English glosses, a translation
  and read-aloud buttons; can also annotate many Markdown files in bulk.
- [`hkt-date-range`](skills/hkt-date-range/SKILL.md) — gives the current
  bi-weekly reporting window in Hong Kong Time: the 14 days ending at the
  most recent Monday midnight.
- [`hopenpgp-tools`](skills/hopenpgp-tools/SKILL.md) — lints OpenPGP keys
  for best practices, dumps packets, queries keyrings, fetches keys over WKD
  or HKP, and signs, verifies, encrypts or decrypts with the `hop` SOP CLI.
- [`kiwix-tools`](skills/kiwix-tools/SKILL.md) — finds and downloads ZIM
  files (offline Wikipedia and more) from the Kiwix catalog, searches and
  reads their articles through `kiwix-serve`'s HTTP API, and manages Kiwix
  library XML files.
- [`mlx-image-to-svg`](skills/mlx-image-to-svg/SKILL.md) — converts an image
  (diagram, logo, chart or photo) to SVG locally on Apple Silicon with the
  [Unlimited-SVG](https://huggingface.co/baidu/Unlimited-SVG) MLX model, then
  checks and corrects the result against the image.
- [`pdfcraft-cli`](skills/pdfcraft-cli/SKILL.md) — inspects, renders and
  extracts text from PDFs, edits pages and metadata, combines, extracts and
  splits documents, and runs PdfCraft's automation tools (comments, forms,
  passwords) with the `pdfcraft-cli` command of
  [PdfCraft](https://github.com/storytold/pdfcraft).
- [`weather-wttr`](skills/weather-wttr/SKILL.md) — answers weather questions
  (current conditions, forecasts, rain chance, sunrise/sunset, moon phase)
  with `curl` from [wttr.in](https://github.com/chubin/wttr.in).

## Commands

None yet.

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
