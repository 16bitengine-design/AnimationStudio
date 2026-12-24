# AnimationStudio

A cloud-first, $0-budget foundation for five independent short-form animation channels. The repository is the source of truth for the production skill, channel profiles, topic libraries, episode records, production policies, validators and automation.

## Start here

- [Production skill and acceptance criteria](SKILL.md)
- [End-to-end production workflow](production/end-to-end-production-workflow.md)
- [Storytelling and one-way note policy](production/storytelling-and-note-policy.json)
- [YouTube title and metadata standard](production/youtube-metadata-standard.json)
- [Studio/channel configuration](studio/channels.json)
- [Topic-library schema](schemas/topic.schema.json)
- [Story schema](schemas/story.schema.json)
- [Episode-manifest schema](schemas/episode.schema.json)

## Creative rules

- Five independent channel identities: Consequence Engine, Feelings Have Physics, Civilizations of the Impossible, Living Blueprint, and The Unseen Connection.
- Every episode is independently conceived. There is no fixed hook, beat order, shot count, scene sequence, emotional arc, reveal, or ending formula.
- Every finished episode is 45–60 seconds inclusive, with 50–55 seconds preferred when natural.
- Videos are wordless: no spoken dialogue, voice-over, or intelligible speech. Natural nonverbal vocalisations, music and sound effects are allowed.
- Notes are optional: each video may contain zero or one note only. If used, the note is one-way; no written reply is allowed.
- Stories must remain understandable when muted.
- A shared technical engine must not impose a shared visual style or recycle creative output across channels.

## End-to-end workflow

The intended lifecycle is: production trigger → context/history review → topic ideation → evaluation and originality comparison → topic selection → story and visual-script development → authentic YouTube title → episode-specific storyboard → asset planning and actual image generation → subject/object/environment animation → sound design and editing → final title/description/hashtags/tags/comment → original thumbnail → rendering → creative and technical QA → repair/re-render → complete delivery package and archive.

See the [full workflow specification](production/end-to-end-production-workflow.md). A model-enabled skill invocation can perform creative ideation using its available model. GitHub Actions alone does not provide a generative model; unattended scheduled AI ideation is not implemented unless a permitted $0 model integration is separately added and verified.

## Current implementation status

### Implemented in the repository

- Five independent channel configurations and topic libraries.
- 25 initial topic concepts: five per channel.
- Weighted topic scoring, production-readiness checks, topic selection and reserve reporting.
- Cross-channel originality-review fields and story-history comparison/review scaffolds.
- Wordless visual-story and episode manifest schemas, including optional zero-or-one one-way note constraints.
- Story, metadata, artwork, scene-layer, prompt, originality and technical validation infrastructure.
- Remotion rendering foundation and synthetic motion/ambient-continuity regression tests.
- Public RSS research-lead collection using Python's standard library.
- GitHub Actions validation and research-lead collection workflows.

### Verified limitations

- Topic selection selects from existing records; it does not itself generate new ideas.
- GitHub Actions does not provide a generative model. Unattended AI topic ideation/replenishment is not implemented or verified.
- The image-generation and image-to-video production path is not fully approved and operational. Prompts and artwork briefs do not prove that production artwork or video clips were generated.
- The video-generation provider gate remains fail-closed because no provider has been approved under the $0, rights, throughput and intended-use requirements.
- Complete end-to-end production, finished video rendering with approved production assets/audio, and five finished demonstration episodes are not yet verified.
- Creative originality and entertainment still require substantive review; automated similarity and technical tests cannot certify them.

No public publishing is configured or enabled.

## Operating constraints

- No paid APIs, subscriptions, auto-billing trials, or unapproved credit usage.
- Cloud-first; do not require the project's 4 GB RAM laptop to render videos locally.
- Verify provider free-tier limits, storage, egress, rights and automated-use terms before relying on hosted services.
- Keep channel concepts and creative histories independent.
- Public publishing remains disabled until explicitly authorised.
- Do not claim a capability is complete without real output and evidence.

## Validate locally

Run with Python 3.10+:

```bash
python scripts/validate_skill_sync.py
python scripts/validate_topics.py
python scripts/validate_story.py episodes/living-blueprint/the-umbrella-house-rescue-01/story.json
python -m unittest discover -s tests -v
python scripts/reserve_report.py
```
