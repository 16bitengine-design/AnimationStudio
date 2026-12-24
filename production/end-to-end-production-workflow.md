# AnimationStudio end-to-end production workflow

## Purpose

This document defines the complete path from production trigger to a verified, packaged YouTube episode. It is an operational workflow, not a mandatory story template. The story determines its own structure, beat count, shot count, pacing, camera language, note usage and ending.

## 1. Trigger and context loading

A production cycle may begin from a user-invoked model-enabled skill or a verified automation trigger. Load the five channel profiles, topic libraries, topic reservations, rejected candidates, episode archive, current queue, creative policies, rights constraints and production state. Check for an existing in-progress run before creating a new one. Use idempotent reservations and concurrency controls to prevent duplicate work.

A model-enabled skill can ideate using its available model. GitHub Actions is an orchestrator, not a generative model. Do not claim scheduled AI ideation is automated without a separately verified, permitted, $0 model integration.

## 2. Topic ideation

Generate multiple original candidates independently for each channel. Do not merely paraphrase trending videos, competitors, research headlines or existing library entries. Draw from varied subject areas and story forms. Factual concepts require reputable sources and a clear separation between documented fact and fiction.

Each candidate should record stable candidate and channel IDs; premise and central curiosity; channel fit; visual storytelling opportunity; intended audience experience; originality rationale; factual/research status and sources; feasibility under the $0 and rights constraints; individual quality scores and scoring rationales.

Reject derivative, incoherent, misleading, visually weak, unfeasible or repetitive candidates. Preserve rejection reasons. Do not force a weak topic to fill a reserve.

## 3. Topic evaluation, originality and selection

Evaluate originality, clarity, visual potential, emotional/intellectual impact, channel fit, feasibility, pacing potential and payoff. Compare every candidate with the complete available history across all five channels. A cosmetic change to a premise, character, location, palette or prop is not a substantive difference.

Choose the strongest eligible candidate using both scores and editorial reasoning. Reserve it atomically and record the selection rationale. Never select a topic already reserved or used unless a deliberate sequel is justified and documented.

## 4. Story development

Turn the selected topic into an original story, not a narrated explanation. Establish actual events, motivations, physical logic, character/subject responses, discoveries and outcome. Choose a narrative form that serves the premise. Do not force a standard hook, three-act layout, beat count, escalation ladder, twist, emotional arc or ending.

A visual script is required; a spoken-word script is not. Describe what viewers see and hear. No spoken words, dialogue or narration are allowed. Nonverbal vocalisations such as gasps, sighs, laughter, sobbing, screams, groans and expressive breathing may be used when they fit the moment.

The full episode must be 45–60 seconds inclusive. Aim for 50–55 seconds when natural. Shot count and shot length are determined by the story. Every shot must contribute to action, emotion, character, world, suspense, discovery or payoff.

## 5. Optional note decision

The story may contain zero or one in-world written note. Zero is valid and often preferable. Never force a note into a story. Never use more than one.

A note is a one-way message issued by a sender and received/discovered by a recipient. It is not a caption or an explanation for viewers. The recipient never replies with another note, letter, document or written message. Their response is shown through facial expressions, eye movements, posture, gestures and physical actions. The note must not become a written conversation. If the story does not need a note, record zero notes.

## 6. YouTube title development

After the premise is clear, create working title candidates. After story and visual planning are locked, finalise the title against the actual episode. It must be specific, natural, accurate, understandable and curiosity-building without misleading viewers. Do not overpromise, stuff keywords, manufacture urgency, use generic filler or reuse a title formula. Keep it within YouTube's 100-character limit. The description, thumbnail and hashtags must support the same actual episode.

## 7. Storyboard and visual direction

Convert the visual script into an episode-specific shot plan. For each shot, specify timing, visible action, subject/prop behaviour, environment, character performance where relevant, camera framing/movement/focus/speed/purpose, transition, continuity dependencies and sound cues. The timeline must cover the full 45–60 seconds without unintended gaps or overlaps.

