---
name: pdfcraft-cli
description: "Use when the user asks to inspect, render, extract text from, rotate, delete, move or insert pages of, combine, extract pages from, split, comment on, fill forms in, password-protect or set metadata of PDF files from the terminal, or to check PDFs for faux redactions, using the PdfCraft CLI (pdfcraft-cli)."
---

# Pre-requisites

- `pdfcraft-cli` from [PdfCraft](https://github.com/storytold/pdfcraft) 0.23+: `brew install pdfcraft-cli`, or `cargo install --locked --git https://github.com/storytold/pdfcraft pdfcraft-cli` (Rust 1.95+), or the Linux `.deb`/`.rpm` of a GitHub release, which installs `/usr/bin/pdfcraft-cli`. Not on crates.io: the crate named `pdfcraft` there is an unrelated project.
- `jq` to read the JSON it prints.

# Restrictions

- `info`, `text`, `render`, `check`, `audit`, `tools` and read-only `run` tools (`doc_open`, `doc_info`, `text_*`, `page_render`, listing tools) only read the input; `render` writes the image named by `--out`.
- `edit`, `combine`, `extract`, `split`, `batch` and `run` steps that save write files. Run them only after the user has approved the exact change and output path. Write to a new `--out` file or `--out-dir`, never over the input, unless the user asks to overwrite it.
- Pass `--root DIR` to `run` and `batch` so a script reads and writes only inside that directory.
- Do not start `pdfcraft-cli mcp` or drive the desktop app (`pdfcraft --control`, `pdfcraft-cli ui`) unless the user asks: both are opt-in, and `ui` needs the token file the app writes.
- Passwords given with `--password` or in `run` arguments end up in shell history; ask the user before putting one on a command line.

# Basics

`pdfcraft-cli --help` prints every command; `pdfcraft-cli <command> --help` the same text. Errors go to stderr as `pdfcraft-cli: <message>` with a non-zero exit. Page numbers start at 1.

| Command | What it does |
|---|---|
| `info <file.pdf> [--password PW]` | document summary as JSON: page count, metadata, encryption and permissions, fonts, fields, layers, attachments, declared PDF/A or PDF/UA level |
| `text <file.pdf> [--page N]` | text in reading order; pages separated by form feeds (`\f`) |
| `render <file.pdf> --page N [--dpi 96] --out x.png` | one page as `.png`, `.jpg`, `.tif` or `.pam` |
| `edit <in.pdf> --out out.pdf [--rotate 1,3:90] [--delete 2,4] [--move 5:1] [--insert-blank 1] [--title T] [--author A] [--full]` | page and metadata edits; options run in order, and each later page number refers to the document after the earlier options. Saves incrementally (original bytes kept) unless `--full` |
| `combine <a.pdf> <b.pdf> … --out combined.pdf` | merge; each file gets a bookmark with its own bookmarks nested under it |
| `extract <in.pdf> --pages 1,3,5-8 --out out.pdf` | copy pages and ranges, in the order given |
| `split <in.pdf> (--every N \| --before 3,7) [--out-dir DIR]` | split every N pages or before the listed pages |
| `audit <file.pdf> [--password PW]` | find faux redactions (text still under black boxes); exits non-zero when found |
| `check <files or dirs…> [--timeout 20] [--dpi 36] [--json out.json]` | robustness sweep: open and render every page of every file |
| `batch <files or dirs…> --steps convert,ocr,optimize --out-dir DIR [--recursive] [--root DIR] [--dry-run] …` | bulk convert (images to PDF), OCR and optimize; try `--dry-run` first |
| `tools` | every automation tool with its JSON Schema |
| `run <tool> [key=value …]` / `run --script steps.json [--root DIR] [--report]` | call automation tools (below) |

Links, named destinations, form fields, layers and attachments survive `combine`, `extract` and `split`.

# Inspecting

```bash
pdfcraft-cli info report.pdf | jq '{pages, title, author, encrypted, pdf_version}'
pdfcraft-cli text report.pdf --page 3
pdfcraft-cli text report.pdf | tr '\f' '\n'        # whole document
pdfcraft-cli render report.pdf --page 1 --dpi 150 --out page1.png
pdfcraft-cli audit redacted.pdf
```

Other top-level keys of `info`: `annotations`, `attachments`, `bookmarks`, `fields`, `acroform_fields`, `layers`, `links`, `page_labels`, `pdfa`, `pdfua`, `tagged`, `javascript`, `repairs`, `warnings`, `xfa`. `text` pads each line with spaces to the page width; strip trailing blanks with `sed 's/ *$//'`.

# Page edits, combine, extract and split

```bash
pdfcraft-cli edit in.pdf --rotate 1,2:90 --delete 5 --title "Q3 report" --out out.pdf
pdfcraft-cli combine report.pdf appendix.pdf --out combined.pdf
pdfcraft-cli extract report.pdf --pages 1,3,5-8 --out highlights.pdf
pdfcraft-cli split report.pdf --every 10 --out-dir parts/
pdfcraft-cli split report.pdf --before 4,9 --out-dir chapters/
```

# Automation tools (`run`)

Everything the desktop app's engine can do is a tool: open and inspect documents, render, find and extract text, page operations, bookmarks and page labels, comments (add, reply, restyle, delete; a highlight can target a phrase with `find`), form fields (list and fill), passwords and permissions, metadata, undo/redo, save, combine, extract and split. `tools` prints a JSON array of about 230 tools, each with `name`, `description` and `input_schema`. List them, then read a tool's schema before calling it:

```bash
pdfcraft-cli tools | jq -r '.[].name'
pdfcraft-cli tools | jq -r '.[] | select(.name | test("comment")) | .name'
pdfcraft-cli tools | jq '.[] | select(.name == "comment_add") | .input_schema'
```

Common names: `doc_open`, `doc_info`, `doc_save` (`path` to save elsewhere, `full` for a full rewrite), `doc_set_info`, `doc_protect` / `doc_unprotect`, `text_extract`, `text_find`, `page_rotate`, `page_delete`, `page_move`, `page_insert_blank`, `page_insert_file`, `page_extract`, `doc_combine`, `doc_split`, `bookmark_*`, `comment_list` / `comment_add` / `comment_reply` / `comment_delete`, `form_fields` / `form_fill` / `form_reset`, `redact_mark` / `redact_apply`, `edit_undo` / `edit_redo`.

Each `run` invocation is its own session, and most tools take `doc`, the integer id `doc_open` returns, so `run <tool> doc=1 …` on its own fails with "no open document". A single call works only for tools that take paths (`run doc_combine paths='["a.pdf","b.pdf"]' out=both.pdf --root .`). Arguments are `key=value`, and each value is parsed as JSON when it can be.

For anything on an open document, write a script: a JSON array of `{"tool": ..., "args": {...}}` steps sharing one session (the first `doc_open` gets id 1), a JSON array of `{"tool": ..., "args": {...}}`. Edits stay in memory until the save step; saving to the same file appends an incremental update and is atomic. Write the script outside the documents' folder and run it with `--root` (paths in the steps are relative to it) and `--report`, which prints `{"ok": …, "steps": [{"step", "tool", "status", "result" or error}]}`:

```json
[
  {"tool": "doc_open", "args": {"path": "contract.pdf"}},
  {"tool": "comment_add", "args": {"doc": 1, "page": 1, "type": "highlight", "find": "total due"}},
  {"tool": "doc_save", "args": {"doc": 1, "path": "contract_reviewed.pdf"}}
]
```

```bash
pdfcraft-cli run --script /tmp/steps.json --root ./work --report | jq '.steps[] | {step, tool, status}'
```

`comment_add` needs `doc`, `page` and `type`; with `find` it highlights that phrase on the page (`all: true` for every match). Check each tool's `required` list in its schema before writing a step.

# MCP server (opt-in)

`pdfcraft-cli mcp` serves the same tools to an MCP client over stdin/stdout; it opens no port and runs only while the client keeps it. Register it with the executable's absolute path, confined to folders:

```json
{ "mcpServers": { "pdfcraft": { "command": "/absolute/path/to/pdfcraft-cli", "args": ["mcp", "--headless", "--compact", "--automation-read-root", "/path/to/pdfs", "--automation-write-root", "/path/to/pdfs/out"] } } }
```

`--compact` lists about ten core tools plus `tool_search` and `tool_call`, which reach the rest. Without `--headless` it drives the open PdfCraft window when the app allows agents (Preferences › AI Integrations).
