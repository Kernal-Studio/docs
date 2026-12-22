# Border tricks and demo effects {#effects}

Many effects seen in games and demos are not features of the VIC-II but consequences of how it works, found by programmers who changed registers at unusual moments. This chapter explains the idea of the best known; each needs precise timing, usually a [stable raster](#raster-jitter), and is best studied in a working example and tried step by step in the debugger.

## Raster splits {#raster-splits}

The simplest trick: the VIC-II uses its registers as it draws, so a value changed at a given line applies from that line on. With raster interrupts at several lines, one screen can have:

- different background and border colours by band (raster bars, coloured sky and ground);
- a bitmap at the top and text at the bottom, by changing the mode bits and `$D018`;
- another character set or screen for a status panel;
- a scrolling area beside a fixed one, by changing XSCROLL only for some lines.

Changes between character rows, or in the border, need no special timing. Inside a row, the change shows in the middle of the line unless it is made on the right cycle.

## Idle state {#idle-state}

Outside the character rows (above the first one, below the last one, and in the gaps made by the effects below), the VIC-II is in **idle state**: it reads no screen and shows, on every line, the byte at offset `$3FFF` of its bank (`$39FF` with ECM set). Its 1 bits are drawn in black over the background colour.

This byte appears in the opened borders and in the FLD gaps as a pattern of black stripes. Programs clear it (0 gives plain background), or use it on purpose for a cheap pattern. In bank 0 it is `$3FFF`, in bank 3 `$FFFF`, under the KERNAL.

## Opening the top and bottom borders {#open-borders}

The vertical border starts when the beam reaches the bottom of the display window, which the VIC-II checks against **one** line: `$FB` with 25 rows, `$F7` with 24. If the program switches to 24 rows (clears RSEL) while the beam is between these two lines, the VIC-II has already passed `$F7` and will not check `$FB`: the border never closes, and the whole frame down to the next top of the window has no top or bottom border.

- 1\. A raster interrupt on a line between `$F8` and `$FA` clears bit 3 of `$D011`.
- 2\. Later in the frame, after line `$FB` and before the next line `$F7`, set it back (for example at the top of the screen).

Sprites can then be shown in the upper and lower borders; the graphics area there shows the [idle byte](#idle-state). Keep bit 7 of `$D011` (the raster compare bit 8) right when writing it.

## Opening the side borders {#side-borders}

The same idea works horizontally: the left and right edges of the window are checked at fixed positions of each line, and a switch to 38 columns (CSEL cleared) between the two possible right edges keeps the border open for the rest of the line. The switch has to be repeated, then undone, on **every** line, a few cycles before the end of the visible line, which takes a cycle-exact loop for the whole height. Badlines leave few cycles and change the timing of the loop, so such effects often use open top and bottom borders, where there are no badlines, or [FLD](#fld). Sprites then show across the whole width of the picture.

## FLD: flexible line distance {#fld}

On the line just before a badline, the program changes YSCROLL so that the low bits of the next line do not match: the badline does not happen, and the VIC-II stays in idle state. Repeating this line after line pushes the next character rows down the screen, by any number of lines, without moving a byte of memory. When the program stops, the next matching line becomes a badline and the display continues where it was.

FLD gaps show the [idle byte](#idle-state). Since there are no badlines in the gap, the processor even gets more cycles. Bouncing logos and screens sliding in from the bottom are often FLD.

## FLI: flexible line interpretation {#fli}

Normally the screen bytes, which give the colours of each cell, are read once per character row. FLI forces a badline on **every** line, by setting YSCROLL to the low bits of the coming line each time, and changes `$D018` on every line to point to a different screen. The VIC-II then reads new colours for each pixel row of each cell: in multicolour bitmap mode, every 4 × 1 block gets its own two screen colours instead of every 4 × 8 cell.

The cost is high: 40 cycles stolen on every line of the FLI area, leaving little time for anything else. The left 3 character columns of each line show wrong colours (the "FLI bug"), because the VIC-II starts reading before the processor has handed over the bus; pictures usually leave them blank or cover them with sprites. FLI pictures need one screen per pixel row of a cell, that is 8 KB of screens next to the 8 KB bitmap.

## VSP: variable screen position {#vsp}

A badline forced in the middle of a line, after the point where the row would normally start, makes the VIC-II begin to read the screen late. The whole display after it is shifted to the right by as many characters as the delay in cycles. Combined with XSCROLL, the screen can scroll horizontally by any amount without copying the screen memory, which makes very fast scrolling games possible.

VSP has a known danger: on some machines the badline started at an unusual moment can corrupt bytes of RAM, depending on the memory chips and their timing. Programs using it keep critical data away from the affected addresses, or use variants proven safe.

## Line crunch {#line-crunch}

The reverse of FLD: by cancelling the badline condition at the right moment of the first line of a character row, the program makes the VIC-II leave that row after a single line and go on with the next one. Each crunched row moves the rest of the screen up by one character row while taking only one raster line. Done at the top of the screen, it scrolls the display vertically by whole rows without moving memory; with VSP it allows scrolling in all directions over a large map.
