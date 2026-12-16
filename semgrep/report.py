"""Derive a tabular inventory and a small provenance record from raw reports."""

from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


report = Path(sys.argv[1])
raw = json.loads((report / "report.json").read_text())
sarif = json.loads((report / "report.sarif").read_text())
results = raw["results"]
assert len(results) == sum(len(run.get("results", [])) for run in sarif["runs"])
warnings = raw["errors"]
unexpected = [error for error in warnings if not (
    error.get("level") == "warn"
    and isinstance(error.get("type"), list)
    and error["type"][0] == "PartialParsing"
)]
if unexpected:
    raise SystemExit(f"{len(unexpected)} unexpected diagnostics. See report.json.")
(report / "version.txt").write_text(raw["version"] + "\n")


def metadata_list(value):
    return " | ".join(value) if isinstance(value, list) else value or ""


with (report / "findings.tsv").open("w", newline="") as output:
    table = csv.writer(output, delimiter="\t")
    table.writerow(("category", "severity", "confidence", "rule", "file", "line",
                    "end_line", "CWE", "OWASP", "message"))
    for finding in sorted(results, key=lambda f: (f["path"], f["start"]["line"], f["check_id"])):
        extra = finding["extra"]
        meta = extra.get("metadata", {})
        table.writerow((meta.get("category", "uncategorized"), extra["severity"],
                        meta.get("confidence", ""), finding["check_id"], finding["path"],
                        finding["start"]["line"], finding["end"]["line"],
                        metadata_list(meta.get("cwe")), metadata_list(meta.get("owasp")),
                        extra["message"]))

targets = set((report / "targets.txt").read_text().splitlines())
scanned = set(raw["paths"]["scanned"])
rules = list((report / "rules").rglob("*.yaml"))
summary = {
    "commit": (report / "git-revision.txt").read_text().strip(),
    "semgrep_version": raw["version"],
    "image": (report / "image.txt").read_text().strip(),
    "rules_commit": (report / "rules.lock").read_text().splitlines()[0].rsplit(maxsplit=1)[-1],
    "rule_files": len(rules),
    "taint_rules": sum(len(re.findall(r"^\s*mode:\s*taint\b", p.read_text(), re.MULTILINE)) for p in rules),
    "targets_submitted": len(targets),
    "targets_scanned": len(scanned),
    "targets_not_scanned": sorted(targets - scanned),
    "findings": len(results),
    "by_severity": dict(Counter(f["extra"]["severity"] for f in results)),
    "by_category": dict(Counter(f["extra"].get("metadata", {}).get("category", "uncategorized") for f in results)),
    "errors": len(unexpected),
    "parser_warnings": len(warnings),
    "partial_parse_locations": sorted({
        f"{span['file']}:{span['start']['line']}"
        for warning in warnings for span in warning.get("spans", [])
    }),
    "evidence_sha256": {
        name: sha256((report / name).read_bytes()).hexdigest()
        for name in ("source-sha256.txt", "rules.lock", "rules-sha256.txt", "report.json", "report.sarif", "findings.tsv")
    },
}
(report / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
print(json.dumps(summary, indent=2, sort_keys=True))
