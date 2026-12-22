# Cartridges {#cartridges}

A cartridge plugs into the expansion port. It can put up to 16 KB of ROM in the C64's address space without any loading, answer in two pages of I/O, and change what it maps at any time by banking. Games, utilities, programming languages and freezers came this way.

## EXROM, GAME and the memory modes {#cartridge-modes}

Two lines of the expansion port, EXROM and GAME, go to the PLA, which decides what the processor sees at each address. Both are pulled up inside the C64: a cartridge pulls one or both low to be mapped. With the processor port at its usual value (`$37`: LORAM, HIRAM and CHAREN at 1), the four combinations give:

| EXROM | GAME | Mode | `$8000-$9FFF` | `$A000-$BFFF` | `$E000-$FFFF` |
|---|---|---|---|---|---|
| high | high | No cartridge | RAM | BASIC ROM | KERNAL ROM |
| low | high | 8K | ROML | BASIC ROM | KERNAL ROM |
| low | low | 16K | ROML | ROMH | KERNAL ROM |
| high | low | Ultimax | ROML | nothing | ROMH |

- **ROML** is the cartridge window at `$8000-$9FFF`, **ROMH** the one at `$A000-$BFFF`, or at `$E000-$FFFF` in Ultimax mode.
- In 8K and 16K modes, the bits LORAM and HIRAM of `$01` still matter: ROML needs both at 1, ROMH at `$A000` needs HIRAM. A program can thus switch the cartridge out and use the RAM under it. Writes to the windows always go to the RAM below.
- The **Ultimax** mode copies the Commodore MAX machine: only `$0000-$0FFF` is RAM, `$1000-$7FFF` and `$A000-$CFFF` are empty (reads give whatever is on the bus), I/O stays at `$D000`, and the cartridge supplies the processor vectors at `$FFFA-$FFFF`. The VIC-II then sees the upper 4 KB of ROMH at `$3000-$3FFF` of each of its banks. Freezers use this mode to take over the machine.

