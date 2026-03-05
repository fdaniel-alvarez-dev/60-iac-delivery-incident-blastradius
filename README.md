# 60-iac-delivery-incident-blastradius

Portfolio repo: production-grade, **deterministic** demo that shows how to reduce:

1) **Infrastructure drift** (config and environment parity across ML training/serving and platform resources)
2) **Delivery friction** (CI/CD guardrails for ML: tests, model validation gates, safe releases)
3) **Reliability under on-call pressure** (monitoring coverage, incident readiness, and blast-radius awareness)

This repo is intentionally **company-free** (no names) and uses **Python standard library only** for the runnable demo.

## What breaks in real orgs (and why it hurts)

- **ML systems drift silently**: training env ≠ serving env, feature schemas diverge, “it works on my notebook” becomes production outages.
- **Releases are risky and slow**: no model validation gates, missing canary/rollback, brittle pipelines, unclear ownership.
- **Incidents expand**: weak observability and unclear dependencies turn a small failure into a broad outage (high MTTR, repeated pages).

## Architecture (inputs → checks → outputs → runbooks)

- **Inputs**: `examples/` (baseline configs + what-if scenarios)
- **Checks**: deterministic validators + risk scoring
- **Outputs**: `artifacts/report.md` + `artifacts/validation.json`
- **Runbooks**: `docs/runbooks/` (playbooks tied to the 3 pain points)

## Quick start

```bash
make setup
make demo
```

Open the generated report:

```bash
sed -n '1,160p' artifacts/report.md
```

## Demo (what you’ll see)

`make demo` runs:

- `portfolio_proof validate` on the **baseline** configs (must pass)
- `portfolio_proof report` which also evaluates **what-if** drift/release/incident scenarios

The report maps each finding to one of the three pain points and links to a concrete runbook.

## Security notes (no secrets)

- No secrets are committed; the repo ignores `.env*`, keys, credentials, Terraform state, and `artifacts/`.
- The CLI never prints sensitive env vars (it redacts known secret-like keys).
- Optional live integrations (Airflow/Kubeflow/MLflow via HTTP) are supported but **disabled by default**.

## Out of scope (by design)

- No cloud resources are created.
- No vendor SDKs are used; integrations use generic HTTP patterns or local mocks.

