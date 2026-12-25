# AnimationStudio cloud worker contract

## Responsibility split

The Windows computer is the control centre only. It stores the lightweight Python client and project configuration, submits jobs, checks status, and downloads completed ZIP files. It must not render, run Blender, generate images, animate, mix audio, or encode episodes locally.

Cloud workers perform all expensive work: AI asset generation, Blender scene construction, animation, rendering, audio production, video assembly, QA, and ZIP packaging.

GitHub stores source code and specifications only. GitHub Actions are not the production scheduler or rendering engine.

## API contract

All endpoints use HTTPS and JSON. If authentication is enabled, accept a bearer token from the ANIMATIONSTUDIO_API_TOKEN environment variable. Never place credentials in the repository or logs.

### GET /v1/health

Returns a JSON object containing status=ok, worker_ready=true, and worker_version. Worker readiness is true only when the worker can accept work and all required runtime dependencies are available.

### POST /v1/jobs

Request fields:
- task: environment-build, character-build, or episode-production
- channel: one of the five internal channel IDs, or all
- parameters: JSON object
- budget_usd: 0
- allow_paid_usage: false
- request_source: local-windows-controller

Returns a durable job_id and initial state. A worker must reject a job if it cannot honour the zero-dollar budget and no-paid-usage flag.

### GET /v1/jobs/{job_id}

Returns durable state, progress, stage, timestamps, error summary and (when complete) artifact availability. States: queued, running, blocked, failed, completed.

### GET /v1/jobs/{job_id}/artifact

Returns a short-lived HTTPS download_url only after the artifact has passed ZIP integrity checks and the delivery manifest is complete. The archive must contain a manifest, QA report, source/provenance records and the requested deliverables.

## Safety and cost rules

- Default execution is disabled in the local example configuration.
- Paid usage is always false. The worker must enforce this server-side, not trust the client flag alone.
- Never start a GPU instance, paid API call, trial that can convert to paid, or billable storage operation unless the service's free allowance is verified and the operation is guaranteed to remain within it.
- Reject work before allocating compute if the free quota is exhausted or cannot be checked.
- Enforce per-job timeouts, storage limits, artifact size limits, retry limits and concurrency limits.
- Do not silently switch providers or fall back to local rendering.
- Keep job state and artifacts in durable cloud storage; do not rely on an in-memory queue for unattended jobs.
- A job is not completed until requested assets have been generated, reopened/validated in their native tools, exports checked, and the ZIP integrity validated.
- Never mark prompts, plans or reference images as completed 3D assets or finished video.

## Deployment gate

A provider adapter is not production-ready until all of the following have been demonstrated:

1. A local command can authenticate and submit a job.
2. A cloud worker starts without a local machine-side rendering dependency.
3. Blender runs headlessly on the worker and returns a real rendered test scene.
4. The artifact is stored durably and can be downloaded after the worker exits.
5. ZIP integrity and output checks pass.
6. A forced worker failure is reported and can be resumed safely.
7. Cost controls reject work when free quota is unavailable.
8. No GitHub Actions workflow is required to run production.

Until then, the cloud adapter is planned or experimental, not operational.
