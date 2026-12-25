#!/bin/sh
# Writes manuals as pages of the Hugo site: site.sh [manual id]...
# (the Kernal Studio manual by default), in every language of their manual.toml.
# The pages go to <content>/<lang>/docs/<id>/, which is replaced each time: correct the
# sources of manuals/, never the pages. The look comes from the layouts of the site.
# SITE=/path/to/the/site if it is not next to this repository, KERNAL_STUDIO=/path likewise.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
studio=${KERNAL_STUDIO:-"$here/../kernal-studio"}
site=${SITE:-"$here/../site"}
[ -f "$site/hugo.toml" ] || { echo "$site is not a Hugo site (set SITE=/path/to/it)" >&2; exit 1; }
[ $# -gt 0 ] || set -- kernal-studio
for id in "$@"; do
    shift
    set -- "$@" "$here/manuals/$id"
done
cargo run --quiet --release --manifest-path "$studio/Cargo.toml" -p c64-docs --bin ksdoc -- \
    hugo "$@" -o "$site/content"
