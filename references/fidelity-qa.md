# Fidelity QA

## Contents

1. Asset gate
2. Still QA
3. Video QA
4. Seam QA
5. Pass policy

## 1. Asset gate

- Authoritative SKU/version is named.
- Source paths resolve.
- F2/F3 has a canonical product image.
- F3 camera range is supported by the source views or 3D model.
- Logo and approved copy sources exist when they must be readable.
- Rights confirmation is recorded.

## 2. Still QA

Inspect at 100%:

- silhouette and aspect ratio;
- product version and colorway;
- logo proportions, clear space, and placement;
- label artwork and punctuation;
- unexpected badges, letters, or duplicated features;
- contact shadow and perspective;
- edge halos from knockout.

Automation may check alpha-silhouette overlap, aspect ratio, pixel difference between
canonical and product layer, and OCR. It cannot replace a brand-owner review.

## 3. Video QA

Review start, 25%, 50%, 75%, and end frames plus every moment where the product is largest
or most readable. Check:

- no label crawling or letter mutation;
- no geometry breathing;
- no product-version switch;
- no detached shadow;
- no unexpected occlusion;
- no scale jump.

## 4. Seam QA

Check both layers:

- base imagery immediately before/after the seam;
- product source version;
- transform, opacity, mask, grade, and z-order;
- readable label continuity;
- poster-to-first-frame match.

## 5. Pass policy

- F0/F1: report that product accuracy is approximate.
- F2: approved key still/poster must pass; moving video may be approximate only if
  disclosed and accepted.
- F3: every protected visible frame and every seam must pass.
- OCR unavailable: set `manual_required`.
- Any unauthorized or mutated protected text: fail.

