# Input, output and files {#input-output}

BASIC reads and writes through the Kernal, which addresses every peripheral by a **device number**. The screen and the keyboard are used by default; other devices are reached through numbered logical files.

## Printing on the screen {#printing}

[PRINT](#print) (abbreviated `?`) writes a list of expressions. The separators decide the layout:

- `;` or nothing: the next value follows immediately.
- `,`: the cursor moves to the next zone of 10 columns.
- A `;` or `,` at the end of the statement keeps the cursor on the same line; otherwise a carriage return follows.

Numbers are printed with a leading space (or a minus sign) and a trailing space: `PRINT 1;2` shows ` 1  2`. Strings are printed as they are, and the control codes they contain act: `PRINT CHR$(147)` clears the screen, `CHR$(5)` selects white, `CHR$(18)` turns reverse video on.

[TAB(](#tab) moves to a given column, [SPC(](#spc) prints spaces, and [POS](#pos) tells the current column. The cursor can also be placed directly by printing cursor codes or, for advanced use, through the Kernal PLOT routine with [SYS](#sys).

## Keyboard input {#keyboard-input}

[INPUT](#input) shows a prompt, waits for a line typed by the user and assigns it to one or more variables:

```basic
10 INPUT "NAME";N$
20 INPUT "X,Y";X,Y
```

A question mark and a space are added after the prompt. Several values are separated by commas when typed. [GET](#get) reads one key without waiting and returns an empty string if no key is pressed; it is the way to write keyboard loops and games:

```basic
10 GET K$:IF K$="" THEN 10
20 PRINT ASC(K$)
```

INPUT cannot read a comma or a colon in a string unless the user types it between quotes; GET has no such limit.

## Devices {#devices}

| Number | Device |
|---|---|
| 0 | keyboard |
| 1 | datasette (cassette) |
| 2 | RS-232 interface (user port) |
| 3 | screen |
| 4, 5 | printers on the serial bus |
| 6, 7 | plotters and other serial devices |
| 8 to 11 | disk drives (8 is the usual one) |

Devices 0 to 3 are built into the computer or connected directly; devices from 4 upward are on the serial bus.

## Logical files {#logical-files}

[OPEN](#open) associates a **logical file number** (1 to 255) with a device, a secondary address and an optional name:

```basic
10 OPEN 1,8,2,"SCORES,S,W"
20 PRINT#1,"ALICE":PRINT#1,1200
30 CLOSE 1
```

`PRINT#`, `INPUT#` and `GET#` then work like PRINT, INPUT and GET on that file. [CLOSE](#close) ends the file; on disk, a write file not closed is left damaged. At most 10 files can be open at once (`?TOO MANY FILES ERROR`).

[CMD](#cmd) redirects the output of PRINT and LIST to an open file, for example to list a program on the printer:

```basic
OPEN 4,4:CMD 4:LIST
PRINT#4:CLOSE 4
```

The `PRINT#` before CLOSE sends a final carriage return and releases the device.

After each file operation the reserved variable `ST` tells whether the end of the file was reached (value 64) or an error occurred.

## Loading and saving {#loading-and-saving}

[SAVE](#save) writes the program in memory, [LOAD](#load) reads it back and [VERIFY](#verify) compares the saved file with memory:

```basic
SAVE "GAME",8
LOAD "GAME",8
VERIFY "GAME",8
LOAD "$",8
```

Without a device number, the cassette (device 1) is used. `LOAD "$",8` loads the disk directory as a program, which LIST then shows (it replaces the program in memory). `LOAD "*",8` loads the first file, or the last one used.

A LOAD done inside a running program loads the new program and starts it from its first line, keeping the variables: this is how programs are chained. The new program must not be longer than the one that loaded it, since the variables stay above the old program's end.

## Secondary addresses {#secondary-addresses}

The secondary address tells the device what to do with the file.

| Device | Secondary address | Meaning |
|---|---|---|
| cassette | 0 | read |
| cassette | 1 | write |
| cassette | 2 | write, followed by an end-of-tape mark |
| disk | 0 | LOAD (read a program) |
| disk | 1 | SAVE (write a program) |
| disk | 2 to 14 | data channels for sequential or relative files |
| disk | 15 | command and error channel |
| printer | 0 / 7 | uppercase-graphics / lowercase-uppercase |

For [LOAD](#load) the secondary address has its own meaning: `LOAD "NAME",8` loads at the start of BASIC memory (the program is relocated), whereas `LOAD "NAME",8,1` loads at the address stored in the file's first two bytes, which is the usual way to load machine code or graphics.

## Disk command channel {#disk-commands}

Channel 15 of a disk drive receives DOS commands and returns the drive status:

```basic
10 OPEN 15,8,15
20 INPUT#15,E,E$,T,S
30 PRINT E;E$;T;S
40 CLOSE 15
```

The status is made of an error number (0 = OK), a message, a track and a sector. Commands are sent as strings: `OPEN 15,8,15,"S:OLD"` scratches a file, `PRINT#15,"R:NEW=OLD"` renames one, `"N:NAME,ID"` formats a disk, `"I"` initializes the drive. The detail of these commands belongs to the drive manual.
