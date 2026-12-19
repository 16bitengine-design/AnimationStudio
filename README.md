# AnimationStudio

A cloud-first, $0-budget foundation for five independent short-form animation channels.

## Start here

- [Production skill and acceptance criteria](SKILL.md)
- [Studio/channel configuration](studio/channels.json)
- [Topic-library schema](schemas/topic.schema.json)
- [Episode-manifest schema](schemas/episode.schema.json)
- [Topic-library validator](scripts/validate_topics.py)
- [Topic reserve report](scripts/reserve_report.py)
- [Research source configuration](research/sources.json)

## Current implementation status

### Implemented

- Five independent channel configurations and topic libraries.
- 25 initial topic concepts: five per channel.
- Weighted topic scoring and production-readiness checks.
- Cross-channel duplicate-review fields and validation.
- Topic reserve reporting in the GitHub Actions validation workflow.
- Public RSS research-lead collection using Python's standard library.
- Automated tests for topic scoring, metadata overlap, reserve reporting, and schema JSON parsing.
- One GitHub Actions workflow for push/PR validation and scheduled/manual research collection.

### Verified

- The initial 25-topic seed commit passed topic validation and automated tests.
- The subsequent workflow change adding reserve reporting also passed validation and tests.
- Each channel currently has 5 production-ready topic records against a reserve target of 10 (subject to the recorded review limitation below).

The duplicate checks recorded for the seed batch were assistant-led conceptual comparisons across the five channel libraries. They are not a machine-verified semantic similarity guarantee.

### Not yet implemented or verified

- Unattended AI topic generation and replenishment. GitHub Actions does not itself provide a generative model, and no genuinely free, permitted model endpoint has been verified for this project.
- Story/script development, storyboard generation, asset creation, animation, sound design, video editing, and rendering.
- A verified free cloud video-rendering service and its quota for this intended automated workload.
- Episode-specific thumbnail generation, final video metadata packaging, complete creative QA, and delivery bundles.
- Five finished demonstration episodes.

No public publishing is configured or enabled.

## Operating constraints

- No paid APIs, subscriptions, auto-billing trials, or unapproved credit usage.
- Cloud-first; do not require the project's 4 GB RAM laptop to render videos locally.
- Verify provider free-tier limits, storage, egress, and automated-use terms before relying on a hosted service.
- Keep channel concepts and creative histories independent.
- Publishing remains disabled until explicitly authorised.

## Validate locally

Run with Python 3.10+:

```bash
python scripts/validate_topics.py
python -m unittest discover -s tests -v
python scripts/reserve_report.py
```

The validation and reporting scripts use Python's standard library. The reserve report is informational by default; use `--strict` only when a reserve shortfall should fail the command.
