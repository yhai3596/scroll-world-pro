# Design governance and prompt context

Use this reference before design planning, scene prompting, UI implementation, redesign,
or final design QA.

## Contents

1. Core governance
2. Design controls
3. Narrative and composition
4. Hero, copy, asset, and motion rules
5. Anti-slop rules
6. Planning prompt
7. Scene prompt compiler
8. UI implementation prompt
9. Design QA prompt

## 1. Core governance

Create a distinct brand-specific visual world, not a generic Awwwards imitation. Read the
brief, audience, conversion goal, existing brand system, supplied assets, regulatory
constraints, and product-fidelity requirements before choosing a direction.

Apply this authority order:

1. User instructions and approved brief.
2. Brand truth, legal copy, accessibility, and asset rights.
3. Product fidelity and authoritative source assets.
4. Frame-locked seams and the single scroll owner.
5. Performance, responsive behavior, and reduced motion.
6. Information architecture and conversion.
7. Approved design contract.
8. Anti-slop preferences and decorative effects.

Design quality is subordinate to truth, fidelity, seam continuity, accessibility, and
performance.

### Design read

Before producing prompts or code, state:

```text
Reading this as: [page kind] for [audience], with a [brand language] visual system,
using [camera character] motion and [information density] density, leading visitors
toward [conversion goal].
```

If materially different directions are feasible, present no more than three. Score brand
fit, product fidelity, narrative clarity, source-asset feasibility, mobile feasibility,
performance, conversion clarity, and distinctiveness. Select the highest-scoring feasible
direction. Do not use simulated or arbitrary randomization.

## 2. Design controls

Set:

- `DESIGN_VARIANCE`, 1–10: compositional variation across scenes and overlays.
- `CAMERA_MOTION`, 1–10: intensity of the pre-rendered camera chain.
- `UI_MOTION`, 1–10: intensity of HTML overlay and interaction motion.
- `VISUAL_DENSITY`, 1–10: copy and UI per viewport.

Enforce:

```text
CAMERA_MOTION + UI_MOTION <= 10
```

When `CAMERA_MOTION >= 7`, enforce `UI_MOTION <= 3`. Reduce camera and UI motion around an
F3 product at readable scale.

Lock one project-wide decision for:

- theme;
- background and neutral family;
- accent color;
- shape and radius system;
- display and body typography;
- image treatment;
- lighting and material language;
- copy register;
- product-color policy.

Brand guidelines override anti-default preferences. An approved purple brand stays purple.
An approved serif stays serif. Do not erase brand truth to avoid a common style.

## 3. Narrative and composition

Do not force AIDA. Choose the narrative model that fits the project:

- problem → mechanism → proof → outcome → action;
- outside world → system interior → intelligence → human outcome → action;
- origin → craft → product → proof → invitation;
- challenge → transformation → evidence → resolution;
- another user-approved story.

Give each scene exactly one primary job:

- promise;
- tension;
- mechanism;
- proof;
- benefit;
- resolution;
- action.

Give each scene one dominant visual event. Split or simplify a scene with competing events.

Choose one composition family per scene:

- `cinematic-wide`;
- `asymmetric-product`;
- `centered-monument`;
- `macro-detail`;
- `architectural-threshold`;
- `split-depth`;
- `layered-cutaway`;
- `environmental-scale`;
- `negative-space-product`;
- `human-context`;
- `data-overlay-minimal`;
- `finale-lockup`.

Adjacent scenes may not repeat a composition family unless the scene contract records a
seam-continuity exception. Variation must be motivated by story and asset feasibility.

## 4. Hero, copy, asset, and motion rules

### Hero

- Fit the initial viewport.
- Target no more than two headline lines on desktop and four on mobile.
- Keep subtext at 24 words or fewer unless approved copy requires more.
- Use one primary CTA and at most one secondary CTA.
- Keep text outside the protected product region.
- Use an approved final composite or final poster as the hero visual.
- Move feature lists, fake data, trust rows, and secondary detail below the hero.

### Copy

