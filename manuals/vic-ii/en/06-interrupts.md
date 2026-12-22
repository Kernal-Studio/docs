# Interrupts {#interrupts}

The VIC-II has four interrupt sources. Each one sets a flag in `$D019`; if the same bit is set in `$D01A`, the VIC-II also pulls the processor's IRQ line low. The CIA 1 timer interrupt of the KERNAL uses the same line, so a handler that leaves both enabled must find out which chip called it.

## Raster register {#raster-register}

The beam position is a line number of 9 bits: bits 0-7 in `$D012`, bit 8 in bit 7 of `$D011` (RST8). The lines go from 0 to 311 on a PAL machine and from 0 to 262 on an NTSC one (see [Frame timing](#frame-timing)). Line 0 is at the top, in the vertical blanking; the display window of 25 rows covers lines `$33` to `$FA`.

The same addresses have two meanings:

- **read**, they give the current line;
- **written**, they set the **compare line**: when the counter reaches it, the raster flag is set. Reading never returns the compare line.

Since bit 7 of `$D011` is part of the compare line, every write to `$D011` sets it too. A program that writes a constant such as `$1B` to `$D011` to change the scroll also moves its raster interrupt into the lines 0-255: keep the bit with a read-modify-write, or set it on purpose.

A compare line that the counter never reaches (above 311 on PAL, above 262 on NTSC) never sets the flag. The KERNAL relies on this: it sets the compare line to 311 and checks whether the flag was set to tell a PAL machine from an NTSC one (see [Values set by the KERNAL](#kernal-init)).

Waiting for a line without interrupts is a simple loop, often used to synchronise with the bottom of the screen:

```asm
wait:
lda $d012
cmp #$fb            // first line of the bottom border (25 rows)
bne wait
```

The test ignores bit 8: on PAL, a value below `$38` matches two lines, one of them above 255, where bit 7 of `$D011` tells them apart.

## Interrupt registers {#interrupt-registers}

| Bit | `$D019` flag | Source |
|---|---|---|
| 0 | IRST | The raster counter has reached the compare line |
| 1 | IMBC | First sprite-background collision since `$D01F` was read |
| 2 | IMMC | First sprite-sprite collision since `$D01E` was read |
| 3 | ILP | The light pen has latched a position (see [Light pen](#light-pen)) |
| 7 | IRQ | At least one flag is set whose bit is also set in `$D01A` |

`$D01A` has the same bits 0-3: 1 enables the interrupt of the source. The flags in `$D019` are set whether the source is enabled or not, so a program can poll them without interrupts.

The raster flag is set at the beginning of the compare line. Writing the compare line while the counter is already on that line sets the flag at once.

## Acknowledging an interrupt {#acknowledging}

A flag stays set, and the IRQ line stays low, until the program **writes a 1** to its bit in `$D019`. Writing 0 changes nothing. If the handler forgets it, the processor takes the interrupt again as soon as it returns, and the machine seems to hang.

Usual ways, all at the start or at the end of the handler:

```asm
lda #$01            // acknowledge the raster flag only
sta $d019

lda #$ff            // acknowledge everything
sta $d019

asl $d019           // read-modify-write: also acknowledges the flags that were set
```

`ASL`, `LSR`, `INC` and `DEC` work because a read-modify-write instruction of the 6510 writes the value it read back first, before the modified one: the flags set at that moment are written as 1.

The CIA 1 interrupt is acknowledged in its own way, by reading `$DC0D`. A handler for the VIC-II alone usually disables the CIA 1 interrupts first (see [A raster interrupt with the KERNAL](#recipe-raster-irq)).

## Raster timing and jitter {#raster-jitter}

The processor only takes an interrupt at the end of the current instruction, and instructions take 2 to 7 cycles. The handler therefore starts a few cycles later on some frames than on others: a colour change made right away shows as a line that shakes horizontally by a few characters. Other delays add to it: the KERNAL code that runs before the jump through `$0314`, and the cycles that the VIC-II steals on a [badline](#badlines) or for [sprites](#sprite-dma).

Changes that only need to happen somewhere in the border or between two character rows do not mind. Effects that need a precise cycle (raster bars inside the display window, opened side borders, [FLI](#fli)) start with a **stable raster** routine. The common techniques are:

- the double interrupt: the first interrupt sets a second one on the next line and waits in a row of `NOP`s, so the second one arrives with at most one cycle of uncertainty, removed by a final comparison with `$D012`;
- reading a CIA timer started in step with the frame, and delaying by its low bits;
- comparing `$D012` at the very end of a line in a loop whose length is tuned to the line length.

## Light pen {#light-pen}

A light pen sees the electron beam pass under its tip and sends a pulse. The VIC-II then records the beam position:

- `$D013` gets the X coordinate divided by 2 (2-pixel steps);
- `$D014` gets the raster line (its low 8 bits);
- the ILP flag (bit 3 of `$D019`) is set, with an interrupt if enabled in `$D01A`.

The light pen input of the VIC-II is wired to **CIA 1 port B, bit 4**, which is also the fire button of **joystick port 1** and a line of the keyboard matrix. Its rules:

- the position is latched on a **falling edge** of the line (high to low), the moment the pen sees light;
- only the **first** edge of a frame is taken; the registers then keep their value until the next frame, so reading once per frame is enough;
- since the fire button and the keyboard pull the same line, pressing fire on port 1 or some keys can latch a position too;
- if the line is still low when a new frame starts (fire held down, for example), the VIC-II latches at once, with line 0 and the X position of the start of the frame, and sets ILP: a program should ignore a position at line 0.

The coordinates match the sprite X coordinate and the raster line roughly, but each pen and monitor adds its own small delay: programs usually ask the user to point at a target once to calibrate, and average a few frames. The later VIC-II generation latches an X one less than the first one (see [Two generations](#generations)). A pen needs a bright enough spot to see the beam: drawing programs often use a light background.
