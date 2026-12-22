# Memory access {#memory-access}

The VIC-II reads memory by itself, without the processor. Its view of memory differs from the processor's in three ways:

- it has 14 address lines and sees only **16 KB** at a time, a bank chosen by CIA 2;
- it ignores the processor port `$01`: it always reads **RAM**, even under the BASIC and KERNAL ROMs and under the I/O area;
- in two of the four banks it sees the **character ROM** instead of 4 KB of RAM.

The colour RAM is the exception to all three: it has its own data lines to the VIC-II and is always at the same place (see [Colour RAM](#color-ram)).

## The four banks {#banks}

Bits 0 and 1 of CIA 2 port A (`$DD00`, [`CI2PRA`](c64-memory#ci2pra)) give the two high address bits of the VIC-II, **inverted**:

| Bits 0-1 of `$DD00` | Bank | Addresses | Character ROM seen at |
|---|---|---|---|
| `%11` | 0 | `$0000-$3FFF` | `$1000-$1FFF` |
| `%10` | 1 | `$4000-$7FFF` | none |
| `%01` | 2 | `$8000-$BFFF` | `$9000-$9FFF` |
| `%00` | 3 | `$C000-$FFFF` | none |

Bank 0 is the default. The other bits of `$DD00` belong to the serial bus and RS-232, so change only bits 0-1, with a read-modify-write:

```asm
lda $dd00
and #%11111100
ora #%00000010      // bank 1: $4000-$7FFF
sta $dd00
```

Choosing a bank:

- **Bank 0** holds the zero page, the stack, the system area and the default screen at `$0400`. Its free RAM is short, and `$1000-$1FFF` cannot hold graphics of your own.
- **Bank 1** is plain RAM, all 16 KB usable, but has no character ROM: a text screen needs a character set copied there.
- **Bank 2** has the ROM characters at `$9000` and the BASIC ROM over `$A000-$BFFF`, which the VIC-II does not see: graphics can live in the RAM under BASIC.
- **Bank 3** covers `$C000-$FFFF`: the VIC-II reads the RAM under the I/O area and under the KERNAL, a good place for a bitmap at `$E000` while the processor keeps the KERNAL visible. Graphics there are written by the processor normally (writes always reach the RAM) but read back only with the ROM banked out.

See also [VIC-II banks](c64-memory#vic-banks) in the memory map.

## Screen, character set and bitmap pointers {#pointers}

Inside the bank, `$D018` ([`VMCSB`](c64-memory#vmcsb)) places the screen and the character set or bitmap. All addresses are offsets from the start of the bank.

| Bits of `$D018` | Points to | Step | Possible offsets |
|---|---|---|---|
| 4-7 | Screen (video matrix) | 1 KB | `$0000`, `$0400`… `$3C00` |
| 1-3 | Character set | 2 KB | `$0000`, `$0800`… `$3800` |
| 3 | Bitmap, in bitmap mode | 8 KB | `$0000` or `$2000` |
| 0 | unused, reads 1 | | |

Value of `$D018` = (screen offset / `$0400`) × 16 + (character offset / `$0800`) × 2. The default, read back as `$15`, gives a screen at `$0400` and characters at `$1000`, the ROM upper case and graphics set; `$17` gives `$1800`, the lower case set.

The **screen** uses 1000 bytes (40 × 25), one per character position, read row by row. The last 8 bytes of its kilobyte (offset `$3F8-$3FF`) are the [sprite pointers](#sprite-pointers); the 16 bytes in between are unused.

A **character set** is 2 KB: 256 characters of 8 bytes, one byte per pixel row, top row first, bit 7 on the left. In [extended background mode](#extended-background-mode) only the first 64 characters are used.

In bitmap mode bits 1-2 are ignored: only bit 3 counts, and the bitmap fills 8 KB at the start or in the middle of the bank. In banks 0 and 2 a bitmap at `$0000` would cross the character ROM shadow; use `$2000` there.

## The character ROM shadow {#character-rom}

In banks 0 and 2, offsets `$1000-$1FFF` of the bank read the 4 KB character ROM, whatever the RAM holds there:

| Offset in the bank | Character set |
|---|---|
| `$1000-$17FF` | Upper case and graphics (`$D018` bits 1-3 = 2) |
| `$1800-$1FFF` | Upper and lower case (`$D018` bits 1-3 = 3) |

Each set has 128 characters followed by their reversed copies: the reverse video of the KERNAL is just another character code, with bit 7 set.

Consequences:

- in these banks no screen, character set, bitmap or sprite of your own can be placed at `$1000-$1FFF` (or `$9000-$9FFF`): the VIC-II would show the ROM;
- the RAM there is still fine for code and data, since the processor sees RAM;
- a modified character set needs a copy in RAM; the processor reads the ROM at `$D000-$DFFF` with `CHAREN` cleared in `$01` (see [Banking](c64-memory#banking)), interrupts disabled during the copy.

## Colour RAM {#color-ram}

The colour RAM at `$D800-$DBFF` is a separate 1 KB × 4-bit memory, read by the VIC-II on dedicated lines at the same time as the screen byte. It does not move with the bank or with `$D018`: whatever the screen address, colour RAM cell `$D800` + n goes with screen position n.

Only the low 4 bits exist; the high bits read as noise and must be masked. The colour RAM serves the text modes (colour of each character) and the multicolour bitmap mode (colour of bit pair `%11`); the hires bitmap ignores it. See [Color RAM](c64-memory#color-ram) in the memory map.
