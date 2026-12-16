#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
scanner="$RUNNER_TEMP/devsecops-final-trivy"
if [[ ${1:-} != scan ]]; then
(
umask 077
work="$RUNNER_TEMP/devsecops-final-trivy"
mkdir -m 700 "$work"
cd "$work"
asset="trivy_${SCANNER_VERSION}_Linux-64bit.tar.gz"
release="https://github.com/aquasecurity/trivy/releases/download/v$SCANNER_VERSION"
fetch() {
  curl -q --proto '=https' --proto-redir '=https' --tlsv1.2 \
    --fail --silent --show-error --location --retry 3 --max-time 300 --output "$2" "$1"
}
fetch "$release/$asset" "$asset"
fetch "$release/$asset.sigstore.json" "$asset.sigstore.json"
fetch "https://github.com/sigstore/cosign/releases/download/v3.1.6/cosign-linux-amd64" cosign
sha256sum --check <<'CHECKSUMS'
c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6  trivy_0.77.0_Linux-64bit.tar.gz
20d4321d198f3973916ec59be549d0b7459c134cb2286c8d059e85914c30b59e  trivy_0.77.0_Linux-64bit.tar.gz.sigstore.json
318a99ade4156a0c4113aa983b46c0a0830fa7896a096c63121ee47b610a94c6  cosign
CHECKSUMS
chmod 700 cosign
TUF_ROOT="$work/sigstore" ./cosign verify-blob "$asset" --bundle "$asset.sigstore.json" \
  --certificate-oidc-issuer=https://token.actions.githubusercontent.com \
  --certificate-identity "https://github.com/aquasecurity/trivy/.github/workflows/reusable-release.yaml@refs/tags/v$SCANNER_VERSION"
tar -xOf "$asset" trivy > trivy
chmod 700 trivy
test "$(./trivy --cache-dir "$work/cache" --version)" = "Version: $SCANNER_VERSION"
./trivy --cache-dir "$work/cache" --version
)

(
work="$RUNNER_TEMP/devsecops-final-trivy"
"$work/trivy" --config '' --cache-dir "$work/cache" --timeout 25m image \
  --no-progress --download-db-only \
  --db-repository ghcr.io/aquasecurity/trivy-db:2 \
  --db-repository public.ecr.aws/aquasecurity/trivy-db:2
"$work/trivy" --config '' --cache-dir "$work/cache" --timeout 25m image \
  --no-progress --download-java-db-only \
  --java-db-repository ghcr.io/aquasecurity/trivy-java-db:1 \
  --java-db-repository public.ecr.aws/aquasecurity/trivy-java-db:1
)

fi
if [[ ${1:-} == prepare ]]; then
    exit 0
fi

(
umask 077
work=${TRIVY_REPORT_DIR:-"$scanner"}
mkdir -p -m 700 "$work/raw"
cd "${TRIVY_CONTEXT:-$root}"
flags=(--config '' --cache-dir "$scanner/cache" --timeout 10m)
report=(--skip-check-update --ignorefile '' --format json --exit-code 0
  --severity UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL)
if ! "$scanner/trivy" "${flags[@]}" image "${report[@]}" --image-src docker \
  --scanners vuln,secret --image-config-scanners misconfig,secret \
  --pkg-types os,library --list-all-pkgs --offline-scan --secret-config '' \
  --skip-db-update --skip-java-db-update --cache-backend memory --no-progress \
  --output "$work/raw/image.json" "$VULNADO_IMAGE" >"$work/raw/image.log" 2>&1; then
  echo "::error::Technical failure during the image scan"
  exit 2
fi
if ! "$scanner/trivy" "${flags[@]}" config "${report[@]}" \
  --misconfig-scanners dockerfile --include-non-failures \
  --output "$work/raw/dockerfile.json" Dockerfile >"$work/raw/dockerfile.log" 2>&1; then
  echo "::error::Technical failure during the Dockerfile scan"
  exit 2
fi
echo 'Image and Dockerfile scans completed'
)

(
work=${TRIVY_REPORT_DIR:-"$scanner"}
python3 "$root/scripts/trivy-ci-report.py" prepare "$work" "$VULNADO_IMAGE" "$IMAGE_ID" "${TRIVY_SOURCE_REVISION:-$GITHUB_SHA}" "$SCANNER_VERSION" "$scanner/cache"
)

(
umask 077
work=${TRIVY_REPORT_DIR:-"$scanner"}
if ! "$scanner/trivy" --config '' --cache-dir "$scanner/cache" fs \
  --scanners secret --secret-config '' --ignorefile '' --skip-check-update \
  --severity UNKNOWN,LOW,MEDIUM,HIGH,CRITICAL --exit-code 1 --format json \
  --output "$work/raw/publication-check.json" "$work/publish" >"$work/raw/publication-check.log" 2>&1; then
  echo "::error::Sanitized report failed the publication check"
  exit 2
fi
cat "$work/publish/summary.md" >> "$GITHUB_STEP_SUMMARY"
)
