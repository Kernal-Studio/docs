# Overview {#overview}

The C64 shows text with two built-in character sets of 128 characters each, and every character on the screen also exists in a reversed form. A program meets four kinds of numbers when it deals with text:

| Kind | Range | Where it is used |
|---|---|---|
| [PETSCII codes](#petscii) | 0-255 | `CHR$`, strings, `PRINT`, the KERNAL routines `CHROUT` (`$FFD2`) and `GETIN` (`$FFE4`), the keyboard buffer, files |
| [Screen codes](#screen-codes) | 0-255 | bytes of the screen memory (`$0400` by default), read by the VIC-II |
| [Colour codes](#colours) | 0-15 | colour RAM, colour registers of the VIC-II, current text colour |
| [Key codes](#keyboard-codes) | 0-64 | position of a key in the matrix, as the KERNAL leaves it in `$CB` and `$C5` |

A PETSCII code says what to print or do; the KERNAL screen editor turns it into a screen code, which says which glyph the VIC-II draws. The two numberings differ, which is the usual reason for wrong characters on the screen.

## The two character sets {#two-sets}

| Set | Screen codes 1-26 | Screen codes 65-90 | Selected at power on |
|---|---|---|---|
| Upper case and graphics | `A`-`Z` | graphic characters | yes |
| Lower and upper case | `a`-`z` | `A`-`Z` | no |

The two sets share the digits, the punctuation and most graphic characters (lines, blocks, checkerboards). Apart from the letters, only four screen codes differ: 94, 95, 105 and 122 (see [screen codes](#screen-codes)). The card suits, the circles and the diagonal lines of screen codes 65-90 are therefore missing from the lower case set: they make room for the capitals.

The screen memory holds codes, not pictures. Changing the set redraws everything at once: a screen of capitals becomes a screen of small letters, and graphic characters typed with SHIFT become capitals.

## The character ROM {#character-rom}

The glyphs live in a 4 KB ROM, 8 bytes per character, one byte per row of 8 pixels (bit 7 is the leftmost pixel):

| Offset in the ROM | Content |
|---|---|
| `$0000-$03FF` | Upper case and graphics set, screen codes 0-127 |
| `$0400-$07FF` | The same characters reversed, screen codes 128-255 |
| `$0800-$0BFF` | Lower and upper case set, screen codes 0-127 |
| `$0C00-$0FFF` | The same characters reversed, screen codes 128-255 |

The address of a glyph is `set base + screen code × 8`. The reversed half is a bit-for-bit inverted copy of the normal half, with one exception: the reversed `@` (screen code 128) differs from the inverse of `@` by one pixel, in both sets.

Two chips see this ROM at different addresses:

| Seen by | Address | Condition |
|---|---|---|
| The processor | `$D000-$DFFF` | bit `CHAREN` (bit 2) of [`$01`](c64-memory#r6510) at 0, with `HIRAM` or `LORAM` at 1; the I/O area is then hidden |
| The VIC-II | `$1000-$1FFF` and `$9000-$9FFF` | always, in VIC-II banks 0 and 2 only (see [the character ROM shadow](vic-ii#character-rom)) |

The processor normally sees the I/O chips at `$D000`, so reading the glyphs (to copy them into RAM before changing a few) means switching the ROM in for a moment, with interrupts disabled because the I/O registers are gone meanwhile:

```asm
        sei
        lda $01
        and #%11111011      // CHAREN = 0: character ROM at $D000
        sta $01
        ldx #0
copy:   lda $d000,x         // first 256 bytes of the upper case set
        sta $3000,x
        inx
        bne copy
        lda $01
        ora #%00000100      // I/O back at $D000
        sta $01
        cli
```

A whole set is 2 KB: repeat the loop for the pages `$D100` to `$D7FF` (or `$D800-$DFFF` for the lower case set).

## Choosing the set {#choosing-set}

Bits 1-3 of [`$D018`](c64-memory#vmcsb) give the address of the character set inside the VIC-II bank, in steps of 2 KB. In bank 0 (the default one, `$0000-$3FFF`):

| `$D018` bits 1-3 | Address in bank 0 | What the VIC-II reads |
|---|---|---|
| 2 (`%010`) | `$1000` | ROM, upper case and graphics |
| 3 (`%011`) | `$1800` | ROM, lower and upper case |
| other values | `$0000`, `$0800`, `$2000`… | RAM: a set of the program's own |

The KERNAL writes `$14` into `$D018` at reset: screen at `$0400`, upper case set. Bit 0 does not exist and reads 1, so a `PEEK(53272)` gives 21; with the lower case set it gives 23. Both case switches of the KERNAL only flip bit 1, so they keep working with a screen moved elsewhere, but they cannot reach a set in RAM.

From BASIC: `POKE 53272,23` selects the lower case set, `POKE 53272,21` the upper case set.

## Switching from the keyboard {#switching}

Pressing SHIFT and C= together flips bit 1 of `$D018`, so the user toggles between the two sets. The KERNAL does it in its keyboard routine, when this pair of keys appears (holding them does not toggle again).

Programs control the switch with PETSCII codes, sent with `PRINT CHR$(…)` or `CHROUT`:

| Code | Effect |
|---|---|
| 14 | selects the lower and upper case set |
| 142 | selects the upper case and graphics set |
| 8 | locks the set: SHIFT+C= does nothing |
| 9 | unlocks it: SHIFT+C= toggles again |

The lock is bit 7 of `$0291` (`MODE`): `$80` locked, `$00` free. Codes 14 and 142 change the set even while it is locked; only the keys are blocked. The screen initialisation of the KERNAL, at reset and on RUN/STOP+RESTORE, unlocks the switch and selects the upper case set again.

```basic
10 PRINT CHR$(14);CHR$(8);"Mixed Case, Locked"
```
