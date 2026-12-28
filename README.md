# Kernal Studio documentation

Documentation written for Kernal Studio, the C64
development environment, as sources of documentation packs (`.ksdoc`). The format is
described in Kernal Studio's decision record `docs/decisions/0048-documentation-packs.md`.

| Document | Identifier | Languages | Content |
|----------|------------|-----------|---------|
| Kernal Studio manual | `kernal-studio` | en, fr | how to use the application, with screenshots |
| BASIC V2 | `basic-v2` | en, fr | guide and the 76 keywords (tokens, abbreviations, syntax) |
| KernalKompiler | `kernalkompiler` | en, fr | manual of the built-in assembler: language, directives, recipes, error messages |
| C64 memory map | `c64-memory` | en, fr | banking, regions, I/O registers, system variables, vectors |
| VIC-II video chip | `vic-ii` | en, fr | registers, memory, display modes, scrolling, sprites, raster interrupts, timing, effects |
| SID sound chip | `sid` | en, fr | voices, waveforms, envelopes, filter, reading the chip, recipes |
| CIA chips | `cia` | en, fr | ports, keyboard and joysticks, timers, interrupts, time of day, recipes |
| KERNAL routines | `kernal` | en, fr | the jump table routine by routine, errors, vectors, recipes |
| C64 peripherals and file formats | `peripherals` | en, fr | 1541 drive and DOS, datasette, PRG/P00/D64/G64/T64/TAP/CRT, cartridge types, keyboard and controllers, serial bus |
| Character sets and codes | `charsets` | en, fr | the two character sets, PETSCII, screen codes, colour codes, key codes |
| Commodore 128 | `c128` | en, fr | C128 mode: memory banks and MMU ($D500/$FF00), 8502 port, keyboard ($D02F), 2 MHz mode ($D030), VDC ($D600), BASIC 7.0 and its 93 keywords |
| Commodore 16 and Plus/4 | `plus4` | en, fr | C16, C116 and Plus/4: memory map, ROM banks ($FF3E/$FF3F, $FDD0), I/O, processor port, TED registers ($FF00), video modes, colours, timers, sound, keyboard, BASIC 3.5 and its 50 keywords |
| 6510 instructions | `6510` | en, fr | registers, addressing modes, every instruction with its opcodes and cycles, illegal opcodes |
| 65C02 instructions | `65c02` | en, fr | what the 65C02 adds or changes (KickAss `.cpu _65c02`) |
| DTV instructions | `dtv` | en, fr | the C64 DTV additions: BRA, SAC, SIR and its registers (KickAss `.cpu dtv`) |
| KickAss directives | `kickass-directives` | en, fr | one line of help per directive, shown on hover in the editor, linked to the KickAss manual |
| 64tass directives | `64tass-directives` | en, fr | one line of help per directive and function, shown on hover in the editor |
| ACME pseudo opcodes | `acme-directives` | en, fr | one line of help per pseudo opcode and function, shown on hover in the editor |

Facts the authors were not sure of are listed in [todo.md](todo.md), to be checked and fixed.

Copyrighted manuals (Programmer's Reference Guide, Kick Assembler manual) are not here:
each user converts their own copy into a pack with an AI assistant and the
`convert-documentation` skill of the Kernal Studio repository
(`.claude/skills/convert-documentation`), then imports it in the IDE (Settings > Tools >
Documentation > Import a pack…). The skill works for any other document too.

## Layout

```text
manuals/<id>/
  manual.toml        id, credit, title in each language
  images/*.png       figures shared by the languages (optional)
  <lang>/images/     figures of a language, such as screenshots (optional)
  <lang>/*.md        prose: headings of level 1-3 start sections, `{#anchor}` sets their anchor
  <lang>/memory.toml memory map (optional)
  <lang>/keywords.toml keywords (optional)
  <lang>/instructions.toml instruction set of a processor (optional)
```

Anchors, keyword names and location names are the same in every language: links and the
IDE rely on them. Only the texts are translated.

Name the language of a code block after its fence so that the IDE colours it like its
editor: ` ```asm ` (KickAss syntax, `//` comments), ` ```64tass `, ` ```acme `, ` ```asm-classic ` (other assemblers and
monitors, `;` comments), ` ```basic `, or ` ```text ` for output, tables and diagrams.

## Manual of Kernal Studio

`manuals/kernal-studio` describes the application. Its pictures are taken by a script, in every
language of its `manual.toml`, with the interface in that language (Linux; needs `xvfb`,
`xdotool`, `bubblewrap`, Python with Pillow, the ROMs named in the `c64.toml` of Kernal Studio, and
the example project [Star Drift](https://github.com/Kernal-Studio/demo-project) in a folder named
`StarDrift` next to this repository, or
`STARDRIFT=/path`):

```bash
scripts/shots.py status          # pages to read again and pictures out of date
scripts/shots.py take --stale    # takes only these pictures
scripts/shots.py reviewed PAGE…  # these pages are up to date
```

`shots.toml` lists the pages, the sources of Kernal Studio they describe, and the pictures with the
steps that lead to them. The procedure is in the `user-manual` skill of Kernal Studio.

## Web site

`scripts/site.sh [id]…` writes manuals (this one by default) as pages of a
[Hugo](https://gohugo.io) site, `../site` or `SITE=/path`, in `content/<lang>/docs/<id>/`. The site
gives their look with the layouts of its type `docs`.

## Build

```bash
scripts/build.sh
```

builds `dist/<id>.<lang>.ksdoc` and `dist/index.toml` with the `ksdoc` tool of Kernal
Studio (repository next to this one, or `KERNAL_STUDIO=/path`).

Versions are `X.Y.Z`: X major (the document rewritten almost entirely), Y minor (content added: a
chapter, a section, memory locations, keywords, instructions), Z correction (typos and
fixes). The build gives them, comparing each pack with the
one in `dist/`: unchanged content keeps its version, a new page (section, location, keyword,
instruction) raises Y, any other change raises Z. Raising X is the author's call: after a
rewrite, write `version = "2"` in `manual.toml` (a floor: the next build gives 2.0.0).
Commit `dist/` with the sources: the IDE compares its packs' versions with `dist/index.toml`
and offers to update the older ones (Settings > Tools > Documentation).

`dist/` is versioned on purpose: it is what Kernal Studio installs and downloads. Rebuild
it and commit it with every change of `manuals/`. `index.toml` lists each pack with its
identifier, language, title, version, size and SHA-256, so that the IDE can offer the
packs it lacks and check what it downloads. Kernal Studio's `packaging/linux/install.sh` installs
the packs of `../docs/dist` (this repository checked out next to it); a single pack can also be added from the IDE
(Settings > Tools > Documentation > Import a pack…).

## License

The texts are original works written for Kernal Studio, under the same license as the IDE
(MIT).
