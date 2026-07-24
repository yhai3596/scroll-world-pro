#!/usr/bin/env python3
"""Validate a Scroll World Pro product manifest and its referenced source files."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

try:
    from PIL import Image
except ImportError:  # Report a useful error instead of crashing during import.
    Image = None


ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
FIDELITY = {"F0", "F1", "F2", "F3"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_file(path: Path) -> dict[str, Any]:
    result: dict[str, Any] = {
        "path": str(path),
        "exists": path.is_file(),
    }
    if not path.is_file():
        return result
    result["bytes"] = path.stat().st_size
    result["sha256"] = sha256(path)
    if Image is not None:
        try:
            with Image.open(path) as image:
                result["width"] = image.width
                result["height"] = image.height
                result["mode"] = image.mode
                result["has_alpha"] = "A" in image.getbands()
        except Exception:
            pass
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    manifest_path = args.manifest.resolve()
    base = manifest_path.parent
    data = json.loads(manifest_path.read_text())
    errors: list[str] = []
    warnings: list[str] = []
    files: list[dict[str, Any]] = []

    project = data.get("project", {})
    if not project.get("name"):
        errors.append("project.name is required")
    if project.get("rights_confirmed") is not True:
        errors.append("project.rights_confirmed must be true before F2/F3 production")

    products = data.get("products")
    if not isinstance(products, list) or not products:
        errors.append("products must contain at least one product")
        products = []

    seen: set[str] = set()
    for index, product in enumerate(products):
        prefix = f"products[{index}]"
        product_id = product.get("product_id", "")
        fidelity = product.get("fidelity")
        if not ID_RE.match(product_id):
            errors.append(f"{prefix}.product_id must be lowercase hyphen-case")
        if product_id in seen:
            errors.append(f"duplicate product_id: {product_id}")
        seen.add(product_id)
        if not product.get("display_name"):
            errors.append(f"{prefix}.display_name is required")
        if not product.get("version"):
            errors.append(f"{prefix}.version is required")
        if fidelity not in FIDELITY:
            errors.append(f"{prefix}.fidelity must be F0, F1, F2, or F3")

        canonical = product.get("canonical") or {}
        brand_assets = product.get("brand_assets") or {}
        front = canonical.get("front")
        model_3d = canonical.get("model_3d")

        if fidelity in {"F2", "F3"} and not (front or model_3d):
            errors.append(f"{prefix} {fidelity} requires canonical.front or canonical.model_3d")
        if fidelity == "F3" and not front and not model_3d:
            errors.append(f"{prefix} F3 has no usable deterministic product source")

        protected = {str(x).lower() for x in product.get("must_preserve", [])}
        if "logo" in protected and not brand_assets.get("logo"):
            errors.append(f"{prefix} protects logo but brand_assets.logo is missing")
        if "packaging text" in protected and not (
            brand_assets.get("approved_text") or brand_assets.get("label_artwork")
        ):
            errors.append(
                f"{prefix} protects packaging text but approved_text/label_artwork is missing"
            )

        referenced: list[tuple[str, str]] = []
        for group_name, group in (("canonical", canonical), ("brand_assets", brand_assets)):
            for key, value in group.items():
                if isinstance(value, str) and value:
                    referenced.append((f"{prefix}.{group_name}.{key}", value))

        for field, relative in referenced:
            path = (base / relative).resolve()
            info = inspect_file(path)
            info["field"] = field
            files.append(info)
            if not info["exists"]:
                errors.append(f"{field} does not exist: {relative}")
                continue
            if field.endswith("canonical.front") and Image is not None:
                if info.get("width") and max(info["width"], info["height"]) < 2000:
                    warnings.append(f"{field} long edge is below 2000 px")
                if info.get("has_alpha") is False:
                    warnings.append(f"{field} has no alpha channel; deterministic knockout required")

        dimensions = product.get("dimensions_mm") or {}
        if fidelity == "F3" and not any(float(dimensions.get(k, 0) or 0) > 0 for k in ("width", "height", "depth")):
            warnings.append(f"{prefix} F3 has no physical dimensions")

    if Image is None:
        warnings.append("Pillow is unavailable; image dimensions and alpha were not checked")

    report = {
        "manifest": str(manifest_path),
        "status": "pass" if not errors else "fail",
        "errors": errors,
        "warnings": warnings,
        "files": files,
    }
    output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(output)
    print(output, end="")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

