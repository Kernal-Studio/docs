# Introduction {#introduction}

The Commodore 16, the C116 and the Plus/4 (1984) are one family, built around the **TED** (7360 or 8360), a chip that does the video, the sound, the timers and the keyboard input at once. They are not compatible with the C64: no VIC-II, no SID, no CIA, no sprites, a different memory map and other connectors. Their BASIC 3.5 is close to the C128's BASIC 7.0.

## The machines {#machines}

| | C16 | C116 | Plus/4 |
|---|---|---|---|
| RAM | 16 KB | 16 KB | 64 KB |
| Keyboard | full size | rubber keys | full size |
| Built-in programs | none | none | the 3-plus-1: word processor, spreadsheet, database, graphs |
| Serial port, cassette, joysticks | yes | yes | yes |
| User port, RS-232 (6551) | no | no | yes |
| Free for BASIC at start | 12277 bytes | 12277 bytes | 60671 bytes |

All three have:

- the **7501** or **8501** processor, a 6502 with a six-bit port at $00-$01 like the 6510; it runs at 1.77 MHz (PAL) while the TED draws the border, at half that speed while the TED reads the screen ([Clock](#ted-clock));
- the **TED**: 40 × 25 text, bitmaps of 320 × 200 or 160 × 200, 121 colours (16 hues in 8 luminances, black only once), a hardware cursor, flashing characters, three timers, two square-wave voices and a noise ([The TED](#ted));
- the **serial bus** of the 1541 and the other Commodore drives, the **1531 datasette** (its own plug, not the C64's) and two joystick ports with round mini-DIN plugs;
- **BASIC 3.5** with graphics, sound, structured loops, error handling and disk commands ([BASIC 3.5](#basic-35)), and **TEDMON**, a machine-language monitor ([MONITOR](#monitor)).

## Starting up {#starting-up}

The processor starts at the reset vector of the KERNAL ROM, at the top of memory as on the C64. The KERNAL finds the size of the RAM, clears the screen, and starts BASIC, which prints:

```
COMMODORE BASIC V3.5 60671 BYTES FREE
3-PLUS-1 ON KEY F1
```

on a Plus/4, or `12277 BYTES FREE` without the second line on a C16. The screen is white letters… no: black letters on a light background, with a border of the same colour.

## In Kernal Studio {#in-kernal-studio}

- A project becomes a C16 or Plus/4 project in Project ▸ Project settings ▸ Computer. The ROM images are set in Settings ▸ Emulator ▸ C16 and Plus/4 ROMs: the KERNAL (one for PAL, one for NTSC) and BASIC are needed; the two halves of the 3-plus-1 are optional.
- A `.bas` file is a BASIC 3.5 program: coloured and checked as BASIC 3.5, tokenized as the Plus/4 does and loaded at $1001. Breakpoints and steps on its lines work as on the C64, and step over and step out follow its `GOSUB`s.
- Builds define the symbols `C16` or `PLUS4`, and `TED` for both, besides `PAL` or `NTSC`.
- The TED panel decodes the registers: mode, addresses, colours, beam, interrupts, timers and voices. The processor port panel shows the ROM map. The memory view does not colour the C64's zones on these machines: their map is in [Memory](#memory).
- From the PC keyboard: Escape is RUN/STOP, End is HELP and F9 is ESC. The Keyboard panel draws the Plus/4's keys.
- Snapshots, quick slots and rewind work; a VICE snapshot cannot be saved or loaded on these machines.
- Not emulated: the 1551 drive, the 6551 and the user port, the memory expansions of the C16.
