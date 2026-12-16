#!/usr/bin/env python3
"""Start the local SonarQube stack, provision it, and export analysis evidence."""

import base64
import csv
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import ProxyHandler, Request, build_opener


DIRECTORY = Path(__file__).resolve().parent
STATE = Path(os.environ.get("SONAR_STATE_DIR", Path.home() / ".local/state/devsecops-final-sonarqube")).resolve()
PROJECT = os.environ.get("SONAR_PROJECT_KEY", "devsecops-final-vulnado")
TOKEN_FILE = f"analysis-token-{PROJECT}" if PROJECT != "devsecops-final-vulnado" else "analysis-token"
SONAR_URL = "http://127.0.0.1:9000"
HTTP = build_opener(ProxyHandler({}))


def write_private(name, value):
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    if STATE.is_relative_to(DIRECTORY.parent) or STATE.stat().st_mode & 0o077:
        raise RuntimeError("Use a private credential directory outside the repository")
    fd = os.open(STATE / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as output:
        output.write(value + "\n")


def credential(name):
    path = STATE / name
    if STATE.is_relative_to(DIRECTORY.parent) or STATE.stat().st_mode & 0o077 or path.stat().st_mode & 0o077:
        raise RuntimeError("Invalid credential directory or file permissions")
    return path.read_text().strip()


def api(path, params=None, password=None, post=False):
    headers = {}
    if password is not None:
        encoded = base64.b64encode(f"admin:{password}".encode()).decode()
        headers["Authorization"] = "Basic " + encoded
    query = urlencode(params or {})
    url = SONAR_URL + "/api/" + path
    if not post and query:
        url += "?" + query
    request = Request(url, data=query.encode() if post else None, headers=headers)
    with HTTP.open(request, timeout=10) as response:
        body = response.read()
    if not body:
        return None
    if path == "server/version":
        return body.decode().strip()
    return json.loads(body)


def start():
    if not (STATE / "compose.env").exists():
        write_private("compose.env", "SONAR_DB_PASSWORD=" + secrets.token_hex(32))
    credential("compose.env")
    command = ["docker", "compose", "--env-file", str(STATE / "compose.env"), "-f", str(DIRECTORY / "compose.yml")]
    env = os.environ.copy()
    env.pop("SONAR_DB_PASSWORD", None)
    subprocess.run(command + ["config", "--quiet"], check=True, env=env)
    subprocess.run(command + ["up", "-d", "--pull", "never"], check=True, env=env)


def wait_until_ready():
    deadline = time.monotonic() + 240
    previous = None
    while time.monotonic() < deadline:
        try:
            status = api("system/status")["status"]
        except (OSError, URLError):
            status = "unreachable"
        if status != previous:
            print(f"SonarQube: {status}", flush=True)
            previous = status
        if status == "UP":
            return
        time.sleep(4)
    raise RuntimeError("SonarQube did not reach UP")


def provision():
    wait_until_ready()
    if not (STATE / "admin-password").exists():
        write_private("admin-password", secrets.token_urlsafe(32))
    password = credential("admin-password")
    if not api("authentication/validate", password=password)["valid"]:
        api("users/change_password", {"login": "admin", "previousPassword": "admin", "password": password},
            password="admin", post=True)
    if not api("authentication/validate", password=password)["valid"]:
        raise RuntimeError("Administrator authentication failed")

    try:
        api("components/show", {"component": PROJECT}, password)
    except HTTPError as error:
        if error.code != 404:
            raise
        api("projects/create", {"project": PROJECT, "name": "DevSecOps final - Vulnado", "visibility": "private"},
            password, post=True)

    if not (STATE / TOKEN_FILE).exists():
        token = api("user_tokens/generate", {"name": PROJECT + "-analysis", "type": "PROJECT_ANALYSIS_TOKEN",
                                           "projectKey": PROJECT}, password, post=True)
        write_private(TOKEN_FILE, token["token"])

    credential(TOKEN_FILE)
    print(f"Projet privé {PROJECT}, administrateur sécurisé et jeton d’analyse local.")


def export_results(destination):
    password = credential("admin-password")
    report_task = dict(line.split("=", 1) for line in
                       (destination / "report-task.txt").read_text().splitlines() if "=" in line)
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        task = api("ce/task", {"id": report_task["ceTaskId"]}, password)
        if task["task"]["status"] not in {"PENDING", "IN_PROGRESS"}:
            break
        time.sleep(3)
    else:
        raise RuntimeError("SonarQube analysis processing timed out")

    def save(name, data):
        (destination / f"{name}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")

    save("ce-task", task)
    if task["task"]["status"] != "SUCCESS":
        raise RuntimeError(f"SonarQube compute task: {task['task']['status']}")

    def collect(path, params, field):
        pages = []
        while True:
            page = api(path, params | {"p": len(pages) + 1, "ps": 100}, password)
            pages.append(page)
            if sum(len(item[field]) for item in pages) >= page["paging"]["total"]:
                return pages

    gate = api("qualitygates/project_status", {"analysisId": task["task"]["analysisId"]}, password)
    save("quality-gate", gate)
    save("quality-gate-definition", api("qualitygates/get_by_project", {"project": PROJECT}, password))
    save("quality-profiles", api("qualityprofiles/search", {"project": PROJECT}, password))
    save("project-analyses", api("project_analyses/search", {"project": PROJECT, "ps": 10}, password))
    save("server-version", {"version": api("server/version", password=password)})

    metrics = ("ncloc,lines,files,bugs,vulnerabilities,code_smells,security_hotspots,security_hotspots_reviewed,"
               "reliability_rating,security_rating,sqale_rating,coverage,duplicated_lines_density,alert_status,"
               "software_quality_security_issues,software_quality_reliability_issues,"
               "software_quality_maintainability_issues,software_quality_security_rating,"
               "software_quality_reliability_rating,software_quality_maintainability_rating")
    save("measures", api("measures/component", {"component": PROJECT, "metricKeys": metrics}, password))
    issues = collect("issues/search", {"components": PROJECT}, "issues")
    save("issues", issues)
    hotspots = collect("hotspots/search", {"project": PROJECT}, "hotspots")
    save("hotspots", hotspots)
    hotspot_details = [api("hotspots/show", {"hotspot": hotspot["key"]}, password)
                       for page in hotspots for hotspot in page["hotspots"]]
    save("hotspot-details", hotspot_details)
    save("indexed-files", collect("components/tree", {"component": PROJECT, "qualifiers": "FIL"}, "components"))

    with (destination / "findings.tsv").open("w", newline="") as output:
        table = csv.writer(output, delimiter="\t")
        table.writerow(("category", "severity", "rule", "file", "line", "status", "message"))
        for page in issues:
            for issue in page["issues"]:
                for impact in issue.get("impacts") or [None]:
                    category = impact["softwareQuality"] if impact else issue.get("type")
                    severity = impact["severity"] if impact else issue.get("severity")
                    table.writerow((category, severity, issue["rule"], issue["component"].split(":", 1)[-1],
                                    issue.get("line"), issue.get("issueStatus", issue.get("status")), issue["message"]))
        for hotspot in hotspot_details:
            rule = hotspot["rule"]
            table.writerow(("HOTSPOT", rule["vulnerabilityProbability"], rule["key"],
                            hotspot["component"]["path"], hotspot.get("line"),
                            hotspot["status"], hotspot["message"]))
    print(f"Traitement SUCCESS, Quality Gate {gate['projectStatus']['status']}. Rapports: {destination}")


if __name__ == "__main__":
    try:
        match sys.argv[1:]:
            case ["start"]:
                start()
            case ["provision"]:
                provision()
            case ["export", directory]:
                export_results(Path(directory))
            case _:
                sys.exit("Usage: api.py start | provision | export RESULTS_DIR")
    except HTTPError as error:
        sys.exit(f"SonarQube API: HTTP {error.code} ({error.url.split('?')[0]})")
