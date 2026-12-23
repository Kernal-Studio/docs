# BASIC 7.0 {#basic-7}

BASIC 7.0 keeps every BASIC V2 keyword and adds 93 more, listed in [Keywords](#keywords). A BASIC V2 program that uses no PEEK, POKE or SYS into the C64's memory usually runs unchanged.

## Differences with BASIC V2 {#differences}

- Programs start at **$1C01** in bank 0 (at $4001 once [GRAPHIC](#graphic) has reserved a bitmap); variables are in bank 1.
- [PEEK](basic-v2#peek), [POKE](basic-v2#poke), [SYS](basic-v2#sys) and [WAIT](basic-v2#wait) work in the configuration chosen by [BANK](#bank), bank 15 by default: RAM 0 with ROMs and I/O.
- Structured statements: [DO](#do) … [LOOP](#loop) with [WHILE](#while) / [UNTIL](#until) and [EXIT](#exit); [IF](basic-v2#if) … [ELSE](#else), and [BEGIN](#begin) … [BEND](#bend) for blocks over several lines.
- Errors can be handled by the program: [TRAP](#trap), [RESUME](#resume), the variables `ER` and `EL`, [ERR$](#err). [HELP](#help) shows where the last error was.
- Program editing: [AUTO](#auto), [DELETE](#delete), [RENUMBER](#renumber), [TRON](#tron) / [TROFF](#troff).
- Graphics in both screens: [GRAPHIC](#graphic), [COLOR](#color), [DRAW](#draw), [BOX](#box), [CIRCLE](#circle), [PAINT](#paint), [CHAR](#char), [SSHAPE](#sshape) / [GSHAPE](#gshape).
- Sprites without POKE: [SPRITE](#sprite), [MOVSPR](#movspr), [SPRCOLOR](#sprcolor), [SPRDEF](#sprdef), [COLLISION](#collision).
- Sound without POKE: [SOUND](#sound), [PLAY](#play), [ENVELOPE](#envelope), [FILTER](#filter), [TEMPO](#tempo), [VOL](#vol).
- Disk commands: [DIRECTORY](#directory), [DLOAD](#dload), [DSAVE](#dsave), [DOPEN](#dopen), [SCRATCH](#scratch), [HEADER](#header)… with the drive number and unit as `D0` and `U8`.
- The variables `TI`, `TI$`, `ST`, `ER`, `EL` and `DS`, `DS$` (status of the last disk command) are reserved.

## Tokens {#tokens}

Keywords are stored as one byte, like in BASIC V2, from $CC (RGR) to $FD (WHILE). Two of those bytes are prefixes: $CE is followed by a second byte for nine functions ([POT](#pot) to [POINTER](#pointer)), $FE by a second byte for 37 statements ([BANK](#bank) to [SLOW](#slow)). When a line is typed, the two-byte keywords are searched first: `DOPEN` is read as DOPEN, not as DO followed by PEN.
