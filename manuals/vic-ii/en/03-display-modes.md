# Display modes {#display-modes}

Three bits choose how the VIC-II turns screen, colour RAM and character or bitmap data into pixels: ECM (bit 6 of `$D011`), BMM (bit 5 of `$D011`) and MCM (bit 4 of `$D016`).

| ECM | BMM | MCM | Mode |
|---|---|---|---|
| 0 | 0 | 0 | [Standard text](#standard-text) |
| 0 | 0 | 1 | [Multicolour text](#multicolor-text) |
| 1 | 0 | 0 | [Extended background colour text](#extended-background-mode) |
| 0 | 1 | 0 | [Hires bitmap](#hires-bitmap) |
| 0 | 1 | 1 | [Multicolour bitmap](#multicolor-bitmap) |
| 1 | 0 | 1 | [Invalid](#invalid-modes) |
| 1 | 1 | 0 | [Invalid](#invalid-modes) |
| 1 | 1 | 1 | [Invalid](#invalid-modes) |

In every mode the display window is 320 × 200 pixels inside the border, made of 40 × 25 cells of 8 × 8 pixels. Each cell has one byte in the screen and one in the colour RAM, read once per character row on a [badline](#badlines). The background colour 0 (`$D021`) and the border (`$D020`) apply everywhere.

Pixels are either **background** or **foreground**. The difference matters beyond colour: sprites placed behind the graphics (`$D01B`) show through the background pixels only, and only foreground pixels cause [sprite-background collisions](#sprite-collisions).

The mode bits can be changed by a raster interrupt in the middle of the screen, for example to show a bitmap at the top and text at the bottom.

## Standard text mode {#standard-text}

Each screen byte is a character code (0-255) whose 8 bytes are read from the character set. In every row of the character, a 1 bit is a foreground pixel in the colour given by the colour RAM cell, a 0 bit shows background colour 0 (`$D021`).

This is the mode of the BASIC screen: one background colour for the whole screen, one foreground colour per character.

## Multicolour text mode {#multicolor-text}

Set MCM (`$D016` bit 4). Bit 3 of each colour RAM cell then chooses the mode of that character:

- bit 3 = 0: the character is drawn as in standard text, in colour 0-7 (bits 0-2 of the cell);
- bit 3 = 1: the character is multicolour. Its pixels are read by pairs of bits, each pair giving one pixel two pixels wide: 4 × 8 pixels per character.

| Bit pair | Colour | Kind |
|---|---|---|
| `%00` | Background 0 (`$D021`) | background |
| `%01` | Background 1 (`$D022`) | background |
| `%10` | Background 2 (`$D023`) | foreground |
| `%11` | Colour RAM bits 0-2 (colours 0-7) | foreground |

Three colours are shared by the whole screen and the fourth comes from each cell, limited to the first eight colours. Hires and multicolour characters mix freely on one screen; game backgrounds made of tiles often use this mode.

## Extended background colour mode {#extended-background-mode}

Set ECM (`$D011` bit 6). The two high bits of each screen code choose the background colour of the cell, and only the low 6 bits select a character, so only the first 64 characters of the set can be shown:

| Bits 6-7 of the code | Background of the cell |
|---|---|
| `%00` | `$D021` |
| `%01` | `$D022` |
| `%10` | `$D023` |
| `%11` | `$D024` |

Foreground pixels take the colour RAM colour as in standard text. The mode gives full-resolution characters on four different backgrounds, for highlighted menu entries or framed windows of text.

## Hires bitmap mode {#hires-bitmap}

Set BMM (`$D011` bit 5). The VIC-II no longer reads a character set: it reads an 8000-byte bitmap at offset `$0000` or `$2000` of its bank (bit 3 of `$D018`). Every bit is one pixel of the 320 × 200 picture.

The bitmap is laid out by cells, like a character screen whose 1000 characters are all different: the 8 bytes of the first cell (top left), then the 8 bytes of the cell to its right, and so on. The byte holding pixel (x, y) is at:

```text
bitmap + (y / 8) * 320 + (x / 8) * 8 + (y AND 7)
```

and bit 7 - (x AND 7) of that byte is the pixel. The colours come from the **screen**, not from the colour RAM: for each cell, the high nibble of its screen byte colours the 1 bits (foreground), the low nibble the 0 bits (background). So each 8 × 8 cell has two colours of its own.

A typical setup in bank 0, screen at `$0400` and bitmap at `$2000`:

```asm
lda $d011
ora #%00100000      // BMM on
sta $d011
lda #$18            // screen $0400, bitmap $2000
sta $d018
```

## Multicolour bitmap mode {#multicolor-bitmap}

Set both BMM and MCM. The bitmap has the same layout, but each pair of bits gives one pixel two pixels wide: 160 × 200 pixels, with up to four colours in every 4 × 8 cell:

| Bit pair | Colour | Kind |
|---|---|---|
| `%00` | Background 0 (`$D021`) | background |
| `%01` | Screen byte, high nibble | background |
| `%10` | Screen byte, low nibble | foreground |
| `%11` | Colour RAM cell | foreground |

This is the usual format of C64 pictures (the "Koala" layout: bitmap, screen, colour RAM and background colour). It needs the colour RAM to be filled too, which takes 1000 writes to `$D800-$DBE7`.

## Invalid modes {#invalid-modes}

The three combinations of ECM with BMM or MCM are not usable modes: the VIC-II draws the display window in **black**. It still reads the data as in the corresponding valid mode, so:

- sprites keep showing over the black area, with their priorities;
- the hidden graphics still give foreground pixels for the sprite-background collisions.

Programs use an invalid mode to blacken part of the screen for a few lines without touching memory, or to hide a picture while it is drawn, then clear ECM to reveal it at once.
