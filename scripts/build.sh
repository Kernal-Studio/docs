#!/bin/sh
# Builds the documentation packs of manuals/ into dist/ (with dist/index.toml)
# and checks them. dist/ is versioned: commit it with the sources.
# Each pack gets a version number: the one it had in dist/ when its content
# did not change, the next one otherwise. The IDE offers to update the
# packs whose number grew.
# Needs the Kernal Studio repository, for the ksdoc tool: next to this one
# by default, or set KERNAL_STUDIO=/path/to/it.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
studio=${KERNAL_STUDIO:-"$here/../kernal-studio"}
ksdoc() {
    cargo run --quiet --release --manifest-path "$studio/Cargo.toml" -p c64-docs --bin ksdoc -- "$@"
}
new="$here/dist.new"
rm -rf "$new"
mkdir -p "$here/dist"
ksdoc build "$here"/manuals/*/ -o "$new" --previous "$here/dist"   # also writes index.toml
ksdoc check "$new"/*.ksdoc
rm -rf "$here/dist"
mv "$new" "$here/dist"
