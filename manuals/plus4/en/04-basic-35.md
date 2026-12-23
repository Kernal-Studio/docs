# BASIC 3.5 {#basic-35}

BASIC 3.5 keeps every BASIC V2 keyword and adds 50 more, listed in [Keywords](#keywords). A BASIC V2 program that uses no PEEK, POKE or SYS into the C64's memory usually runs unchanged.

## Differences with BASIC V2 {#differences}

- Programs start at **$1001** ($4001 once [GRAPHIC](#graphic) has reserved a bitmap).
- Structured statements: [DO](#do) … [LOOP](#loop) with [WHILE](#while) / [UNTIL](#until) and [EXIT](#exit); [IF](basic-v2#if) … [ELSE](#else) on one line.
- Errors can be handled by the program: [TRAP](#trap), [RESUME](#resume), the variables `ER` and `EL`, [ERR$](#err). [HELP](#help) shows where the last error was.
- Program editing: [AUTO](#auto), [DELETE](#delete), [RENUMBER](#renumber), [TRON](#tron) / [TROFF](#troff), [KEY](#key) for the function keys.
- Graphics: [GRAPHIC](#graphic), [COLOR](#color) with a luminance, [DRAW](#draw), [BOX](#box), [CIRCLE](#circle), [PAINT](#paint), [CHAR](#char), [LOCATE](#locate), [SSHAPE](#sshape) / [GSHAPE](#gshape), [SCALE](#scale).
- Sound without POKE: [SOUND](#sound) and [VOL](#vol).
- Disk commands: [DIRECTORY](#directory), [DLOAD](#dload), [DSAVE](#dsave), [SCRATCH](#scratch), [HEADER](#header), [RENAME](#rename), [COPY](#copy), [COLLECT](#collect), [BACKUP](#backup), with the drive number and unit as `D0` and `U8`.
- More: [PRINT USING](#using) and [PUDEF](#pudef), `GETKEY` (wait for a key), [INSTR](#instr), [HEX$](#hex) and [DEC](#dec), [JOY](#joy), `MID$(…)=` as a statement, [MONITOR](#monitor).
- The variables `TI`, `TI$`, `ST`, `ER`, `EL` and `DS`, `DS$` (status of the last disk command) are reserved.

There are no sprites, and no statements for a second screen, a second RAM bank or the SID: those are BASIC 7.0's.

## Tokens {#tokens}

Keywords are stored as one byte, like in BASIC V2, from $CC ([RGR](#rgr)) to $FD ([WHILE](#while)): the same bytes as the first fifty keywords of the C128's BASIC 7.0, with [RLUM](#rlum) at $CE, where BASIC 7.0 has the prefix of its two-byte functions. BASIC 3.5 has no two-byte keyword.

```basic-3.5
10 COLOR 0,2,7:COLOR 4,2,3:SCNCLR
20 DO:J=JOY(2):IF J AND 128 THEN SOUND 1,800,10
30 LOOP UNTIL J=1
```