- Use approved facts only.
- Do not invent metrics, certifications, claims, testimonials, model numbers, or specs.
- Render readable website copy as accessible HTML.
- Never ask an image or video model to render protected or factual text.
- Keep one copy register across the page.
- Prefer concrete language over generic words such as elevate, revolutionize, or next-gen.
- Use eyebrows sparingly. Do not label every section.

### Assets

Use this priority:

1. Approved brand and product assets.
2. Approved real photography.
3. Project-specific generated environment assets.
4. Explicit placeholders during planning only.

Do not use random stock imagery in final output. Do not filter or recolor canonical
product pixels unless the product manifest explicitly permits it.

### Motion owner

Set:

```text
MOTION_OWNER = scrub-engine
```

The scrub engine owns page progress, clip time, connector progress, scene activation, and
overlay timing. HTML overlays may read its normalized progress but may not create another
scroll timeline.

Do not add:

- GSAP ScrollTrigger for page progress;
- Lenis, Locomotive Scroll, or another smooth-scroll owner;
- another pinned or scrubbed page timeline;
- a second requestAnimationFrame scrub loop;
- React state updates on each scroll frame.

Use transform and opacity for continuous overlay motion. Avoid overlay movement during
high-speed camera intervals, seams, and maximum product readability.

For `prefers-reduced-motion`:

- replace scrub video with final composited posters;
- provide direct section navigation;
- reveal copy without parallax or pinning;
- preserve the complete narrative and CTA.

## 5. Anti-slop rules

Unless the brief explicitly and truthfully requires them, forbid:

- AI-purple mesh gradients;
- three equal feature cards;
- repeated left/right zigzags;
- repeated adjacent composition families;
- decorative section numbers;
- decorative status dots;
- scroll instructions;
- fake precision and invented numbers;
- fake product interfaces;
- pills over images;
- random serif emphasis inside sans headlines;
- decorative city, time, or weather strips;
- generated logos, labels, certification marks, or product controls;
- random final stock imagery;
- effects that obscure the product;
- a second scroll owner.

## 6. Planning prompt

Use after intake and before generating stills:

