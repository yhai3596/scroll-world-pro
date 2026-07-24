#!/usr/bin/env python3
"""Index, deduplicate, plan, and record bounded visual reviews."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont, ImageOps

from manage_run_state import (
    atomic_write_json,
    derive_guard_state,
    load_json,
    utc_now,
    validate_state,
)


SKILL_VERSION = "2.1.1"
REVIEW_STATUSES = ("complete", "needs_followup", "blocked")


def portable_path(path: Path, project_root: Path) -> str:
    resolved = path.resolve()
    try:
        return resolved.relative_to(project_root.resolve()).as_posix()
    except ValueError:
        return str(resolved)


def resolve_portable_path(value: str, project_root: Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else project_root / path


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalized_visual(image: Image.Image) -> Image.Image:
    return ImageOps.exif_transpose(image).convert("RGBA")


def visual_sha256(image: Image.Image) -> str:
    digest = hashlib.sha256()
    digest.update(f"{image.width}x{image.height}:RGBA".encode("ascii"))
    for y in range(0, image.height, 256):
        digest.update(image.crop((0, y, image.width, min(y + 256, image.height))).tobytes())
    return digest.hexdigest()


def write_thumbnail(image: Image.Image, output: Path, max_dimension: int) -> None:
    thumbnail = image.copy()
    thumbnail.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)
    background = Image.new("RGB", thumbnail.size, "#20242c")
    if thumbnail.mode == "RGBA":
        background.paste(thumbnail, mask=thumbnail.getchannel("A"))
    else:
        background.paste(thumbnail)
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f".{output.name}.tmp.jpg")
    background.save(temporary, format="JPEG", quality=84, optimize=True)
    temporary.replace(output)


def validate_registry(registry: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required = {
        "schema_version",
        "skill",
        "skill_version",
        "project_root",
        "updated_at",
        "items",
        "reviews",
        "latest_plan",
    }
    missing = sorted(required - registry.keys())
    if missing:
        errors.append(f"missing keys: {', '.join(missing)}")
    if registry.get("schema_version") != "1.0":
        errors.append("schema_version must be 1.0")
    if registry.get("skill") != "scroll-world-pro":
        errors.append("skill must be scroll-world-pro")
    if not isinstance(registry.get("project_root"), str) or not registry.get("project_root"):
        errors.append("project_root must be a non-empty string")
    if not isinstance(registry.get("items"), dict):
        errors.append("items must be an object")
    if not isinstance(registry.get("reviews"), list):
        errors.append("reviews must be an array")
    return errors


def load_registry(path: Path) -> dict[str, Any]:
    registry = load_json(path)
    errors = validate_registry(registry)
    if errors:
        raise ValueError("; ".join(errors))
    return registry


def command_init(args: argparse.Namespace) -> int:
    registry_path = args.registry.resolve()
    if registry_path.exists() and not args.replace:
        raise ValueError(f"refusing to overwrite existing registry: {registry_path}")
    template_path = Path(__file__).resolve().parent.parent / "assets" / "visual-registry.template.json"
    registry = load_json(template_path)
    registry["project_root"] = str(args.project_root.resolve())
    registry["updated_at"] = utc_now()
    atomic_write_json(registry_path, registry)
    print(json.dumps({"valid": True, "registry": str(registry_path), "items": 0}))
    return 0


def command_validate(args: argparse.Namespace) -> int:
    registry = load_registry(args.registry.resolve())
    print(
        json.dumps(
            {
                "valid": True,
                "skill_version": registry["skill_version"],
                "items": len(registry["items"]),
                "reviews": len(registry["reviews"]),
            },
            ensure_ascii=False,
        )
    )
    return 0


def command_index(args: argparse.Namespace) -> int:
    if not 64 <= args.thumbnail_max_dimension <= 512:
        raise ValueError("--thumbnail-max-dimension must be between 64 and 512")
    registry_path = args.registry.resolve()
    registry = load_registry(registry_path)
    project_root = Path(registry["project_root"]).resolve()
    thumbnail_dir = args.thumbnail_dir.resolve()
    added = 0
    duplicate_paths = 0
    indexed_paths = 0

    for path in args.images:
        resolved = path.resolve()
        if not resolved.is_file():
            raise ValueError(f"image not found: {resolved}")
        source_path = portable_path(resolved, project_root)
        source_sha = file_sha256(resolved)
        with Image.open(resolved) as opened:
            image = normalized_visual(opened)
            visual_hash = visual_sha256(image)
            thumb_path = thumbnail_dir / f"{visual_hash[:24]}.jpg"
            if not thumb_path.exists():
                write_thumbnail(image, thumb_path, args.thumbnail_max_dimension)
            width, height, mode = image.width, image.height, image.mode

        now = utc_now()
        item = registry["items"].get(visual_hash)
        if item is None:
            item = {
                "visual_hash": visual_hash,
                "canonical_path": source_path,
                "source_paths": [source_path],
                "source_sha256s": [source_sha],
                "bytes": resolved.stat().st_size,
                "width": width,
                "height": height,
                "mode": mode,
                "thumbnail_path": portable_path(thumb_path, project_root),
                "first_seen_at": now,
                "last_seen_at": now,
            }
            registry["items"][visual_hash] = item
            added += 1
        else:
            if source_path not in item["source_paths"]:
                item["source_paths"].append(source_path)
                duplicate_paths += 1
            if source_sha not in item["source_sha256s"]:
                item["source_sha256s"].append(source_sha)
            item["last_seen_at"] = now
        indexed_paths += 1

    registry["updated_at"] = utc_now()
    atomic_write_json(registry_path, registry)
    print(
        json.dumps(
            {
                "registry": str(registry_path),
                "indexed_paths": indexed_paths,
                "unique_added": added,
                "duplicate_paths": duplicate_paths,
                "unique_total": len(registry["items"]),
            },
            ensure_ascii=False,
        )
    )
    return 0


def completed_review_keys(registry: dict[str, Any]) -> set[tuple[str, str]]:
    return {
        (review["question_id"], review["visual_hash"])
        for review in registry["reviews"]
        if review.get("status") == "complete"
    }


def build_contact_sheet(
    registry: dict[str, Any],
    visual_hashes: list[str],
    output: Path,
    max_width: int,
) -> None:
    project_root = Path(registry["project_root"])
    columns = min(3, max(1, len(visual_hashes)))
    gap = 12
    cell_width = (max_width - gap * (columns + 1)) // columns
    thumb_height = max(96, round(cell_width * 0.64))
    label_height = 44
    rows = (len(visual_hashes) + columns - 1) // columns
    sheet = Image.new(
        "RGB",
        (gap + columns * (cell_width + gap), gap + rows * (thumb_height + label_height + gap)),
        "#111318",
    )
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    for index, visual_hash in enumerate(visual_hashes):
        item = registry["items"][visual_hash]
        thumbnail_path = resolve_portable_path(item["thumbnail_path"], project_root)
        row, column = divmod(index, columns)
        x = gap + column * (cell_width + gap)
        y = gap + row * (thumb_height + label_height + gap)
        with Image.open(thumbnail_path) as opened:
            fitted = ImageOps.contain(
                opened.convert("RGB"),
                (cell_width, thumb_height),
                method=Image.Resampling.LANCZOS,
            )
        tile = Image.new("RGB", (cell_width, thumb_height), "#20242c")
        tile.paste(fitted, ((cell_width - fitted.width) // 2, (thumb_height - fitted.height) // 2))
        sheet.paste(tile, (x, y))
        label = f"{visual_hash[:12]}  {Path(item['canonical_path']).name}"
        draw.text((x + 4, y + thumb_height + 5), label[:56], fill="#f4f6f8", font=font)
        draw.text((x + 4, y + thumb_height + 21), f"{item['width']}x{item['height']}", fill="#aab2c0", font=font)
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f".{output.name}.tmp.jpg")
    sheet.save(temporary, format="JPEG", quality=84, optimize=True)
    temporary.replace(output)


def command_plan(args: argparse.Namespace) -> int:
    if not 1 <= args.max_items <= 6:
        raise ValueError("--max-items must be between 1 and 6")
    if not 256 <= args.max_width <= 1024:
        raise ValueError("--max-width must be between 256 and 1024")
    registry_path = args.registry.resolve()
    registry = load_registry(registry_path)
    reviewed = completed_review_keys(registry)
    unreviewed = [
        visual_hash
        for visual_hash in sorted(registry["items"])
        if (args.question_id, visual_hash) not in reviewed
    ]
    candidates = unreviewed[: args.max_items]
    contact_sheet_path = ""
    if candidates:
        output = args.contact_sheet.resolve()
        build_contact_sheet(registry, candidates, output, args.max_width)
        contact_sheet_path = portable_path(output, Path(registry["project_root"]))
    registry["latest_plan"] = {
        "question_id": args.question_id,
        "question": args.question,
        "detail": args.detail,
        "visual_hashes": candidates,
        "contact_sheet_path": contact_sheet_path,
    }
    registry["updated_at"] = utc_now()
    atomic_write_json(registry_path, registry)
    print(
        json.dumps(
            {
                "question_id": args.question_id,
                "detail": args.detail,
                "review_required": bool(candidates),
                "visual_hashes": candidates,
                "contact_sheet_path": contact_sheet_path,
                "already_complete": len(registry["items"]) - len(unreviewed),
                "remaining_unreviewed": len(unreviewed) - len(candidates),
            },
            ensure_ascii=False,
        )
    )
    return 0


def update_state_counters(state_path: Path, new_reviews: int, high_detail: int) -> str:
    state = load_json(state_path)
    errors = validate_state(state)
    if errors:
        raise ValueError("; ".join(errors))
    guard = state["context_guard"]
    guard["visual_inputs_in_phase"] += new_reviews
    guard["high_detail_inputs_in_phase"] += high_detail
    guard["guard_state"] = derive_guard_state(state)
    if guard["guard_state"] == "checkpoint_required":
        state["project_status"] = "checkpointed"
        if state["current_phase"]["status"] == "active":
            state["current_phase"]["status"] = "checkpointed"
    elif guard["guard_state"] == "hard_stop":
        state["project_status"] = "recovery_required"
        state["current_phase"]["status"] = "checkpointed"
    state["updated_at"] = utc_now()
    atomic_write_json(state_path, state)
    return guard["guard_state"]


def command_conclude(args: argparse.Namespace) -> int:
    registry_path = args.registry.resolve()
    registry = load_registry(registry_path)
    missing = [visual_hash for visual_hash in args.visual_hash if visual_hash not in registry["items"]]
    if missing:
        raise ValueError(f"unregistered visual hashes: {', '.join(missing)}")

    new_reviews = 0
    new_visual_exposures = 0
    now = utc_now()
    for visual_hash in args.visual_hash:
        existing = next(
            (
                review
                for review in registry["reviews"]
                if review["question_id"] == args.question_id
                and review["visual_hash"] == visual_hash
            ),
            None,
        )
        record = {
            "question_id": args.question_id,
            "visual_hash": visual_hash,
            "detail": args.detail,
            "status": args.status,
            "summary": args.summary,
            "findings": args.finding or [],
            "unresolved": args.unresolved or [],
            "evidence_paths": args.evidence_path or [],
            "updated_at": now,
        }
        if existing is None:
            registry["reviews"].append(record)
            new_reviews += 1
            new_visual_exposures += 1
        else:
            if existing.get("status") != "complete":
                new_visual_exposures += 1
            existing.clear()
            existing.update(record)

    registry["updated_at"] = now
    atomic_write_json(registry_path, registry)
    guard_state = "not_recorded"
    if args.state and new_visual_exposures:
        guard_state = update_state_counters(
            args.state.resolve(),
            new_visual_exposures,
            new_visual_exposures if args.detail == "high" else 0,
        )
    print(
        json.dumps(
            {
                "question_id": args.question_id,
                "recorded": len(args.visual_hash),
                "new_reviews": new_reviews,
                "new_visual_exposures": new_visual_exposures,
                "deduplicated_updates": len(args.visual_hash) - new_visual_exposures,
                "guard_state": guard_state,
            },
            ensure_ascii=False,
        )
    )
    return 3 if guard_state in {"checkpoint_required", "hard_stop"} else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init")
    init_parser.add_argument("--project-root", type=Path, required=True)
    init_parser.add_argument("--registry", type=Path, required=True)
    init_parser.add_argument("--replace", action="store_true")
    init_parser.set_defaults(func=command_init)

    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("--registry", type=Path, required=True)
    validate_parser.set_defaults(func=command_validate)

    index_parser = subparsers.add_parser("index")
    index_parser.add_argument("--registry", type=Path, required=True)
    index_parser.add_argument("--thumbnail-dir", type=Path, required=True)
    index_parser.add_argument("--thumbnail-max-dimension", type=int, default=512)
    index_parser.add_argument("--images", nargs="+", type=Path, required=True)
    index_parser.set_defaults(func=command_index)

    plan_parser = subparsers.add_parser("plan")
    plan_parser.add_argument("--registry", type=Path, required=True)
    plan_parser.add_argument("--question-id", required=True)
    plan_parser.add_argument("--question", required=True)
    plan_parser.add_argument("--detail", choices=("low", "high"), required=True)
    plan_parser.add_argument("--contact-sheet", type=Path, required=True)
    plan_parser.add_argument("--max-items", type=int, default=6)
    plan_parser.add_argument("--max-width", type=int, default=1024)
    plan_parser.set_defaults(func=command_plan)

    conclude_parser = subparsers.add_parser("conclude")
    conclude_parser.add_argument("--registry", type=Path, required=True)
    conclude_parser.add_argument("--state", type=Path)
    conclude_parser.add_argument("--question-id", required=True)
    conclude_parser.add_argument("--visual-hash", action="append", required=True)
    conclude_parser.add_argument("--detail", choices=("low", "high"), required=True)
    conclude_parser.add_argument("--status", choices=REVIEW_STATUSES, required=True)
    conclude_parser.add_argument("--summary", required=True)
    conclude_parser.add_argument("--finding", action="append")
    conclude_parser.add_argument("--unresolved", action="append")
    conclude_parser.add_argument("--evidence-path", action="append")
    conclude_parser.set_defaults(func=command_conclude)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except (OSError, ValueError) as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
