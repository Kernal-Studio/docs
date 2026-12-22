# Timing {#timing}

The VIC-II generates the clock of the whole machine: the processor runs at the speed of one character of 8 pixels. Every clock cycle has two halves. In the first one (phi1) the VIC-II reads memory: character or bitmap data, sprite pointers and data, or a DRAM refresh address. In the second one (phi2) the processor normally has the bus. This sharing costs the processor nothing, except on the lines where the VIC-II needs the second half too: then it stops the processor.

## Lines and frames {#frame-timing}

| | PAL | NTSC |
|---|---|---|
| Chip, first generation | 6569 | 6567R8 |
| Chip, later generation | 8565 | 8562 |
| Processor clock | 985 248 Hz | 1 022 727 Hz |
| Cycles per line | 63 | 65 |
| Lines per frame | 312 | 263 |
| Cycles per frame | 19 656 | 17 095 |
| Frames per second | about 50.1 | about 59.8 |

The very first NTSC machines have a 6567R56A, with 64 cycles per line and 262 lines; programs with cycle-exact timing for NTSC usually target the 6567R8.

Counted in sprite X coordinates, a line is 8 pixels per cycle: 504 positions on PAL, 520 on NTSC. Only part of the lines and of each line is visible: the rest is the blanking, where the monitor's beam returns. The number of cycles in a frame is what a program has to share between its own work and the VIC-II.

## Badlines {#badlines}

The text screen gives 40 bytes of screen memory and 40 of colour RAM per character row. The VIC-II reads them once, on the first line of the row, and keeps them in an internal buffer for the 7 next lines. Since its phi1 half is already busy with the character data, it takes the phi2 half too during 40 cycles: the processor is stopped. Such a line is a **badline**.

A line is a badline when all these hold:

- the raster line is between `$30` and `$F7`;
- its 3 low bits are equal to YSCROLL (bits 0-2 of `$D011`);
- DEN (bit 4 of `$D011`) was set during at least one cycle of line `$30` in this frame.

With the default YSCROLL of 3, the badlines are `$33`, `$3B`, `$43`… `$F3`: 25 per frame, one per character row. The bitmap modes have badlines too: the screen bytes give the colours.

On a PAL badline, the VIC-II reads the screen during cycles 15 to 54. It warns the processor 3 cycles earlier (see [BA and AEC](#ba-aec)), so the processor loses between 40 and 43 cycles of the 63, depending on the instruction it was running. Code timed by counting cycles must count the badlines it crosses, or avoid them.

Since the condition is checked on every cycle, a program can create a badline where there would not be one, or prevent one, by writing YSCROLL at the right moment. The demo effects [FLD](#fld), [FLI](#fli), [VSP](#vsp) and [line crunch](#line-crunch) all come from this.

## Sprite DMA {#sprite-dma}

Each sprite displayed on a line needs 4 reads per line: its pointer and 3 bytes of shape. The pointer and one byte use phi1, the two other bytes use the phi2 halves of two cycles, which the processor loses.

The cycles are at fixed places in the line. On PAL, the pointer of sprite 0 is read in cycle 58, and the next sprites follow every 2 cycles: sprites 0 to 2 at the end of the line, sprites 3 to 7 at the start of the next one. As for badlines, the processor is warned 3 cycles before the first sprite.

The cost on a line where sprites are displayed is roughly:

| Sprites on the line | Cycles lost |
|---|---|
| None | 0 |
| One | about 5 (2, plus the 3 warning cycles) |
| All eight | about 19 (16, plus 3) |

Sprites close in number share the warning cycles; sprites far apart (for example 0 and 7) may each need their own. These cycles come in addition to a badline when both fall on the same line.

## BA and AEC {#ba-aec}

Two signals of the VIC-II control the processor:

- **BA** (bus available) goes low 3 cycles before the VIC-II needs phi2. It is wired to the RDY input of the 6510, which then stops at its next **read** cycle. Writes are not stopped, and an instruction can write up to 3 cycles in a row (an interrupt pushes 3 bytes on the stack, `JSR` 2, a read-modify-write instruction writes twice): the 3 cycles of warning let these writes complete.
- **AEC** (address enable control) gives the address bus to the VIC-II. It is low in every phi1 half and, while BA is low and the 3 cycles have passed, in phi2 too.

The processor thus stops at its first read after BA goes low: 3 cycles before the VIC-II takes the bus, or fewer when it still had writes to do. The number of cycles lost varies with the instruction being run, one more source of [jitter](#raster-jitter) for a raster routine.

## Two generations of the VIC-II {#generations}

The VIC-II was made in two generations, compatible for nearly all programs:

| Standard | First generation | Later generation |
|---|---|---|
| PAL | 6569 | 8565 |
| NTSC | 6567R8 | 8562 |

The first generation is in the original C64 (the "breadbin"); the later one in the C64C and the late boards. Timing, modes and registers are the same. The differences a programmer may meet:

- **Grey dots.** On the later chips, writing a colour register (`$D020-$D02E`, even with the value it already holds) turns light grey for one pixel the spot being drawn with that register at that moment. Raster bars that change `$D020` or `$D021` in the visible area then show small grey marks. A write made while the register is not being drawn (for example the background colour while the beam is in the border) leaves no mark.
- **Light pen.** The X position latched in `$D013` is one less on the later chips.
- **Colours.** The colours look slightly different on screen.
- **Mode changes in the middle of a line** (writing ECM, BMM or MCM while the line is drawn) show at slightly different pixels, which only matters to cycle-exact effects.
