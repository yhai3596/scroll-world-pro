#!/usr/bin/env python3
"""Compare a deterministic product layer with its canonical source and optionally OCR it."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageStat


def trim(image: Image.Image) -> Image.Image:
    rgba = image.convert("RGBA")
    bbox = rgba.getchannel("A").getbbox()
    if not bbox:
        raise ValueError("image has no visible alpha pixels")
    return rgba.crop(bbox)


def fit(image: Image.Image, size: int = 512) -> Image.Image:
    result = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    scale = min(size / image.width, size / image.height)
    resized = image.resize(
        (max(1, round(image.width * scale)), max(1, round(image.height * scale))),
        Image.Resampling.LANCZOS,
    )
    result.alpha_composite(resized, ((size - resized.width) // 2, (size - resized.height) // 2))
    return result


def alpha_iou(a: Image.Image, b: Image.Image) -> float:
    ma = a.getchannel("A").point(lambda p: 255 if p >= 16 else 0)
    mb = b.getchannel("A").point(lambda p: 255 if p >= 16 else 0)
    intersection = ImageChops.multiply(ma, mb)
    union = ImageChops.lighter(ma, mb)
    union_count = sum(union.histogram()[1:])
    if not union_count:
        return 0.0
    return sum(intersection.histogram()[1:]) / union_count


def rgb_mae(a: Image.Image, b: Image.Image) -> float:
    diff = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
    return sum(ImageStat.Stat(diff).mean) / 3


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", "", value).casefold()


def ocr_status(candidate: Image.Image, approved_path: Path | None) -> dict:
    if approved_path is None:
        return {"status": "not_required"}
    if not shutil.which("tesseract"):
        return {"status": "manual_required", "reason": "tesseract not installed"}

    approved = approved_path.read_text().strip()
    with tempfile.TemporaryDirectory() as tmp:
        image_path = Path(tmp) / "candidate.png"
        candidate.convert("RGB").save(image_path)
        proc = subprocess.run(
            ["tesseract", str(image_path), "stdout", "--psm", "6"],
            text=True,
            capture_output=True,
            check=False,
        )
    if proc.returncode != 0:
        return {"status": "manual_required", "reason": proc.stderr.strip()}
    recognized = proc.stdout.strip()
    expected_norm = normalize_text(approved)
    recognized_norm = normalize_text(recognized)
    passed = bool(expected_norm) and expected_norm in recognized_norm
    return {
        "status": "pass" if passed else "fail",
        "approved": approved,
        "recognized": recognized,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--approved-text", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--min-alpha-iou", type=float, default=0.95)
    parser.add_argument("--max-aspect-error", type=float, default=0.02)
    parser.add_argument("--max-rgb-mae", type=float, default=8.0)
    args = parser.parse_args()

    reference_raw = trim(Image.open(args.reference))
    candidate_raw = trim(Image.open(args.candidate))
    reference = fit(reference_raw)
    candidate = fit(candidate_raw)

    aspect_reference = reference_raw.width / reference_raw.height
    aspect_candidate = candidate_raw.width / candidate_raw.height
    aspect_error = abs(aspect_candidate / aspect_reference - 1)
    iou = alpha_iou(reference, candidate)
    mae = rgb_mae(reference, candidate)
    ocr = ocr_status(candidate_raw, args.approved_text)

    checks = {
        "aspect_ratio": {
            "value": aspect_error,
            "threshold": args.max_aspect_error,
            "pass": aspect_error <= args.max_aspect_error,
        },
        "alpha_iou": {
            "value": iou,
            "threshold": args.min_alpha_iou,
            "pass": iou >= args.min_alpha_iou,
        },
        "rgb_mae": {
            "value": mae,
            "threshold": args.max_rgb_mae,
            "pass": mae <= args.max_rgb_mae,
        },
        "packaging_text": ocr,
    }
    automatic_pass = all(
        checks[name]["pass"] for name in ("aspect_ratio", "alpha_iou", "rgb_mae")
    )
    text_pass = ocr["status"] in {"not_required", "pass"}
    status = "pass" if automatic_pass and text_pass else (
        "manual_required" if automatic_pass and ocr["status"] == "manual_required" else "fail"
    )
    report = {
        "status": status,
        "reference": str(args.reference.resolve()),
        "candidate": str(args.candidate.resolve()),
        "checks": checks,
    }
    output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(output)
    print(output, end="")
    return 0 if status == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
