# File formats {#formats}

The files used by emulators and tools to carry C64 programs, disks, tapes and cartridges. Numbers of more than one byte are little-endian (low byte first), except in CRT files, which are big-endian.

| Format | Holds | In Kernal Studio |
|---|---|---|
| [PRG](#prg) | One program | Loaded into memory |
| [P00](#p00) | One file with its C64 name | Not read |
| [D64](#d64) | A 1541 disk, sector by sector | Inserted in drive 8, or programs extracted |
| [G64](#g64) | A 1541 disk, bit by bit as on the surface | Inserted in drive 8, read and written |
| [T64](#t64) | Programs of a tape, as files | Programs extracted, or played as a tape |
| [TAP](#tap) | A tape, pulse by pulse | Played by the datasette (versions 0 and 1), saved as version 1 |
| [CRT](#crt) | A cartridge: its ROMs and hardware type | Plugged into the expansion port |

## PRG {#prg}

A PRG file is a C64 file of type PRG taken off the disk: two bytes of load address, low byte first, then the bytes to load there.

| Offset | Size | Content |
|---|---|---|
| `$00` | 2 | Load address (`$01 $08` for a BASIC program at `$0801`) |
| `$02` | n | Data, loaded from that address up |

`LOAD"name",8` puts a program at the start of BASIC whatever its address; `LOAD"name",8,1` uses the address of the file. A PRG has no end address and no name: the name is the file name of the host.

## P00 {#p00}

P00 files keep one C64 file with its real name, for host systems whose file names are short. The extension gives the type and a number: `.P00` for a PRG, `.S00` for a SEQ, `.U00` for a USR, `.R00` for a REL, the digits counting up when two host names would collide.

| Offset | Size | Content |
|---|---|---|
| `$00` | 8 | Signature: "C64File" followed by `$00` |
| `$08` | 16 | C64 file name in PETSCII, padded with `$00` |
| `$18` | 1 | `$00` |
| `$19` | 1 | Record length of a REL file, otherwise `$00` |
| `$1A` | n | The file itself; for a P00, a whole PRG, load address first |

## D64 {#d64}

A D64 image is the content of every sector of the disk, one after the other: track 1 sector 0, track 1 sector 1… up to the last sector of the last track, 256 bytes each. It holds no GCR, no sync marks and no headers: only what a DOS would read. Some images add one error byte per sector at the end.

| Tracks | Sectors | Size | Size with error bytes |
|---|---|---|---|
| 35 | 683 | 174,848 bytes | 175,531 bytes |
| 40 | 768 | 196,608 bytes | 197,376 bytes |
| 42 | 802 | 205,312 bytes | 206,114 bytes |

The size tells the variant. The offset of a sector is 256 times the number of sectors before it:

| Track | Offset of sector 0 |
|---|---|
| *t* from 1 to 17 | (*t* − 1) × 21 × 256 |
| *t* from 18 to 24 | (357 + (*t* − 18) × 19) × 256 |
| *t* from 25 to 30 | (490 + (*t* − 25) × 18) × 256 |
| *t* from 31 to 42 | (598 + (*t* − 31) × 17) × 256 |

So track 18, sector 0 (the [BAM](#bam)) is at `$16500`, and sector *s* of track *t* is at the offset of sector 0 plus *s* × 256.

Each error byte is the DOS error code that reading the sector would give, written as 1 for no error, 2 for 20, 3 for 21 and so on up to `$0B` for 29. Kernal Studio ignores them: an image with error bytes reads as one without.

## G64 {#g64}

A G64 image keeps the tracks as the head reads them: GCR bits, syncs, gaps, and whatever a copy protection put there, with each track's own length and speed zone.

| Offset | Size | Content |
|---|---|---|
| `$00` | 8 | Signature "GCR-1541" |
| `$08` | 1 | Version: `$00` |
| `$09` | 1 | Number of half-tracks in the tables, usually 84 |
| `$0A` | 2 | Size of the largest track, in bytes (often 7,928) |
| `$0C` | 4 × n | Track offsets: one per half-track, from half-track 2 (track 1) on; 0 when the half-track is empty |
| `$0C + 4 × n` | 4 × n | Speed table: one per half-track |

Each speed entry from 0 to 3 is the speed zone of the whole track (see [disk geometry](#disk-geometry)). A larger value is the offset of a table giving a zone for each byte of the track, for tracks whose density changes inside a turn; Kernal Studio refuses such images.

At each track offset: two bytes give the length of the track in bytes, then the GCR bytes follow, most significant bit first, padded up to the size of the largest track. Entries for half-tracks (odd numbers) are usually 0.

## T64 {#t64}

A T64 archive holds files from a tape, as plain data: no pulses, no blocks. It is closer to a little disk than to a tape.

| Offset | Size | Content |
|---|---|---|
| `$00` | 32 | Signature, starting with "C64" (often "C64 tape image file" padded with `$00`) |
| `$20` | 2 | Version: `$0100` or `$0101` |
| `$22` | 2 | Number of directory entries |
| `$24` | 2 | Number of entries used |
| `$26` | 2 | Unused |
| `$28` | 24 | Name of the tape, padded with spaces |
| `$40` | 32 × n | Directory entries |

| Offset in the entry | Size | Content |
|---|---|---|
| `$00` | 1 | Entry type: 0 free, 1 normal file, 3 memory snapshot (other values are rare) |
| `$01` | 1 | C64 file type, often the 1541 one (`$82` for a PRG) or 1 |
| `$02` | 2 | Start address |
| `$04` | 2 | End address: the address after the last byte |
| `$06` | 2 | Unused |
| `$08` | 4 | Offset of the data in the archive |
| `$0C` | 4 | Unused |
| `$10` | 16 | File name, padded with spaces |

The data of a file is end − start bytes, without a load address. Many archives were made by a converter that writes wrong counts and an end address of `$C3C6` for every file: a reader should trust the data present and the offset of the next file rather than these fields, as Kernal Studio does.

## TAP {#tap}

A TAP image is a tape as the datasette's read line sees it: the length of each pulse, from one falling edge to the next.

| Offset | Size | Content |
|---|---|---|
| `$00` | 12 | Signature "C64-TAPE-RAW" |
| `$0C` | 1 | Version: 0, 1 or 2 |
| `$0D` | 1 | Machine (newer files): 0 C64, 1 VIC-20, 2 C16 or Plus/4 |
| `$0E` | 1 | Video standard (newer files): 0 PAL, 1 NTSC |
| `$0F` | 1 | Reserved |
| `$10` | 4 | Length of the pulse data in bytes |
| `$14` | n | Pulse data |

Older files leave bytes `$0D-$0F` at 0. A pulse byte from 1 to 255 is a length of 8 times that number of cycles. The byte 0 depends on the version:

| Version | Byte `$00` |
|---|---|
| 0 | An overflow: a pulse longer than 255 × 8 cycles, of unknown length (Kernal Studio counts 20,000 cycles) |
| 1 | Followed by three bytes, low first: the exact length in cycles, not divided by 8 |
| 2 | As in version 1, but every value is a half-period: one edge to the next of either direction (C16 and Plus/4 tapes) |

Version 1 is what most tools write; a file made from a real tape records silences and noise with exact lengths. The length field is sometimes wrong: Kernal Studio reads no further than the data present.

## CRT {#crt}

A CRT file holds a cartridge: a 64-byte header naming its hardware type, then one CHIP packet per ROM chip or bank. All numbers are big-endian (high byte first).

| Offset | Size | Content |
|---|---|---|
| `$00` | 16 | Signature "C64 CARTRIDGE" followed by three spaces |
| `$10` | 4 | Length of the header: `$00000040` (some files say `$20`, but the packets still start at `$40`) |
| `$14` | 2 | Version of the format: `$0100` (1.0) |
| `$16` | 2 | Hardware type (see below) |
| `$18` | 1 | EXROM line: 0 = active (low), 1 = inactive |
| `$19` | 1 | GAME line: 0 = active (low), 1 = inactive |
| `$1A` | 1 | Hardware revision or subtype (newer versions), otherwise 0 |
| `$1B` | 5 | Reserved, 0 |
| `$20` | 32 | Name of the cartridge, padded with `$00` |
| `$40` | | CHIP packets |

The EXROM and GAME bytes give the memory mode after a reset. Only the generic type relies on them; the others have their own logic, and Kernal Studio takes their mode from the hardware type.

| EXROM | GAME | Mode |
|---|---|---|
| 0 | 1 | 8K |
| 0 | 0 | 16K |
| 1 | 0 | Ultimax |
| 1 | 1 | Off (the cartridge maps nothing at reset) |

#### Hardware types {#crt-types}

| Id | Cartridge | Emulated |
|---|---|---|
| 0 | Generic (normal) cartridge, 8K, 16K or Ultimax | yes |
| 1 | Action Replay (4.2, 5, 6) | yes |
| 2 | KCS Power Cartridge | |
| 3 | Final Cartridge III | |
| 4 | Simons' BASIC | yes |
| 5 | Ocean | yes |
| 6 | Expert Cartridge | |
| 7 | Fun Play, Power Play | |
| 8 | Super Games | |
| 9 | Atomic Power | |
| 10 | Epyx FastLoad | yes |
| 11 | Westermann Learning | |
| 12 | Rex Utility | |
| 13 | Final Cartridge I | |
| 14 | Magic Formel | |
| 15 | C64 Game System, System 3 | |
| 16 | Warp Speed | |
| 17 | Dinamic | |
| 18 | Zaxxon, Super Zaxxon | |
| 19 | Magic Desk, Domark, HES Australia | yes |
| 20 | Super Snapshot 5 | |
| 21 | Comal-80 | |
| 32 | EasyFlash | yes |
| 85 | Magic Desk 16K | yes |

The list goes on well beyond 85 for less common boards; the [Cartridges](#cartridges) chapter describes the emulated ones.

#### CHIP packets {#crt-chip}

| Offset | Size | Content |
|---|---|---|
| `$00` | 4 | Signature "CHIP" |
| `$04` | 4 | Length of the packet, these 16 bytes included |
| `$08` | 2 | Chip type: 0 ROM, 1 RAM (no data follows), 2 flash ROM |
| `$0A` | 2 | Bank number |
| `$0C` | 2 | Load address: `$8000` (ROML), `$A000` or `$E000` (ROMH) |
| `$0E` | 2 | Size of the data in bytes: usually `$2000` or `$4000` |
| `$10` | n | The data |

A 16 KB chip at `$8000` covers ROML and ROMH together. An Ultimax cartridge of 4 KB loads at `$F000`. The packets follow each other up to the end of the file, in any order of banks.
