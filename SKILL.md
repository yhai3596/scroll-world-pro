---
name: scroll-world-pro
description: Build or recover design-governed immersive scroll-scrubbed landing pages with a continuous, frame-locked camera chain while preserving real product shape, logos, label artwork, and packaging text through managed source assets and deterministic compositing. Use for product-led scroll worlds, cinematic brand journeys, diorama or photoreal landing pages, existing-brand redesigns, interrupted production runs, context-safe visual QA, and projects requiring authentic photography, SKU/version control, anti-slop art direction, brand-accurate hero stills, or pixel-faithful product presentation instead of AI-redrawn packaging.
---

# Scroll World Pro v2.1.1

Build on the core scroll-world method while adding design-governance and product-fidelity
gates plus a durable, recoverable production state:

`bootstrap/checkpoint → brief/audit → design contract → narrative/scene plan → fidelity/asset contracts → environment plates → controlled product masters → base camera chain → deterministic product composite → design/fidelity QA → scrub page → final checkpoint`.

Never modify the sibling `scroll-world` skill. This skill is standalone and carries local
copies of the core prompts, pipeline, scrub engine, page template, and knockout utility.
The unchanged design-contract format remains at `2.0.0` for backward compatibility; the
skill and operational protocol version are `2.1.1`.

## Authority order

When rules conflict, apply:

1. User instructions and approved brief.
2. Brand truth, legal copy, accessibility, and asset rights.
3. Product fidelity and authoritative source assets.
4. Frame-locked seams and the single scroll owner.
5. Performance, responsive behavior, and reduced motion.
6. Information architecture and conversion.
7. Approved design contract.
8. Anti-slop preferences and decorative effects.

An aesthetic device must never weaken levels 1 through 6.

## Non-negotiable rules

1. Preserve the core scroll mechanic: scroll scrubs pre-rendered camera clips.
2. Preserve frame-locked seams. For architecture B, connector endpoints are neighbouring
   rendered clips' actual frames. For architecture A, each leg starts from the previous
   leg's actual last frame.
3. Never claim that prompt-conditioned image or video generation is pixel-faithful.
4. Do not ask a generative model to redraw protected logos or packaging text.
5. For F2/F3 scenes, generate an environment plate or neutral placeholder, then composite
   the approved product asset deterministically.
6. Apply final product layers after all generative video work. A generated connector must
   never receive protected packaging artwork and then be trusted to preserve it.
7. A seam passes only when both the background frame and the product-layer state are
   continuous.
8. Stop before rendering if the supplied assets cannot support the planned camera angle.
9. Set `MOTION_OWNER = scrub-engine`. Do not add GSAP ScrollTrigger, Lenis, Locomotive
   Scroll, another pin/scrub system, or React state updates on every scroll frame.
10. Render readable website copy as accessible HTML or approved deterministic artwork,
    never as generated video text.
11. Do not spend generation credits until the design contract and fidelity plan are
    approved.
12. Use brand evidence and scored design options, not simulated randomization, to vary
    layouts and art direction.
13. Treat project files, `RUN_STATE.json`, and validators as durable memory. Chat history is
    disposable and must never be the only record of progress, approvals, jobs, or next work.
14. Work inside one production phase at a time. Checkpoint before and after paid batches,
    at every phase boundary, and before crossing 75% of the effective context window.
15. At 85% context use, stop all new analysis and generation; write state and a recovery
    handoff only. Never wait for automatic compaction to rescue the run.
16. Never read `.codex/sessions`, old JSONL chats, base64, or data URLs for recovery.
17. Review at most six images per batch. Use bounded contact sheets and deterministic
    metrics before model vision; reserve high detail for selected fidelity/seam evidence.
18. A remote success without a verified local artifact is not complete. Record uncertain
    external jobs and reconcile them before retrying or spending again.
19. Register every image by normalized-pixel SHA-256 before model vision. Re-encoded copies
    with the same pixels share one visual identity; never reopen a completed
    `question_id + visual_hash` review.
