from __future__ import annotations

from typing import Any


def _severity_rank(sev: str) -> int:
    return {"high": 3, "medium": 2, "low": 1}.get(sev, 0)


def render_report_md(evidence: dict[str, Any]) -> str:
    baseline = evidence["baseline_findings"]
    scenarios = evidence["scenario_findings"]
    incident_metrics = evidence["incident_metrics"]
    blast = evidence["blast_radius"]

    def sort_findings(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return sorted(items, key=lambda x: (-_severity_rank(x["severity"]), x["finding_id"]))

    baseline_sorted = sort_findings(baseline)
    scenario_sorted = sort_findings(scenarios)

    def section(title: str, items: list[dict[str, Any]]) -> str:
        if not items:
            return f"## {title}\n\nNo findings.\n"
        out = [f"## {title}", ""]
        for f in items:
            out.append(f"### [{f['severity'].upper()}] {f['title']} (`{f['finding_id']}`)")
            out.append("")
            out.append(f"**Pain point:** `{f['pain_point']}`  ")
            out.append(f"**Runbook:** `{f['runbook']}`")
            out.append("")
            out.append("**Details**")
            out.append("")
            out.append(f"{f['detail']}")
            out.append("")
            out.append("**Remediation**")
            out.append("")
            out.append(f"{f['remediation']}")
            out.append("")
        return "\n".join(out).rstrip() + "\n"

    report = []
    report.append("# Portfolio Proof Report — IaC, Delivery, and Incident Blast Radius")
    report.append("")
    report.append(f"Generated at: `{evidence['generated_at']}`")
    report.append("")
    report.append("## Executive summary")
    report.append("")
    baseline_status = "PASS" if evidence.get("baseline_validation_exit", 2) == 0 else "FAIL"
    report.append(f"- Baseline validation: `{baseline_status}` (required gates satisfied).")
    report.append(
        f"- Incident sample metrics: count={incident_metrics['count']}, MTTR(min)={incident_metrics['mttr_min']}, p95(min)={incident_metrics['p95_min']}."
    )
    report.append(f"- Blast radius (scenario): roots={blast['root_services']} impacted={len(blast['impacted_services'])} services.")
    report.append("")
    report.append("## Pain points covered")
    report.append("")
    report.append("- `infrastructure_drift`: parity + desired/observed drift checks")
    report.append("- `delivery_friction`: CI/CD + model validation release gates")
    report.append("- `reliability_incidents`: monitoring/SLO coverage + blast-radius awareness")
    report.append("")

    report.append(section("Baseline findings (must be clean)", baseline_sorted))
    report.append(section("What-if scenarios (illustrative failures we would catch)", scenario_sorted))

    report.append("## Blast radius details")
    report.append("")
    report.append("Impacted services (downstream from roots):")
    report.append("")
    for s in blast["impacted_services"]:
        report.append(f"- `{s}`")
    report.append("")

    return "\n".join(report).rstrip() + "\n"
