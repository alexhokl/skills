---
name: convert-image-with-granite-docling
description: "Use when the user asks to convert an image (png, jpg, jpeg, webp, tiff, bmp) of a document page, screenshot or scan to a Markdown or HTML file locally with the MLX model ibm-granite/granite-docling-v2-2b-mlx. Does not use lit (liteparse)."
---

# Pre-requisites

- Apple Silicon Mac (MLX).
- `uv` (`brew install uv`). `scripts/convert_image.py` declares its
  dependencies inline (`mlx-vlm>=0.8.1`, `pillow`, `docling-core`), so
  `uv run --script` builds an isolated environment; nothing else to install.
- The first run downloads the packages and the model (about 3 GB) from
  Hugging Face, which can take several minutes. Later runs take a few
  seconds per image.

# Restrictions

- Never use `lit` (liteparse) or the `liteparse` skill for this task, not
  even to check or fill in the output. The conversion is done only by
  `scripts/convert_image.py` with the granite-docling model.
- Writes only the output files (`<stem>.md`, `<stem>.html`, and
  `<stem>.doclang` with `--keep-doclang`). Never modifies, moves or deletes
  the input images.
- Never overwrite an existing output without asking the user; pass
  `--force` only after they agree.
- Network access is limited to the package and model downloads.

# Basics

Run from this skill's directory, or give the script's absolute path:

```sh
uv run --script scripts/convert_image.py <image>... \
  [--format md|html|both] [--output-dir <dir>] \
  [--task "<doclang>"] [--keep-doclang] [--force]
```

- Default format `md`; outputs go beside each image as `<stem>.md` /
  `<stem>.html`, with spaces in the stem replaced by `_`
  (`report page.png` → `report_page.md`).
- `--output-dir` writes all outputs into one directory (created if missing).
- The model is loaded once, so pass several images in one call.
- Output paths are printed on stdout, progress on stderr.
- Exit status 1 if an input is missing, an output already exists (without
  `--force`), or the model recognised nothing in an image (warning names it).

How it works: the model turns the image into DocLang markup (the successor
of DocTags) with greedy decoding (`max_tokens` 16384), and docling-core's
`DocLangDocDeserializer` converts that into a `DoclingDocument`, saved with
`save_as_markdown` / `save_as_html`.

## Task prompts (`--task`)

The model does not follow free-form instructions. Use one of these, with
this exact spacing:

| Prompt | Result |
| --- | --- |
| `<doclang>` | Full page (default) |
| `<doclang> [<table>]` | Tables only |
| `<doclang> [<formula>]` | Formulas only |
| `<doclang> [<code>]` | Code blocks only |
| `<doclang> [<ocr>]` | Plain text recognition |
| `<doclang> [<detailed>]` | Full page plus picture descriptions |

Tasks combine as a comma-separated list, e.g. `<doclang> [<table>, <formula>]`.

# Workflow

1. Images: use the paths from the prompt. If none are given, list the images
   in the current directory (not recursive):

   ```sh
   fd --max-depth 1 --type f -e png -e jpg -e jpeg -e webp -e tif -e tiff -e bmp . .
   ```

   and ask which to convert. A PDF is not an image: say so and ask the user
   to export its pages as images first.
2. Format: `md` unless the user asks for HTML (`html`) or both (`both`).
3. Outputs: check whether the target files exist; if so, ask before
   rerunning with `--force`.
4. Run the script with a long timeout (up to 10 minutes; the first run
   downloads the model). Run it in the background for many images.
5. Reply with the output paths and a short excerpt of the Markdown (or of
   the HTML body).

# Catalogue

- `scripts/convert_image.py` — converts one or more images to Markdown
  and/or HTML with `ibm-granite/granite-docling-v2-2b-mlx`
  (`--model` takes another MLX model id or local path).
