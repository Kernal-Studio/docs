# Keyboard and controllers {#input}

The keyboard and the two control ports share the lines of CIA 1; the analog inputs of the control ports go to the SID. This chapter gives the tables a program needs to read them directly. The [CIA manual](cia#keyboard) explains the port electronics in more depth.

## The keyboard matrix {#keyboard-matrix}

The 64 keys (all but RESTORE) sit at the crossings of 8 columns and 8 rows. The columns are wired to port A of CIA 1 (`$DC00`, [CIAPRA](c64-memory#ciapra)), set as outputs; the rows to port B (`$DC01`, [CIAPRB](c64-memory#ciaprb)), set as inputs. To read a column, write a byte with its bit at 0 and the others at 1 into `$DC00` (the value is given under each column below), then read `$DC01`: each row bit at 0 is a key held in that column.

The number after each key is its matrix code, column × 8 + row, the code the KERNAL keeps at `$CB` and `$C5`.

| | PA0 (`$FE`) | PA1 (`$FD`) | PA2 (`$FB`) | PA3 (`$F7`) | PA4 (`$EF`) | PA5 (`$DF`) | PA6 (`$BF`) | PA7 (`$7F`) |
|---|---|---|---|---|---|---|---|---|
| PB0 | INST/DEL (0) | 3 (8) | 5 (16) | 7 (24) | 9 (32) | `+` (40) | £ (48) | 1 (56) |
| PB1 | RETURN (1) | W (9) | R (17) | Y (25) | I (33) | P (41) | `*` (49) | ← (57) |
| PB2 | CRSR → (2) | A (10) | D (18) | G (26) | J (34) | L (42) | `;` (50) | CTRL (58) |
| PB3 | F7 (3) | 4 (11) | 6 (19) | 8 (27) | 0 (35) | `-` (43) | CLR/HOME (51) | 2 (59) |
| PB4 | F1 (4) | Z (12) | C (20) | B (28) | M (36) | `.` (44) | RIGHT SHIFT (52) | SPACE (60) |
| PB5 | F3 (5) | S (13) | F (21) | H (29) | K (37) | `:` (45) | `=` (53) | C= (61) |
| PB6 | F5 (6) | E (14) | T (22) | U (30) | O (38) | `@` (46) | ↑ (54) | Q (62) |
| PB7 | CRSR ↓ (7) | LEFT SHIFT (15) | X (23) | V (31) | N (39) | `,` (47) | `/` (55) | RUN/STOP (63) |

Notes:

- CRSR ← and CRSR ↑ are CRSR → and CRSR ↓ with SHIFT; F2, F4, F6 and F8 are F1, F3, F5 and F7 with SHIFT. The keyboard has no other keys for them.
- SHIFT LOCK is a latching switch wired in parallel with LEFT SHIFT: the program cannot tell them apart.
- Three keys held at the corners of a rectangle make the fourth corner look held too ("ghosting"): the matrix has no diodes. See [ghosting](cia#ghosting).
- The matrix can also be read the other way round: rows as outputs, columns as inputs.

## RESTORE {#restore}

RESTORE is not in the matrix: it is wired, through a small pulse circuit, to the NMI line of the processor, shared with CIA 2. Pressing it gives one NMI, whatever interrupts are masked. The KERNAL's NMI handler first lets a [cartridge](#cbm80) take over; otherwise, if RUN/STOP is held at the same moment, it resets the I/O chips and the screen and returns to BASIC's prompt without clearing the program (RUN/STOP + RESTORE). A program that changes the NMI vector at `$0318` (NMINV) can ignore the key or give it another use. See also [the RESTORE key](kernal#restore-key).

## KERNAL keyboard variables {#keyboard-variables}

The KERNAL scans the matrix in its interrupt handler, 60 times per second (routine [SCNKEY](kernal#scnkey)), turns the key into a PETSCII code (see [keyboard codes](charsets#keyboard-codes)) and puts it in a buffer read by [GETIN](kernal#getin).

| Address | Name | Content |
|---|---|---|
| `$C5` | [LSTX](c64-memory#lstx) | Matrix code of the key found at the previous scan; 64 = none |
| `$C6` | [NDX](c64-memory#ndx) | Number of characters waiting in the keyboard buffer |
| `$CB` | [SFDX](c64-memory#sfdx) | Matrix code of the key found at this scan; 64 = none |
| `$F5-$F6` | [KEYTAB](c64-memory#keytab) | Address of the table that turns matrix codes into PETSCII, chosen from the shift keys |
| `$0277-$0280` | [KEYD](c64-memory#keyd) | Keyboard buffer, 10 bytes, first character first |
| `$0289` | [XMAX](c64-memory#xmax) | Size allowed for the buffer, 10 by default (at most 10) |
| `$028A` | [RPTFLG](c64-memory#rptflg) | Key repeat: `$00` only space, cursor keys and INST/DEL repeat (default); `$80` all keys; `$40` none |
| `$028B` | [KOUNT](c64-memory#kount) | Countdown between two repeats |
| `$028C` | DELAY | Countdown before the first repeat |
| `$028D` | [SHFLAG](c64-memory#shflag) | Shift keys held: bit 0 SHIFT, bit 1 C=, bit 2 CTRL |
| `$028E` | [LSTSHF](c64-memory#lstshf) | Shift keys of the previous scan, to switch the character set only once |
| `$028F-$0290` | [KEYLOG](c64-memory#keylog) | Vector of the routine that chooses the decoding table: a hook for custom keyboards |
| `$0291` | [MODE](c64-memory#mode) | `$00`: SHIFT + C= switches the character set; `$80`: locked |

The shift keys (both SHIFTs, C=, CTRL) do not give a matrix code: they only set bits in `$028D`. A program can type for the user by writing up to 10 PETSCII codes at `$0277` and their number at `$C6`: they are read as if they were typed, after the program returns to BASIC (for example `RUN` followed by code 13).

## Joysticks {#joysticks}

A joystick is five switches to ground, read through CIA 1: joystick 2 on port A (`$DC00`), joystick 1 on port B (`$DC01`). A bit reads 0 when its switch is closed.

| Bit | Value when alone | Switch |
|---|---|---|
| 0 | `$01` | Up |
| 1 | `$02` | Down |
| 2 | `$04` | Left |
| 3 | `$08` | Right |
| 4 | `$10` | Fire |

Because they share the keyboard lines:

- Joystick 1 pulls rows low: during a keyboard scan it looks like keys (its fire button shows as SPACE, C=, … depending on the column scanned). Moving it at the BASIC prompt types characters.
- Joystick 2 pulls columns low: alone it is invisible to the scan, but together with a key held it can make the scan see the wrong key.
- To read joystick 2 cleanly, bits 0-4 of `$DC00` must be written at 1 (the KERNAL leaves `$7F`); to read joystick 1 without keyboard interference, write `$FF` into `$DC00` first.

This is why most games read joystick 2. See [joysticks and the keyboard](cia#joystick-conflicts) for the details.

## Paddles {#paddles}

A paddle is a 470 kΩ potentiometer with a fire button. A control port takes two: paddle X on the POT X line and paddle Y on POT Y. The SID measures the lines and gives a value from 0 to 255:

| Register | Name | Content |
|---|---|---|
| `$D419` | [POTX](c64-memory#potx) | Position of paddle X of the selected port |
| `$D41A` | POTY | Position of paddle Y of the selected port |

The SID has one pair of inputs only. An analog switch chooses the port it measures, driven by bits 6 and 7 of CIA 1 port A (`$DC00`):

| `$DC00` bits 7-6 | Port measured |
|---|---|
| `%01` | Control port 1 |
| `%10` | Control port 2 |

- The SID charges and discharges a capacitor through the paddle in a cycle of 512 clock cycles; the value read changes once per cycle. After switching ports, wait at least two cycles (about 1,000 processor cycles) before reading.
- The KERNAL rewrites `$DC00` while scanning the keyboard: read paddles with interrupts disabled or from an interrupt handler.
- Turning a paddle clockwise lowers its value. A line with nothing plugged in reads `$FF`.
- The fire buttons are on joystick lines: paddle X on the left line (bit 2), paddle Y on the right line (bit 3), in `$DC01` for port 1 and `$DC00` for port 2, 0 when pressed.

In Kernal Studio, the PC mouse over the C64 screen, or the on-screen paddle of the Joystick panel, turns paddle X of a port set to paddles; paddle Y reads `$FF`. More on the SID side in [Paddles](sid#paddles).

## The 1351 mouse {#mouse-1351}

The Commodore 1351 mouse has two modes. Held with its right button at power-on, it behaves as a joystick. Otherwise it is in **proportional mode**, the one programs use: it drives the POT lines so that the SID reads two counters of motion instead of a position.

| Register | Bits 1-6 | Bit 0 | Bit 7 |
|---|---|---|---|
| `$D419` (POTX) | Horizontal counter, modulo 64 | Noise: ignore | Ignore |
| `$D41A` (POTY) | Vertical counter, modulo 64 (grows when the mouse moves up) | Noise: ignore | Ignore |

| Button | Line | Read in |
|---|---|---|
| Left | Fire (bit 4) | `$DC01` for port 1, `$DC00` for port 2 |
| Right | Up (bit 0) | Same register |

To follow the mouse, read both registers regularly (once per frame is common) and compute the difference with the previous values, modulo 128. A difference from `$00` to `$3F` is a move in the positive direction, from `$40` to `$7F` a move the other way; shift it right by one to get counts, since bit 0 is noise. The counters only change once per 512-cycle measurement, and select the port through `$DC00` as for paddles. More in [1351 mouse](sid#mouse).

In Kernal Studio, a port set to a 1351 mouse follows the PC mouse while the pointer is over the C64 screen; the left and right PC buttons are those of the 1351.
