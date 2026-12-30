#!/usr/bin/env bash
# Downloads the exact compilers and libraries that the results use, and prints the settings to load.
# Usage: eval "$(benchmarks/setup.sh FOLDER)"
# Needs rustup, and does not install clang, wrk, Postgres or GNU time.
set -euo pipefail
mkdir -p "$1"
tools=$(realpath "$1")

fetch() { # URL SHA256 FOLDER
  [ -d "$3" ] && return
  curl -fsSL --retry 3 "$1" -o "$3.download"
  echo "$2  $3.download" | sha256sum --check --quiet >&2
  mkdir -p "$3.new"
  tar -xf "$3.download" -C "$3.new"
  rm "$3.download"
  mv "$3.new" "$3"
}

checkout() { # REPOSITORY COMMIT FOLDER
  [ -d "$3" ] && return
  git init -q "$3.new"
  git -C "$3.new" fetch -q --depth 1 "https://github.com/$1" "$2"
  git -C "$3.new" checkout -q FETCH_HEAD
  mv "$3.new" "$3"
}

rustup toolchain install 1.100.0 --profile minimal >&2
fetch https://github.com/anomalyco/blood/releases/download/v0.0.28/blood-0.0.28-linux-x86_64.tar.gz 6722f48ec0407017595c0539682077132385607710f1657e3766884a6483365b "$tools/blood"
# Rattle has no releases. This is a community build of the official source, commit 3237c14.
fetch https://github.com/mikamika06/rattleup/releases/download/rattle-3237c1496/rattle-x86_64-linux.tar.zst 71fce15c5c67b74e81a5236d9e5d1a3018adb6ad7244cd82bafa6cd810b3d78f "$tools/rattle"
checkout openrattleorg/rattle f78942f8d07d3fc59d7bb6df5e2e10f47fd73b49 "$tools/open-rattle"
checkout omnet-systems/rattle-http 6c23467c26f3a3f2fb08fbca547ec0ecce0e388e "$tools/rattle-http"

cat <<SETTINGS
export RUSTUP_TOOLCHAIN=1.100.0
export PATH="$(dirname "$(find "$tools/blood" -name blood -type f -perm -u+x | head -1)"):\$PATH"
export RATTLE_HOME="$(dirname "$(dirname "$(find "$tools/rattle" -path '*/bin/rattle' | head -1)")")"
export OPEN_RATTLE="$tools/open-rattle"
export RATTLE_HTTP="$tools/rattle-http"
SETTINGS
