#!/usr/bin/env bash
set -euo pipefail

reports=${1:?Répertoire des rapports requis}
project=${COMPOSE_PROJECT_NAME:?Projet Compose requis}
image=${ZAP_IMAGE:?Image ZAP requise}
results="$reports/baseline-results.tsv"
failed=0

for entry in \
  'client http://client:8080/login.html' \
  'api http://vulnado:8080/comments'
do
  read -r service target <<< "$entry"
  name="baseline-$service"
  start=$SECONDS
  if docker run --rm --pull never --name "$project-zap-$service" \
    --network "${project}_lab" \
    --mount "type=bind,src=$reports,dst=/zap/wrk" \
    "$image" zap-baseline.py -t "$target" -m 1 \
    -r "$name.html" -J "$name.json" > "$reports/$name.log" 2>&1
  then
    code=0
  else
    code=$?
  fi
  printf '%s\t%s\t%s\n' "$target" "$code" "$((SECONDS - start))" >> "$results"

  case "$code" in
    0) printf 'Baseline réussi pour %s\n' "$target" ;;
    1) printf '::error::Règle classée FAIL sur %s (code ZAP 1)\n' "$target"; failed=$((failed == 2 ? 2 : 1)) ;;
    2) printf '::warning::Avertissements Baseline sur %s (code ZAP 2)\n' "$target" ;;
    *) printf '::error::Échec technique de ZAP sur %s (code %s)\n' "$target" "$code"; failed=2 ;;
  esac

  if [[ "$code" == 0 || "$code" == 1 || "$code" == 2 ]]; then
    if ! python3 - "$target" "$reports/$name.json" "$reports/$name.html" <<'PY'
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

target, json_report, html_report = sys.argv[1:]
url = urlsplit(target)
site = f"{url.scheme}://{url.netloc}"
report = json.loads(Path(json_report).read_text())
if report.get("@version") != "2.17.1" or not any(s.get("@name") == site for s in report["site"]):
    raise SystemExit("Version ZAP ou cible absente du rapport JSON.")
if not re.search(r"<html\b", Path(html_report).read_text(), re.IGNORECASE):
    raise SystemExit("Rapport HTML ZAP invalide.")
PY
    then
      printf '::error::Rapports absents ou non exploitables pour %s\n' "$target"
      failed=2
    fi
  fi
done

exit "$failed"
