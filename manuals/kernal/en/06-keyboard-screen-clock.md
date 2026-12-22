# Keyboard, screen and clock {#keyboard-screen-clock}

The routines of the keyboard, of the cursor and of the jiffy clock. [SCNKEY](#scnkey) and [UDTIM](#udtim) are called 60 times a second by the IRQ of the KERNAL: a program needs them only when it replaces this IRQ.

## SCNKEY {#scnkey}

Address `$FF9F`. Scans the keyboard.

| | |
|---|---|
| Inputs | none |
| Outputs | the key pressed, if any, is added to the keyboard buffer |
| Registers changed | A, X, Y |
| Prepare with | [IOINIT](#ioinit) (CIA 1 ports) |
| Errors | none |

Reads the keyboard matrix through CIA 1, handles SHIFT, CTRL and the Commodore key, and the key repeat, then puts the PETSCII code of a new key in the keyboard buffer ([KEYD](c64-memory#keyd), count in [NDX](c64-memory#ndx)). A program whose own IRQ does not go through the KERNAL handler calls it to keep [GETIN](#getin) working.

The matrix code of the key held down is left in [SFDX](c64-memory#sfdx) (`$CB`, 64 when no key) and the state of SHIFT, Commodore and CTRL in [SHFLAG](c64-memory#shflag) (`$028D`, bits 0, 1 and 2). The choice of the decoding table goes through the vector [KEYLOG](c64-memory#keylog) (`$028F`), set by [CINT](#cint): a program can redirect it to change the layout of the keyboard. SHIFT and Commodore pressed together switch between the two character sets, unless [MODE](c64-memory#mode) (`$0291`) forbids it.

```asm
myirq:  // ... own work ...
        jsr $ff9f       // SCNKEY
        jsr $ffea       // UDTIM
        jmp $ea81       // restore the registers, return from the interrupt
```

## STOP {#stop}

Address `$FFE1`, through the vector [ISTOP](c64-memory#istop) (`$0328`). Tests the STOP key.

| | |
|---|---|
| Inputs | none |
| Outputs | Z flag (and carry) set if STOP is pressed |
| Registers changed | A, X |
| Prepare with | [UDTIM](#udtim), called by the IRQ |
| Errors | none |

Looks at the value read from the keyboard by [UDTIM](#udtim) ([STKEY](c64-memory#stkey), `$91`). When STOP is pressed, the routine also does [CLRCHN](#clrchn) and empties the keyboard buffer, then returns with the Z flag set; otherwise only A is changed. STOP is seen only when it is the single key pressed in its column of the keyboard matrix: holding Q, SPACE, CTRL, the Commodore key, 1, 2 or ← at the same time hides it.

[LOAD](#load), [SAVE](#save) and the datasette routines call STOP through the jump table, hence through [ISTOP](c64-memory#istop): a program that points this vector to a routine returning with Z clear makes them impossible to interrupt.

```asm
loop:   // ... work ...
        jsr $ffe1       // STOP
        bne loop        // not pressed: go on
        rts
```

## SCREEN {#screen}

Address `$FFED`. Returns the size of the screen.

| | |
|---|---|
| Inputs | none |
| Outputs | X = columns (40), Y = rows (25) |
| Registers changed | X, Y |
| Prepare with | nothing |
| Errors | none |

Exists so that a program can adapt to machines with other screens; on the C64 the answer is always 40 × 25.

```asm
        jsr $ffed       // SCREEN
        stx columns
```

## PLOT {#plot}

Address `$FFF0`. Reads or sets the cursor position.

| | |
|---|---|
| Inputs | carry: 1 = read, 0 = set; X = row, Y = column when setting |
| Outputs | X = row (0-24), Y = column |
| Registers changed | X, Y, and A when setting |
| Prepare with | nothing |
| Errors | none |

Note the order: X holds the **row** and Y the **column**, the opposite of x/y coordinates. The position is kept in [TBLX](c64-memory#tblx) (`$D6`) and [PNTR](c64-memory#pntr) (`$D3`); the next [CHROUT](#chrout) prints there.

The column is counted in the **logical line**, which can span two screen rows of 40 characters (up to 80 characters). When the row given is the second half of a logical line, PLOT moves the column there by adding 40: reading the position back then gives a column from 40 to 79. When setting, PLOT also computes the pointers to the screen line and the color line, which is why A changes.

```asm
        ldx #12         // row 12
        ldy #15         // column 15
        clc
        jsr $fff0       // PLOT: move the cursor
        lda #'*'
        jsr $ffd2       // CHROUT
```

## SETTIM {#settim}

Address `$FFDB`. Sets the jiffy clock.

| | |
|---|---|
| Inputs | A = low byte, X = middle byte, Y = high byte |
| Outputs | none |
| Registers changed | none |
| Prepare with | nothing |
| Errors | none |

The jiffy clock ([TIME](c64-memory#time), `$A0-$A2`, high byte first in memory) counts the IRQs, 60 per second, and goes back to 0 after 24 hours (5,184,000 ticks). It is the `TI` variable of BASIC. SETTIM disables interrupts while it writes the three bytes, and always ends with `CLI`: interrupts are enabled on return, even if they were disabled before the call.

```asm
        lda #0
        tax
        tay
        jsr $ffdb       // SETTIM: clock to zero
```

## RDTIM {#rdtim}

Address `$FFDE`. Reads the jiffy clock.

| | |
|---|---|
| Inputs | none |
| Outputs | A = low byte, X = middle byte, Y = high byte |
| Registers changed | A, X, Y |
| Prepare with | nothing |
| Errors | none |

Reads the three bytes of [TIME](c64-memory#time) with interrupts disabled, so that they belong to the same tick. The routine then runs into the code of [SETTIM](#settim), which writes the same values back and ends with `CLI`: like SETTIM, RDTIM enables interrupts on return. Inside an interrupt handler or a section run with `SEI`, read `$A0-$A2` directly instead.

```asm
        jsr $ffde       // RDTIM
        sta start       // low byte: 1/60 s steps
```

## UDTIM {#udtim}

Address `$FFEA`. Advances the jiffy clock and reads the STOP key.

| | |
|---|---|
| Inputs | none |
| Outputs | [TIME](c64-memory#time) and [STKEY](c64-memory#stkey) updated |
| Registers changed | A, X |
| Prepare with | nothing |
| Errors | none |

Adds 1 to the jiffy clock, wraps it after 24 hours, and stores the state of the keyboard row of the STOP key for [STOP](#stop). The wrap test is one tick late: the clock keeps the value 5,184,000 (`$4F1A00`, 24:00:00) during one tick before going back to 0, so `TI$` can show `240000` for 1/60 s. The IRQ of the KERNAL calls it at each tick; a program that replaces this IRQ calls it 60 times a second to keep the clock and the STOP key working.

```asm
        jsr $ffea       // UDTIM, from an own IRQ handler
```
