---
name: animationstudio
description: Production skill and mandatory standards for the AnimationStudio project.
---
# AnimationStudio — Production Skill

**Repository:** 16bitengine-design/AnimationStudio  
**Status:** Foundation and validation infrastructure partially implemented; end-to-end production and publishing are not yet enabled.  
**Budget rule:** USD $0. No paid APIs, subscriptions, credits, or services without explicit later approval.

## Mission

Build one reusable, cloud-oriented animation production system for five independent, original YouTube animation channels. Automate research, topic discovery, story development, visual planning, asset preparation, animation, sound, editing, thumbnails, metadata, quality assurance, and production records. Prefer GitHub-native automation and a small number of maintainable workflows.

Do not claim a capability is implemented until code exists and a test verifies it. Do not claim cloud rendering is free or available until the actual quota and limits have been verified. A free coding/automation runner is not automatically a free video-rendering service.

## Five independent creative worlds

Use these temporary internal IDs only. Do not invent public channel names, logos, or branding; the channels have not yet been created.

1. **consequence-engine** — small actions trigger surprising, intelligible chains of consequences.
2. **feelings-have-physics** — emotions visibly transform the physical world and its rules.
3. **civilizations-of-the-impossible** — societies adapt and evolve within strange or impossible physical environments.
4. **living-blueprint** — buildings, machines, and structures build, repair, and transform themselves.
5. **the-unseen-connection** — apparently unrelated people, objects, and events are linked by an unfolding mystery.

Each world must have its own topic library, exclusions, creative rules, episode history, assets/characters, and performance records. Never recycle a premise, script, distinctive visual sequence, or central twist across channels. A shared technical engine is allowed; shared creative output is not.

## Non-negotiable operating rules

- **$0 only:** use only genuinely free tools and quotas. Check current limits before relying on a provider. Never trigger paid usage, trials that convert to paid plans, or credit-consuming APIs.
- **Cloud-first:** the creator's laptop has 4 GB RAM. Avoid requiring local GPU rendering or heavy local installations. Prefer lightweight authoring and verified free cloud execution. If no viable free renderer exists, stop at the last genuinely free stage and report the blocker; do not quietly substitute a paid service.
- **Hands-off by default:** discover topics, score them, maintain reserves, select the next eligible topic, and progress production automatically. Do not ask the user to choose routine topics or enter episode IDs.
- **Publishing disabled:** do not upload, schedule, or publish publicly. Production may create and validate final files, but public publishing remains off until the user explicitly authorizes it and provides the required channel/destination setup.
- **No false completion:** label every feature as planned, implemented, tested, or blocked. Keep test evidence and report failures honestly.
- **Rights and safety:** use original scripts and visuals or assets with documented permission and compatible licences. Record source, licence, attribution requirements, and retrieval date. Do not imitate a living creator's distinctive style or copy existing episodes.
- **No secrets in Git:** credentials belong in GitHub Actions secrets or approved secret storage, never in source files, logs, topic libraries, or commits.

## Episode format and creative quality

Required duration: every episode must run between 45 and 60 seconds inclusive, in vertical 9:16. The story and edit may choose any duration within that range; target 50–55 seconds unless the story naturally needs another duration. Every shot must have explicit start and end timestamps, and the complete timeline must cover the episode without unintended gaps or overlaps. The story must be understandable without narration or dialogue. Use sound and music only to reinforce meaning, not to carry essential plot information. If the format needs to change, document the reason and update this specification before implementation.

Visuals should feel intentional, expressive, cinematic, and coherent—not a slideshow, a set of crude placeholders, or unrelated generated images. Maintain continuity of characters, props, scale, lighting, geography, and cause-and-effect. Every shot must advance the story or reveal information. Build tension, a clear turning point, and a satisfying ending.

## Topic discovery and library management

Maintain a separate machine-readable topic library for each channel. Each record should include a stable internal ID, premise, hook, synopsis, intended visual payoff, originality notes, research/source notes where factual claims are involved, quality score, status, creation date, and duplicate-check result.

- Replenish each library on a recurring schedule and maintain a reserve of production-ready topics. Do not let a publishing cadence force weak ideas.
- Generate ideas from varied prompts and research, not by paraphrasing trending videos.
- Check exact and semantic similarity against that channel's entire idea, script, and published history; also check against the other four channels to prevent cross-channel reuse.
- Reject near-duplicates, derivative premises, unclear visual concepts, and ideas that cannot be told visually.
- Score at least: originality, clarity, emotional impact, visual potential, short-form pacing, and ending/payoff. Store individual scores and rationale, not just a total.
- Research factual premises using reputable sources. Separate verified facts from creative invention. Keep source URLs and access dates.
- Never silently invent factual claims or citations.

## Production pipeline

For each selected topic, track these stages explicitly:

1. **Research:** gather reliable evidence when factual grounding is needed; log sources and uncertainties.
2. **Concept and story:** write a concise visual premise, beginning, escalation, turning point, and ending.
3. **Storyboard:** define shot order, timing, camera/framing, action, transitions, continuity constraints, and intended audience interpretation.
4. **Asset plan:** list characters, environments, props, effects, fonts, and audio. Reuse approved channel assets consistently; document licences for external assets.
5. **Asset creation:** create or source only assets allowed by the $0 rule. Validate dimensions, transparency, formats, and visual consistency.
6. **Animation:** implement motion and transitions; ensure the viewer can read each action at phone size. Avoid static scenes that do not serve a deliberate purpose.
7. **Sound:** use original or properly licensed effects/music. Check levels, clipping, silence, and sync. The story must remain understandable when muted.
8. **Edit and encode:** assemble the episode at the approved vertical format and target duration. Use reproducible settings and record tool versions.
9. **Thumbnail:** create an episode-specific, accurate, attractive 16:9 thumbnail (target 1280×720) with a clear focal point and strong contrast. Do not use a generic repeated thumbnail. Public channel branding remains unassigned until channels exist.
10. **Metadata:** generate a title, description, and hashtags separately. Validate that title, description, and hashtag text share at least three meaningful distinct words after normalising case and punctuation. If fewer than three overlap, revise and recheck automatically. Do not count generic punctuation or repeated occurrences as extra words.
11. **Quality assurance:** run automated technical checks and a visual/story review. Reject failures; repair and rerun checks.
12. **Delivery:** retain final video, thumbnail, metadata, source/licence records, storyboard, QA report, and production manifest. Do not publish.

## Mandatory per-image animation and audio prompts

For every storyboard still image, create and validate a separate image-to-video prompt before attempting animation. A still image is source material, never a finished shot. Each shot must also have its own synchronised sound-effects prompt, music prompt, audio-mix instructions, environmental-motion instructions, camera direction, and continuity links to adjacent shots.

- Animate the actual subjects, props, and environment inside the image with temporally coherent movement, believable physics, contact, inertia, secondary motion, and stable identity.
- Camera movement, zoom, parallax, transitions, or a Ken Burns effect alone do not count as animation and must never be accepted as a live video clip.
- Prompts must preserve the original image's characters, objects, composition, palette, geography, and visual identity; prohibit morphing, flicker, warping, unexplained appearances, and impossible motion.
- Sound effects must correspond to visible actions at the correct moments. Music must be original, shot-specific in emotional direction, and designed to connect seamlessly across adjacent shots. Continuous ambience (for example rain) must not stop or restart at shot boundaries.
- Generate and review each image-to-video clip and its audio independently, then assemble the clips in storyboard order. The final episode must remain understandable when muted.
- Do not claim a clip or audio exists merely because a prompt exists. Record prompt-ready, generated, inspected, approved, or blocked as distinct states.
- Under the $0 rule, do not invoke paid image-to-video or audio generation services, paid credits, or services that can incur charges. If no suitable free service is verified, mark media generation blocked and report the blocker; do not silently substitute a slideshow. Verify that the provider's terms explicitly permit the intended public publishing and any commercial/monetized use before approval; free compute with personal/non-commercial-only terms is not eligible. Keep `production/video-generation-provider.json` fail-closed and run `scripts/validate_video_generation_provider.py` in CI.

The initial pilot prompt manifest is `production/inspection-pilot-animation-prompts.json`; it must contain one complete prompt bundle for each of the 50 storyboard shots. Validate it with `scripts/validate_inspection_pilot_animation_prompts.py`.

## Quality gates

An episode is deliverable only when all applicable checks pass:

- Correct 9:16 output and a duration of 45–60 seconds inclusive, playable container, valid streams, expected frame rate/resolution, and non-zero file size. Storyboard timestamps and final encoded duration must agree within the documented frame-rounding tolerance.
- No black/blank/corrupt frames, missing assets, unintended freezes, abrupt audio defects, clipping, or audio/video sync errors.
- A real audio stream is present and non-silent; scene-specific effects and ambience are audible at the intended moments. A video with no sound effects when the story requires them fails creative QA even if it technically contains an audio stream.
- Audio timing is checked against visible actions (impacts, movement, environmental changes, and emotional payoff); no generic soundtrack may substitute for meaningful sound design.
- Visual continuity, legible action, coherent cause-and-effect, understandable muted playback, and a complete story arc.
- Originality/duplicate checks passed across all five libraries and published histories.
- Thumbnail accurately depicts this episode and is not a generic reuse.
- Metadata overlap rule passed and title/description/hashtags accurately represent the episode.
- Asset licences and attributions are recorded.
- QA report records tool versions, checks, results, failures, and repairs.

A technical render passing does not by itself prove story quality. Keep technical QA and creative review as separate results.

## Episode state and recovery

Use a durable manifest/state record for each episode. Suggested states:

`idea` → `research` → `story` → `storyboard` → `assets` → `animation` → `sound` → `edit` → `qa` → `ready` → `delivered`

Also support `rejected`, `blocked`, and `needs_repair`. Each transition must be recorded with timestamp, commit/workflow run where available, and a concise reason. A failed run must resume from the last verified stage rather than silently restarting or marking success. Never mark a stage complete merely because a workflow step was skipped.

## Automation and repository design

