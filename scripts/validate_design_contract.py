#!/usr/bin/env python3
"""Validate a Scroll World Pro v2.0.0 design contract."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


MODES = {"greenfield", "preserve", "overhaul"}
FIDELITY = {"F0", "F1", "F2", "F3"}
JOBS = {"promise", "tension", "mechanism", "proof", "benefit", "resolution", "action"}
REQUIRED_LOCKS = {
    "theme",
    "background",
    "accent",
    "neutral_family",
    "shape_language",
    "radius_scale",
    "type_display",
    "type_body",
    "image_treatment",
    "lighting",
    "material_language",
    "copy_register",
    "product_color_policy",
}


def present(value: Any) -> bool:
    return value is not None and value != "" and value != [] and value != {}


def validate_dial(
    governance: dict[str, Any],
    name: str,
    errors: list[str],
) -> int | None:
    value = governance.get(name)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        errors.append(f"governance.{name} must be a number from 1 to 10")
        return None
    if not 1 <= value <= 10:
        errors.append(f"governance.{name} must be between 1 and 10")
        return None
    return int(value)


def valid_zone(value: Any) -> bool:
    if not isinstance(value, dict):
        return False
    for axis in ("x", "y"):
        bounds = value.get(axis)
        if (
            not isinstance(bounds, list)
            or len(bounds) != 2
            or any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in bounds)
            or not 0 <= bounds[0] < bounds[1] <= 1
        ):
            return False
    return True


def validate(data: dict[str, Any]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if data.get("version") != "2.0.0":
        errors.append("version must be 2.0.0")
    if data.get("mode") not in MODES:
        errors.append("mode must be greenfield, preserve, or overhaul")

    design_read = data.get("design_read")
    if not isinstance(design_read, dict):
        errors.append("design_read must be an object")
    else:
        for field in (
            "page_kind",
            "audience",
            "brand_language",
            "conversion_goal",
            "design_statement",
        ):
            if not present(design_read.get(field)):
                errors.append(f"design_read.{field} is required")

    governance = data.get("governance")
    if not isinstance(governance, dict):
        errors.append("governance must be an object")
        governance = {}

    design_variance = validate_dial(governance, "design_variance", errors)
    camera_motion = validate_dial(governance, "camera_motion", errors)
    ui_motion = validate_dial(governance, "ui_motion", errors)
    visual_density = validate_dial(governance, "visual_density", errors)
    _ = design_variance, visual_density

    if camera_motion is not None and ui_motion is not None:
        if camera_motion + ui_motion > 10:
            errors.append("camera_motion + ui_motion must be 10 or less")
        if camera_motion >= 7 and ui_motion > 3:
            errors.append("ui_motion must be 3 or less when camera_motion is 7 or greater")

    if governance.get("motion_owner") != "scrub-engine":
        errors.append("governance.motion_owner must be scrub-engine")
    if not present(governance.get("narrative_model")):
        errors.append("governance.narrative_model is required")
    if not present(governance.get("reduced_motion")):
        errors.append("governance.reduced_motion is required")

    locks = data.get("locks")
    if not isinstance(locks, dict):
        errors.append("locks must be an object")
    else:
        for field in sorted(REQUIRED_LOCKS):
            if not present(locks.get(field)):
                errors.append(f"locks.{field} is required")

    hero = data.get("hero")
    if not isinstance(hero, dict):
        errors.append("hero must be an object")
    else:
        for field in (
            "architecture",
            "headline_max_lines_desktop",
            "headline_max_lines_mobile",
            "subtext_max_words",
            "primary_cta",
            "product_safe_zone",
            "poster_source",
        ):
            if not present(hero.get(field)):
                errors.append(f"hero.{field} is required")
        desktop_lines = hero.get("headline_max_lines_desktop")
        if isinstance(desktop_lines, int) and desktop_lines > 2:
            warnings.append("hero desktop headline exceeds the two-line target")
        mobile_lines = hero.get("headline_max_lines_mobile")
        if isinstance(mobile_lines, int) and mobile_lines > 4:
            warnings.append("hero mobile headline exceeds the four-line target")

    narrative = data.get("narrative")
    if not isinstance(narrative, dict):
        errors.append("narrative must be an object")
    else:
        for field in ("promise", "tension", "proof", "resolution", "action"):
            if not present(narrative.get(field)):
                errors.append(f"narrative.{field} is required")

    scenes = data.get("scene_beats")
    if not isinstance(scenes, list) or not scenes:
        errors.append("scene_beats must contain at least one scene")
        scenes = []

    seen_ids: set[str] = set()
    previous_family: str | None = None
    for index, scene in enumerate(scenes):
        prefix = f"scene_beats[{index}]"
        if not isinstance(scene, dict):
            errors.append(f"{prefix} must be an object")
            previous_family = None
            continue

        scene_id = scene.get("scene_id")
        if not present(scene_id):
            errors.append(f"{prefix}.scene_id is required")
        elif scene_id in seen_ids:
            errors.append(f"duplicate scene_id: {scene_id}")
        else:
            seen_ids.add(str(scene_id))

        if scene.get("job") not in JOBS:
            errors.append(f"{prefix}.job must be one of {', '.join(sorted(JOBS))}")
        for field in ("message", "composition_family", "camera_character"):
            if not present(scene.get(field)):
                errors.append(f"{prefix}.{field} is required")

        events = scene.get("dominant_events")
        if not isinstance(events, list) or len(events) != 1 or not present(events[0]):
            errors.append(f"{prefix}.dominant_events must contain exactly one event")

        fidelity = scene.get("product_fidelity")
        if fidelity not in FIDELITY:
            errors.append(f"{prefix}.product_fidelity must be F0, F1, F2, or F3")
        if fidelity in {"F2", "F3"} and not present(scene.get("product_id")):
            errors.append(f"{prefix}.product_id is required for {fidelity}")
        if fidelity in {"F2", "F3"} and scene.get("generated_product_text") is not False:
            errors.append(f"{prefix}.generated_product_text must be false for {fidelity}")

        for field in ("ui_safe_zone_desktop", "ui_safe_zone_mobile"):
            if not valid_zone(scene.get(field)):
                errors.append(f"{prefix}.{field} must contain normalized x/y bounds")

        family = scene.get("composition_family")
        exception = scene.get("continuity_exception")
        if family and family == previous_family and not present(exception):
            errors.append(
                f"{prefix}.composition_family repeats the previous scene without "
                "continuity_exception"
            )
        previous_family = family if isinstance(family, str) else None

        copy = scene.get("copy")
        if not isinstance(copy, dict):
            errors.append(f"{prefix}.copy must be an object")
        elif not present(copy.get("headline")):
            errors.append(f"{prefix}.copy.headline is required")

    anti_slop = data.get("anti_slop")
    if not isinstance(anti_slop, dict):
        errors.append("anti_slop must be an object")
    else:
        for field, value in anti_slop.items():
            if value is not True:
                warnings.append(f"anti_slop.{field} is disabled; document the brand reason")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--contract", required=True, type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    contract_path = args.contract.resolve()
    try:
        data = json.loads(contract_path.read_text())
    except FileNotFoundError:
        data = {}
        errors = [f"contract does not exist: {contract_path}"]
        warnings: list[str] = []
    except json.JSONDecodeError as exc:
        data = {}
        errors = [f"invalid JSON: {exc}"]
        warnings = []
    else:
        if not isinstance(data, dict):
            errors = ["contract root must be an object"]
            warnings = []
        else:
            errors, warnings = validate(data)

    report = {
        "contract": str(contract_path),
        "status": "pass" if not errors else "fail",
        "errors": errors,
        "warnings": warnings,
    }
    output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(output)
    print(output, end="")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
