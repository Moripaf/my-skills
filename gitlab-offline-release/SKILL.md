---
name: gitlab-offline-release
description: Builds or adapts GitLab CI/CD, Docker Compose, and offline release bundles for a repository with a containerized API and a separate one-shot database migrator. Use when asked to ship an air-gapped Docker deployment, preserve tested images through tag promotion, or support bundled and external databases with one or more providers.
---

# GitLab offline release

Implement a release flow where CI builds and validates the API and migrator, a Git tag promotes those exact images, and an operator can generate and deploy an offline archive. Adapt the implementation to the repository.

## Discover the deployment contract

- Inspect existing GitLab jobs, branch and tag rules, runner assumptions, Dockerfiles and restore layers, build contexts and submodules, Compose presets, migration entrypoints, database initialization, runtime configuration, health routes, and operator documentation. Reuse those interfaces and preserve existing pipeline gates and their trusted-reference rules.
- Determine the supported database providers and versions from the code and tests. Choose bundled, external, or both modes per provider. Add a second provider only when requested or already supported within scope. Treat PostgreSQL and MySQL provider options, connection strings, init SQL, backups, and restore procedures separately.
- Resolve material unknowns such as build branch, QA approval, runner, existing volume adoption, and dependency checks. Start from the repository's conventions. When choices remain open, document these defaults: the existing integration branch, tag creation after QA, a protected Linux amd64 Docker-capable runner, manual customer deployment, and no automatic development deployment unless requested.
- Use GitLab's official documentation to verify version- or tier-dependent features. Distinguish repository changes from GitLab and runner settings that an administrator needs to apply.

## Build, promote, and publish

1. Keep existing verification jobs intact. Build one API image and one migrator image per candidate for the agreed platform, normally `linux/amd64`. Build once and smoke-test that same image pair for every supported provider. Record the commit, pipeline ID, manifest digests, and local image IDs. Include the exact bundled DB image digest for each provider that ships one.
2. On an eligible protected Git tag, resolve the exact tagged commit to a successful candidate on the agreed branch. Make the candidate selection deterministic and expose that choice to QA. Promote by digest without rebuilding. Reject missing or expired evidence and conflicting release content. Make retries safe and preserve the original Git tag when a registry-safe version ID is needed.
3. Publish an image-free, versioned Generic Package with release Compose files, environment examples, provider initialization SQL where needed, `pack.sh`, `deploy.sh`, any backup helper, and a short runbook. Apply registry cleanup only to development tags. Use release tag immutability where supported, with verified digest pinning and overwrite checks in all cases.
4. Add non-blocking manual pack jobs to the tag pipeline after publication. Use a single job for one provider and independent jobs for multiple provider choices. Each job downloads the published package and runs the same `pack.sh` operators can run locally. Give the offline artifact a short lifetime, such as one day. Verify the keep-latest artifact setting and size limit.

## Render, pack, and deploy

- Generate release Compose from the existing presets. The API waits for the one-shot migrator to complete successfully. Export only the selected provider's DB overlay and DB image when bundled mode is offered. Keep provider-specific initialization assets in the package and put customer configuration in a separate env file. Use pinned release references and reject local image-ID mismatches. Require offline deployment with Compose build and pull disabled.
- Make `pack.sh` verify the lightweight bundle, pull by digest for the target platform, and save the selected images together. Emit one transfer archive with the deployable release files, the image tar, and `SHA256SUMS`.
- Make `deploy.sh` validate archive paths and full checksum coverage before Docker operations. Load and verify images and preflight the site's real dependencies using the application's network and configuration. Preserve Compose project identity, service names, and named volumes during supported adoption. Keep files that containers bind-mount in a stable directory.
- Quiesce existing writers before backup and migration. For bundled mode, verify that the migration target matches the database being backed up and require a successful provider-native backup. For external mode, require explicit confirmation of a recoverable backup. Recreate the migration job, check its exit code, and start the API only after success. Check container health and application readiness. Leave the backup and actionable diagnostics on failure.
- Document the previous-release recovery procedure. Account for application-specific requirements after a logical restore, such as stored PostgreSQL object identities. Keep production credentials outside repository files, images, and artifacts.

## Verify and hand off

- Lint CI and render every requested provider and mode. Test a missing or conflicting promotion and an identical retry.
- Build and smoke-test the exact candidate images. Pack and deploy against disposable services with registry access unavailable. Verify a fresh database, repeat migration, existing-volume adoption when supported, and one backup restore per supported provider. Exercise checksum failure, dependency failure, missing external backup confirmation, backup failure, and migration failure.
- Deliver an operator guide with the tag pipeline, manual job names, artifact download, env setup, deploy commands, and rollback. State which checks ran locally and which require the real GitLab instance or runner. Apply external settings or operate customer services only when authorized.

Use [implementation notes](reference.md) for provider layout, archive details, and validation traps.
