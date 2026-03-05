# Runbook: IaC / Configuration Drift Guardrails

## Goal

Make infrastructure and ML environment changes **reviewable and repeatable**, and detect drift before it becomes an incident.

## Signals that drift is happening

- Training and serving environments diverge (Python/library versions, feature schema versions).
- Desired state differs from observed state (missing tags, changed resource parameters).
- “Hotfix” changes exist outside normal review paths.

## Immediate actions (during an incident)

1. Identify the *source of truth* for the environment (desired config).
2. Compare **desired vs observed** (export state; diff against baseline).
3. Freeze non-critical changes until parity is restored.
4. Roll back to last known good revision if safe and documented.

## Preventive guardrails

- Require a baseline manifest for each environment (dev/stage/prod).
- Validate owner/tags/cost allocation on every change.
- Enforce training/serving parity checks as a CI gate.

## Evidence to capture

- The diff (what changed, who approved, when)
- The rollback decision and outcome
- Follow-up issue to close the gap permanently

