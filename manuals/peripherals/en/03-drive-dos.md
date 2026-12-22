## DOS commands {#dos-commands}

Commands go to the drive's command channel, secondary address 15. From BASIC:

```basic
OPEN 15,8,15,"I0":CLOSE 15
OPEN 15,8,15:PRINT#15,"S0:OLDFILE":CLOSE 15
```

From machine language, the command is the file name given to [SETNAM](kernal#setnam) before [OPEN](kernal#open), or bytes sent with [CHROUT](kernal#chrout) after `CHKOUT`. The `0` after the command letter is the drive number; the 1541 has a single drive and accepts it or leaves it out. Commands can be abbreviated to their first letter.

| Command | Syntax | Effect |
|---|---|---|
| NEW | `N0:name,id` | Formats the disk, with this name and two-character ID. Without `,id`, only clears the BAM and directory of a disk already formatted (fast) |
| SCRATCH | `S0:name` | Deletes files; `*` and `?` wildcards accepted, several names separated by commas. The error channel then gives `01, FILES SCRATCHED,nn,00` with nn the number of files |
| RENAME | `R0:new=old` | Renames a file |
| COPY | `C0:new=old` | Copies a file on the same disk; `C0:new=a,b,c` joins several files into one |
| INITIALIZE | `I0` | Reads the BAM of the disk in the drive again (after a disk change) |
| VALIDATE | `V0` | Rebuilds the BAM from the directory and the file chains, frees the sectors of unclosed files and removes their entries |
| BLOCK-READ | `U1:ch,0,t,s` | Reads sector s of track t into the buffer of channel ch (opened with `OPEN n,8,ch,"#"`) |
| BLOCK-WRITE | `U2:ch,0,t,s` | Writes the buffer of channel ch to sector s of track t |
| BUFFER-POINTER | `B-P:ch,pos` | Sets the position of the next byte read or written in the buffer of channel ch |
| BLOCK-ALLOCATE | `B-A:0,t,s` | Marks a sector as used in the BAM. Error 65 if it already is: the track and sector of the message give the next free one |
| BLOCK-FREE | `B-F:0,t,s` | Marks a sector as free in the BAM |
| BLOCK-EXECUTE | `B-E:ch,0,t,s` | Reads a sector into a buffer and runs it as 6502 code |
| MEMORY-READ | `M-R` lo hi n | Puts n bytes of drive memory from address hi×256+lo in the error channel, to read with `GET#` or [CHRIN](kernal#chrin) |
| MEMORY-WRITE | `M-W` lo hi n data… | Writes n bytes (at most 34) into drive memory |
| MEMORY-EXECUTE | `M-E` lo hi | Runs 6502 code in the drive at that address (`JSR`; the routine ends with `RTS`) |
| USER | `U3` to `U8` | Jump to `$0500`, `$0503`… `$050F`: entry points of a routine put in buffer 2 by `M-W` |
| RESET | `UI` | Warm reset of the drive, through its NMI vector |
| POWER-ON | `UJ` | Full reset, as at power-on |
| SPEED | `UI-` / `UI+` | Bus timing for a VIC-20 / for a C64 (the default) |
| POSITION | `P` ch lo hi pos | REL files: moves channel ch (with 96 added) to record hi×256+lo, byte pos |
| EXECUTE | `&name` | Loads a USR file holding 6502 code into the drive and runs it |

After `M-R`, `M-W` and `M-E`, the address and the count are bytes, not text: in BASIC, `PRINT#15,"M-R"CHR$(0)CHR$(7)CHR$(1)` reads one byte at `$0700`. `B-R` and `B-W` also exist, but have a flaw with the first byte of the buffer; `U1` and `U2` replace them.

#### Changing the device number

The device number lives in the drive's RAM: its value plus `$20` at `$77` (listen address) and plus `$40` at `$78` (talk address). Writing both changes the number until the next reset:

```basic
OPEN 15,8,15:PRINT#15,"M-W"CHR$(119)CHR$(0)CHR$(2)CHR$(9+32)CHR$(9+64):CLOSE 15
```

## DOS error codes {#dos-errors}

Reading the command channel gives one line: `code,message,track,sector` followed by a carriage return, for example `00, OK,00,00` or `62,FILE NOT FOUND,00,00`. Reading it clears the error. The LED blinks while an error is pending. Codes below 20 are not errors.

| Code | Message | Meaning |
|---|---|---|
| 00 | OK | No error |
| 01 | FILES SCRATCHED | Answer to `S`: the track field gives the number of files deleted |
| 20 | READ ERROR | Header block of the sector not found |
| 21 | READ ERROR | No sync mark on the track: unformatted disk, no disk, or head misaligned |
| 22 | READ ERROR | Data block not found (its identifier byte is not `$07`) |
| 23 | READ ERROR | Checksum of the data block wrong |
| 24 | READ ERROR | Invalid GCR code while decoding (a bit pattern that is not in the table) |
| 25 | WRITE ERROR | Verification after writing failed |
| 26 | WRITE PROTECT ON | Writing to a protected disk |
| 27 | READ ERROR | Checksum of the header block wrong |
| 28 | WRITE ERROR | The data block written ran into the next sector's sync |
| 29 | DISK ID MISMATCH | The ID in the sector headers differs from the one in memory: disk changed without initialising, or damaged header |
| 30 | SYNTAX ERROR | The command cannot be parsed |
| 31 | SYNTAX ERROR | Unknown command |
| 32 | SYNTAX ERROR | Command line longer than 58 characters |
| 33 | SYNTAX ERROR | Invalid file name, for example a wildcard where one name is needed |
| 34 | SYNTAX ERROR | No file name where one is needed |
| 39 | SYNTAX ERROR | Unknown command on the command channel, or `&` file not found |
| 50 | RECORD NOT PRESENT | REL file: record beyond the end (normal while extending a file) |
| 51 | OVERFLOW IN RECORD | REL file: more data than the record length |
| 52 | FILE TOO LARGE | REL file: the record cannot fit on the disk |
| 60 | WRITE FILE OPEN | Opening for reading a file still open for writing |
| 61 | FILE NOT OPEN | Access to a file that is not open |
| 62 | FILE NOT FOUND | No file with this name |
| 63 | FILE EXISTS | Creating a file whose name is taken |
| 64 | FILE TYPE MISMATCH | The type given when opening differs from the file's |
| 65 | NO BLOCK | `B-A` on a sector already used; track and sector give the next free one |
| 66 | ILLEGAL TRACK AND SECTOR | Track or sector outside the disk |
| 67 | ILLEGAL SYSTEM T OR S | Same, for a sector the DOS itself asked for (a broken link) |
| 70 | NO CHANNEL | All channels or buffers in use |
| 71 | DIR ERROR | The BAM count does not match the bits: validate the disk |
| 72 | DISK FULL | No free sector, or the directory is full |
| 73 | CBM DOS V2.6 1541 | After power-on or reset: version of the DOS (not an error) |
| 74 | DRIVE NOT READY | No disk in the drive |

The KERNAL itself only reports device problems through [STATUS](kernal#status) (for example `$80`: device not present); file-level errors like 62 are only known by reading the command channel (see the [recipe](#recipe-error-channel)).

## GCR recording {#gcr}

The 1541 never writes the bytes as they are. A magnetic disk can only hold a limited run of identical bits: the read electronics see flux changes (1 bits) and count the time between them to place the 0 bits. Group Code Recording (GCR) turns each 4-bit nibble into a 5-bit code with at most two 0 bits in a row, and never more than eight 1 bits in a row. Four bytes thus become five on the disk.

| Nibble | GCR | Nibble | GCR |
|---|---|---|---|
| `$0` | `01010` | `$8` | `01001` |
| `$1` | `01011` | `$9` | `11001` |
| `$2` | `10010` | `$A` | `11010` |
| `$3` | `10011` | `$B` | `11011` |
| `$4` | `01110` | `$C` | `01101` |
| `$5` | `01111` | `$D` | `11101` |
| `$6` | `10110` | `$E` | `11110` |
| `$7` | `10111` | `$F` | `10101` |

A byte is coded high nibble first, and the bits pass under the head most significant first.

#### Sync mark

Ten or more 1 bits in a row cannot appear in GCR data: such a run is a sync mark. The drive's hardware detects it (VIA 2 PB7 goes to 0) and the byte counter starts again on the first 0 bit after it, so that bytes are aligned on the disk. The DOS writes five `$FF` bytes (40 one bits) as a sync.

#### Layout of a sector

Each sector is made of two blocks, each after its own sync:

| Part | Bytes before GCR | On the disk |
|---|---|---|
| Sync | | 5 × `$FF` |
| Header block | `$08`, checksum, sector, track, ID byte 2, ID byte 1, `$0F`, `$0F` | 10 GCR bytes |
| Header gap | | About 9 × `$55` (not GCR) |
| Sync | | 5 × `$FF` |
| Data block | `$07`, 256 data bytes, checksum, `$00`, `$00` | 325 GCR bytes |
| Gap between sectors | | `$55` bytes; their number depends on the zone, so that the sectors fill the track |

The header checksum is the exclusive OR of the sector, the track and both ID bytes; the data checksum is the exclusive OR of the 256 data bytes. The ID bytes come in reverse order: the byte at `$A3` of the BAM first, then the one at `$A2`. When reading a sector, the DOS waits for a sync, reads a header and compares it with the one it seeks, then waits for the next sync and reads the data block. The gap after the header gives the drive time to switch to writing when it replaces a data block without touching the header.
