# Banking {#banking}

The 6510 has a small I/O port of its own, at addresses `$00` (data direction) and `$01` (data). Three of its lines choose what the processor sees in the areas `$A000-$BFFF`, `$D000-$DFFF` and `$E000-$FFFF`. Two more lines from the expansion port, `EXROM` and `GAME`, let a cartridge change the map further.

## The processor port {#processor-port}

`$00` sets the direction of each line (1 = output); the KERNAL sets it to `$2F`. `$01` holds the values:

| Bit | Name | Role |
|---|---|---|
| 0 | `LORAM` | 1 = BASIC ROM visible at `$A000-$BFFF` |
| 1 | `HIRAM` | 1 = KERNAL ROM visible at `$E000-$FFFF` |
| 2 | `CHAREN` | 1 = I/O at `$D000-$DFFF`, 0 = character ROM there |
| 3 | | Cassette write line |
| 4 | | Cassette button sense (input, 0 = a button is pressed) |
| 5 | | Cassette motor (0 = motor on) |

The three bits do not act independently. BASIC needs both `LORAM` and `HIRAM` (it calls the KERNAL). When both `LORAM` and `HIRAM` are 0, the `$D000-$DFFF` area is RAM whatever `CHAREN` says.

## Common configurations {#configurations}

Only the three low bits matter; the usual values keep the cassette bits as the KERNAL sets them, hence `$3x`.

| `$01` | `$A000-$BFFF` | `$D000-$DFFF` | `$E000-$FFFF` | Typical use |
|---|---|---|---|---|
| `$37` | BASIC ROM | I/O | KERNAL ROM | Default |
| `$36` | RAM | I/O | KERNAL ROM | Machine code using the KERNAL, 8 KB more RAM |
| `$35` | RAM | I/O | RAM | Games and demos with their own interrupt handlers |
| `$34` | RAM | RAM | RAM | Copying to or from the RAM under the I/O |
| `$33` | BASIC ROM | Character ROM | KERNAL ROM | Reading the character ROM |
| `$32` | RAM | Character ROM | KERNAL ROM | Same, without BASIC |
| `$31` | RAM | Character ROM | RAM | Same, without ROMs |
| `$30` | RAM | RAM | RAM | All RAM |

Points to keep in mind:

- With the KERNAL hidden (`$35`, `$34`, `$30`…), the processor takes its interrupt vectors from the RAM at `$FFFA-$FFFF`: they must be set before interrupts are allowed, or interrupts disabled with `SEI`.
- When the I/O is hidden, the VIC-II, SID and CIAs keep working; only the processor cannot reach their registers. Interrupts should be disabled while the character ROM is visible, since the KERNAL interrupt handler expects the I/O.
- The VIC-II is not affected by `$01`: it always reads RAM, and the character ROM through its own banks.

## Cartridges {#cartridges}

A cartridge pulls `EXROM` and/or `GAME` low to map its ROM:

| `EXROM` | `GAME` | Mode | Effect |
|---|---|---|---|
| 1 | 1 | None | Normal map |
| 0 | 1 | 8 KB | Cartridge ROM (ROML) at `$8000-$9FFF` |
| 0 | 0 | 16 KB | ROML at `$8000-$9FFF`, ROMH at `$A000-$BFFF` |
| 1 | 0 | Ultimax | ROML at `$8000-$9FFF`, ROMH at `$E000-$FFFF`, most of the RAM unmapped |

The exact result also depends on `LORAM` and `HIRAM`. A cartridge at `$8000` starts automatically when the bytes `$8004-$8008` hold `CBM80` (`$C3 $C2 $CD $38 $30`, letters in PETSCII with bit 7 set); the KERNAL then jumps through the cold start vector at `$8000` on reset, and through `$8002` on NMI (RESTORE key). Cartridges can also place registers in the areas I/O1 (`$DE00-$DEFF`) and I/O2 (`$DF00-$DFFF`). In Ultimax mode the VIC-II, too, sees the cartridge ROMH instead of RAM in the last 4 KB of each of its banks.

## VIC-II banks {#vic-banks}

The VIC-II has 14 address lines: it sees 16 KB. The two missing high bits come from CIA 2, port A (`$DD00`), bits 0 and 1, **inverted**:

| Bits 0-1 of `$DD00` | Bank | Addresses | Character ROM seen at |
|---|---|---|---|
| `%11` (3) | 0 | `$0000-$3FFF` | `$1000-$1FFF` |
| `%10` (2) | 1 | `$4000-$7FFF` | none |
| `%01` (1) | 2 | `$8000-$BFFF` | `$9000-$9FFF` |
| `%00` (0) | 3 | `$C000-$FFFF` | none |

In banks 0 and 2, the VIC-II sees the character ROM instead of the RAM at offset `$1000-$1FFF`; the processor still sees RAM there. Bank 0 is the default. The other bits of `$DD00` drive the serial bus and RS-232: change only bits 0-1, and make sure they are outputs in `$DD02`.

```asm
lda $dd00
and #%11111100
ora #%00000010   // bank 1, $4000-$7FFF
sta $dd00
```

## Screen and character pointers {#vic-pointers}

Inside its bank, the VIC-II finds the screen (video matrix) and the character set through `$D018`:

| Bits | Role | Address in the bank |
|---|---|---|
| 4-7 | Screen | value × `$0400` (1 KB steps) |
| 1-3 | Character set | value × `$0800` (2 KB steps) |
| 3 | Bitmap, in bitmap mode | 0 = `$0000`, 1 = `$2000` |

The default value `$15` gives a screen at `$0400` and characters at `$1000` (the uppercase set of the ROM); `$17` selects `$1800`, the lowercase set. The **sprite pointers** are the last 8 bytes of the screen (`$07F8-$07FF` for a screen at `$0400`): sprite *n* takes its 64-byte shape at pointer × 64 within the bank.

The KERNAL screen editor writes through its own variable `HIBASE` (`$0288`), the high byte of the screen address: when moving the screen, update it too if the KERNAL prints text.

## Color RAM {#color-ram}

The color RAM at `$D800-$DBFF` is a separate chip of 1024 **4-bit** cells, wired to the VIC-II directly: it does not move with the VIC-II bank. Each of the 1000 first cells gives the color of a screen character (`$D800` for the top left one). Only the low nibble exists: the high bits read random values, so mask them (`AND #$0F`) when reading. The color RAM is visible to the processor only when the I/O is (`CHAREN` = 1).

| Code | Color | Code | Color |
|---|---|---|---|
| 0 | Black | 8 | Orange |
| 1 | White | 9 | Brown |
| 2 | Red | 10 | Light red |
| 3 | Cyan | 11 | Dark grey |
| 4 | Purple | 12 | Grey |
| 5 | Green | 13 | Light green |
| 6 | Blue | 14 | Light blue |
| 7 | Yellow | 15 | Light grey |