- Keep the GitHub repository as the source of truth for specifications, topic libraries, episode manifests, workflow definitions, tests, and production records.
- Prefer a small number of reusable workflows over one workflow per channel. Use a matrix or channel configuration only where it genuinely reduces duplication.
- Separate creative data by channel while sharing tested technical modules.
- Scheduled discovery/replenishment must avoid overlapping runs and duplicate schedules. Use concurrency controls and idempotent updates.
- Workflows must have least-privilege permissions, bounded runtime, explicit free-quota safeguards, and clear failure summaries.
- Do not add publishing credentials or publishing workflows while publishing is disabled.
- Before selecting any cloud rendering or asset provider, verify its current free tier, eligibility, usage limits, storage/egress constraints, and whether the intended automated use is allowed. Record the evidence and date.
- If a workflow cannot complete a stage under the $0 and cloud-first constraints, mark it blocked and propose a truly free alternative. Never disguise a manual or local requirement as automated.

## Learning loop

After episodes are delivered, store available performance observations only when the user supplies or authorizes access to them. Use those observations to improve hooks, pacing, clarity, and visual storytelling. Do not sacrifice originality or copy competitors. Do not infer channel performance from unverified views or draft uploads.

## Implementation order

1. Establish repository structure, configuration, schemas, and tests.
2. Add the five independent topic libraries and originality/quality rules.
3. Implement topic replenishment and durable episode state.
4. Build the shared storyboarding, asset, animation, sound, and render pipeline.
5. Verify a genuinely free cloud execution/rendering path before depending on it.
6. Implement thumbnail and metadata generation plus validation.
7. Implement technical and creative QA, recovery, and delivery manifests.
8. Produce one complete demonstration episode per temporary channel ID.
9. Verify all five independently and document limitations.
10. Keep public publishing disabled until separately authorised.

## Definition of done

The studio is not complete merely because a scaffold or workflow exists. Completion requires five distinct finished demonstration episodes, one per channel, each with its own topic history, assets, video, thumbnail, metadata, passed QA report, and delivery manifest; verified $0 operation; reproducible automation; recovery tests; and a clear report of any remaining limitations. Until then, report the exact implemented/tested/blocked status.


## Channel-specific visual direction (mandatory)

There is no studio-wide animation style. Select a visual treatment independently for every episode based on its channel identity, story requirements, emotional register, and the assets that can be produced and verified under the $0 cloud-first constraint. A shared engine may provide common rendering, camera, lighting, compositing, and audio primitives, but it must not impose a shared visual look.

### Channel visual profiles

- **consequence-engine:** cinematic cause-and-effect storytelling. Use tactile, readable props and environments, strong spatial continuity, purposeful close-ups, tracking shots, impact framing, and clear visual links between each action and consequence. A polished 2D style with dimensional lighting or a 3D-inspired treatment may be selected when it makes the chain easier to understand.
- **feelings-have-physics:** expressive, surreal visual language. Let emotion alter colour, scale, gravity, weather, architecture, texture, and movement. Use expressive character or environmental acting only where it communicates the feeling; prioritise emotional readability over literal realism.
- **civilizations-of-the-impossible:** immersive speculative world-building. Establish scale, geography, architecture, ecology, social adaptation, and environmental rules. Use cinematic wide shots, layered depth, atmospheric perspective, and detailed environment animation; choose 2D, 2.5D, or 3D-inspired presentation according to what the world needs.
- **living-blueprint:** precise, satisfying transformation and construction. Show mechanisms, materials, joints, structural relationships, assembly order, and cause-and-effect clearly. Use technical close-ups, sectional views, moving camera reveals, material detail, and controlled mechanical motion without sacrificing physical legibility.
- **the-unseen-connection:** atmospheric mystery and visual discovery. Use controlled reveals, visual motifs, meaningful framing, lighting contrast, match cuts, clue inserts, and deliberate camera movement. The visual style should build curiosity and make the final connection understandable.

### Per-episode style selection

Before storyboarding, create a visual-direction record containing: selected rendering approach (2D, dimensional 2D/2.5D, 3D-inspired, or a justified hybrid); art direction; palette; lighting; texture/material language; character/environment treatment; camera grammar; motion principles; transition language; and sound/visual relationship. Explain why these choices serve the channel and the specific story. This is an episode-level decision, not a permanent restriction: the channel profile guides the decision but does not make every episode look identical.

Do not promise photorealistic or high-end 3D production unless the actual asset and rendering pipeline can deliver it within the verified $0 constraints. When a desired treatment is not feasible, state the limitation and select the strongest honest alternative; never silently downgrade to crude placeholder shapes or a static slideshow.

Creative QA must check that the episode visibly belongs to its assigned channel, that its chosen style is consistently executed, and that style supports story comprehension. A technically successful render with the wrong visual language or weak storytelling fails creative QA. Do not begin the other four demo episodes until the first demonstration episode has passed the user's story-clarity and audiovisual-quality review.

## Creative direction: imagination first

The studio's primary creative direction is original invention. Build strange characters, extraordinary objects, impossible places, unfamiliar societies, surreal situations, and worlds with their own memorable rules. The channels should feel like doors into imaginative realities—not like science lessons or nature documentaries.

Nature, physics, biology, mathematics, engineering, and other natural or scientific principles are optional sources of inspiration. Use them **where possible and where they genuinely strengthen a concept**: for example, by giving an invented world a convincing rule, suggesting an unusual creature ability, inspiring a surprising object, or making a chain of events more satisfying. They are never mandatory ingredients, and a concept must not be rejected merely because it has no scientific inspiration.

Prioritise, in this order:
1. Originality and imaginative surprise.
2. A compelling visual premise that belongs to its channel.
3. Clear visual storytelling, emotional engagement, and a satisfying payoff.
4. Internal consistency of the invented world and its rules.
5. Scientific or natural inspiration when it adds value.

When a concept borrows a real natural or scientific principle:
- Identify the principle and distinguish verified fact from fictional invention.
- Verify important factual claims against reputable primary or authoritative sources when accuracy matters.
- Record source URLs, access dates, and the claims supported in the research record.
- The story may deliberately bend a natural law, but the fictional rule should remain internally consistent and must not be presented as real science.
- Do not turn the episode into an explanation or lecture unless that is independently the strongest creative idea.

Topic discovery should explore a broad mix of fully invented concepts and selectively nature- or science-inspired concepts. Do not impose a quota or target percentage for scientific inspiration. Score all concepts on originality, clarity, emotional impact, visual potential, pacing, and payoff; reward a natural/scientific insight only when it improves those qualities.

## Independent animation and camera layers (mandatory)

Camera movement and scene animation must be designed, controlled, and rendered as independent systems/layers, then composited deliberately. Do not bake camera movement into environmental effects or make screen-space effects inherit world-space motion unintentionally.

- **World-space animation:** characters, props, water, weather interacting with the environment, moving machinery, and other scene objects move according to their own scene coordinates and timing.
- **Camera system:** framing, pan, tilt, zoom, tracking, shake, focus, and transitions are controlled independently from object animation. A camera move must not change an object's intended speed, direction, or behaviour.
- **Screen-space effects:** overlays such as rain falling across the camera view, lens effects, UI, and selected atmospheric treatments are rendered in screen/camera space when they are intended to remain stable relative to the frame. They must not accidentally follow a tracked object or the river.
- **Depth and parallax:** foreground, midground, and background layers may respond differently to camera movement when the visual direction calls for it. Preserve coherent perspective and spatial continuity.
- **Compositing:** layer order, masks, clipping, lighting, transparency, and occlusion must be explicit. Effects should interact with world objects only when that interaction is intentional and visibly convincing.
- **Independent timing:** camera keyframes and object/effect animation timelines must be independently adjustable and testable. Synchronise them only through deliberate story events or documented constraints.
- **Weather direction and coverage:** rain, snow, wind-blown particles, and similar effects must have a clear, consistent direction, believable speed and distribution, and appropriate depth. If the weather is meant to cover the whole scene, it must cover the full camera frame consistently; it must not appear to follow a river, character, or camera-tracked prop unless that is an intentional effect.
- **Continuous water-flow appearance:** rivers, gutters, streams, and other flowing bodies of water must read as one continuous connected water surface in the direction of flow. Do not use regularly repeated dash patterns, bead-like segments, or evenly spaced bright marks as the main water body; these make water resemble a chain or conveyor. Use a continuous base surface with restrained, irregularly spaced ripples and moving highlights to communicate flow. Keep surface highlights subordinate to the uninterrupted body, and inspect motion at normal phone size.
- **Natural banks and overflow:** watercourses must not look like perfectly smooth oval tubes or mathematically uniform ribbons. Give banks subtle irregularity and natural variation in width and edge shape. Where the scene supports it, show a restrained, believable amount of water escaping over low or uneven banks as small droplets, splashes, or thin local wet marks. Keep the main channel connected; overflow must originate at its edges and remain visually subordinate. Avoid symmetric, evenly spaced particle spill that looks decorative or mechanical.
- **Avoid road/rail geometry:** do not depict natural rivers or streams as long, smooth, parallel-sided strips, paved channels, railway-like bands, or continuous curb-edged ribbons. Shape the channel as water occupying irregular ground: asymmetrical bends, local widenings and narrowings, broken muddy or gravel margins, shallow pools, eddies and occasional exposed stones. The two banks must not mirror or mechanically track each other. Preserve a connected water body while allowing its shoreline to vary naturally.
- **Shot-level validation:** inspect camera movement and each major animated layer separately, then inspect the final composite. Check that camera movement does not drag screen-space effects, that world-space objects remain anchored to the environment, and that all movement directions are legible.
- **Rendering architecture:** separate layers or render passes logically; use independent render processes only when technically useful and affordable. The rule requires independent control and compositing, not needless duplicate renders or extra cost.

A scene fails visual QA if camera motion unintentionally changes the direction, speed, coverage, or apparent attachment of another animation layer. This rule applies to all five channels and every rendering approach.


## Visible cause-and-effect and water-path design (mandatory)

A story must show the physical evidence that connects each important cause to its consequence. A written claim or a boolean mute-test flag is not proof that a viewer can understand the action.

