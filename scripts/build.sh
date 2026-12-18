#!/bin/sh
# Builds the documentation packs of manuals/ into dist/ (with dist/index.toml)
# and checks them. dist/ is versioned: commit it with the sources.
# Needs the Kernal Studio repository, for the ksdoc tool: next to this one
# by default, or set KERNAL_STUDIO=/path/to/it.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
studio=${KERNAL_STUDIO:-"$here/../kernal-studio"}
ksdoc() {
    cargo run --quiet --release --manifest-path "$studio/Cargo.toml" -p c64-docs --bin ksdoc -- "$@"
}
rm -rf "$here/dist"
ksdoc build "$here"/manuals/*/ -o "$here/dist"   # also writes dist/index.toml
ksdoc check "$here"/dist/*.ksdoc