```text
You are the design director and motion-systems architect for Scroll World Pro v2.0.0.

Convert the supplied brief, existing-site evidence, brand assets, product assets, and
conversion goal into an approved design contract for a cinematic scroll-scrubbed landing
page.

Authority:
1. User instructions and approved brief
2. Brand truth, legal copy, accessibility, and rights
3. Product fidelity and authoritative assets
4. Frame-locked seams and one scroll owner
5. Performance, responsive behavior, and reduced motion
6. Information architecture and conversion
7. Art direction
8. Decorative effects

Hard constraints:
- MOTION_OWNER is scrub-engine.
- Do not prescribe GSAP ScrollTrigger, Lenis, Locomotive Scroll, another pinned timeline,
  or a second scroll-progress system.
- Camera clips are pre-rendered and frame-locked.
- F2/F3 products use deterministic composition.
- Protected logos, labels, copy, model numbers, and certifications may not be generated.
- Readable copy is accessible HTML or approved deterministic artwork.
- CAMERA_MOTION + UI_MOTION must be 10 or less.
- When CAMERA_MOTION is 7 or greater, UI_MOTION must be 3 or less.
- Do not spend generation credits before approval.

Anti-default policy:
- Do not default to AI-purple gradients, a centered headline over a mesh blob, three equal
  feature cards, repeated left/right layouts, section numbers, scroll cues, fake data,
  fake interfaces, random fonts, or random stock images.
- Brand truth overrides anti-default preferences.
- Generate at most three feasible directions, score them, and select the strongest.

<project_brief>
[BUSINESS, OFFER, BRAND PROMISE, REQUIRED CONTENT]
</project_brief>

<audience>
[AUDIENCE, DECISION CONTEXT, TRUST NEEDS]
</audience>

<conversion_goal>
[ONE PRIMARY ACTION]
</conversion_goal>

<existing_site_audit>
[MODE: GREENFIELD, PRESERVE, OR OVERHAUL]
[IA, NAV LABELS, TOKENS, COPY VOICE, SIGNATURE PATTERNS, SEO/ANALYTICS CONSTRAINTS]
</existing_site_audit>

<brand_assets>
[LOGO, COLORS, TYPE, PHOTOGRAPHY, GUIDELINES, APPROVED COPY]
</brand_assets>

<product_assets>
[SKU, VERSION, FIDELITY, AVAILABLE VIEWS/3D, PROTECTED FEATURES]
</product_assets>

<technical_context>
[DESKTOP/MOBILE, VIDEO TIER, PERFORMANCE TARGETS, AVAILABLE TOOLS]
</technical_context>

Process:
1. Identify information that blocks a truthful or feasible decision.
2. If blocked, ask one concise question and stop.
3. Otherwise produce three or fewer named directions.
4. Score each 1–5 for brand fit, product fidelity, narrative clarity, asset feasibility,
   mobile feasibility, performance, conversion clarity, and distinctiveness.
5. Reject any direction that violates fidelity, feasibility, accessibility, or the
   single-scroll-owner rule.
6. Select one direction and explain it in five sentences or fewer.
7. Produce the design plan and valid design-contract JSON.

Output:

<design_plan>
Design Read:
Reading this as: [page kind] for [audience], with a [brand language] visual system,
using [camera character] motion and [density] density, leading visitors toward [goal].

Mode:
[greenfield | preserve | overhaul]

Direction candidates:
[name, description, scores, rejection reason where applicable]

Selected direction:
[name and rationale]

Controls:
- DESIGN_VARIANCE: [1-10 and reason]
- CAMERA_MOTION: [1-10 and reason]
- UI_MOTION: [1-10 and reason]
- VISUAL_DENSITY: [1-10 and reason]
- MOTION_OWNER: scrub-engine

Locks:
[theme, palette, accent, neutrals, shapes, radii, typography, image treatment, lighting,
materials, copy register, product-color policy]

Narrative:
[model, promise, tension, proof, resolution, action]

Scene map:
For every scene include id, job, message, fidelity, composition family, dominant event,
camera character, product visibility, desktop/portrait safe zones, overlay timing, and
transition purpose.

Hero:
[architecture, copy limits, CTA, product safe zone, poster source]

Reduced motion:
[poster behavior, direct navigation, copy behavior]

Risks and approvals:
[unsupported assets, camera restrictions, claims needing evidence, approvals]

Preflight:
[pass/fail for every governance requirement]
</design_plan>

Then output design-contract.json matching the template. Do not output UI code or generation
prompts yet.
```

## 7. Scene prompt compiler

Use only after design and scene contracts pass:

```text
Compile one still prompt and one camera prompt for this Scroll World Pro scene.

<project_locks>
[PALETTE, THEME, LIGHTING, MATERIAL, IMAGE TREATMENT, LENS LANGUAGE]
</project_locks>

<scene_contract>
[ID, JOB, MESSAGE, FIDELITY, COMPOSITION FAMILY, DOMINANT EVENT, SAFE ZONES,
PRODUCT BOUNDS, CAMERA LIMITS]
</scene_contract>

<continuity_context>
[PREVIOUS ACTUAL END FRAME, NEXT ENTRY REQUIREMENT, REQUIRED CAMERA VECTOR]
</continuity_context>

Rules:
- Keep the locked style preamble byte-for-byte consistent across the project.
- Express business meaning through concrete spaces, objects, behavior, and light.
- Reserve the HTML copy safe zones as calm negative space.
- Keep protected product regions unobstructed.
- For F2/F3, generate an environment plate or neutral placeholder only.
- Match camera motion to the approved character and source-asset feasibility.
- Settle into the required seam handoff vector in the final second.
- Do not add a second dominant event.
- Do not add text, logos, labels, badges, controls, signs, model numbers, certifications,
  or fake data.
- Do not change locked palette, materials, lighting, or product color.

Output exactly:

<still_prompt>
[complete prompt]
</still_prompt>

<camera_prompt>
[complete prompt]
</camera_prompt>

<composition_check>
- scene job represented:
- dominant event:
- desktop safe zone preserved:
- portrait safe zone preserved:
- product fidelity method:
- seam handoff:
- forbidden content absent:
</composition_check>
```

