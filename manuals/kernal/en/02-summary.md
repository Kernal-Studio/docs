# Routine summary {#summary}

The 39 routines of the [jump table](#jump-table), in address order. The routines marked with a vector go through a [RAM vector](#vectors) that a program can redirect. The last column gives where the code of each routine starts in the ROM 901227-03, which helps to read a disassembly or to set a breakpoint; it changes from one ROM to another, so programs always call the table. LOAD and SAVE start with a few instructions that store their parameters before jumping through their vector.

| Address | Name | Purpose | Vector | Body |
|---|---|---|---|---|
| `$FF81` | [CINT](#cint) | Initialize the VIC-II and the screen editor | | `$FF5B` |
| `$FF84` | [IOINIT](#ioinit) | Initialize the CIAs, the SID and the processor port | | `$FDA3` |
| `$FF87` | [RAMTAS](#ramtas) | Clear pages 0, 2 and 3, test the RAM, set the memory limits | | `$FD50` |
| `$FF8A` | [RESTOR](#restor) | Restore the default RAM vectors | | `$FD15` |
| `$FF8D` | [VECTOR](#vector) | Read or set all the RAM vectors | | `$FD1A` |
| `$FF90` | [SETMSG](#setmsg) | Choose which KERNAL messages are printed | | `$FE18` |
| `$FF93` | [SECOND](#second) | Send a secondary address after LISTEN | | `$EDB9` |
| `$FF96` | [TKSA](#tksa) | Send a secondary address after TALK | | `$EDC7` |
| `$FF99` | [MEMTOP](#memtop) | Read or set the top of memory | | `$FE25` |
| `$FF9C` | [MEMBOT](#membot) | Read or set the bottom of memory | | `$FE34` |
| `$FF9F` | [SCNKEY](#scnkey) | Scan the keyboard | | `$EA87` |
| `$FFA2` | [SETTMO](#settmo) | Set the time-out flag of IEEE-488 cartridges | | `$FE21` |
| `$FFA5` | [ACPTR](#acptr) | Receive a byte from the serial bus | | `$EE13` |
| `$FFA8` | [CIOUT](#ciout) | Send a byte on the serial bus | | `$EDDD` |
| `$FFAB` | [UNTLK](#untlk) | Send UNTALK on the serial bus | | `$EDEF` |
| `$FFAE` | [UNLSN](#unlsn) | Send UNLISTEN on the serial bus | | `$EDFE` |
| `$FFB1` | [LISTEN](#listen) | Order a device to listen | | `$ED0C` |
| `$FFB4` | [TALK](#talk) | Order a device to talk | | `$ED09` |
| `$FFB7` | [READST](#readst) | Read the status byte | | `$FE07` |
| `$FFBA` | [SETLFS](#setlfs) | Set the logical file, device and secondary address | | `$FE00` |
| `$FFBD` | [SETNAM](#setnam) | Set the file name | | `$FDF9` |
| `$FFC0` | [OPEN](#open) | Open a logical file | `IOPEN` | `$F34A` |
| `$FFC3` | [CLOSE](#close) | Close a logical file | `ICLOSE` | `$F291` |
| `$FFC6` | [CHKIN](#chkin) | Make a file the input channel | `ICHKIN` | `$F20E` |
| `$FFC9` | [CHKOUT](#chkout) | Make a file the output channel | `ICKOUT` | `$F250` |
| `$FFCC` | [CLRCHN](#clrchn) | Restore the keyboard and screen channels | `ICLRCH` | `$F333` |
| `$FFCF` | [CHRIN](#chrin) | Read a byte from the input channel | `IBASIN` | `$F157` |
| `$FFD2` | [CHROUT](#chrout) | Write a byte to the output channel | `IBSOUT` | `$F1CA` |
| `$FFD5` | [LOAD](#load) | Load or verify a file into memory | `ILOAD` | `$F49E` |
| `$FFD8` | [SAVE](#save) | Save memory to a file | `ISAVE` | `$F5DD` |
| `$FFDB` | [SETTIM](#settim) | Set the jiffy clock | | `$F6E4` |
| `$FFDE` | [RDTIM](#rdtim) | Read the jiffy clock | | `$F6DD` |
| `$FFE1` | [STOP](#stop) | Test the STOP key | `ISTOP` | `$F6ED` |
| `$FFE4` | [GETIN](#getin) | Get a character without waiting | `IGETIN` | `$F13E` |
| `$FFE7` | [CLALL](#clall) | Forget all open files and restore the channels | `ICLALL` | `$F32F` |
| `$FFEA` | [UDTIM](#udtim) | Advance the jiffy clock and read the STOP key | | `$F69B` |
| `$FFED` | [SCREEN](#screen) | Return the size of the screen | | `$E505` |
| `$FFF0` | [PLOT](#plot) | Read or set the cursor position | | `$E50A` |
| `$FFF3` | [IOBASE](#iobase) | Return the address of the I/O chips | | `$E500` |

## Routines by subject {#by-subject}

- System: [CINT](#cint), [IOINIT](#ioinit), [RAMTAS](#ramtas), [RESTOR](#restor), [VECTOR](#vector), [SETMSG](#setmsg), [MEMTOP](#memtop), [MEMBOT](#membot), [SETTMO](#settmo), [IOBASE](#iobase).
- Files and channels: [SETLFS](#setlfs), [SETNAM](#setnam), [OPEN](#open), [CLOSE](#close), [CHKIN](#chkin), [CHKOUT](#chkout), [CLRCHN](#clrchn), [CHRIN](#chrin), [CHROUT](#chrout), [GETIN](#getin), [CLALL](#clall), [READST](#readst), [LOAD](#load), [SAVE](#save).
- Serial bus: [LISTEN](#listen), [SECOND](#second), [CIOUT](#ciout), [UNLSN](#unlsn), [TALK](#talk), [TKSA](#tksa), [ACPTR](#acptr), [UNTLK](#untlk).
- Keyboard, screen and clock: [SCNKEY](#scnkey), [STOP](#stop), [SCREEN](#screen), [PLOT](#plot), [SETTIM](#settim), [RDTIM](#rdtim), [UDTIM](#udtim).
