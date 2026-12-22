# Envelopes {#envelopes}

Each voice has an envelope generator: an 8-bit level, from 0 (silent) to 255 (full), by which the waveform is multiplied. The level follows four phases, attack, decay, sustain and release (ADSR), set by two registers per voice:

| Register | Bits 4-7 | Bits 0-3 |
|---|---|---|
| `$D405` / `$D40C` / `$D413` | Attack rate | Decay rate |
| `$D406` / `$D40D` / `$D414` | Sustain level | Release rate |

ENV3 (`$D41C`) shows the current level of voice 3 (see [ENV3](#env3)).

## GATE and the four phases {#adsr-phases}

The GATE bit (bit 0 of the control register) drives the envelope:

- **GATE 0 → 1**: the **attack** starts. The level rises linearly from its current value to 255, at the attack rate.
- On reaching 255, the **decay** starts: the level falls at the decay rate down to the sustain level.
- The level then stays at the **sustain** level as long as GATE stays at 1.
- **GATE 1 → 0**: the **release** starts, at any moment. The level falls at the release rate down to 0, from wherever it was: a note released during its attack goes straight to the release.

Notes on the behaviour:

- The attack starts from the current level, not from 0. A note started while the previous one is still releasing begins louder.
- To start a new note on a voice, GATE must go back to 0 first: writing 1 again over a 1 does nothing. A player that keeps GATE on between two notes only changes the pitch (a legato).
- Once the level reaches 0 during a decay or a release, it stays at 0 until the next attack.
- The envelope does not depend on the waveform or on TEST: a voice with no waveform still has an envelope, which ENV3 shows for voice 3.

## Rates {#envelope-rates}

Each rate is a 4-bit value. The nominal times (for a 1 MHz clock) are:

| Value | Attack (0 to 255) | Decay and release (255 to 0) | Cycles per step |
|---|---|---|---|
| 0 | 2 ms | 6 ms | 9 |
| 1 | 8 ms | 24 ms | 32 |
| 2 | 16 ms | 48 ms | 63 |
| 3 | 24 ms | 72 ms | 95 |
| 4 | 38 ms | 114 ms | 149 |
| 5 | 56 ms | 168 ms | 220 |
| 6 | 68 ms | 204 ms | 267 |
| 7 | 80 ms | 240 ms | 313 |
| 8 | 100 ms | 300 ms | 392 |
| 9 | 250 ms | 750 ms | 977 |
| 10 | 500 ms | 1.5 s | 1,954 |
| 11 | 800 ms | 2.4 s | 3,126 |
| 12 | 1 s | 3 s | 3,907 |
| 13 | 3 s | 9 s | 11,720 |
| 14 | 5 s | 15 s | 19,532 |
| 15 | 8 s | 24 s | 31,251 |

The PAL clock being slightly slower than 1 MHz, the real times are about 1.5 % longer on PAL, 2 % shorter on NTSC.

The decay and the release take three times as long as the attack because they are not linear (see [Exponential decay](#exponential-decay)). The decay time is for a fall from 255 to 0; a decay that stops at a sustain level is shorter.

## Sustain level {#sustain}

The sustain value (bits 4-7 of `$D406`) is a level, not a rate: the decay stops when the envelope reaches the value times 17, that is the nybble repeated in both halves of the byte.

| Sustain | Level |
|---|---|
| 0 | `$00`: the note dies after the decay |
| 1 | `$11` |
| 8 | `$88`: about half |
| 15 | `$FF`: no decay at all |

With sustain 15 the decay is skipped and the note holds at full level; with sustain 0 the note fades out by itself after its attack and decay, even if GATE stays on, which suits percussive sounds.

## Exponential decay {#exponential-decay}

The attack is linear. The decay and the release imitate an exponential fall: the lower the level, the slower it falls. The chip does this by slowing the steps down when the level crosses some values:

| Level | Cycles per step |
|---|---|
| `$FF` to `$5D` | rate period × 1 |
| `$5D` to `$36` | rate period × 2 |
| `$36` to `$1A` | rate period × 4 |
| `$1A` to `$0E` | rate period × 8 |
| `$0E` to `$06` | rate period × 16 |
| `$06` to `$00` | rate period × 30 |

The divider changes when the level reaches one of these values, on the way down but also on the way up: an attack interrupted above `$5D` keeps the divider it had, so its release can start slower than expected.

## The ADSR bug {#adsr-bug}

Each envelope has a 15-bit rate counter that counts cycles and is compared with the period of the current rate (the "cycles per step" of the [rates table](#envelope-rates)). When it **equals** the period, the envelope takes a step and the counter restarts from 0.

The comparison is an equality, and the counter is not reset when the rate changes. If the program selects a faster rate (a shorter period) while the counter is already past that period, the counter does not match: it goes on counting up to `$7FFF`, wraps around to 0 and only then matches. During that time, up to 32,768 cycles (about 33 ms, two frames), the envelope does not move.

This is the well-known **ADSR bug**: a note sometimes starts late, or not at all when it is short, depending on where the counter was. It happens typically when a note starts (GATE on, a fast attack) right after a slow decay or release, or when the AD/SR registers are changed to faster values while a note plays.

The rate selected changes:

- when GATE goes to 1 (attack rate);
- when the attack ends (decay rate);
- when GATE goes to 0 (release rate);
- when AD or SR is written, for the rate of the current phase.

## Hard restart {#hard-restart}

Music players avoid the ADSR bug with a **hard restart**: shortly before each new note, two or three frames ahead, they put the envelope in a known state so that the counter is low when the next attack starts.

A common way:

- two frames before the note: write `$00` to AD and to SR, and clear GATE. The envelope now releases at the fastest rate (9 cycles a step) and falls to 0; if the counter was past 9, it wraps around once, which takes at most 33 ms, less than two frames;
- at the note: write the frequency and the new AD, then the control register with GATE on, then the new SR.

Players differ in the values they write during the restart and in how many frames ahead they do it; the principle stays the same: a fast rate, long enough before the note. The cost is that each note is cut a little short, which is barely audible at a usual tempo. The [music player](#recipe-player) of the recipes uses this method.
