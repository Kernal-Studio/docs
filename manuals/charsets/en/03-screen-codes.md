# Screen codes {#screen-codes}

A screen code is the number of a character in the character set: the VIC-II multiplies it by 8 to find the glyph. Each byte of the screen memory (1000 bytes, `$0400-$07E7` by default) holds the screen code of one position, row after row, 40 per row. A program that writes into the screen memory, such as `POKE 1024,1`, uses screen codes; one that prints uses [PETSCII](#petscii).

Codes 0-127 are the characters of the set; codes 128-255 are the same characters reversed (see [reverse characters](#reverse)). The colour of each position lives apart, in the [colour RAM](#colour-ram).

## Screen codes 0 to 63 {#screen-codes-0-63}

The PETSCII column lists the codes that `CHROUT` prints as this screen code (outside reverse mode).

#### Screen codes 0-31

| Code | Hex | Upper case/graphics | Lower/upper case | PETSCII |
|---|---|---|---|---|
| 0 | $00 | `@` | same | 64 |
| 1 | $01 | `A` | `a` | 65 |
| 2 | $02 | `B` | `b` | 66 |
| 3 | $03 | `C` | `c` | 67 |
| 4 | $04 | `D` | `d` | 68 |
| 5 | $05 | `E` | `e` | 69 |
| 6 | $06 | `F` | `f` | 70 |
| 7 | $07 | `G` | `g` | 71 |
| 8 | $08 | `H` | `h` | 72 |
| 9 | $09 | `I` | `i` | 73 |
| 10 | $0A | `J` | `j` | 74 |
| 11 | $0B | `K` | `k` | 75 |
| 12 | $0C | `L` | `l` | 76 |
| 13 | $0D | `M` | `m` | 77 |
| 14 | $0E | `N` | `n` | 78 |
| 15 | $0F | `O` | `o` | 79 |
| 16 | $10 | `P` | `p` | 80 |
| 17 | $11 | `Q` | `q` | 81 |
| 18 | $12 | `R` | `r` | 82 |
| 19 | $13 | `S` | `s` | 83 |
| 20 | $14 | `T` | `t` | 84 |
| 21 | $15 | `U` | `u` | 85 |
| 22 | $16 | `V` | `v` | 86 |
| 23 | $17 | `W` | `w` | 87 |
| 24 | $18 | `X` | `x` | 88 |
| 25 | $19 | `Y` | `y` | 89 |
| 26 | $1A | `Z` | `z` | 90 |
| 27 | $1B | `[` | same | 91 |
| 28 | $1C | `£` | same | 92 |
| 29 | $1D | `]` | same | 93 |
| 30 | $1E | `↑` | same | 94 |
| 31 | $1F | `←` | same | 95 |

#### Screen codes 32-63

| Code | Hex | Upper case/graphics | Lower/upper case | PETSCII |
|---|---|---|---|---|
| 32 | $20 | space | same | 32 |
| 33 | $21 | `!` | same | 33 |
| 34 | $22 | `"` | same | 34 |
| 35 | $23 | `#` | same | 35 |
| 36 | $24 | `$` | same | 36 |
| 37 | $25 | `%` | same | 37 |
| 38 | $26 | `&` | same | 38 |
| 39 | $27 | `'` | same | 39 |
| 40 | $28 | `(` | same | 40 |
| 41 | $29 | `)` | same | 41 |
| 42 | $2A | `*` | same | 42 |
| 43 | $2B | `+` | same | 43 |
| 44 | $2C | `,` | same | 44 |
| 45 | $2D | `-` | same | 45 |
| 46 | $2E | `.` | same | 46 |
| 47 | $2F | `/` | same | 47 |
| 48 | $30 | `0` | same | 48 |
| 49 | $31 | `1` | same | 49 |
| 50 | $32 | `2` | same | 50 |
| 51 | $33 | `3` | same | 51 |
| 52 | $34 | `4` | same | 52 |
| 53 | $35 | `5` | same | 53 |
| 54 | $36 | `6` | same | 54 |
| 55 | $37 | `7` | same | 55 |
| 56 | $38 | `8` | same | 56 |
| 57 | $39 | `9` | same | 57 |
| 58 | $3A | `:` | same | 58 |
| 59 | $3B | `;` | same | 59 |
| 60 | $3C | `<` | same | 60 |
| 61 | $3D | `=` | same | 61 |
| 62 | $3E | `>` | same | 62 |
| 63 | $3F | `?` | same | 63 |

## Screen codes 64 to 127 {#screen-codes-64-127}

The descriptions follow the 8 × 8 glyph: "line" means 2 pixels thick unless "thin" says 1; "edge" means the border of the character cell, where it meets the next character.

#### Screen codes 64-95

| Code | Hex | Upper case/graphics | Lower/upper case | PETSCII |
|---|---|---|---|---|
| 64 | $40 | horizontal line, middle | same | 96, 192 |
| 65 | $41 | spade | `A` | 97, 193 |
| 66 | $42 | vertical line, middle | `B` | 98, 194 |
| 67 | $43 | horizontal line, middle (as 64) | `C` | 99, 195 |
| 68 | $44 | horizontal line, a little above the middle | `D` | 100, 196 |
| 69 | $45 | horizontal line, high | `E` | 101, 197 |
| 70 | $46 | horizontal line, a little below the middle | `F` | 102, 198 |
| 71 | $47 | vertical line, a little left of the middle | `G` | 103, 199 |
| 72 | $48 | vertical line, a little right of the middle | `H` | 104, 200 |
| 73 | $49 | rounded corner, left to bottom | `I` | 105, 201 |
| 74 | $4A | rounded corner, top to right | `J` | 106, 202 |
| 75 | $4B | rounded corner, top to left | `K` | 107, 203 |
| 76 | $4C | corner along the left and bottom edges | `L` | 108, 204 |
| 77 | $4D | diagonal, top left to bottom right | `M` | 109, 205 |
| 78 | $4E | diagonal, bottom left to top right | `N` | 110, 206 |
| 79 | $4F | corner along the top and left edges | `O` | 111, 207 |
| 80 | $50 | corner along the top and right edges | `P` | 112, 208 |
| 81 | $51 | filled circle | `Q` | 113, 209 |
| 82 | $52 | horizontal line, low | `R` | 114, 210 |
| 83 | $53 | heart | `S` | 115, 211 |
| 84 | $54 | vertical line, left | `T` | 116, 212 |
| 85 | $55 | rounded corner, right to bottom | `U` | 117, 213 |
| 86 | $56 | diagonal cross | `V` | 118, 214 |
| 87 | $57 | circle outline | `W` | 119, 215 |
| 88 | $58 | club | `X` | 120, 216 |
| 89 | $59 | vertical line, right | `Y` | 121, 217 |
| 90 | $5A | diamond | `Z` | 122, 218 |
| 91 | $5B | cross of the middle lines | same | 123, 219 |
| 92 | $5C | checkerboard, left half | same | 124, 220 |
| 93 | $5D | vertical line, middle (as 66) | same | 125, 221 |
| 94 | $5E | π | checkerboard (shifted copy of 102) | 126, 222, 255 |
| 95 | $5F | triangle, upper right half filled | diagonal stripes, falling to the right | 127, 223 |

#### Screen codes 96-127

| Code | Hex | Upper case/graphics | Lower/upper case | PETSCII |
|---|---|---|---|---|
| 96 | $60 | blank (as space) | same | 160, 224 |
| 97 | $61 | left half block | same | 161, 225 |
| 98 | $62 | lower half block | same | 162, 226 |
| 99 | $63 | thin line along the top edge | same | 163, 227 |
| 100 | $64 | thin line along the bottom edge | same | 164, 228 |
| 101 | $65 | line along the left edge | same | 165, 229 |
| 102 | $66 | checkerboard | same | 166, 230 |
| 103 | $67 | line along the right edge | same | 167, 231 |
| 104 | $68 | checkerboard, lower half | same | 168, 232 |
| 105 | $69 | triangle, upper left half filled | diagonal stripes, rising to the right | 169, 233 |
| 106 | $6A | line along the right edge (as 103) | same | 170, 234 |
| 107 | $6B | T junction: vertical middle line with a branch to the right | same | 171, 235 |
| 108 | $6C | lower right quarter block | same | 172, 236 |
| 109 | $6D | corner, top to right | same | 173, 237 |
| 110 | $6E | corner, left to bottom | same | 174, 238 |
| 111 | $6F | thick line along the bottom edge | same | 175, 239 |
| 112 | $70 | corner, right to bottom | same | 176, 240 |
| 113 | $71 | T junction: horizontal middle line with a branch upwards | same | 177, 241 |
| 114 | $72 | T junction: horizontal middle line with a branch downwards | same | 178, 242 |
| 115 | $73 | T junction: vertical middle line with a branch to the left | same | 179, 243 |
| 116 | $74 | line along the left edge (as 101) | same | 180, 244 |
| 117 | $75 | left three eighths block | same | 181, 245 |
| 118 | $76 | right three eighths block | same | 182, 246 |
| 119 | $77 | thick line along the top edge | same | 183, 247 |
| 120 | $78 | upper three eighths block | same | 184, 248 |
| 121 | $79 | lower three eighths block | same | 185, 249 |
| 122 | $7A | corner along the right and bottom edges | check mark | 186, 250 |
| 123 | $7B | lower left quarter block | same | 187, 251 |
| 124 | $7C | upper right quarter block | same | 188, 252 |
| 125 | $7D | corner, top to left | same | 189, 253 |
| 126 | $7E | upper left quarter block | same | 190, 254 |
| 127 | $7F | upper left and lower right quarters filled | same | 191 |

Some graphic characters are drawn twice in the ROM: 64 and 67, 66 and 93 (upper case set only), 101 and 116, 103 and 106. Screen code 96 is blank, like the space (32).

## Reverse characters {#reverse}

Adding 128 to a screen code gives the same character in reverse video: pixels that were set are clear and the other way round. The ROM holds these reversed glyphs as a second half of each set, so reverse video costs nothing to the VIC-II; in a set of the program's own, codes 128-255 can hold 128 other characters.

The screen editor adds 128 itself between the codes `{RVS ON}` (18) and `{RVS OFF}` (146), or up to the next RETURN; the flag is `RVS` (`$C7`).

```asm
        lda #$01 + $80      // reversed A
        sta $0400           // top left corner
```

The cursor of the KERNAL blinks by flipping bit 7 of the screen code under it.

## From PETSCII to screen codes {#petscii-to-screen}

The conversion depends only on the code, not on the selected set:

| PETSCII | Screen code | Rule |
|---|---|---|
| 0-31 | — | control codes: nothing is printed |
| 32-63 | 32-63 | unchanged |
| 64-95 | 0-31 | subtract 64 |
| 96-127 | 64-95 | subtract 32 |
| 128-159 | — | control codes: nothing is printed |
| 160-191 | 96-127 | subtract 64 |
| 192-254 | 64-126 | subtract 128 |
| 255 | 94 | same character as 126 |

The screen editor works this way, then adds 128 in reverse mode. A routine that does the same, for a program writing to the screen memory itself:

```asm
// In: A = PETSCII code.
// Out: C = 0 and A = screen code, or C = 1 for a control code.
petscii_to_screen:
        cmp #$20
        bcc control         // 0-31
        cmp #$40
        bcc done            // 32-63: unchanged
        cmp #$60
        bcc minus64         // 64-95
        cmp #$80
        bcc minus32         // 96-127
        cmp #$a0
        bcc control         // 128-159
        cmp #$c0
        bcc minus64         // 160-191
        cmp #$ff
        beq pi              // 255
        and #$7f            // 192-254: minus 128
        clc
        rts
minus32:
        sec
        sbc #$20
        clc
        rts
minus64:
        sec
        sbc #$40
done:   clc
        rts
pi:     lda #$5e
        clc
        rts
control:
        sec
        rts
```

The other way round, screen codes 64-95 and 96-126 each have two PETSCII codes: 96-127 or 192-223, and 160-190 or 224-254; 94 has a third one, 255. The keyboard gives 192-223 (with SHIFT) and 160-191 (with C=).

## Encodings in the assembler {#assembler-encodings}

In KickAss and in KernalKompiler, the built-in assembler, the directive [`.encoding`](kernalkompiler#encoding) chooses how `.text` turns the characters of a string into bytes. Both assemblers give the same bytes. The default is `screencode_mixed`.

| Encoding | Bytes for | Letters typed in lower case show as |
|---|---|---|
| `screencode_mixed` | the screen memory, lower and upper case set | small letters |
| `screencode_upper` | the screen memory, upper case and graphics set | graphic characters (screen codes 97-122) |
| `petscii_mixed` | `CHROUT`, lower and upper case set | small letters |
| `petscii_upper` | `CHROUT`, upper case and graphics set | graphic characters (PETSCII 97-122) |
| `ascii` | other machines: the bytes of the source unchanged | — |

What `.text` writes, by character of the source:

| Source | `screencode_mixed` | `screencode_upper` | `petscii_mixed` | `petscii_upper` |
|---|---|---|---|---|
| `a`-`z` | 1-26 | 97-122 | 65-90 | 97-122 |
| `A`-`Z` | 65-90 | 1-26 | 193-218 | 65-90 |
| `@` `[` `]` | 0, 27, 29 | 0, 27, 29 | 64, 91, 93 | 64, 91, 93 |
| `£` | 28 | 28 | 92 | 92 |
| space to `?` (digits, punctuation) | unchanged (32-63) | unchanged (32-63) | unchanged (32-63) | unchanged (32-63) |
| `^` `_` | 94, 95 | 94, 95 | 94, 95 | 94, 95 |

The grave accent and `{` `|` `}` `~` also keep their ASCII codes (96, 123-126), which show graphic characters; as a screen code, 96 is a blank. `^` and `_` print `↑` and `←` with a PETSCII encoding, but give graphic characters as screen codes: write `.byte 30` and `.byte 31` for the arrows there.

The same word in each encoding:

| Encoding | Bytes of `"Hello"` |
|---|---|
| `screencode_mixed` | $48 $05 $0C $0C $0F |
| `screencode_upper` | $08 $65 $6C $6C $6F |
| `petscii_mixed` | $C8 $45 $4C $4C $4F |
| `petscii_upper` | $48 $65 $6C $6C $6F |
| `ascii` | $48 $65 $6C $6C $6F |

```asm
        .encoding "screencode_upper"
msg:    .text "HELLO"               // 8 5 12 12 15
        ldx #4
loop:   lda msg,x
        sta $0400,x
        dex
        bpl loop
```

With the upper case set (the one at power on), write texts in capitals with a `_upper` encoding. With `_mixed` encodings, use both cases as in ASCII and select the lower case set first (PETSCII 14, or `$D018`, see [choosing the set](#choosing-set)).
