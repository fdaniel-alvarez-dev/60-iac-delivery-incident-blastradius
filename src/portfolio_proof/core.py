from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from .io import load_jsonl, load_toml
from .reporting import render_report_md


@dataclass(frozen=True)
class Finding:
    finding_id: str
    pain_point: str
    severity: str  # "low"|"medium"|"high"
    title: str
    detail: str
    remediation: str
    runbook: str


def _diff_dict(a: dict[str, Any], b: dict[str, Any], prefix: str = "") -> list[str]:
    diffs: list[str] = []
    keys = sorted(set(a.keys()) | set(b.keys()))
    for k in keys:
        pa = f"{prefix}{k}"
        if k not in a:
            diffs.append(f"+ {pa} = {b[k]!r}")
            continue
        if k not in b:
            diffs.append(f"- {pa} = {a[k]!r}")
            continue
        va, vb = a[k], b[k]
        if isinstance(va, dict) and isinstance(vb, dict):
            diffs.extend(_diff_dict(va, vb, prefix=f"{pa}."))
        elif va != vb:
            diffs.append(f"~ {pa}: {va!r} -> {vb!r}")
    return diffs


def _load_baseline(inputs_dir: Path) -> dict[str, Any]:
    base = inputs_dir / "baseline"
    return {
        "iac_desired": load_toml(base / "iac" / "desired.toml"),
        "iac_observed": load_toml(base / "iac" / "observed.toml"),
        "ml_contract": load_toml(base / "ml" / "model_contract.toml"),
        "ml_training_env": load_toml(base / "ml" / "training_env.toml"),
        "ml_serving_env": load_toml(base / "ml" / "serving_env.toml"),
        "cicd_policy": load_toml(base / "cicd" / "policy.toml"),
        "service_catalog": load_toml(base / "reliability" / "service_catalog.toml"),
        "slos": load_toml(base / "reliability" / "slos.toml"),
        "monitoring": load_toml(base / "reliability" / "monitoring.toml"),
    }


def _load_scenarios(inputs_dir: Path) -> dict[str, Any]:
    sc = inputs_dir / "scenarios"
    return {
        "iac_observed_drifted": load_toml(sc / "iac" / "observed_drifted.toml"),
        "ml_serving_env_drifted": load_toml(sc / "ml" / "serving_env_drifted.toml"),
        "cicd_policy_risky": load_toml(sc / "cicd" / "policy_risky.toml"),
        "incidents": load_jsonl(sc / "reliability" / "incidents.jsonl"),
    }


def _validate_iac(desired: dict[str, Any], observed: dict[str, Any]) -> list[Finding]:
    findings: list[Finding] = []
    desired_meta = desired.get("meta", {})
    observed_meta = observed.get("meta", {})
    diffs = _diff_dict(desired, observed)
    if diffs:
        findings.append(
            Finding(
                finding_id="IAC_DRIFT_001",
                pain_point="infrastructure_drift",
                severity="high",
                title="Desired vs observed state drift detected",
                detail="Drift means changes are happening outside reviewable paths.\n\n"
                + "\n".join(f"- {d}" for d in diffs[:40]),
                remediation="Reconcile state: identify out-of-band changes, restore baseline, and enforce drift detection as a CI gate.",
                runbook="docs/runbooks/01_iac_drift_guardrails.md",
            )
        )

    required_meta = ["environment", "owner", "version"]
    for k in required_meta:
        if not desired_meta.get(k) or not observed_meta.get(k):
            findings.append(
                Finding(
                    finding_id="IAC_META_001",
                    pain_point="infrastructure_drift",
                    severity="medium",
                    title=f"Missing required meta field: {k}",
                    detail="Meta fields are used for traceability and auditability across environments.",
                    remediation="Add required meta fields to both desired and observed manifests.",
                    runbook="docs/runbooks/01_iac_drift_guardrails.md",
                )
            )

    required_tags = {"owner", "cost_center", "data_classification"}
    for r in desired.get("resources", []):
        tags = r.get("tags", {})
        missing = sorted(required_tags - set(tags.keys()))
        if missing:
            findings.append(
                Finding(
                    finding_id="IAC_TAGS_001",
                    pain_point="infrastructure_drift",
                    severity="medium",
                    title="Resource missing required tags",
                    detail=f"Resource `{r.get('type')}/{r.get('name')}` missing tags: {', '.join(missing)}.",
                    remediation="Enforce tagging policy in IaC modules and validate tags in CI.",
                    runbook="docs/runbooks/01_iac_drift_guardrails.md",
                )
            )
    return findings