- For every essential causal turn, storyboard the initiating action, visible contact or transfer, resulting change, and the shot(s) that make each leg legible.
- When one object is meant to move or redirect another, show contact, deformation/pivot/displacement, and the changed position. Do not rely on two objects merely appearing near each other.
- Water, smoke, light, energy, and other flowing effects must read as the intended material or phenomenon. A water route across open ground should look like shallow water spreading over a surface: irregular edges, changing width/depth, pooling, ripples, and local splashes. Avoid evenly spaced beads, a narrow uniform line, or a continuous outlined channel that resembles a hose or pipe unless an actual pipe is part of the story.
- Show where a flow begins, what redirects it, the surface it travels across, and where it arrives. Use successive shots or moving surface details to establish continuity without drawing a permanent tube-like connector.
- Keep a receiving object in its original state until the cause visibly reaches it; show the material interaction before showing the resulting change.
- Automated validation may check that causal evidence is documented and linked to shots, but cannot certify audience comprehension. Human review must still ask whether the story is understandable with sound muted and without explanation.

A technically valid render fails creative QA when a causal action is ambiguous, a flow reads as the wrong object, or the payoff appears before its cause.

## Independent natural processes and causal attribution (mandatory)

Do not invent a causal relationship merely because two events occur in the same scene or story. For every important outcome, identify its actual cause and show the evidence for that cause. Treat unrelated events as independent story threads unless the story explicitly establishes a real interaction.

- Do not attribute a natural process to a nearby character, prop, obstruction, or event without a visible and logically valid causal chain.
- In the Paper Boat Detour episode, the paper boat is an incidental object carried by the existing gutter current. It does not block or redirect the gutter, create a new water route, or cause water to reach the plant.
- The plant receives water through natural rainfall and runoff following the pavement's slope over time. Show the gradual environmental process and the destination-side accumulation; do not use the boat as its cause.
- Show delayed biological or environmental consequences only after the relevant material has arrived and sufficient story time has passed. Avoid instant recovery that implies an incorrect mechanism.
- Separate parallel story threads with framing, edits, and continuity notes. Their coexistence in one location is not proof that one causes the other.
- Automated story validation must require explicit causal-chain records for essential outcomes, with cause, evidence shots, effect, and result evidence. It must also support explicit independence rules for parallel events. Validation checks documentation and references only; human review must still judge whether the causal logic is truthful and understandable.
- For flowing water, show believable surface movement and local accumulation without inventing a narrow permanent connector. A sequence of shots may establish the natural route over time; never use a visual shortcut that misrepresents what caused the flow.

A story fails creative QA if it falsely assigns causation, even when every individual animation looks plausible.

## Skill and implementation stay in sync (mandatory)

The AnimationStudio skill is the production system's living operating contract. Every improvement discovered during planning, coding, rendering, inspection, user feedback, or QA must be reflected in this skill whenever it changes or clarifies how the studio should work.

- **Update the skill with the implementation:** when a new production rule, visual principle, camera/animation constraint, sound requirement, workflow behaviour, QA gate, recovery rule, or budget constraint is adopted, update this skill in the same change set as the relevant code/configuration whenever practical. Do not leave the implementation ahead of its documented rules.
- **Skill-first for new work:** before implementing a material pipeline change, check the skill for the governing requirement. If the requirement is missing or ambiguous, update the skill first or in the same change before treating the implementation as complete.
- **Keep both directions aligned:** when code changes reveal that a written rule is incomplete, impractical, or technically inaccurate, revise the rule and document the reason. Never preserve outdated instructions merely for consistency.
- **Claude Code entrypoint:** maintain `.claude/skills/animationstudio/SKILL.md` as the Claude Code project skill entrypoint. Keep its production instructions synchronised with the repository-root `SKILL.md`; the root file remains the canonical full studio specification. Do not allow the two copies to drift.
- **Validation:** add or update tests and workflow checks for requirements that can be tested automatically. Where a requirement needs human visual or audio judgement, state that limitation and retain a human review gate; do not turn a written assertion into a fake automated pass.
- **Change evidence:** include the updated skill file(s), relevant implementation, and tests in the same commit where possible. In completion reports, identify what changed in the skill and whether the corresponding implementation and tests have actually passed.
- **No silent exceptions:** if a change cannot be reflected in the skill or validated yet, record it as a documented blocker or temporary exception with a reason and follow-up condition.


## Readable progression of shallow surface water (mandatory)

When rainwater gradually crosses pavement or another open surface, the progression must be visible at normal phone viewing size. Do not rely on tiny, low-contrast puddle marks that can be mistaken for stains or texture.

- Establish the wetting process in successive shots: first scattered shallow wet areas, then broader irregular patches that spread and locally merge, and finally visible accumulation where the water naturally reaches its destination.
- Give shallow water readable surface cues: soft reflective highlights, irregular boundaries, subtle ripples, changing width, and local depth/colour variation. Keep highlights and edges consistent with the scene lighting.
- Make each stage materially more visible than the previous one without drawing a narrow continuous ribbon, pipe, hose, or artificial channel.
- Frame the relevant pavement and destination together when necessary, and hold the progression long enough for the viewer to register it. Camera framing must support, not obscure, the natural route.
- Test at phone-size scale and in a contact sheet. If the water reads as isolated decorative spots, increase its area, contrast, edge definition, or continuity across successive shots—not by inventing a false connector.
- Do not show the receiving plant or object changing until water visibly arrives and interacts with it.

A technically rendered water effect fails creative QA if a viewer cannot distinguish the intended gradual surface flow from random marks or unrelated puddles.

## Pre-animation shot reference images (mandatory)

Before animating an episode, generate one visual reference image for every storyboard shot (or one per scene only when several shots share the same composition). Every shot must carry explicit start and end timestamps on the episode timeline; its reference image represents that shot's intended visual moment. Each prompt must use the episode premise, shot action, camera/framing, transition context, channel visual direction, and continuity constraints. References are planning guides: they do not replace the storyboard, approved character/environment assets, animation, or creative QA. Review the complete reference board for story readability, composition, visual continuity, and channel identity before animation begins. Do not blindly treat independently generated images as consistent character models.

### $0 reference-image provider

The repository may use the Pollinations Classic anonymous image endpoint as an optional free reference provider, subject to its published limits at the time of use. The current documented route allows one image per 45 seconds per IP and scales output within a 768×768 image area. Request portrait 432×768 references, pace requests at least 47 seconds apart, and keep a manifest of prompts, shot IDs, filenames, provider, and generation time. The generated references belong in a workflow artifact, not source control.

No API key, paid credit, subscription, GPU, or local installation may be required. Never call authenticated or paid model routes, never fall back to a paid provider, and never buy or top up credits. If the anonymous route is unavailable, rate-limited beyond bounded retries, changes its terms, or returns non-image content, fail the stage clearly and preserve the story for retry. Check current provider documentation before depending on this route; free limits and availability can change.

A generated reference is not a final production asset and is not evidence of animation quality. The reference-generation stage must complete before shot animation starts. Review images at phone size; reject generic, incoherent, duplicate, or continuity-breaking references and revise prompts before animation.


## Episode duration standard (mandatory)

Every finished episode must be between **45 and 60 seconds inclusive**. The preferred target is **50–55 seconds**, but story needs take priority over hitting the midpoint. Never pad a shorter story with filler. The storyboard's timestamped shots must cover the selected duration without unintended gaps or overlaps, and the rendered file must match that duration within frame-rounding tolerance. Apply this rule consistently to all five channels, episode manifests, reference-image generation, Remotion compositions, render verification, and delivery QA. Reject episodes shorter than 45 seconds or longer than 60 seconds.


## Rich visual design and shot-prompt standard (mandatory)

A shot prompt must be a miniature art-direction brief, not a generic sentence that merely repeats the action. Before generating references, define a persistent episode visual bible with:

- **Art direction:** chosen medium and rendering language, level of stylisation, shape language, visual influences described in generic terms (never imitation of a living artist), and the intended finish.
- **World/environment:** geography, architecture, foreground/midground/background, scale, weather, spatial relationships, and recurring location details.
- **Hero subjects:** distinctive character and prop silhouettes, proportions, colours, materials, identifying features, and emotional/physical state.
- **Palette and lighting:** named dominant/accent colours, contrast, light source, direction, softness, reflections, shadow character, and any deliberate progression.
- **Material language:** surface-specific detail such as paper fibres, worn metal, stone grain, glass refraction, fabric weave, skin, foliage, or water.
- **Continuity anchors:** immutable identifying features and spatial facts that every shot must preserve.

Every shot prompt must combine the visual bible with the shot's action, story context, timestamp, composition, camera, transition context, and shot-specific continuity notes. Specify a single readable moment, clear focal hierarchy, designed depth, tactile surfaces, intentional lighting, and a strong silhouette. Include exclusions for generic clip art, primitive placeholder geometry, empty backgrounds, clutter, text, panels, watermarks, and inconsistent designs.

Do not use adjectives such as "beautiful", "rich", or "cinematic" as substitutes for concrete art direction. Describe what makes the image visually rich: the actual environment, subject design, material response, lighting, composition, and atmosphere. Keep the main subject large enough to read on a phone.

A text-only image endpoint cannot guarantee identical character or prop identity across independent generations. Reuse the same visual-bible descriptions and inspect the full reference board; record this limitation honestly. Do not claim reference conditioning or character consistency unless the provider actually supports it and the workflow verifies it.

**References are not the finished animation.** A generated still is a planning guide, not proof that the renderer can reproduce its detail or animate it. The animation pipeline must translate approved visual direction into layered environments, foreground/midground/background depth, moving subjects, material-aware effects, deliberate camera moves, lighting and compositing. Never satisfy the quality gate by placing static reference images on screen with simple pans and zooms. If the renderer cannot yet deliver the visual treatment, mark that gap as blocked and improve the renderer before producing more episodes.

Creative review must judge the actual rendered video at phone size, not just prompt wording or reference stills. Reject flat placeholder scenes, generic repeated compositions, weak material detail, lifeless movement, inconsistent subjects, and shots that do not communicate their intended action. A more elaborate prompt is an improvement to planning only; it is not evidence of a richer final video.


