# CIA 2 ports {#cia2-ports}

Port A of CIA 2 ([`$DD00`](c64-memory#ci2pra)) is shared by three users: the VIC-II, the serial bus and the RS-232 interface. Port B ([`$DD01`](c64-memory#ci2prb)) goes to the user port.

| Bit of `$DD00` | Direction set by the KERNAL | Use |
|---|---|---|
| 0 | Output | VIC-II bank, address bit 14 (inverted) |
| 1 | Output | VIC-II bank, address bit 15 (inverted) |
| 2 | Output | User port PA2: RS-232 transmitted data (TXD) |
| 3 | Output | Serial bus ATN out |
| 4 | Output | Serial bus CLK out |
| 5 | Output | Serial bus DATA out |
| 6 | Input | Serial bus CLK in |
| 7 | Input | Serial bus DATA in |

Every write to `$DD00` touches all these users: change one group of bits with a read-modify-write that keeps the others (see [changing one line](#ddr)).

## VIC-II bank {#vic-bank}

The VIC-II sees 16 KB at a time. Bits 0 and 1 of `$DD00` give it the two missing address bits, **inverted**: `%11` selects bank 0 (`$0000-$3FFF`, the default), `%10` bank 1, `%01` bank 2, `%00` bank 3 (`$C000-$FFFF`). The full table, with the places where the VIC-II sees the character ROM, is in [VIC-II banks](c64-memory#vic-banks).

Bits 0 and 1 must be outputs in `$DD02`, which the KERNAL sets. If they were inputs, the pull-up resistors would make them read as 1, which selects bank 0.

## Serial bus {#serial-bus}

The serial bus (IEC) links the C64 to disk drives and printers through three lines: ATN, CLK and DATA. Each line is open collector: any device can pull it low, and it is high only when every device releases it. The C64 drives the lines through inverters, so the output bits work the opposite way to the lines:

| Bits | Write 1 | Write 0 |
|---|---|---|
| 3, 4, 5 (ATN, CLK, DATA out) | Pulls the line low (asserted) | Releases the line |

The input bits read the lines themselves: bit 6 is CLK, bit 7 is DATA, 1 when the line is high (released by everybody), 0 when some device, the C64 included, pulls it low. ATN cannot be read back by the C64.

The KERNAL routines (`LISTEN`, `TALK`, `CIOUT`, `ACPTR`…) handle the protocol; fast loaders replace them with their own code on both sides of the bus. Such code reads `$DD00` at exact moments, so the VIC-II bank bits written back must be preserved as everywhere else.

## User port and RS-232 {#user-port}

Port B of CIA 2 brings 8 lines, PB0-PB7, to the user port, with PA2, the PC2 and FLAG2 handshake pins (see [PC and FLAG](#flag-pin)), and the CNT and SP pins of both CIAs. The KERNAL leaves port B as inputs. A program can use these lines for its own hardware: set the direction in [`$DD03`](c64-memory#c2ddrb), then read or write `$DD01`.

The RS-232 routines of the KERNAL (device 2) use the lines as follows, with TTL levels; a level converter is needed for a real RS-232 port:

| Line | User port pin | Signal | Direction |
|---|---|---|---|
| PB0 (and FLAG2) | C (and B) | RXD, received data | Input |
| PB1 | D | RTS, request to send | Output |
| PB2 | E | DTR, data terminal ready | Output |
| PB3 | F | RI, ring indicator | Input |
| PB4 | H | DCD, carrier detect | Input |
| PB5 | J | not used by RS-232 | |
| PB6 | K | CTS, clear to send | Input |
| PB7 | L | DSR, data set ready | Input |
| PA2 | M | TXD, transmitted data | Output |

The other pins of the connector: ground (1, 12, A, N), +5 V (2), the reset line (3), CNT and SP of both CIAs (4 to 7), PC2 (8), the ATN line of the serial bus (9) and 9 V AC (10, 11). Opening an RS-232 file turns PB1 and PB2 into outputs.

The KERNAL times the bits with the timers of CIA 2 and receives them under NMI. While RS-232 is open, a program must leave CIA 2 interrupts and timers alone.
