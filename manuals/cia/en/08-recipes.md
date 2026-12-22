# Recipes {#recipes}

Short routines for common tasks, in Kick Assembler syntax. They use CIA 1 unless stated otherwise.

## Reading the keyboard directly {#recipe-keyboard}

With the KERNAL banked out (`$01` = `$35`), nothing scans the keyboard: the program reads the matrix itself. This routine stores one byte per column in `matrix`, a bit at 0 for each key held (see the [key table](#keyboard-matrix)).

```asm
scan_keys:
        lda #$ff
        sta $dc02        // port A: outputs (columns)
        lda #$00
        sta $dc03        // port B: inputs (rows)
        ldx #0
        lda #%11111110   // column 0 first
next:   sta $dc00
        ldy $dc01        // rows of this column
        sty matrix,x
        sec
        rol              // select the next column
        inx
        cpx #8
        bne next
        lda #$ff
        sta $dc00        // no column selected
        rts

matrix: .fill 8, 0
```

A key is then tested with its column and row: SPACE is column 7, row 4, so `lda matrix+7` and `and #%00010000` give 0 when it is held. Call the routine once per frame, from the main loop or from an interrupt handler, but never from two places at once.

Joystick 1 shows up in the rows as keys (see [joysticks and the keyboard](#joystick-conflicts)). To filter it, read `$DC01` with `$FF` in `$DC00` before the scan, and ignore the rows already at 0.

## Reading a joystick {#recipe-joystick}

The switches read 0 when closed; inverting them gives 1 for each active direction, easier to test:

```asm
read_joy2:
        lda $dc00        // joystick 2 (joystick 1: $dc01)
        and #%00011111
        eor #%00011111   // 1 = active
        sta joy
        rts

joy:    .byte 0
```

Then `lsr` moves the bits into the carry one after the other: up, down, left, right, fire. Bits 0-4 of `$DC00` must have been written at 1 (see [joysticks](#joysticks)); a program that scans the keyboard itself writes `$FF` into `$DC00` at the end of its scan.

## A timer interrupt at 50 Hz {#recipe-timer-irq}

This replaces the KERNAL interrupt with a handler called 50 times per second by timer A of CIA 1, with the KERNAL banked out:

```asm
        sei
        lda #$35         // RAM, I/O, RAM
        sta $01
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #$7f
        sta $dc0d        // disable all CIA 1 interrupts
        sta $dd0d        // and those of CIA 2
        lda #<19704      // PAL: 985248 / 50 = 19705 cycles
        sta $dc04
        lda #>19704
        sta $dc05
        lda $dc0e
        and #%10000000   // keep the clock frequency bit
        ora #%00010001   // load, start, continuous
        sta $dc0e
        lda #$81
        sta $dc0d        // enable timer A
        lda $dc0d        // clear old flags
        lda $dd0d
        cli
        // ... the rest of the program

irq:    pha
        txa
        pha
        tya
        pha
        // work done 50 times per second
        lda $dc0d        // acknowledge
        pla
        tay
        pla
        tax
        pla
        rti
```

On an NTSC machine, use a latch of 20454. The rate is close to the screen rate but not equal to it: a PAL frame lasts 312 × 63 = 19,656 cycles. For a handler locked to the screen, use a raster interrupt of the VIC-II, or a latch of 19655 started at a known raster line.

To keep the KERNAL, it is enough to change its timer: write the latch into `$DC04-$DC05` and point `$0314-$0315` to a routine ending with `JMP $EA31`. Everything driven by the interrupt then runs at the new rate, the `TI` clock and the keyboard repeat included.

## Stopping the KERNAL interrupt {#recipe-stop-kernal-irq}

```asm
        sei
        lda #$7f
        sta $dc0d        // disable all CIA 1 interrupts
        lda $dc0d        // clear a pending one
        cli
```

Timer A keeps running, but no longer raises interrupts. The keyboard is no longer scanned (`GETIN` returns nothing), the `TI` clock and the cursor stop. To start it again, write `$81` into `$DC0D`. The KERNAL enables it again by itself in a few routines, such as the tape routines and the warm start of RUN/STOP + RESTORE.

## Measuring time with the clock {#recipe-tod}

For durations from a tenth of second to almost an hour, the time of day clock needs no interrupt:

```asm
start:  lda $dc0e
        ora #%10000000   // 50 Hz mains; and #%01111111 for 60 Hz
        sta $dc0e
        lda $dc0f
        and #%01111111   // writes set the time
        sta $dc0f
        lda #$01         // 1 AM: writing the hours stops the clock
        sta $dc0b
        lda #$00
        sta $dc0a
        sta $dc09
        sta $dc08        // writing the tenths starts it
        rts

stop:   lda $dc0b        // reading the hours latches the time
        lda $dc0a
        sta minutes
        lda $dc09
        sta seconds
        lda $dc08        // reading the tenths releases the latch
        sta tenths
        rts
```

The values are in BCD: `minutes` = `$02`, `seconds` = `$35`, `tenths` = `$07` means 2 minutes 35.7 seconds. For finer measures, use a timer (see [timer B counting timer A](#timer-cascade)).

## Switching the VIC-II bank {#recipe-vic-bank}

```asm
        lda $dd02
        ora #%00000011   // bits 0-1: outputs
        sta $dd02
        lda $dd00
        and #%11111100
        ora #%00000010   // bank 1: $4000-$7FFF
        sta $dd00
```

The value is inverted: `%11` for bank 0, `%10` for bank 1, `%01` for bank 2, `%00` for bank 3 (see [VIC-II banks](c64-memory#vic-banks)). The screen and character set addresses in `$D018` are relative to the new bank (see [screen and character pointers](c64-memory#vic-pointers)); if the KERNAL prints on the moved screen, update `$0288` as well.
