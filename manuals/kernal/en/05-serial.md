# Serial bus routines {#serial-routines}

The low-level routines of the serial bus, the cable that links the C64 to its drives and printers. [OPEN](#open), [CHKIN](#chkin), [CHKOUT](#chkout) and [CLRCHN](#clrchn) use them for the devices 4 to 30; a program can also call them directly, without opening a file, to send a command or read a few bytes.

One device at a time is a **listener** (it receives) or a **talker** (it sends). A dialog always has the same shape:

- to send: [LISTEN](#listen), [SECOND](#second), any number of [CIOUT](#ciout), [UNLSN](#unlsn);
- to receive: [TALK](#talk), [TKSA](#tksa), any number of [ACPTR](#acptr), [UNTLK](#untlk).

The secondary address sent after LISTEN or TALK is a command byte: `$60` + channel to send or receive data, `$F0` + channel to open a channel (the file name follows), `$E0` + channel to close it. These routines report their problems in [ST](#status), not with the carry: clear ST (`lda #0`, `sta $90`) before a dialog, and read it with [READST](#readst). They only add bits to ST and never clear it; among the file routines, only [OPEN](#open), [CHKIN](#chkin), [CHKOUT](#chkout), [LOAD](#load) and [SAVE](#save) do.

The bits they set are: bit 7 (`$80`) when no device answers, bits 0 and 1 together (`$03`) when a listener does not accept a byte in time, bit 1 (`$02`) when a talker sends nothing, and bit 6 (`$40`) for the last byte of a transfer. All of them end with `CLI`: they enable interrupts even if the caller had disabled them.

## LISTEN {#listen}

Address `$FFB1`. Orders a device of the serial bus to listen.

| | |
|---|---|
| Inputs | A = device number (4 to 30) |
| Outputs | none |
| Registers changed | A |
| Prepare with | nothing |
| Errors | bit 7 of ST: device not present |

Sends the LISTEN command for the device (`$20` + device number) with the ATN line held. A byte still kept by [CIOUT](#ciout) is first sent, marked as the last one. If an RS-232 transfer is running, LISTEN waits for it to end and stops the RS-232 reception, since both use the CIA 2. A secondary address must follow with [SECOND](#second).

```asm
        lda #8
        jsr $ffb1       // LISTEN: drive 8
        lda #$6f
        jsr $ff93       // SECOND: channel 15, data
```

## SECOND {#second}

Address `$FF93`. Sends a secondary address after LISTEN.

| | |
|---|---|
| Inputs | A = secondary address command (`$60`, `$E0` or `$F0` + channel) |
| Outputs | none |
| Registers changed | A |
| Prepare with | [LISTEN](#listen) |
| Errors | through ST |

Tells the listener what the following bytes are for, then releases the ATN line. The value is the command byte itself, not the bare channel number: `$6F` for data to channel 15.

```asm
        lda #$62        // $60 + channel 2
        jsr $ff93       // SECOND
```

## CIOUT {#ciout}

Address `$FFA8`. Sends a byte to the listener.

| | |
|---|---|
| Inputs | A = byte |
| Outputs | none |
| Registers changed | none |
| Prepare with | [LISTEN](#listen), [SECOND](#second) |
| Errors | bits 0 and 1 of ST: time-out; bit 7: no listener |

The KERNAL keeps each byte until the next one arrives, so that it can mark the last byte of a transfer: a byte is really sent at the next CIOUT, and the last one at [UNLSN](#unlsn). The error of a byte therefore appears in ST one call later. The pending byte waits in [BSOUR](c64-memory#bsour) (`$95`), and bit 7 of [C3P0](c64-memory#c3p0) (`$94`) tells that there is one.

```asm
        ldx #0
send:   lda command,x
        jsr $ffa8       // CIOUT
        inx
        cpx #command_end - command
        bne send
        jsr $ffae       // UNLSN: sends the last byte, ends the dialog
```

## UNLSN {#unlsn}

Address `$FFAE`. Sends UNLISTEN to the serial bus.

| | |
|---|---|
| Inputs | none |
| Outputs | none |
| Registers changed | A |
| Prepare with | [LISTEN](#listen) |
| Errors | through ST |

Sends the last byte kept by [CIOUT](#ciout), marked as the end of the transfer, then the UNLISTEN command (`$3F`), and releases the bus. For a drive, a command sent on channel 15 runs at this moment.

```asm
        jsr $ffae       // UNLSN
```

## TALK {#talk}

Address `$FFB4`. Orders a device of the serial bus to talk.

| | |
|---|---|
| Inputs | A = device number (4 to 30) |
| Outputs | none |
| Registers changed | A |
| Prepare with | nothing |
| Errors | bit 7 of ST: device not present |

Sends the TALK command for the device (`$40` + device number), in the same way as [LISTEN](#listen). A secondary address must follow with [TKSA](#tksa).

```asm
        lda #8
        jsr $ffb4       // TALK: drive 8
        lda #$6f
        jsr $ff96       // TKSA: channel 15
```

## TKSA {#tksa}

Address `$FF96`. Sends a secondary address after TALK.

| | |
|---|---|
| Inputs | A = secondary address command (`$60` + channel) |
| Outputs | none |
| Registers changed | A |
| Prepare with | [TALK](#talk) |
| Errors | through ST |

Tells the talker which channel to send, then turns the bus around so that the device can talk and the C64 listen.

```asm
        lda #$62
        jsr $ff96       // TKSA: channel 2
```

## ACPTR {#acptr}

Address `$FFA5`. Receives a byte from the talker.

| | |
|---|---|
| Inputs | none |
| Outputs | A = byte received |
| Registers changed | A |
| Prepare with | [TALK](#talk), [TKSA](#tksa) |
| Errors | bit 1 of ST: time-out; bit 6: last byte |

Waits for the next byte of the talker. When bit 6 of ST is set after the call, the byte received is the last one: stop reading and send [UNTLK](#untlk). The talker marks the last byte by waiting before sending it; ACPTR notices the pause, sets bit 6 and still receives the byte. If the talker then stays silent, ACPTR gives up with bit 1 set and returns a meaningless byte.

```asm
read:   jsr $ffa5       // ACPTR
        jsr $ffd2       // CHROUT: show it
        bit $90         // ST: bit 6 goes into V
        bvc read
        jsr $ffab       // UNTLK
```

## UNTLK {#untlk}

Address `$FFAB`. Sends UNTALK to the serial bus.

| | |
|---|---|
| Inputs | none |
| Outputs | none |
| Registers changed | A |
| Prepare with | [TALK](#talk) |
| Errors | through ST |

Sends the UNTALK command (`$5F`) with the ATN line held, which tells all the talkers to stop talking, and gives the bus back to the C64.

```asm
        jsr $ffab       // UNTLK
```