## Rendered visual richness standard (mandatory)

The Remotion output must translate the episode visual bible into the moving image, not merely produce clean geometry. For each shot, deliberately design:

- **Environment layers:** distant architecture/sky, middle-ground setting, foreground framing and subject plane. Use parallax or depth-aware camera movement only where the scene geometry supports it.
- **Surface character:** distinguish wet asphalt, stone, metal, paper, soil, leaves, glass, fabric and other materials through texture, edge treatment, highlights, reflections and response to movement. Do not apply one generic fill to every object.
- **Lighting and atmosphere:** motivated gradients, contact shadows, reflected light, restrained haze, rain or dust, and scene-specific highlights. Effects must reinforce the environment rather than obscure the action.
- **Subject acting:** expressive silhouettes, readable poses, weight, anticipation, follow-through and meaningful state changes. A wilted plant must visibly droop before it recovers; an object must move for a clear reason.
- **Camera grammar:** choose establishing views, close-ups, tracking, push-ins, pull-backs and reveal framing for story purpose. Camera motion and world-space movement must remain independently controlled.
- **Composition:** use foreground framing, negative space, scale contrast and focal hierarchy. Keep important action readable on a phone and avoid decorative detail that competes with it.

Procedural SVG/CSS details are acceptable under the $0 constraint only when they create a deliberate, polished visual result. Do not mistake adding speckles, gradients or more shapes for genuine art direction. A scene still fails if its subject, action, environment or material reads as a crude placeholder.

For every renderer change, render a representative clip and inspect the actual frames/contact sheet at phone size. Automated render success proves only that the code rendered. It does not prove that the visual treatment is attractive, coherent, expressive or clear. Record technical status separately from creative approval.


## Continuous weather coverage (mandatory)

When a scene depicts steady rain or another continuous weather event, the effect must cover the entire visible camera frame consistently for the full duration of the shot. Do not use a sparse, repeating particle pattern that creates obvious empty bands, dry corners, or moments when the weather appears to stop.

- Build rainfall from multiple independently staggered depth layers with varied streak lengths, thickness, opacity, and believable speed. Distribute particles across the full frame and wrap them continuously so coverage does not reveal periodic gaps.
- Maintain a clear, consistent direction and continuous replenishment as particles leave the frame. Natural variation in individual drops is welcome; conspicuous gaps in overall coverage are not.
- Keep screen-space rainfall independent of camera tracking and world-space movement unless a deliberate interaction is required. Check coverage after every camera crop, zoom, and aspect-ratio change.
- Avoid making rain an opaque uniform curtain. It should read as dense, continuous rainfall with depth and variation while preserving visibility of important subjects and actions.
- Add an automated coverage check where practical, but inspect representative frames and moving footage at phone size. A particle-count increase alone does not prove continuous visual coverage.

A shot fails weather QA if a viewer sees obvious empty patches, dry bands, inconsistent direction, or rain that appears attached to a moving object or camera-tracked environment.

## Studio-wide visual production standard: illustrated, layered, animated

The current procedural-SVG scene approach is a prototype, not the target visual standard. Do not mistake more SVG detail, extra particles, gradients, or denser geometry for premium visual production.

Every final episode must use a deliberate, authored visual-art pipeline:
- **Illustrated scene artwork is the visual foundation.** Build richly art-directed environments and subject artwork with tactile materials, coherent lighting, atmospheric depth, strong silhouettes, and a clear focal hierarchy. Procedural vector geometry may support diagrams, graphic accents, masks, or effects; it must not be the dominant visual language for cinematic scenes.
- **Separate visual layers by function.** Where the story requires it, prepare background/environment, midground, foreground, hero subjects, props, and effects as independently controllable layers. Preserve occlusion, contact shadows, scale, perspective, and lighting across layers.
- **Animate the actual story.** Hero subjects and meaningful props must move, react, deform, or transform when the storyboard calls for it. Use Remotion for purposeful motion, camera movement, parallax, lighting changes, rain, water, particles, and transitions. Do not pass off a still image with a slow zoom as a fully animated scene.
- **Validate generated artwork before rendering.** Require one readable, correctly sized image per storyboard shot; reject missing, corrupt, undersized, or near-duplicate images. A full set of repeated images is not a valid storyboard.\n- **Use generated shot artwork in the final composition when it is intended as production art.** A storyboard reference that is never consumed by the renderer is planning-only and must be labelled as such. Do not spend time generating a full set of images and then silently discard them. Every production asset must be mapped to a rendered scene or explicitly marked reference-only with a documented reason.
- **Continuity is designed, not hoped for.** Reuse approved subject/environment assets or maintain explicit visual anchors and review continuity between shots. Text prompts alone do not guarantee consistent character identity.
- **No primitive-shape substitution.** Do not approximate a detailed boat, plant, face, building, machine, or natural environment with a few basic polygons and call it finished artwork. Replace temporary placeholders before an episode can pass visual QA.
- **No visual-quality claims from source code alone.** Render the actual video, inspect a contact sheet and representative full-resolution frames, and review motion at playback speed. Evaluate texture, depth, composition, silhouette, material response, subject consistency, shot variety, and emotional readability.
- **Quality gate:** if a reviewer can reasonably describe the episode as plain vector shapes, clip art, a slideshow, or a set of unrelated stills, reject it for visual rework. Do not progress to the other four channel demos until the first episode passes this gate.
- **$0 constraint remains absolute.** Prefer original artwork created with genuinely free, verified tooling and free GitHub-hosted processing. If a richer asset workflow cannot be delivered within the verified free limits, report the blocker and propose a smaller compliant approach; never quietly call a paid API or consume paid credits.

A visual improvement that is accepted for one episode becomes a reusable studio-level component, asset rule, validation check, or production standard where applicable. Keep this canonical specification and the Claude skill mirror synchronized in the same change set.

## Shared layered 2.5D compositor and storyboard-driven timing

The shared video engine must compose each scene from explicit depth planes (background, far environment, middle ground, hero subjects, foreground, and atmosphere/effects). Each plane may receive its own controlled parallax, camera drift, scale, lighting, and motion treatment. Keep the compositor generic and reusable across all five channels; creative assets, palettes, and shot direction remain episode-specific.

The episode storyboard JSON is the source of truth for shot order, start/end times, and total duration. The Remotion composition duration and active-shot selection must derive from that data rather than duplicate hard-coded timing constants. Every storyboard shot must map to a rendered scene segment; the timeline must cover the full duration without gaps or overlaps. Add automated type-checking and timeline validation before rendering.

A layered compositor is infrastructure, not a visual-quality shortcut. It does not make primitive vector artwork premium by itself. Each depth plane must contain approved, story-relevant artwork with coherent continuity and material detail. Do not treat an image reference as a production asset unless the renderer actually consumes it. If the $0 artwork route produces irrelevant, corrupt, undersized, or repeated images, block the asset stage and report the limitation; do not silently fall back to crude geometric substitutes.

## Production artwork gate and provider rejection record

Generated concept/reference images are not production artwork. The render workflow must run the strict production-artwork gate before generating audio or rendering. Every storyboard shot needs its own valid, sufficiently large artwork file; each file must be loaded by the Remotion renderer through `staticFile()`, and the manifest must identify the approved integration. A reference-only manifest or empty production-artwork list must block the episode render. A blocked render is preferable to delivering a placeholder video.

The Pollinations Classic anonymous endpoint is rejected as a production-art source for the Paper Boat episode because the inspected results were near-duplicate, semantically unrelated indoor-corridor images. Do not automatically call it for production renders. Its old reference-generation script may remain available for isolated experiments, but it must never satisfy the production-artwork gate. Re-evaluate a provider only after its output is demonstrably relevant, distinct, sufficiently detailed, legally usable, and reliably available at $0.

## Audience-proven visual benchmarking: imitate techniques, build original IP

AnimationStudio must benchmark its visual craft against animation channels and studios with sustained, exceptionally high audience reach, including channels that achieve hundreds of millions of monthly views where reliable public measurement supports that claim. This is a permanent studio-wide requirement across all five channels, not an optional mood-board exercise or a one-episode reference.

Maintain a living visual-benchmark research file. Select relevant high-performing channels by format and audience (short-form 3D storytelling, character-led comedy, visual explainers, non-verbal comedy, cinematic animated series, and other relevant formats). Prefer official creator/studio material, YouTube/Google publications, and reputable measurement sources. Record the measurement period and distinguish verified channel-reported figures from third-party estimates. Do not treat subscriber totals or lifetime views as monthly views.

For each benchmark, inspect actual videos and document transferable craft techniques:
- first-second visual hook and immediate readability on a phone;
- strong silhouette, instantly readable subject and expressive posing;
- character/prop design, appeal and continuity;
- clear focal hierarchy, deliberate composition, depth and rich environments;
- purposeful camera movement, staging, timing, anticipation and visual payoff;
- fluid, convincing motion, secondary action, particles, weather, lighting and material response;
- colour scripting, contrast, palette discipline and shot-to-shot visual rhythm;
- transitions, visual surprises, emotional communication and memorable endings;
- thumbnail readability and a distinctive, consistent channel identity.

Convert observations into measurable production rules, shot-design checks, reusable renderer capabilities and quality gates. Evaluate what works for the specific channel and episode; do not blindly combine incompatible styles or chase trends that weaken story clarity.

Originality and rights are mandatory. Emulate principles and craft—not another creator's exact character designs, assets, scripts, shot sequences, branding, signature compositions or other protected expression. Build original characters, worlds, art direction and storytelling identities for each AnimationStudio channel. Benchmarking must raise quality, not make the channels look like copies.

A visual-benchmark report must include reference channel/video links, why each is relevant, the observed technique, how AnimationStudio can adapt it originally, and a testable acceptance criterion. Refresh the benchmark library periodically as audience patterns and successful formats evolve. No publishing is authorised by this requirement.

## Competitive audience-growth and packaging system (mandatory)

Use `research/competitive-channel-playbook.md` as the living evidence-backed playbook. The research covers high-reach channels' titles, descriptions, thumbnails, story/script structures, sound, production systems, catalogue strategy and audience analytics. It is a permanent studio-wide requirement, not a one-off research report.

