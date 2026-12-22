# The datasette {#datasette}

The datasette (models 1530 and C2N) records on ordinary audio cassettes. It has almost no electronics: it turns the C64's write signal into a tone on the tape, and the tone read back into a square signal. Everything else, the coding of bits and bytes included, is done by the C64's processor, by the KERNAL or by a turbo loader.

## Lines of the cassette port {#tape-lines}

| Line | Where the C64 sees it | Direction | Meaning |
|---|---|---|---|
| Motor | Bit 5 of `$01` ([R6510](c64-memory#r6510)) | Output | 0 = motor powered, 1 = stopped |
| Sense | Bit 4 of `$01` | Input | 0 = PLAY, RECORD, REWIND or FAST FORWARD is down; 1 = all keys up |
| Write | Bit 3 of `$01` | Output | Level recorded on the tape |
| Read | FLAG pin of CIA 1 | Input | A falling edge at the end of each pulse read |

The directions of the bits of `$01` are set in `$00` ([D6510](c64-memory#d6510)): the KERNAL writes `$2F` there, bits 3 and 5 out, bit 4 in. The datasette cannot tell the C64 which key is down: the KERNAL only knows that one is, so it asks to "PRESS PLAY ON TAPE" or "PRESS RECORD & PLAY ON TAPE" and trusts the user.

Each falling edge of the read signal sets bit 4 of the interrupt control register of CIA 1 (`$DC0D`, [ICR](cia#icr)) and, when enabled there, raises an IRQ. A loader measures the time between two edges with a CIA timer: that time is all the information a pulse carries (see [FLAG pin](cia#flag-pin)).

The KERNAL's interrupt handler also watches the keys, 60 times per second: when no key is down it stops the motor and clears the interlock flag at `$C0` ([CAS1](c64-memory#cas1)); when a key is down and that flag is 0, it starts the motor. This is why the tape moves as soon as PLAY is pressed at the BASIC prompt. Tape routines set the flag to keep the motor under their own control, and a program that replaces the KERNAL interrupt drives bit 5 itself.

## Pulses {#tape-pulses}

The KERNAL writes three lengths of pulse (a full period of the square signal, falling edge to falling edge). Their usual lengths, in cycles of a PAL machine and as the value stored in a [TAP](#tap) file (cycles divided by 8):

| Pulse | TAP value | Cycles | Duration (PAL) |
|---|---|---|---|
| Short (S) | `$30` | about 384 | about 390 µs |
| Medium (M) | `$42` | about 528 | about 536 µs |
| Long (L) | `$56` | about 688 | about 698 µs |

Tapes vary with the speed of the recorder that made them, so readers accept ranges around these values; tools that analyse TAP files commonly take `$24-$36` as short, `$37-$49` as medium and `$4A-$64` as long.

## Bits and bytes {#tape-bytes}

| Symbol | Pulses |
|---|---|
| Bit 0 | S M |
| Bit 1 | M S |
| Byte marker | L M |
| End of data marker | L S |

A byte is written as a byte marker, its 8 bits starting with bit 0, then a parity bit: 1 if the byte holds an even number of 1 bits, so that the nine bits together hold an odd number. That makes 20 pulses, about 9,500 cycles, close to 100 bytes per second.

## Blocks {#tape-blocks}

Each block of data is recorded twice, so that the KERNAL can mend a byte read badly in one copy with the other.

| Part | Content |
|---|---|
| Leader | Short pulses: about 10 seconds before the first header of a file, a few seconds before the other blocks |
| Countdown | Bytes `$89`, `$88`… `$81` |
| Data | The bytes of the block |
| Checksum | The exclusive OR of all the data bytes |
| End of data | Marker L S |
| Gap | About 80 short pulses |
| Countdown | Bytes `$09`, `$08`… `$01`: the repeated copy |
| Data, checksum, end of data | Same as the first copy |
| Trailer | About 80 short pulses |

The countdown tells the reader that the leader is over and which copy follows. After the second copy, LOAD prints `?LOAD ERROR` only if a byte was bad in both copies.

#### A file on tape

A program is two blocks: a header block (192 bytes, read into the cassette buffer at `$033C`), then the program itself as one data block of any length. A sequential data file is a header followed by data blocks of 192 bytes.

## The header block {#tape-header}

| Offset | Size | Content |
|---|---|---|
| `$00` | 1 | Block type (see below) |
| `$01-$02` | 2 | Start address, low byte first |
| `$03-$04` | 2 | End address: the address after the last byte |
| `$05-$14` | 16 | File name |
| `$15-$BF` | 171 | Padded with spaces (`$20`); free for the program's own use |

| Type | Block |
|---|---|
| 1 | Header of a relocatable program: LOAD puts it at the start of BASIC unless the secondary address is 1. SAVE writes it for an even secondary address |
| 2 | Data block of a sequential file: the type byte, then 191 bytes of data |
| 3 | Header of a program that always loads at its own address. SAVE writes it for an odd secondary address |
| 4 | Header of a sequential data file |
| 5 | End of tape: the KERNAL does not search past it. SAVE writes it after the file for a secondary address of 2 or 3 |

When searching for a file, the KERNAL reads each header and prints `FOUND name`; with a name given, it skips the files whose names do not start with it.

## PAL and NTSC {#tape-timing}

The KERNAL times pulses in cycles of the processor clock, the same counts on both standards. The clock of an NTSC machine is faster (1,022,727 Hz against 985,248 Hz), so its pulses are about 4% shorter in time. While reading, the KERNAL adjusts its thresholds to the speed it measures, and tapes recorded on one standard load on the other. Turbo loaders with fixed thresholds can be more fussy.

A [TAP](#tap) file counts pulses in cycles of the machine that made it, and says which standard that was. The emulator converts each pulse so that a tape plays at the same speed on both standards, as a real cassette does.
