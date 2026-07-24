# Scroll World Pro recovery prompts

Project root: `{{PROJECT_ROOT}}`

State file: `{{STATE_PATH}}`

Skill version: `{{SKILL_VERSION}}`

## R0 — recover an interrupted project in a new task

```text
/goal

Use $scroll-world-pro {{SKILL_VERSION}} to recover and continue the project at
{{PROJECT_ROOT}} from durable files.

Do not import, summarize, or read the old chat or any file under .codex/sessions.
Do not print binary data, base64, full image payloads, or large JSON/log files.
Prefer file ids, paths, or short-lived URLs and disable inline base64 whenever supported.

Run recovery phase R0 only:
1. Read {{STATE_PATH}} if it exists and validate it with manage_run_state.py.
2. Validate scroll-world-assets/visual-registry.json. Reuse completed
   question_id + visual_hash conclusions instead of reopening images.
3. Create a bounded filesystem inventory with manage_run_state.py inventory.
4. Verify existing contracts, reports, stills, videos, boundary frames, source assets,
   scripts, and page files. Use ffprobe and existing validators; do not regenerate.
5. Classify every phase as complete, partial, invalid, pending, or blocked.
6. Treat external jobs without a verified local output as unknown; check provider state
   before retrying and never duplicate a paid job blindly.
7. Create or update {{STATE_PATH}} and a concise recovery audit under
   scroll-world-assets/reports/.
8. Record the exact next atomic action, success criteria, approvals, and estimated credits.

Context safety:
- Review at most six images per batch.
- Register normalized-pixel hashes first and plan reviews with a stable question_id.
- Use a <=1024px contact sheet with low detail for overview.
- Use high detail only for selected logo, packaging-text, product-fidelity, or seam checks.
- Never omit detail or use auto/original detail for batch review.
- Return compact summaries; write verbose evidence to project files.

Do not call an external generator and do not cross into the next production phase.
Stop after the R0 checkpoint and report the state file, current phase, next action, and
whether approval or credits are required.
```

## Resume — continue exactly one phase

```text
Use $scroll-world-pro {{SKILL_VERSION}}.
Read and validate {{STATE_PATH}}. Treat it and verified project files as the only
cross-task context. Do not read old chats or .codex/sessions.
Read visual-registry.json and reuse completed question_id + visual_hash conclusions.

Execute only current_phase until its recorded success criteria pass. Do not repeat
validated work. Before any paid or external generation, confirm that the required
approval is recorded and reconcile any unknown external job.

Apply the context and visual-input budgets in the state file. Write verbose logs to disk,
return only bounded summaries, and update the visual registry and state after every visual
decision, external job, and atomic artifact. Never omit image detail or use auto/original.
At the phase boundary, checkpoint the state, render the next recovery prompt, report the
next action, and stop.
```

## Emergency — compact, transport, or stream failure

```text
This is a fresh recovery task for {{PROJECT_ROOT}} after a compact/transport/stream
failure. Do not retry or import the failed chat. Do not read .codex/sessions.

Use $scroll-world-pro {{SKILL_VERSION}} and run R0 from durable project files. Validate
{{STATE_PATH}} and visual-registry.json, inventory outputs, reuse hash-matched visual
conclusions, reconcile unknown external jobs, and identify the last fully verified atomic
artifact. Resume only after writing a new checkpoint. Never regenerate an existing valid
paid artifact.
```
