"""Validate Trivy coverage, publish allowlisted fields and enforce the W5 gate."""

from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys


LEVELS = ("UNKNOWN", "LOW", "MEDIUM", "HIGH", "CRITICAL")
IMAGE_MARKERS = (
    "[vuln] Vulnerability scanning is enabled",
    "[secret] Secret scanning is enabled",
    "[image] Container image config scanners\tscanners=[misconfig secret]",
    "[misconfig] Falling back to embedded checks",
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def field(value, pattern):
    require(isinstance(value, str) and re.fullmatch(pattern, value), "field outside report allowlist")
    return value


def items(value):
    require(isinstance(value, list) and all(isinstance(item, dict) for item in value), "invalid result list")
    return value


def severity(item):
    value = item.get("Severity")
    require(value in LEVELS, "unknown severity in scan result")
    return value


def read_scan(path, version):
    report = json.loads(path.read_text())
    require(report.get("SchemaVersion") == 2, "unexpected Trivy schema")
    require(report["Trivy"]["Version"] == version, "unexpected scanner version in report")
    return report, items(report["Results"])


def configuration(results):
    configurations = [
        result for result in results
        if (result.get("Class"), result.get("Type")) == ("config", "dockerfile")
    ]
    require(len(configurations) == 1, "Dockerfile configuration coverage missing")
    selected = configurations[0]
    summary = selected["MisconfSummary"]
    counts = {k: summary.get(k, 0) for k in ("Successes", "Failures", "Exceptions")}
    require(all(type(n) is int and n >= 0 for n in counts.values()) and sum(counts.values()) > 0,
            "Dockerfile checks did not run")
    failures = [
        {"id": field(check["ID"], r"[A-Z][A-Z0-9-]{2,32}"), "severity": severity(check)}
        for check in items(selected.get("Misconfigurations", []))
        if check.get("Status") == "FAIL"
    ]
    require(counts["Failures"] == len(failures), "inconsistent misconfiguration report")
    return {"counts": counts, "findings": failures}


def database(path, schema):
    data = json.loads(path.read_text())
    require(data["Version"] == schema, "unexpected database schema")
    stamps = {
        key: datetime.fromisoformat(data[key]).astimezone(timezone.utc)
        for key in ("UpdatedAt", "DownloadedAt", "NextUpdate")
    }
    require(stamps["UpdatedAt"] <= stamps["DownloadedAt"] <= datetime.now(timezone.utc) < stamps["NextUpdate"],
            "database metadata is stale or inconsistent")
    return {"schema": schema, **{k: v.isoformat() for k, v in stamps.items()}}


def blocking_counts(report):
    findings = [*report["vulnerabilities"], *report["image_configuration"]["findings"],
                *report["dockerfile_configuration"]["findings"]]
    counts = Counter(item["severity"] for item in findings if item["severity"] in ("HIGH", "CRITICAL"))
    for item in report["secrets"]:
        if item["severity"] in ("HIGH", "CRITICAL"):
            counts[item["severity"]] += item["count"]
    return {level: counts[level] for level in ("HIGH", "CRITICAL")}


def prepare(work, tag, image_id, commit, version, cache):
    field(tag, r"devsecops-final-vulnado:[a-z0-9][a-z0-9.-]{0,30}")
    field(image_id, r"sha256:[a-f0-9]{64}")
    field(commit, r"[a-f0-9]{40}")
    field(version, r"\d+\.\d+\.\d+")
    raw = work / "raw"
    image_log = (raw / "image.log").read_text()
    require(all(marker in image_log for marker in IMAGE_MARKERS), "image scanner coverage not confirmed")
    config_log = (raw / "dockerfile.log").read_text()
    require("[misconfig] Falling back to embedded checks" in config_log, "Dockerfile rules were not confirmed")
    image, results = read_scan(raw / "image.json", version)
    source, source_results = read_scan(raw / "dockerfile.json", version)
    require(image["ArtifactType"] == "container_image" and image["ArtifactName"] == tag
            and image["Metadata"]["ImageID"] == image_id, "unexpected image in report")
    require(source["ArtifactType"] == "filesystem" and Path(source["ArtifactName"]).name == "Dockerfile",
            "unexpected Dockerfile target")
    required = {("os-pkgs", "ubuntu"), ("lang-pkgs", "jar")}
    coverage = {
        (result.get("Class"), result.get("Type"))
        for result in results if items(result.get("Packages", []))
    }
    require(required <= coverage, "Ubuntu or Java package inventory missing")

    vulnerabilities, secrets = [], Counter()
    for result in results:
        group = (result.get("Class"), result.get("Type"))
        for item in items(result.get("Vulnerabilities", [])):
            require(group in required, "unexpected vulnerable package class")
            vulnerabilities.append({
                "id": field(item["VulnerabilityID"], r"(?:CVE-[0-9]{4}-[0-9]{4,}|GHSA-[a-z0-9-]{14}|[A-Z]{2,8}-[0-9-]{3,24})"),
                "component": field(item["PkgName"], r"[A-Za-z0-9.][A-Za-z0-9._:+-]{0,179}"),
                "scope": "Ubuntu" if group[0] == "os-pkgs" else "Java",
                "installed": field(item["InstalledVersion"], r"[A-Za-z0-9._:+~-]{1,140}"),
                "fixed": field(item.get("FixedVersion", ""), r"[A-Za-z0-9._:+~, -]{0,240}"),
                "severity": severity(item),
                "severity_source": field(item.get("SeveritySource") or "unknown", r"[a-z0-9._-]{1,24}"),
            })
        for item in items(result.get("Secrets", [])):
            scope = "image metadata" if result.get("Class") == "config" else "image files"
            rule = field(item["RuleID"], r"[a-zA-Z0-9_-]{1,70}")
            secrets[(scope, rule, severity(item))] += 1

    counts = Counter(item["severity"] for item in vulnerabilities)
    priorities = [item for item in vulnerabilities if item["severity"] in ("HIGH", "CRITICAL")]
    report = {
        "image": tag, "image_id": image_id, "source_commit": commit, "trivy_version": version,
        "databases": {
            "vulnerability": database(cache / "db/metadata.json", 2),
            "java": database(cache / "java-db/metadata.json", 1),
        },
        "configuration_rules": "embedded Trivy checks",
        "severity_counts": {level: counts[level] for level in LEVELS},
        "vulnerabilities": vulnerabilities,
        "high_and_critical": priorities,
        "image_configuration": configuration(results),
        "dockerfile_configuration": configuration(source_results),
        "secret_counts": {
            scope: sum(count for (found_scope, _, _), count in secrets.items() if found_scope == scope)
            for scope in ("image files", "image metadata")
        },
        "secrets": [
            {"scope": scope, "rule": rule, "severity": level, "count": count}
            for (scope, rule, level), count in sorted(secrets.items())
        ],
    }
    report["blocking_counts"] = blocking_counts(report)
    decision = "SECURITY_FAIL" if any(report["blocking_counts"].values()) else "PASS"
    report["gate"] = decision
    summary = [
        f"## Security Gate — {decision}", "",
        f"Image: `{tag}` (`{image_id}`)", "",
        f"Vulnado source: `{commit}` · Trivy `{version}`", "",
        "Blocking findings across all scanners: "
        f"HIGH={report['blocking_counts']['HIGH']}, CRITICAL={report['blocking_counts']['CRITICAL']}", "",
        "| Severity | Findings |", "|---|---:|",
        *(f"| {level} | {counts[level]} |" for level in reversed(LEVELS)),
        f"| **Total** | **{len(vulnerabilities)}** |", "",
        f"Configuration findings · image {report['image_configuration']['counts']['Failures']}"
        f" · Dockerfile {report['dockerfile_configuration']['counts']['Failures']}", "",
        f"Secret findings · image files {report['secret_counts']['image files']}"
        f" · image metadata {report['secret_counts']['image metadata']}", "",
        f"CVE database updated · {report['databases']['vulnerability']['UpdatedAt']}", "",
        f"Java index updated · {report['databases']['java']['UpdatedAt']}", "",
        "The sanitized JSON artifact includes every vulnerability and the full HIGH/CRITICAL inventory.", "",
    ]
    output = work / "publish"
    output.mkdir()
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    (output / "summary.md").write_text("\n".join(summary))


def enforce(path):
    report = json.loads(path.read_text())
    published = items(report["vulnerabilities"])
    counts = Counter(item["severity"] for item in published)
    require(set(counts) <= set(LEVELS), "invalid severity in sanitized report")
    require(report["severity_counts"] == {level: counts[level] for level in LEVELS}, "severity totals disagree")
    priority = [item for item in published if item["severity"] in ("HIGH", "CRITICAL")]
    require(report["high_and_critical"] == priority, "inconsistent priority inventory")
    blocking = blocking_counts(report)
    require(report["blocking_counts"] == blocking, "inconsistent blocking totals")
    decision = "SECURITY_FAIL" if any(blocking.values()) else "PASS"
    require(report["gate"] == decision, "inconsistent security gate result")
    print(f"Security Gate: {decision} (HIGH={blocking['HIGH']}, CRITICAL={blocking['CRITICAL']})")
    return 1 if any(blocking.values()) else 0


def main():
    try:
        if len(sys.argv) == 8 and sys.argv[1] == "prepare":
            prepare(Path(sys.argv[2]), *sys.argv[3:7], Path(sys.argv[7]))
            return 0
        if len(sys.argv) == 3 and sys.argv[1] == "enforce":
            return enforce(Path(sys.argv[2]))
    except (OSError, KeyError, TypeError, ValueError, AttributeError):
        # Raw data and exception details may contain sensitive values.
        print("Security Gate: TECHNICAL_FAIL (missing or inconsistent scan evidence)", file=sys.stderr)
        return 2
    print("Usage: trivy-ci-report.py prepare WORK TAG IMAGE_ID SOURCE_COMMIT VERSION CACHE | enforce REPORT", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
