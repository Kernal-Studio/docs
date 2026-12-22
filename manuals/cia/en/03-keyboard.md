# Keyboard and control ports {#keyboard}

CIA 1 reads the keyboard and the two control ports. Its port A ([`$DC00`](c64-memory#ciapra)) drives the 8 columns of the keyboard matrix, its port B ([`$DC01`](c64-memory#ciaprb)) reads the 8 rows. The joysticks are wired on the same lines, which is why the keyboard and the joysticks can disturb each other.

## Scanning the matrix {#keyboard-scan}

The 64 keys sit at the crossings of 8 column wires and 8 row wires: a pressed key connects its column to its row. With port A as outputs and port B as inputs (`$FF` in `$DC02`, `$00` in `$DC03`, as the KERNAL sets them):

- write into `$DC00` a byte with a 0 in the bit of each column to test, 1 elsewhere;
- read `$DC01`: a bit at 0 means that a key in this row is pressed in one of the selected columns.

Writing `$00` selects all the columns at once: `$DC01` then reads `$FF` if no key at all is pressed, a quick test before a full scan. A full scan selects one column at a time (`%11111110`, `%11111101`… `%01111111`) and reads 8 bytes (see [reading the keyboard](#recipe-keyboard)).

The matrix also works the other way round: with port B as outputs and port A as inputs, write rows into `$DC01` and read the columns in `$DC00`.

The KERNAL scans the keyboard in its interrupt handler, 60 times per second (routine `SCNKEY`), and leaves the result in its keyboard buffer. A program that scans the keyboard itself must not let this handler run between its write to `$DC00` and its read of `$DC01`: disable interrupts (`SEI`), stop the KERNAL interrupt ([recipe](#recipe-stop-kernal-irq)) or bank the KERNAL out.

## Key table {#keyboard-matrix}

Columns are the bits of port A (`$DC00`), rows the bits of port B (`$DC01`).

| | PB0 | PB1 | PB2 | PB3 | PB4 | PB5 | PB6 | PB7 |
|---|---|---|---|---|---|---|---|---|
| **PA0** | INST/DEL | RETURN | CRSR ←→ | F7 | F1 | F3 | F5 | CRSR ↑↓ |
| **PA1** | 3 | W | A | 4 | Z | S | E | Left SHIFT |
| **PA2** | 5 | R | D | 6 | C | F | T | X |
| **PA3** | 7 | Y | G | 8 | B | H | U | V |
| **PA4** | 9 | I | J | 0 | M | K | O | N |
| **PA5** | + | P | L | - | . | : | @ | , |
| **PA6** | £ | \* | ; | CLR/HOME | Right SHIFT | = | ↑ | / |
| **PA7** | 1 | ← | CTRL | 2 | SPACE | C= | Q | RUN/STOP |

Notes:

- SHIFT LOCK is a latching switch wired in parallel with the left SHIFT: it reads as left SHIFT held down.
- The cursor keys and F keys have a single position each: the KERNAL derives CRSR ← from CRSR → plus SHIFT, F2 from F1 plus SHIFT, and so on.
- RESTORE is not in the matrix (see [RESTORE](#restore)).

To test a single key, select its column and test its row bit. For SPACE (column 7, row 4):

```asm
lda #%01111111   // column 7
sta $dc00
lda $dc01
and #%00010000   // row 4
beq space_down   // 0 = pressed
```

## Several keys and ghosting {#ghosting}

The matrix has no diodes. When three keys at three corners of a rectangle of the matrix are held (two in the same column, two in the same row), current flows through all three and the key at the fourth corner reads as pressed too: this is **ghosting**. A program cannot tell the ghost from a real key. Games that read several keys at once choose keys that cannot form such a rectangle, or accept the risk.

Holding several keys of the same column, or of the same row, is safe: each key still reads in its own place.

## RESTORE {#restore}

The RESTORE key is not part of the matrix and cannot be read through CIA 1. It is wired, through a small debounce circuit, to the processor's NMI line, which it shares with the interrupt output of CIA 2. Pressing it starts the NMI handler pointed to by `$FFFA-$FFFB` (with the KERNAL: through the vector at `$0318-$0319`).

The KERNAL handler first checks whether CIA 2 caused the NMI (RS-232). Otherwise, unless an autostart cartridge takes the NMI, it checks whether RUN/STOP is held, and if so performs a warm start (RUN/STOP + RESTORE), which also initializes the CIAs again. Since NMI reacts to an edge, RESTORE has no effect while the NMI line is held low by an unacknowledged CIA 2 interrupt (see [NMI from CIA 2](#cia2-nmi)).

## Joysticks {#joysticks}

The two control ports are read through CIA 1, with one bit per switch, 0 when the switch is closed:

| Bit | Joystick 2: `$DC00` | Joystick 1: `$DC01` |
|---|---|---|
| 0 | Up | Up |
| 1 | Down | Down |
| 2 | Left | Left |
| 3 | Right | Right |
| 4 | Fire | Fire |

Bits 5-7 belong to the keyboard (and to the paddle selection for `$DC00`): mask them. A diagonal closes two switches at once, for example up and left give `%xxx11010`. Up and down, or left and right, are never closed together with a normal joystick.

Joystick 2 is read in port A although port A is an output: the joystick pulls the lines low through the pins, and reading returns the pin levels (see [data and direction registers](#ddr)). For this to work the bits 0-4 written into `$DC00` must be 1, which is the case when the KERNAL has finished its scan (`$7F` is left in `$DC00`) or after writing `$FF`.

## Joysticks and the keyboard {#joystick-conflicts}

The joysticks pull the same wires as the keyboard:

- **Joystick 1** pulls rows (port B) low. During a keyboard scan this looks like keys pressed in the selected columns: moving joystick 1 or pressing its fire button makes the KERNAL see keys and type characters (fire is row 4, which gives SPACE in column 7, for example).
- **Joystick 2** pulls columns (port A) low. It acts as if more columns were selected: alone it changes nothing, but with a key pressed at the same time the scan can see the wrong key.
- Conversely, a key pressed while a program reads a joystick can change the value: the key connects a column to a row, and a selected column (written 0) pulls the row low.

This is why most games use port 2 for the main player. To read joystick 1 without the keyboard, write `$FF` into `$DC00` first (no column selected): `$DC01` then only shows the joystick. To tell a key from a joystick during a scan, a program can read `$DC01` with no column selected and ignore the rows that are already low.

## Paddles and fire buttons {#paddles}

Paddles (and the analog lines of other controllers) are read by the SID in `$D419` (POTX) and `$D41A` (POTY), not by the CIA. The SID has a single pair of inputs: bits 6 and 7 of `$DC00` choose which control port is connected to it.

| Bits 7-6 of `$DC00` | Paddles read by the SID |
|---|---|
| `%01` | Port 1 |
| `%10` | Port 2 |

The keyboard scan of the KERNAL rewrites `$DC00`, which changes the selection: read paddles with the KERNAL interrupt stopped, or from inside an interrupt handler. Between two scans the KERNAL leaves `$7F` there, which selects port 1. The SID measures in periods of 512 cycles: after switching ports, wait two periods (about 1,000 cycles) to be sure that the value comes from the new port (see [Paddles](sid#paddles) in the SID manual).

The paddle fire buttons are wired on the joystick lines of their port: the button of the first paddle (X, read in POTX) on bit 2 (left), that of the second paddle (Y, POTY) on bit 3 (right). Port 1 buttons read in `$DC01`, port 2 buttons in `$DC00`, 0 when pressed.
