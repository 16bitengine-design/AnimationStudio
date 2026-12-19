# AnimationStudio

A cloud-first, $0-budget production system for five independent short-form animation concepts.

## Start here

- [Production skill and acceptance criteria](SKILL.md)
- [Studio/channel configuration](studio/channels.json)
- [Topic-library schema](schemas/topic.schema.json)
- [Topic-library validator](scripts/validate_topics.py)

## Current state

This repository currently contains the initial specification and five empty, independent topic-library files. The production renderer, asset generation, automated topic research, cloud rendering, thumbnails, metadata generation, quality gates, and demonstration episodes are **not yet implemented**. No public publishing is configured or enabled.

## Operating constraints

- No paid APIs, subscriptions, trials that convert to paid plans, or unapproved credit usage.
- Cloud-first; do not require this project's 4 GB RAM laptop to render videos locally.
- Verify free-tier limits before relying on any hosted service.
- Keep channel concepts and creative histories independent.
- Publishing remains disabled until explicitly authorised.

## Validate topic libraries

Run with Python 3.10+:

```bash
python scripts/validate_topics.py
```

The validator uses only Python's standard library. It checks JSON structure, channel identity, duplicate IDs, required fields, and cross-channel premise collisions. Empty seeded libraries are valid at this foundation stage.
