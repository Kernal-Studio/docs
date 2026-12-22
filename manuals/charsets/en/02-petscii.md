# PETSCII codes {#petscii}

PETSCII is the character code of Commodore machines. It looks like ASCII for the space, the digits and the punctuation (codes 32-63) and for the capitals (65-90 in the upper case set), and then goes its own way: no lower case letters at 97-122, graphic characters instead, and control codes in two blocks, 0-31 and 128-159.

A PETSCII code is what `CHR$` and `ASC` handle, what [`PRINT`](basic-v2#printing) and the KERNAL routine `CHROUT` (`$FFD2`) send to the screen, and what [`GET`](basic-v2#keyboard-input) and `GETIN` (`$FFE4`) return for a key. When the target is the screen, the screen editor of the KERNAL either acts on a control code or converts the code into a [screen code](#screen-codes) and writes it at the cursor.

What a printable code shows depends on the [selected set](#two-sets). In the lower and upper case set the case is the opposite of ASCII: codes 65-90 print small letters, codes 97-122 and 193-218 print capitals.

## Control codes {#control-codes}

These codes print nothing; the screen editor acts on some of them and ignores the others. The names are those commonly used in listings, such as `{CLR}`. The keys column lists every key combination whose KERNAL table gives the code. Typed while the editor waits for input, these keys act like the printed codes, except in [quote mode](#quote-mode).

#### Codes 0-31

| Dec | Hex | Name | Effect when printed | Keys |
|---|---|---|---|---|
| 0 | $00 | — | none | CTRL+`@` |
| 1 | $01 | — | none | CTRL+A |
| 2 | $02 | — | none | CTRL+B |
| 3 | $03 | STOP | nothing on the screen; code of RUN/STOP | RUN/STOP, CTRL+C |
| 4 | $04 | — | none | CTRL+D |
| 5 | $05 | WHT | text colour white | CTRL+E, CTRL+2 |
| 6 | $06 | — | none | CTRL+F, CTRL+`←` |
| 7 | $07 | — | none | CTRL+G |
| 8 | $08 | — | locks the SHIFT+C= switch | CTRL+H |
| 9 | $09 | — | unlocks the SHIFT+C= switch | CTRL+I |
| 10 | $0A | — | none | CTRL+J |
| 11 | $0B | — | none | CTRL+K |
| 12 | $0C | — | none | CTRL+L |
| 13 | $0D | RETURN | new line; ends reverse, quote and insert modes | RETURN, CTRL+M |
| 14 | $0E | — | lower/upper case set | CTRL+N |
| 15 | $0F | — | none | CTRL+O |
| 16 | $10 | — | none | CTRL+P |
| 17 | $11 | CRSR DOWN | cursor down | CRSR ↑↓, CTRL+Q |
| 18 | $12 | RVS ON | reverse on | CTRL+R, CTRL+9 |
| 19 | $13 | HOME | cursor to the top left corner | CLR/HOME, CTRL+S |
| 20 | $14 | DEL | deletes the character left of the cursor | INST/DEL, CTRL+T |
| 21 | $15 | — | none | CTRL+U |
| 22 | $16 | — | none | CTRL+V |
| 23 | $17 | — | none | CTRL+W |
| 24 | $18 | — | none | CTRL+X |
| 25 | $19 | — | none | CTRL+Y |
| 26 | $1A | — | none | CTRL+Z |
| 27 | $1B | — | none | CTRL+`:` |
| 28 | $1C | RED | text colour red | CTRL+3, CTRL+`£` |
| 29 | $1D | CRSR RIGHT | cursor right | CRSR ←→, CTRL+`;` |
| 30 | $1E | GRN | text colour green | CTRL+6, CTRL+`↑` |
| 31 | $1F | BLU | text colour blue | CTRL+7, CTRL+`=` |

#### Codes 128-159

| Dec | Hex | Name | Effect when printed | Keys |
|---|---|---|---|---|
| 128 | $80 | — | none | — |
| 129 | $81 | ORNG | text colour orange | C=+1 |
| 130 | $82 | — | none | — |
| 131 | $83 | — | nothing on the screen; code of SHIFT+RUN/STOP | SHIFT+RUN/STOP, C=+RUN/STOP |
| 132 | $84 | — | none | — |
| 133 | $85 | F1 | nothing on the screen; function key | F1 |
| 134 | $86 | F3 | nothing on the screen; function key | F3 |
| 135 | $87 | F5 | nothing on the screen; function key | F5 |
| 136 | $88 | F7 | nothing on the screen; function key | F7 |
| 137 | $89 | F2 | nothing on the screen; function key | SHIFT+F1, C=+F1 |
| 138 | $8A | F4 | nothing on the screen; function key | SHIFT+F3, C=+F3 |
| 139 | $8B | F6 | nothing on the screen; function key | SHIFT+F5, C=+F5 |
| 140 | $8C | F8 | nothing on the screen; function key | SHIFT+F7, C=+F7 |
| 141 | $8D | SHIFT RETURN | new line, like 13 | SHIFT+RETURN, C=+RETURN |
| 142 | $8E | — | upper case/graphics set | — |
| 143 | $8F | — | none | — |
| 144 | $90 | BLK | text colour black | CTRL+1 |
| 145 | $91 | CRSR UP | cursor up | SHIFT+CRSR ↑↓, C=+CRSR ↑↓ |
| 146 | $92 | RVS OFF | reverse off | CTRL+0 |
| 147 | $93 | CLR | clears the screen, cursor to the top left corner | SHIFT+CLR/HOME, C=+CLR/HOME |
| 148 | $94 | INST | inserts a space at the cursor | SHIFT+INST/DEL, C=+INST/DEL |
| 149 | $95 | BRN | text colour brown | C=+2 |
| 150 | $96 | LRED | text colour light red | C=+3 |
| 151 | $97 | GRY1 | text colour dark grey | C=+4 |
| 152 | $98 | GRY2 | text colour grey | C=+5 |
| 153 | $99 | LGRN | text colour light green | C=+6 |
| 154 | $9A | LBLU | text colour light blue | C=+7 |
| 155 | $9B | GRY3 | text colour light grey | C=+8 |
| 156 | $9C | PUR | text colour purple | CTRL+5 |
| 157 | $9D | CRSR LEFT | cursor left | SHIFT+CRSR ←→, C=+CRSR ←→ |
| 158 | $9E | YEL | text colour yellow | CTRL+8 |
| 159 | $9F | CYN | text colour cyan | CTRL+4 |

Notes:

- RUN/STOP (3) and SHIFT+RUN/STOP (131) mostly act before reaching the buffer: BASIC stops the program, and in direct mode the editor types `LOAD` and `RUN` for SHIFT+RUN/STOP. `GET` receives code 3 only when the stop check of the KERNAL is turned off.
- The colour codes are described in [colour codes](#colours).
- Codes 8, 9, 14 and 142 are described in [switching from the keyboard](#switching).
- Codes with no effect still go through `CHROUT`: a printer or a file receives them unchanged.

## Quote and insert modes {#quote-mode}

To let programs store control codes inside strings, the editor has two modes in which most control codes are shown instead of executed:

- quote mode, after an odd number of `"` on the line, flag `QTSW` (`$D4`);
- insert mode, for as many characters as INST opened spaces, counter `INSRT` (`$D8`).

In these modes a control code appears as a reversed character: codes 0-31 show the reversed screen code 128-159 (the reversed `@`, `A`…), codes 128-159 the reversed screen code 192-223 (reversed graphics). `{CLR}` in a string thus shows as a reversed heart, `{HOME}` as a reversed `S`. RETURN and SHIFT+RETURN always act. DEL still deletes in quote mode, but is shown reversed in insert mode.

## Function keys {#function-keys}

The function keys only return codes; neither BASIC nor the KERNAL gives them a meaning. F2, F4, F6 and F8 are SHIFT with F1, F3, F5 and F7.

| Key | Code | Key | Code |
|---|---|---|---|
| F1 | 133 | F2 | 137 |
| F3 | 134 | F4 | 138 |
| F5 | 135 | F6 | 139 |
| F7 | 136 | F8 | 140 |

```basic
10 GET K$:IF K$="" THEN 10
20 IF K$=CHR$(133) THEN PRINT "F1"
30 GOTO 10
```

## Codes 32 to 127 {#codes-32-127}

The screen code column gives the byte written into the screen memory. The keys column lists the combinations whose KERNAL table gives the code; codes 96-127 come from no key, since SHIFT+letter gives 192-223.

#### Codes 32-63

| Dec | Hex | Screen code | Upper case/graphics | Lower/upper case | Keys |
|---|---|---|---|---|---|
| 32 | $20 | 32 | space | same | SPACE |
| 33 | $21 | 33 | `!` | same | SHIFT+1 |
| 34 | $22 | 34 | `"` | same | SHIFT+2 |
| 35 | $23 | 35 | `#` | same | SHIFT+3 |
| 36 | $24 | 36 | `$` | same | SHIFT+4 |
| 37 | $25 | 37 | `%` | same | SHIFT+5 |
| 38 | $26 | 38 | `&` | same | SHIFT+6 |
| 39 | $27 | 39 | `'` | same | SHIFT+7 |
| 40 | $28 | 40 | `(` | same | SHIFT+8 |
| 41 | $29 | 41 | `)` | same | SHIFT+9, C=+9 |
| 42 | $2A | 42 | `*` | same | `*` |
| 43 | $2B | 43 | `+` | same | `+` |
| 44 | $2C | 44 | `,` | same | `,` |
| 45 | $2D | 45 | `-` | same | `-` |
| 46 | $2E | 46 | `.` | same | `.` |
| 47 | $2F | 47 | `/` | same | `/` |
| 48 | $30 | 48 | `0` | same | 0, SHIFT+0, C=+0 |
| 49 | $31 | 49 | `1` | same | 1 |
| 50 | $32 | 50 | `2` | same | 2 |
| 51 | $33 | 51 | `3` | same | 3 |
| 52 | $34 | 52 | `4` | same | 4 |
| 53 | $35 | 53 | `5` | same | 5 |
| 54 | $36 | 54 | `6` | same | 6 |
| 55 | $37 | 55 | `7` | same | 7 |
| 56 | $38 | 56 | `8` | same | 8 |
| 57 | $39 | 57 | `9` | same | 9 |
| 58 | $3A | 58 | `:` | same | `:` |
| 59 | $3B | 59 | `;` | same | `;` |
| 60 | $3C | 60 | `<` | same | SHIFT+`,`, C=+`,` |
| 61 | $3D | 61 | `=` | same | `=`, SHIFT+`=`, C=+`=` |
| 62 | $3E | 62 | `>` | same | SHIFT+`.`, C=+`.` |
| 63 | $3F | 63 | `?` | same | SHIFT+`/`, C=+`/` |

#### Codes 64-95

| Dec | Hex | Screen code | Upper case/graphics | Lower/upper case | Keys |
|---|---|---|---|---|---|
| 64 | $40 | 0 | `@` | same | `@` |
| 65 | $41 | 1 | `A` | `a` | A |
| 66 | $42 | 2 | `B` | `b` | B |
| 67 | $43 | 3 | `C` | `c` | C |
| 68 | $44 | 4 | `D` | `d` | D |
| 69 | $45 | 5 | `E` | `e` | E |
| 70 | $46 | 6 | `F` | `f` | F |
| 71 | $47 | 7 | `G` | `g` | G |
| 72 | $48 | 8 | `H` | `h` | H |
| 73 | $49 | 9 | `I` | `i` | I |
| 74 | $4A | 10 | `J` | `j` | J |
| 75 | $4B | 11 | `K` | `k` | K |
| 76 | $4C | 12 | `L` | `l` | L |
| 77 | $4D | 13 | `M` | `m` | M |
| 78 | $4E | 14 | `N` | `n` | N |
| 79 | $4F | 15 | `O` | `o` | O |
| 80 | $50 | 16 | `P` | `p` | P |
| 81 | $51 | 17 | `Q` | `q` | Q |
| 82 | $52 | 18 | `R` | `r` | R |
| 83 | $53 | 19 | `S` | `s` | S |
| 84 | $54 | 20 | `T` | `t` | T |
| 85 | $55 | 21 | `U` | `u` | U |
| 86 | $56 | 22 | `V` | `v` | V |
| 87 | $57 | 23 | `W` | `w` | W |
| 88 | $58 | 24 | `X` | `x` | X |
| 89 | $59 | 25 | `Y` | `y` | Y |
| 90 | $5A | 26 | `Z` | `z` | Z |
| 91 | $5B | 27 | `[` | same | SHIFT+`:`, C=+`:` |
| 92 | $5C | 28 | `£` | same | `£` |
| 93 | $5D | 29 | `]` | same | SHIFT+`;`, C=+`;` |
| 94 | $5E | 30 | `↑` | same | `↑` |
| 95 | $5F | 31 | `←` | same | `←`, SHIFT+`←`, C=+`←` |

#### Codes 96-127

| Dec | Hex | Screen code | Upper case/graphics | Lower/upper case | Keys |
|---|---|---|---|---|---|
| 96 | $60 | 64 | horizontal line, middle | same | — |
| 97 | $61 | 65 | spade | `A` | — |
| 98 | $62 | 66 | vertical line, middle | `B` | — |
| 99 | $63 | 67 | horizontal line, middle (as 64) | `C` | — |
| 100 | $64 | 68 | horizontal line, a little above the middle | `D` | — |
| 101 | $65 | 69 | horizontal line, high | `E` | — |
| 102 | $66 | 70 | horizontal line, a little below the middle | `F` | — |
| 103 | $67 | 71 | vertical line, a little left of the middle | `G` | — |
| 104 | $68 | 72 | vertical line, a little right of the middle | `H` | — |
| 105 | $69 | 73 | rounded corner, left to bottom | `I` | — |
| 106 | $6A | 74 | rounded corner, top to right | `J` | — |
| 107 | $6B | 75 | rounded corner, top to left | `K` | — |
| 108 | $6C | 76 | corner along the left and bottom edges | `L` | — |
| 109 | $6D | 77 | diagonal, top left to bottom right | `M` | — |
| 110 | $6E | 78 | diagonal, bottom left to top right | `N` | — |
| 111 | $6F | 79 | corner along the top and left edges | `O` | — |
| 112 | $70 | 80 | corner along the top and right edges | `P` | — |
| 113 | $71 | 81 | filled circle | `Q` | — |
| 114 | $72 | 82 | horizontal line, low | `R` | — |
| 115 | $73 | 83 | heart | `S` | — |
| 116 | $74 | 84 | vertical line, left | `T` | — |
| 117 | $75 | 85 | rounded corner, right to bottom | `U` | — |
| 118 | $76 | 86 | diagonal cross | `V` | — |
| 119 | $77 | 87 | circle outline | `W` | — |
| 120 | $78 | 88 | club | `X` | — |
| 121 | $79 | 89 | vertical line, right | `Y` | — |
| 122 | $7A | 90 | diamond | `Z` | — |
| 123 | $7B | 91 | cross of the middle lines | same | — |
| 124 | $7C | 92 | checkerboard, left half | same | — |
| 125 | $7D | 93 | vertical line, middle (as 66) | same | — |
| 126 | $7E | 94 | π | checkerboard (shifted copy of 102) | — |
| 127 | $7F | 95 | triangle, upper right half filled | diagonal stripes, falling to the right | — |

## Mirror ranges {#mirror-ranges}

Above 160, several codes print the same character as a lower code:

| Codes | Same characters as | Rule |
|---|---|---|
| 192-223 | 96-127 | subtract 96 |
| 224-254 | 160-190 | subtract 64 |
| 255 | 126 | π, or a checkerboard in the lower case set |

With SHIFT the keyboard gives the upper copy: SHIFT+letter returns 193-218, not 97-122, and SHIFT+`*` returns 192. With C= it gives the lower one, 160-191. No key gives 96-127 or 224-255: a program that tests a key read with `GET` must compare with the code the keyboard gives. Code 160 (SHIFT+SPACE) prints a blank like the space, but its screen code is 96, not 32.

## Codes 160 to 255 {#codes-160-255}

#### Codes 160-191

| Dec | Hex | Screen code | Upper case/graphics | Lower/upper case | Keys |
|---|---|---|---|---|---|
| 160 | $A0 | 96 | blank (as space) | same | SHIFT+SPACE, C=+SPACE |
| 161 | $A1 | 97 | left half block | same | C=+K |
| 162 | $A2 | 98 | lower half block | same | C=+I |
| 163 | $A3 | 99 | thin line along the top edge | same | C=+T |
| 164 | $A4 | 100 | thin line along the bottom edge | same | C=+`@` |
| 165 | $A5 | 101 | line along the left edge | same | C=+G |
| 166 | $A6 | 102 | checkerboard | same | C=+`+` |
| 167 | $A7 | 103 | line along the right edge | same | C=+M |
| 168 | $A8 | 104 | checkerboard, lower half | same | C=+`£` |
| 169 | $A9 | 105 | triangle, upper left half filled | diagonal stripes, rising to the right | SHIFT+`£` |
| 170 | $AA | 106 | line along the right edge (as 103) | same | C=+N |
| 171 | $AB | 107 | T junction: vertical middle line with a branch to the right | same | C=+Q |
| 172 | $AC | 108 | lower right quarter block | same | C=+D |
| 173 | $AD | 109 | corner, top to right | same | C=+Z |
| 174 | $AE | 110 | corner, left to bottom | same | C=+S |
| 175 | $AF | 111 | thick line along the bottom edge | same | C=+P |
| 176 | $B0 | 112 | corner, right to bottom | same | C=+A |
| 177 | $B1 | 113 | T junction: horizontal middle line with a branch upwards | same | C=+E |
| 178 | $B2 | 114 | T junction: horizontal middle line with a branch downwards | same | C=+R |
| 179 | $B3 | 115 | T junction: vertical middle line with a branch to the left | same | C=+W |
| 180 | $B4 | 116 | line along the left edge (as 101) | same | C=+H |
| 181 | $B5 | 117 | left three eighths block | same | C=+J |
| 182 | $B6 | 118 | right three eighths block | same | C=+L |
| 183 | $B7 | 119 | thick line along the top edge | same | C=+Y |
| 184 | $B8 | 120 | upper three eighths block | same | C=+U |
| 185 | $B9 | 121 | lower three eighths block | same | C=+O |
| 186 | $BA | 122 | corner along the right and bottom edges | check mark | SHIFT+`@` |
| 187 | $BB | 123 | lower left quarter block | same | C=+F |
| 188 | $BC | 124 | upper right quarter block | same | C=+C |
| 189 | $BD | 125 | corner, top to left | same | C=+X |
| 190 | $BE | 126 | upper left quarter block | same | C=+V |
| 191 | $BF | 127 | upper left and lower right quarters filled | same | C=+B |

#### Codes 192-223

| Dec | Hex | Same as | Screen code | Upper case/graphics | Lower/upper case | Keys |
|---|---|---|---|---|---|---|
| 192 | $C0 | 96 | 64 | horizontal line, middle | same | SHIFT+`*` |
| 193 | $C1 | 97 | 65 | spade | `A` | SHIFT+A |
| 194 | $C2 | 98 | 66 | vertical line, middle | `B` | SHIFT+B |
| 195 | $C3 | 99 | 67 | horizontal line, middle (as 64) | `C` | SHIFT+C |
| 196 | $C4 | 100 | 68 | horizontal line, a little above the middle | `D` | SHIFT+D |
| 197 | $C5 | 101 | 69 | horizontal line, high | `E` | SHIFT+E |
| 198 | $C6 | 102 | 70 | horizontal line, a little below the middle | `F` | SHIFT+F |
| 199 | $C7 | 103 | 71 | vertical line, a little left of the middle | `G` | SHIFT+G |
| 200 | $C8 | 104 | 72 | vertical line, a little right of the middle | `H` | SHIFT+H |
| 201 | $C9 | 105 | 73 | rounded corner, left to bottom | `I` | SHIFT+I |
| 202 | $CA | 106 | 74 | rounded corner, top to right | `J` | SHIFT+J |
| 203 | $CB | 107 | 75 | rounded corner, top to left | `K` | SHIFT+K |
| 204 | $CC | 108 | 76 | corner along the left and bottom edges | `L` | SHIFT+L |
| 205 | $CD | 109 | 77 | diagonal, top left to bottom right | `M` | SHIFT+M |
| 206 | $CE | 110 | 78 | diagonal, bottom left to top right | `N` | SHIFT+N |
| 207 | $CF | 111 | 79 | corner along the top and left edges | `O` | SHIFT+O |
| 208 | $D0 | 112 | 80 | corner along the top and right edges | `P` | SHIFT+P |
| 209 | $D1 | 113 | 81 | filled circle | `Q` | SHIFT+Q |
| 210 | $D2 | 114 | 82 | horizontal line, low | `R` | SHIFT+R |
| 211 | $D3 | 115 | 83 | heart | `S` | SHIFT+S |
| 212 | $D4 | 116 | 84 | vertical line, left | `T` | SHIFT+T |
| 213 | $D5 | 117 | 85 | rounded corner, right to bottom | `U` | SHIFT+U |
| 214 | $D6 | 118 | 86 | diagonal cross | `V` | SHIFT+V |
| 215 | $D7 | 119 | 87 | circle outline | `W` | SHIFT+W |
| 216 | $D8 | 120 | 88 | club | `X` | SHIFT+X |
| 217 | $D9 | 121 | 89 | vertical line, right | `Y` | SHIFT+Y |
| 218 | $DA | 122 | 90 | diamond | `Z` | SHIFT+Z |
| 219 | $DB | 123 | 91 | cross of the middle lines | same | SHIFT+`+` |
| 220 | $DC | 124 | 92 | checkerboard, left half | same | C=+`-` |
| 221 | $DD | 125 | 93 | vertical line, middle (as 66) | same | SHIFT+`-` |
| 222 | $DE | 126 | 94 | π | checkerboard (shifted copy of 102) | SHIFT+`↑`, C=+`↑` |
| 223 | $DF | 127 | 95 | triangle, upper right half filled | diagonal stripes, falling to the right | C=+`*` |

#### Codes 224-255

| Dec | Hex | Same as | Screen code | Upper case/graphics | Lower/upper case | Keys |
|---|---|---|---|---|---|---|
| 224 | $E0 | 160 | 96 | blank (as space) | same | — |
| 225 | $E1 | 161 | 97 | left half block | same | — |
| 226 | $E2 | 162 | 98 | lower half block | same | — |
| 227 | $E3 | 163 | 99 | thin line along the top edge | same | — |
| 228 | $E4 | 164 | 100 | thin line along the bottom edge | same | — |
| 229 | $E5 | 165 | 101 | line along the left edge | same | — |
| 230 | $E6 | 166 | 102 | checkerboard | same | — |
| 231 | $E7 | 167 | 103 | line along the right edge | same | — |
| 232 | $E8 | 168 | 104 | checkerboard, lower half | same | — |
| 233 | $E9 | 169 | 105 | triangle, upper left half filled | diagonal stripes, rising to the right | — |
| 234 | $EA | 170 | 106 | line along the right edge (as 103) | same | — |
| 235 | $EB | 171 | 107 | T junction: vertical middle line with a branch to the right | same | — |
| 236 | $EC | 172 | 108 | lower right quarter block | same | — |
| 237 | $ED | 173 | 109 | corner, top to right | same | — |
| 238 | $EE | 174 | 110 | corner, left to bottom | same | — |
| 239 | $EF | 175 | 111 | thick line along the bottom edge | same | — |
| 240 | $F0 | 176 | 112 | corner, right to bottom | same | — |
| 241 | $F1 | 177 | 113 | T junction: horizontal middle line with a branch upwards | same | — |
| 242 | $F2 | 178 | 114 | T junction: horizontal middle line with a branch downwards | same | — |
| 243 | $F3 | 179 | 115 | T junction: vertical middle line with a branch to the left | same | — |
| 244 | $F4 | 180 | 116 | line along the left edge (as 101) | same | — |
| 245 | $F5 | 181 | 117 | left three eighths block | same | — |
| 246 | $F6 | 182 | 118 | right three eighths block | same | — |
| 247 | $F7 | 183 | 119 | thick line along the top edge | same | — |
| 248 | $F8 | 184 | 120 | upper three eighths block | same | — |
| 249 | $F9 | 185 | 121 | lower three eighths block | same | — |
| 250 | $FA | 186 | 122 | corner along the right and bottom edges | check mark | — |
| 251 | $FB | 187 | 123 | lower left quarter block | same | — |
| 252 | $FC | 188 | 124 | upper right quarter block | same | — |
| 253 | $FD | 189 | 125 | corner, top to left | same | — |
| 254 | $FE | 190 | 126 | upper left quarter block | same | — |
| 255 | $FF | 126 | 94 | π | checkerboard (shifted copy of 102) | — |
