# The TED {#ted}

The TED (Text Editing Device; 7360 on PAL machines, 8360 on NTSC ones) draws the picture, plays the sound, counts three timers, reads the keyboard and joysticks and makes the processor's clock. Its registers are at $FF00-$FF1F.

## Registers {#ted-registers}

| Address | Role |
|---|---|
| $FF00-$FF01 | Timer 1, low and high byte |
| $FF02-$FF03 | Timer 2 |
| $FF04-$FF05 | Timer 3 |
| $FF06 | Bit 6 extended colour, bit 5 bitmap, bit 4 display on, bit 3 25 rows (0: 24), bits 0-2 vertical scroll |
| $FF07 | Bit 7 256 characters without reverse, bit 6 NTSC, bit 4 multicolour, bit 3 40 columns (0: 38), bits 0-2 horizontal scroll |
| $FF08 | Keyboard and joysticks: write the joystick to read, read the rows ([Keyboard](#ted-keyboard)) |
| $FF09 | Interrupts asked: bit 1 raster, bit 3 timer 1, bit 4 timer 2, bit 6 timer 3, bit 7 any of them; writing a 1 clears the bit |
| $FF0A | Interrupts enabled (same bits); bit 0 is bit 8 of the raster line to interrupt on |
| $FF0B | Raster line to interrupt on, bits 0-7 |
| $FF0C-$FF0D | Cursor position, 0 to 999 (bits 8-9 in $FF0C) |
| $FF0E | Voice 1 frequency, bits 0-7 |
| $FF0F | Voice 2 frequency, bits 0-7 |
| $FF10 | Voice 2 frequency, bits 8-9 |
| $FF11 | Bit 7 D/A mode, bit 6 noise on voice 2, bit 5 voice 2 on, bit 4 voice 1 on, bits 0-3 volume (0 to 8) |
| $FF12 | Bits 3-5 bitmap address / 8 KB, bit 2 characters and bitmap read from ROM, bits 0-1 voice 1 frequency, bits 8-9 |
| $FF13 | Bits 2-7 character set address / 1 KB, bit 1 single clock forced, bit 0 (read only) ROM shown |
| $FF14 | Bits 3-7 screen address / 2 KB: attributes there, screen codes 1 KB further |
| $FF15-$FF18 | Background colours 0 to 3 |
| $FF19 | Border colour |
| $FF1A-$FF1B | Character position counter of the row (bits 8-9 in $FF1A) |
| $FF1C-$FF1D | Raster line, 0 to 311 on PAL, 0 to 261 on NTSC (bit 8 in $FF1C); writing moves the beam |
| $FF1E | Horizontal position of the beam, in steps of two pixels |
| $FF1F | Bits 3-6 flash counter, bits 0-2 line within the character row |

## Video modes {#ted-video}

The screen is 40 × 25 characters (320 × 200 pixels) in a frame of 312 lines on PAL, 262 on NTSC. Each character has two bytes: its **screen code** and its **attribute**, 1 KB apart, the attributes first. An attribute holds a colour: bits 0-3 the hue, bits 4-6 the luminance, bit 7 makes the character flash.

| $FF06 bit 6 | $FF06 bit 5 | $FF07 bit 4 | Mode |
|---|---|---|---|
| 0 | 0 | 0 | Text: 128 characters and their reverse (bit 7 of the code), or 256 with $FF07 bit 7 |
| 0 | 0 | 1 | Multicolour text, for characters whose attribute has bit 3 set: pairs of bits give background 0, 1, 2 or the attribute's colour (hues 0-7) |
| 1 | 0 | 0 | Extended colour: bits 6-7 of the code choose one of the four backgrounds, 64 characters |
| 0 | 1 | 0 | Hires bitmap, 320 × 200 |
| 0 | 1 | 1 | Multicolour bitmap, 160 × 200 |

Any other mix shows black.

In the bitmaps, the two bytes of each 8 × 8 cell give its colours: set pixels (hires) and pairs 01 (multicolour) take the hue in the high bits of the screen code and the luminance in bits 0-2 of the attribute; clear pixels and pairs 10 take the hue in the low bits of the code and the luminance in bits 4-6 of the attribute. Pairs 00 and 11 are backgrounds 0 and 1.

The TED draws the **cursor** itself: the character at the position in $FF0C-$FF0D is shown reversed every other flash period, outside the multicolour and extended colour modes. Flashing characters and the cursor change state each time the counter in $FF1F wraps: 16 frames on, 16 off.

The character set and the bitmap can be read from the ROM ($FF12 bit 2): the KERNAL's character sets are at $D000 (upper case and graphics) and $D400 (lower case) of its ROM.

## Colours {#ted-colours}

A colour is a byte: bits 0-3 the **hue**, bits 4-6 the **luminance** (0 dark to 7 bright). Hue 0 is black at every luminance, hue 1 is a grey; that gives 121 different colours.

| Hue | Colour | Hue | Colour |
|---|---|---|---|
| 0 | Black | 8 | Orange |
| 1 | White (grey) | 9 | Brown |
| 2 | Red | 10 | Yellow-green |
| 3 | Cyan | 11 | Pink |
| 4 | Purple | 12 | Blue-green |
| 5 | Green | 13 | Light blue |
| 6 | Blue | 14 | Dark blue |
| 7 | Yellow | 15 | Light green |

BASIC's [COLOR](#color) numbers the hues from 1: COLOR 1 is hue 0.

## Raster and interrupts {#ted-interrupts}

The TED has one interrupt line, to the processor's IRQ: the raster line of $FF0A bit 0 and $FF0B, and the end of count of each timer. $FF09 tells which ones have happened; an interrupt reaches the processor while one of them is also enabled in $FF0A. Writing to $FF09 with a bit at 1 acknowledges that source. There is no NMI.

The KERNAL uses the raster interrupt for its 60 or 50 Hz work: keyboard, clock, flashing cursor, sound durations.

## Timers {#ted-timers}

Three 16-bit timers count down once every single-clock cycle (886,724 times a second on PAL, 894,886 on NTSC). Writing the low byte stops a timer; writing the high byte starts it. At 0, a timer asks its interrupt; timer 1 then starts again from the value last written, timers 2 and 3 go on from $FFFF. Reading gives the current count.

## Clock {#ted-clock}

The processor runs at **double clock**, 1.77 MHz on PAL, while the TED draws the border and the lines without characters, and at **single clock**, half that, during the 25 rows of the screen, when the TED needs the bus to read the characters. At the start of each character row, the TED also holds the processor for most of two lines to read the codes and attributes. Setting $FF13 bit 1 keeps it at single clock everywhere; switching the display off ($FF06 bit 4) gives the double clock everywhere and speeds programs up.

## Sound {#ted-sound}

Two voices: voice 1 plays a square wave, voice 2 a square wave or a noise ($FF11 bit 6). Each one counts from its 10-bit frequency value up to 1023 and then changes level, so that a value `f` gives `clock / (16 × (1023 − f))` Hz: with the PAL clock of 1,773,447 Hz, 110,840 / (1023 − f). The volume (0 to 8) applies to both. In D/A mode ($FF11 bit 7) the enabled voices stay high and the volume alone sets the output: that is how digitized sound is played.

## Keyboard and joysticks {#ted-keyboard}

The keyboard is a matrix of 8 columns by 8 rows. A program writes the columns to scan (a 0 per selected column) to $FD30, writes $FF to $FF08 so that no joystick is selected, then reads the rows at $FF08: a 0 bit is a key down in one of the selected columns.

The joysticks use the same row lines. Writing to $FF08 with bit 2 at 0 selects joystick 1, with bit 1 at 0 joystick 2; reading $FF08 then gives bits 0-3 up, down, left and right, bit 6 the fire button of joystick 1 and bit 7 that of joystick 2, all at 0 when pressed.
