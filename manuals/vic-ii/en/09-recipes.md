# Recipes {#recipes}

Short programs for the most common tasks, in the syntax of KickAss and KernalKompiler. Each one starts at `$C000` and returns to BASIC: start it with `SYS 49152`.

## A raster interrupt with the KERNAL {#recipe-raster-irq}

The KERNAL stays visible and keeps scanning the keyboard. Two interrupts follow each other: one at line `$80` turns the border red, one at line `$F8` gives it back its light blue and calls the KERNAL's normal work.

```asm
* = $c000
        sei
        lda #$7f
        sta $dc0d           // CIA 1: no more timer interrupts
        lda $dc0d           // drop one that may be pending
        lda #<top
        sta $0314           // the KERNAL jumps through $0314
        lda #>top
        sta $0315
        lda #$80
        sta $d012           // compare line $080...
        lda $d011
        and #$7f            // ...with bit 8 cleared
        sta $d011
        lda #$01
        sta $d01a           // enable the raster interrupt
        cli
        rts

top:    lda #$01
        sta $d019           // acknowledge
        lda #2
        sta $d020           // red border from line $80
        lda #$f8
        sta $d012           // next interrupt at line $F8
        lda #<bottom
        sta $0314
        lda #>bottom
        sta $0315
        jmp $ea81           // restore Y, X, A and return

bottom: lda #$01
        sta $d019
        lda #14
        sta $d020           // light blue again
        lda #$80
        sta $d012
        lda #<top
        sta $0314
        lda #>top
        sta $0315
        jmp $ea31           // KERNAL work: keyboard, cursor, clock
```

Points to note:

- With the KERNAL visible, the processor enters through the KERNAL's handler, which saves A, X and Y and jumps through `$0314`. `$EA81` restores them and returns; `$EA31` first does the KERNAL's periodic work.
- The CIA 1 timer interrupt is disabled, so the KERNAL's work runs once per frame, from `bottom`, instead of 60 times a second: the keyboard still works, but the `TI` clock runs at the frame rate (slower on PAL).
- The colour change shakes by a few pixels from frame to frame: see [Raster timing and jitter](#raster-jitter).
- Without the KERNAL (`$01` = `$35`), the handler is called through `$FFFE-$FFFF` directly, must save and restore the registers itself and ends with `RTI`.

## Moving the screen {#recipe-move-screen}

To put the text screen at `$0C00`, still in bank 0 with the ROM characters, set the screen bits of `$D018` to 3 (`$0C00` / `$0400`) and keep the character bits, then tell the KERNAL:

```asm
* = $c000
        lda $d018
        and #%00001111      // keep the character set
        ora #%00110000      // screen at $0C00
        sta $d018
        lda #$0c
        sta $0288           // HIBASE: the KERNAL prints at $0C00
        jsr $e544           // clear the new screen
        rts
```

To use bank 2 instead (screen at `$8400`, characters from the ROM seen at `$9000`), select the bank in `$DD00`, then point `$D018` to offset `$0400` for the screen and `$1000` for the characters:

```asm
* = $c000
        lda $dd00
        and #%11111100
        ora #%00000001      // bank 2: $8000-$BFFF
        sta $dd00
        lda #$14            // screen offset $0400, characters offset $1000
        sta $d018
        lda #$84
        sta $0288           // HIBASE
        jsr $e544
        rts
```

The colour RAM stays at `$D800`. `$0C00` lies in the BASIC program area: a BASIC program longer than 1 KB would overwrite the screen, or the screen the program. In bank 2, BASIC programs must not grow beyond `$8000` (lower the top of BASIC memory first, see [BASIC memory](c64-memory#basic-memory)). The sprite pointers move with the screen, to `$0FF8` or `$87F8`.

## Showing a sprite {#recipe-sprite}

A filled yellow square in the middle of the screen, with its shape in the cassette buffer at `$0340` (pointer 13 = `$0340` / 64):

```asm
* = $c000
        ldx #62
        lda #$ff
fill:   sta $0340,x         // 63 bytes, all pixels set
        dex
        bpl fill
        lda #13
        sta $07f8           // pointer of sprite 0 (screen at $0400)
        lda #172
        sta $d000           // X = 172
        lda #139
        sta $d001           // Y = 139
        lda $d010
        and #%11111110      // X below 256
        sta $d010
        lda #7
        sta $d027           // yellow
        lda $d015
        ora #%00000001
        sta $d015           // sprite 0 on
        rts
```

From here: change `$D000` and `$D001` every frame (from a raster interrupt) to move it, set its bit in `$D017` and `$D01D` to double its size, or in `$D01C` for a multicolour shape. See [Sprites](#sprites).
