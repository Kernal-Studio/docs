# Waveforms {#waveforms}

Bits 4 to 7 of the control register select the waveform of the voice. Each waveform is a 12-bit value computed from the accumulator of the oscillator (or, for the noise, from a shift register driven by it). OSC3 (`$D41B`) shows the upper 8 bits of the waveform of voice 3, which is the easiest way to see these shapes (see [OSC3](#osc3)).

## The four basic waveforms {#basic-waveforms}

| Waveform | Bit | Shape | Sound |
|---|---|---|---|
| Triangle | 4 | rises during the first half of the period, falls during the second | soft, close to a flute |
| Sawtooth | 5 | rises during the whole period, then drops to 0 | bright, brassy |
| Pulse | 6 | high or low, as set by the [pulse width](#pulse-width) | hollow (square) to thin and nasal |
| Noise | 7 | pseudo-random values | hiss, drums, explosions, wind |

The triangle and the sawtooth have the same frequency for the same value: the triangle climbs twice as fast and comes back down within the same period.

The **noise** comes from a 23-bit shift register (a linear feedback shift register). It shifts each time bit 19 of the accumulator goes from 0 to 1, that is 16 times per period of the oscillator, and eight of its bits make the output. The frequency value therefore sets the "colour" of the noise: low values give a rumble, high values a hiss. The sequence repeats only after millions of steps.

## Combined waveforms {#combined-waveforms}

Several waveform bits can be set at once. The result is **not** the logical AND of the waveforms, despite what is often written: the outputs of the waveform generators are connected together inside the chip and pull each other down in a way that depends on the analogue properties of the chip. The result is generally quieter than either waveform, with a distinct timbre.

| Value (GATE on) | Combination |
|---|---|
| `$31` | triangle + sawtooth |
| `$51` | pulse + triangle |
| `$61` | pulse + sawtooth |
| `$71` | pulse + triangle + sawtooth |

Things to know before using them:

- The **6581** and the **8580** give different results. On the 6581 most combinations are weak, some nearly silent; on the 8580 they are louder and fuller. Each 6581 also differs a little from the next.
- The combinations with the pulse only sound while the pulse is high, so they also depend on the pulse width.
- On the 6581, a combination with the sawtooth can hold the oscillator back: while the top bit of the combined output is 0, the top bit of the accumulator is kept at 0, so the waveform never reaches the upper half of its cycle.
- Combining the **noise** with another waveform empties the noise register (see [The noise register](#noise-register)). Avoid it, or revive the noise afterwards with the TEST bit.

## The TEST bit {#test-bit}

While bit 3 of the control register (TEST) is 1:

- the accumulator is held at 0, whatever the frequency value;
- the pulse output is high;
- the noise register stops shifting.

When TEST goes back to 0, the oscillator starts again from 0. Uses:

- **restarting the waveform** at a known phase, for example at the start of each note, so that a note always begins the same way;
- **aligning voices**: setting and clearing TEST on several voices with the same instructions starts them in phase;
- **reviving the noise** after it was emptied by a combined waveform (below);
- some sample players and hard restart routines (see [Hard restart](#hard-restart)).

TEST does not affect the envelope: a voice with TEST set and GATE on still has its envelope running.

## The noise register {#noise-register}

The 23-bit noise register only gives noise while it holds a mix of 0s and 1s. Two things change its content in ways a program may notice:

- **Combined waveforms empty it.** When the noise is selected with another waveform, each bit of the register that feeds the output is cleared whenever the combined output has a 0 there. After a short while the register holds only 0s and stays so: the noise output is silent even when the noise is selected alone again.
- **Holding TEST fills it.** While TEST is held, the register slowly fills with 1s from its lowest bit. On the 6581 the first bits change after about 35,000 cycles (about 36 ms) and the register is full after roughly 60,000 cycles; on the 8580 it takes several seconds. Releasing TEST then shifts the register once and the noise starts again.

So, to recover the noise after a combination, hold TEST for three or four frames (60,000 cycles or more) on the 6581; on the 8580 it takes several seconds, and it is better never to combine the noise with another waveform. These delays are approximate and may vary between chips.

## Synchronisation {#sync}

When SYNC (bit 1 of the control register) is set, the accumulator of the voice is reset to 0 each time the accumulator of its **source** voice has its top bit go from 0 to 1, that is once per period of the source. The sources are fixed:

| Voice | Synced by |
|---|---|
| 1 | voice 3 |
| 2 | voice 1 |
| 3 | voice 2 |

The synced voice is then heard at the frequency of the source, but with a timbre set by its own frequency: the higher it is above the source, the more harmonics it has. Sweeping the frequency of the synced voice while the source stays on a note gives the classic "sync lead" sound.

The source only lends its oscillator: its waveform, its envelope and its GATE do not matter, and it can stay silent (envelope at 0) while it drives the other voice.

## Ring modulation {#ring-modulation}

When RING (bit 2 of the control register) is set and the voice plays the **triangle**, its triangle is turned upside down during half of each period of the source voice (same sources as for [synchronisation](#sync): voice 1 by voice 3, 2 by 1, 3 by 2). The result contains the sum and the difference of the two frequencies instead of the frequencies themselves: metallic, bell-like sounds, gongs and clangs.

- Ring modulation only acts on the triangle. With another waveform alone, the RING bit has no effect.
- As for sync, the source voice only lends its oscillator and can stay silent.
- Frequencies in simple ratios (1:2, 2:3) give more musical results; unrelated ones give inharmonic, bell-like sounds.

Value `$15` selects triangle with RING and GATE on; `$13` triangle with SYNC; `$17` both.
