# Runbook: CI/CD Guardrails for ML Releases

## Goal

Reduce delivery friction while **lowering release risk** for models and pipelines.

## Required gates (minimum viable)

- Unit tests + smoke tests for pipeline code
- Model validation (data checks + quality thresholds)
- Artifact traceability (build metadata, versioning)
- Deployment strategy: canary + rollback plan

## What to do when releases are flaky

1. Identify the failing stage and classify it (infra vs test vs data vs model).
2. Stabilize by reducing blast radius (canary, progressive delivery).
3. Add deterministic test fixtures and contract checks.
4. Add a “release policy” file and make it a required CI check.

## Evidence to capture

- Failure rate by stage
- Time spent waiting (queue time)
- Rollback frequency and root causes

