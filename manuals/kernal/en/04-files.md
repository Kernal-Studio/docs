# Files and channels {#file-routines}

The routines that open files, select channels and move bytes. They work the same way for every device: the device number given to [SETLFS](#setlfs) chooses the keyboard, the screen, the datasette, the RS-232 port or a device of the serial bus. See [Logical files and channels](#files-channels) for the overall picture.

## SETLFS {#setlfs}

Address `$FFBA`. Sets the logical file number, the device and the secondary address.

| | |
|---|---|
| Inputs | A = logical file number, X = device, Y = secondary address (`$FF` for none) |
| Outputs | none |
| Registers changed | none |
| Prepare with | nothing |
| Errors | none |

Stores the three values in [LA](c64-memory#la) (`$B8`), [FA](c64-memory#fa) (`$BA`) and [SA](c64-memory#sa) (`$B9`), for the next [OPEN](#open), [LOAD](#load) or [SAVE](#save). The logical file number does not matter for LOAD and SAVE. Nothing is checked here: a wrong value shows up only in the routine that uses it.

A secondary address of `$80` or more means "none": [OPEN](#open) then sends neither a secondary address nor the file name to a serial device. On the datasette, only bits 0 and 1 of the secondary address count (see [SAVE](#save)).

```asm
        lda #2          // logical file 2
        ldx #8          // drive 8
        ldy #2          // data channel 2
        jsr $ffba       // SETLFS
```

## SETNAM {#setnam}

Address `$FFBD`. Sets the file name.

| | |
|---|---|
| Inputs | A = length of the name, X/Y = its address |
| Outputs | none |
| Registers changed | none |
| Prepare with | nothing |
| Errors | none |

Stores the length in [FNLEN](c64-memory#fnlen) (`$B7`) and the address in [FNADR](c64-memory#fnadr) (`$BB-$BC`). The name is not copied: it must stay in memory until the file is opened. A length of 0 means no name; X and Y are then ignored. For a drive, the name may hold more than the file name: `"DATA,S,W"` opens a sequential file for writing, `"@0:DATA"` replaces an existing file, and on the command channel the name is a command. For the RS-232 port, the first four bytes of the name are the settings of the port (see [OPEN](#open)).

```asm
        lda #name_end - name
        ldx #<name
        ldy #>name
        jsr $ffbd       // SETNAM
        // ...
        .encoding "petscii_upper"
name:   .text "SCORES"
name_end:
```

## OPEN {#open}

Address `$FFC0`, through the vector [IOPEN](c64-memory#iopen) (`$031A`). Opens a logical file.

| | |
|---|---|
| Inputs | the values set by SETLFS and SETNAM |
| Outputs | carry clear if the file is open |
| Registers changed | A, X, Y |
| Prepare with | [SETLFS](#setlfs), [SETNAM](#setnam) |
| Errors | 1 too many files, 2 file already open, 6 logical file number 0, 5 device not present (serial bus); datasette: 0 STOP pressed, 4 file not found, 5 end-of-tape marker reached, 9 no cassette buffer |

Adds the file to the table of open files (10 files at most), then prepares the device. The logical file number 0 is refused with error 6. The secondary address is stored in the table with `$60` added (bits 5 and 6 set), the form the serial bus commands use; a value of `$80` or more keeps bit 7, which means "no secondary address".

- **Keyboard and screen**: nothing more to do.
- **Serial bus**: with a name and a secondary address below `$80`, OPEN sends LISTEN, `$F0` + channel, the name, then UNLISTEN; error 5 if the device does not answer. Without a name, it sends nothing: a missing device then shows up only at [CHKIN](#chkin) or [CHKOUT](#chkout).
- **RS-232**: up to four bytes of the name are copied to `$0293-$0296`: the control register, the command register, and a custom bit time, used when the baud rate field of the control register is 0. OPEN sets the lines, chooses the bit timing for PAL or NTSC, and takes two 256-byte buffers below the [top of memory](#memtop). It never returns an error: a missing DSR shows in the RS-232 status.
- **Datasette**: secondary address 0 reads: OPEN waits for PLAY, then searches the tape for a header with the given name, or takes the next header when there is no name. Secondary address 1 writes, and 2 writes and adds an end-of-tape marker at [CLOSE](#close): OPEN waits for RECORD and PLAY and writes the header.

OPEN succeeding does not mean that the drive found the file: read its [error channel](#recipe-error-channel) to know. A file must be closed with [CLOSE](#close), even after an error on the device.

```asm
        lda #2
        ldx #8
        ldy #2
        jsr $ffba       // SETLFS: file 2, drive 8, channel 2
        lda #4
        ldx #<name
        ldy #>name
        jsr $ffbd       // SETNAM
        jsr $ffc0       // OPEN
        bcs error
        // ...
        .encoding "petscii_upper"
name:   .text "DATA"
```

## CLOSE {#close}

Address `$FFC3`, through the vector [ICLOSE](c64-memory#iclose) (`$031C`). Closes a logical file.

| | |
|---|---|
| Inputs | A = logical file number |
| Outputs | none |
| Registers changed | A, X, Y |
| Prepare with | [CLRCHN](#clrchn) if the file is the current channel |
| Errors | none in practice: closing a file that is not open does nothing |

Removes the file from the table (the last entry takes its place) and tells the device:

- **Serial bus**: LISTEN, `$E0` + channel, UNLISTEN, unless the secondary address was `$80` or more. A drive then writes the end of a file opened for writing. Closing the command channel (secondary address 15) of a drive also closes all the files open on that drive, on the drive side only: close the data files first.
- **RS-232**: the two buffers are given back and the [top of memory](#memtop) goes up again.
- **Datasette**: for a file being written, the last block is written; with secondary address 2, an end-of-tape marker follows.

CLOSE does not change the current channels: call [CLRCHN](#clrchn) first when the file is one of them.

```asm
        jsr $ffcc       // CLRCHN
        lda #2
        jsr $ffc3       // CLOSE file 2
```

## CHKIN {#chkin}

Address `$FFC6`, through the vector [ICHKIN](c64-memory#ichkin) (`$031E`). Makes an open file the input channel.

| | |
|---|---|
| Inputs | X = logical file number |
| Outputs | none |
| Registers changed | A, X |
| Prepare with | [OPEN](#open) |
| Errors | 3 file not open, 5 device not present, 6 not an input file |

After CHKIN, [CHRIN](#chrin) and [GETIN](#getin) read from the file instead of the keyboard. The input device is kept in [DFLTN](c64-memory#dfltn) (`$99`).

CHKIN first clears [ST](#status), and copies the logical file, the device and the secondary address of the file into LA, FA and SA. For a device of the serial bus, it sends TALK and the secondary address, then turns the bus around; error 5 if the device does not answer. A datasette file must have been opened for reading (error 6 otherwise). The keyboard, the screen and the RS-232 port are always accepted.

```asm
        ldx #2
        jsr $ffc6       // CHKIN: read from file 2
        bcs error
```

## CHKOUT {#chkout}

Address `$FFC9`, through the vector [ICKOUT](c64-memory#ickout) (`$0320`). Makes an open file the output channel.

| | |
|---|---|
| Inputs | X = logical file number |
| Outputs | none |
| Registers changed | A, X |
| Prepare with | [OPEN](#open) |
| Errors | 3 file not open, 5 device not present, 7 not an output file |

After CHKOUT, [CHROUT](#chrout) writes to the file instead of the screen. The output device is kept in [DFLTO](c64-memory#dflto) (`$9A`).

Like CHKIN, CHKOUT clears ST and copies the file's numbers into LA, FA and SA. For a device of the serial bus, it sends LISTEN and the secondary address; error 5 if the device does not answer. The keyboard and a datasette file opened for reading give error 7. For the RS-232 port, CHKOUT handles the handshake lines; a missing DSR goes to the RS-232 status, not to the carry.

```asm
        ldx #4
        jsr $ffc9       // CHKOUT: print to file 4
        bcs error
```

## CLRCHN {#clrchn}

Address `$FFCC`, through the vector [ICLRCH](c64-memory#iclrch) (`$0322`). Restores the default channels.

| | |
|---|---|
| Inputs | none |
| Outputs | none |
| Registers changed | A, X |
| Prepare with | nothing |
| Errors | none |

Sends UNLISTEN if the output was a device of the serial bus, UNTALK if the input was one, then sets the input back to the keyboard and the output to the screen. The files stay open. Call it when the transfer is over, before [CLOSE](#close), and before printing on the screen when the output was redirected.

Every routine that fails with an error code from 1 to 9 calls CLRCHN itself before returning.

```asm
        jsr $ffcc       // CLRCHN
```

## CHRIN {#chrin}

Address `$FFCF`, through the vector [IBASIN](c64-memory#ibasin) (`$0324`). Reads a byte from the input channel.

| | |
|---|---|
| Inputs | none |
| Outputs | A = byte read |
| Registers changed | A; also Y when reading from the datasette |
| Prepare with | [OPEN](#open) and [CHKIN](#chkin), except for the keyboard |
| Errors | through [READST](#readst) |

From a file, CHRIN returns the next byte; check ST with [READST](#readst) after each one: bit 6 set means that this byte was the last one.

The behaviour depends on the device:

- **Keyboard**: CHRIN reads a whole line. The first call shows the cursor and lets the user type and edit until RETURN, then each call returns one character of the line, and finally `$0D`. Use [GETIN](#getin) to read single keys without waiting.
- **Screen** (device 3): CHRIN reads the logical line of the cursor, from the cursor to its end, one character per call, without waiting for a key, and ends with `$0D`.
- **Serial bus**: CHRIN calls [ACPTR](#acptr), but only while ST is 0. Once a bit of ST is set (end of file, time-out), it returns `$0D` without reading the bus: a loop that does not test ST never ends.
- **Datasette**: the bytes come from the cassette buffer, which is refilled block by block; bit 6 of ST marks the last byte.
- **RS-232**: CHRIN waits until a byte other than 0 is in the receive buffer.

```asm
        ldx #2
        jsr $ffc6       // CHKIN file 2
loop:   jsr $ffcf       // CHRIN
        jsr $ffd2       // CHROUT: show it
        jsr $ffb7       // READST
        and #$40        // end of file?
        beq loop
        jsr $ffcc       // CLRCHN
```

## CHROUT {#chrout}

Address `$FFD2`, through the vector [IBSOUT](c64-memory#ibsout) (`$0326`). Writes a byte to the output channel.

| | |
|---|---|
| Inputs | A = byte |
| Outputs | carry clear |
| Registers changed | none (on the datasette, A comes back as 0 when a block could not be written) |
| Prepare with | [OPEN](#open) and [CHKOUT](#chkout), except for the screen |
| Errors | through [READST](#readst) |

On the screen, the byte is a PETSCII character printed at the cursor, or a control code: `$0D` new line, `$93` clear screen, `$13` home, `$11`/`$91` cursor down/up, `$1D`/`$9D` right/left, `$12`/`$92` reverse on/off, and the color codes. Write the texts with `.encoding "petscii_upper"` (see [.encoding](kernalkompiler#encoding)), not as screen codes.

On a device of the serial bus, the byte is sent as it is, through [CIOUT](#ciout): it really leaves at the next call, or at [CLRCHN](#clrchn). On the datasette, it goes into the cassette buffer, which is written to tape each time it is full; on the RS-232 port, into the transmit buffer.

```asm
        lda #$93
        jsr $ffd2       // clear the screen
        lda #'A'
        jsr $ffd2       // print A
```

## GETIN {#getin}

Address `$FFE4`, through the vector [IGETIN](c64-memory#igetin) (`$032A`). Gets a character without waiting.

| | |
|---|---|
| Inputs | none |
| Outputs | A = character, 0 if none |
| Registers changed | A, X, Y |
| Prepare with | nothing for the keyboard; [OPEN](#open) and [CHKIN](#chkin) otherwise |
| Errors | through [READST](#readst) |

From the keyboard, GETIN takes the oldest key of the keyboard buffer ([KEYD](c64-memory#keyd)) and returns 0 when the buffer is empty. The buffer is filled by the IRQ: interrupts must be running, and GETIN enables them again when it takes a key. From the RS-232 port, it returns 0 when nothing has arrived; a received byte 0 cannot be told apart from an empty buffer, except through bit 3 of the RS-232 status. From the screen, the datasette and the serial bus, it does the same as [CHRIN](#chrin).

```asm
wait:   jsr $ffe4       // GETIN
        beq wait        // no key yet
        cmp #' '
        bne wait        // wait for the space bar
```

## CLALL {#clall}

Address `$FFE7`, through the vector [ICLALL](c64-memory#iclall) (`$032C`). Forgets all the open files and restores the channels.

| | |
|---|---|
| Inputs | none |
| Outputs | none |
| Registers changed | A, X |
| Prepare with | nothing |
| Errors | none |

Empties the table of open files ([LDTND](c64-memory#ldtnd) = 0) then does [CLRCHN](#clrchn). The files are **not** closed on the devices: a file being written on a drive is left unfinished, and the RS-232 buffers stay allocated. Close each file with [CLOSE](#close) instead when it matters.

```asm
        jsr $ffe7       // CLALL
```

## READST {#readst}

Address `$FFB7`. Reads the status byte.

| | |
|---|---|
| Inputs | none |
| Outputs | A = status; the N and Z flags follow A |
| Registers changed | A |
| Prepare with | an input or output operation |
| Errors | none |

Returns the [status byte](#status) ST ([STATUS](c64-memory#status), `$90`), which describes the last operation on the serial bus or the datasette. When the last device used is the RS-232 port, READST returns the [RS-232 status](#rs232-status) instead, and clears it.

"The last device used" is the content of [FA](c64-memory#fa) (`$BA`): the device given to [SETLFS](#setlfs), or the device of the last file selected by [CHKIN](#chkin), [CHKOUT](#chkout) or [CLOSE](#close). It is not necessarily the current input or output.

```asm
        jsr $ffb7       // READST
        and #$40
        bne end_of_file
```

## LOAD {#load}

Address `$FFD5`, through the vector [ILOAD](c64-memory#iload) (`$0330`). Loads a file into memory, or compares it with memory.

| | |
|---|---|
| Inputs | A = 0 to load, any other value to verify; X/Y = load address, used when the secondary address is 0 |
| Outputs | X/Y = address following the last byte loaded |
| Registers changed | A, X, Y |
| Prepare with | [SETLFS](#setlfs), [SETNAM](#setnam) |
| Errors | 0 stopped by the STOP key, 4 file not found, 5 device not present, 8 missing file name, 9 illegal device; verify errors in ST |

The secondary address given to SETLFS chooses where the file goes: with 0, at the address in X/Y; with any other value (1 by convention), at the address written in the first two bytes of the file (a PRG file keeps its own address). The keyboard, the screen and the RS-232 port cannot load (error 9). In verify mode, the memory is not changed: a difference sets bit 4 of [ST](#status), and LOAD still returns with the carry clear.

- **Serial bus** (every device above 3, printers included): a name is required (error 8). LOAD sends the name on channel 0, asks the device to talk, and reads the two address bytes: error 5 if the device does not answer, error 4 if the first byte does not come (the drive did not find the file). The STOP key is tested before each byte; when pressed, LOAD closes the channel and returns with the carry set and A = 0, without message.
- **Datasette**: the name may be empty, which loads the next program on the tape. A program saved as non-relocatable (see [SAVE](#save)) always goes back to its own address, even with secondary address 0. Reaching an end-of-tape marker during the search returns error 5; a read error returns with the carry set and bit 4 of ST set.

LOAD and SAVE do not use the table of open files: no OPEN or CLOSE is needed. The address of the end is also left in [EAL](c64-memory#eal) (`$AE-$AF`); X/Y are only meaningful when the carry is clear.

The bytes are written with plain stores, under the current memory configuration: a file loaded over `$A000-$BFFF` or `$E000-$FFFF` lands in the RAM under the ROMs, but over `$D000-$DFFF` it goes into the I/O chips when they are visible.

```asm
        lda #1
        ldx #8
        ldy #1          // load at the address of the file
        jsr $ffba       // SETLFS
        lda #4
        ldx #<name
        ldy #>name
        jsr $ffbd       // SETNAM
        lda #0          // load, not verify
        jsr $ffd5       // LOAD
        bcs error
        // ...
        .encoding "petscii_upper"
name:   .text "GAME"
```

## SAVE {#save}

Address `$FFD8`, through the vector [ISAVE](c64-memory#isave) (`$0332`). Saves a block of memory to a file.

| | |
|---|---|
| Inputs | A = address of a zero page pointer to the start; X/Y = address following the last byte |
| Outputs | none |
| Registers changed | A, X, Y |
| Prepare with | [SETLFS](#setlfs), [SETNAM](#setnam), the start pointer |
| Errors | 0 stopped by the STOP key, 5 device not present, 8 missing file name, 9 illegal device; disk errors in the drive |

The start address is not passed directly: it is stored in two bytes of the zero page (low byte first) and A gives the address of these two bytes. X/Y give the end, **one more than the last byte** saved; the last byte that can be saved is therefore `$FFFE`. The file begins with the start address, so that LOAD with a secondary address other than 0 puts it back in the same place.

- **Serial bus**: a name is required (error 8). The secondary address given to SETLFS is ignored: SAVE always opens channel 1 of the device. The STOP key is tested after each byte (carry set, A = 0).
- **Datasette**: the name may be empty. Bit 0 of the secondary address writes a non-relocatable program, which LOAD always puts back at its own address; bit 1 writes an end-of-tape marker after the program.
- The keyboard, the screen and the RS-232 port give error 9.

A full disk or an existing file name are errors of the drive, not of SAVE: read the [error channel](#recipe-error-channel) to know whether the file was written.

```asm
        lda #<$c000
        sta $fb
        lda #>$c000
        sta $fc         // start: $c000
        lda #1
        ldx #8
        ldy #0
        jsr $ffba       // SETLFS
        lda #4
        ldx #<name
        ldy #>name
        jsr $ffbd       // SETNAM
        lda #$fb        // the start pointer is at $fb
        ldx #<$c100
        ldy #>$c100     // end: $c0ff included
        jsr $ffd8       // SAVE
        bcs error
        // ...
        .encoding "petscii_upper"
name:   .text "DATA"
```
