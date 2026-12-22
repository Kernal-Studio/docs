# Recipes {#recipes}

These programs are complete: each one is a whole source, ready to assemble. They start with the same BASIC line, explained in [A first program](#first-program).

## Writing a text on the screen {#recipe-text}

```asm run
* = $0801
        .word next, 10
        .byte $9e
        .text "2064"
        .byte 0
next:   .word 0

* = $0810
        .const ROW = 12
        .const COLUMN = 15
        .label place = $0400 + ROW * 40 + COLUMN

start:  ldx #0
print:  lda message,x
        beq done
        sta place,x
        inx
        bne print
done:   jmp done

        .encoding "screencode_upper"
message:
        .text "FINISH HIM"
        .byte 0
```

The screen memory starts at $0400 and has 40 characters per row. The text ends with a zero, which `beq` detects. Since X is a single byte, the text is limited to 255 characters.

## Printing with the Kernal {#recipe-chrout}

```asm run
* = $0801
        .word next, 10
        .byte $9e
        .text "2064"
        .byte 0
next:   .word 0

* = $0810
        .label CHROUT = $ffd2
        .const CLEAR = 147

start:  lda #CLEAR
        jsr CHROUT
        ldx #0
print:  lda message,x
        beq done
        jsr CHROUT
        inx
        bne print
done:   rts

        .encoding "petscii_upper"
message:
        .text "HELLO WORLD"
        .byte 13, 0
```

CHROUT prints the character held in A at the cursor position, and also obeys control codes: 147 clears the screen, 13 goes to the next line. The text is in PETSCII this time, and `rts` returns to BASIC.

## One program for PAL and NTSC {#recipe-pal-ntsc}

```asm run
* = $0801
        .word next, 10
        .byte $9e
        .text "2064"
        .byte 0
next:   .word 0

* = $0810
        .label CHROUT = $ffd2

start:  ldx #0
print:  lda message,x
        beq done
        jsr CHROUT
        inx
        bne print
done:   rts

        .encoding "petscii_upper"
message:
#if NTSC
        .text "BUILT FOR NTSC: 60 FRAMES A SECOND"
#elif PAL
        .text "BUILT FOR PAL: 50 FRAMES A SECOND"
#else
        .text "BUILT WITHOUT A STANDARD"
#endif
        .byte 13, 0
```

The IDE defines `PAL` or `NTSC` according to the standard of the project ([PAL and NTSC](#pal-ntsc)). A program that counts frames, waits for a raster line or plays music at a fixed speed needs its values for each standard: an NTSC screen has 263 lines and 60 frames a second, a PAL one 312 lines and 50 frames. Built outside the IDE, neither symbol is defined, hence the `#else`.

## Filling the screen {#recipe-fill}

```asm run
* = $0801
        .word next, 10
        .byte $9e
        .text "2064"
        .byte 0
next:   .word 0

* = $0810
        .label screen = $0400
        .label colors = $d800

start:  ldx #0
fill:   lda #160            // solid block
        sta screen,x
        sta screen + $100,x
        sta screen + $200,x
        sta screen + $2e8,x
        lda #2              // red
        sta colors,x
        sta colors + $100,x
        sta colors + $200,x
        sta colors + $2e8,x
        inx
        bne fill
        jmp *
```

The screen holds 1000 characters, but X counts only to 255: four blocks of 256 are written at once. The last one starts at $2e8 (744) so as to end exactly at the 1000th character, without touching the sprite pointers that follow.

## Copying a large area {#recipe-copy}

```asm run
* = $0801
        .word next, 10
        .byte $9e
        .text "2064"
        .byte 0
next:   .word 0

* = $0810
        .label from = $fb   // two bytes in the zero page
        .label to = $fd
        .const PAGES = 4

start:  lda #<$a000
        sta from
        lda #>$a000
        sta from + 1
        lda #<$0400
        sta to
        lda #>$0400
        sta to + 1

        ldx #PAGES
        ldy #0
copy:   lda (from),y
        sta (to),y
        iny
        bne copy
        inc from + 1        // next page
        inc to + 1
        dex
        bne copy
        jmp *
```

The addresses are in the zero page, where `(address),y` can use them. Y runs through one page of 256 bytes, then the high bytes of both addresses move on. Here the start of the BASIC ROM is copied to the screen, which makes the result visible.

## A raster bar {#recipe-raster}

```asm run
* = $0801
        .word next, 10
        .byte $9e
        .text "2064"
        .byte 0
next:   .word 0

* = $0810
        .label border = $d020
        .label background = $d021
        .const TOP = 100
        .const BOTTOM = 130

start:  sei
        lda #$7f
        sta $dc0d           // no more timer interrupts
        lda $dc0d
        lda $d011
        and #$7f            // raster line below 256
        sta $d011
        lda #TOP
        sta $d012
        lda #<top
        sta $0314
        lda #>top
        sta $0315
        lda #1
        sta $d01a           // raster interrupts
        cli
        jmp *

top:    lda #2              // red
        sta border
        sta background
        lda #BOTTOM
        sta $d012
        lda #<bottom
        sta $0314
        lda #>bottom
        sta $0315
        asl $d019           // interrupt handled
        jmp $ea81

bottom: lda #0
        sta border
        sta background
        lda #TOP
        sta $d012
        lda #<top
        sta $0314
        lda #>top
        sta $0315
        asl $d019
        jmp $ea31           // the Kernal's routine: keyboard, cursor
```

The video chip interrupts the processor at line 100, then at line 130. Each routine changes the colors and prepares the other one. The edges of the bar flicker a little: perfectly still edges require counting cycles.

## Displaying a sprite {#recipe-sprites}

A sprite is 63 bytes (21 rows of 3 bytes), aligned on 64. This one is a solid block:

```asm run
* = $0801
        .word next, 10
        .byte $9e
        .text "2064"
        .byte 0
next:   .word 0

* = $0810
start:  lda #player / 64    // which 64-byte block
        sta $07f8
        lda #160
        sta $d000           // X
        sta $d001           // Y
        lda #1
        sta $d027           // white
        sta $d015           // sprite 0 on
        jmp *

* = $2000
player: .fill 63, $ff
```

`player / 64` is valid below $4000, in the memory that the video chip sees at startup.
