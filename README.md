# oncall-drill

[![CI](https://github.com/easypeasyops/oncall-drill/actions/workflows/ci.yml/badge.svg)](https://github.com/easypeasyops/oncall-drill/actions/workflows/ci.yml)

The target of the platform's on-call drill. The platform's `scripts/oncall-drill.py` breaks
this app's staging on purpose, through a PR, and checks that the on-call agent notices and
responds. The drill and its faults are described in the platform's
[RUNBOOK, The drill](https://github.com/easypeasyops/platform/blob/main/docs/RUNBOOK.md#the-drill-pt-232).

This is a permanent app. Keep it, and don't remove it the way you would a throwaway app.

| | |
| --- | --- |
| Environment | staging only: namespace `oncall-drill-staging`, `http://staging.oncall-drill.localhost:8080`. `deploy/envs/prod.yaml` exists, but the platform deploys no prod (`apps/oncall-drill/envs/` in the platform repo holds only `staging.yaml`) |
| Alerts | #oncall-drill-alerts-staging |
| Deploys | Argo CD deploys staging from this repo's `main`: a merged change to `apps/oncall-drill/deploy/envs/staging.yaml` is a deploy |
| Image | `ghcr.io/easypeasyops/oncall-drill/oncall-drill`, released from `oncall-drill/vX.Y.Z` tags |

## The drill's releases

| Release | `/` | Used for |
| --- | --- | --- |
| v0.1.0 | `{"hello":"world"}` | the good release staging normally runs |
| v0.2.0 | 500 unless `GREETING` is set, and staging doesn't set it | the drill's bad release: its canary fails analysis and Argo CD reports the Application Degraded |
| 0.2.1 (`main`, not released) | `{"hello":"world"}` again | keeps the fault out of every later release |

Never delete or move these tags: the drill deploys v0.2.0 by the digest in its
release notes.

**Before you change staging's release or values, check that no drill is running.** A drill skips while
an open PR changes `apps/oncall-drill/deploy/envs/staging.yaml`. A drill that is running
puts staging back with a PR of its own when it ends, so don't revert its PRs by hand. Its
state is in `~/.local/state/easypeasyops-oncall/` (`drill.lock` while one runs,
`drill.log` for the verdicts).

## What's here

The app was started from
[app-template](https://github.com/easypeasyops/app-template)'s Python template.
app-template's README explains the app contract each piece fills in.

| Path | What |
| --- | --- |
| `apps/oncall-drill/app/` | The service (Starlette, uvicorn): `/`, the probes `/healthz` and `/readyz` on port 8000, request metrics on 9100, JSON logs carrying the request's ID, and OpenTelemetry traces when `OTEL_EXPORTER_OTLP_ENDPOINT` is set |
| `apps/oncall-drill/Dockerfile`, `scripts/smoke.sh` | The image, and the black-box test that proves it (UID 10001, read-only root, clean SIGTERM) |
| `apps/oncall-drill/deploy/service/values.yaml`, `deploy/envs/<env>.yaml` | Its values for the platform's service chart, and each environment's release (`image.digest`) |
| `apps/oncall-drill/deploy/prometheus/slos.yaml` | The SLO spec; `deploy/service/slo-rules.values.yaml` is generated from it (the command is at the top of the file) |
| `.github/workflows/ci.yml` | The platform's reusable checks (ruff, mypy, pytest; image build, scan and smoke test; deploy values rendered and schema-checked). `ci` is the one required check |
| `.github/workflows/release.yml` | An `oncall-drill/vX.Y.Z` tag builds, scans, pushes and attests the image |
| `platform.lock` | The platform commit CI runs against, the same SHA as `ci.yml`'s workflow pins; Renovate moves both |

## Develop

From `apps/oncall-drill`, with [uv](https://docs.astral.sh/uv/):

```bash
uv run pytest                 # tests, with coverage
uv run ruff check . && uv run mypy app tests
docker build -t oncall-drill:dev . && scripts/smoke.sh
```

## Release and deploy

1. Bump `version` in `apps/oncall-drill/pyproject.toml` (and `uv lock`) in a PR, and merge it.
2. Tag the merge commit `oncall-drill/vX.Y.Z` and push the tag. The release's notes hold the
   image's digest.
3. Set that digest as `image.digest` in `apps/oncall-drill/deploy/envs/staging.yaml`, in a
   PR. Argo CD deploys it when the PR merges.

## SLO burn-rate alerts

The SLO alerts' runbook link points here. An alert names the SLO (`slo` label) and the
namespace, and fires when the error budget is being spent faster than the objective allows.
During a drill, that is usually the drill's bad release: check
`~/.local/state/easypeasyops-oncall/drill.lock` and the open PRs before acting. Otherwise,
start from the platform's SLO dashboard in Grafana (traffic, errors and latency by route),
then the app's logs.
