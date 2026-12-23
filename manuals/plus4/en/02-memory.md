# Memory {#memory}

The processor sees 64 KB. On a C16 the 16 KB of RAM appear four times: $4000, $8000 and $C000 are $0000 again. ROM and I/O cover the top of the map.

## Memory map {#plus4-memory-map}

| Addresses | Usual contents |
|---|---|
| $0000-$0001 | Processor port: direction, then data ([Processor port](#processor-port)) |
| $0002-$00FF | Zero page: BASIC and KERNAL variables |
| $0100-$01FF | Stack |
| $0200-$07FF | System variables, buffers, keyboard buffer at $0527, function key texts from $055D; BASIC's own stack of FOR, GOSUB and DO frames below $07B0 |
| $0800-$0BFF | Attributes of the text screen: colour and luminance of each character |
| $0C00-$0FFF | Screen codes of the text screen |
| $1001 | Start of a BASIC program; $4001 once [GRAPHIC](#graphic) has reserved a bitmap |
| $1800-$1FFF | Colours of the bitmap, when GRAPHIC reserves it |
| $2000-$3FFF | Bitmap, when GRAPHIC reserves it |
| $3FFF / $FCFF | Last byte of BASIC text and variables on a C16 / Plus/4 |
| $8000-$BFFF | ROM: BASIC 3.5, or the bank chosen ([ROM banks](#rom-banks)) |
| $C000-$FBFF | ROM: KERNAL, or the bank chosen |
| $FC00-$FCFF | KERNAL, whatever the bank: the code that switches banks |
| $FD00-$FF3F | Input/output ([Input/output](#io)) |
| $FF40-$FFFF | KERNAL, whatever the bank: jump table and vectors |

Under every ROM there is RAM. A write always goes to the RAM, even where the ROM is seen.

## ROM banks {#rom-banks}

Two writes choose what the processor reads at $8000-$FFFF:

- a write of any value to **$FF3E** shows the ROMs, to **$FF3F** the RAM (except the I/O at $FD00-$FF3F, always there);
- a write to **$FDD0-$FDDF** chooses the ROM banks by the low bits of the *address*, not by the value: bits 0-1 the bank at $8000, bits 2-3 the one at $C000.

| Bank | $8000-$BFFF | $C000-$FFFF |
|---|---|---|
| 0 | BASIC 3.5 | KERNAL |
| 1 | 3-plus-1, first half (Plus/4) | 3-plus-1, second half (Plus/4) |
| 2 | Cartridge 1, low | Cartridge 1, high |
| 3 | Cartridge 2, low | Cartridge 2, high |

$FC00-$FCFF and $FF40-$FFFF stay the KERNAL's in every bank: interrupts and the bank switching code keep working. The KERNAL bank 0 is chosen at reset. On a C16 only bank 0 holds anything.

```asm
        sta $ff3f       // RAM at $8000-$FCFF and $FF40-$FFFF
        lda $c000       // reads the RAM
        sta $ff3e       // ROMs again
```

## Input/output {#io}

| Addresses | Chip | Role |
|---|---|---|
| $FD00-$FD0F | 6551 ACIA | RS-232 serial port (Plus/4) |
| $FD10-$FD1F | 6529 | User port (Plus/4); bit 2 tells whether a datasette key is down (0) |
| $FD30-$FD3F | 6529 | Keyboard: the columns to scan, written here, then read at [$FF08](#ted-keyboard) |
| $FDD0-$FDDF | | ROM bank choice, by address ([ROM banks](#rom-banks)) |
| $FEC0-$FEFF | | The 1551 drives, on their parallel cable |
| $FF00-$FF1F | TED | Video, sound, timers, keyboard ([TED registers](#ted-registers)) |
| $FF3E / $FF3F | | A write shows the ROMs / the RAM |

The other addresses of the area answer nothing.

## Processor port {#processor-port}

As on the C64, $0000 is the direction register (1 = output) and $0001 the data register. The bits of the 7501 serve the serial bus and the datasette:

| Bit | Direction | Role |
|---|---|---|
| 0 | out | Serial DATA (1 pulls the line low) |
| 1 | out | Serial CLK (1 pulls the line low); also the datasette's write line |
| 2 | out | Serial ATN (1 pulls the line low) |
| 3 | out | Datasette motor, on while the bit is 0 |
| 4 | in | Datasette read line: it changes at each pulse of the tape |
| 6 | in | Serial CLK, as the bus is |
| 7 | in | Serial DATA, as the bus is |

Unlike the C64's port, it does not choose the ROMs.
