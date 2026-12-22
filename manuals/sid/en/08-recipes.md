# Recipes {#recipes}

Short programs in Kick Assembler syntax, for a PAL machine. Each one can be assembled on its own and started with `SYS 49152`.

## Play a note {#recipe-note}

Clears the SID, then plays an A (440 Hz) with a triangle on voice 1, and releases it after about a second.

```text
        * = $c000
        ldx #$18
        lda #$00
clear:  sta $d400,x       // all 25 write-only registers to 0
        dex
        bpl clear

        lda #$0f
        sta $d418         // volume 15, no filter
        lda #$45
        sta $d400         // frequency $1D45: A4 on PAL
        lda #$1d
        sta $d401
        lda #$09
        sta $d405         // attack 0 (2 ms), decay 9 (750 ms)
        lda #$a9
        sta $d406         // sustain 10 ($AA), release 9 (750 ms)
        lda #$11
        sta $d404         // triangle, GATE on: the note starts

        ldx #50           // wait 50 frames (about 1 s on PAL)
wait:   lda $d012
        cmp #$ff
        bne wait          // wait for raster line 255...
line:   lda $d012
        cmp #$ff
        beq line          // ...and for its end: once per frame
        dex
        bne wait

        lda #$10
        sta $d404         // triangle, GATE off: the release starts
        rts
```

The voice keeps sounding during the release, after `RTS`. To play another note, write its frequency, then `$10` and `$11` again to the control register (or keep `$11` for a legato, without a new attack).

## A sound effect {#recipe-effect}

An explosion: noise on voice 1, a fast attack, a long decay down to a sustain of 0, so that the sound dies by itself without the program having to clear GATE. Clearing GATE before the next explosion lets it start again with a new attack.

```text
        * = $c000
        lda #$0f
        sta $d418         // volume 15
        lda #$00
        sta $d400
        lda #$06
        sta $d401         // low noise: a rumble
        lda #$0a
        sta $d405         // attack 0, decay 10 (1.5 s)
        lda #$00
        sta $d406         // sustain 0, release 0
        lda #$80
        sta $d404         // noise, GATE off (restarts the envelope)
        lda #$81
        sta $d404         // noise, GATE on: boom
        rts
```

A higher frequency (`$20` or more in `$D401`) gives a hiss rather than a rumble; a shorter decay (2 or 3) a drum. For a laser or a falling whistle, use a pulse or a sawtooth instead of the noise and lower the frequency a little every frame, from an interrupt as in the [music player](#recipe-player).

## Random numbers {#recipe-random}

Sets voice 3 as a noise generator once, then fills the screen with random characters. The voice stays silent: its GATE is never set.

```text
        * = $c000
        lda #$ff
        sta $d40e         // voice 3: frequency $FFFF
        sta $d40f
        lda #$80
        sta $d412         // noise, GATE off

        ldx #$00
fill:   lda $d41b         // random byte
        sta $0400,x
        nop               // 4 NOPs: reads 17 cycles apart
        nop
        nop
        nop
        lda $d41b
        sta $0500,x
        nop
        nop
        nop
        nop
        lda $d41b
        sta $0600,x
        nop
        nop
        nop
        nop
        lda $d41b
        sta $06e8,x
        nop
        nop
        inx
        bne fill
        rts
```

The noise changes about every 16 cycles, hence the `NOP`s: without them, two reads 9 cycles apart would often return the same byte. For a number in a range, mask the byte (`AND #$0F` for 0 to 15) or, for a range that is not a power of two, retry while the value is too large.

## A music player on the KERNAL interrupt {#recipe-player}

A minimal player for one voice. It hooks the KERNAL's interrupt (called 60 times a second, on PAL as on NTSC, by timer A of CIA 1), reads a table of notes and durations, and does a [hard restart](#hard-restart) two calls before each note to avoid the [ADSR bug](#adsr-bug). Start it with `SYS 49152`; the music plays while BASIC goes on.

```text
        .const SID = $d400
        * = $c000

init:   sei
        lda #<irq
        sta $0314         // KERNAL IRQ vector
        lda #>irq
        sta $0315
        ldx #$18
        lda #$00
clear:  sta SID,x
        dex
        bpl clear
        lda #$0f
        sta SID+24        // volume 15
        lda #$00
        sta pos
        lda #3            // first note in 3 calls
        sta wait
        cli
        rts

irq:    jsr play
        jmp $ea31         // continue with the KERNAL's interrupt

play:   dec wait
        beq note
        lda wait
        cmp #2
        bne done
        lda #$00          // hard restart, 2 calls before the note:
        sta SID+5         // fastest rates
        sta SID+6
        lda #$40
        sta SID+4         // pulse, GATE off
done:   rts

note:   ldx pos
        lda song,x        // note number, $FF = end of the song
        cmp #$ff
        bne play1
        ldx #0            // back to the start
        lda song
play1:  tay
        lda freqlo,y
        sta SID+0
        lda freqhi,y
        sta SID+1
        lda #$00
        sta SID+2
        lda #$08
        sta SID+3         // pulse width $800: square
        lda #$09
        sta SID+5         // attack 0, decay 9
        lda #$41
        sta SID+4         // pulse, GATE on
        lda #$a9
        sta SID+6         // sustain 10, release 9
        lda song+1,x      // duration in calls of 1/60 s (3 or more)
        sta wait
        inx
        inx
        stx pos
        rts

pos:    .byte 0
wait:   .byte 0

        // note number, duration in 1/60 s
song:   .byte 0,12, 1,12, 2,12, 3,12, 4,24, 4,24
        .byte 5,12, 5,12, 5,12, 5,12, 4,48
        .byte $ff

        // C4 D4 E4 F4 G4 A4 B4 C5, PAL
freqlo: .byte $67, $89, $ed, $3b, $13, $45, $da, $ce
freqhi: .byte $11, $13, $15, $17, $1a, $1d, $20, $22
```

To extend it:

- more voices: the same code three times, with offsets 0, 7 and 14 and their own `pos`, `wait` and song;
- effects: change the pulse width, the frequency (vibrato, slides) or the cutoff of the filter at each call;
- a complete note table: generate it with the formula of [Note values](#note-table);
- NTSC: the interrupt also comes 60 times a second, but the note values differ; a player meant for both reads the machine type in [`PALNTS`](c64-memory#palnts) and chooses its table;
- tempo: most C64 music is played once per frame from a raster interrupt, 50 times a second on PAL; a tune written that way plays 20 % faster from the KERNAL's 60 Hz interrupt.

Before returning to BASIC for good, restore the vector (`$EA31` in `$0314-$0315`) with interrupts disabled, and clear the volume.
