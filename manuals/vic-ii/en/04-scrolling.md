# Display window and scrolling {#scrolling}

The picture is made of the **display window**, where the graphics are drawn, surrounded by the **border** in the colour of `$D020`. Positions on the picture are given in two coordinate systems used by the registers:

- vertically, the **raster line**, the number read in `$D012` (see [Raster register](#raster-register));
- horizontally, the **sprite X coordinate**, in pixels, the one written to the sprite registers.

## Window size: 24 or 25 rows, 38 or 40 columns {#window-size}

RSEL (bit 3 of `$D011`) and CSEL (bit 3 of `$D016`) make the window slightly smaller, so that the scrolled edge is hidden by the border:

| Setting | Window | First and last lines | First and last X |
|---|---|---|---|
| RSEL = 1 | 25 rows, 200 lines | `$33` to `$FA` (51-250) | |
| RSEL = 0 | 24 rows, 192 lines | `$37` to `$F6` (55-246) | |
| CSEL = 1 | 40 columns, 320 pixels | | 24 to 343 |
| CSEL = 0 | 38 columns, 304 pixels | | 31 to 334 |

The smaller window only moves the border: the graphics stay where they were. In 24-row mode the border covers 4 more lines at the top and 4 at the bottom; in 38-column mode it covers 7 more pixels on the left and 9 on the right. The screen memory still holds 25 rows of 40 characters.

## Fine scrolling {#fine-scroll}

XSCROLL (bits 0-2 of `$D016`) delays the graphics by 0 to 7 pixels to the right. YSCROLL (bits 0-2 of `$D011`) moves them 0 to 7 lines down; it works by choosing which lines are [badlines](#badlines), so the first character row begins at line `$30` + YSCROLL. The default 3 puts it at `$33`, the top of the 25-row window.

Smooth scrolling combines these bits with a copy of the screen:

- 1\. Use the smaller window (38 columns to scroll horizontally, 24 rows vertically) so that the column or row entering the screen stays hidden.
- 2\. Every frame, move the fine scroll by one pixel (or more, for speed).
- 3\. When it passes the end of its range (from 0 to 7 when scrolling left), reset it and move the whole screen, and the colour RAM if needed, by one character, then draw the new column or row in the hidden edge.

The coarse move must be done while the beam is not drawing the area being copied, or the screen tears. Common solutions are to copy in two halves following the beam, or to prepare the moved screen in a second buffer and switch `$D018` at the same moment as the fine scroll. The colour RAM cannot be double-buffered: it has to be moved within one frame, or kept constant.

Write XSCROLL and YSCROLL while the beam is in the border (from a raster interrupt at the bottom of the screen), so that a frame is never drawn half with the old value.

## Blanking the display {#blanking}

Clearing DEN (bit 4 of `$D011`) fills the whole picture with the border colour. DEN is checked on line `$30`: if it is 0 for the whole of that line, no badline happens in that frame, so the VIC-II stops taking cycles from the processor, which then runs at full speed. Disk and tape loaders and long computations use it; the KERNAL clears DEN while it reads or writes a tape, and sets it again at the end.

The change takes effect from the next frame: setting DEN again in the middle of a frame does not bring back the graphics before line `$30` of the next one.