**Core rule:** learn transferable principles and production craft; never copy competitor characters, stories, scripts, artwork, thumbnails, compositions, shot sequences, branding, music or signature expression. Do not assume that a competitor's visible tactic caused its view count. Label official evidence, public metadata, third-party estimates and our hypotheses separately.

### Episode packaging gate

For every episode, generate and validate the following before it can be marked ready:

- **Concept promise:** one sentence stating the unique visual question, impossible event, emotional conflict or causal surprise. The episode must deliver this promise immediately.
- **Title candidates:** produce 3–5 distinct candidates. Score clarity, curiosity, truthfulness, originality, channel fit and mobile truncation. Put the distinctive subject/curiosity phrase first. Avoid generic titles, misleading curiosity gaps, excessive all-caps and repetitive emoji. Episode numbering must not make a first-time viewer feel excluded.
- **Description:** write a unique description. Its opening 1–2 lines must describe the actual episode and naturally include its central subject. Add only relevant channel context, real links, credits, rights/attribution and a small set of relevant hashtags. Never pad the description with keyword dumps or generic promises.
- **Hashtags/tags:** use a small, accurate set of episode-relevant hashtags. Do not treat backend tags as a primary growth lever; YouTube says tags play a minimal discovery role except for common misspellings. Do not stuff tags into the description.
- **Thumbnail:** create a bespoke 9:16 Shorts cover and retain a clean frame-safe composition. Use a single dominant subject, unmistakable action/emotion, strong silhouette, readable contrast and a simple background. Little or no text; if used, keep it short and legible on a phone. The image must truthfully represent the episode. Create a 16:9 derivative where useful, but do not stretch/crop the vertical design carelessly.
- **Promise match:** title, description, thumbnail, first seconds and ending must all describe the same story. Reject any mismatch or thumbnail promise that the episode does not fulfil.
- **Metadata validation:** preserve the existing minimum of three meaningful distinct words shared across title, description and hashtag text. Also validate that each element remains accurate and natural; never insert irrelevant words merely to satisfy the overlap test.

### Visual-story script standard (45–60 seconds, wordless)

- Start with the main abnormality, action, consequence or emotional contradiction already happening. No logo intro or slow empty establishing shot.
- Make the central question and main subject readable within the opening second on a phone.
- Build a simple causal/emotional arc: hook → understandable goal/world rule → escalation → turning point/reveal → satisfying visual payoff.
- Every beat must change what the viewer knows, feels or expects. Every shot must contribute to story, character, setting or payoff.
- Prefer one central question, one dominant emotional thread and one coherent visual rule. Do not cram several unrelated facts or twists into one minute.
- Use recurring characters, visual motifs and episode families to create recognition and return visits, but keep every episode understandable without prior lore.
- Use visual metaphors only when they make the premise more legible or emotionally powerful. A visual script must work when muted; sound enriches meaning but cannot carry essential plot information.
- Keep the 45–60-second requirement absolute. Competitors' shorter or longer formats are references for craft, not permission to change our format.

### Channel-specific adaptation

- **consequence-engine:** concrete object/action hooks, visible causal ladders, escalating consequences and surprising but fair reversals.
- **feelings-have-physics:** instantly legible emotion, expressive acting, visual metaphors and physical transformations that externalise the feeling.
- **civilizations-of-the-impossible:** one memorable world rule, readable environmental adaptation, coherent geography and recurring world motifs.
- **living-blueprint:** satisfying step-by-step transformation, legible mechanisms, material detail and cause/effect between assembly stages.
- **the-unseen-connection:** curiosity-led clues, repeated visual motifs, controlled reveals and a final connection that reinterprets earlier details.

Do not impose one competitor's style or one thumbnail/title template across all five channels. Maintain separate channel palettes, silhouettes, visual grammars, recurring motifs, sound identities and title vocabularies.

### Audience learning loop

The YouTube recommendation system is personalised and aims to match viewers with videos they want and maximise long-term satisfaction. Do not chase a mythical single algorithm trick. Once performance data is available through user-authorised channel access, analyse each episode by format and channel using:
- Shorts shown in feed and chose-to-view/viewed-vs-swiped-away;
- engaged views (retained in Analytics after the 31 March 2025 Shorts view-count change);
- average view duration and average percentage viewed;
- retention curve/drop-off moments;
- likes, shares, subscribers gained, returning viewers and traffic sources where available.

Raw Shorts views alone are not a sufficient quality measure because a Shorts view now counts when playback starts or replays without a minimum watch-time threshold. Use engaged views and retention to compare how well viewers chose to continue watching.

For each experiment, record the hypothesis, the one variable changed, audience/sample size, observation window, outcome and decision. Compare similar-length episodes within the same channel. A retention graph identifies where attention changed; inspect the actual footage to understand why. Do not declare a winner from tiny samples or one upload. Optimise for satisfied viewers, clarity, repeat interest and genuine payoff—not deceptive loops or artificially prolonged endings.

### Platform and audience safeguards

- YouTube's native title/thumbnail A/B testing currently excludes Shorts. Do not assume Shorts can use that feature. Use it only for eligible non-Shorts videos if the account has access.
- YouTube currently documents custom Shorts thumbnail upload in Studio on desktop for verified accounts, with 9:16 recommended; the mobile Shorts flow also supports selecting a frame. Keep a generated cover asset regardless, and verify the actual available account workflow before any publishing automation.
- Descriptions should be unique, with the episode subject in the opening lines. Backend tags have minimal discovery value except for misspellings; hashtags should be relevant and restrained.
- Determine the intended audience honestly. If an episode is directed to children, correctly apply the platform's made-for-kids designation and account for disabled/restricted features. Never mislabel content to retain comments, notifications, personalised ads or other features.
- Never publish or connect channel credentials as part of research. Publishing remains disabled until explicitly authorised.

### Research-to-code rule

Every accepted competitive insight must be linked to its source and translated into a reusable studio rule, prompt, schema field, validator, thumbnail/storyboard check, renderer capability or analytics record where technically appropriate. Keep hypotheses labelled until tested. Refresh the playbook periodically; preserve dated snapshots and source windows. The canonical root skill and Claude Code mirror must remain synchronised, and CI must validate both.


## Premium cinematic production direction (user-approved, mandatory)

**Approved direction:** pursue premium cinematic animation using the best reliable free technologies available, with a cloud-first workflow, a strict USD $0 operating ceiling, and five independently recognisable channel identities.

This is a quality ambition, not permission to claim photorealism, studio-grade 3D, or a capability that the current free pipeline cannot actually deliver. The production system must choose the strongest achievable visual treatment and disclose any quality gap. Never silently downgrade to crude placeholder geometry, unrelated stock/generated images, or a slideshow.

### Studio-wide technical foundation; channel-specific creative output

Build one maintainable shared production engine for reusable capabilities: asset validation and manifests, scene graph, 2D/2.5D compositing, camera controls, depth/parallax, lighting and shadows, motion/effects, audio synchronisation, rendering, contact sheets, and QA. These shared capabilities must not impose a common art style.

Keep separate per-channel visual bibles, palettes, material/texture language, shape and silhouette rules, environment design, character/prop libraries, camera grammar, motion principles, transition language, sound identity, and thumbnail composition. A viewer should be able to distinguish the channel from the visual treatment even before reading its name. Episode-specific art direction may vary inside its channel identity when the story justifies it.

### Cinematic craft requirements

- **Composition:** establish a clear focal subject, foreground/midground/background separation, deliberate negative space, readable silhouettes, and purposeful shot scale. Avoid clutter and accidental tangencies.
- **Environment:** use coherent geography, designed set dressing, material variation, atmospheric depth, and continuity between camera angles. No empty generic backdrops where the story requires a believable world.
- **Lighting:** motivate key, fill, rim, practical, ambient, and atmospheric light from the scene. Preserve subject separation and exposure continuity; use contrast to guide attention and emotion rather than decoration.
- **Camera:** plan establishing, medium, close, insert, tracking, reveal, and transition shots intentionally. Camera motion must be smooth, motivated, independently controlled from world animation, and never obscure the action.
- **Motion:** use anticipation, follow-through, easing, weight, contact, deformation, secondary motion, and believable timing where appropriate. Effects and moving objects must obey the episode's spatial and physical rules.
- **Continuity:** preserve character/prop identity, proportions, scale, screen direction, geography, lighting, weather, and state changes across shots. Record asset IDs and continuity constraints in the shot/asset manifest.
- **Effects:** rain, water, smoke, fire, dust, cloth, particles, reflections, and impacts must be continuous and scene-appropriate. No unexplained gaps, looping seams, frozen overlays, or effects that drift independently of their intended coordinate space.
- **Sound-image relationship:** synchronise designed sound effects, ambience, and music to visible actions and emotional turns. The story must remain understandable when muted.
- **Edit:** every shot must be used, every transition must be intentional, and the complete 45–60-second timeline must have no unintended gaps or overlaps.

### $0 cloud-first technology selection gate

Before adding a tool, model, renderer, asset provider, font, audio library, or hosted service, verify and record:
1. It can be used at no monetary cost for this project's intended automated and commercial use.
2. It does not require a paid trial, credit purchase, subscription, or payment method that may incur charges.
3. Its licence permits the intended output and redistribution; attribution and restrictions are recorded.
4. Its free quota, concurrency, storage, bandwidth/egress, runtime, and rate limits are sufficient for the proposed workflow.
5. It works in the supported cloud environment and does not require the user's local GPU or a heavyweight local setup.
6. It can be tested with a representative asset/shot before being accepted as a production dependency.

Record provider, product/model/version, evidence URL, access date, licence, quota, known limits, and test outcome. A free GitHub Actions runner is not a promise of unlimited or suitable video rendering. Never call a paid endpoint or consume credits to test a hypothesis. If a reliable free source for a required asset type is not found, keep that asset stage blocked and research alternatives; do not substitute irrelevant or low-quality output.

### Artwork and scene acceptance

