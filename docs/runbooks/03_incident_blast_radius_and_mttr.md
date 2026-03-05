# Runbook: Incident Response, Blast Radius, and MTTR Reduction

## Goal

Make failures boring:

- Detect quickly
- Limit blast radius
- Restore service fast
- Prevent recurrence

## During the page

1. Triage: identify impacted services and severity.
2. Contain: shed load / disable non-critical dependencies / isolate regions.
3. Communicate: single incident channel, owner, and ETA cadence.
4. Recover: rollback, switch to fallback, or scale up/down.

## Blast radius checklist

- What upstream dependencies can be bypassed?
- What downstream services must be protected first?
- Are alerts firing for the right symptoms (not just “CPU high”)?

## After the incident

- Write a short postmortem with: timeline, contributing factors, “why didn’t monitoring catch it?”
- Add/adjust alerts and SLOs
- Add a regression check in CI (contract test, parity check, dependency check)

