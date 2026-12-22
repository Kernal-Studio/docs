# Recipes {#recipes}

Complete examples, to be assembled at `$C000` and started with `SYS 49152`. They name the routines with `.label` and write their texts in PETSCII.

## Print a string {#recipe-print}

```asm
* = $c000
        .label CHROUT = $ffd2

        ldx #0
print:  lda message,x
        beq done        // 0 ends the text
        jsr CHROUT      // X is kept
        inx
        bne print
done:   rts

        .encoding "petscii_upper"
message:
        .text "HELLO FROM THE KERNAL"
        .byte $0d, 0
```

[CHROUT](#chrout) keeps X, so it can serve as index. For texts longer than 255 bytes, use a pointer in the zero page and `lda ($fb),y`.

## Read a key {#recipe-key}

```asm
* = $c000
        .label GETIN  = $ffe4
        .label CHROUT = $ffd2

wait:   jsr GETIN
        beq wait        // 0: no key yet
        cmp #'Q'
        beq quit
        jsr CHROUT      // echo the key
        jmp wait
quit:   rts
```

[GETIN](#getin) returns at once; the loop waits until a key arrives. The keyboard buffer is filled by the IRQ: the program must not run with interrupts disabled. Letters arrive in PETSCII, upper case with the default character set. To read a whole line typed by the user, with editing, call [CHRIN](#chrin) until it returns `$0D`.

## Load a file from drive 8 {#recipe-load}

```asm
* = $c000
        .label SETLFS = $ffba
        .label SETNAM = $ffbd
        .label LOAD   = $ffd5

        lda #1          // logical file (not used by LOAD)
        ldx #8          // drive 8
        ldy #0          // 0: load at the address in X/Y
        jsr SETLFS
        lda #name_end - name
        ldx #<name
        ldy #>name
        jsr SETNAM
        lda #0          // 0: load
        ldx #<$2000
        ldy #>$2000
        jsr LOAD
        bcs error       // A = error code
        stx $fb         // X/Y: end of the data loaded
        sty $fc
        rts
error:  sta $d020       // show the code in the border
        rts

        .encoding "petscii_upper"
name:   .text "PICTURE"
name_end:
```

With `ldy #1` (or any value other than 0) in place of `ldy #0`, [LOAD](#load) uses the address written in the file and ignores X/Y.

## Save a file on drive 8 {#recipe-save}

```asm
* = $c000
        .label SETLFS = $ffba
        .label SETNAM = $ffbd
        .label SAVE   = $ffd8

        lda #<$2000     // start address, in the zero page
        sta $fb
        lda #>$2000
        sta $fc
        lda #1
        ldx #8
        ldy #0          // ignored by a drive
        jsr SETLFS
        lda #name_end - name
        ldx #<name
        ldy #>name
        jsr SETNAM
        lda #$fb        // where the start address is
        ldx #<$3f40     // end + 1: saves $2000-$3f3f
        ldy #>$3f40
        jsr SAVE
        bcs error
        rts
error:  sta $d020
        rts

        .encoding "petscii_upper"
name:   .text "@0:PICTURE"     // @0: replaces an existing file
name_end:
```

[SAVE](#save) returns without error even when the drive refuses the file (disk full, write protected): read the error channel afterwards to be sure.

## Read the drive error channel {#recipe-error-channel}

Channel 15 of a drive returns a line such as `00, OK,00,00` or `62,FILE NOT FOUND,00,00`. This program prints it.

```asm
* = $c000
        .label SETLFS = $ffba
        .label SETNAM = $ffbd
        .label OPEN   = $ffc0
        .label CLOSE  = $ffc3
        .label CHKIN  = $ffc6
        .label CLRCHN = $ffcc
        .label CHRIN  = $ffcf
        .label CHROUT = $ffd2
        .label READST = $ffb7

        lda #15         // logical file 15
        ldx #8          // drive 8
        ldy #15         // command and error channel
        jsr SETLFS
        lda #0          // no name
        jsr SETNAM
        jsr OPEN
        bcs close
        ldx #15
        jsr CHKIN       // error 5 here if there is no drive
        bcs close
read:   jsr CHRIN
        jsr CHROUT      // the output is still the screen
        jsr READST
        beq read        // until the end (bit 6) or an error
close:  jsr CLRCHN
        lda #15
        jsr CLOSE
        rts
```

To send a command to the drive, give it as the name of the file opened on channel 15: `"S0:OLDFILE"` deletes a file, `"I0"` initializes the disk. Reading the channel after the command gives its result.

## Hook the IRQ {#recipe-irq}

```asm
* = $c000
install:
        sei
        lda #<irq
        sta $0314       // CINV
        lda #>irq
        sta $0315
        cli
        rts

irq:    inc $d020       // work done 60 times a second
        jmp $ea31       // then the KERNAL: clock, keyboard, cursor
```

The KERNAL has already saved A, X and Y before jumping through [CINV](c64-memory#cinv), and `$EA31` restores them at the end (see [Interrupt entry](#interrupt-entry)). Since the handler goes on to `$EA31`, the keyboard, the clock and the STOP key keep working. To remove the hook, write `$EA31` back into `$0314-$0315` with interrupts disabled, or call [RESTOR](#restor).