20. Prefer tools that return file ids, paths, or short-lived URLs. Keep inline base64
    disabled whenever the tool exposes that option. When no reference-based visual tool is
    available, inspect one bounded contact sheet and immediately persist its structured
    conclusion.
21. Do not claim that this skill can change Codex session persistence, remove visual tokens
    already in active context, filter the platform's compact payload, roll back a failed
    compact operation, or alter the product UI. Prevent and recover around those limits.

## Bootstrap

Require the core scroll-world dependencies: Higgsfield CLI, ffmpeg/ffprobe, and an image
tool. Require Python 3 and Pillow for Pro asset preparation and compositing:

```bash
python3 -c "import PIL"
```

Use Tesseract only when installed; OCR validation degrades to a manual packaging-text
check when it is absent. Before using Higgsfield, read:

- `references/core-prompts.md`
- `references/core-pipeline.md`

Before design planning, scene prompting, UI implementation, or redesign work, read:

- `references/design-governance.md`

Before any F2/F3 work, read:

- `references/asset-intake.md`
- `references/fidelity-pipeline.md`
- `references/fidelity-qa.md`

Before multi-stage production, image/video QA, external generation, or recovery, read:

- `references/operational-resilience.md`

## Step 0 — Initialize durable state and budgets

For a new project, initialize the package before Step 1:

```bash
python3 scripts/init_pro_project.py --output ./scroll-world-assets
python3 scripts/manage_run_state.py validate \
  --state ./scroll-world-assets/RUN_STATE.json
```

For an existing project without state, initialize state without replacing other files:

```bash
python3 scripts/manage_run_state.py init \
  --project-root "$PWD" \
  --state ./scroll-world-assets/RUN_STATE.json
```

For an existing v2.1.0 state, add the v2.1.1 visual registry without replacing project
artifacts:

```bash
python3 scripts/manage_run_state.py upgrade \
  --state ./scroll-world-assets/RUN_STATE.json
```

Keep `scroll-world-assets/RUN_STATE.json`,
`scroll-world-assets/visual-registry.json`, and
`scroll-world-assets/RECOVERY_PROMPT.md` through delivery. Apply the context, visual,
tool-output, external-job, checkpoint, and R0 recovery protocol in
`references/operational-resilience.md`.

Map phases `1`–`10` to the numbered steps below. Use `R0` only to rebuild state after an
interruption. Update the state after every approval, paid job submission, verified local
artifact, failure, and phase boundary. Do not start a new phase with invalid state.

## Step 1 — Interview and scene plan

Follow the core scroll-world interview for subject, brand kit, art direction, ordered
sections, native mobile choice, video tier, calibrated credits, and approval before spend.
Detect one project mode:

- `greenfield`: no existing site or a fully approved fresh visual direction;
- `preserve`: modernize while retaining brand, information architecture, copy voice,
  navigation labels, analytics contracts, and accessibility wins;
- `overhaul`: create a new visual language while preserving approved content, routes,
  legal copy, and conversion requirements.

Add these Pro questions:

1. Which real products/SKUs must appear?
2. Which product version is authoritative?
3. Which scenes require exact silhouette, logo, or readable packaging text?
4. What source assets exist: transparent packshot, multiple angles, vector logo, label
   artwork, approved copy, dimensions, or a GLB/GLTF model?
5. May lighting, reflections, shadows, scale, or perspective change?
6. Is product visibility required across a clip seam?

Plan the journey before asking for uploads. For every section, declare a fidelity level
and produce a shot-specific asset request. Do not collect an unstructured photo dump.
Checkpoint the approved scene plan and credit estimate before Step 2.

## Step 2 — Pass the design-governance gate

Use `references/design-governance.md` and create a design contract before still or video
generation:

1. Audit the existing site and brand when mode is `preserve` or `overhaul`.
2. Declare one design read for page kind, audience, brand language, camera character,
   information density, and conversion goal.
3. Generate at most three feasible visual directions. Score brand fit, narrative clarity,
   product fidelity, asset feasibility, mobile feasibility, performance, conversion, and
   distinctiveness. Do not select randomly.
