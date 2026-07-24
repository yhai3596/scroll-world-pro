#!/usr/bin/env python3
"""Create, validate, checkpoint, inventory, and render recovery state."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SKILL_VERSION = "2.1.1"
PHASE_NAMES = {
    "R0": "recovery-audit",
    "0": "bootstrap-and-recovery",
    "1": "interview-and-scene-plan",
    "2": "design-governance",
    "3": "fidelity-assignment",
    "4": "asset-package",
    "5": "environment-plates",
    "6": "controlled-product-masters",
    "7": "base-camera-chain",
    "8": "f3-product-tracks",
    "9": "design-and-fidelity-qa",
    "10": "encode-and-assemble",
}
PROJECT_STATUSES = {
    "active",
    "checkpointed",
    "blocked",
    "recovery_required",
    "complete",
}
PHASE_STATUSES = {
    "pending",
    "active",
    "partial",
    "checkpointed",
    "blocked",
    "complete",
}
INVENTORY_EXTENSIONS = {
    ".css",
    ".gif",
    ".html",
    ".jpeg",
    ".jpg",
    ".js",
    ".json",
    ".md",
    ".mov",
    ".mp4",
    ".png",
    ".py",
    ".sh",
    ".svg",
    ".txt",
    ".webm",
    ".webp",
}
IGNORED_PARTS = {
    ".codex",
    ".git",
    ".next",
    "__pycache__",
    "node_modules",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"state not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON at {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"expected an object at {path}")
    return value


def atomic_write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    os.replace(temporary, path)


def atomic_write_text(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.write_text(value, encoding="utf-8")
    os.replace(temporary, path)


def skill_root() -> Path:
    return Path(__file__).resolve().parent.parent


def render_recovery_prompt(project_root: Path, state_path: Path, output: Path) -> None:
    template = (
        skill_root() / "assets" / "recovery-prompt.template.md"
    ).read_text(encoding="utf-8")
    rendered = (
        template.replace("{{PROJECT_ROOT}}", str(project_root))
        .replace("{{STATE_PATH}}", str(state_path))
        .replace("{{SKILL_VERSION}}", SKILL_VERSION)
    )
    atomic_write_text(output, rendered)


def validate_state(state: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required = {
        "schema_version",
        "skill",
        "skill_version",
        "project_root",
        "updated_at",
        "project_status",
        "current_phase",
        "completed_phases",
        "validation",
        "resume",
        "context_guard",
        "last_checkpoint",
    }
    missing = sorted(required - state.keys())
    if missing:
        errors.append(f"missing keys: {', '.join(missing)}")
    if state.get("schema_version") != "1.0":
        errors.append("schema_version must be 1.0")
    if state.get("skill") != "scroll-world-pro":
        errors.append("skill must be scroll-world-pro")
    if not str(state.get("skill_version", "")).startswith("2."):
        errors.append("skill_version must be a 2.x version")
    if not isinstance(state.get("project_root"), str) or not state.get("project_root"):
        errors.append("project_root must be a non-empty string")
    if state.get("project_status") not in PROJECT_STATUSES:
        errors.append(f"invalid project_status: {state.get('project_status')!r}")

    phase = state.get("current_phase")
    if not isinstance(phase, dict):
        errors.append("current_phase must be an object")
    else:
        if phase.get("id") not in PHASE_NAMES:
            errors.append(f"invalid phase id: {phase.get('id')!r}")
        if phase.get("status") not in PHASE_STATUSES:
            errors.append(f"invalid phase status: {phase.get('status')!r}")
        if not isinstance(phase.get("name"), str) or not phase.get("name"):
            errors.append("current_phase.name must be a non-empty string")

    completed = state.get("completed_phases")
    if not isinstance(completed, list) or not all(
        isinstance(item, str) for item in completed
    ):
        errors.append("completed_phases must be an array of strings")

    guard = state.get("context_guard")
    if not isinstance(guard, dict):
        errors.append("context_guard must be an object")
    else:
        soft = guard.get("soft_limit_percent")
        checkpoint = guard.get("checkpoint_percent")
        hard = guard.get("hard_stop_percent")
        if not all(isinstance(value, (int, float)) for value in (soft, checkpoint, hard)):
            errors.append("context thresholds must be numeric")
        elif not 0 < soft < checkpoint < hard <= 100:
            errors.append("context thresholds must satisfy 0 < soft < checkpoint < hard <= 100")
        if guard.get("old_session_imported") is not False:
            errors.append("old_session_imported must remain false")
        for key in (
            "tool_result_cycles_in_phase",
            "continuous_minutes_in_phase",
            "paid_batches_in_phase",
            "visual_inputs_in_phase",
            "high_detail_inputs_in_phase",
        ):
            if not isinstance(guard.get(key), int) or guard[key] < 0:
                errors.append(f"context_guard.{key} must be a non-negative integer")
        for key in (
            "max_tool_result_cycles_per_phase",
            "max_continuous_minutes_per_phase",
            "max_paid_batches_per_phase",
            "max_visual_inputs_per_batch",
            "max_visual_inputs_per_phase",
            "max_high_detail_inputs_per_phase",
        ):
            if not isinstance(guard.get(key), int) or guard[key] < 1:
                errors.append(f"context_guard.{key} must be a positive integer")
    visual_memory = state.get("visual_memory")
    if visual_memory is not None:
        if not isinstance(visual_memory, dict):
            errors.append("visual_memory must be an object")
        else:
            for key in ("registry_path", "thumbnail_dir"):
                if not isinstance(visual_memory.get(key), str) or not visual_memory[key]:
                    errors.append(f"visual_memory.{key} must be a non-empty string")
            if visual_memory.get("retain_in_active_context") != "structured_conclusions_only":
                errors.append(
                    "visual_memory.retain_in_active_context must be "
                    "structured_conclusions_only"
                )
    return errors


def print_summary(state: dict[str, Any]) -> None:
    guard = state["context_guard"]
    print(
        json.dumps(
            {
                "valid": True,
                "skill_version": state["skill_version"],
                "project_status": state["project_status"],
                "phase": state["current_phase"],
                "guard_state": guard["guard_state"],
                "observed_percent": guard["last_observed_percent"],
                "next_action": state["resume"]["next_action"],
                "updated_at": state["updated_at"],
            },
            ensure_ascii=False,
        )
    )


def command_init(args: argparse.Namespace) -> int:
    project_root = args.project_root.resolve()
    state_path = args.state.resolve()
    if state_path.exists() and not args.replace:
        raise ValueError(f"refusing to overwrite existing state: {state_path}")

    template = load_json(skill_root() / "assets" / "run-state.template.json")
    template["project_root"] = str(project_root)
    template["updated_at"] = utc_now()
    template["resume"]["prompt_path"] = str(
        state_path.parent / "RECOVERY_PROMPT.md"
    )
    registry_path = state_path.parent / "visual-registry.json"
    thumbnail_dir = state_path.parent / "work" / "visual-cache" / "thumbnails"
    template["visual_memory"]["registry_path"] = str(registry_path)
    template["visual_memory"]["thumbnail_dir"] = str(thumbnail_dir)
    atomic_write_json(state_path, template)
    schema_dir = state_path.parent / "schema"
    schema_dir.mkdir(parents=True, exist_ok=True)
    for name in ("run-state.schema.json", "visual-registry.schema.json"):
        destination = schema_dir / name
        if not destination.exists():
            shutil.copy2(skill_root() / "references" / name, destination)
    if not registry_path.exists():
        registry = load_json(skill_root() / "assets" / "visual-registry.template.json")
        registry["project_root"] = str(project_root)
        registry["updated_at"] = utc_now()
        atomic_write_json(registry_path, registry)
    render_recovery_prompt(
        project_root,
        state_path,
        state_path.parent / "RECOVERY_PROMPT.md",
    )
    print_summary(template)
    return 0


def command_upgrade(args: argparse.Namespace) -> int:
    state_path = args.state.resolve()
    state = load_json(state_path)
    errors = validate_state(state)
    if errors:
        raise ValueError("; ".join(errors))
    project_root = Path(state["project_root"]).resolve()
    registry_path = state_path.parent / "visual-registry.json"
    thumbnail_dir = state_path.parent / "work" / "visual-cache" / "thumbnails"
    state["skill_version"] = SKILL_VERSION
    state["visual_memory"] = {
        "registry_path": str(registry_path),
        "thumbnail_dir": str(thumbnail_dir),
        "retain_in_active_context": "structured_conclusions_only",
    }
    state["updated_at"] = utc_now()
    atomic_write_json(state_path, state)

    schema_dir = state_path.parent / "schema"
    schema_dir.mkdir(parents=True, exist_ok=True)
    for name in ("run-state.schema.json", "visual-registry.schema.json"):
        shutil.copy2(skill_root() / "references" / name, schema_dir / name)
    if not registry_path.exists():
        registry = load_json(skill_root() / "assets" / "visual-registry.template.json")
        registry["project_root"] = str(project_root)
        registry["updated_at"] = utc_now()
        atomic_write_json(registry_path, registry)
    render_recovery_prompt(
        project_root,
        state_path,
        state_path.parent / "RECOVERY_PROMPT.md",
    )
    print_summary(state)
    return 0


def command_validate(args: argparse.Namespace) -> int:
    state = load_json(args.state.resolve())
    errors = validate_state(state)
    if errors:
        print(json.dumps({"valid": False, "errors": errors}, ensure_ascii=False))
        return 2
    print_summary(state)
    return 0


def derive_guard_state(state: dict[str, Any]) -> str:
    guard = state["context_guard"]
    percent = guard.get("last_observed_percent")
    if percent is not None and percent >= guard["hard_stop_percent"]:
        return "hard_stop"
    if (
        (percent is not None and percent >= guard["checkpoint_percent"])
        or guard["tool_result_cycles_in_phase"]
        >= guard["max_tool_result_cycles_per_phase"]
        or guard["continuous_minutes_in_phase"]
        >= guard["max_continuous_minutes_per_phase"]
        or guard["paid_batches_in_phase"] >= guard["max_paid_batches_per_phase"]
        or guard["visual_inputs_in_phase"] >= guard["max_visual_inputs_per_phase"]
        or guard["high_detail_inputs_in_phase"]
        >= guard["max_high_detail_inputs_per_phase"]
    ):
        return "checkpoint_required"
    if percent is not None and percent >= guard["soft_limit_percent"]:
        return "caution"
    return "normal"


def command_checkpoint(args: argparse.Namespace) -> int:
    state_path = args.state.resolve()
    state = load_json(state_path)
    errors = validate_state(state)
    if errors:
        raise ValueError("; ".join(errors))

    phase_id = args.phase
    previous_phase_id = state["current_phase"]["id"]
    guard = state["context_guard"]
    if phase_id != previous_phase_id:
        for key in (
            "tool_result_cycles_in_phase",
            "continuous_minutes_in_phase",
            "paid_batches_in_phase",
            "visual_inputs_in_phase",
            "high_detail_inputs_in_phase",
        ):
            guard[key] = 0
    state["current_phase"] = {
        "id": phase_id,
        "name": PHASE_NAMES[phase_id],
        "status": args.phase_status,
    }
    if args.project_status:
        state["project_status"] = args.project_status
    if args.completed_phase:
        completed = state["completed_phases"]
        for phase in args.completed_phase:
            if phase not in completed:
                completed.append(phase)
    if args.next_action is not None:
        state["resume"]["next_action"] = args.next_action

    if args.context_window is not None:
        guard["effective_window_tokens"] = args.context_window
    if args.last_context_tokens is not None:
        guard["last_observed_tokens"] = args.last_context_tokens
    if (
        guard.get("effective_window_tokens")
        and guard.get("last_observed_tokens") is not None
    ):
        guard["last_observed_percent"] = round(
            guard["last_observed_tokens"]
            / guard["effective_window_tokens"]
            * 100,
            2,
        )
    if args.tool_result_cycles is not None:
        guard["tool_result_cycles_in_phase"] = args.tool_result_cycles
    if args.continuous_minutes is not None:
        guard["continuous_minutes_in_phase"] = args.continuous_minutes
    if args.paid_batches is not None:
        guard["paid_batches_in_phase"] = args.paid_batches
    if args.visual_inputs is not None:
        guard["visual_inputs_in_phase"] = args.visual_inputs
    if args.high_detail_inputs is not None:
        guard["high_detail_inputs_in_phase"] = args.high_detail_inputs
    guard["guard_state"] = derive_guard_state(state)

    if guard["guard_state"] == "checkpoint_required":
        state["project_status"] = "checkpointed"
        if state["current_phase"]["status"] == "active":
            state["current_phase"]["status"] = "checkpointed"
    elif guard["guard_state"] == "hard_stop":
        state["project_status"] = "recovery_required"
        state["current_phase"]["status"] = "checkpointed"

    state["last_checkpoint"] = {
        "reason": args.reason,
        "summary": args.summary or "",
    }
    state["updated_at"] = utc_now()
    atomic_write_json(state_path, state)
    prompt_path = Path(state["resume"]["prompt_path"])
    if not prompt_path.is_absolute():
        prompt_path = state_path.parent / prompt_path
    render_recovery_prompt(
        Path(state["project_root"]),
        state_path,
        prompt_path,
    )
    print_summary(state)
    return 3 if guard["guard_state"] in {"checkpoint_required", "hard_stop"} else 0


def hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def command_inventory(args: argparse.Namespace) -> int:
    project_root = args.project_root.resolve()
    output = args.output.resolve()
    records: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    total_bytes = 0

    for path in sorted(project_root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(project_root)
        if any(part in IGNORED_PARTS for part in relative.parts):
            continue
        extension = path.suffix.lower()
        if extension not in INVENTORY_EXTENSIONS:
            continue
        stat = path.stat()
        record: dict[str, Any] = {
            "path": relative.as_posix(),
            "extension": extension or "[none]",
            "bytes": stat.st_size,
            "modified_at": datetime.fromtimestamp(
                stat.st_mtime, tz=timezone.utc
            ).isoformat(timespec="seconds").replace("+00:00", "Z"),
        }
        if stat.st_size <= args.hash_max_bytes:
            record["sha256"] = hash_file(path)
        records.append(record)
        counts[record["extension"]] = counts.get(record["extension"], 0) + 1
        total_bytes += stat.st_size

    inventory = {
        "schema_version": "1.0",
        "project_root": str(project_root),
        "generated_at": utc_now(),
        "file_count": len(records),
        "total_bytes": total_bytes,
        "counts_by_extension": dict(sorted(counts.items())),
        "files": records,
    }
    atomic_write_json(output, inventory)
    print(
        json.dumps(
            {
                "output": str(output),
                "file_count": len(records),
                "total_bytes": total_bytes,
                "counts_by_extension": inventory["counts_by_extension"],
            },
            ensure_ascii=False,
        )
    )
    return 0


def positive_integer(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return parsed


def nonnegative_integer(value: str) -> int:
    parsed = int(value)
    if parsed < 0:
        raise argparse.ArgumentTypeError("must be a non-negative integer")
    return parsed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init")
    init_parser.add_argument("--project-root", type=Path, required=True)
    init_parser.add_argument("--state", type=Path, required=True)
    init_parser.add_argument("--replace", action="store_true")
    init_parser.set_defaults(func=command_init)

    upgrade_parser = subparsers.add_parser("upgrade")
    upgrade_parser.add_argument("--state", type=Path, required=True)
    upgrade_parser.set_defaults(func=command_upgrade)

    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("--state", type=Path, required=True)
    validate_parser.set_defaults(func=command_validate)

    checkpoint_parser = subparsers.add_parser("checkpoint")
    checkpoint_parser.add_argument("--state", type=Path, required=True)
    checkpoint_parser.add_argument("--phase", choices=PHASE_NAMES, required=True)
    checkpoint_parser.add_argument(
        "--phase-status", choices=PHASE_STATUSES, default="active"
    )
    checkpoint_parser.add_argument("--project-status", choices=PROJECT_STATUSES)
    checkpoint_parser.add_argument(
        "--completed-phase", choices=PHASE_NAMES, action="append"
    )
    checkpoint_parser.add_argument("--next-action")
    checkpoint_parser.add_argument("--context-window", type=positive_integer)
    checkpoint_parser.add_argument("--last-context-tokens", type=nonnegative_integer)
    checkpoint_parser.add_argument("--tool-result-cycles", type=nonnegative_integer)
    checkpoint_parser.add_argument("--continuous-minutes", type=nonnegative_integer)
    checkpoint_parser.add_argument("--paid-batches", type=nonnegative_integer)
    checkpoint_parser.add_argument("--visual-inputs", type=nonnegative_integer)
    checkpoint_parser.add_argument("--high-detail-inputs", type=nonnegative_integer)
    checkpoint_parser.add_argument("--reason", required=True)
    checkpoint_parser.add_argument("--summary")
    checkpoint_parser.set_defaults(func=command_checkpoint)

    inventory_parser = subparsers.add_parser("inventory")
    inventory_parser.add_argument("--project-root", type=Path, required=True)
    inventory_parser.add_argument("--output", type=Path, required=True)
    inventory_parser.add_argument(
        "--hash-max-bytes", type=int, default=8 * 1024 * 1024
    )
    inventory_parser.set_defaults(func=command_inventory)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except ValueError as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
