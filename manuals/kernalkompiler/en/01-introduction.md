# KernalKompiler {#introduction}

KernalKompiler is an assembler for the Commodore 64. It turns a `.asm` source into a program (`.prg`), with no external tool: no Java, nothing to install.

It knows the instructions of the processor, labels, constants, data and little else. That is deliberate: what you write is what ends up in memory, byte for byte.

## KernalKompiler or KickAss {#choose}

KernalKompiler covers the essentials; KickAss goes much further:

| | KernalKompiler | KickAss |
|---|---|---|
| Installation | none | Java and `KickAss.jar` |
| Instructions, labels, data, imports | yes | yes |
| Macros, loops, conditions, functions | no | yes |
| Segments, scopes, scripts | no | yes |

KernalKompiler reads a **strict subset** of the KickAss language: a source that builds with KernalKompiler also builds with KickAss, unchanged, and gives the same bytes. The reverse is not true. Starting here closes no door: see [Moving to KickAss](#moving-to-kickass).

## A first program {#first-program}

This program turns the border and the background black:

```asm
* = $0801 "BASIC stub"
        .word next      // address of the next BASIC line
        .word 10        // line number
        .byte $9e       // SYS
        .text "2064"    // $0810 in decimal
        .byte 0         // end of the line
next:   .word 0         // end of the BASIC program

* = $0810 "Program"
start:  lda #0
        sta $d020       // border
        sta $d021       // background
        rts
```

The first part is a one-line BASIC program, `10 SYS 2064`, written byte by byte. It lets `RUN` start the machine code placed at $0810 (2064 in decimal). It is the same in nearly every program and can be copied as it is.

## The program produced {#build}

The result is a `.prg` file: two bytes of load address, low byte first, then the content of the memory from the lowest address used to the highest one. It is the format the C64 loads with `LOAD "NAME",8,1`.

If there is at least one error, no program is produced.
