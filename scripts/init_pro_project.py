#!/usr/bin/env python3
"""Initialize a Scroll World Pro asset package without overwriting existing files."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    root = args.output.resolve()
    if root.exists() and any(root.iterdir()):
        raise SystemExit(f"Refusing to overwrite non-empty directory: {root}")

    skill_root = Path(__file__).resolve().parent.parent
    assets = skill_root / "assets"
    references = skill_root / "references"

    for name in ("sources", "work", "reports", "contracts", "schema"):
        (root / name).mkdir(parents=True, exist_ok=True)

    manifest = json.loads((assets / "product-manifest.template.json").read_text())
    manifest["$schema"] = "schema/asset-manifest.schema.json"
    (root / "product-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    )
    shutil.copy2(
        assets / "design-contract.template.json",
        root / "design-contract.json",
    )
    shutil.copy2(
        assets / "scene-contract.template.json",
        root / "contracts" / "scene-contract.template.json",
    )
    shutil.copy2(
        references / "asset-manifest.schema.json",
        root / "schema" / "asset-manifest.schema.json",
    )

    print(root)
    print(
        "Created design-contract.json, product-manifest.json, contracts/, schema/, "
        "sources/, work/, reports/"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
