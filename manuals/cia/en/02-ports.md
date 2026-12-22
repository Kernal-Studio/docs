# Parallel ports {#ports}

Each CIA has two 8-bit ports, A and B. Each line of a port can be an input or an output, chosen bit by bit. The same chapter covers the other pins of the chip that programs meet: the handshake lines PC and FLAG, and the serial shift register.

## Data and direction registers {#ddr}

A port uses two registers: the data register (PRA at offset `$0`, PRB at `$1`) and the data direction register (DDRA at `$2`, DDRB at `$3`).

- A bit at 1 in the direction register makes the line an **output**: the chip drives it with the value of the same bit in the data register.
- A bit at 0 makes it an **input**: the chip leaves the line to the outside world. Each line has a pull-up resistor inside the chip, so an input that nothing pulls low reads 1.

Writing the data register always stores the value, even into bits that are inputs: the value appears on the line as soon as the bit becomes an output. Reading the data register returns the **level of the pins**, for inputs and outputs alike. An output written at 1 therefore reads 0 if something outside pulls it low harder than the chip pulls it high: this is how a joystick or a key pressed on the keyboard can show up in a port that drives its lines (see [joysticks and the keyboard](#joystick-conflicts)).

On the C64, most lines are active low: a pressed key, a joystick switch or an asserted serial bus input read as 0.

#### Changing one line

The other lines of a port often belong to something else (the KERNAL, the serial bus, the VIC-II bank). Change one line with a read-modify-write that keeps the other bits:

```asm
lda $dd00
and #%11111100   // clear the bits to change
ora #%00000010   // set the new value
sta $dd00
```

Check the direction register too: a bit written into an input line does nothing until it becomes an output.

## Timer outputs on port B {#port-b-timer-output}

Bits 6 and 7 of port B can carry the timers: when bit 1 (`PBON`) of a control register is set, PB6 shows the state of timer A and PB7 that of timer B, whatever DDRB says (see [output on PB6 and PB7](#timer-output)). Clear `PBON` to give the lines back to the port. On CIA 1 these lines are also keyboard rows 6 and 7; on CIA 2 they are user port lines.

## The PC and FLAG pins {#flag-pin}

Each 6526 has two handshake pins beside its ports:

- **PC** goes low for one cycle after each read or write of port B. On CIA 2 it reaches the user port, to tell a parallel device that a byte was taken or written. On CIA 1 it is not used.
- **FLAG** is an input: a falling edge (high to low transition) sets bit 4 of the interrupt register, and raises an interrupt if that source is enabled (see [interrupts](#icr)).

| Chip | FLAG wired to | Used by |
|---|---|---|
| CIA 1 | Cassette read line, and the SRQ line of the serial bus | KERNAL tape routines: each pulse of the tape gives an edge |
| CIA 2 | User port, pin B | KERNAL RS-232: the start bit of a received byte; parallel transfers with handshake |

## Serial shift register {#shift-register}

The SDR register (offset `$C`) is an 8-bit shift register connected to the SP (serial data) and CNT (clock) pins, which both CIAs bring to the user port. The KERNAL does not use it, nor does the 1541 drive: the serial bus of the C64 is driven bit by bit through port A of CIA 2 (see [serial bus](#serial-bus)).

Bit 6 (`SPMODE`) of control register A chooses the direction:

| `SPMODE` | Mode | Behavior |
|---|---|---|
| 0 | Input | Each rising edge on CNT shifts in the bit present on SP. After 8 bits the byte is copied into SDR and bit 3 of the interrupt register is set. |
| 1 | Output | Writing SDR starts sending. Timer A sets the rate: CNT changes state at each underflow, so one bit takes two underflows. After 8 bits, bit 3 of the interrupt register is set. |

Bits are shifted most significant first. In output mode, timer A must run in continuous mode. Writing the next byte into SDR before the current one is finished lets bytes follow without a gap.

On the user port, CIA 1 brings CNT to pin 4 and SP to pin 5, CIA 2 brings CNT to pin 6 and SP to pin 7. Two C64s can thus exchange bytes through their shift registers with a simple cable. The same CNT pins feed the timers when they count external pulses (`INMODE`, see [control registers](#control-registers)).