def _validate_ml_parity(
    contract: dict[str, Any],
    training_env: dict[str, Any],
    serving_env: dict[str, Any],
) -> list[Finding]:
    findings: list[Finding] = []
    t_py = training_env.get("python", {}).get("version")
    s_py = serving_env.get("python", {}).get("version")
    if t_py != s_py:
        findings.append(
            Finding(
                finding_id="ML_PARITY_001",
                pain_point="infrastructure_drift",
                severity="high",
                title="Training/serving Python version mismatch",
                detail=f"Training uses `{t_py}`, serving uses `{s_py}`.",
                remediation="Pin a shared runtime (or build an immutable image) and validate parity in CI.",
                runbook="docs/runbooks/01_iac_drift_guardrails.md",
            )
        )

    t_pkgs = training_env.get("python", {}).get("packages", {})
    s_pkgs = serving_env.get("python", {}).get("packages", {})
    pkg_diffs = _diff_dict(t_pkgs, s_pkgs, prefix="packages.")
    if pkg_diffs:
        findings.append(
            Finding(
                finding_id="ML_PARITY_002",
                pain_point="infrastructure_drift",
                severity="high",
                title="Training/serving dependency drift detected",
                detail="Dependency mismatches are a top source of production-only failures.\n\n"
                + "\n".join(f"- {d}" for d in pkg_diffs[:40]),
                remediation="Use a single lockfile/image for both training and serving; enforce via CI parity checks.",
                runbook="docs/runbooks/01_iac_drift_guardrails.md",
            )
        )

    contract_schema = contract.get("contract", {}).get("feature_schema_version")
    if not contract_schema:
        findings.append(
            Finding(
                finding_id="ML_CONTRACT_001",
                pain_point="delivery_friction",
                severity="medium",
                title="Model contract missing feature schema version",
                detail="Without a schema/version contract, pipelines regress silently and deploys become risky.",
                remediation="Add a feature schema version and validate it during training and before deployment.",
                runbook="docs/runbooks/02_cicd_ml_release_guardrails.md",
            )
        )

    required_observability = {"prediction_latency_ms", "prediction_error_rate", "data_drift_score"}
    obs = set(contract.get("observability", {}).get("required_metrics", []))
    missing = sorted(required_observability - obs)
    if missing:
        findings.append(
            Finding(
                finding_id="ML_OBS_001",
                pain_point="reliability_incidents",
                severity="high",
                title="Model monitoring contract missing required metrics",
                detail="Missing metrics: " + ", ".join(missing),
                remediation="Define required metrics/alerts for serving and make them part of the release contract.",
                runbook="docs/runbooks/03_incident_blast_radius_and_mttr.md",
            )
        )
    return findings


def _validate_cicd(policy: dict[str, Any]) -> list[Finding]:
    findings: list[Finding] = []
    gates = set(policy.get("gates", {}).get("required", []))
    required = {
        "unit_tests",
        "pipeline_smoke_tests",
        "model_validation",
        "artifact_traceability",
        "canary_release",
        "rollback_plan",
    }
    missing = sorted(required - gates)
    if missing:
        findings.append(
            Finding(
                finding_id="CICD_GATES_001",
                pain_point="delivery_friction",
                severity="high",
                title="CI/CD policy missing required release gates",
                detail="Missing gates: " + ", ".join(missing),
                remediation="Add the missing gates and enforce them as required checks on protected branches.",
                runbook="docs/runbooks/02_cicd_ml_release_guardrails.md",
            )
        )

    mv = policy.get("model_validation", {})
    min_auc = mv.get("min_auc")
    max_drift = mv.get("max_data_drift_score")
    if min_auc is None or max_drift is None:
        findings.append(
            Finding(
                finding_id="CICD_MVAL_001",
                pain_point="delivery_friction",
                severity="medium",
                title="Model validation thresholds are not fully specified",
                detail="A policy without thresholds is hard to audit and easy to bypass.",
                remediation="Define numeric thresholds and fail the pipeline when validation does not meet them.",
                runbook="docs/runbooks/02_cicd_ml_release_guardrails.md",
            )
        )
    return findings


def _validate_reliability(
    catalog: dict[str, Any],
    slos: dict[str, Any],
    monitoring: dict[str, Any],
) -> list[Finding]:
    findings: list[Finding] = []

    services = {s["name"] for s in catalog.get("services", [])}
    slo_services = {s["service"] for s in slos.get("slo", [])}
    missing_slo = sorted(services - slo_services)
    if missing_slo:
        findings.append(
            Finding(
                finding_id="REL_SLO_001",
                pain_point="reliability_incidents",
                severity="high",
                title="Missing SLOs for services",
                detail="Services without SLOs are hard to prioritize during incidents: " + ", ".join(missing_slo),
                remediation="Define SLO targets (availability/latency) and align alerting to SLO burn rates.",
                runbook="docs/runbooks/03_incident_blast_radius_and_mttr.md",
            )
        )

    required_alerts = {"oncall_page", "ticket_create"}
    actions = set(monitoring.get("alerting", {}).get("actions", []))
    missing_actions = sorted(required_alerts - actions)
    if missing_actions:
        findings.append(
            Finding(
                finding_id="REL_ALERT_001",
                pain_point="reliability_incidents",
                severity="medium",
                title="Alerting actions incomplete",
                detail="Missing actions: " + ", ".join(missing_actions),
                remediation="Ensure alerts route to on-call with clear ownership and create a trackable follow-up.",
                runbook="docs/runbooks/03_incident_blast_radius_and_mttr.md",
            )
        )
    return findings


