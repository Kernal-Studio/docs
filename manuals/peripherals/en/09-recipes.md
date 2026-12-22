# Recipes {#recipes}

Short routines in Kick Assembler syntax (the built-in KernalKompiler accepts them too). They assume the usual memory map, KERNAL and I/O visible (`$01` = `$37`), unless stated otherwise.

## Reading the drive's error channel {#recipe-error-channel}

Opens the command channel of drive 8, sends a command, and prints the drive's answer, for example `00, OK,00,00`. With nothing between `cmd` and `cmd_end`, it only reads the current status.

```asm
read_status:
        lda #15          // logical file 15
        ldx #8           // device 8
        ldy #15          // secondary address 15: command channel
        jsr $ffba        // SETLFS
        lda #cmd_end-cmd // length of the command
        ldx #<cmd
        ldy #>cmd
        jsr $ffbd        // SETNAM: the command is the file name
        jsr $ffc0        // OPEN: sends the command
        bcs close
        ldx #15
        jsr $ffc6        // CHKIN: read from file 15
        bcs close
next:   jsr $ffcf        // CHRIN: one character of the answer
        jsr $ffd2        // CHROUT: print it
        cmp #13          // end of the line?
        beq close
        lda $90          // STATUS
        beq next         // 0: more to read
close:  jsr $ffcc        // CLRCHN: back to keyboard and screen
        lda #15
        jsr $ffc3        // CLOSE
        rts

        .encoding "petscii_upper"
cmd:    .text "I0"       // initialise; leave empty to read the status only
cmd_end:
```

The first two characters are the error code: a first character `"0"` means success (`00`, `01`), anything else an error (see [DOS error codes](#dos-errors)). The KERNAL routines are described in [OPEN](kernal#open), [CHKIN](kernal#chkin) and [CHRIN](kernal#chrin).

## Reading a joystick {#recipe-joystick}

Moves two coordinates with joystick 2 and tells whether fire is pressed. The value read is inverted so that 1 means "active".

```asm
joystick:
        lda $dc00        // joystick 2 (joystick 1: $dc01)
        eor #$ff         // 1 = active
        and #%00011111
        sta joy
        lsr              // bit 0: up
        bcc no_up
        dec ypos
no_up:  lsr              // bit 1: down
        bcc no_down
        inc ypos
no_down:
        lsr              // bit 2: left
        bcc no_left
        dec xpos
no_left:
        lsr              // bit 3: right
        bcc no_right
        inc xpos
no_right:
        lsr              // bit 4: fire, now in the carry
        rts              // carry set: fire pressed

joy:    .byte 0
xpos:   .byte 0
ypos:   .byte 0
```

Call it once per frame. Bits 0-4 of `$DC00` must have been written at 1, as the KERNAL leaves them (see [joysticks](#joysticks)).

## Reading a paddle {#recipe-paddle}

Reads both paddles of control port 1 and their fire buttons. Interrupts are disabled so that the KERNAL's keyboard scan does not change the port selection.

```asm
paddles:
        sei
        lda #%01111111   // bits 7-6 = %01: measure port 1
        sta $dc00
        ldx #0           // wait for two 512-cycle measurements
wait:   nop
        dex
        bne wait         // 256 × 7 cycles
        lda $d419        // POTX: paddle X
        sta pad_x
        lda $d41a        // POTY: paddle Y
        sta pad_y
        lda $dc01        // fire buttons of port 1
        and #%00001100   // bit 2: paddle X, bit 3: paddle Y (0 = pressed)
        sta pad_fire
        cli
        rts

pad_x:    .byte 0
pad_y:    .byte 0
pad_fire: .byte 0
```

For port 2, write `%10111111` and read the buttons in `$DC00`. The loop lasts about 1,800 cycles, a little more than three measurements.

## Testing one key {#recipe-key}

Tells whether SPACE is held, without the KERNAL's buffer. SPACE is in column 7 (PA7) and row 4 (PB4) of the [matrix](#keyboard-matrix).

```asm
space_held:
        sei              // the KERNAL scan must not change $dc00 meanwhile
        lda #%01111111   // select column 7 only
        sta $dc00
        lda $dc01        // rows of that column
        ldx #$7f
        stx $dc00        // what the KERNAL leaves between scans
        cli
        and #%00010000   // row 4
        rts              // Z set: SPACE held
```

Joystick 1 pulls the same rows: its fire button also reads as SPACE here. To tell them apart, read `$DC01` with `$FF` in `$DC00` too: a row that is already low then is the joystick.

## A minimal cartridge {#recipe-cartridge}

An 8 KB cartridge at `$8000` that starts by itself, sets up the machine with the routines a normal reset calls, prints a message and flashes the border. The KERNAL has already disabled interrupts, set the stack and cleared decimal mode when it jumps to `cold`.

```asm
        * = $8000
        .word cold       // $8000: cold start, after a reset
        .word warm       // $8002: warm start, after RESTORE
        .byte $c3, $c2, $cd, $38, $30   // "CBM80" signature

cold:   jsr $fda3        // IOINIT: CIAs, SID, processor port
        jsr $fd50        // RAMTAS: clears pages 0, 2 and 3, finds the RAM
        jsr $fd15        // RESTOR: KERNAL vectors
        jsr $ff5b        // CINT: VIC-II and screen editor
        cli
        ldx #0
print:  lda message,x
        beq loop
        jsr $ffd2        // CHROUT
        inx
        bne print
loop:   inc $d020        // border colour
        jmp loop

warm:   pla              // RESTORE: the KERNAL pushed A, X and Y
        tay
        pla
        tax
        pla
        rti              // ignore the key

        .encoding "petscii_upper"
message:
        .text "HELLO FROM THE CARTRIDGE"
        .byte 13, 0

        .fill $a000 - *, $ff   // fill the 8 KB
```

Assemble it as a raw binary of 8,192 bytes, without the two bytes of load address of a PRG (option `-binfile` of KickAss). To make a [CRT file](#crt), put these 80 bytes in front of it: the header for a generic 8K cartridge (type 0, EXROM 0, GAME 1), then a CHIP packet for one ROM of `$2000` bytes at `$8000`.

```text
43 36 34 20 43 41 52 54 52 49 44 47 45 20 20 20   "C64 CARTRIDGE   "
00 00 00 40 01 00 00 00 00 01 00 00 00 00 00 00   header length, version, type 0, EXROM, GAME
44 45 4D 4F 00 00 00 00 00 00 00 00 00 00 00 00   name "DEMO"
00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
43 48 49 50 00 00 20 10 00 00 00 00 80 00 20 00   "CHIP", length, ROM, bank 0, $8000, $2000
```

Load a program… in Kernal Studio accepts the `.crt` file and restarts the C64 with the cartridge plugged in.
