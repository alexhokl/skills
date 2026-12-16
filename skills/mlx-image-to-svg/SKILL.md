---
name: mlx-image-to-svg
description: "Converting a raster image (png, jpg, webp) such as a diagram, logo, chart or photo to SVG locally on an Apple Silicon Mac with the Unlimited-SVG MLX model, then checking and correcting the result against the image"
---

# Pre-requisites

- Apple Silicon Mac. The 8-bit model peaks at about 6 GB of memory.
- `uv` (`brew install uv`), which supplies `mlx-vlm` and `pillow` per run.
- `hf` (`uv tool install huggingface_hub`). No account is needed.
- `rsvg-convert` (`brew install librsvg`) and `magick`
  (`brew install imagemagick`) for checking the result.

# Restrictions

- The image is processed on this machine and is only read, never changed.
- Generate into a temporary directory. The only file written elsewhere is the
  final SVG; ask before overwriting an existing one.
- Tell the user before the first download of a model (3.9 GB for 8-bit).
- The conversion runs `unlimited_svg_mlx.py` from the model repository.
  Read that script before running a model or revision other than the pinned
  one below.

# Basics

The model ([baidu/Unlimited-SVG](https://huggingface.co/baidu/Unlimited-SVG))
redraws the image as SVG code with real shapes and `<text>`. It is not a
tracer, so its output is a draft: labels can be misspelt and parts misplaced
while the file is still valid XML.

Look for the source first. If a diagram's Mermaid, D2, Graphviz or draw.io
file sits beside the image, offer to render that to SVG instead, since it is
exact. If the user still wants the image converted, use the source to check
labels, colours and connections.

| Model | Size | Use |
| --- | --- | --- |
| `Xylolabs/Unlimited-SVG-MLX-8bit` | 3.9 GB | default |
| `Xylolabs/Unlimited-SVG-MLX-4bit` | 2.7 GB | low memory or disk |
| `Xylolabs/Unlimited-SVG-MLX-bf16` | 6.7 GB | unquantised |

| Temperature | Image |
| --- | --- |
| `0` | diagrams, logos, charts, CAD (repeatable output) |
| `0.6` | photos |

# Workflow

1. **Generate** the draft. Use a 10-minute timeout, or run it in the
   background when the model is not cached yet.

   ```sh
   image="<absolute path of image>"
   work="$(mktemp -d)"   # or the session's scratch directory
   model_path="$(hf download Xylolabs/Unlimited-SVG-MLX-8bit \
     --revision 8b2070016490c40f2ac564fea9228ffee93cbe69 --quiet | tail -n 1)"
   uv run --no-project --quiet --with mlx-vlm==0.8.1 --with pillow \
     python -I "$model_path/unlimited_svg_mlx.py" "$image" \
     --model "$model_path" --temperature 0 --out "$work/draft.svg"
   echo "$work"
   ```

   - Keep `--model`: without it the script looks for the weights in the
     wrong directory of the Hugging Face cache.
   - Keep `mlx-vlm==0.8.1`, the version the script patches.
   - The raw model text is saved beside the draft as `draft.txt`.
     `Incomplete SVG` means generation hit `--max-tokens` (default 30000);
     the image is probably too detailed for this model.

2. **Compare** the draft with the image. Render it, then view both files.

   ```sh
   rsvg-convert "$work/draft.svg" -o "$work/draft.png"
   ```

   Done when every label, shape, colour, line and arrowhead in the image has
   been checked against the draft.

3. **Correct** the draft by editing the SVG.

   - Padding: the script pads the image to a square with grey bars, so a
     non-square image comes back on a square canvas (e.g. 1024 x 1024). For
     an image of W x H on a canvas of side S, the scale is
     `k = max(W, H) / S`, with bars of `(S - W / k) / 2` at the left and
     right and `(S - H / k) / 2` at the top and bottom. Crop with
     `viewBox="<left bar> <top bar> <W / k> <H / k>"`, set `width="W"
     height="H"`, and delete any grey background shape.
   - Arrows: these are the weakest part. When arrowheads are scattered or
     lines stop short, replace them with stroked `<path>` elements that share
     one `<marker>` (`orient="auto-start-reverse"` serves both ends). Take
     the coordinates from the image's pixels.
   - Colours: sample exact values with
     `magick "$image" -format '%[hex:p{X,Y}]' info:`.
   - Text: fix the wording, remove `textLength` if it distorts the letters,
     and end `font-family` with a generic family.
   - Names: the model invents `id` values; rename the misleading ones.

4. **Verify** the corrected file at the size of the image.

   ```sh
   xmllint --noout "$work/draft.svg"
   grep -cE '<image|foreignObject' "$work/draft.svg"   # expect 0
   size="$(magick identify -format '%w %h' "$image")"
   rsvg-convert -w "${size% *}" -h "${size#* }" "$work/draft.svg" -o "$work/check.png"
   magick "$image" "$work/check.png" -compose difference -composite \
     -negate "$work/diff.png"
   ```

   View `diff.png`: white means identical. For a diagram or logo, done when
   only thin edge outlines remain. For a photo, judge by eye, as the SVG is a
   simplification.

5. **Save** to the path the user gave, otherwise beside the image as
   `<image name without extension>.svg`. Report the path, what was corrected
   by hand and any remaining difference.