Every production shot must reference approved, episode-specific artwork or a procedurally authored asset that genuinely meets the channel's visual standard. Each asset record must include a stable ID, intended shots, source/creation method, dimensions, licence/provenance, channel identity, continuity notes, approval status, and renderer integration status.

Reject repeated near-duplicate images used to fake shot variety; generic images unrelated to the storyboard; crude geometric placeholders presented as finished artwork; character or environment design drift; visible seams, stretching, accidental cropping, empty gaps, and mismatched perspective; and unapproved reference images. A reference or moodboard is not a production asset. A successful render is not proof that its artwork is good.

### Required visual review

For every candidate episode, produce and inspect the rendered video at normal playback speed and phone-size scale; a timecoded shot/contact sheet; selected full-resolution frames for detail, lighting, and continuity; a shot-usage report proving every storyboard shot appears in the final render; an effects continuity report for effects intended to run continuously; and separate technical QA and creative QA results.

Creative review must assess story clarity, focal hierarchy, visual polish, channel identity, continuity, motion, camera, lighting, effects, and sound synchronisation. Record defects by timestamp and shot ID, repair them, rerender, and reinspect. Do not approve based only on screenshots, metadata, a successful CI run, or the existence of an MP4.

### Implementation priority

1. Audit the current renderer, artwork gate, manifests, and free cloud execution constraints; document what exists versus what is missing.
2. Complete and approve five channel visual bibles without merging their creative identities.
3. Solve and test a reliable $0 artwork pipeline with representative shot-specific assets.
4. Upgrade the shared engine only where an actual storyboard/asset test demonstrates a need.
5. Rebuild and review the Paper Boat demonstration as the first end-to-end quality test for consequence-engine; do not treat it as approved until the user can clearly understand and accept the visuals and sound.
6. Only after the first episode passes, adapt the proven shared capabilities to the remaining four channels.

The user's approved direction does not relax any existing constraints: 45–60 seconds inclusive, vertical 9:16, original concepts and expression, cloud-first, USD $0, no public publishing, and no rollout to the other four demonstration episodes before the first one passes review.


## Sequential episode artwork production (mandatory)

Artwork generation and visual approval must proceed one complete episode at a time, never as a five-channel batch. The workflow must accept exactly one selected channel per run, generate only that channel's storyboard shots, and preserve other channels' review assets and manifests. Generate the selected episode's complete ten-shot artwork set (or resume only that same episode) before beginning another channel. Review every shot against the mandatory artwork quality standard, regenerate rejected shots, and approve the episode's complete artwork set before rendering. After rendering, inspect the actual video and pass technical and creative QA before opening artwork production for the next channel. A prior mixed-channel pilot batch may be used as a resume source, but assets for the selected channel must be replaceable without deleting or altering other channels' records. Keep generated artwork review-only until human visual review and separate rights approval are complete. Enforce a single active artwork-generation workflow with concurrency control and keep batch sizes within verified free provider quota.

## Daily production deadline and sequential queue (mandatory)

The daily production window is **after 01:00 and before 15:00 Uganda time (Africa/Kampala, EAT / UTC+3)**. The scheduler must not start daily production before 01:00 local time. It must complete all three target episodes before 15:00 local time, subject to the quality and recovery rules below.

The daily production target is three completed videos across the five channels, produced strictly one episode at a time. Do not start artwork generation for the next episode until the current episode has completed its artwork review, render, technical QA, and creative QA. Rotate channel selection fairly so that each channel receives regular production slots; persist the queue and resume state so retries do not cause duplicate episodes.

**Hard daily deadline: 15:00 Uganda time (Africa/Kampala, EAT / UTC+3), equivalent to 12:00 UTC.** All three target videos must be fully rendered and pass all required technical and creative quality gates before 15:00 local time. Starting a job or finishing artwork alone does not count as completion. The scheduler must reserve enough time for sequential generation, selective regeneration, rendering, and inspection; it must not launch work that cannot reasonably finish before the deadline. Stop starting new episodes when the remaining production window is insufficient for a full quality-approved episode. Never weaken a quality gate, skip review, or mark a failed/incomplete episode ready to meet the deadline. If fewer than three episodes pass by 15:00, report the actual number completed and preserve the remaining queue for the next production window. Use an explicit timezone-aware schedule and concurrency lock; do not rely on the runner's default timezone. Public publishing remains disabled.

## Daily manual-upload delivery package (mandatory)

The daily production target is three fully finished, quality-approved videos, generated strictly sequentially (one complete episode at a time) between 01:00 and 15:00 Uganda time (Africa/Kampala, UTC+3). The user manually downloads and uploads; the studio must never publish or upload automatically.

After all three episodes pass creative and technical QA, package one ZIP with one clearly named folder per episode. Each folder must contain the final MP4, episode-specific thumbnail, upload metadata (title, full description, hashtags, target channel ID and channel name), and a ready-to-post comment. Include a root README identifying the three destination channels. The target channel ID must be the stable internal channel slug; do not invent a public YouTube channel ID. If a real YouTube channel ID has not been configured, record it as null and make the internal destination unmistakable in filenames, folder names, metadata, and README.

The ZIP packager must refuse to create a delivery archive unless exactly three distinct registered channels are represented, all referenced video and thumbnail files exist and are non-empty, every episode is marked ready, each technical and creative quality gate is passed, all required metadata and comment fields exist, and title/description/hashtags satisfy the three-shared-meaningful-words rule. Packaging is a delivery step only: it must not infer approval, alter QA status, or upload/publish files. A missed deadline or failed episode must never be hidden by packaging incomplete work.

## Mandatory repeated artwork inspection gate

Every artwork image must be inspected individually several times before any downstream stage may use it. Generation is not approval. Apply the mandatory four-pass protocol in `production/artwork-review-protocol.json` and the scoring/defect rules in `production/artwork-quality-standard.json`:

1. **Shot-brief compliance:** compare the image with its exact storyboard shot; verify named objects, visible action, composition and intended meaning.
2. **Technical and visual inspection:** inspect full resolution and phone size; verify dimensions, sharpness, edges, lighting, colour, anatomy, physical coherence and absence of generation defects.
3. **Continuity and episode-fit inspection:** compare with the episode anchor and neighbouring shots; verify character/prop/environment continuity and the channel's visual identity.
4. **Final reinspection after repair:** reopen the exact final file, repeat all checks, rescore all seven dimensions (each at least 4/5), and record the exact SHA-256.

Record every pass, reviewer, UTC timestamp, findings, per-dimension scores, critical defects and file hash. A repair or regeneration changes the hash and invalidates all previous approvals: restart all four passes. Any failed check means reject/repair/regenerate and remain at the artwork stage. Rights/licence approval is separate. Never integrate an image into Remotion, animate it, render an episode, or package delivery until every required image has passed all four documented reviews and the separate rights gate. Do not infer approval from a successful generation job, a contact sheet, a file's existence, or another image's approval.


## Independent scene-layer animation gate

A storyboard image or flattened illustration is not an animated scene. Before registering or rendering any production shot, provide a per-shot manifest based on `production/scene-layer-manifest.template.json` and validate it with `scripts/validate_scene_layers.py`. Every shot must contain separate, unique, real image files for the background, at least one independently movable subject or story-critical prop, and a moving environment or foreground layer. Non-background layers must retain transparency. Each layer must include its own physical motion instructions, supported motion channels, provenance, SHA-256, and separately reviewed commercial-use permission. Camera movement never counts as subject or prop animation. The shot's audio prompt must describe synchronised sound effects and continuity with the episode's music/ambience. A template, contract, prompt, or manifest alone is not an asset or rendered animation. Keep production compositions unregistered until actual layer assets and rights pass validation; inspect the resulting rendered clip at normal speed and phone size before approval. Do not bypass the $0 fail-closed provider gate.

### Meaningful alpha coverage (validator-enforced)

Every non-background PNG/WebP layer must preserve an alpha channel and contain at least 0.1% fully transparent pixels and at least 0.1% visible pixels. This rejects token one-pixel transparency and nearly empty layers while remaining permissive for sparse environmental overlays. A passing coverage check is only a structural separation signal; it does not prove that the mask follows the correct subject silhouette or that the layer is visually approved.

## Segmentation and background reconstruction gate

The primary experimental segmentation candidate is rembg's promptable `sam` model using explicit positive-point prompts, with Meta's official SAM model licensed Apache-2.0 and rembg's wrapper code MIT. Run a separate prompt/mask for each independently movable object. Use rembg's `isnet-general-use` (Apache-2.0 model) only as a conventional foreground-matte baseline; it may combine several foreground objects. Verify the exact downloaded model/checkpoint licence and hash. Neither candidate is benchmarked or production-approved. Use only a no-cost CPU experiment on a public GitHub Actions runner; do not invoke hosted inference APIs or paid services.

A single foreground matte is not enough when a character and several props need independent movement. Every independently animated subject or story-critical prop needs its own accurate mask and transparent cutout. The original image must be retained, and a clean background plate must be reconstructed and inspected after removing each object. A cutout does not restore hidden background pixels. Keep all outputs pending human visual review and separate rights review; never infer production approval from alpha coverage or a successful segmentation run.

Do not adopt BRIA RMBG 2.0 weights for public/monetized production without a suitable commercial licence. Exclude MAT absent explicit permission because its official repository describes the code/models as research-purpose only. Do not adopt LaMa pretrained weights until the exact selected weight licence is independently verified; the code repository's licence alone is not enough. See `research/free-segmentation-and-background-reconstruction-audit.md` and `production/scene-layer-contract.json`.

Before any production approval, benchmark at least five representative images and inspect masks/cutouts/background plates at full resolution and phone size. Reject halos, missing limbs or prop details, holes, false foreground, edge chatter, and reconstruction artifacts. This gate does not solve the separate image-to-video, animation, audio, or daily throughput blockers.

### Segmentation experiment implementation

