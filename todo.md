# Facts to check

Points the authors of the packs were not sure of, to check against a real C64, VICE or the
ROM disassembly, then fix in `manuals/` (both languages) and remove from this list. Facts are
taken from sources; text is always written anew (see the README).

## 6510, 65C02, DTV

- `65c02`: BIT timings: the reference used contradicts the pack (the pack is kept, the reference
  looks wrong). Check against a 65C02 datasheet.
- `65c02`: shift and rotate `abs,X` timings are not given by the reference used.
- `dtv`: registers R3-R7. The reference calls them reserved and the pack says so, but VICE was
  seen keeping values written to R3-R6. Check in VICE (x64dtv) or on a DTV.
- `dtv`: timing of `BRA` in normal mode; opcodes `$2B` and `$C7` on the DTV.

## c64-memory

- `C2DDRB` ($DD03): the remark on the RS-232 RTS/DTR lines was written from memory.
- `ADRAY1`/`ADRAY2` ($0003-$0006): the note was written from memory.

## kernal

- `$E544` (clear screen, an entry point of this ROM only): the pack says colour RAM is filled
  with the background colour (`LDA $D021` at `$E4DA`). Not compared with other ROM revisions.
- What OPEN and LOAD return in A after a tape read error is only partly traced; the pack says
  "carry set, check ST bit 4" and gives no code.
- TKSA with no device present: not traced whether it can hang.
- RS-232: CHRIN returning `$0D` when DSR is lost is not documented.

## vic-ii

- Collisions between sprites and background under a closed border: only the sprite-sprite case
  is documented.
- The earliest 6569 chips have fewer luminance levels: written from memory.

## sid

- The packs keep the measured cutoff figures of the project (`docs/fidelity/sid.md`); one
  reference gives an 8580-like formula (30 Hz + 5.8 Hz per step, up to 12 kHz) that was not
  followed. Confirm on a 6581.

## cia

- CIA 2 `$DD00` read-back value after the KERNAL init: probably `$97`, not verified; only the
  output bits are documented.
- State of the TOD clock after a hardware reset: not stated.
- The KERNAL colour-RAM fill on clear screen is not described (unclear across KERNAL revisions).

## peripherals

- Serial bus timings: 200 µs EOI wait, 60 µs EOI acknowledgement, 1 ms acknowledgement of ATN
  and of a byte are from memory. The text stays vague ("a few tens of microseconds").
- Gap after a sector header: "about 9 × `$55`", from the project's code; some references say 8.
- Tape: pulse values `$30`/`$42`/`$56` are the emulator's encoder ("usual values"); the leader
  length (about 10 s) and the pulses between copies (about 80, 79/78 in the code) are
  approximate; the KERNAL adapting its thresholds so that PAL and NTSC tapes load on both
  machines is from memory.
- TAP header: bytes `$0D` (machine) and `$0E` (video standard) are described as "newer files";
  one reference calls `$0D-$0F` reserved. The emulator reads `$0E` for NTSC.
- TAP version 0, byte 0: described as an overflow of unknown length; one reference counts it as
  256 units.
- P00 header: `$00` at `$18` and the REL record length at `$19` may be the other way round.
- T64: entry types other than 0, 1 and 3, and the meaning of the C64 file-type byte (`$82` or 1).
- CRT: hardware ids not emulated (2, 3, 6-9, 11-18, 20, 21) are from memory; byte `$1A` as
  "hardware revision or subtype"; CHIP type 2 as flash.
- Hardware: user port pin letters (C-L port B, M for PA2, B for FLAG, 8 for PC), cassette
  contact letters A-F, the 470 kΩ paddle value, the 1351 entering joystick mode when its right
  button is held at power-on.
- 1541 DOS: `UI` as a warm reset through the NMI vector and `UJ` as a power-on reset;
  `UI-`/`UI+` for VIC-20/C64 bus speed; `M-W` limited to 34 bytes; wording of error 39 and the
  58-character limit of error 32; directory bytes `$1C-$1D` during an `@:` replacement; file-type
  bit 5 marking a replacement in progress; `<` shown for locked files.
- Magic Desk size: "up to 128 KB (some later boards 1 MB)"; the 1 MB comes from the 7-bit bank
  register in the emulator.

## charsets

- SHIFT+RETURN (141) printed with CHROUT: described as a new line like 13; not checked that it
  also ends reverse mode.
- "`GET` receives code 3 only when the KERNAL stop check is turned off": not traced in the ROM.
- RUN/STOP+RESTORE unlocking the case switch: the screen initialisation clears `$0291`, but the
  warm start was not traced to call it.
- How control codes look in quote and insert modes (0-31 → reversed 128-159, 128-159 → reversed
  192-223, DEL reversed only in insert mode): read from the code at `$E716`, not run.

## plus4

- `KEY` numbering: 7 for SHIFT+HELP (F7) and 8 for HELP, from the default texts; not
  traced in the ROM.
- $FEC0-$FEFF for the 1551 drives, and the meaning of $FF1A-$FF1B: not checked (neither
  is emulated).
- `GRAPHIC` reserving $1800-$3FFF: matches the move of BASIC to $4001, the exact start of
  the colour area not traced.
- `SOUND` on a voice already playing waiting for the end of the previous sound, and
  `SCNCLR` taking no argument: not run.

## Known differences

- NTSC clock: the packs give the hardware value, 1,022,727 Hz; the emulator uses VICE's value,
  1,022,730 Hz.
