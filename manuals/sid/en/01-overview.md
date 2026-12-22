# The SID {#overview}

The SID (Sound Interface Device) is the sound chip of the Commodore 64. It has three **voices**, each made of an oscillator that produces a waveform and an envelope generator that shapes its volume over time. The voices are mixed, optionally through a programmable **filter**, and the result goes through a master volume to the audio output. The chip also reads two potentiometers (paddles, mouse) and lets the processor read the waveform and the envelope of voice 3.

The SID is clocked by the system clock: 985,248 Hz on a PAL machine, 1,022,727 Hz on an NTSC machine. Every frequency and every time in this manual depends on that clock, so the same register values give a slightly lower pitch on PAL than on NTSC.

Its registers are in the I/O area at `$D400`, visible only when the I/O is banked in (the default; see [Banking](c64-memory#banking)).

## Register map {#register-map}

The SID has 29 registers, from `$D400` to `$D41C`. The three voices have the same seven registers, 7 bytes apart: voice 1 at `$D400`, voice 2 at `$D407`, voice 3 at `$D40E`.

| Address | Voice 1 | Voice 2 | Voice 3 | Content |
|---|---|---|---|---|
| +0 | `$D400` | `$D407` | `$D40E` | Frequency, low byte |
| +1 | `$D401` | `$D408` | `$D40F` | Frequency, high byte |
| +2 | `$D402` | `$D409` | `$D410` | Pulse width, low byte |
| +3 | `$D403` | `$D40A` | `$D411` | Pulse width, high nybble (bits 0-3) |
| +4 | `$D404` | `$D40B` | `$D412` | Control: waveform, GATE, SYNC, RING, TEST |
| +5 | `$D405` | `$D40C` | `$D413` | Attack (bits 4-7), decay (bits 0-3) |
| +6 | `$D406` | `$D40D` | `$D414` | Sustain (bits 4-7), release (bits 0-3) |

The other registers are shared by the whole chip:

| Address | Name | Access | Content |
|---|---|---|---|
| `$D415` | FC LO | write | Filter cutoff, bits 0-2 |
| `$D416` | FC HI | write | Filter cutoff, bits 3-10 |
| `$D417` | RES/FILT | write | Resonance (bits 4-7); voices sent to the filter (bits 0-2), external input (bit 3) |
| `$D418` | MODE/VOL | write | Volume (bits 0-3); low-pass (bit 4), band-pass (bit 5), high-pass (bit 6); 3OFF (bit 7) |
| `$D419` | POTX | read | Potentiometer X |
| `$D41A` | POTY | read | Potentiometer Y |
| `$D41B` | OSC3 | read | Waveform of voice 3, upper 8 bits |
| `$D41C` | ENV3 | read | Envelope of voice 3 |

Each register has a page with its bits in the memory map, for example [`$D404` VCREG1](c64-memory#vcreg1), [`$D418` SIGVOL](c64-memory#sigvol) or [`$D41B` RANDOM](c64-memory#random).

## Mirrors and unused addresses {#mirrors}

The SID decodes only the low 5 bits of the address. The 32 bytes `$D400-$D41F` therefore repeat every 32 bytes up to `$D7FF`: writing `$D420` is the same as writing `$D400`, and `$D51B` reads OSC3. Programs use `$D400-$D41C`; the mirrors only matter when a loop or a pointer overflows into them by mistake.

The addresses `$D41D-$D41F` (and their mirrors) hold no register.

The address range `$D400-$D7FF` is wired to the single SID of the machine. Extensions that add a second SID usually place it in this range (at `$D420`, `$D500`…) or in the I/O areas at `$DE00` and `$DF00`; this requires a modified machine or cartridge.

## Reading the registers {#reading-registers}

Only the last four registers can be read: POTX, POTY, OSC3 and ENV3. The first 25 registers are **write-only**: reading them does not return what was written. On a real chip the read returns whatever value was last written to the SID, which fades after a while; a program must not depend on it.

Consequences for a program:

- Keep a copy in RAM of any register whose value must be changed bit by bit (control registers, `$D417`, `$D418`), and write the whole byte from that copy.
- Instructions that read and write their operand (`INC`, `DEC`, `ASL`, `ROL`, `LSR`, `ROR`) give unpredictable results on a SID register. `INC $D401` does not raise the pitch by one step.

## 6581 and 8580 {#models}

Two models of the SID were used in the C64:

- the **6581**, in the first machines (from 1982);
- the **8580**, in the later machines (the C64C, from about 1987).

Both have the same registers and the same digital part (oscillators, envelopes), but they sound different:

| | 6581 | 8580 |
|---|---|---|
| Combined waveforms | weak, many combinations nearly silent | louder and fuller |
| Filter cutoff | S-shaped curve, different on every chip | almost linear, similar between chips |
| Filter at high levels | distorts | stays clean |
| Volume register clicks (samples) | clearly audible | nearly silent |
| OSC3 | current value | one cycle late |

Music written on one model often sounds wrong on the other, mainly because of the filter. When a piece is meant for one model, say so; when it must work on both, avoid relying on the exact filter cutoff and on combined waveforms.
