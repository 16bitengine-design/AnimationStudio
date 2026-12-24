# Base human acquisition and validation

**Status on 2026-12-24:** research completed; no base-human binary has been added to this repository; no character model has passed validation.

## Recommended source family

Use the MakeHuman/MPFB ecosystem only with core graphical assets whose licence is explicitly CC0. The official MakeHuman licence states that the application source code has a separate AGPL licence while core graphical assets (base mesh, targets, textures, clothing, poses and expressions) are CC0. Exported graphical output is treated as user-owned output by the project.

MakeHuman 2 is the successor project and currently remains in alpha. Its documentation describes glTF export support. Treat its export interface and facial morph support as version-dependent and verify them on the exact build used.

## $0 and licence gate

- No payment, paid DLC, paid patron packs, paid asset packs, or credit-consuming service.
- Use only the core system assets or packs whose individual entries and archive documentation explicitly say CC0.
- Do not assume every asset distributed by MakeHuman 2 is CC0: some community content may be CC-BY or have another licence.
- Do not include CC-BY or unclear assets in this project unless the user explicitly changes the rights policy.
- Preserve the source archive, asset index, licence notice, retrieval date, and SHA-256 hash.

## Technical target

- Output: glTF 2.0 binary (.glb), self-contained where possible.
- Skeleton and skin weights: required.
- Facial expression morph targets: required for expressive character use; if the source cannot provide them, mark the base as insufficient rather than pretending expressions are supported.
- Base triangle budget: 20,000 maximum.
- Keep the editable source project and export settings.
- Do not strip or rename bones/morph targets until the engine compatibility test passes.

## Acquisition/build route

1. Select the exact free MakeHuman 2 or MPFB version and record its version and download source.
2. Retrieve only the verified CC0 core system asset package.
3. Build one neutral adult human using the base mesh and core assets only. Do not add paid or unclear hair/clothing packs.
4. Configure a compatible skeleton, skin weights, and facial expression controls.
5. Export to GLB. If the tool emits a .gltf plus .bin and textures, package them into GLB while preserving all data.
6. Save as `assets/base-humans/base-human.glb`.
7. Save a companion `assets/base-humans/base-human.source.json` with source/version/licence/hash/build settings.
8. Validate the file with a repository checker after that checker has been implemented and tested.

## Validation checklist

- [ ] GLB header and declared file length are valid.
- [ ] glTF asset version is 2.0.
- [ ] Meshes and materials are present.
- [ ] Triangle count is at or below 20,000 for the base tier.
- [ ] A skin/armature and usable joints are present.
- [ ] Mesh primitives have valid skin attributes and joint weights.
- [ ] Facial expression morph targets are present and named.
- [ ] Textures resolve and are embedded or included with exact relative paths.
- [ ] The model opens in the AnimationStudio preview/renderer.
- [ ] Licence source and SHA-256 are recorded.

## Known repository gap

As of this status check, `scripts/glb_check.py` was not found in the AnimationStudio main branch, and the path `references/base-human.md` did not exist. Do not tell the user to run the earlier checker command until it has been added and verified.

## Research sources

- MakeHuman licence FAQ: https://www.makehumancommunity.org/faq/are_makehuman_files_free.html
- MakeHuman licence statement: https://www.makehumancommunity.org/about/license.html
- MakeHuman 2 project and glTF direction: https://github.com/makehumancommunity/makehuman2
- MakeHuman 2 CC0 asset repository: https://github.com/Makehuman-2/MH2_Asset_Repository_CCO
- MakeHuman 2 CC0 release archive: https://github.com/Makehuman-2/MH2_Asset_Repository_CCO/releases/tag/CC0