4. Set `DESIGN_VARIANCE`, `CAMERA_MOTION`, `UI_MOTION`, and `VISUAL_DENSITY` from 1–10.
5. Enforce `CAMERA_MOTION + UI_MOTION <= 10`; when `CAMERA_MOTION >= 7`, enforce
   `UI_MOTION <= 3`.
6. Lock theme, palette, accent, neutrals, shape/radius system, typography, image treatment,
   lighting, material language, copy register, and product-color policy.
7. Choose a project-specific narrative spine instead of forcing AIDA.
8. Give every scene one job, one dominant event, one composition family, desktop/portrait
   copy-safe zones, and an overlay timing window.
9. Keep copy-safe zones outside protected product regions and critical seam intervals.
10. Copy `assets/design-contract.template.json`, complete it, and run:

```bash
python3 scripts/validate_design_contract.py \
  --contract ./scroll-world-assets/design-contract.json \
  --report ./scroll-world-assets/reports/design-validation.json
```

Stop if validation fails. Present the design read, selected direction, scene map, fidelity
plan, and risks for approval before spending credits.
Checkpoint the approval and validator paths; never rely on the chat reply alone.

## Step 3 — Assign fidelity

Use the lowest level that satisfies the scene:

| Level | Promise | Method |
|---|---|---|
| F0 | Brand atmosphere only | Prompt generation |
| F1 | Recognizable shape/color/material | Reference-conditioned generation; no exact-text promise |
| F2 | Accurate product in approved key still/poster | Deterministic composite from canonical source |
| F3 | Accurate product in every visible video frame | Deterministic tracked 2D/2.5D/3D layer |

Use F0/F1 for distant environments. Use F2 for posters and static hero moments. Use F3
only when the product must remain authentic while the camera moves.

Camera feasibility:

- One front packshot: front-biased view, translation, scale, and mild perspective only.
- Multi-angle packshots: limited 2.5D view change.
- GLB/GLTF or a prepared 3D asset: broad orbit, perspective, occlusion, and reflections.
- Never plan a half-orbit from one photograph. Restrict the move or request more assets.

## Step 4 — Create and validate the asset package

Copy `assets/design-contract.template.json`, `assets/product-manifest.template.json`, and
`assets/scene-contract.template.json` into the project, or initialize them with:

```bash
python3 scripts/init_pro_project.py --output ./scroll-world-assets
```

Keep source files under `sources/`; never overwrite them. Record paths relative to the
manifest, version, physical dimensions when known, allowed transformations, protected
features, and rights confirmation.

Run:

```bash
python3 scripts/validate_assets.py \
  --manifest ./scroll-world-assets/product-manifest.json \
  --report ./scroll-world-assets/asset-validation.json
```

Do not enter F2/F3 production until validation passes. If it fails, request the exact
missing assets, reduce the camera motion, or explicitly downgrade fidelity with approval.
Record the validation result and authoritative source paths in `RUN_STATE.json`.

## Step 5 — Generate environment plates

For F0/F1, use the core scene-still prompts.

For F2/F3, generate the scene without branded packaging:

```text
[IDENTICAL STYLE PREAMBLE]
Subject: [SCENE], with an unobstructed neutral product placeholder at [PLACEMENT].
Match the placeholder proportions to [DIMENSIONS]. Preserve clear foreground/background
separation for later compositing. No product graphics, no logos, no labels, no readable
text, no invented badges.
```

Review the environment, placeholder geometry, lighting direction, free product area, and
camera feasibility before spending on video. Also confirm that the approved desktop and
portrait copy-safe zones remain visually calm and unobstructed.

Register the images before vision. The registry deduplicates exact files and re-encoded
copies by normalized pixels and creates 512px thumbnail references:

```bash
python3 scripts/manage_visual_registry.py index \
  --registry ./scroll-world-assets/visual-registry.json \
  --thumbnail-dir ./scroll-world-assets/work/visual-cache/thumbnails \
  --images ./scroll-world-assets/work/candidates/*.png
```

