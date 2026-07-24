#!/usr/bin/env python3
"""Deterministically composite an approved RGBA product packshot over an environment."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageFilter


def normalized(value: str) -> float:
    result = float(value)
    if not 0 <= result <= 1:
        raise argparse.ArgumentTypeError("expected a normalized value from 0 to 1")
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--background", required=True, type=Path)
    parser.add_argument("--product", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--layer-output", type=Path)
    parser.add_argument("--x", required=True, type=normalized)
    parser.add_argument("--y", required=True, type=normalized)
    parser.add_argument("--width", required=True, type=normalized)
    parser.add_argument("--anchor", choices=("center", "bottom-center"), default="center")
    parser.add_argument("--shadow-opacity", type=float, default=0.0)
    parser.add_argument("--shadow-blur", type=float, default=14.0)
    parser.add_argument("--allow-opaque", action="store_true")
    parser.add_argument("--allow-clipping", action="store_true")
    args = parser.parse_args()

    background = Image.open(args.background).convert("RGBA")
    source = Image.open(args.product).convert("RGBA")
    alpha = source.getchannel("A")
    if alpha.getextrema() == (255, 255) and not args.allow_opaque:
        raise SystemExit("Product has no transparency; prepare an approved cutout or pass --allow-opaque")

    target_width = max(1, round(background.width * args.width))
    target_height = max(1, round(source.height * target_width / source.width))
    product = source.resize((target_width, target_height), Image.Resampling.LANCZOS)

    cx = round(background.width * args.x)
    cy = round(background.height * args.y)
    left = cx - target_width // 2
    top = cy - target_height // 2 if args.anchor == "center" else cy - target_height
    right = left + target_width
    bottom = top + target_height
    if not args.allow_clipping and (
        left < 0 or top < 0 or right > background.width or bottom > background.height
    ):
        raise SystemExit(
            "Product would be clipped by the canvas; adjust x/y/width or pass --allow-clipping"
        )

    layer = Image.new("RGBA", background.size, (0, 0, 0, 0))
    layer.alpha_composite(product, (left, top))

    composite = background.copy()
    if args.shadow_opacity > 0:
        opacity = max(0, min(255, round(255 * args.shadow_opacity)))
        product_alpha = product.getchannel("A")
        shadow_mask = Image.new("L", product.size, 0)
        shadow_mask.paste(product_alpha)
        shadow_mask = shadow_mask.filter(ImageFilter.GaussianBlur(args.shadow_blur))
        shadow = Image.new("RGBA", background.size, (0, 0, 0, 0))
        shadow_patch = Image.new("RGBA", product.size, (0, 0, 0, opacity))
        shadow_patch.putalpha(shadow_mask.point(lambda p: p * opacity // 255))
        shadow.alpha_composite(shadow_patch, (left + 4, top + 8))
        composite = Image.alpha_composite(composite, shadow)

    composite = Image.alpha_composite(composite, layer)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    composite.save(args.output)
    if args.layer_output:
        args.layer_output.parent.mkdir(parents=True, exist_ok=True)
        layer.save(args.layer_output)

    print(
        f"output={args.output} layer={args.layer_output or '-'} "
        f"bbox={left},{top},{right},{bottom}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
