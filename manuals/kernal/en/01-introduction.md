# Introduction {#introduction}

The KERNAL is the operating system of the Commodore 64, held in the 8 KB ROM at `$E000-$FFFF`. It starts the machine, runs the screen editor and the keyboard, keeps the clock, and drives every peripheral: datasette, RS-232 port, serial bus (drives and printers). BASIC itself does all its input and output through it, and a machine language program can do the same.

This manual describes the version found in most machines, ROM 901227-03; the byte at `$FF80` holds its version number, `$03`. Each routine of the [jump table](#jump-table) has its own section; the [summary](#summary) lists them all. The [error codes](#error-codes), the [status byte](#status) and the [RAM vectors](#vectors) have their own chapters, and the [recipes](#recipes) show complete examples.

The routines are only usable while the KERNAL ROM is visible, which is the case with the default banking (see [Banking](c64-memory#banking) in the memory map). A program that hides the ROM must make it visible again before each call.

## The jump table {#jump-table}

The end of the ROM, from `$FF81` to `$FFF5`, holds a table of 39 three-byte entries. Each one is a `JMP` to the body of a routine (directly, or through a [RAM vector](#vectors)). A program calls the routine with `JSR` on the address of the entry:

```asm
        lda #'A'
        jsr $ffd2       // CHROUT: prints the character in A
```

Always call the table, never the body of the routine somewhere else in the ROM. The table keeps the same addresses in every version of the KERNAL, and on other Commodore machines; the bodies move from one ROM to the next, and a call through the table also goes through the RAM vectors that other programs may have hooked.

Giving the routines a name makes a program easier to read:

```asm
        .label SETLFS = $ffba
        .label SETNAM = $ffbd
        .label OPEN   = $ffc0
        .label CHROUT = $ffd2
```

## Calling conventions {#conventions}

- Parameters go in the registers A, X and Y, sometimes in the carry flag. A 16-bit address is given with its low byte in X and its high byte in Y.
- Results come back the same way.
- Each section lists the registers the routine changes. The others keep their value. Flags are never kept, except those named as a result. When a [RAM vector](#vectors) has been hooked by another program, its replacement may change more.
- Many routines expect parameters set beforehand by other ones: they are named as preparatory routines. For example [OPEN](#open) needs [SETLFS](#setlfs) and [SETNAM](#setnam) first.
- The routines enable interrupts or rely on them: the keyboard, the clock and the STOP key are updated by the IRQ every 1/60 s. A program that turns interrupts off for a long time must not expect them to work. Several routines end with `CLI` whatever the state at the call: the serial bus routines, [RDTIM](#rdtim), [SETTIM](#settim) and [GETIN](#getin) when it takes a key.

## Errors and the status byte {#error-handling}

The routines that can fail return with the **carry flag set**, and an [error code](#error-codes) from 0 to 9 in A. With the carry clear, the call succeeded:

```asm
        jsr $ffc0       // OPEN
        bcs failed      // A = error code
```

An error code from 1 to 9 also resets the channels: the KERNAL calls [CLRCHN](#clrchn) before returning, so the input is the keyboard and the output the screen again. Code 0 means that the user pressed STOP.

Not everything is reported this way. Transfers on the serial bus and the datasette report their problems in the **status byte** ST, at `$90` ([STATUS](c64-memory#status)): end of file, time-out, device not present, read error. [READST](#readst) reads it. Read ST after each byte received from a file to find its end.

Errors of the disk drive itself (file not found when opening, disk full, write protected…) are known only to the drive: they are read from its [error channel](#recipe-error-channel).

## Devices {#devices}

Each peripheral has a device number:

| Number | Device |
|---|---|
| 0 | Keyboard |
| 1 | Datasette |
| 2 | RS-232 port (user port) |
| 3 | Screen |
| 4, 5 | Printers (serial bus) |
| 8 to 11 | Disk drives (serial bus), 8 for the first one |

Numbers 4 to 30 are devices of the serial bus: the KERNAL talks to them with the same routines, whatever the device. Numbers 0 to 3 are handled inside the computer. The KERNAL does not check the range: every number above 3 goes to the serial bus, and a number above 30 turns into a wrong bus command.

The input comes from the keyboard and the output goes to the screen, unless a program selects another [channel](#files-channels).

## Logical files and channels {#files-channels}

To use a device, a program first opens a **logical file**: a number from 1 to 255, chosen by the program, that stands for a device and a secondary address. [SETLFS](#setlfs) gives these three numbers, [SETNAM](#setnam) gives the file name, if any, and [OPEN](#open) records the file in the table of open files (at most 10 files at a time, tables [LAT](c64-memory#lat), [FAT](c64-memory#fat) and [SAT](c64-memory#sat)).

The **secondary address** is a number from 0 to 15 sent to a serial device to tell it what to do. For a disk drive, 0 and 1 are reserved for loading and saving, 2 to 14 are data channels for files opened by name, and 15 is the command and error channel. For a printer, it selects a mode (the meaning depends on the printer). Give `$FF` when the device needs none.

A program then makes the file the current input with [CHKIN](#chkin) or the current output with [CHKOUT](#chkout). From then on, [CHRIN](#chrin) and [GETIN](#getin) read from it, and [CHROUT](#chrout) writes to it. [CLRCHN](#clrchn) goes back to the keyboard and the screen, and [CLOSE](#close) closes the file.

[LOAD](#load) and [SAVE](#save) do not use the table of open files: [SETLFS](#setlfs) and [SETNAM](#setnam) are enough.

The serial bus can also be driven at a lower level, with [LISTEN](#listen), [TALK](#talk) and the other [serial bus routines](#serial-routines), without opening any file.
