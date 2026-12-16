#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
dest=${1:?Répertoire vide de référence requis}
mkdir -- "$dest"
upstream=b1b8d8fd457b17db50c03f0f327838a2588fa6ab
archive="$dest/upstream.tar.gz"
curl --proto '=https' --proto-redir '=https' --retry 2 --max-time 90 -fsSL \
    "https://codeload.github.com/asecurityguru/devsecops-gitlab-dast-with-owasp-zap-repo/tar.gz/$upstream" \
    -o "$archive"
python3 -B - "$archive" "$root/comparaison/w2" "$dest" <<'PY'
import hashlib
from pathlib import Path
import sys
import tarfile

archive, overlay, target = map(Path, sys.argv[1:])
with tarfile.open(archive, "r:gz") as sources:
    prefix = sources.getmembers()[0].name
    for line in (overlay / "source.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        path = Path(name)
        if path.is_absolute() or ".." in path.parts:
            raise SystemExit("Chemin de référence invalide")
        replacement = overlay / path
        if replacement.is_file():
            data = replacement.read_bytes()
        else:
            member = sources.getmember(f"{prefix}/{name}")
            if not member.isfile():
                raise SystemExit(f"Entrée de référence inattendue : {name}")
            data = sources.extractfile(member).read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit(f"Empreinte historique différente : {name}")
        output = target / path
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(data)
archive.unlink()
PY
cp "$root/compose.yaml" "$dest/compose.yaml"
cp "$root/.gitignore" "$dest/.gitignore"
mkdir "$dest/sonarqube"
cp "$root/sonarqube/compose.yml" "$root/sonarqube/sonar-project.properties" "$dest/sonarqube/"
