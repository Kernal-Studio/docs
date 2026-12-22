# Filter {#filter}

The SID has one programmable filter, shared by the three voices. Each voice can go through it or straight to the output. The filter is a two-pole state-variable filter with three outputs, low-pass, band-pass and high-pass, which can be used alone or together. It is what gives many C64 tunes their character, and it is also the part of the chip that differs most between the 6581 and the 8580.

| Register | Bits | Content |
|---|---|---|
| `$D415` | 0-2 | Cutoff, bits 0-2 |
| `$D416` | 0-7 | Cutoff, bits 3-10 |
| `$D417` | 0 | Voice 1 through the filter |
| | 1 | Voice 2 through the filter |
| | 2 | Voice 3 through the filter |
| | 3 | External input through the filter |
| | 4-7 | Resonance (0-15) |
| `$D418` | 4 | Low-pass output on |
| | 5 | Band-pass output on |
| | 6 | High-pass output on |
| | 7 | 3OFF: voice 3 cut from the direct output |

`$D417` and `$D418` hold several settings each, and like every SID register they cannot be read back: keep a copy in RAM and write the whole byte (see [Reading the registers](#reading-registers)).

## Cutoff frequency {#cutoff}

The cutoff is an 11-bit value (0 to 2047). Its low 3 bits are in `$D415`, its upper 8 bits in `$D416`. To write a value, store its low 3 bits in `$D415` and the value divided by 8 in `$D416`. Many programs only write `$D416`, which gives 256 steps, enough for sweeps; `$D415` refines it.

The frequency obtained depends on the model:

- **8580**: almost linear, roughly 30 Hz + 9 Hz per step, up to about 18 kHz at 2047. Two 8580s sound much the same.
- **6581**: an S-shaped curve. The lowest values all give a cutoff of a few hundred hertz, the middle values rise steeply, and the top reaches the upper limit of hearing. The curve varies a lot from one chip to another: the same value can sound muffled on one 6581 and open on another.

A cutoff swept over time by the program, every frame, is the classic filter sweep. [ENV3](#env3) can drive it to make the filter follow the envelope of voice 3.

## Resonance {#resonance}

Bits 4-7 of `$D417` set the resonance, 0 to 15. Resonance boosts the frequencies near the cutoff: at 0 the filter is smooth, at 15 it gives a marked peak, making sweeps "whistle".

## Routing {#filter-routing}

Bits 0-3 of `$D417` choose what goes through the filter: voice 1, 2, 3 and the external input (an audio input of the chip, brought to pin 5 of the audio/video connector of the C64). Every source whose bit is 0 goes straight to the output.

A voice routed to the filter is heard only through the filter outputs selected in `$D418`. With a voice routed to the filter and no output selected (bits 4-6 of `$D418` all 0), that voice is silent.

The filter takes the sum of its sources: two voices through the filter are filtered together with the same settings.

## Filter modes and 3OFF {#filter-modes}

Bits 4-6 of `$D418` select which outputs of the filter are mixed:

| Bits 6-4 | Mode | Effect |
|---|---|---|
| `001` | low-pass | keeps what is below the cutoff (12 dB per octave): bass, muffled sounds |
| `010` | band-pass | keeps a band around the cutoff (6 dB per octave on each side): thin, nasal sounds |
| `100` | high-pass | keeps what is above the cutoff (12 dB per octave): thin, bright sounds |
| `101` | notch | low-pass + high-pass: removes a band around the cutoff |
| `011`, `110`, `111` | combinations | other shapes, less often used |

The low-pass and high-pass outputs come out **inverted** with respect to the voices that go straight to the output; the band-pass output does not. When the same signal is heard both filtered and unfiltered (two voices playing the same thing, one of them through the filter), the two can partly cancel instead of adding up.

**3OFF** (bit 7 of `$D418`) removes voice 3 from the direct output. It only acts when voice 3 is not routed to the filter. Voice 3 keeps running: its oscillator and envelope can still be read through [OSC3](#osc3) and [ENV3](#env3), or used as a source of [synchronisation](#sync) and [ring modulation](#ring-modulation). This is the usual setting when voice 3 serves as a modulator or a random number generator.

## 6581 and 8580 filters {#filter-models}

| | 6581 | 8580 |
|---|---|---|
| Cutoff curve | S-shaped, a few hundred hertz at the bottom, different on every chip | almost linear, about 30 Hz to 18 kHz |
| Distortion | the filter saturates at high levels: loud filtered voices sound rough, "dirty" | stays clean |
| Overall | warmer, less predictable | cleaner, more consistent |

Tunes written for the 6581 often use its distortion and its curve on purpose; played on an 8580, their filtered parts can sound thin or too bright. Tunes written for the 8580 can sound muffled on a 6581. A program that must sound right on both may choose the filter values according to the model, which it can detect: the usual tests read OSC3 just after selecting a combined waveform, whose values differ between the two chips.
