# Architecture

This repository provides a small, deterministic “portfolio proof” that demonstrates three operational pain points common in production ML systems:

1) **Infrastructure drift** (env/config divergence)
2) **Delivery friction** (unsafe/slow CI/CD)
3) **Reliability and blast radius** (monitoring + incident readiness)

## Data flow

1. **Inputs**: TOML/JSONL in `examples/`
2. **Parsing**: standard library (`tomllib`, `json`)
3. **Checks**:
   - parity/drift checks (desired vs observed; training vs serving)
   - delivery guardrails checks (gates, canary/rollback readiness)
   - reliability checks (monitoring coverage + dependency blast radius)
4. **Outputs**: `artifacts/report.md` and `artifacts/validation.json`
5. **Runbooks**: linked from findings under `docs/runbooks/`

## Threat model notes (portfolio-appropriate)

Key assets:

- “Truth” configs (baseline desired state, model contract, release policy)
- Reports (may contain operational metadata, never secrets)

Threats and controls:

- **Secret leakage**: mitigate via `.gitignore`, redaction in output, and no logging of sensitive env vars.
- **Supply-chain drift**: mitigate via pinned environments and parity checks between training and serving.
- **Unsafe releases**: mitigate via CI/CD policy validation and explicit rollback/canary expectations.
- **Incident amplification**: mitigate via dependency-aware blast radius estimation and runbooks.