Create one review plan with a stable `question-id`. The plan excludes hashes that already
have a completed conclusion for that question and emits a <=1024px contact sheet:

```bash
python3 scripts/manage_visual_registry.py plan \
  --registry ./scroll-world-assets/visual-registry.json \
  --question-id environment-feasibility-01 \
  --question "Is the placeholder geometry and copy-safe area usable?" \
  --detail low \
  --contact-sheet ./scroll-world-assets/reports/environment-feasibility-01.jpg
```

Inspect no more than the six hashes in that plan. Always specify `low` for overview or
`high` for a selected fidelity question; never omit detail or use `auto`/`original`.
Checkpoint before and after each external batch.

## Step 6 — Build controlled product masters

Prepare a transparent canonical product layer. Preserve the supplied logo and packaging
pixels; do not recreate them with image generation.

For a simple front-biased F2/F3 shot:

```bash
python3 scripts/composite_product.py \
  --background work/environment.png \
  --product sources/product-front.png \
  --output work/master.png \
  --x 0.50 --y 0.58 --width 0.32 --anchor center \
  --shadow-opacity 0.28 --shadow-blur 18
```

Coordinates and width are normalized to the background. Save the transform in the scene
contract. Review the master at 100% zoom and compare it with the canonical packshot.

The supplied source pixels may be scaled and color-managed, but must not be hallucinated.
If readable copy is mandatory, prefer original label artwork or the original packshot over
OCR-driven text recreation.

## Step 7 — Generate the base camera chain

Choose the core architecture:

- Architecture A: continuous forward take for grounded/walkthrough work.
- Architecture B: dive plus aerial connectors for miniature/diorama worlds.

Generate environment/placeholder motion using the local core pipeline. Keep one
frame-locking model for the chain. Extract actual rendered boundary frames exactly as the
core method requires.

Record provider job ids at submission. Mark a leg complete only after the downloaded file
passes ffprobe and its boundary frames exist. If a call times out, keep the job `unknown`
until provider reconciliation; do not submit a duplicate paid job blindly.

For F2-only sections, the accurate product may exist in the poster but not throughout the
moving clip; disclose that boundary. For F3, continue to Step 8.

## Step 8 — Composite F3 product tracks

Composite the protected product only after the full generative base chain exists.

The deterministic product compositor supports:

- fixed placement;
- translation and scale;
- mild planar perspective prepared externally;
- no complex foreground occlusion;
- front-biased product angles.

Use a per-clip transform plan derived from the scene contract. For static placement, apply
the same canonical layer to every frame or use a video compositor. For moving products,
use a tracked transform in OpenCV, Blender, After Effects, or Nuke; do not improvise a
generative replacement.

At each seam, enforce one of:

1. product is fully occluded/offscreen on both sides; or
2. the next clip inherits the exact final product transform, opacity, mask, and grade.

The background chain and product tracks form one global timeline. Product state must not
restart per clip.

## Step 9 — Design and fidelity QA

Run the deterministic source/layer checks:

```bash
python3 scripts/verify_fidelity.py \
  --reference sources/product-front.png \
  --candidate work/product-layer.png \
  --approved-text sources/approved-copy.txt \
  --report work/fidelity-report.json
```

Then run the visual checks in `references/fidelity-qa.md`:

- silhouette/aspect ratio;
- logo placement and proportions;
- approved packaging copy;
- unauthorized labels or invented text;
- color and version;
- product transform on both sides of every seam;
- original core seam QA;
- native portrait QA when mobile is selected.

Use deterministic metrics and one labelled contact sheet per QA question before opening
individual images. After the visual decision, record a concise conclusion against every
planned hash with `manage_visual_registry.py conclude`; this increments context counters
only for new reviews. Keep the conclusion, hashes, and evidence paths in active context,
not the image payload. Count visual inputs in `RUN_STATE.json`; checkpoint at 18 visual
inputs or six high-detail inputs in one phase even when token telemetry is unavailable.

