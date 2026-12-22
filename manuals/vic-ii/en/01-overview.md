# Overview {#overview}

The VIC-II (Video Interface Chip II) makes the picture of the Commodore 64. It reads the screen, the character set, the bitmap and the sprite shapes from memory on its own, turns them into a video signal, refreshes the dynamic RAM, and can interrupt the processor at a given line of the picture.

The chip shares the memory bus with the 6510. Most of the time each one uses its own half of every clock cycle, but on some lines the VIC-II needs more and stops the processor (see [Timing](#timing)). Programs that change registers at precise moments of the picture rely on this timing: split screens, raster bars, opened borders and most demo effects.

What the VIC-II offers:

- a text screen of 40 × 25 characters of 8 × 8 pixels, with a character set in RAM or ROM;
- a 320 × 200 bitmap, or 160 × 200 with wider pixels and more colours;
- 8 sprites of 24 × 21 pixels, movable anywhere, expandable, with collision detection;
- a border around the display window, smooth scrolling by pixels, 16 fixed colours;
- a raster interrupt, collision interrupts and a light pen input.

## Register map {#register-map}

The 47 registers are at `$D000-$D02E`, visible to the processor only when the I/O area is mapped (see [Banking](c64-memory#banking)). Names in the second column are those of the memory map, where each register has its own page with its bits.

| Address | Name | Role |
|---|---|---|
| `$D000-$D00F` | [`M0X`](c64-memory#m0x)…[`M7Y`](c64-memory#m7y) | Sprite positions: X then Y for sprites 0 to 7 |
| `$D010` | [`MSIGX`](c64-memory#msigx) | Bit 8 of the X position of each sprite |
| `$D011` | [`SCROLY`](c64-memory#scroly) | Control 1: raster bit 8, ECM, BMM, DEN, RSEL, YSCROLL |
| `$D012` | [`RASTER`](c64-memory#raster) | Raster line (read), interrupt line (write) |
| `$D013` | [`LPENX`](c64-memory#lpenx) | Light pen X position, divided by 2 |
| `$D014` | [`LPENY`](c64-memory#lpeny) | Light pen line |
| `$D015` | [`SPENA`](c64-memory#spena) | Sprite enable, one bit per sprite |
| `$D016` | [`SCROLX`](c64-memory#scrolx) | Control 2: MCM, CSEL, XSCROLL |
| `$D017` | [`YXPAND`](c64-memory#yxpand) | Sprite vertical expansion |
| `$D018` | [`VMCSB`](c64-memory#vmcsb) | Screen and character set (or bitmap) addresses |
| `$D019` | [`VICIRQ`](c64-memory#vicirq) | Interrupt flags; write 1 to acknowledge |
| `$D01A` | [`IRQMSK`](c64-memory#irqmsk) | Interrupt enable |
| `$D01B` | [`SPBGPR`](c64-memory#spbgpr) | Sprite behind the foreground graphics |
| `$D01C` | [`SPMC`](c64-memory#spmc) | Sprite multicolour mode |
| `$D01D` | [`XXPAND`](c64-memory#xxpand) | Sprite horizontal expansion |
| `$D01E` | [`SPSPCL`](c64-memory#spspcl) | Sprite-sprite collisions (cleared when read) |
| `$D01F` | [`SPBGCL`](c64-memory#spbgcl) | Sprite-background collisions (cleared when read) |
| `$D020` | [`EXTCOL`](c64-memory#extcol) | Border colour |
| `$D021-$D024` | [`BGCOL0`](c64-memory#bgcol0)…[`BGCOL3`](c64-memory#bgcol3) | Background colours 0 to 3 |
| `$D025-$D026` | [`SPMC0`](c64-memory#spmc0), [`SPMC1`](c64-memory#spmc1) | Colours shared by multicolour sprites |
| `$D027-$D02E` | [`SP0COL`](c64-memory#sp0col)…[`SP7COL`](c64-memory#sp7col) | Colour of each sprite |

#### Control registers in detail

| Register | Bit 7 | Bit 6 | Bit 5 | Bit 4 | Bit 3 | Bits 0-2 |
|---|---|---|---|---|---|---|
| `$D011` | RST8 | ECM | BMM | DEN | RSEL | YSCROLL |
| `$D016` | – | – | RES | MCM | CSEL | XSCROLL |

| Bit | Meaning |
|---|---|
| RST8 | Bit 8 of the raster line (see [Raster register](#raster-register)) |
| ECM | Extended background colour mode (see [Display modes](#display-modes)) |
| BMM | Bitmap mode |
| DEN | Display enable: 0 fills the whole screen with the border colour |
| RSEL | 1 = 25 rows, 0 = 24 rows (see [Scrolling](#scrolling)) |
| YSCROLL | Vertical fine scroll, 0 to 7 pixels; the default is 3 |
| RES | No effect on the C64 chips |
| MCM | Multicolour mode |
| CSEL | 1 = 40 columns, 0 = 38 columns |
| XSCROLL | Horizontal fine scroll, 0 to 7 pixels |

After the KERNAL initialisation, `$D011` holds text mode, display on, 25 rows and YSCROLL 3 (`$1B` in bits 0-6), and `$D016` 40 columns without scroll (`$08`, read back as `$C8`). The full list is in [Values set by the KERNAL](#kernal-init).

## Values set by the KERNAL {#kernal-init}

At reset, and again on RUN/STOP + RESTORE, the KERNAL copies a table of 47 bytes into `$D000-$D02E` (routine at `$E5A0`, called by `CINT`). The values a program finds afterwards:

| Register | Written | Read back | Meaning |
|---|---|---|---|
| `$D000-$D010` | `$00` | `$00` | All sprites at position 0 |
| `$D011` | `$9B` | `$1B` or `$9B` | Text, display on, 25 rows, YSCROLL 3; bit 7 is bit 8 of the compare line |
| `$D012` | `$37` | current line | Compare line `$137` (311) |
| `$D015` | `$00` | `$00` | No sprite displayed |
| `$D016` | `$08` | `$C8` | 40 columns, no multicolour, XSCROLL 0 |
| `$D017`, `$D01B-$D01D` | `$00` | `$00` | No expansion, sprites in front, hires sprites |
| `$D018` | `$14` | `$15` | Screen at `$0400`, characters at `$1000` (upper case and graphics) |
| `$D019` | `$0F` | | Acknowledges all four flags |
| `$D01A` | `$00` | `$F0` | No VIC-II interrupt enabled |
| `$D020`, `$D021` | 14, 6 | `$FE`, `$F6` | Light blue border, blue background |
| `$D022-$D024` | 1, 2, 3 | | Extra backgrounds: white, red, cyan |
| `$D025`, `$D026` | 4, 0 | | Sprite multicolours: purple, black |
| `$D027-$D02E` | 1 to 7, then 12 | | Sprite colours: white, red, cyan, purple, green, blue, yellow, grey |

Two values deserve an explanation:

- **`$D011` and `$D012`.** The compare line `$137` (311) exists only on a PAL machine, the last line of its frame. Right after the table, `CINT` waits for line 0 and looks at the raster flag of `$D019`: if it is set, line 311 was reached and the machine is PAL. The result goes to [`PALNTS`](c64-memory#palnts) (`$02A6`: 1 = PAL, 0 = NTSC), which then selects the value of the CIA 1 timer. Reading `$D011` gives `$9B` only while the beam is on a line above 255. The very first KERNAL revision wrote `$1B` and had no such test: a program that sets `$D012` without clearing bit 7 of `$D011` gets its interrupt on a line above 255, or never on NTSC.
- **Sprite 7.** The table has only 46 bytes of its own: the 47th, read for `$D02E`, is the first byte of the next table (the letter `L`, `$4C`), whose low 4 bits give colour 12.

The KERNAL never enables a VIC-II interrupt: its 60 Hz interrupt comes from CIA 1. While it reads or writes a tape it clears DEN (see [Blanking the display](#blanking)).

## Unused bits and mirrors {#mirrors}

The VIC-II decodes only the low 6 bits of the address: its 64 register positions repeat every 64 bytes over the whole `$D000-$D3FF` area. `$D040`, `$D080`… `$D3C0` are all the same as `$D000`. Programs normally use the first copy.

Positions `$D02F-$D03F` hold no register: they read `$FF` and ignore writes. Bits that do not exist read as 1:

- the colour registers `$D020-$D02E` keep only 4 bits, so the border at its default colour 14 reads `$FE`;
- bits 6-7 of `$D016`, bit 0 of `$D018`, bits 4-6 of `$D019`, bits 4-7 of `$D01A`.

Compare colours with `AND #$0F` after reading them. Writing to the collision registers `$D01E` and `$D01F` does nothing.

## The colour palette {#palette}

The VIC-II has 16 fixed colours. The same 4-bit codes serve everywhere: border, backgrounds, colour RAM, sprite colours and bitmap colours.

| Code | Colour | Code | Colour |
|---|---|---|---|
| 0 | Black | 8 | Orange |
| 1 | White | 9 | Brown |
| 2 | Red | 10 | Light red |
| 3 | Cyan | 11 | Dark grey |
| 4 | Purple | 12 | Grey |
| 5 | Green | 13 | Light green |
| 6 | Blue | 14 | Light blue |
| 7 | Yellow | 15 | Light grey |

The colours are made by the chip from a few levels of luminance and hues; their exact look depends on the chip revision and on the monitor. Some pairs share the same luminance (for example blue and brown, or grey and light blue): they give little contrast on a black and white set, a point worth checking for text.

On most chips the 16 colours use 9 luminance levels, from the darkest to the brightest:

| Level | Colours |
|---|---|
| 1 | Black (0) |
| 2 | Blue (6), brown (9) |
| 3 | Red (2), dark grey (11) |
| 4 | Purple (4), orange (8) |
| 5 | Grey (12), light blue (14) |
| 6 | Green (5), light red (10) |
| 7 | Cyan (3), light grey (15) |
| 8 | Yellow (7), light green (13) |
| 9 | White (1) |

Two colours of the same level differ only by their hue; the earliest 6569 chips have even fewer levels, so more colours look alike in brightness. Colour fades and smooth gradients ("luma ramps") go through the levels in this order.

The power-on colours are a light blue border (14), a blue background (6) and light blue text (14).
