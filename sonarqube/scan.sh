#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"
export GIT_OPTIONAL_LOCKS=0
state=${SONAR_STATE_DIR:-"$HOME/.local/state/devsecops-final-sonarqube"}
compiler=maven:3.9.13-eclipse-temurin-8-noble
scanner=sonarsource/sonar-scanner-cli:12.5.0.4351_8.5.0
project_network=${SONAR_DOCKER_NETWORK:-devsecops-final-sonarqube_default}
export SONAR_HOST_URL=${SONAR_HOST_URL:-http://sonarqube:9000}

if [[ -z ${SONAR_TOKEN:-} ]]; then
    [[ $(stat -c %a "$state") == 700 && $(stat -c %a "$state/analysis-token") == 600 ]]
    SONAR_TOKEN=$(<"$state/analysis-token")
fi
export SONAR_TOKEN

umask 077
mkdir -p sonarqube/results
results=$(mktemp -d "$root/sonarqube/results/$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX")
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
owner="$(id -u):$(id -g)"
git_directory=$(git rev-parse --absolute-git-dir)

source_hashes() {
    find src client internal_site -type f -print0 |
        sort -z | xargs -0 sha256sum
    sha256sum pom.xml Dockerfile compose.yaml .gitignore \
        sonarqube/compose.yml sonarqube/sonar-project.properties sonarqube/scan.sh sonarqube/api.py
}

{
    git rev-parse HEAD
    git status --short --branch
} > "$results/git-state.txt"
source_hashes > "$results/source-sha256.txt"
cp sonarqube/sonar-project.properties "$results/"
mkdir -p "$work/source/sonarqube"
cp -R src client internal_site pom.xml Dockerfile compose.yaml .gitignore "$work/source/"
cp sonarqube/compose.yml sonarqube/sonar-project.properties "$work/source/sonarqube/"
docker image inspect --format '{{index .RepoTags 0}} {{index .RepoDigests 0}}' \
    "$scanner" > "$results/images.txt"
printf 'Rapports locaux : %s\n' "$results"

mounts=()
if [[ -n ${SONAR_BUILD_DIR:-} ]]; then
    build=$(realpath -- "$SONAR_BUILD_DIR")
    jdk=$(realpath -- "${SONAR_JDK_HOME:?JDK 8 required for the prepared build}")
    test -d "$build/target/classes"
    test -d "$build/target/test-classes"
    test -d "$build/target/surefire-reports"
    test -d "$build/libraries"
    test -d "$build/test-libraries"
    test -x "$jdk/bin/java"
    mounts=(--mount "type=bind,source=$build,target=/work/build,readonly"
        --mount "type=bind,source=$jdk,target=/work/jdk8,readonly")
else
    docker image inspect --format '{{index .RepoTags 0}} {{index .RepoDigests 0}}'         "$compiler" >> "$results/images.txt"
    docker run --rm --pull never --user "$owner" \
        --mount "type=bind,source=$work/source,target=/source,readonly" \
        --mount "type=bind,source=$work,target=/work" \
        --env MAVEN_CONFIG=/work/m2 \
        "$compiler" bash -euc '
            mkdir -p /work/build
            cd /work/build
            cp -R /source/pom.xml /source/src .
            cp -a "$JAVA_HOME" /work/jdk8
            mvn -version
            mvn -B -ntp -Dmaven.repo.local=/work/m2/repository clean package \
                org.apache.maven.plugins:maven-dependency-plugin:3.8.1:copy-dependencies \
                -DincludeScope=runtime -DoutputDirectory=/work/build/libraries
            mvn -B -ntp -Dmaven.repo.local=/work/m2/repository \
                org.apache.maven.plugins:maven-dependency-plugin:3.8.1:copy-dependencies \
                -DincludeScope=test -DoutputDirectory=/work/build/test-libraries
        ' 2>&1 | tee "$results/maven.log"
fi

mkdir "$work/scan" "$work/scanner-home"
docker run --rm --pull never --user "$owner" --network "$project_network" \
    --workdir /usr/src --entrypoint sonar-scanner \
    --mount "type=bind,source=$work/source,target=/usr/src" \
    --mount "type=bind,source=$git_directory,target=/usr/src/.git,readonly" \
    --mount "type=bind,source=$work,target=/work" \
    --mount "type=bind,source=$results,target=/evidence" \
    "${mounts[@]}" \
    --env SONAR_HOST_URL --env SONAR_TOKEN --env SONAR_USER_HOME=/work/scanner-home \
    "$scanner" \
    -Dproject.settings=/usr/src/sonarqube/sonar-project.properties \
    -Dsonar.working.directory=/work/scan \
    -Dsonar.scanner.metadataFilePath=/evidence/report-task.txt \
    2>&1 | tee "$results/scanner.log"

source_hashes | diff -u "$results/source-sha256.txt" -
python3 -B sonarqube/api.py export "$results"
