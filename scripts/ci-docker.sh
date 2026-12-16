#!/usr/bin/env bash

docker_hub_mirror() {
    local image=$1
    if [[ "$image" != */* ]]; then
        image="library/$image"
    fi
    printf '%s\n' "mirror.gcr.io/$image"
}

pull_ci_image() {
    local image=$1 mirror
    if docker pull --platform linux/amd64 "$image" >&2; then
        printf '%s\n' "$image"
        return
    fi
    mirror=$(docker_hub_mirror "$image")
    docker pull --platform linux/amd64 "$mirror" >&2 || return
    if [[ "$image" == *@sha256:* ]]; then
        printf '%s\n' "$mirror"
    else
        docker tag "$mirror" "$image" || return
        printf '%s\n' "$image"
    fi
}

build_ci_image() {
    local context=$1 image mirror
    shift
    local -a contexts=()
    while read -r image; do
        mirror=$(docker_hub_mirror "$image")
        contexts+=(--build-context "$image=docker-image://$mirror")
    done < <(awk 'toupper($1) == "FROM" && $2 ~ /@sha256:/ {print $2}' "$context/Dockerfile")
    docker build --platform linux/amd64 --progress=plain "${contexts[@]}" "$@" "$context"
}
