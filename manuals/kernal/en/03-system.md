# System routines {#system-routines}

Initialization of the machine, memory limits and vectors. The first four are the steps of the [reset sequence](#reset-sequence): a program rarely needs them, except to put the machine back in a known state.

## CINT {#cint}

Address `$FF81`. Initializes the VIC-II and the screen editor.

| | |
|---|---|
| Inputs | none |
| Outputs | none |
| Registers changed | A, X, Y |
| Prepare with | [IOINIT](#ioinit) at reset |
| Errors | none |

Copies a table of default values from the ROM into the VIC-II registers `$D000-$D02E` (screen on, 25 rows, 40 columns, text at `$0400`, light blue border on a blue background, no sprite), makes the keyboard the input and the screen the output, and resets the variables of the screen editor: text color light blue ([COLOR](c64-memory#color)), key repeat counters, keyboard buffer limited to 10 keys ([XMAX](c64-memory#xmax)), keyboard decoding through [KEYLOG](c64-memory#keylog). It then clears the screen and puts the cursor at the top left. The keys already waiting in the keyboard buffer are left there.

This version of the KERNAL also finds out whether the machine is PAL or NTSC: it waits for raster line 0 and looks whether the raster interrupt of line 311 has happened, a line that only a PAL VIC-II draws. The answer goes to [PALNTS](c64-memory#palnts) (`$02A6`, 1 for PAL), and CINT then reloads timer A of CIA 1 for an interrupt every 1/60 s on either system (`$4025` cycles on PAL, `$4295` on NTSC) and starts it again with its interrupt enabled.

```asm
        jsr $ff81       // CINT: clean screen and default video registers
```

## IOINIT {#ioinit}

Address `$FF84`. Initializes the CIAs, the SID and the processor port.

| | |
|---|---|
| Inputs | none |
| Outputs | none |
| Registers changed | A, X |
| Prepare with | nothing |
| Errors | none |

Disables the interrupts of both CIAs, stops their timers, sets the directions of their ports (keyboard, serial bus, RS-232 lines, VIC-II bank 0), sets the volume register of the SID to 0 (the voices themselves are not reset), sets the processor port `$00/$01` for the default memory configuration (`$2F` and `$E7`), then loads timer A of CIA 1 from [PALNTS](c64-memory#palnts) and starts it, which produces the IRQ of the KERNAL.

At reset, IOINIT runs before [CINT](#cint) has measured the video system; CINT programs the timer again once PALNTS is known.

```asm
        sei
        jsr $ff84       // IOINIT
        cli
```

## RAMTAS {#ramtas}

Address `$FF87`. Clears the system RAM, measures the memory and sets its limits.

| | |
|---|---|
| Inputs | none |
| Outputs | memory pointers set |
| Registers changed | A, X, Y |
| Prepare with | nothing |
| Errors | none |

Fills `$0002-$0101`, `$0200-$02FF` and `$0300-$03FF` with zeros, points the cassette buffer to `$033C`, then tests the RAM page after page from `$0400`. The test writes two patterns in each byte and puts the old value back, so it does not destroy the memory; it stops at the first byte that does not answer, normally `$A000` where the BASIC ROM begins. RAMTAS then sets the top of memory there ([MEMEND](c64-memory#memend)), the bottom of memory to `$0800` ([MEMSTR](c64-memory#memstr)) and the screen page of the editor to `$04` ([HIBASE](c64-memory#hibase)).

It wipes the zero page and the RAM vectors: only a program that restarts the whole system calls it. The reset routine calls [IOINIT](#ioinit), RAMTAS, [RESTOR](#restor) and [CINT](#cint), in this order.

```asm
        jsr $ff87       // RAMTAS
        jsr $ff8a       // RESTOR
```

## RESTOR {#restor}

Address `$FF8A`. Puts back the default values of the RAM vectors.

| | |
|---|---|
| Inputs | none |
| Outputs | `$0314-$0333` restored |
| Registers changed | A, X, Y |
| Prepare with | nothing |
| Errors | none |

Copies the 16 default vectors from the ROM to `$0314-$0333` (see [RAM vectors](#vectors)). It removes every hook installed by a program, the IRQ hook included: call it with interrupts disabled if an IRQ hook points to code that is about to disappear.

RESTOR is the write mode of [VECTOR](#vector) applied to the table of the ROM at `$FD30`. Since VECTOR also writes each byte back to its source, RESTOR writes the 32 bytes into the RAM hidden under the KERNAL at `$FD30-$FD4F`: a program that keeps data there loses it.

```asm
        sei
        jsr $ff8a       // RESTOR: back to the KERNAL handlers
        cli
```

## VECTOR {#vector}

Address `$FF8D`. Reads or sets all the RAM vectors at once.

| | |
|---|---|
| Inputs | X/Y = address of a 32-byte table; carry: 1 = read, 0 = set |
| Outputs | with carry set, the table is filled |
| Registers changed | A, Y |
| Prepare with | nothing |
| Errors | none |

The table holds the 16 vectors of `$0314-$0333`, in the same order. With the carry set, VECTOR copies the current vectors into the table; with the carry clear, it copies the table into the vectors. The usual way to change several vectors is to read them, change the table, then write it back, with interrupts disabled since the IRQ vector is among them.

The address of the table is kept in [MEMUSS](c64-memory#memuss) (`$C3-$C4`), which is overwritten. The loop stores each byte both in the table and in the vectors, whatever the direction; the value is the same, so nothing changes, but the table must be in RAM even when it is only read.

```asm
        ldx #<table
        ldy #>table
        sec
        jsr $ff8d       // VECTOR: read the 16 vectors
        lda #<myirq
        sta table+0     // first entry: CINV
        lda #>myirq
        sta table+1
        sei
        ldx #<table
        ldy #>table
        clc
        jsr $ff8d       // VECTOR: write them back
        cli
        rts
table:  .fill 32, 0
```

## SETMSG {#setmsg}

Address `$FF90`. Chooses which messages the KERNAL prints.

| | |
|---|---|
| Inputs | A = flags: bit 7 = control messages, bit 6 = error messages |
| Outputs | A = status byte ST |
| Registers changed | A |
| Prepare with | nothing |
| Errors | none |

Stores A in [MSGFLG](c64-memory#msgflg) (`$9D`). With bit 7 set, the KERNAL prints the control messages of [LOAD](#load), [SAVE](#save) and the datasette: `SEARCHING FOR` and the name, `FOUND`, `LOADING`, `VERIFYING`, `SAVING`. With bit 6 set, it prints `I/O ERROR #` followed by the code when a routine fails. `PRESS PLAY ON TAPE` and `PRESS RECORD & PLAY ON TAPE` are always printed, whatever the flags. BASIC sets `$80` in direct mode and `$00` while a program runs.

The routine ends in the code of [READST](#readst): it returns with the status byte in A, not with the value given.

```asm
        lda #$00
        jsr $ff90       // SETMSG: silent loading
```

## MEMTOP {#memtop}

Address `$FF99`. Reads or sets the top of memory.

| | |
|---|---|
| Inputs | carry: 1 = read, 0 = set; X/Y = new address when setting |
| Outputs | X/Y = top of memory when reading |
| Registers changed | X, Y |
| Prepare with | nothing |
| Errors | none |

The top of memory is the first address above the RAM available to programs, kept in [MEMEND](c64-memory#memend) (`$0283-$0284`), `$A000` after [RAMTAS](#ramtas). BASIC copies it into its own pointer at power-on.

[OPEN](#open) on the RS-232 port takes two 256-byte buffers just below it, for reception ([RIBUF](c64-memory#ribuf)) and transmission ([ROBUF](c64-memory#robuf)), and lowers the top of memory by 512 bytes; [CLOSE](#close) gives them back. A buffer that already exists is not allocated again.

```asm
        sec
        jsr $ff99       // MEMTOP: read
        stx top
        sty top+1
```

## MEMBOT {#membot}

Address `$FF9C`. Reads or sets the bottom of memory.

| | |
|---|---|
| Inputs | carry: 1 = read, 0 = set; X/Y = new address when setting |
| Outputs | X/Y = bottom of memory when reading |
| Registers changed | X, Y |
| Prepare with | nothing |
| Errors | none |

The bottom of memory is the first address of the RAM available to programs, kept in [MEMSTR](c64-memory#memstr) (`$0281-$0282`), `$0800` by default. BASIC reads it at power-on to place its programs.

```asm
        ldx #$00
        ldy #$10
        clc
        jsr $ff9c       // MEMBOT: memory starts at $1000
```

## SETTMO {#settmo}

Address `$FFA2`. Sets the time-out flag of IEEE-488 interface cartridges.

| | |
|---|---|
| Inputs | A = flag: bit 7 set = time-outs disabled |
| Outputs | none |
| Registers changed | none |
| Prepare with | nothing |
| Errors | none |

Stores A at `$0285`. No other code of the C64 ROM reads this byte: the routine is kept for IEEE-488 interface cartridges, which may test it, and calling it changes nothing on the serial bus. The time-outs of the serial bus are fixed in the code of [CIOUT](#ciout) and [ACPTR](#acptr).

```asm
        lda #$00
        jsr $ffa2       // SETTMO
```

## IOBASE {#iobase}

Address `$FFF3`. Returns the address of the I/O chips.

| | |
|---|---|
| Inputs | none |
| Outputs | X/Y = `$DC00` |
| Registers changed | X, Y |
| Prepare with | nothing |
| Errors | none |

Gives the base address of the CIA 1 registers ([CIA 1](c64-memory#region-dc00-dcff-io)). A program meant to run on several Commodore machines can find its I/O this way; on the C64 the answer is always `$DC00`.

```asm
        jsr $fff3       // IOBASE
        stx $fb         // $fb/$fc points to $DC00
        sty $fc
```
