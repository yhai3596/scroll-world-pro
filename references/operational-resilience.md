# Operational resilience

## Contents

- [Purpose](#purpose)
- [Durable state](#durable-state)
- [Phase and checkpoint policy](#phase-and-checkpoint-policy)
- [Context guard](#context-guard)
- [Visual-input governance](#visual-input-governance)
- [Tool-output governance](#tool-output-governance)
- [Platform boundary](#platform-boundary)
- [External-job safety](#external-job-safety)
- [Recovery protocol](#recovery-protocol)
- [Completion and handoff](#completion-and-handoff)

## Purpose

Keep long, visual, tool-heavy production recoverable without relying on chat history.
Prevent avoidable remote compaction by bounding active context, visual inputs, logs, and
the amount of work attempted in one phase. Treat project files as durable memory and the
chat as an expendable controller.

## Durable state

Maintain `scroll-world-assets/RUN_STATE.json` from project initialization to completion.
Copy `assets/recovery-prompt.template.md` to
`scroll-world-assets/RECOVERY_PROMPT.md` with project paths rendered.
Maintain `scroll-world-assets/visual-registry.json` as the durable visual memory.

The state file is the authoritative cross-task summary. Keep it compact and record:

- current and completed phases;
- validated, partial, and invalid artifacts;
- design/mobile/credit approvals;
- external job ids and whether their local outputs were verified;
- validation status;
- blocked and remaining work;
- the next atomic action and its success criteria;
- context and visual-input counters;
- normalized-pixel hashes, thumbnail references, stable review question ids, and visual
  conclusions;
- the last checkpoint reason.

Never place base64, prompts, full logs, binary content, or large provider responses in the
state. Store their paths instead.

Use:

```bash
python3 scripts/manage_run_state.py init \
  --project-root "$PROJECT_ROOT" \
  --state "$PROJECT_ROOT/scroll-world-assets/RUN_STATE.json"

python3 scripts/manage_run_state.py validate \
  --state "$PROJECT_ROOT/scroll-world-assets/RUN_STATE.json"
```

Upgrade an existing v2.1.0 state with:

```bash
python3 scripts/manage_run_state.py upgrade \
  --state "$PROJECT_ROOT/scroll-world-assets/RUN_STATE.json"
```

## Phase and checkpoint policy

Phase `0` owns initialization; `R0` owns recovery; phases `1` through `10` map to the
main skill steps. One agent turn may perform several small atomic operations inside one
phase, but must not silently cross an approval, credit-spend, native-mobile, or final-QA
boundary.

Checkpoint:

- after project initialization and each user approval;
- before and after every paid/external generation batch;
- after each downloaded image/video is verified locally;
- after desktop and portrait chains independently;
- before large visual QA batches;
- at every phase boundary;
- immediately when the context guard reaches `checkpoint_required`;
- immediately after any network, provider, compact, transport, or process failure.

An atomic artifact is complete only when the local file exists and its required validator
passes. A provider success response without a verified local file is not complete.

## Context guard

Use the surface-reported effective context window when available. Do not substitute the
public API model maximum. Record the last observed token count and effective window in the
state.

Apply:

| Observed use | State | Required action |
|---|---|---|
| below 60% | `normal` | Continue inside the current phase |
| 60–74% | `caution` | Reduce tools and images; prepare the checkpoint |
| 75–84% | `checkpoint_required` | Finish only the current atomic write, checkpoint, and end the turn |
| 85% or more | `hard_stop` | No new analysis/generation; write state and recovery handoff only |

If token telemetry is unavailable, checkpoint after 12 tool-result cycles, 18 visual
inputs, one paid batch, or 45 minutes of continuous work—whichever comes first.

Run the deterministic guard when telemetry is available:

```bash
python3 scripts/manage_run_state.py checkpoint \
  --state "$PROJECT_ROOT/scroll-world-assets/RUN_STATE.json" \
  --phase 7 --phase-status active \
  --context-window 258400 --last-context-tokens 180000 \
  --reason context-observation \
  --next-action "Verify downloaded desktop leg 4"
```

Treat a nonzero guard exit as a required checkpoint, not as a script failure.

## Visual-input governance

Use deterministic prefiltering before model vision:

1. Extract representative first/middle/last and seam frames.
2. Compute dimensions, duration, frame count, duplicate/seam metrics, OCR, and hashes
   with scripts or CLI tools.
3. Build a labelled contact sheet no wider than 1024px.
4. Register normalized-pixel SHA-256 hashes and 512px thumbnail paths before vision.
5. Assign a stable `question_id` to every visual decision.
6. Exclude completed `question_id + visual_hash` pairs from later review plans.
7. Review at most six unique hashes in one model batch.
8. Use `low` detail for composition and continuity overview.
9. Use `high` detail only for selected product silhouette, logo, packaging text, OCR
   mismatch, or seam evidence.
10. Never omit detail or use `auto`/`original` for batch review. For GPT-5.5 and GPT-5.6,
   OpenAI documents `auto` and omitted detail as using `original` sizing behavior.
11. Limit a phase to 18 visual inputs and six high-detail inputs before checkpointing.
12. Record the structured conclusion and evidence paths; do not reopen the same images without a
   stated unresolved question.

Index images and create a deduplicated review plan:

```bash
python3 scripts/manage_visual_registry.py index \
  --registry "$PROJECT_ROOT/scroll-world-assets/visual-registry.json" \
  --thumbnail-dir "$PROJECT_ROOT/scroll-world-assets/work/visual-cache/thumbnails" \
  --images "$PROJECT_ROOT"/scroll-world-assets/work/frames-desktop/*.png

python3 scripts/manage_visual_registry.py plan \
  --registry "$PROJECT_ROOT/scroll-world-assets/visual-registry.json" \
  --question-id desktop-seams-01 \
  --question "Do the desktop boundary frames remain continuous?" \
  --detail low \
  --contact-sheet "$PROJECT_ROOT/scroll-world-assets/reports/desktop-seams-01.jpg"
```

Do not read a video frame-by-frame with model vision.

## Tool-output governance

- Write verbose CLI output, provider JSON, ffmpeg logs, and QA details to project files.
- Return counts, statuses, paths, and bounded error tails to the model.
- Set low tool-output limits and filter with `jq`, `rg`, `tail`, or purpose-built scripts.
- Never print or read base64, data URLs, binary payloads, or entire session transcripts.
- Never inspect `.codex/sessions` during normal production or recovery.
- Do not paste full schemas/references repeatedly; read only the reference required by the
  active phase.
- Prefer deterministic scripts that reduce many artifacts to one compact JSON summary.

## Platform boundary

This skill can prevent and recover around multimodal context pressure, but it cannot
control Codex product internals. Do not claim it has fixed any of these platform concerns:

- whether inline image/base64 content is persisted in session logs;
- whether already-consumed visual tokens can be removed from the active task;
- which prior multimodal items Codex sends to remote compact;
- whether a failed compact operation rolls back and retries in place;
- how the UI displays the effective model window or warning thresholds.

Prefer file ids, paths, or short-lived URLs and explicitly disable inline base64 when a
tool supports that option. If the current surface exposes only an inline image result,
inspect one bounded contact sheet, write structured conclusions immediately, checkpoint,
and use a fresh task for the next visual batch. This reduces exposure; it does not change
session persistence.

The desired product-level design is reference-only session storage, content-hash
deduplication, summary-only compaction input, transactional compact rollback, and UI
warnings at 60%/75%/90%. Retain the skill's 85% operational hard stop because it leaves
recovery headroom before a 90% product-level critical warning.

## External-job safety

Before an external call, checkpoint:

- provider/model;
- operation and expected outputs;
- approval and estimated credits;
- idempotency key or local job label when available.

After submission, record the provider job id immediately. After download, verify the local
file and mark the job `verified`. On timeout or transport failure, leave the job `unknown`;
query provider state before retrying. Retry a transient call at most twice unless the user
approves more spend. Never rerun a paid job merely because the chat lost its response.

## Recovery protocol

For compact/stream/transport failure:

1. Stop retrying the failed chat after one ordinary retry.
2. Preserve the project directory; do not delete partial outputs.
3. Start a fresh task rooted at the project.
4. Use the R0 prompt in `scroll-world-assets/RECOVERY_PROMPT.md`.
5. Do not import old chat, JSONL, or `.codex/sessions`.
6. Validate or initialize `RUN_STATE.json` and `visual-registry.json`.
7. Produce a bounded filesystem inventory and reconcile external jobs.
8. Reuse completed visual conclusions by `question_id + visual_hash`; do not reopen their
   images.
9. Locate the last verified atomic artifact.
10. Mark uncertain work `partial` or the external job `unknown`.
11. Checkpoint before resuming exactly one phase.

If the state file is missing or corrupt, rebuild it from contracts, reports, provider job
files, local media, validators, and modification times. Do not infer completion from a
filename alone.

Use `manage_run_state.py inventory` for a compact report:

```bash
python3 scripts/manage_run_state.py inventory \
  --project-root "$PROJECT_ROOT" \
  --output "$PROJECT_ROOT/scroll-world-assets/reports/recovery-inventory.json"
```

## Completion and handoff

Completion requires phase `10`, all mandatory validations, final page outputs, and a final
state checkpoint with `project_status=complete`. Keep the recovery prompt and state file in
the project after delivery. They are operational artifacts, not temporary chat notes.
