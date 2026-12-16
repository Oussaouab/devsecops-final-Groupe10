#!/usr/bin/env python3
"""Summarize real before/after reports without conflating them with delivery gates."""

import argparse
from collections import Counter
import json
import os
from pathlib import Path


LABELS = {
    "sonar": ("SonarQube", "Constats actifs", "Vulnado W2 avant → intégration"),
    "semgrep": ("Semgrep", "Constats", "Vulnado W2 avant → intégration"),
    "sca": ("Dependency-Check", "CVE distinctes", "POM W3 avant → POM W3 corrigé"),
    "trivy": ("Trivy", "Occurrences HIGH/CRITICAL", "Image W2 avant remédiation W5 → image livrée"),
}


def read(path):
    return json.loads(path.read_text())


def issues(tool, path):
    if tool == "sonar":
        severity = {}
        for page in read(path / "issues.json"):
            for item in page["issues"]:
                if item["status"] not in {"CLOSED", "RESOLVED", "FIXED"}:
                    severity[item["key"]] = (
                        item["rule"], item["component"].split(":", 1)[-1]
                    )
        hotspots = {
            item["key"]: (item.get("ruleKey") or item["securityCategory"], item["component"].split(":", 1)[-1])
            for page in read(path / "hotspots.json") for item in page["hotspots"]
        }
        return Counter([*severity.values(), *hotspots.values()])
    if tool == "semgrep":
        summary = read(path / "summary.json")
        if not summary["targets_scanned"] or not summary["rule_files"]:
            raise ValueError("Analyse Semgrep incomplète")
        return Counter(
            (item["check_id"], item["path"]) for item in read(path / "report.json")["results"]
        )
    if tool == "sca":
        dependencies = read(path)["dependencies"]
        if not dependencies:
            raise ValueError("Analyse Dependency-Check sans dépendance")
        ids = {(v["name"],) for dep in dependencies for v in dep.get("vulnerabilities", [])}
        return Counter(ids)
    report = read(path)
    priorities = {"HIGH", "CRITICAL"}
    findings = Counter(
        (item["id"], item["component"], item["scope"])
        for item in report["vulnerabilities"] if item["severity"] in priorities
    )
    for group in ("image_configuration", "dockerfile_configuration"):
        findings.update((item["id"], group) for item in report[group]["findings"]
                        if item["severity"] in priorities)
    for item in report["secrets"]:
        if item["severity"] in priorities:
            findings[(item["rule"], item["scope"])] += item["count"]
    if findings.total() != sum(report["blocking_counts"].values()):
        raise ValueError("Inventaire Trivy incohérent")
    return findings


def collect(tool, before, after, output):
    reference, fixed = issues(tool, before), issues(tool, after)
    scanner, unit, scope = LABELS[tool]
    if tool == "trivy" and read(before)["databases"] != read(after)["databases"]:
        raise ValueError("Les instantanés Trivy diffèrent")
    if tool == "sonar":
        if read(before / "server-version.json") != read(after / "server-version.json"):
            raise ValueError("Les versions SonarQube diffèrent")
        profiles = [
            {item["key"] for item in read(path / "quality-profiles.json")["profiles"]}
            for path in (before, after)
        ]
        if profiles[0] != profiles[1]:
            raise ValueError("Les profils SonarQube diffèrent")

    def inventory(findings):
        return [{"finding": list(key), "count": count} for key, count in sorted(findings.items())]

    summary = {
        "scanner": scanner, "unit": unit, "scope": scope, "before": reference.total(), "after": fixed.total(),
        "removed": (reference - fixed).total(), "new": (fixed - reference).total(),
        "remaining": inventory(fixed), "absent_after": inventory(reference - fixed),
        "added_after": inventory(fixed - reference),
    }
    if tool == "semgrep":
        if (before / "rules.lock").read_bytes() != (after / "rules.lock").read_bytes():
            raise ValueError("Les règles Semgrep diffèrent")
        summary["parser_warnings"] = {
            "before": read(before / "summary.json")["parser_warnings"],
            "after": read(after / "summary.json")["parser_warnings"],
        }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")


def render(folder, output):
    rows = [
        "## Analyses avant et après · même exécution",
        "",
        "| Contrôle | Périmètre | Mesure | Avant | Après / résiduels | Absents après | Nouveaux |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    for key, (scanner, unit, scope) in LABELS.items():
        data = folder / f"{key}.json"
        if not data.is_file():
            rows.append(f"| {scanner} | {scope} | Non comparé · rapport de paire indisponible | — | — | — | — |")
            continue
        data = read(data)
        rows.append(
            f"| {scanner} | {scope} | {unit} | {data['before']} | {data['after']} | {data['removed']} | {data['new']} |"
        )
    semgrep = folder / "semgrep.json"
    if semgrep.is_file():
        warnings = read(semgrep)["parser_warnings"]
        rows.extend(["", f"Diagnostics de parsing Semgrep : {warnings['before']} avant, {warnings['after']} après."])
    rows.extend([
        "",
        "SonarQube inclut les hotspots à examiner. Les constats Semgrep incluent les règles de bonnes pratiques.",
        "Le comparatif SCA W3 porte sur son projet Maven. Le verdict SCA de livraison analyse le POM Vulnado.",
        "Une absence après analyse décrit un écart de rapport. Les corrections reprises et leurs révisions figurent dans la traçabilité.",
        "ZAP analyse uniquement l’image livrée. Les versions historiques n’ont pas été démarrées pour le DAST.",
        "",
        "[Corrections reprises et références Git](https://github.com/Oussaouab/devsecops-final-Groupe10/blob/"
        + os.environ["GITHUB_SHA"] + "/comparaison/README.md)",
    ])
    output.write_text("\n".join(rows) + "\n", encoding="utf-8")
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
        print(output.read_text(), file=summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    scan = subcommands.add_parser("collect")
    scan.add_argument("tool", choices=LABELS)
    scan.add_argument("before", type=Path)
    scan.add_argument("after", type=Path)
    scan.add_argument("output", type=Path)
    report = subcommands.add_parser("render")
    report.add_argument("folder", type=Path)
    report.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "collect":
        collect(args.tool, args.before, args.after, args.output)
    else:
        render(args.folder, args.output)


if __name__ == "__main__":
    main()
