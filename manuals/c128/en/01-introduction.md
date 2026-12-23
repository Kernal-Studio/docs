# Introduction {#introduction}

The Commodore 128 (1985) holds three computers in one case: a C128 with its own BASIC 7.0, a complete Commodore 64, and a Z80 for CP/M. This document is about the **C128 mode**: what it adds to the C64 and where its registers are. The C64 mode is a C64; the C64 documents apply to it unchanged.

What the C128 mode adds:

- the **8502** processor, a 6510 that can also run at 2 MHz ([2 MHz mode](#fast-mode));
- **128 KB of RAM** in two banks, chosen by the **MMU** together with the ROMs and the I/O ([Memory banks](#memory-banks));
- **BASIC 7.0**, with about 90 more keywords: structured loops, graphics, sprites, sound, disk commands, error trapping ([BASIC 7.0](#basic-7), [Keywords](#keywords));
- the **VDC**, a second video chip for an 80-column screen in colour, with its own 16 KB of RAM ([The VDC](#vdc));
- a larger **keyboard**: numeric keypad, ESC, TAB, ALT, HELP, LINE FEED, NO SCROLL and four cursor keys on the top row ([Keyboard](#keyboard));
- the **VIC-IIe**, a VIC-II with two more registers ($D02F and $D030).

## Starting up {#starting-up}

At power on the C128 starts in C128 mode, unless the Commodore key is held down or a C64 cartridge is plugged in: then it starts as a C64. From BASIC 7.0, `GO64` switches to the C64 mode; only a reset leaves it.

The 8502 starts at the reset vector as on the C64. The C128 KERNAL clears the MMU, finds out whether a disk can boot, then starts BASIC 7.0, which shows `BASIC V7.0 122365 BYTES FREE` on the 40-column screen. The 40/80 DISPLAY key, read at reset, chooses which screen the editor uses first. `ESC` then `X` switches between them later.

## In Kernal Studio {#in-kernal-studio}

- A project becomes a C128 project in Project ▸ Project settings ▸ Computer. The four ROM images of the C128 (KERNAL, BASIC low, BASIC high, character set) are set in Settings ▸ Emulator ▸ C128 ROMs.
- A `.bas` file of a C128 project is a BASIC 7.0 program: coloured and checked as BASIC 7.0, tokenized as the C128 does and loaded at $1C01. Step over and step out follow its `GOSUB`s.
- The memory view shows RAM bank 0 or 1, and Go to accepts a bank: `1:$4000`.
- The 80-column screen is a panel of its own, next to the 40-column one.
- The Keyboard panel draws the top row and the keypad of the C128; CAPS LOCK and 40/80 DISPLAY stay down until clicked again. From the PC keyboard: Alt is ALT, End is HELP, F9 is ESC and Page Down is NO SCROLL.
- Not emulated: the Z80 and CP/M, the 1571 drive (a 1541 is plugged in).
