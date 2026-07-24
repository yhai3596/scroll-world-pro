#!/usr/bin/env python3
"""Initialize a Scroll World Pro asset package without overwriting existing files."""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def render_recovery_prompt(
    template_path: Path,
    output_path: Path,
    project_root: Path,
    state_path: Path,
) -> None:
    rendered = (
        template_path.read_text(encoding="utf-8")
        .replace("{{PROJECT_ROOT}}", str(project_root))
        .replace("{{STATE_PATH}}", str(state_path))
        .replace("{{SKILL_VERSION}}", "2.1.1")
    )
    output_path.write_text(rendered, encoding="utf-8")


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
    shutil.copy2(
        references / "run-state.schema.json",
        root / "schema" / "run-state.schema.json",
    )
    shutil.copy2(
        references / "visual-registry.schema.json",
        root / "schema" / "visual-registry.schema.json",
    )

    state = json.loads((assets / "run-state.template.json").read_text(encoding="utf-8"))
    state["project_root"] = str(root.parent)
    state["updated_at"] = utc_now()
    state["resume"]["prompt_path"] = str(root / "RECOVERY_PROMPT.md")
    state["visual_memory"]["registry_path"] = str(root / "visual-registry.json")
    state["visual_memory"]["thumbnail_dir"] = str(root / "work" / "visual-cache" / "thumbnails")
    state_path = root / "RUN_STATE.json"
    state_path.write_text(
        json.dumps(state, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    render_recovery_prompt(
        assets / "recovery-prompt.template.md",
        root / "RECOVERY_PROMPT.md",
        root.parent,
        state_path,
    )
    visual_registry = json.loads(
        (assets / "visual-registry.template.json").read_text(encoding="utf-8")
    )
    visual_registry["project_root"] = str(root.parent)
    visual_registry["updated_at"] = utc_now()
    (root / "visual-registry.json").write_text(
        json.dumps(visual_registry, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(root)
    print(
        "Created design-contract.json, product-manifest.json, contracts/, schema/, "
        "sources/, work/, reports/, RUN_STATE.json, visual-registry.json, "
        "RECOVERY_PROMPT.md"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
