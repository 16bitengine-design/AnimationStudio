# Architecture override: local control and cloud production

This document supersedes older repository instructions that place production orchestration or rendering in GitHub Actions.

## Required architecture

- The user starts and manages AnimationStudio from their Windows computer.
- The local computer runs only the lightweight Python control client, configuration, status checks and ZIP downloads.
- All AI generation, 3D modelling, Blender execution, animation, GPU rendering, audio generation, editing, QA and packaging run on cloud workers.
- GitHub is the source-code repository only. GitHub Actions may validate source code, but must not schedule, orchestrate or execute production.
- The local computer must never be used as a fallback renderer.

## Budget and provider selection

The project remains $0-only. Do not select a cloud GPU provider based on marketing claims or an advertised credit alone. Verify free compute, storage, egress, persistence, API access, automated-use terms and billing controls. The worker must reject a job before resource allocation if it cannot prove that the job fits within the remaining free allowance.

No provider is currently approved by this document. The API contract is in cloud/worker-contract.md. The local client is in local/animationstudio.py. Its example configuration disables execution and paid usage.

## Launch and delivery

The local control client supports health checks, job submission, status checks and verified ZIP downloads. A provider adapter and remote Blender smoke test must pass before execution is enabled.

No public publishing is enabled. Completed production packages are downloaded for manual review and upload.
