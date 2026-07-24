# Fidelity pipeline

## Contents

1. Product separation
2. Environment plates
3. Controlled masters
4. Base video chain
5. Final composite
6. Seam continuity
7. Mobile

## 1. Product separation

Treat protected packaging as a deterministic visual layer. The AI renderer may create the
world, lighting concept, empty display plinth, and placeholder geometry. It may not create
the final logo, label, or approved copy.

## 2. Environment plates

Generate a clean background or neutral placeholder with enough separation for compositing.
Record intended placement as normalized x/y/width, anchor, depth order, and whether
occlusion is allowed.

## 3. Controlled masters

Create the approved opening still by compositing a canonical transparent product source
over the environment. Use the master for the poster and, when helpful, the initial video
condition. Do not assume the video model will preserve it after frame zero.

## 4. Base video chain

Generate all camera motion and frame-locked connectors with the core pipeline. For exact
product work, keep branded artwork out of generative connectors whenever possible.

## 5. Final composite

Composite the canonical product after generation:

- fixed front product: Pillow/ffmpeg overlay;
- planar motion: tracked homography;
- multi-view 2.5D: approved view selection and interpolation;
- broad orbit/occlusion: 3D renderer or professional compositor.

Keep a transform record per clip. A transform includes position, scale, rotation,
perspective, opacity, mask identifier, and color grade.

## 6. Seam continuity

The product layer has its own handoff contract:

```text
clip_i.product(end) == clip_i+1.product(start)
```

Equality means the same source version, transform, opacity, mask, grade, and depth order.
If that is impractical, make the product absent or fully occluded on both sides.

Never generate a new product state independently at the start of each clip.

## 7. Mobile

Native portrait is a separate camera chain and a separate product track. Recalculate
placement, scale, masks, and readable-copy size for 9:16. Extract posters from the final
portrait composites.