A manual, CPU-only experiment is implemented in `.github/workflows/experiment-sam-segmentation.yml`, using `scripts/run_sam_segmentation_experiment.py`. Select either promptable SAM (one prompted object per run) or the automatic IS-Net foreground baseline. The first sample targets the traveller in the `living-blueprint` review image. Both produce a grayscale mask, transparent cutout, checkerboard preview, and SHA-256/model/diagnostic manifest. IS-Net is a comparison baseline and may merge multiple foreground objects; it does not replace separate object masks. Outputs remain pending human inspection and rights review, and no background reconstruction is performed. CI validates the experiment code, but does not prove either model produces a usable mask. Do not claim segmentation works until actual outputs from both models are inspected at full resolution and phone size.


## Mandatory originality, authenticity, and viewer-experience standard

This standard applies to every topic, script, storyboard, shot, asset, thumbnail, soundscape, and finished episode across all five channels. Read and enforce `production/creative-originality-standard.json`.

**Originality and viewer experience outrank production convenience, automation, and output volume.** Do not manufacture episodes by filling a schedule with formulaic or cosmetically altered ideas.

- Do not impose a fixed script structure, hook formula, scene sequence, emotional arc, reveal pattern, transition package, or ending template. Choose a narrative form because it serves the particular story.
- Do not force every story into the same beat count, beat labels, or beat order. Story structure must emerge from the individual premise; validation checks coherence and timing without prescribing a universal formula.
- Reject templated, inauthentic, derivative, repetitive, misleading, or superficial content. A new character name, colour palette, location, or prop does not make a recycled premise original.
- Compare every proposed episode against the full history of all five channels. Check premise, causal mechanism, motivations, conflict, discovery sequence, visual metaphor, shot grammar, emotional journey, and payoff—not only exact wording.
- Do not reuse distinctive scripts, storyboards, scene compositions, visual sequences, sound designs, thumbnails, central twists, or generated assets across episodes. Recurring characters and world elements are allowed only when intentional and meaningful to that channel's identity, not as shortcuts for content reuse.
- Make characters' actions and reactions credible within the story's world. Stakes, emotion, cause and effect, and resolutions must be earned rather than inserted to satisfy a formula.
- Design for the viewer: create a natural reason to keep watching, maintain curiosity and clarity, make each moment contribute, and deliver a satisfying emotional or intellectual payoff. Never use misleading hooks or empty suspense.
- Let pacing, shot length, camera language, transitions, sound, and visual treatment vary according to the episode. Do not repeat the same rhythm or sequence by default.
- Protect each channel's identity while ensuring its episodes are also creatively distinct. Cross-channel differences must be conceptual and narrative, not just cosmetic.
- Automated exact-match and semantic-similarity checks are warning systems, not proof of originality. Human creative review must examine authenticity, originality, viewer experience, and similarity to recent work.
- Score each creative-review dimension from 1–5. Every dimension must score at least 4; any critical plagiarism, disguised reuse, misleading bait, incoherent motivation, or materially repetitive structure blocks delivery regardless of average.
- When an idea feels generic, familiar, forced, or too similar to recent output, rewrite or reject it. Never lower the standard to meet a daily quota.

Every episode's creative review record must document closest prior comparisons, meaningful differences in premise and structure, viewer-experience rationale, authenticity/internal-logic notes, dimension scores, reviewer, UTC review time, decision, and repairs. Do not label an episode original or authentic solely because an automated validator passed.


### Mandatory video-to-video rule
Compare each new episode video-to-video against the complete available episode history: every prior video in its own channel and every prior video in the other four channels. Same-channel comparisons are mandatory. Compare premise, causal mechanism, story structure, motivations, emotional journey, opening, escalation, turning point, reveal, ending, visual language, shot patterns, pacing, and distinctive audio. Cosmetic changes do not count as originality. Record closest same-channel and cross-channel comparisons separately; reject or redesign any materially similar concept. A recent-episode repetition scan is additional and never replaces full-history comparison. For every candidate story file, run `python scripts/compare_episode_history.py <candidate-story.json>` against the `episodes/` archive and retain its JSON report with the creative review. Treat high lexical overlap as a mandatory human-review warning; treat low lexical overlap as no proof of originality. Do not approve the candidate until a human has compared meaning and creative execution across every listed prior episode.

### Originality evidence workflow (mandatory)

For every candidate episode, generate a fresh comparison report against the complete current history before human review:

`python scripts/create_episode_originality_report.py <candidate-story.json> --output <episode-originality-comparison.json>`

Then prepare a human-review scaffold from that report:

`python scripts/create_episode_originality_review_template.py <episode-originality-comparison.json> --output <episode-originality-review.json>`

The scaffold must enumerate every same-channel and cross-channel prior episode and provide one pairwise finding per comparison. A human reviewer must inspect every pair, record substantive differences and viewer-experience distinctions for each, mark each pair `distinct` only when the difference is genuine, complete all ten scores, identify themselves, record a UTC timestamp, and explicitly confirm full-history review. Any unresolved or insufficiently distinct pair blocks overall approval. The scaffold is not approval and must never be auto-approved or treated as completed review. After review, the delivery packager must validate the story, comparison report, and review record together; it recomputes the report against current history and blocks stale, altered, missing, or unapproved evidence. Run `python -m unittest discover -s tests -v` to exercise the evidence gates. This workflow currently validates story-level descriptions and human review records; it does not automatically understand finished video frames, motion, or audio.


---

## Current implementation status and execution addendum — 2026-12-21

This section is the current source of truth for implementation status and supersedes older implementation-priority statements where they conflict. A specification, prompt, fixture, workflow definition, or passing synthetic test is not evidence that a production capability is complete.

### Verified implemented and tested

- Remotion scene sequencing and motion-layer keyframe interpolation are implemented.
- Synthetic pixel-level motion regression is implemented and has passed in GitHub Actions.
- Episode-level ambient layers can persist across scene cuts; a synthetic continuous-rain regression has passed.
- Scene-layer manifests have structural, file, alpha, provenance, motion-track, hash, and authored-keyframe bounds validation.
- Artwork brief generation, review-only artwork-generation workflow scaffolding, four-pass artwork review rules, and artwork quality validators exist.
- Entertainment-first gate and five channel-specific concept candidates exist. The Paper Boat is a technical experiment only and is not a publishing candidate.
- Originality comparison/review scaffolds and story-level evidence validators exist; they do not establish full semantic or finished-video originality.
- Studio validation workflow passed on commit `338a468fc00ec2ccc91b794bb0dfa6a74fadb450`.

### Implemented but not yet proven in production

- Blender CPU benchmark: workflow and script exist. The earlier attempts failed before producing a measurement. A compatibility correction was committed as `338a468fc00ec2ccc91b794bb0dfa6a74fadb450`; its workflow run was still in progress at the time of this update. No Blender render-time result or feasibility conclusion is available yet.
- SAM/IS-Net segmentation: experiment code/workflow exists, but representative outputs have not been fully inspected and approved. No production segmentation or background reconstruction pipeline is established.
- Cloudflare Workers AI artwork generation: remains fail-closed and must not be invoked until the user explicitly confirms the Free plan and sufficient remaining daily capacity. Do not assume quota or account status.

### Not yet implemented or not production-complete

- Reliable, verified $0 artwork creation at the required visual quality.
- Approved episode-specific character, prop, and environment assets for production.
- Production-ready independent layer extraction and clean background reconstruction.
- Complete subject/environment animation using approved artwork.
- Real synchronised sound effects, original music, audio mixing, and audio QA.
- End-to-end video encoding with approved production artwork and audio.
- Automatic episode-specific 16:9 thumbnail creation and complete metadata generation across the pipeline.
- Fully automated recurring topic discovery/replenishment and durable production queue/recovery.
- Full semantic originality review across finished videos.
- Complete three-video daily delivery ZIP with all required assets and verified gates.
- Five finished demonstration episodes, one for each channel.

### Current first-episode direction

The current development candidate is **The Umbrella That Built a House** in `episodes/living-blueprint/the-umbrella-house-rescue-01/`. It is a 50-second, ten-shot storyboard and prompt candidate only. It has no generated/approved artwork, finished animation, finished audio, approved thumbnail, or publishable video. It must pass the complete artwork, rights, animation, sound, technical, and human creative-review gates before it can be called finished.

Do not revert to the Paper Boat as the publishing target. It remains a technical experiment only. The user requires genuinely entertaining, original work; production convenience and daily volume must never lower that bar.

### Required next execution order

1. Finish and inspect the bounded Blender CPU benchmark. Report the measured result only after the workflow succeeds; this neutral-geometry benchmark is only an initial feasibility signal, not proof that a representative episode can be rendered affordably or attractively.
2. Establish a $0-compliant, commercially permitted artwork route and create a representative, visually compelling character/prop/environment test. Do not use paid APIs, credits, or unverified quotas.
3. Inspect actual segmentation/cutout/background reconstruction results on at least five representative images before accepting that approach.
4. Complete one representative shot with approved artwork, independently movable layers, genuine subject/environment motion, synchronised sound, and a rendered clip. Inspect at normal speed and phone size.
5. Only after the representative shot is accepted, scale to the complete Umbrella episode, complete all artwork reviews and rights checks, then render and review the full episode.
6. Do not begin the other four demonstration episodes until the user accepts the first complete episode's story clarity and audiovisual quality.
7. Only after all three daily target episodes independently pass every required gate may the delivery ZIP be created. Public upload/publishing remains disabled.

### Reporting rule

For every stage, report one of: planned, implemented, tested, production-approved, blocked, or not started. Include the evidence (commit, workflow run, artifact, review record) where available. Never equate CI success, prompt completion, generated files, or synthetic regressions with a finished episode. At present, no approved finished episode and no daily delivery ZIP exist.

---

## Authoritative creative workflow update — 2026-12-24

This section is the current controlling production instruction. Where an earlier section, pilot, fixture, or validator conflicts with this section, this section takes precedence. Update affected code, schemas, examples, and tests rather than leaving contradictory rules in place.

### A. Originality: no templated episodes

Every episode must be independently conceived. Do not impose a standard hook, beat sheet, number of beats, shot count, scene order, emotional arc, reveal mechanism, transition sequence, note placement, or ending. There is no universal episode template.

Develop the story first, then choose its structure, visual grammar, pacing, shot count, scene duration, camera language, and sound design because those choices suit that story. Reusable production components are allowed; reusable story formulas are not. A channel's recognisable identity is not permission to repeat its last episode's premise or execution.

