# Security

## Controls in this repo

- **No secrets committed**: `.gitignore` includes `.env*`, keys, credentials, tfstate, and `artifacts/`.
- **Redaction**: the CLI avoids printing known secret-like environment variable values.
- **Least privilege by design**:
  - Demo runs fully offline using local `examples/`.
  - Optional live HTTP integrations require explicit flags and do not run by default.

## Secrets handling guidance

If you choose to use live integrations:

- Use short-lived tokens when possible.
- Prefer environment variables over files, and never write tokens to disk.
- Keep a minimal allowlist of endpoints and use TLS.

## Auditability

- All validations produce `artifacts/validation.json` with structured evidence.
- Report links findings to runbooks for repeatable remediation.

