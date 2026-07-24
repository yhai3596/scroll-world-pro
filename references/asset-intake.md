# Asset intake

Use this reference when planning or validating F2/F3 scenes.

## Intake order

1. Plan the story and provisional camera path.
2. Assign F0–F3 to every scene.
3. Create a shot-specific asset request.
4. Receive files into an immutable `sources/` directory.
5. Record the authoritative SKU/version and rights confirmation.
6. Validate before generation.

## Minimum source sets

### Front-biased F2/F3

- high-resolution front packshot;
- transparent PNG preferred;
- vector logo or lossless logo;
- approved packaging copy;
- authoritative version identifier.

### Limited 2.5D

- front, left/right 45°, left/right sides, back, and top;
- consistent lighting and focal length;
- physical dimensions;
- label artwork where available.

### Broad orbit or complex perspective

- GLB/GLTF preferred;
- PBR textures or label artwork;
- verified dimensions and orientation;
- render/reference turntable.

## Capture quality

- Use even light and avoid clipped highlights.
- Avoid hands, props, or severe reflections obscuring the silhouette.
- Keep the complete product in frame.
- Prefer at least 2000 px on the long edge.
- Do not mix packaging revisions.
- Preserve original files; create derivatives under `work/`.

## Shot-specific request

For each scene state:

- visible product/SKU;
- screen size and camera angle;
- readable text requirement;
- allowed occlusion;
- motion range;
- required source angles;
- F2 poster-only or F3 all-visible-frames.

## Rights and privacy

Confirm the user may use the supplied product photography, logos, packaging artwork, and
location imagery. Record confirmation in the manifest. Do not expose hidden metadata or
personal information in the public site.