def _estimate_blast_radius(service_catalog: dict[str, Any], root_services: Iterable[str]) -> set[str]:
    deps: dict[str, set[str]] = {}
    for s in service_catalog.get("services", []):
        deps[s["name"]] = set(s.get("depends_on", []))

    impacted: set[str] = set()
    queue = list(root_services)
    while queue:
        cur = queue.pop()
        if cur in impacted:
            continue
        impacted.add(cur)
        for downstream, upstreams in deps.items():
            if cur in upstreams and downstream not in impacted:
                queue.append(downstream)
    return impacted


def _incident_metrics(incidents: list[dict[str, Any]]) -> dict[str, Any]:
    durations_min: list[float] = []
    for inc in incidents:
        start = datetime.fromisoformat(inc["start"].replace("Z", "+00:00"))
        end = datetime.fromisoformat(inc["end"].replace("Z", "+00:00"))
        durations_min.append((end - start).total_seconds() / 60.0)
    if not durations_min:
        return {"count": 0, "mttr_min": None, "p95_min": None}
    durations_sorted = sorted(durations_min)
    p95 = durations_sorted[int(0.95 * (len(durations_sorted) - 1))]
    mttr = sum(durations_min) / len(durations_min)
    return {"count": len(durations_min), "mttr_min": round(mttr, 1), "p95_min": round(p95, 1)}


def run_validation(inputs_dir: Path, scope: str = "baseline", strict: bool = False) -> int:
    baseline = _load_baseline(inputs_dir)
    findings = []
    findings.extend(_validate_iac(baseline["iac_desired"], baseline["iac_observed"]))
    findings.extend(
        _validate_ml_parity(
            baseline["ml_contract"],
            baseline["ml_training_env"],
            baseline["ml_serving_env"],
        )
    )
    findings.extend(_validate_cicd(baseline["cicd_policy"]))
    findings.extend(
        _validate_reliability(baseline["service_catalog"], baseline["slos"], baseline["monitoring"])
    )

    if scope == "all":
        sc = _load_scenarios(inputs_dir)
        findings.extend(_validate_iac(baseline["iac_desired"], sc["iac_observed_drifted"]))
        findings.extend(
            _validate_ml_parity(baseline["ml_contract"], baseline["ml_training_env"], sc["ml_serving_env_drifted"])
        )
        findings.extend(_validate_cicd(sc["cicd_policy_risky"]))

    failures = [f for f in findings if f.severity == "high" or (strict and f.severity in {"medium", "high"})]
    return 2 if failures else 0


def generate_report(inputs_dir: Path, out_report_md: Path) -> None:
    baseline = _load_baseline(inputs_dir)
    scenarios = _load_scenarios(inputs_dir)

    baseline_findings: list[Finding] = []
    baseline_findings.extend(_validate_iac(baseline["iac_desired"], baseline["iac_observed"]))
    baseline_findings.extend(
        _validate_ml_parity(
            baseline["ml_contract"],
            baseline["ml_training_env"],
            baseline["ml_serving_env"],
        )
    )
    baseline_findings.extend(_validate_cicd(baseline["cicd_policy"]))
    baseline_findings.extend(
        _validate_reliability(baseline["service_catalog"], baseline["slos"], baseline["monitoring"])
    )

    scenario_findings: list[Finding] = []
    scenario_findings.extend(_validate_iac(baseline["iac_desired"], scenarios["iac_observed_drifted"]))
    scenario_findings.extend(
        _validate_ml_parity(
            baseline["ml_contract"],
            baseline["ml_training_env"],
            scenarios["ml_serving_env_drifted"],
        )
    )
    scenario_findings.extend(_validate_cicd(scenarios["cicd_policy_risky"]))

    incidents = scenarios["incidents"]
    roots = [inc["root_service"] for inc in incidents]
    impacted = sorted(_estimate_blast_radius(baseline["service_catalog"], roots))
    metrics = _incident_metrics(incidents)

    evidence = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "baseline_validation_exit": 0 if run_validation(inputs_dir, scope="baseline", strict=False) == 0 else 2,
        "baseline_findings": [f.__dict__ for f in baseline_findings],
        "scenario_findings": [f.__dict__ for f in scenario_findings],
        "incident_metrics": metrics,
        "blast_radius": {"root_services": roots, "impacted_services": impacted},
    }

    out_report_md.parent.mkdir(parents=True, exist_ok=True)
    evidence_path = out_report_md.parent / "validation.json"
    evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    out_report_md.write_text(render_report_md(evidence=evidence), encoding="utf-8")

