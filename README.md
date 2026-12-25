# AnimationStudio

A cloud-production animation studio for five independent short-form animation channels. The user's Windows computer is the lightweight control centre; all AI generation, 3D work, animation, rendering, audio, editing, QA and packaging execute on cloud workers. The computer downloads finished ZIP deliverables only.

GitHub stores source code, specifications and validation tests. GitHub Actions are not the production scheduler or rendering engine.

## Start here

- [Production skill and acceptance criteria](SKILL.md)
- [Local-control/cloud-production architecture](docs/local-control-cloud-production.md)
- [Authoritative architecture override](production/local-control-cloud-override.md)
- [Cloud worker API contract](cloud/worker-contract.md)
- [Windows one-command launcher](animationstudio.cmd)
- [Lightweight Windows controller](local/animationstudio.py)
- [End-to-end production workflow](production/end-to-end-production-workflow.md)
- [Storytelling and one-way note policy](production/storytelling-and-note-policy.json)
- [YouTube title and metadata standard](production/youtube-metadata-standard.json)
- [Studio/channel configuration](studio/channels.json)
- [Topic-library schema](schemas/topic.schema.json)
- [Story schema](schemas/story.schema.json)
- [Episode-manifest schema](schemas/episode.schema.json)

## Character and environment library

- [Five-channel character and environment asset library](characters/README.md)
- [Global expansion-generation standards](characters/EXPANSION-LIBRARY.md)

The expansion library defines optional background inhabitants, surprise visitors, recurring supporting characters, and reusable environments for every channel. These are briefs and generation instructions; they are not represented as completed 3D assets.

## Five independent channels

1. Consequence Engine
2. Feelings Have Physics
3. Civilizations of the Impossible
4. Living Blueprint
5. The Unseen Connection

Each channel has its own creative identity, topic library, character and environment assets, and production history. Shared technical systems must not recycle creative output or impose a shared visual style.

## Local control and cloud production

The local Windows client uses Python 3.10+ and the standard library only. It does not require Blender, FFmpeg, a GPU, image editors or model weights on the user's computer.

After initial configuration and after a cloud provider passes the free-tier and deployment checks, launch a complete job from the repository folder with:

    animationstudio.cmd run --task environment-build --channel all

The launcher invokes the lightweight local controller. It does not render locally. The controller submits the job, monitors the cloud worker and downloads the finished ZIP. Other commands:

    animationstudio.cmd doctor
    animationstudio.cmd submit --task environment-build --channel all
    animationstudio.cmd status JOB_ID
    animationstudio.cmd download JOB_ID

The example configuration deliberately disables job submission and paid usage. A concrete cloud provider, worker deployment, remote Blender smoke test, persistent job store and end-to-end artifact download have not yet been verified. Do not enable execution until these gates pass.

See [the architecture and current status](docs/local-control-cloud-production.md) and [the worker API contract](cloud/worker-contract.md).

## Creative and production rules

- Every finished episode is 45–60 seconds inclusive, with 50–55 seconds preferred when natural.
- Videos are wordless: no spoken dialogue, voice-over, or intelligible speech. Natural nonverbal vocalisations, music and sound effects are allowed.
- Notes are optional: each video may contain zero or one note only. If used, the note is one-way; no written reply is allowed.
- Stories must remain understandable when muted.
- Episodes must be original, cinematic and channel-specific, not template-like or repetitive.
- Public publishing remains disabled; finished packages are downloaded for manual review and upload.

## Existing implementation

- Five independent channel configurations and topic libraries.
- 25 initial topic concepts: five per channel.
- Weighted topic scoring, production-readiness checks, topic selection and reserve reporting.
- Cross-channel originality-review fields and story-history comparison/review scaffolds.
- Wordless visual-story and episode manifest schemas.
- Story, metadata, artwork, scene-layer, prompt, originality and technical validation infrastructure.
- Remotion rendering foundation and synthetic motion/ambient-continuity regression tests.
- Local Windows cloud-control CLI, one-command job monitor/downloader, Windows launcher, safe example configuration, API contract and architecture documentation.
- Controller safety tests.

## Verified limitations

- The local client and Windows launcher are implemented, but have not yet been run on the user's Windows computer.
- The cloud worker API contract is specified, but no concrete cloud provider adapter has been selected or deployed.
- No remote Blender worker or persistent cloud artifact store has passed an end-to-end test.
- AI image, image-to-video and audio generation providers are not yet approved and connected.
- Complete end-to-end production and five finished demonstration episodes are not verified.
- A prompt, artwork brief or reference image is not a completed 3D asset or animated video.
- Cloud GPU rendering cannot be promised at $0 until a provider's actual quotas, storage, egress and billing safeguards are verified.

## Budget and safety

- $0 only: no paid APIs, subscriptions, auto-billing trials or unapproved credit usage.
- The worker must reject a job before allocating resources if free capacity cannot be verified.
- Never fall back to local rendering.
- Keep credentials outside the repository.
- Keep channel concepts and creative histories independent.
- Do not claim a capability is complete without real output and evidence.

## Validate source code

Run with Python 3.10+:

    python -m py_compile local/animationstudio.py
    python -m unittest discover -s tests -v
    python scripts/validate_skill_sync.py
    python scripts/validate_topics.py
    python scripts/validate_story.py episodes/living-blueprint/the-umbrella-house-rescue-01/story.json
    python scripts/reserve_report.py
