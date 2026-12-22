# Sprites {#sprites}

A sprite is a small picture of 24 × 21 pixels that the VIC-II draws over or under the graphics at any position, without touching screen memory. There are eight, numbered 0 to 7. Each register that concerns all sprites has one bit per sprite, bit n for sprite n:

| Register | Bit n = 1 means |
|---|---|
| `$D015` | Sprite n is displayed |
| `$D010` | Bit 8 of the X position of sprite n |
| `$D017` | Sprite n is expanded vertically |
| `$D01D` | Sprite n is expanded horizontally |
| `$D01C` | Sprite n is multicolour |
| `$D01B` | Sprite n is behind the foreground graphics |
| `$D01E` | Sprite n has touched another sprite |
| `$D01F` | Sprite n has touched the foreground graphics |

## Shapes and pointers {#sprite-pointers}

A sprite shape is 63 bytes: 21 rows of 3 bytes, the leftmost byte first, bit 7 on the left. Shapes are stored on 64-byte boundaries of the VIC-II bank, so a bank holds 256 of them.

The **sprite pointers** are the last 8 bytes of the screen's kilobyte: screen + `$3F8` for sprite 0 up to screen + `$3FF` for sprite 7 (`$07F8-$07FF` with the default screen). The shape of sprite n starts at pointer × 64 in the bank. Pointer 13 for example designates `$0340` in bank 0, in the cassette buffer, a classic spot for a first sprite.

Changing the pointer is enough to animate a sprite: the VIC-II reads it again on every line where the sprite is displayed. Since the pointers follow the screen, two screens selected with `$D018` also give two sets of pointers.

## Position {#sprite-positions}

Each sprite has an X position on 9 bits (`$D000`, `$D002`… for bits 0-7, plus its bit of `$D010`) and a Y position on 8 bits (`$D001`, `$D003`…). The position is that of the top left corner, in the coordinates of [the display window](#window-size):

| Coordinate | 40 × 25 window | Fully visible unexpanded sprite |
|---|---|---|
| X | 24 to 343 | 24 to 320 |
| Y | 50 (top) to 249 (bottom) | 50 to 229 |

A sprite at X = 24, Y = 50 sits exactly at the top left corner of the 25-row, 40-column window. Smaller values move it into the border, where it is still drawn (and hidden by the border unless the border has been [opened](#open-borders)).

Moving a sprite past X = 255 needs bit 8 in `$D010`. A 16-bit position is written as:

```asm
lda xpos            // low byte
sta $d000
lda $d010
and #%11111110
ldy xpos+1          // high byte, 0 or 1
beq lowx
ora #%00000001
lowx:
sta $d010
```

## Expansion {#sprite-expansion}

Bits of `$D017` (vertical) and `$D01D` (horizontal) double the size of a sprite in that direction: each pixel is drawn twice as high or twice as wide, up to 48 × 42. The resolution does not change, and the position still gives the top left corner.

## Colours and multicolour sprites {#sprite-multicolor}

A normal sprite has one colour, its own register `$D027`-`$D02E`. Its 1 bits are drawn in that colour, its 0 bits are transparent.

With its bit set in `$D01C`, a sprite is **multicolour**: its bits are read in pairs, each giving a pixel two pixels wide, so the shape is 12 × 21 wide pixels:

| Bit pair | Colour |
|---|---|
| `%00` | Transparent |
| `%01` | `$D025`, shared by all sprites |
| `%10` | The sprite's own colour, `$D027` + n |
| `%11` | `$D026`, shared by all sprites |

## Priorities {#sprite-priority}

Between sprites the order is fixed: sprite 0 is in front of sprite 1, which is in front of sprite 2, and so on to sprite 7, at the back. Only transparent pixels let the sprites behind show through.

Against the graphics, each sprite has its bit in `$D01B`:

- 0: the sprite is in front of all the graphics;
- 1: the sprite is behind the **foreground** pixels of the graphics, and in front of the background pixels (see [Display modes](#display-modes) for which pixels are foreground in each mode).

The two rules combine in a way that can surprise: a sprite with a low number that is behind the graphics still hides a sprite with a higher number in front of the graphics; where the graphics have foreground pixels, they then show in the place of both sprites.

## Collisions {#sprite-collisions}

The VIC-II detects collisions while it draws, pixel by pixel, in two registers:

- `$D01E` (sprite-sprite): the bits of all sprites whose non-transparent pixels met another sprite's;
- `$D01F` (sprite-background): the bits of the sprites whose non-transparent pixels met a foreground pixel of the graphics.

Transparent pixels never collide, and background pixels (including the multicolour pair `%01`) do not count for `$D01F`. The priority bits change nothing: a sprite behind the graphics still collides with them.

The bits accumulate until the register is **read**, which clears it. Read each register once and keep the value. A collision can also raise an interrupt (bits 1 and 2 of `$D019`, see [Interrupt registers](#interrupt-registers)): the interrupt flag is set when a collision register gets its first bit after being cleared, not on every collision.

A sprite that is not enabled in `$D015` collides with nothing. The border, on the other hand, does not stop the test: it is drawn over the sprites after the collisions are found, so two sprites that overlap while hidden under the border still set their bits in `$D01E`.

## Showing more than eight sprites {#multiplexing}

The VIC-II reads each sprite only on the lines it covers. Once a sprite has been drawn, a raster interrupt below it can give it a new Y position, pointer and colour, and the same sprite appears again lower on the screen. This **sprite multiplexing** lets games show dozens of objects, with two limits: no more than eight on the same line, and enough time between the end of one use and the start of the next to rewrite the registers.

Each displayed sprite costs processor cycles on every line where it appears (see [Sprite DMA](#sprite-dma)).