F3 requires all mandatory checks to pass. If OCR is unavailable, mark text validation
`manual_required`; never silently treat it as passed.

Also run the design audit in `references/design-governance.md`. Fail the build when:

- the page diverges from unapproved design locks;
- a scene has multiple competing dominant events;
- adjacent scenes repeat a composition without a seam-continuity reason;
- overlays collide with protected product regions or critical seams;
- unsourced claims, fake metrics, decorative section numbers, scroll cues, random stock
  imagery, generated protected text, or a second scroll owner appear;
- desktop, native portrait, or reduced-motion behavior violates its contract.

## Step 10 — Encode and assemble

Encode only the final composited masters with the core native-resolution, small-GOP,
audio-free settings. Copy `references/scrub-engine.js` and optionally
`references/index-template.html` into the user's project. Keep the original mobile,
reduced-motion, blob-seek, crossfade, and safe-area behavior.

Bind HTML overlay transforms and opacity to normalized progress exposed by the scrub
engine. Use only transform and opacity for continuous overlay motion. Do not create an
independent scroll timeline. If `CAMERA_MOTION >= 7`, keep overlay motion restrained and
avoid movement during seams, rapid camera intervals, and maximum product readability.

Posters must come from the final composited first frame, not an earlier environment plate.
For a native 9:16 build, create and validate a separate portrait product track; do not
reuse landscape transforms.

After assembly, set `project_status=complete` only when all mandatory validation fields pass
and final local files exist. Keep the state and recovery prompt in the delivered project.

## Required handoff

Report:

- skill version (`2.1.1`);
- `RUN_STATE.json`, recovery prompt, last checkpoint, guard state, and next action;
- visual-registry path, latest `question_id`, reviewed hashes, detail levels, structured
  conclusions, and any unresolved visual questions;
- project mode, design read, selected direction, and governance controls;
- design-lock and design-contract validation results;
- scene order and architecture;
- fidelity level per scene;
- authoritative SKU/version and source files;
- any fidelity downgrade or unsupported camera move;
- asset validation result;
- static/video fidelity QA result;
- seam QA result;
- whether product text checks were automated or manual;
- whether mobile is native portrait, approved crop fallback, or absent;
- reduced-motion behavior and confirmation that `scrub-engine` is the sole scroll owner.

## Failure rules

- Missing authoritative product version: stop F2/F3.
- Missing transparent source: offer a deterministic knockout and manual review.
- One photo plus large orbit: request more views/3D or restrict the move.
- AI-mutated logo/text: replace with deterministic composite; do not keep re-rolling.
- Product continuity fails at a seam: inherit the exact product state or hide the product
  across that seam.
- Base seam fails: repair with actual rendered frames before touching product QA.
- Candidate OCR differs from approved copy: fail F3 and inspect manually.
- Invalid design contract or failed motion budget: stop before generation.
- Conflicting scroll owner: remove the added pin/scrub/smooth-scroll system.
- Copy overlaps a protected product region: change the safe zone or composition.
- Unsourced claims, metrics, or certifications: remove them or request approved evidence.
- Brand truth conflicts with an anti-default rule: preserve the brand and document the
  justified override.
- Context reaches 75% or a visual/tool fallback limit: finish the current atomic write,
  checkpoint, render the recovery prompt, and end the turn.
- Context reaches 85%: stop all new tools except state/handoff writes and mark
  `recovery_required`.
- Remote compact/stream/transport failure: retry the old chat at most once, then start a
  fresh task with `RECOVERY_PROMPT.md`; never import the old session.
- A completed `question_id + visual_hash` appears again: reuse its structured conclusion;
  do not send the image to vision again.
- A visual tool can return a URL/path or inline base64: choose the reference form and keep
  inline base64 disabled. If the surface forces inline image content, use only the bounded
  contact sheet, checkpoint its conclusion, and start a fresh task before more visual work.
- Missing/corrupt state: run R0, rebuild it from verified project files, and do not
  regenerate until the recovery audit identifies the last valid atomic artifact.
- Unknown paid job: query provider state and verify local output before any retry.
