# Errors and status {#errors}

The KERNAL reports problems in two ways: an error code with the carry set, when the routine itself fails, and the status byte ST, for what happens during a transfer. See [Errors and the status byte](#error-handling) for how to test them.

## Error codes {#error-codes}

Returned in A, with the carry set, by [OPEN](#open), [CHKIN](#chkin), [CHKOUT](#chkout), [LOAD](#load), [SAVE](#save) and the other routines that handle files. For the codes 1 to 9, the KERNAL also calls [CLRCHN](#clrchn) before returning, and prints `I/O ERROR #` followed by the code when bit 6 of [MSGFLG](c64-memory#msgflg) is set (see [SETMSG](#setmsg)). Code 0 comes back without message and without CLRCHN.

| Code | Meaning | Typical cause |
|---|---|---|
| 0 | Stopped by the STOP key | STOP pressed during LOAD, SAVE, or while the datasette waits for a key or searches a file |
| 1 | Too many files | OPEN with 10 files already open |
| 2 | File open | OPEN with a logical file number already in use |
| 3 | File not open | CHKIN or CHKOUT with a number that was not opened |
| 4 | File not found | LOAD of a name the drive does not have; a tape search that fails |
| 5 | Device not present | Nothing answers on the serial bus at this number; a tape search that meets an end-of-tape marker |
| 6 | Not an input file | CHKIN on a file opened for writing; OPEN with logical file number 0 |
| 7 | Not an output file | CHKOUT on a file opened for reading, or on the keyboard |
| 8 | Missing file name | LOAD or SAVE on the serial bus without a name (the datasette accepts an empty name) |
| 9 | Illegal device number | LOAD or SAVE on the keyboard, the screen or the RS-232 port; datasette use while the cassette buffer pointer [TAPE1](c64-memory#tape1) is below `$0200` |

BASIC shows the same errors with words: `?FILE NOT FOUND ERROR`, `?DEVICE NOT PRESENT ERROR`…

## Status byte ST {#status}

The status byte is at `$90` ([STATUS](c64-memory#status)), and [READST](#readst) returns it. It is the `ST` variable of BASIC. The serial bus routines and the datasette set its bits; the meaning depends on the device.

| Bit | Value | Serial bus | Datasette |
|---|---|---|---|
| 0 | `$01` | Time-out while sending (set together with bit 1) | |
| 1 | `$02` | Time-out while receiving, or while sending | |
| 2 | `$04` | | Short block |
| 3 | `$08` | | Long block |
| 4 | `$10` | Verify error (LOAD) | Read error that could not be corrected, or verify error |
| 5 | `$20` | | Checksum error |
| 6 | `$40` | End of file (last byte received) | End of file |
| 7 | `$80` | Device not present | Not used by this ROM |

The routines only add bits to ST; [OPEN](#open), [CHKIN](#chkin), [CHKOUT](#chkout), [LOAD](#load), [SAVE](#save) and the start of a tape read clear it. A program that drives the bus itself clears it first. With a drive, bit 1 right after opening a file to read often means that the file does not exist; the [error channel](#recipe-error-channel) gives the exact reason.

The datasette never sets bit 7 in this version of the KERNAL, although it is often listed as "end of tape": an end-of-tape marker met during a search shows up as error 5 instead.

## RS-232 status {#rs232-status}

The RS-232 port has its own status byte, RSSTAT at `$0297`. [READST](#readst) returns it, and clears it, when the last device used is the RS-232 port (device 2). The interrupt routines of the port set its bits:

| Bit | Value | Meaning |
|---|---|---|
| 0 | `$01` | Parity error |
| 1 | `$02` | Framing error (stop bit missing) |
| 2 | `$04` | Receive buffer overrun |
| 3 | `$08` | Receive buffer empty |
| 4 | `$10` | CTS signal missing |
| 5 | `$20` | Not used |
| 6 | `$40` | DSR signal missing |
| 7 | `$80` | Break detected |
