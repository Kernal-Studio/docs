# Keyboard codes {#keyboard-codes}

The KERNAL reads the keyboard 60 times per second, in its interrupt routine (`SCNKEY`, `$FF9F`). It looks through the 8 × 8 key matrix of CIA 1, notes which key is pressed as a key code (0-63), and translates it into a PETSCII code through one of four tables chosen by the modifier keys. The PETSCII code goes into the keyboard buffer, where `GET`, `INPUT` and `GETIN` find it. How the matrix is wired and scanned is described in the [CIA pack](cia#keyboard-scan); the input devices of Kernal Studio in [peripherals](peripherals#input).

## Key codes {#key-codes}

| Address | Name | Content |
|---|---|---|
| `$CB` (203) | `SFDX` | key pressed during the last scan, 64 if none |
| `$C5` (197) | `LSTX` | key of the previous scan, to detect a new press and repeat |

The key code is the position of the key in the matrix: **code = column × 8 + row**, where the column is the bit of port A (`$DC00`) driven low and the row the bit of port B (`$DC01`) read low. The scan starts with column 0 and tests the rows from bit 0, counting up, so codes follow the matrix.

Notes:

- SHIFT, C= and CTRL never appear in `$CB`: they only set [flags](#shift-flags). RUN/STOP does appear (code 63).
- With several keys held, `$CB` keeps the last one found, the one with the highest code.
- RESTORE is not in the matrix and has no code.
- SHIFT LOCK holds the left SHIFT down.

Games often read `$CB` rather than the buffer: it tells whether a key is held now, with no repeat delay and no buffer to empty. The value stays valid between two scans of the KERNAL interrupt.

```asm
wait:   lda $cb
        cmp #60             // SPACE
        bne wait
```

## Key code table {#key-code-table}

The last four columns give the value of the four [decoding tables](#decode-tables) for the key, as PETSCII codes in decimal; "—" stands for `$FF`, no character. For SHIFT, C= and CTRL the values 1, 2 and 4 are flags, not characters.

#### Key codes 0-31

| Code | Hex | Key | Column (PA) | Row (PB) | Alone | SHIFT | C= | CTRL |
|---|---|---|---|---|---|---|---|---|
| 0 | $00 | INST/DEL | 0 | 0 | 20 | 148 | 148 | — |
| 1 | $01 | RETURN | 0 | 1 | 13 | 141 | 141 | — |
| 2 | $02 | CRSR ←→ | 0 | 2 | 29 | 157 | 157 | — |
| 3 | $03 | F7 | 0 | 3 | 136 | 140 | 140 | — |
| 4 | $04 | F1 | 0 | 4 | 133 | 137 | 137 | — |
| 5 | $05 | F3 | 0 | 5 | 134 | 138 | 138 | — |
| 6 | $06 | F5 | 0 | 6 | 135 | 139 | 139 | — |
| 7 | $07 | CRSR ↑↓ | 0 | 7 | 17 | 145 | 145 | — |
| 8 | $08 | 3 | 1 | 0 | 51 | 35 | 150 | 28 |
| 9 | $09 | W | 1 | 1 | 87 | 215 | 179 | 23 |
| 10 | $0A | A | 1 | 2 | 65 | 193 | 176 | 1 |
| 11 | $0B | 4 | 1 | 3 | 52 | 36 | 151 | 159 |
| 12 | $0C | Z | 1 | 4 | 90 | 218 | 173 | 26 |
| 13 | $0D | S | 1 | 5 | 83 | 211 | 174 | 19 |
| 14 | $0E | E | 1 | 6 | 69 | 197 | 177 | 5 |
| 15 | $0F | Left SHIFT | 1 | 7 | 1 | 1 | 1 | — |
| 16 | $10 | 5 | 2 | 0 | 53 | 37 | 152 | 156 |
| 17 | $11 | R | 2 | 1 | 82 | 210 | 178 | 18 |
| 18 | $12 | D | 2 | 2 | 68 | 196 | 172 | 4 |
| 19 | $13 | 6 | 2 | 3 | 54 | 38 | 153 | 30 |
| 20 | $14 | C | 2 | 4 | 67 | 195 | 188 | 3 |
| 21 | $15 | F | 2 | 5 | 70 | 198 | 187 | 6 |
| 22 | $16 | T | 2 | 6 | 84 | 212 | 163 | 20 |
| 23 | $17 | X | 2 | 7 | 88 | 216 | 189 | 24 |
| 24 | $18 | 7 | 3 | 0 | 55 | 39 | 154 | 31 |
| 25 | $19 | Y | 3 | 1 | 89 | 217 | 183 | 25 |
| 26 | $1A | G | 3 | 2 | 71 | 199 | 165 | 7 |
| 27 | $1B | 8 | 3 | 3 | 56 | 40 | 155 | 158 |
| 28 | $1C | B | 3 | 4 | 66 | 194 | 191 | 2 |
| 29 | $1D | H | 3 | 5 | 72 | 200 | 180 | 8 |
| 30 | $1E | U | 3 | 6 | 85 | 213 | 184 | 21 |
| 31 | $1F | V | 3 | 7 | 86 | 214 | 190 | 22 |

#### Key codes 32-63

| Code | Hex | Key | Column (PA) | Row (PB) | Alone | SHIFT | C= | CTRL |
|---|---|---|---|---|---|---|---|---|
| 32 | $20 | 9 | 4 | 0 | 57 | 41 | 41 | 18 |
| 33 | $21 | I | 4 | 1 | 73 | 201 | 162 | 9 |
| 34 | $22 | J | 4 | 2 | 74 | 202 | 181 | 10 |
| 35 | $23 | 0 | 4 | 3 | 48 | 48 | 48 | 146 |
| 36 | $24 | M | 4 | 4 | 77 | 205 | 167 | 13 |
| 37 | $25 | K | 4 | 5 | 75 | 203 | 161 | 11 |
| 38 | $26 | O | 4 | 6 | 79 | 207 | 185 | 15 |
| 39 | $27 | N | 4 | 7 | 78 | 206 | 170 | 14 |
| 40 | $28 | `+` | 5 | 0 | 43 | 219 | 166 | — |
| 41 | $29 | P | 5 | 1 | 80 | 208 | 175 | 16 |
| 42 | $2A | L | 5 | 2 | 76 | 204 | 182 | 12 |
| 43 | $2B | `-` | 5 | 3 | 45 | 221 | 220 | — |
| 44 | $2C | `.` | 5 | 4 | 46 | 62 | 62 | — |
| 45 | $2D | `:` | 5 | 5 | 58 | 91 | 91 | 27 |
| 46 | $2E | `@` | 5 | 6 | 64 | 186 | 164 | 0 |
| 47 | $2F | `,` | 5 | 7 | 44 | 60 | 60 | — |
| 48 | $30 | `£` | 6 | 0 | 92 | 169 | 168 | 28 |
| 49 | $31 | `*` | 6 | 1 | 42 | 192 | 223 | — |
| 50 | $32 | `;` | 6 | 2 | 59 | 93 | 93 | 29 |
| 51 | $33 | CLR/HOME | 6 | 3 | 19 | 147 | 147 | — |
| 52 | $34 | Right SHIFT | 6 | 4 | 1 | 1 | 1 | — |
| 53 | $35 | `=` | 6 | 5 | 61 | 61 | 61 | 31 |
| 54 | $36 | `↑` | 6 | 6 | 94 | 222 | 222 | 30 |
| 55 | $37 | `/` | 6 | 7 | 47 | 63 | 63 | — |
| 56 | $38 | 1 | 7 | 0 | 49 | 33 | 129 | 144 |
| 57 | $39 | `←` | 7 | 1 | 95 | 95 | 95 | 6 |
| 58 | $3A | CTRL | 7 | 2 | 4 | 4 | 4 | — |
| 59 | $3B | 2 | 7 | 3 | 50 | 34 | 149 | 5 |
| 60 | $3C | SPACE | 7 | 4 | 32 | 160 | 160 | — |
| 61 | $3D | C= | 7 | 5 | 2 | 2 | 2 | — |
| 62 | $3E | Q | 7 | 6 | 81 | 209 | 171 | 17 |
| 63 | $3F | RUN/STOP | 7 | 7 | 3 | 131 | 131 | — |

## Modifier keys {#shift-flags}

| Address | Name | Content |
|---|---|---|
| `$028D` (653) | [`SHFLAG`](c64-memory#shflag) | modifiers held during the last scan: bit 0 SHIFT (either key, or SHIFT LOCK), bit 1 C=, bit 2 CTRL |
| `$028E` (654) | `LSTSHF` | value of `SHFLAG` at the previous scan |

After the scan, the KERNAL chooses the decoding table from `SHFLAG`:

| `SHFLAG` | Keys held | Table |
|---|---|---|
| 0 | none | normal |
| 1 | SHIFT | SHIFT |
| 2 | C= | C= |
| 3 | SHIFT and C= | toggles the character set when the pair appears, unless [locked](#switching); no other key is read while the pair stays down. Locked: normal |
| 4-7 | CTRL, with or without the others | CTRL |

CTRL wins over the other modifiers. SHIFT+C= toggles the set only when `SHFLAG` changes to 3: the comparison with `LSTSHF` prevents a toggle at every scan while the keys stay down.

A program reads `$028D` to know which modifiers are held, for instance to tell SHIFT+F1 from F1 without going through the codes.

## Decoding tables {#decode-tables}

The four tables of the KERNAL hold 65 bytes each: one PETSCII code per key code, then `$FF` for code 64 (no key).

| Table | Address |
|---|---|
| Normal | `$EB81-$EBC1` |
| SHIFT | `$EBC2-$EC02` |
| C= | `$EC03-$EC43` |
| CTRL | `$EC78-$ECB8` |

The table of table addresses at `$EB79` holds their four addresses, in this order. The routine that chooses the table (`$EB48`) is called through the vector `KEYLOG` at `$028F-$0290`, and leaves the address of the chosen table in `KEYTAB` (`$F5-$F6`). The KERNAL then reads the code at `KEYTAB + key code`.

To give the keyboard another layout, copy the tables into RAM, change them, and point `KEYLOG` to a routine that stores the address of the right table into `$F5-$F6` and continues at `$EAE0`, the decoding of the KERNAL. In the C= and SHIFT tables the cursor, RETURN, INST/DEL and function keys give the same codes; in the CTRL table the keys of column 0 give nothing.

## Repeat and keyboard buffer {#key-repeat}

| Address | Name | Content |
|---|---|---|
| `$0277-$0280` | [`KEYD`](c64-memory#keyd) | keyboard buffer, PETSCII codes waiting to be read |
| `$C6` (198) | `NDX` | number of codes in the buffer |
| `$0289` (649) | `XMAX` | buffer size used, 10 at reset |
| `$028A` (650) | [`RPTFLG`](c64-memory#rptflg) | repeat: `$80` all keys, `$40` none, `$00` (reset) only SPACE, INST/DEL and the cursor keys |

A held key first waits 16 scans (about a quarter of a second), then repeats every 4 scans, but only when the buffer is empty. A key arriving while the buffer is full is lost.

A program can type for the user by filling the buffer: `POKE 631,13:POKE 198,1` leaves a RETURN that the editor reads as soon as the program ends. Emptying the buffer (`POKE 198,0`, or `lda #0` / `sta $c6`) before waiting for a key avoids reading keys pressed earlier.
