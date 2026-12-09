# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "mlx-vlm>=0.8.1",
#     "pillow",
#     "docling-core",
# ]
# ///
"""Convert images to Markdown and/or HTML with granite-docling (MLX).

The model reads an image and writes DocLang markup; docling-core turns that
markup into Markdown or HTML. Run with `uv run --script convert_image.py ...`
so uv builds an isolated environment from the dependencies above.
"""

import argparse
import re
import sys
from pathlib import Path

DEFAULT_MODEL = "ibm-granite/granite-docling-v2-2b-mlx"
DEFAULT_TASK = "<doclang>"
# DocLang output of an image with no recognisable content.
EMPTY_DOCLANG = re.compile(r"^\s*<doclang>\s*</doclang>\s*$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert images to Markdown/HTML with granite-docling (MLX)."
    )
    parser.add_argument("images", nargs="+", type=Path, help="image files")
    parser.add_argument(
        "--format",
        choices=["md", "html", "both"],
        default="md",
        help="output format (default: md)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="directory for outputs (default: beside each image)",
    )
    parser.add_argument(
        "--task",
        default=DEFAULT_TASK,
        help='prompt, e.g. "<doclang> [<table>]" (default: <doclang>)',
    )
    parser.add_argument("--model", default=DEFAULT_MODEL, help="model id or path")
    parser.add_argument(
        "--max-tokens", type=int, default=16384, help="generation limit"
    )
    parser.add_argument(
        "--keep-doclang",
        action="store_true",
        help="also write the raw model output as <stem>.doclang",
    )
    parser.add_argument(
        "--force", action="store_true", help="overwrite existing output files"
    )
    return parser.parse_args()


def output_paths(image: Path, args: argparse.Namespace) -> dict[str, Path]:
    """Map each requested extension to its output path."""
    directory = args.output_dir or image.parent
    # File names use `_` in place of spaces.
    stem = image.stem.replace(" ", "_")
    extensions = {"md": ["md"], "html": ["html"], "both": ["md", "html"]}[args.format]
    if args.keep_doclang:
        extensions.append("doclang")
    return {ext: directory / f"{stem}.{ext}" for ext in extensions}


def main() -> int:
    args = parse_args()

    # Check every input and output before loading the (large) model.
    plan: list[tuple[Path, dict[str, Path]]] = []
    for image in args.images:
        if not image.is_file():
            print(f"error: not a file: {image}", file=sys.stderr)
            return 1
        paths = output_paths(image, args)
        existing = [p for p in paths.values() if p.exists()]
        if existing and not args.force:
            names = ", ".join(str(p) for p in existing)
            print(f"error: output exists (use --force): {names}", file=sys.stderr)
            return 1
        plan.append((image, paths))
    if args.output_dir:
        args.output_dir.mkdir(parents=True, exist_ok=True)

    # Imported here so `--help` and argument errors stay fast.
    from docling_core.transforms.deserializer.doclang import DocLangDocDeserializer
    from mlx_vlm import generate, load
    from mlx_vlm.prompt_utils import apply_chat_template

    print(f"loading {args.model} ...", file=sys.stderr)
    model, processor = load(args.model)
    prompt = apply_chat_template(processor, model.config, args.task, num_images=1)

    failures = 0
    for image, paths in plan:
        print(f"converting {image} ...", file=sys.stderr)
        # Greedy decoding, as recommended on the model card.
        result = generate(
            model,
            processor,
            prompt,
            image=[str(image)],
            max_tokens=args.max_tokens,
            temperature=0.0,
            verbose=False,
        )
        doclang = result.text

        if "doclang" in paths:
            paths["doclang"].write_text(doclang, encoding="utf-8")
        if EMPTY_DOCLANG.match(doclang):
            print(f"warning: no content recognised in {image}", file=sys.stderr)
            failures += 1
            continue

        document = DocLangDocDeserializer().deserialize_str(doclang)
        if "md" in paths:
            document.save_as_markdown(paths["md"])
        if "html" in paths:
            document.save_as_html(paths["html"])
        for path in paths.values():
            print(path)

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
