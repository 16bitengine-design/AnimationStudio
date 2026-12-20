# Free artwork and rendering pipeline audit

**Audit date:** 20 December 2026  
**Project:** AnimationStudio  
**Constraints:** USD $0; cloud-first; no local GPU; original five-channel identities; commercial publishing intended  
**Decision status:** Evidence-backed candidate sources identified. No candidate has yet passed an end-to-end episode artwork test.

## Executive decision

Do not depend on free AI image-generation endpoints as the primary artwork source. Their quotas, model availability, output consistency, commercial terms, and continuity controls are too variable for a hands-off production pipeline. The previous Pollinations Classic experiment is rejected and must not be revived as a fallback.

The most defensible $0 route is a **hybrid authored-scene pipeline**:

1. Create original episode-specific compositions, characters, props, environments, and shot designs inside AnimationStudio.
2. Use carefully curated CC0 materials, HDRIs, textures, and 3D assets as ingredients—not as finished scenes.
3. Use public-domain/CC0 collection assets selectively for historically or scientifically grounded objects, with third-party rights checks.
4. Build depth, camera movement, lighting, weather, particles, compositing, and timing around those assets.
5. Render with the existing Remotion pipeline where practical; use Blender CPU rendering only for selected complex 3D hero assets or still plates after a measured CI feasibility test.
6. Preserve full provenance and approve every asset before the artwork gate can pass.

This approach can create a distinctive, polished stylised-cinematic look. It does **not** establish that a $0 cloud pipeline can reliably produce photorealistic feature-film 3D animation at scale. That remains unproven and should not be promised.

## Candidate tools and asset sources

| Candidate | What it contributes | Rights / cost evidence | Decision |
|---|---|---|---|
| Blender | Original modelling, rigging, animation, scene building, compositing and CPU-capable rendering | Blender states it is free/open source and permits commercial use. Official project page and licence: https://www.blender.org/about/ and https://www.blender.org/about/license/ | **Approved as a tool candidate.** Must benchmark CPU render time and memory on the actual GitHub runner before using it for full episodes. |
| Krita | Original painted characters, props, backgrounds, texture touch-ups and paintovers | Krita says it is GPLv3 and that artwork created with it belongs to the artist and may be used as desired, including commercially: https://krita.org/en/about/license/ | **Approved as a tool candidate.** It is an authoring tool, not a cloud rendering service; automation suitability still needs testing. |
| OpenToonz | Traditional 2D animation and compositing option | Official site says it is free for commercial and non-commercial projects: https://opentoonz.github.io/e/ | **Optional specialist tool.** Do not add to automated runtime until headless/cloud workflow and integration are proven. |
| Poly Haven | HDRIs, textures and 3D models to enrich authored scenes | All assets are CC0, including commercial use, according to its official licence: https://polyhaven.com/license | **Approved asset-source candidate.** Record exact asset IDs and download provenance. These are ingredients, not finished episode art. |
| ambientCG | PBR materials, textures, and some models | Official documentation says assets are CC0 1.0 and may be modified and used commercially: https://docs.ambientcg.com/license/ | **Approved asset-source candidate.** Record exact asset IDs and verify each download. Use for materials/surface detail, not complete storytelling. |
| Smithsonian Open Access | Historical, scientific and cultural 2D/3D collection objects | Items explicitly marked CC0 may be reused commercially without Smithsonian permission; third-party rights may still apply. Non-CC0 items have separate restrictions: https://www.si.edu/openaccess/faq | **Approved only per-item.** Require CC0 marker, record object ID, and screen for trademarks, privacy/publicity and other third-party rights. |
| Openverse | Search and discovery of openly licensed images/audio | API is free/open access subject to rate limits: https://api.openverse.org/v1/. Openverse warns it cannot guarantee license metadata accuracy and users must verify each work: https://docs.openverse.org/ | **Discovery-only, not automatic approval.** Reject any item without verifiable source licence and provenance. Prefer CC0/public domain; handle attribution/share-alike/non-commercial restrictions explicitly. |
| Hugging Face Spaces / ZeroGPU | Possible experimental hosted inference or demo environment | CPU Basic has 2 vCPU/16GB, but docs distinguish free static spaces from compute spaces; GPU upgrades are paid and free GPU grants are not a guaranteed production allocation: https://huggingface.co/docs/hub/spaces-overview and https://huggingface.co/docs/hub/spaces-gpus | **Not a production dependency.** Do not assume persistent, guaranteed, unlimited or commercial GPU access. No paid upgrade. |
| GitHub-hosted Actions runners | Cloud CI and rendering environment | GitHub documents standard runners for public repositories as free/unlimited, with standard Ubuntu runner specs of 4 CPUs and 16GB RAM: https://docs.github.com/en/actions/reference/runners/github-hosted-runners | **Approved for bounded tests and orchestration.** A 4-CPU/16GB runner is not a GPU workstation; benchmark CPU rendering and respect runtime/storage limits. |

### Important distinction: free software versus free compute

Blender, Krita and OpenToonz being free to use does not make a high-end rendering farm free. Likewise, a free GPU grant or a provider's free tier is not a dependable production resource unless its quota, commercial terms, availability, persistence, and automation permissions are confirmed. Do not base the production schedule on an unguaranteed grant.

