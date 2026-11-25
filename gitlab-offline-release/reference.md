# Implementation notes

## Database and artifact layouts

| Requested topology | Release Compose files | Manual pack jobs |
| --- | --- | --- |
| PostgreSQL with bundled and external modes | PostgreSQL base for external mode and a bundled DB overlay | `pack:postgres` |
| MySQL with bundled and external modes | MySQL base for external mode and a bundled DB overlay | `pack:mysql` |
| PostgreSQL and MySQL | A base and, where supported, a DB overlay per provider | Both jobs, independently runnable |
| External-only database | Base per supported provider with its provider configuration and no DB image | One job per supported provider, or a single job if the archive is identical |

For bundled and external modes, use the same API and migrator image pair. In an archive that supports both modes, carry the selected provider's bundled DB image so the operator can choose the mode at deployment. Keep separate external migrator and runtime connection strings and document any one-time database owner setup. Preserve the existing application's database setting names and provider options.

## Artifact and promotion checks

- A candidate record should bind the commit and successful pipeline to each image's registry reference, manifest digest, platform, and config digest or local image ID. Registry digests establish promotion identity. If Compose uses saved tags for offline usability, verify the loaded tags resolve to the expected IDs before starting containers. Track the case where an image exists but its candidate evidence expired.
- Publish the immutable release material independently of the short-lived pack artifacts. A pack job should still work after intermediate CI artifacts expire. Serialize publication or use an equivalent race guard. On a retry, accept only identical content at an existing version.
- Pin the chosen platform on pull and save where supported. Check the Docker API version for platform-filtered save, or verify that the archive contains only the chosen platform by another supported method.
- For an outer tar, use a small archive reader or equivalent safe extraction to reject paths outside the staging directory, duplicate entries, unexpected files, and links. Verify checksums over all payload files including the inner Docker image archive. A checksum file validates transfer integrity. Distribute the operator scripts and archive over trusted channels.

## Compose and deployment checks

- Preserve existing named volume keys and mount targets when adopting a site. Check the actual Compose project and provider against the selected archive. Stop for an incompatible database major upgrade and document it as separate work. Keep database init SQL readable by the container's DB user. Init scripts for a fresh volume do not prepare an already populated volume.
- Set the migrator restart policy to `"no"` and use `service_completed_successfully`. During upgrades, make the old API stop before migration and make the migrator run for the new attempt. Use a bounded wait for both migration and API readiness. A liveness endpoint alone may simply prove the process is alive.
- Probe dependencies from the application's network and trust context. For example, compare OIDC discovery's issuer exactly and check JWKS reachability for Keycloak. For Redis, use the real connection configuration to authenticate and ping. Report the version only if the deployment contract calls for it and document any extra ACL permission.
- Apply every migration on a clean instance of each supported engine. Schema differences such as provider-normalized constraint names can pass compilation and fail against a real server. Retrying a failed deployment must account for partially applied schema changes. Keep backup and rollback instructions tied to the real application.
- Verify the GitLab version and permissions for job-token access, protected or immutable registry tags, Generic Package conflicts, cleanup rules, artifact limits, and retention. The latest-artifact setting can keep an artifact past a job's expiration value. Put instance-specific actions in the runbook.

## Example requests

- `$gitlab-offline-release Add a PostgreSQL offline release workflow to this .NET API and keep its current GitLab verification jobs.` Use the repository's API and migrator Dockerfiles, preserve their restore cache, and scope the smoke job and pack job to PostgreSQL.
- `$gitlab-offline-release Adapt this backend for bundled and external PostgreSQL and MySQL. Keep release images exact and pack each provider on demand.` Add separate smoke and pack jobs per provider with one shared API and migrator candidate. Render and validate all four mode combinations.
