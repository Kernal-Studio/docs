# Overview {#overview}

This manual describes what can be plugged into a Commodore 64 and the files that hold the content of disks, tapes and cartridges. Each chapter gives the hardware view (lines, registers, timings) and the data layouts a program or a tool needs, byte by byte.

| Chapter | Subject |
|---|---|
| [The 1541 disk drive](#drive-1541) | The drive, its disk geometry, the BAM and directory, DOS commands and errors, GCR recording |
| [The datasette](#datasette) | The tape drive, its lines and the KERNAL tape format |
| [File formats](#formats) | PRG, P00, D64, G64, T64, TAP and CRT files |
| [Cartridges](#cartridges) | EXROM and GAME, start-up signature, the banking of each emulated type |
| [Keyboard and controllers](#input) | Key matrix, KERNAL keyboard variables, joysticks, paddles, 1351 mouse |
| [The serial bus](#serial-bus) | Lines, byte handshake and commands of the bus used by drives and printers |
| [Recipes](#recipes) | Short routines: error channel, joystick, paddle, one key, a cartridge |

## The ports of the C64 {#ports}

Seen from the back and the right side, the C64 offers these connectors:

| Port | Connector | Read or driven by | Typical devices | Chapter |
|---|---|---|---|---|
| Control ports 1 and 2 | Two 9-pin D-sub plugs on the right side | CIA 1 (`$DC00`, `$DC01`), SID (`$D419`, `$D41A`), VIC-II (light pen, port 1 only) | Joysticks, paddles, 1351 mouse, light pen | [Keyboard and controllers](#input) |
| Expansion port | 44-contact edge connector at the back left | The PLA (EXROM, GAME), the address and data buses | Cartridges, freezers, RAM expansions | [Cartridges](#cartridges) |
| Cassette port | 12-contact edge connector (6 signals) | Processor port `$01`, CIA 1 FLAG | Datasette (1530, C2N) | [The datasette](#datasette) |
| Serial port | 6-pin DIN socket | CIA 2 port A (`$DD00`) | 1541 and other drives, printers | [The serial bus](#serial-bus) |
| User port | 24-contact edge connector | CIA 2 port B (`$DD01`) and some lines of port A | Modems (RS-232), parallel cables of fast loaders, home-made hardware | [CIA manual](cia#user-port) |
| Audio/video | 5 or 8-pin DIN socket | VIC-II, SID | Monitor, amplifier | |
| RF output | RCA socket | VIC-II, SID through the modulator | Television | |

The keyboard is not on a port: it is wired inside the machine to CIA 1, the same lines as the control ports (see [the keyboard matrix](#keyboard-matrix)).

## Control port pins {#control-port-pins}

| Pin | Signal | Use |
|---|---|---|
| 1 | Up | Joystick up; 1351 mouse right button |
| 2 | Down | Joystick down |
| 3 | Left | Joystick left; fire button of paddle X |
| 4 | Right | Joystick right; fire button of paddle Y |
| 5 | POT Y | Second potentiometer, read by the SID |
| 6 | Fire | Joystick fire; light pen trigger on port 1; 1351 left button |
| 7 | +5 V | Supply, for a small current only |
| 8 | GND | Ground |
| 9 | POT X | First potentiometer, read by the SID |

The four directions and fire are switches to ground: a closed switch reads 0.

## Cassette port {#cassette-port}

| Contact | Signal | Connected to |
|---|---|---|
| A-1 | GND | Ground |
| B-2 | +5 V | Supply of the datasette's electronics |
| C-3 | Motor | Motor supply, switched by bit 5 of `$01` |
| D-4 | Read | CIA 1 FLAG input |
| E-5 | Write | Bit 3 of `$01` |
| F-6 | Sense | Bit 4 of `$01` (0: a key of the datasette is down) |

The lower and upper contact of each pair carry the same signal.

## Expansion port {#expansion-port}

The expansion port carries the whole system bus: the 16 address lines, the 8 data lines, R/W, the clocks (Φ2 and the dot clock), the interrupt lines IRQ and NMI, RESET, DMA and BA, the +5 V supply and the ground. A cartridge also gets:

- **ROML** and **ROMH**, low when the processor (or the VIC-II) reads the cartridge's ROM windows;
- **I/O 1** and **I/O 2**, low for accesses to `$DE00-$DEFF` and `$DF00-$DFFF`;
- **EXROM** and **GAME**, two inputs of the PLA that the cartridge pulls low to map its ROM (see [memory modes](#cartridge-modes)).

## User port {#user-port}

The user port gives access to CIA 2: its 8-bit port B (`$DD01`, pins C to L), bit 2 of port A (pin M), the FLAG input (pin B) and the PC output (pin 8), the serial register lines CNT and SP of both CIAs, the reset line, ground, +5 V and 9 V AC. The KERNAL uses it for RS-232 at TTL levels. Its registers are described in the [CIA manual](cia#user-port).

## In Kernal Studio {#in-kernal-studio}

The emulator of Kernal Studio provides:

- a **1541 drive** as device 8, with its own 6502 running the DOS ROM, when the ROM file of the drive is set; disks come from D64 and G64 images;
- a **datasette**, always present, playing TAP images (versions 0 and 1) and T64 archives turned into tapes;
- **cartridges** from CRT files, of the eight hardware types listed in [Cartridges](#cartridges);
- for each control port, a **joystick** (PC keys, gamepads, on-screen joystick), a **1351 mouse**, **paddles** or nothing.

PRG files, D64, G64, T64, TAP and CRT images are all accepted by Load a program…; the other formats of [File formats](#formats) are described for reference.