## Recommended visual pipeline architecture

### A. Original art direction and scene assembly

Each shot receives a structured scene brief derived from the approved storyboard:
- channel ID and visual-bible version;
- shot ID, narrative purpose, focal subject and intended emotion;
- environment/set ID and camera angle;
- character, prop and environment asset IDs;
- lighting setup and time/weather state;
- depth layers, camera move and movement curves;
- effects with start/end frame and continuity scope;
- sound cue IDs and sync events;
- composition and safe-area constraints for vertical 9:16.

Create original hero subjects, characters, silhouettes, props, and key set pieces. Reuse generic materials or background components only when they do not make the scene feel templated. Every episode must have unique compositions and story-specific art direction.

### B. Curated asset ingredients

Use Poly Haven and ambientCG for material realism, lighting environments and selected models. Use Smithsonian CC0 assets when authentic historical/scientific objects genuinely serve the story. Openverse is a lead-finding tool only; its licence claims must be verified at the originating page.

No external asset is automatically approved because its website is generally permissive. The individual file must have its own recorded licence/provenance and must be appropriate for the scene.

### C. Rendering

- Keep Remotion as the orchestration, editing, typography, compositing, audio-sync and final video assembly layer.
- Use Blender for original 3D asset creation and selected 3D shots/plates where the scene benefits from true geometry, perspective, shadows, and camera movement.
- Blender supports background command-line rendering and CPU rendering, but CPU cost must be benchmarked; do not assume a full 45–60 second 3D episode will finish within free runner limits.
- Use OpenToonz only if a 2D episode or channel style benefits from it and a repeatable automated export route is proven.
- Avoid introducing more tools than a representative test requires.

## Asset licensing and provenance record

Every ingested asset must store:
- stable internal asset ID;
- provider and source URL;
- exact provider asset/object ID;
- creator/rights holder if stated;
- exact licence name and version;
- evidence URL and audit date;
- attribution text and share-alike obligations, if any;
- commercial-use and modification permissions;
- third-party rights concerns;
- original filename, checksum, dimensions/poly count/file size;
- intended channel and shot IDs;
- edits/derivatives made by AnimationStudio;
- review state: discovered, rights_checked, quality_checked, approved, integrated, rejected.

Reject assets with unclear licences, non-commercial restrictions, unknown provenance, or third-party concerns that cannot be resolved. Keep the source record even after transforming the asset.

## First proof-of-capability test: Paper Boat

Do not try to build the whole episode's asset library in one go. Test a small representative scene set first:
1. Rainy street establishing shot: coherent environment, wet asphalt, distant buildings, motivated street lighting, atmospheric depth.
2. Paper boat close-up: recognisable folded paper geometry/material, visible water contact, controlled camera move.
3. Gutter tracking shot: continuous flowing water, believable bank geometry, persistent rain with no dry bands or frame gaps.
4. Seedling payoff: coherent soil/pot/plant materials, visible growth stages and motivated lighting.

Use shot-specific artwork, not one background repeated with different crops. Render a 3–5 second representative test for each visual challenge and inspect at phone size and full resolution. Record render time, memory, output dimensions, visual defects, and whether the result can be reproduced in CI. Only then decide whether Blender CPU, Remotion compositing, or a hybrid is practical.

## Current blockers and next engineering tasks

1. Current Paper Boat manifest remains `blocked_no_reliable_free_art_source`; preserve that state until assets are approved and integrated.
2. The artwork validator currently checks per-shot entries, file existence, minimum dimensions, renderer references, and approval status. Extend it to validate provenance/licence fields, image aspect/resolution, checksum, and duplicate/near-duplicate artwork.
3. Add a structured asset registry and provider policy; do not hardcode provider trust as asset approval.
4. Add a Blender CPU benchmark workflow that renders one representative still and a short 3D shot, records elapsed time and peak memory if available, and never produces a full episode automatically.
5. Add a scene/contact-sheet review report and shot-usage/effects-continuity validation before a render can be approved.
6. Rebuild Paper Boat only after shot-specific art is ready. Do not advance to the other four channel demos before it passes creative review.

## Source register

- Blender: https://www.blender.org/about/ ; https://www.blender.org/about/license/
- Krita: https://krita.org/en/about/license/
- OpenToonz: https://opentoonz.github.io/e/
- Poly Haven: https://polyhaven.com/license
- ambientCG: https://docs.ambientcg.com/license/
- Smithsonian Open Access: https://www.si.edu/openaccess/faq ; https://www.si.edu/openaccess/devtools
- Openverse API and licence caveat: https://api.openverse.org/v1/ ; https://docs.openverse.org/_preview/3965/api/reference/made_with_ov.html
- Hugging Face Spaces hardware/availability: https://huggingface.co/docs/hub/spaces-overview ; https://huggingface.co/docs/hub/spaces-gpus
- GitHub Actions runner specs: https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- Blender command-line and CPU render controls: https://docs.blender.org/manual/en/latest/advanced/command_line/render.html ; https://docs.blender.org/manual/en/3.6/advanced/command_line/render.html
