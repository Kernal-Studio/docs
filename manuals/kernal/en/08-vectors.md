# RAM vectors {#vectors}

The KERNAL does not jump straight to its interrupt handlers and to its main input and output routines: it jumps through addresses stored in RAM, at `$0314-$0333`. By changing one of these addresses, a program puts its own code in place of the routine, or in front of it. [RESTOR](#restor) puts back the default values; [VECTOR](#vector) reads or writes them all at once.

## Vector table {#vector-table}

| Address | Name | Used by | Default |
|---|---|---|---|
| `$0314` | [CINV](c64-memory#cinv) | IRQ | `$EA31` |
| `$0316` | [CBINV](c64-memory#cbinv) | `BRK` instruction | `$FE66` |
| `$0318` | [NMINV](c64-memory#nminv) | NMI (RESTORE key, CIA 2) | `$FE47` |
| `$031A` | [IOPEN](c64-memory#iopen) | [OPEN](#open) | `$F34A` |
| `$031C` | [ICLOSE](c64-memory#iclose) | [CLOSE](#close) | `$F291` |
| `$031E` | [ICHKIN](c64-memory#ichkin) | [CHKIN](#chkin) | `$F20E` |
| `$0320` | [ICKOUT](c64-memory#ickout) | [CHKOUT](#chkout) | `$F250` |
| `$0322` | [ICLRCH](c64-memory#iclrch) | [CLRCHN](#clrchn) | `$F333` |
| `$0324` | [IBASIN](c64-memory#ibasin) | [CHRIN](#chrin) | `$F157` |
| `$0326` | [IBSOUT](c64-memory#ibsout) | [CHROUT](#chrout) | `$F1CA` |
| `$0328` | [ISTOP](c64-memory#istop) | [STOP](#stop) | `$F6ED` |
| `$032A` | [IGETIN](c64-memory#igetin) | [GETIN](#getin) | `$F13E` |
| `$032C` | [ICLALL](c64-memory#iclall) | [CLALL](#clall) | `$F32F` |
| `$032E` | [USRCMD](c64-memory#usrcmd) | not used by the C64 ROM (a monitor command hook on older Commodore machines) | `$FE66` |
| `$0330` | [ILOAD](c64-memory#iload) | [LOAD](#load) | `$F4A5` |
| `$0332` | [ISAVE](c64-memory#isave) | [SAVE](#save) | `$F5ED` |

[LOAD](#load) and [SAVE](#save) first store their parameters (load address, start pointer, end address), then jump through their vector.

## Hooking a vector {#hooking}

To run code before a routine and still let the KERNAL do its work, a program saves the old value of the vector, puts the address of its own code, and ends its code with a jump through the saved value. Chaining this way, rather than jumping to the ROM address, keeps the hooks already installed by other programs (a fast loader, a cartridge).

- Change the two bytes with interrupts disabled (`SEI` … `CLI`): an interrupt that arrives between the two writes would jump to half the old and half the new address. For the I/O vectors, it matters only if an interrupt handler uses them.
- Keep the registers the KERNAL routine expects: when the hook calls the old routine, A, X, Y and the carry must hold the inputs.
- A handler that replaces the routine entirely returns as the routine would (`RTS`, carry and A for the errors).

```asm
        // Count the characters printed by CHROUT.
install:
        lda $0326
        sta old+1
        lda $0327
        sta old+2
        sei
        lda #<count
        sta $0326
        lda #>count
        sta $0327
        cli
        rts

count:  inc counter
        bne old
        inc counter+1
old:    jmp $0000       // address of the previous handler, set by install
counter: .word 0
```

The `jmp $0000` is modified by `install`: `old+1` and `old+2` are the bytes of its address.

## Interrupt entry {#interrupt-entry}

An IRQ or a `BRK` instruction leads the processor to the hardware vector at `$FFFE` ([IRQVEC](c64-memory#irqvec)). The KERNAL handler there pushes A, X and Y on the stack, then jumps through [CBINV](c64-memory#cbinv) for a `BRK` and through [CINV](c64-memory#cinv) for an IRQ. So a handler hooked in CINV finds the registers already saved, and ends with:

- `jmp $ea31` to go on with the work of the KERNAL (clock, STOP key, cursor blink, keyboard scan), which then restores the registers and returns;
- or `jmp $ea81` to only restore the registers and return from the interrupt.

The NMI (RESTORE key, CIA 2) goes through `$FFFA` ([NMIVEC](c64-memory#nmivec)), and the KERNAL jumps through [NMINV](c64-memory#nminv) **without** saving the registers: a handler in NMINV saves and restores what it uses and ends with `RTI`, or jumps to the old value.

The KERNAL IRQ is produced by timer A of CIA 1; the handler at `$EA31` acknowledges it by reading [CIAICR](c64-memory#ciaicr) (`$DC0D`). A handler for another source, such as a raster interrupt of the VIC-II, acknowledges its own source ([VICIRQ](c64-memory#vicirq), `$D019`).

The default value of [CBINV](c64-memory#cbinv) and [USRCMD](c64-memory#usrcmd), `$FE66`, is the warm start of the KERNAL: it calls [RESTOR](#restor) and [IOINIT](#ioinit), resets the screen editor (the part of [CINT](#cint) that does not measure PAL or NTSC), then jumps through `$A002` to the warm start of BASIC, which prints `READY.`. A `BRK` in a program therefore ends it like RUN/STOP and RESTORE, unless a monitor has hooked CBINV.

## Hardware vectors {#hardware-vectors}

The last six bytes of the ROM are read by the processor itself. They are in ROM, so a program changes them only by switching the KERNAL ROM off (see [Banking](c64-memory#banking)) and writing the RAM underneath; the RAM vectors above are the usual way.

| Address | Name | Event | Points to |
|---|---|---|---|
| `$FFFA` | [NMIVEC](c64-memory#nmivec) | NMI: RESTORE key, CIA 2, cartridge | `$FE43` |
| `$FFFC` | [RESETVEC](c64-memory#resetvec) | Power-on and reset | `$FCE2` |
| `$FFFE` | [IRQVEC](c64-memory#irqvec) | IRQ and `BRK` instruction | `$FF48` |

- `$FE43` disables interrupts and jumps through [NMINV](c64-memory#nminv), nothing more.
- `$FCE2` starts the [reset sequence](#reset-sequence).
- `$FF48` saves A, X and Y on the stack, looks at the B flag in the status byte pushed by the processor, and jumps through [CBINV](c64-memory#cbinv) for a `BRK`, through [CINV](c64-memory#cinv) otherwise.

The bytes `$FFF6-$FFF9`, between the jump table and the hardware vectors, are not code: they hold the initials `RRBY`. The byte at `$FF80` gives the version of the KERNAL, `$03` for the ROM 901227-03.

## Reset sequence {#reset-sequence}

At power-on or reset, the code at `$FCE2`:

1. sets the stack pointer to `$FF`, disables interrupts and clears the decimal mode;
2. looks for a cartridge: if the five bytes at `$8004-$8008` hold the signature `CBM80` (`$C3 $C2 $CD $38 $30`), it jumps through `$8000`, the cold start vector of the cartridge, and does nothing else;
3. otherwise calls [IOINIT](#ioinit), [RAMTAS](#ramtas), [RESTOR](#restor) and [CINT](#cint), enables interrupts, and jumps through `$A000` to the cold start of BASIC.

A cartridge that starts this way runs before RAMTAS and RESTOR: it calls the initialization routines it needs itself.

## RUN/STOP and RESTORE {#restore-key}

The RESTORE key is wired to the NMI line, as is the interrupt output of CIA 2, which the RS-232 port uses. The default handler of [NMINV](c64-memory#nminv), at `$FE47`, saves A, X and Y, then:

- if CIA 2 caused the NMI, it handles the RS-232 transfer and returns;
- otherwise (RESTORE key), if a cartridge with the `CBM80` signature is present, it jumps through `$8002`, the warm start vector of the cartridge;
- otherwise it reads the STOP key: when STOP is held, it does the warm start at `$FE66` described above; when it is not, it returns, and RESTORE alone has no effect.

A program that wants to ignore RESTORE points NMINV to an `RTI`.

## ROM entry points outside the table {#rom-entry-points}

Programs often jump to a few addresses inside the KERNAL that are not in the jump table. The addresses below are those of the ROM 901227-03 described here, and they are **not** guaranteed: other ROM versions, other machines and modified KERNALs may move them. Prefer the jump table and the RAM vectors when there is a choice.

| Address | What it does |
|---|---|
| `$EA31` | Default IRQ handler: clock, STOP key, cursor blink, cassette motor, keyboard scan, then `$EA7E` |
| `$EA7E` | Acknowledges the interrupt of CIA 1, then `$EA81` |
| `$EA81` | Restores Y, X and A from the stack and returns from the interrupt with `RTI` |
| `$FEBC` | Same as `$EA81`, at the end of the NMI handler |
| `$E544` | Clears the screen (filling the color RAM with the background color) and homes the cursor |
| `$E566` | Homes the cursor |
| `$E9FF` | Clears the screen line whose number is in X |
| `$FCE2` | Reset sequence, as if the reset line had been pulled |
| `$FE66` | Warm start: RESTOR, IOINIT, screen editor, then BASIC `READY.` |
