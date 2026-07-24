#!/usr/bin/env python3
"""Build a bounded labelled contact sheet for visual QA."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", nargs="+", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--columns", type=int, default=3)
    parser.add_argument("--max-width", type=int, default=1024)
    parser.add_argument("--thumb-width", type=int, default=300)
    parser.add_argument("--thumb-height", type=int, default=190)
    parser.add_argument("--label-height", type=int, default=28)
    parser.add_argument("--quality", type=int, default=86)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.columns < 1:
        raise SystemExit("--columns must be at least 1")
    if args.max_width < 256:
        raise SystemExit("--max-width must be at least 256")
    if not args.images:
        raise SystemExit("no images supplied")

    missing = [str(path) for path in args.images if not path.is_file()]
    if missing:
        raise SystemExit(f"missing images: {', '.join(missing)}")

    gap = 12
    usable_width = args.max_width - gap * (args.columns + 1)
    cell_width = min(args.thumb_width, usable_width // args.columns)
    if cell_width < 64:
        raise SystemExit("too many columns for --max-width")
    scale = cell_width / args.thumb_width
    thumb_height = max(64, round(args.thumb_height * scale))
    label_height = max(20, round(args.label_height * scale))
    rows = math.ceil(len(args.images) / args.columns)
    sheet_width = gap + args.columns * (cell_width + gap)
    sheet_height = gap + rows * (thumb_height + label_height + gap)

    sheet = Image.new("RGB", (sheet_width, sheet_height), "#111318")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    for index, path in enumerate(args.images):
        row, column = divmod(index, args.columns)
        x = gap + column * (cell_width + gap)
        y = gap + row * (thumb_height + label_height + gap)
        with Image.open(path) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
            fitted = ImageOps.contain(
                image,
                (cell_width, thumb_height),
                method=Image.Resampling.LANCZOS,
            )
        tile = Image.new("RGB", (cell_width, thumb_height), "#20242c")
        tile.paste(
            fitted,
            ((cell_width - fitted.width) // 2, (thumb_height - fitted.height) // 2),
        )
        sheet.paste(tile, (x, y))
        label = path.name
        if len(label) > 42:
            label = f"{label[:19]}…{label[-20:]}"
        draw.text((x + 4, y + thumb_height + 6), label, fill="#f4f6f8", font=font)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    suffix = args.output.suffix.lower()
    if suffix in {".jpg", ".jpeg"}:
        sheet.save(args.output, quality=args.quality, optimize=True)
    elif suffix == ".webp":
        sheet.save(args.output, quality=args.quality, method=6)
    else:
        sheet.save(args.output, optimize=True)
    print(
        f"{args.output} images={len(args.images)} size={sheet.width}x{sheet.height}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