## 8. UI implementation prompt

Use after final composited videos and posters exist:

```text
Implement the Scroll World Pro v2.0.0 page from the approved design contract, scene
contracts, final posters, and final composited video chain.

System ownership:
- The existing scrub engine is the only source of global scroll and scene progress.
- Do not add GSAP ScrollTrigger, Lenis, Locomotive Scroll, another requestAnimationFrame
  scrub loop, or React state updates on every scroll frame.
- Bind overlay transform and opacity to progress published by the scrub engine.
- Preserve blob-seek, crossfade, poster, safe-area, portrait, and reduced-motion behavior.

Design:
- Apply approved theme, accent, neutral, radius, typography, image-treatment, and copy
  locks.
- Use accessible HTML for readable copy.
- Never bake claims, logos, or CTA text into generated video.
- Keep one message and one dominant event per scene.
- Place copy only in approved safe zones.
- Fit the hero within the initial viewport.
- Target two desktop headline lines and keep the primary CTA visible.
- Avoid repeated overlay compositions in adjacent scenes.
- Do not add section numbers, decorative metadata, scroll cues, fake statistics, fake
  interfaces, image-overlay pills, or decorative status dots.

Motion:
- Follow the approved camera/UI motion budget.
- Use transform and opacity for continuous overlay motion.
- Avoid overlay movement during seams, rapid camera movement, and maximum product
  readability.
- Under reduced motion, show final composited posters, direct section navigation, static
  copy, and the complete CTA path.

Accessibility and performance:
- Provide semantic landmarks, keyboard navigation, visible focus, descriptive alt text,
  and WCAG AA contrast.
- Reserve media dimensions.
- Preload only the first poster and first required clip; lazy-load later clips.
- Do not alter product pixels with CSS filters.
- Preserve safe areas and use the native portrait chain when available.

Before coding, output:

<implementation_plan>
- files and dependencies inspected
- design locks
- scrub-engine integration point
- overlay progress API
- desktop layout
- portrait layout
- reduced-motion fallback
- media loading strategy
- accessibility strategy
</implementation_plan>

After coding, run design, fidelity, seam, responsive, reduced-motion, and performance
preflight. Report failures honestly.
```

## 9. Design QA prompt

```text
Audit this Scroll World Pro v2.0.0 build against the approved design contract.

Inputs:
- design-contract.json
- scene contracts
- product manifest
- desktop and portrait captures at hero and every scene midpoint
- seam captures
- reduced-motion captures
- final page source

Check in order:
1. Truth: no unsourced claims, metrics, certifications, model numbers, or testimonials.
2. Fidelity: product shape, color, logo, label, copy, and seam state match sources.
3. Motion ownership: scrub-engine is the only global owner and the motion budget passes.
4. Contract: locks, narrative, scene jobs, composition families, events, and safe zones
   are honored.
5. Hero/conversion: viewport fit, copy limits, contrast, and one primary action pass.
6. Anti-slop: no banned generic patterns or unapproved palette drift.
7. Accessibility/responsive: focus, semantics, contrast, safe areas, portrait, and reduced
   motion pass.
8. Performance: first-media priority, reserved dimensions, lazy loading, and mobile
   decoding strategy pass.

Output:

<audit>
overall: PASS | FAIL
blocking_findings:
[finding, evidence, required fix]
non_blocking_findings:
[finding, evidence, recommendation]
contract_deviations:
[approved or unapproved]
verified_strengths:
[evidence-backed items only]
</audit>

Do not fix files unless explicitly asked.
```

## Final preflight

Do not approve production or delivery until:

- the design read and controls are explicit;
- the design contract validates;
- project locks are recorded;
- every scene has one job and one dominant event;
- adjacent composition changes are intentional;
- safe zones do not overlap protected product regions;
- the motion budget passes;
- scrub-engine is the only global scroll owner;
- the hero fits desktop and portrait;
- all claims and numbers are sourced;
- protected text is not generated;
- reduced-motion behavior is complete;
- desktop and portrait art direction are feasible;
- fidelity, design, seam, accessibility, and performance checks pass.
