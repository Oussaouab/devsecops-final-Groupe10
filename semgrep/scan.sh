#!/usr/bin/env bash
set -euo pipefail
umask 077

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"
export GIT_OPTIONAL_LOCKS=0
if [[ -n ${SEMGREP_SOURCE_DIR:-} ]]; then
    revision=${SEMGREP_SOURCE_SHA:?Révision d’origine requise}
else
    revision=$(git rev-parse --verify "${1:-HEAD}^{commit}")
fi
image=semgrep/semgrep:1.187.0@sha256:0c8dfa7aa1ca8c50233ec9110e8cd88d139dedd603d56507493f74c6f4b3e062
report_root=${SEMGREP_RESULTS_DIR:-"$root/semgrep/results"}
mkdir -p "$report_root"
report=$(mktemp -d "$report_root/$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX")
snapshot=$(mktemp -d)
trap 'rm -rf -- "$snapshot"' EXIT
printf 'Rapports Semgrep : %s\n' "$report"
printf '%s\n' "$revision" > "$report/git-revision.txt"
git status --short --branch > "$report/git-state.txt"
cp semgrep/rules.lock "$report/"

# Match the SonarQube roots and image exclusion against the exact Git tree.
roots=(src/main src/test client internal_site pom.xml Dockerfile compose.yaml sonarqube/compose.yml)
files=()
if [[ -n ${SEMGREP_SOURCE_DIR:-} ]]; then
    while IFS= read -r -d '' path; do
        [[ "$path" == client/images/* ]] || files+=("$path")
    done < <(cd "$SEMGREP_SOURCE_DIR" && find "${roots[@]}" -type f -print0 | sort -z)
    (cd "$SEMGREP_SOURCE_DIR" && tar -cf - -- "${files[@]}") | tar -xf - -C "$snapshot"
else
    while IFS= read -r -d '' path; do
        [[ "$path" == client/images/* ]] || files+=("$path")
    done < <(git ls-tree -rz --name-only "$revision" -- "${roots[@]}")
    git archive "$revision" -- "${files[@]}" | tar -xf - -C "$snapshot"
fi
test "${#files[@]}" -gt 0
printf '%s\n' "${files[@]}" > "$report/targets.txt"
(cd "$snapshot"; sha256sum -- "${files[@]}") > "$report/source-sha256.txt"

# Only the public, pinned rules are requested over HTTPS.
python3 -B - "$report" <<'PY' 2>&1 | tee "$report/rules-fetch.log"
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha1, sha256
from pathlib import Path
import sys
from urllib.request import urlopen

report = Path(sys.argv[1])
header, *entries = (report / "rules.lock").read_text().splitlines()
commit = header.rsplit(maxsplit=1)[-1]
base_url = f"https://raw.githubusercontent.com/semgrep/semgrep-rules/{commit}/"

def download(entry):
    expected, path = entry.split(maxsplit=1)
    with urlopen(base_url + path, timeout=25) as response:
        data = response.read()
    blob = b"blob " + str(len(data)).encode() + b"\0" + data
    if sha1(blob).hexdigest() != expected:
        raise ValueError(f"Git blob checksum mismatch for {path}")
    destination = report / "rules" / path
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)
    return f"{sha256(data).hexdigest()}  rules/{path}\n"

with ThreadPoolExecutor(max_workers=6) as workers:
    checksums = list(workers.map(download, (e for e in entries if e and not e.startswith("#"))))
(report / "rules-sha256.txt").write_text("".join(checksums))
print(f"Verified {len(checksums)} official rule files at {commit}")
PY

if ! docker image inspect "$image" >/dev/null 2>&1; then
    source "$root/scripts/ci-docker.sh"
    image=$(pull_ci_image "$image")
fi
test "$(docker image inspect --format '{{.Os}}/{{.Architecture}}' "$image")" = linux/amd64
printf '%s\n' "$image" > "$report/image.txt"
container=(docker run --rm --pull never --platform linux/amd64 --network none
    --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges
    --memory 2g --cpus 2 --env HOME=/tmp --entrypoint semgrep)
"${container[@]}" --workdir /source \
    --mount "type=bind,src=$snapshot,dst=/source,readonly" \
    --mount "type=bind,src=$report/rules,dst=/rules,readonly" \
    --mount "type=bind,src=$report,dst=/evidence" \
    "$image" scan --oss-only --metrics off --disable-version-check \
    --no-git-ignore --disable-nosem --jobs 2 --max-memory 1024 --timeout 20 \
    --config /rules --json --output /evidence/report.json \
    --sarif-output /evidence/report.sarif -- "${files[@]}" \
    2>&1 | tee "$report/scan.log"
printf '0\n' > "$report/exit-code.txt"
python3 -B semgrep/report.py "$report"
printf '%s\n' "$report"
