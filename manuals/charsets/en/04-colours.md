# Colour codes {#colours}

The C64 has a fixed palette of 16 colours, numbered 0-15. The same number selects a colour everywhere: in the colour RAM, in the colour registers of the VIC-II (border, background, sprites) and in the current text colour of the KERNAL. The VIC-II only reads the low 4 bits of these registers.

## The 16 colours {#colour-table}

The PETSCII column gives the code that sets the text colour when printed; the keys type that code.

| Code | Hex | Colour | PETSCII | PETSCII hex | Name | Keys |
|---|---|---|---|---|---|---|
| 0 | $0 | black | 144 | $90 | BLK | CTRL+1 |
| 1 | $1 | white | 5 | $05 | WHT | CTRL+E, CTRL+2 |
| 2 | $2 | red | 28 | $1C | RED | CTRL+3, CTRL+`£` |
| 3 | $3 | cyan | 159 | $9F | CYN | CTRL+4 |
| 4 | $4 | purple | 156 | $9C | PUR | CTRL+5 |
| 5 | $5 | green | 30 | $1E | GRN | CTRL+6, CTRL+`↑` |
| 6 | $6 | blue | 31 | $1F | BLU | CTRL+7, CTRL+`=` |
| 7 | $7 | yellow | 158 | $9E | YEL | CTRL+8 |
| 8 | $8 | orange | 129 | $81 | ORNG | C=+1 |
| 9 | $9 | brown | 149 | $95 | BRN | C=+2 |
| 10 | $A | light red | 150 | $96 | LRED | C=+3 |
| 11 | $B | dark grey | 151 | $97 | GRY1 | C=+4 |
| 12 | $C | grey | 152 | $98 | GRY2 | C=+5 |
| 13 | $D | light green | 153 | $99 | LGRN | C=+6 |
| 14 | $E | light blue | 154 | $9A | LBLU | C=+7 |
| 15 | $F | light grey | 155 | $9B | GRY3 | C=+8 |

The order of the 16 PETSCII codes in the KERNAL (table at `$E8DA`) is the order of the colour numbers: printing one of them stores its index into [`COLOR`](c64-memory#color) (`$0286`), the colour given to the next characters printed. The exact shades vary between VIC-II revisions and between PAL and NTSC machines (see [the palette](vic-ii#palette)).

At reset the KERNAL sets the border ([`$D020`](c64-memory#extcol)) to 14, light blue, the background ([`$D021`](c64-memory#bgcol0)) to 6, blue, and the text colour to 14.

```basic
10 POKE 53280,0:POKE 53281,0:REM BLACK BORDER AND BACKGROUND
20 PRINT CHR$(5);"WHITE TEXT"
```

## Colour RAM {#colour-ram}

The colour RAM gives each screen position its own colour. It is a separate chip of 1024 cells of 4 bits, at [`$D800-$DBFF`](c64-memory#color-ram) for the processor; the first 1000 cells (`$D800-$DBE7`) match the 1000 positions of the screen, in the same order as the screen memory: position `row × 40 + column`.

- Only bits 0-3 exist. When read, bits 4-7 are not defined: mask them with `AND #$0F` before comparing.
- The colour RAM sits in the I/O area: it disappears when `$01` hides the I/O (as when the [character ROM](#character-rom) is switched in).
- The VIC-II reads it through its own 4-bit bus, whatever its bank and the address of the screen: moving the screen with `$D018` does not move the colour RAM.

The screen editor writes the current colour into the colour RAM for every character it prints, and when it clears the screen. A program that writes into the screen memory itself must also write the colour, or the character takes whatever colour the cell held:

```asm
        lda #$01            // screen code of A
        sta $0400 + 12 * 40 + 20
        lda #7              // yellow
        sta $d800 + 12 * 40 + 20
```

In multicolour text mode, bit 3 of a colour RAM cell selects multicolour for that character and bits 0-2 give its colour, so only colours 0-7 are available there (see [multicolour text](vic-ii#multicolor-text)).