See also [Cartridges](c64-memory#cartridges) in the memory map manual.

## Start-up: the CBM80 signature {#cbm80}

An 8K or 16K cartridge does not replace the KERNAL, so the KERNAL must hand control over. At reset, before anything else, it compares `$8004-$8008` with the bytes `$C3 $C2 $CD $38 $30` ("CBM80" with the letters shifted). If they match, it jumps through the vector at `$8000`:

| Address | Content |
|---|---|
| `$8000-$8001` | Cold start address, jumped to at reset |
| `$8002-$8003` | Warm start address, jumped to when RESTORE is pressed |
| `$8004-$8008` | `$C3 $C2 $CD $38 $30` |
| `$8009` | Code or data of the cartridge |

At the cold start, interrupts are disabled, the stack pointer is `$FF` and decimal mode is off, but nothing else is ready: no CIA, VIC-II or KERNAL variable has been set up. A cartridge that wants the usual environment calls the routines of the normal reset itself (see the [recipe](#recipe-cartridge)).

On an NMI (the RESTORE key, or CIA 2), the KERNAL pushes A, X and Y, then checks the same signature: if it is there, it jumps through `$8002`, with the three registers still on the stack. Without the signature, a cartridge in 8K or 16K mode is visible but never started: BASIC starts as usual.

An Ultimax cartridge needs no signature: its ROMH holds the reset vector at `$FFFC`, and the processor starts there.

## I/O 1 and I/O 2 {#cartridge-io}

The pages `$DE00-$DEFF` (I/O 1) and `$DF00-$DFFF` (I/O 2) belong to the expansion port: an access there pulls the line I/O 1 or I/O 2 low. Banking cartridges put their registers there; some map RAM or a page of ROM in I/O 2. Without a device answering, a read gives the last byte left on the bus, usually one fetched by the VIC-II. The registers are often write-only, and since the address lines are only partly decoded, a register usually answers at every address of its page.

## Generic, 8K, 16K and Ultimax (type 0) {#cart-generic}

No banking and no register: one 8 KB ROM at `$8000`, two at `$8000` and `$A000` (or one 16 KB chip), or for Ultimax an 8 KB ROM at `$E000` (or 4 KB at `$F000`) with an optional one at `$8000`. The mode comes from the EXROM and GAME bytes of the [CRT header](#crt). Most early games and utilities are of this type.

## Action Replay (type 1) {#cart-action-replay}

A freezer: 32 KB of ROM in four banks of 8 KB, 8 KB of RAM, and a freeze button. One register at `$DE00` (mirrored through I/O 1), write-only:

| Bit | Effect |
|---|---|
| 0 | 1: GAME low |
| 1 | 1: EXROM high |
| 2 | 1: switches the cartridge off until the next reset |
| 3-4 | ROM bank, the same in ROML and ROMH |
| 5 | 1: RAM instead of ROM at ROML |
| 6 | 1: ends the freeze (releases NMI) |
| 7 | Unused |

Bits 0-1 thus select 8K (`%00`), 16K (`%01`), off (`%10`) or Ultimax (`%11`). `$DF00-$DFFF` shows the last page of the selected ROM bank, or of the RAM when bit 5 is set. Because the board does not look at the R/W line, a read of `$DE00` also writes the register, with whatever byte is on the bus. At reset the register is 0: 8K mode, bank 0, ROM.

Pressing **freeze** pulls NMI low and switches to Ultimax mode, bank 0: the cartridge's NMI vector at `$FFFA` runs the freezer, which saves the machine's state and shows its menu. NMI stays low until the freezer writes bit 6. In Kernal Studio: Emulator ▸ Cartridge ▸ Freeze, or the toolbar button next to the cartridge one.

## Simons' BASIC (type 4) {#cart-simons-basic}

16 KB of ROM, in 16K mode at reset. Reading any address of `$DE00-$DEFF` switches to 8K mode (ROMH off, the BASIC ROM back at `$A000`); writing there switches back to 16K mode. The extension calls the BASIC ROM routines this way. The register gives no value when read.

## Ocean (type 5) {#cart-ocean}

Games published by Ocean on cartridge, from 128 KB to 512 KB, in banks of 8 KB. Writing to `$DE00` selects the bank with bits 0-5; bit 7 is always set by the games and does no harm. The same bank shows at `$8000` and at `$A000`: the cartridge works in 16K mode, except the 512 KB ones, which use 8K mode. The register is write-only.

## Epyx FastLoad (type 10) {#cart-epyx}

8 KB of ROM at `$8000`, with a trick to vanish: a capacitor keeps the ROM on. Each read of ROML or of `$DE00-$DEFF` discharges it and switches the ROM on (8K mode); after about 512 cycles without such a read, it has charged and the ROM goes off (both lines high), leaving the RAM free. The fast loader's code keeps reading the ROM while it runs. `$DF00-$DFFF` always shows the last page of the ROM, so code there can switch the cartridge back on.

## Magic Desk, Domark, HES Australia (type 19) {#cart-magic-desk}

Up to 128 KB (some later homebrew boards up to 1 MB) in banks of 8 KB at `$8000`, 8K mode. Writing to `$DE00` selects the bank with bits 0-6; bit 7 at 1 switches the cartridge off (both lines high) until the next write with bit 7 at 0, or a reset. The register is write-only.

## EasyFlash (type 32) {#cart-easyflash}

A modern, rewritable cartridge: two flash chips of 512 KB, one for ROML and one for ROMH, in 64 banks of 8 KB each, and 256 bytes of RAM.

| Register | Effect |
|---|---|
| `$DE00` | Bank, 0 to 63, for both chips |
| `$DE02` | Control (see below) |
| `$DF00-$DFFF` | 256 bytes of RAM, kept through a reset |

| Bit of `$DE02` | Effect |
|---|---|
| 0 | GAME: 1 = low, when bit 2 is 1 |
| 1 | EXROM: 1 = low |
| 2 | 0: GAME follows the boot jumper (low: Ultimax at reset); 1: GAME follows bit 0 |
| 7 | LED |

Common values: `$04` cartridge off, `$06` 8K mode, `$07` 16K mode, `$05` Ultimax. At reset, the jumper puts the board in Ultimax mode with bank 0: a boot program at `$E000` in ROMH chooses what to start. Both registers are mirrored through I/O 1 and are write-only.

The flash chips are AM29F040B: in Ultimax mode, writes to ROML and ROMH reach them, and a program can erase and program them with the usual command sequences (unlock writes at `$x555` and `$x2AA`). Kernal Studio does this, and Emulator ▸ Cartridge ▸ Save the cartridge as… writes the result back to a CRT file.

## Magic Desk 16K (type 85) {#cart-magic-desk-16k}

The Magic Desk register on a board with banks of 16 KB: ROML and ROMH come from one bank, in 16K mode. Writing to `$DE00` selects the bank with bits 0-6; bit 7 switches the cartridge off. Used by some large modern games.
