# Local control, cloud production

## Goal

AnimationStudio is launched and managed from the user's Windows computer, while all AI generation and heavy production execute on cloud workers. The computer is a lightweight control centre and ZIP download destination only.

## Components

### Local Windows control client

- Python 3.10+ standard library only.
- No Blender, GPU, FFmpeg, image editor, or model weights required locally.
- Stores configuration under %USERPROFILE%\\.animationstudio\\config.json.
- Reads the API token from the ANIMATIONSTUDIO_API_TOKEN environment variable.
- Submits jobs, monitors progress and downloads verified ZIP packages.
- Never stores provider credentials in Git.

### Cloud worker

The worker runs the production stack remotely: AI providers (only after rights and zero-cost verification), Blender headless, Python production scripts, FFmpeg, QA tools and ZIP packaging. Persistent job state and artifacts must survive worker shutdown.

The worker provider is deliberately not hard-coded yet. The repository's $0 rule means selecting a GPU host before verifying free compute, storage, egress, automated-use terms and billing safeguards would be unsafe. The API contract is provider-neutral so a verified adapter can be added without changing the Windows client.

## One-command user experience

After initial installation and cloud endpoint setup, a complete job is started from PowerShell with one command:

    python local\\animationstudio.py run --task environment-build --channel all

The client submits the job, monitors its durable cloud status, and downloads the finished ZIP automatically. The computer does not render. The user can close the client after submission only if they use the separate submit command; the cloud job itself must continue independently.

Other commands:

    python local\\animationstudio.py doctor
    python local\\animationstudio.py submit --task environment-build --channel all
    python local\\animationstudio.py status JOB_ID
    python local\\animationstudio.py download JOB_ID

The run command is intentionally disabled in the example configuration until a provider has passed the deployment gate and the user has a valid endpoint. It does not trigger local rendering. Monitoring timeout does not cancel a cloud job.

## Initial setup

1. Install Python 3.10 or newer on Windows.
2. Download/clone the repository.
3. Create %USERPROFILE%\\.animationstudio\\config.json from local/config.example.json.
4. Set the verified cloud worker HTTPS endpoint.
5. Set ANIMATIONSTUDIO_API_TOKEN in the user's environment if the worker requires authentication.
6. Run python local\\animationstudio.py doctor.

No secrets are committed. No production work runs through GitHub Actions.

## Current honest status

- Local client: implemented as a standard-library Python CLI, including one-command submit/monitor/download.
- Configuration example: implemented; execution disabled by default.
- Cloud API contract: specified.
- Concrete cloud provider adapter: not selected or deployed.
- Remote Blender worker: not deployed or tested.
- AI image/video/audio provider: not approved or connected.
- End-to-end remote job and ZIP download: not yet verified.

The next implementation milestone is to compare cloud providers against the $0 rule and run a remote Blender smoke test. Do not call the architecture production-ready until that test and the full deployment gate pass.
