# AnimationStudio Expansion Library

Version 1.0. This library adds optional supporting characters and reusable environments to all five channel universes. It does not replace the canonical lead casts.

## Narrative-use rules

- **Background inhabitants** populate a location, show scale, work, travel or interact naturally. They should not steal focus.
- **Surprise visitors** arrive only when the story benefits: they may bring a discovery, complication, resource or unusual point of view. They can leave after one episode.
- **Recurring support** can return, form relationships and maintain continuity across episodes.
- **Environments** are reusable locations with stable geography, landmarks, entrances, exits, lighting logic and interaction points.
- Never force an extra into an episode. Do not crowd the frame. The original main cast remains central.
- Extras may not silently replace, recolour, redesign or impersonate a canonical character.

## Global character-generation instructions

1. Generate a consistent orthographic turnaround: front, 3/4, side and back.
2. Generate a separate expression sheet and action-pose sheet. Do not ask an image model to render labels or IDs.
3. Treat approved reference art as a design guide, not as a 3D asset.
4. Build editable 3D geometry with deformation-friendly topology. Separate articulating parts and material regions where useful.
5. Create named PBR materials, a neutral rest pose, stable root and rig controls appropriate to the anatomy.
6. Skin and weight-paint; test extreme joint bends and special appendage movement.
7. Create idle, locomotion, turn/look, interaction, reaction and signature-action clips.
8. Save the native Blender project and export GLB. Re-import the GLB into a clean scene and verify scale, hierarchy, materials, rig and animation clips.
9. Keep reference, source, textures, rig, animation, exports and QA evidence in separate folders.
10. A prompt, concept image, script or unexecuted builder is not a completed model.

## Global environment-generation instructions

1. Produce a wide establishing concept, top-down layout reference and 3/4 view with consistent geography.
2. Define world scale, modular grid, traversable paths, entrances/exits, hero landmarks and camera-safe zones.
3. Build real 3D terrain, architecture and props in named modular collections.
4. Separate foreground, midground and background for cinematic composition.
5. Use coherent PBR materials, texture scale, lighting and atmosphere.
6. Keep moving elements and weather independently controllable; never attach unrelated motion to camera movement.
7. Add collision/navigation surfaces and documented interaction points.
8. Create a hero camera and alternate camera; test lighting from both.
9. Save the native scene and export/re-import a GLB package where supported.
10. Verify geometry, materials, scale, pivots, navigation and camera coverage.

## Technical and budget rules

- Blender scene units: metric; 1 unit = 1 metre.
- Apply transforms before rigging/export. Use a documented forward/up axis convention.
- Name objects, collections, materials, bones and actions with stable asset IDs.
- Keep animation actions as separate named clips.
- Use real geometry and PBR materials, not flat cards or single-plane substitutes.
- The user's Windows computer remains a lightweight controller/download point. Heavy modelling, rendering, audio and editing run on cloud workers.
- Do not select or activate a paid service, trial or auto-billing plan. Verify free quota, storage, egress and terms before submitting any cloud job. Fail closed if $0 capacity cannot be proven.
- GitHub stores source specifications and assets; GitHub Actions are not the production runtime.

## Asset naming

Use `<ASSET_ID>_<short_name>_<asset_type>_v001.<ext>`.
Suggested per-asset folders: `references/`, `source/`, `textures/`, `rig/`, `animation/`, `exports/`, `qa/`.

## Status vocabulary

- `BRIEF_READY`
- `REFERENCE_ART_GENERATED`
- `MODEL_BLOCKOUT_CREATED`
- `MODEL_RIGGED`
- `ANIMATION_TESTED`
- `EXPORT_REIMPORT_PASSED`
- `USER_APPROVED`
- `PRODUCTION_READY`

Never advance a status without the corresponding actual artifact and QA evidence.
