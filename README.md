# Kernal Studio documentation

Documentation written for Kernal Studio, the C64
development environment, as sources of documentation packs (`.ksdoc`). The format is
described in Kernal Studio's decision record `docs/decisions/0030-documentation-packs.md`.

| Document | Identifier | Languages | Content |
|----------|------------|-----------|---------|
| BASIC V2 | `basic-v2` | en, fr | guide and the 76 keywords (tokens, abbreviations, syntax) |
| KernalKompiler | `kernalkompiler` | en, fr | manual of the built-in assembler: language, directives, recipes, error messages |
| C64 memory map | `c64-memory` | en, fr | banking, regions, I/O registers, system variables, vectors |

Copyrighted manuals (Programmer's Reference Guide, Kick Assembler manual) are not here:
each user generates them from their own PDF in Kernal Studio (Settings > Tools >
Documentation).

## Layout

```text
manuals/<id>/
  manual.toml        id, version, credit, title in each language
  <lang>/*.md        prose: headings of level 1-3 start sections, `{#anchor}` sets their anchor
  <lang>/memory.toml memory map (optional)
  <lang>/keywords.toml keywords (optional)
```

Anchors, keyword names and location names are the same in every language: links and the
IDE rely on them. Only the texts are translated.

## Build

```bash
scripts/build.sh
```

builds `dist/<id>.<lang>.ksdoc` and `dist/index.toml` with the `ksdoc` tool of Kernal
Studio (repository next to this one, or `KERNAL_STUDIO=/path`).

`dist/` is versioned on purpose: it is what Kernal Studio installs and downloads. Rebuild
it and commit it with every change of `manuals/`. `index.toml` lists each pack with its
identifier, language, title, version, size and SHA-256, so that the IDE can offer the
packs it lacks and check what it downloads. Kernal Studio's `packaging/linux/install.sh` installs
the packs of `../kernal-studio-docs/dist`; a single pack can also be added from the IDE
(Settings > Tools > Documentation > Import a pack…).

## License

The texts are original works written for Kernal Studio, under the same license as the IDE
(MIT).