Choose channel-specific visual direction. The five channels share production infrastructure but not a universal visual template:
- Consequence Engine: tactile cause-and-effect and legible physical interactions.
- Feelings Have Physics: emotions embodied by environments and physical transformations.
- Civilizations of the Impossible: coherent speculative societies, architecture, ecology and technology.
- Living Blueprint: precise structural and mechanical transformations.
- The Unseen Connection: clues, parallel events and earned hidden-connection reveals.

## 8. Asset planning and image generation

List only the characters, environments, props, effects and other assets required by the storyboard. Create detailed image prompts with subject, appearance, composition, environment, lighting, palette, mood, art direction, aspect ratio, resolution, background and restrictions. Keep image prompts separate from animation instructions.

The skill must invoke an actual approved image-generation capability and save the resulting images. Writing prompts or generating artwork briefs is not image generation. Inspect every output for prompt match, channel identity, composition, anatomy, object integrity, lighting, continuity, unwanted text/watermarks, rights and animation suitability. Regenerate failed assets where an approved provider is available. Maintain stable character IDs and visual references.

Do not invoke paid services, spend credits, or use a provider whose licence or terms do not permit the intended use. If no approved $0 provider is available, mark the stage blocked; do not substitute stock images, a slideshow or fabricated completion.

## 9. Animation

Animate the actual subjects, props and environments. Camera movement, zoom, parallax or transitions alone are not sufficient. Choose 2D, 2.5D, rigged, vector, procedural or selective 3D techniques according to the shot and available verified tools.

Preserve character identity, proportions, object geometry, spatial relationships, contact, inertia, gravity and continuity. Use component-by-component movement for mechanical/architectural transformations. Animate environmental processes where implied. Reject unexplained morphing, intersections, foot sliding, frozen faces, disappearing props, random movement and static pictures presented as animation.

## 10. Sound and edit

Add appropriate music, ambience, sound effects and permitted nonverbal vocalisations. Effects must correspond to visible events and be synchronised. Maintain continuous ambience across cuts where the environment requires it. No speech, intelligible words, dialogue, voice-over or spoken reading of notes.

Assemble the shots according to the story's natural rhythm. Avoid filler, unnecessary repetition and empty pauses. Run the muted-viewing test: viewers must understand the situation, key changes, major discovery/consequence and conclusion without audio.

## 11. Final metadata and thumbnail

Create the final YouTube title, episode-specific description, relevant hashtags, relevant tags/keywords where supported, one episode-specific ready-to-post comment, target internal channel ID and channel name, and public YouTube channel ID only if known and verified.

Generate an original, episode-specific 16:9 thumbnail (target 1280×720). It must accurately depict the actual episode, have a clear focal point and remain legible at small sizes. Avoid generic channel templates and misleading imagery.

## 12. Rendering and quality assurance

Render a playable vertical 9:16 episode between 45 and 60 seconds inclusive. Inspect the encoded file, not just the storyboard duration. Verify resolution, frame rate, streams, file integrity, black/blank frames, freezes, audio sync, clipping and playback.

Creative QA and technical QA are separate. Creative QA reviews story coherence, originality, authenticity, visual legibility, character performance, pacing, emotional/intellectual payoff and channel identity. Audio QA checks music, ambience, effects, sync and absence of speech. Rights QA checks licences and provenance. Note QA confirms zero or one note, one-way communication and no written reply. Mute QA confirms the story works without sound.

If a check fails, record the failure, repair the relevant stage, rerender and rerun affected checks. A successful render or CI run alone is not proof of a finished episode.

## 13. Delivery and archive

Deliver a folder containing the final video, thumbnail, title, description, hashtags, tags, ready-to-post comment, story, storyboard, asset manifest/provenance, quality report and episode manifest. Identify the target channel by its internal ID and readable name. Store the final episode in the history archive so future topic and originality checks can compare against it.

Public upload, scheduling and publishing remain disabled until separately authorised.

## 14. Stage-state and recovery rules

Record each stage as planned, in_progress, passed, failed, blocked or needs_repair. Store timestamps, evidence/artifact paths, provider/tool versions, workflow run or commit where available, and a concise reason. Resume from the last verified stage. Never mark a skipped, prompt-only, or uninspected stage complete.
