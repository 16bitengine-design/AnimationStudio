# Free scene segmentation and background reconstruction audit

**Audit date:** 2026-12-21  
**Project budget:** USD $0; no paid fallback  
**Decision:** experimental segmentation candidate identified; no production pipeline approved.

## What the scene-layer pipeline must do

A single flattened illustration is insufficient. To animate a scene convincingly, the production process must isolate each story-critical subject or prop into its own accurately masked transparent layer, create a clean background plate behind removed objects, preserve occlusion/depth, and then animate the layers independently. A generic foreground cutout is not enough when several objects need separate motion.

## Candidates: promptable SAM first, IS-Net baseline

- Wrapper project: https://github.com/danielgatis/rembg (MIT-licensed code).
- **Primary experiment:** rembg's `sam` model with explicit point prompts. Its documented CLI supports `sam_prompt` entries such as a positive point coordinate. Meta's official Segment Anything repository states that the model is Apache-2.0. This is the better fit for isolating separate story objects: run a separate prompt for each object, then inspect/correct each mask.
- **Baseline experiment:** rembg `isnet-general-use` for a conventional foreground matte. The model is listed as Apache-2.0 and approximately 176 MB ONNX class at 1024x1024. It is useful as a comparison but may combine multiple foreground objects into one layer.
- Model-weight licences remain independent of wrapper-code licences and must be recorded per exact downloaded checkpoint/hash.
- Intended execution: CPU-only public GitHub Actions runner; no hosted API.
- Status: **candidates only; not production-approved or benchmarked on AnimationStudio artwork**.

The SAM point-prompt route is promising for object-by-object separation, but it requires a reliable way to supply accurate object prompts and still does not reconstruct hidden background pixels. The IS-Net candidate is a baseline, not an object-aware multi-layer solution. BRIA RMBG 2.0 remains excluded because its published weights are CC BY-NC 4.0, with commercial use requiring a separate agreement. Do not use those weights for public/monetized channel assets without a suitable licence.

## Important limitations

1. A foreground/background model may combine multiple foreground objects into one matte. It does not automatically provide one independent mask per character, prop, and environmental element.
2. Thin structures, hair, translucent objects, overlapping limbs, rain, glass, and complex occlusion can produce bad masks.
3. A transparent cutout does not reconstruct the pixels hidden behind the removed subject.
4. Background reconstruction must be judged against the original composition. A plausible-looking fill is not proof of correct geometry or continuity.
5. Alpha-channel coverage checks only detect trivial or empty masks. They do not prove that a mask follows the intended object silhouette.

## Background reconstruction decision

No generative inpainting model is approved at this time. LaMa is a promising research direction, but the original repository's code licence and the exact terms governing particular pretrained weights must be independently verified before adoption. Public discussions and mirrors are not sufficient licence evidence. MAT's official repository describes its released code and models as research-purpose only, so it is excluded from commercial production absent explicit permission.

For early experiments, a classical OpenCV inpainting operation may be evaluated for small holes only. It must not be presented as a general solution for removing large characters or props: classical local inpainting can smear textures and cannot reliably infer complex hidden scene content.

## $0 execution environment

GitHub-hosted standard runners are free and unlimited for public repositories according to GitHub's current documentation. The standard Ubuntu runner has 4 CPUs and 16 GB RAM. This supports a CPU feasibility test, not a guarantee of acceptable throughput for 50 or more high-resolution masks per batch. Private-repository runner usage is subject to included minutes and billing rules; confirm repository visibility and account billing before scheduling compute.

Do not use paid hosted APIs, trials that can convert to paid plans, or third-party inference endpoints for this test. Do not place model weights in Git history; download/cache them during the job and record their exact source and hash.

## Required benchmark before approval

Run a small, manually triggered experiment against five representative AnimationStudio images, including:
- a human/character with visible limbs and clothing edges;
- a small story-critical prop;
- overlapping foreground objects;
- thin structures or environmental effects;
- a complex background with texture and perspective.

For every sample, retain the source image, predicted alpha matte, transparent cutout, reconstructed background candidate (if tested), model/version/hash, source licence, runtime, peak memory, and reviewer findings. Compare masks at full resolution and phone size. Reject any sample with missing limbs/prop details, halos, holes, false foreground, edge chatter, or background reconstruction artifacts.

The experiment must produce evidence, not automatically approve assets. A human must correct masks where necessary and separately approve the final background plate and each layer. All resulting assets remain `generated_pending_human_review` and `commercial_use:false` until both visual review and rights review are complete.

## Go/no-go

- **Go for experiment:** rembg + IS-Net on a public GitHub Actions CPU runner, with no paid services and no automatic production approval.
- **No-go for production:** no proven object-by-object segmentation plus reliable background reconstruction pipeline has yet passed a representative visual benchmark.
- **No-go for LaMa/MAT adoption:** exact model-weight licence and deployment suitability must be verified before use.
- **No-go for video production:** this work does not solve image-to-video generation, subject animation, sound generation, or the current 30-clip-per-day throughput blocker.

## Sources checked

- rembg model list, CPU install, SAM point-prompt example, and model-weight licence warnings: https://github.com/danielgatis/rembg
- Meta Segment Anything official model licence (Apache-2.0): https://github.com/facebookresearch/segment-anything
- open background-removal model comparison, including IS-Net Apache-2.0 and approximate footprint: https://withoutbg.com/models
- BRIA RMBG 2.0 model card and non-commercial licence: https://huggingface.co/briaai/RMBG-2.0
- GitHub-hosted runner specifications and public-repository runner terms: https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- MAT official repository (research-purpose restriction): https://github.com/JIA-Lab-research/MAT
- LaMa official repository; verify exact pretrained-weight terms separately: https://github.com/advimman/lama