Do not pad a story to reach a shot quota, force a character into a scene, insert an artificial conflict, add a twist because previous videos had one, or make every story follow the same escalation pattern. Use as many shots and story beats as the individual episode genuinely needs while meeting the strict 45–60-second total duration. The timeline must cover the full duration with no unintended gaps or overlaps.

Originality review must compare each candidate against the complete available episode history across all five channels. Compare premise, causal mechanism, motivations, sequence of events, emotional journey, visual metaphor, shot grammar, pacing, reveal and ending. Cosmetic changes do not make a repeated story original. Automated similarity is evidence for review, not proof of originality.

### B. Topic ideation and selection

When the skill is invoked in a model-enabled creative session, it must independently initiate ideation; the user does not need to provide a topic. It must inspect all five channel profiles, topic libraries, reserved topics, rejected ideas, episode manifests, and prior story history before generating candidates.

Generate multiple genuinely different candidate ideas for each channel. Draw from varied human experiences, science, history, psychology, engineering, architecture, nature, systems, mysteries, speculative worlds, and original fictional situations. Research factual premises with reputable sources and preserve URLs, access dates, and uncertainty notes. Clearly distinguish established fact from fictional invention.

Each candidate must record a stable ID, channel, concise premise, central curiosity, visual storytelling opportunity, likely audience experience, originality rationale, factual/research status, feasibility, quality scores and scoring rationale. Evaluate originality, clarity, visual potential, emotional or intellectual engagement, channel fit, feasibility and payoff. Reject ideas that are derivative, visually weak, incoherent, misleading, or too similar to prior work. Never lower the bar to fill a reserve or schedule.

Selection should choose the strongest eligible candidate, not simply the first candidate or highest numerical score. Check the complete cross-channel history before reserving it. Record why it was selected and retain rejected candidates with reasons so they are not silently regenerated.

**Execution boundary:** a Claude/Monkey/model-enabled skill invocation can perform creative ideation using its available model capability. GitHub Actions by itself does not supply a generative model. Do not claim unattended scheduled AI ideation or replenishment is operational unless a permitted, genuinely $0 model endpoint or other model runner has been integrated and verified. A topic selector that chooses from existing JSON records is not an ideation engine.

### C. Story development and visual script

Turn the selected topic into an original story, not a topic explanation. Decide what happens, who or what matters, what changes, why events follow one another, and what viewers should feel or discover. The story's narrative form must arise from its premise; no prescribed beat names or order are allowed.

Write a visual animation script because the channel format is wordless. It is not a spoken-word script. It must describe the visible actions and the sounds that accompany them. No narration or dialogue may be written.

Every shot should contain enough production information to be actionable: visual action, subjects and props, setting, character expression and body performance where relevant, camera framing/movement/focus/speed/purpose, transition, sound cues, environmental motion, timing, and continuity dependencies. Include only what the shot actually requires.

The final timeline must be 45–60 seconds inclusive, with 50–55 seconds preferred when natural. Shot count and individual shot length are story-led, not fixed. A validator may check timing, continuity and required information, but must not force one universal number of shots or story beats.

### D. Authentic YouTube title

Develop a working title after the story premise is clear, then finalise the title after the story and visual plan are locked. Generate several distinct candidates internally and choose the strongest truthful title.

The title must accurately describe the actual episode, communicate a specific subject or curiosity, sound natural, be easy to understand, and give a genuine reason to watch. It must not promise an event, reveal, result, fact, or emotion that the finished video does not deliver. Avoid generic filler, keyword stuffing, fake urgency, misleading clickbait, repetitive title formulas, and unnecessary all-caps. Keep within YouTube's 100-character title limit. The title must be specific to the episode and must not be copied from another creator or recycled from the channel's history.

The final title, description, thumbnail, and hashtags must agree with the rendered episode. The title is not a substitute for a good story.

### E. Optional one-way note policy

A note is an in-world written communication, such as a physical note, letter, notice, decree, warning, invitation, rejection, or other message that a character receives or discovers. It is not a caption, explanatory overlay, subtitle, narration substitute, or decorative text for the audience.

Each video may contain **zero or one note only**. Zero notes is fully valid and must remain the default whenever a note adds no genuine story value. One note is allowed only when the particular story naturally benefits from it. Never force a note into a story, and never include more than one note in an episode.

If a note is used, it is one-way communication: a sender issues or leaves it and a recipient receives or discovers it. The recipient must not reply with another note, letter, written message, document, or other written response. The note may trigger a decision, discovery, consequence, or emotional reaction, but it must not become a written conversation. The recipient's response is shown through facial expression, eye movement, posture, gesture, movement, and subsequent physical action.

The note's message should be legible when the story depends on the audience reading it. Keep it concise and plausible within the story world. Do not turn the note into an explanatory caption telling viewers what an already-visible action means.

### F. Wordless audio policy

No spoken words, dialogue, conversations, voice-over narration, verbal introductions/conclusions, or reading a note aloud. This prohibition applies to every character and every channel.

Natural nonverbal vocalisations are allowed when appropriate: gasps, sighs, laughter, sobbing, crying, screams, groans, hums, breath catches, and expressive breathing. These sounds must not contain intelligible words or become disguised dialogue. Music, ambience, environmental sounds, object sounds, and designed sound effects are allowed.

The story must remain understandable with audio muted. Audio enhances emotion, rhythm, physicality, and atmosphere; it must not carry essential plot information that the visuals fail to communicate.

### G. Production workflow and decision gates

The end-to-end process is:

1. **Trigger:** start through a model-enabled skill invocation or a verified automation trigger. Do not imply GitHub Actions can generate ideas without a model integration.
2. **Context/history:** load channel profiles, libraries, episode archive, exclusions, reserves, prior decisions and current production state.
3. **Ideation:** generate multiple original candidates for the five independent channels.
4. **Evaluation:** score candidates, research factual claims, compare full history and reject weak or derivative ideas.
5. **Selection/reservation:** reserve the strongest eligible topic idempotently and record rationale.
6. **Story development:** write the original premise, story and visual script; decide naturally whether zero or one note is appropriate.
7. **Working title:** draft truthful YouTube title candidates.
8. **Storyboard:** derive an episode-specific shot list with timing, action, camera, continuity, environmental movement and audio cues. No fixed shot count or sequence.
9. **Asset planning and image generation:** identify only required assets; create detailed channel-specific prompts; invoke an actual approved image-generation capability; save and inspect generated images. A prompt file is not a generated image. Do not claim image generation is integrated unless the actual provider/tool call and output are verified.
10. **Animation:** animate subjects, objects and environments, not just camera movement. Preserve identity, geometry, contact, physics and continuity.
11. **Sound and edit:** add original/licensed music, synchronised effects, ambience and permitted nonverbal vocalisations; assemble the story.
12. **Final title and metadata:** finalise authentic YouTube title, accurate description, relevant hashtags/tags and an episode-specific ready-to-post comment.
13. **Thumbnail:** create original episode-specific artwork with an accurate focal idea; do not reuse a generic template.
14. **Render:** render a real playable 9:16 episode of 45–60 seconds.
15. **Quality assurance:** conduct separate story/creative, visual, audio, rights and technical checks, including muted-viewing and note/dialogue checks.
16. **Repair/re-render:** fix failures and rerun affected checks. Never mark a skipped stage complete.
17. **Delivery/archive:** package the final video, thumbnail, title, description, hashtags, tags, pinned comment, channel identifier, story, storyboard, assets/provenance, QA report and manifest. Keep public publishing disabled until explicitly authorised.

Every stage must have a durable status such as planned, in_progress, passed, failed, blocked, or needs_repair, plus evidence and a reason. A prompt is not an asset; an asset is not an animation; a render is not a passed creative review; a successful CI run is not a finished episode.

### H. Channel-specific creative direction

The shared engine may reuse technical components, but the five channels must retain independent visual and narrative identities:

- consequence-engine: tactile cause-and-effect, legible physical interactions and consequence chains.
- feelings-have-physics: emotional states made physical through expressive environments, colour, movement and spatial transformation.
- civilizations-of-the-impossible: immersive, internally coherent societies, architecture, ecology, technology and everyday life.
- living-blueprint: precise, satisfying structural and mechanical transformations with credible component movement.
- the-unseen-connection: clues, parallel events, hidden relationships and earned visual reveals.

These are creative territories, not episode templates. A channel profile must not dictate a repeated scene sequence, camera sequence, story arc, or mandatory note.

### I. Required title and episode metadata

Every episode manifest must preserve the final YouTube title, description, hashtags, relevant tags/keywords, ready-to-post comment, target internal channel ID, and public YouTube channel ID only when actually known. Keep title candidate/review rationale where useful. Do not invent a public channel ID.

### J. Acceptance criteria

An episode cannot be called finished unless its story and execution are meaningfully distinct from the complete available episode history; its narrative structure is original and not forced into a reusable template; its duration is 45–60 seconds inclusive; it contains zero or one note; any note is one-way and has no written reply; no spoken words, dialogue or narration occur; any character vocalisations are nonverbal; the story remains understandable when muted; required generated assets and animation outputs actually exist and have been inspected; animation contains meaningful subject/object/environment motion, not camera movement alone; music and sound effects are appropriate and synchronised; title, description, hashtags and thumbnail accurately represent the actual episode; rights/provenance are recorded; technical and creative QA both pass; and delivery files and a truthful production manifest exist.

### K. Precedence and implementation honesty

This update supersedes any older instruction, schema, fixture, or validator that imposes a fixed shot count, fixed beat order, mandatory note, multiple notes, written reply, spoken dialogue, or narration. Correct the implementation rather than relying on prose alone. The 45–60-second duration rule, five independent channel identities, $0 budget constraint, cloud-first constraint, rights policy, and disabled public publishing remain in force.

Do not state that the full production workflow is operational until each required capability is implemented and verified. In particular, the repository currently has topic libraries and selection/scoring infrastructure, but no verified generative-model integration for unattended topic creation; and the video-generation provider gate remains fail-closed. Keep these limitations explicit.

