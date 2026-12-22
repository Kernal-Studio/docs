# Reading the SID {#reading}

Four registers can be read: two give the state of voice 3, two the position of potentiometers plugged into a control port.

| Address | Name | Content |
|---|---|---|
| `$D419` | POTX | Potentiometer X of the selected control port |
| `$D41A` | POTY | Potentiometer Y of the selected control port |
| `$D41B` | OSC3 | Upper 8 bits of the waveform of voice 3 |
| `$D41C` | ENV3 | Envelope level of voice 3 |

## OSC3 {#osc3}

`$D41B` ([RANDOM](c64-memory#random) in the memory map) returns the upper 8 bits of the waveform output of voice 3, before the envelope: it does not depend on GATE, on the envelope or on the volume. With the sawtooth it shows the top byte of the accumulator, with the triangle a value going up and down, with the pulse `$00` or `$FF`, with the noise a pseudo-random byte.

Voice 3 can therefore serve as a modulation source: a program reads OSC3 every frame and adds it to the pitch of another voice (vibrato), to a pulse width, or to the cutoff of the filter. Voice 3 is usually made silent with [3OFF](#filter-modes) (or with its envelope at 0) while it is used this way.

On the **8580**, OSC3 shows the waveform as it was one cycle earlier (for the waveforms computed from the accumulator; the noise is on time). This only matters to programs that read it with cycle-exact timing, such as the routines that detect the model.

## ENV3 {#env3}

`$D41C` ([ENV3](c64-memory#env3) in the memory map) returns the current envelope level of voice 3, 0 to 255. It follows the attack, decay, sustain and release as set for voice 3 and as driven by its GATE bit, even when voice 3 makes no sound (no waveform, or 3OFF).

A program can use it as an envelope for something else: copy it, scaled, into the filter cutoff every frame and the filter opens and closes with the notes of voice 3, or into the pulse width of another voice.

## Random numbers {#random-numbers}

The noise waveform of voice 3 is a convenient source of random numbers:

- set the frequency of voice 3 to a high value, for example `$FFFF`;
- select the noise waveform in `$D412` (`$80`, GATE off is enough);
- read `$D41B` whenever a random byte is needed.

With GATE off the envelope of voice 3 stays at 0, so nothing is heard and 3OFF is not needed.

The noise register shifts each time bit 19 of the accumulator rises: with a frequency of `$FFFF`, about every 16 cycles. Two reads closer than that return the same value, and reads at a regular interval can show patterns. For bytes read in a tight loop, add some other source (a timer, a raster line), or space the reads out.

As said in [The noise register](#noise-register), selecting the noise together with another waveform empties the register. A program that only ever writes `$80` to `$D412` does not meet this problem.

## Paddles {#paddles}

Each control port has two potentiometer lines, POTX and POTY. Paddles (two per port: paddle 1 on POTX, paddle 2 on POTY) and some other devices use them. The SID measures the resistance on these lines and gives a value from 0 to 255 in `$D419` (POTX) and `$D41A` (POTY). A line with nothing on it reads `$FF`.

The SID has only one pair of inputs; an analogue switch chooses which port it measures. Bits 6 and 7 of CIA 1 port A (`$DC00`, [CIAPRA](c64-memory#ciapra)) drive it:

| `$DC00` bits 7-6 | Port measured |
|---|---|
| `01` | port 1 |
| `10` | port 2 |

Both bits must be outputs in the data direction register `$DC02` ([CIDDRA](c64-memory#ciddra)), which is the case after the KERNAL's initialisation. With both bits at 1 the two ports are connected at once and the lower resistance wins; with both at 0 nothing is measured.

The SID measures the lines in a cycle of **512 clock cycles**: the value read stays the same for a whole period, then changes. After switching to another port, wait at least two periods (about 1,000 cycles) before reading, to be sure the value comes from the new port.

The KERNAL writes `$DC00` while scanning the keyboard in its interrupt, which changes the selection; between two scans it leaves `$7F` there, which selects port 1. A program reading paddles therefore disables interrupts (`SEI`) or reads them from its own interrupt routine, selects the port, waits, then reads.

The fire buttons of the paddles are not on the SID: they use the joystick lines of the port, read through CIA 1 like a joystick. Paddle 1's button is the "left" line (bit 2), paddle 2's the "right" line (bit 3), in `$DC01` for port 1 and `$DC00` for port 2.

Turning a paddle clockwise lowers its resistance: the value read goes down.

## 1351 mouse {#mouse}

The Commodore 1351 mouse, in its normal (proportional) mode, also uses POTX and POTY, but does not give a position: it gives two counters that move with the mouse.

- Bits 1-6 of POTX and POTY hold a 6-bit counter for the horizontal and the vertical motion. Bit 0 is not reliable and bit 7 is not used.
- A program reads both registers regularly, for example once per frame, and subtracts the previous value to get the motion since the last read, taking the wrap around of the 6-bit counter into account (a difference of more than half the range is a move the other way).
- Moving the mouse up increases the vertical counter.
- The left button is the fire line of the port (bit 4), the right button the "up" line (bit 0), read through CIA 1 like a joystick.

As for paddles, the port must be selected through `$DC00` bits 6-7, and the counters are updated once per 512-cycle period, so reading them more often than that gives nothing new.
