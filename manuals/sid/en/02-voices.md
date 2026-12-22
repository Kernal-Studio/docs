# Voices {#voices}

Each of the three voices has:

- an **oscillator**: a 24-bit accumulator that sets the pitch, and four waveform generators fed by it (see [Waveforms](#waveforms));
- an **envelope generator** that sets the volume of the voice over time (see [Envelopes](#envelopes)).

The waveform, multiplied by the envelope, is the output of the voice. It goes either directly to the mixer or through the [filter](#filter).

## Oscillator and frequency {#frequency}

The oscillator is a 24-bit accumulator. On every clock cycle the 16-bit frequency value (`$D400-$D401` for voice 1) is added to it; it wraps around from `$FFFFFF` to 0. One wrap is one period of the waveform. The output frequency is therefore:

```text
Hz = value × clock / 16777216
value = Hz × 16777216 / clock
```

with the clock of the machine:

| Machine | Clock | Hz per step of the value | Value for 1 Hz |
|---|---|---|---|
| PAL | 985,248 Hz | 0.0587 | 17.03 |
| NTSC | 1,022,727 Hz | 0.0610 | 16.40 |

The highest value, `$FFFF`, gives about 3,848 Hz on PAL. Value 0 stops the oscillator where it is: the waveform holds its current level.

The low byte is written first, then the high byte, but the chip uses each byte as soon as it is written: between the two writes the voice briefly plays an intermediate pitch. This is inaudible in practice.

## Note values {#note-table}

For equal temperament with A4 = 440 Hz, the values of octave 4 are:

| Note | Hz | PAL | NTSC |
|---|---|---|---|
| C4 | 261.63 | `$1167` | `$10C4` |
| C♯4 | 277.18 | `$1270` | `$11C3` |
| D4 | 293.66 | `$1389` | `$12D1` |
| D♯4 | 311.13 | `$14B2` | `$13F0` |
| E4 | 329.63 | `$15ED` | `$151F` |
| F4 | 349.23 | `$173B` | `$1661` |
| F♯4 | 369.99 | `$189C` | `$17B6` |
| G4 | 392.00 | `$1A13` | `$191E` |
| G♯4 | 415.30 | `$1BA0` | `$1A9D` |
| A4 | 440.00 | `$1D45` | `$1C32` |
| A♯4 | 466.16 | `$1F02` | `$1DDF` |
| B4 | 493.88 | `$20DA` | `$1FA6` |

One octave up doubles the value, one octave down halves it. A complete table for a music player usually covers octaves 0 to 7, as far as the highest value allows (on PAL, B7 at 3,951 Hz is already out of reach); the lowest octaves lose precision because the values become small (C0 is about 278 on PAL, so a semitone is only about 16 steps).

A table is easy to generate with the formula above, in a spreadsheet or with the scripting of the assembler. In KickAss:

```text
.const CLOCK = 985248
.function note(n) {          // n = semitones from A4
    .return round(440 * pow(2, n / 12) * 16777216 / CLOCK)
}
freqlo: .fill 95, <note(i - 57)    // C0 to A#7
freqhi: .fill 95, >note(i - 57)
```

## Pulse width {#pulse-width}

The pulse waveform is a square wave whose duty cycle is set by a 12-bit value: `$D402` holds bits 0-7, bits 0-3 of `$D403` hold bits 8-11 (the upper nybble is ignored). Registers for voices 2 and 3 are at `$D409-$D40A` and `$D410-$D411`.

The pulse output is high while the upper 12 bits of the accumulator are greater than or equal to the pulse width. So:

| Pulse width | Result |
|---|---|
| `$000` | always high: a constant level, no sound |
| `$400` | high 75 % of the period |
| `$800` | high 50 %: a square wave |
| `$C00` | high 25 % |
| `$FFF` | a very thin pulse |

Widths `$400` and `$C00` sound the same, as do any two widths symmetric around `$800`. Changing the width slowly while a note plays (pulse width modulation) gives the characteristic moving sound of many C64 tunes; a music player usually adds or subtracts a small value every frame.

The pulse width only matters when the pulse waveform is selected.

## Control register {#control-register}

The control register (`$D404`, `$D40B`, `$D412`) selects the waveform and drives the voice:

| Bit | Name | Effect when 1 |
|---|---|---|
| 0 | GATE | Starts the attack; going back to 0 starts the release (see [Envelopes](#envelopes)) |
| 1 | SYNC | Synchronises the oscillator with the previous voice (see [Synchronisation](#sync)) |
| 2 | RING | Ring-modulates the triangle with the previous voice (see [Ring modulation](#ring-modulation)) |
| 3 | TEST | Holds the oscillator at 0 (see [The TEST bit](#test-bit)) |
| 4 | Triangle | Selects the triangle waveform |
| 5 | Sawtooth | Selects the sawtooth waveform |
| 6 | Pulse | Selects the pulse waveform |
| 7 | Noise | Selects the noise waveform |

Usual values, with GATE on:

| Value | Waveform |
|---|---|
| `$11` | triangle |
| `$21` | sawtooth |
| `$41` | pulse |
| `$81` | noise |

Subtract 1 (clear GATE) to release the note while keeping the waveform: for example `$11` then `$10`. With no waveform bit set, the voice outputs a constant level and makes no sound.
