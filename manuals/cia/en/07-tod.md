# Time of day clock {#tod}

Each CIA holds a clock counting tenths of seconds, seconds, minutes and hours, with an alarm. It runs from the mains frequency that the power supply brings to the TOD pin of both chips, not from the system clock: it keeps time independently of the processor speed and of the PAL or NTSC video standard. The KERNAL does not use these clocks (its `TI` clock is counted by the 60 Hz interrupt): they are free for programs. The only system use is in BASIC: `RND(0)` builds its number from timer A and from the tenths and seconds of the CIA 1 clock.

Since the KERNAL never writes the clock registers, the time survives a warm start (RUN/STOP + RESTORE, `SYS 64738`); only `TODIN` is cleared then (see [50 or 60 Hz](#tod-frequency)).

## Clock registers {#tod-registers}

The four registers hold **BCD** values: each group of 4 bits is a decimal digit, so 59 seconds read `$59`.

| Offset | CIA 1 | CIA 2 | Content | Bits used |
|---|---|---|---|---|
| `$8` | [`$DC08`](c64-memory#todten) | [`$DD08`](c64-memory#to2ten) | Tenths of seconds, 0-9 | 0-3 |
| `$9` | [`$DC09`](c64-memory#todsec) | [`$DD09`](c64-memory#to2sec) | Seconds, 00-59 | 0-6 |
| `$A` | [`$DC0A`](c64-memory#todmin) | [`$DD0A`](c64-memory#to2min) | Minutes, 00-59 | 0-6 |
| `$B` | [`$DC0B`](c64-memory#todhrs) | [`$DD0B`](c64-memory#to2hrs) | Hours, 1-12, and AM/PM | 0-4, 7 |

The hours count from 1 to 12, as on a 12-hour clock; bit 7 of the hours register is the PM flag (0 = AM, 1 = PM). It changes when the clock passes from 11:59:59.9 to 12:00:00.0.

The BCD values suit the `SED` mode of the processor and the display of digits: each nibble plus `$30` is a PETSCII digit.

## Reading and setting the clock {#tod-latch}

The four registers change while they are being read one by one. To give a coherent time, the chip latches them:

- **Reading the hours** freezes the four values seen by the processor; the clock keeps running inside.
- **Reading the tenths** releases the latch.

So always read in the order hours, minutes, seconds, tenths, and always end with the tenths, even when only the hours are needed: otherwise the registers stay frozen. Reading the tenths alone, without the hours first, is free of latching.

Writing works the same way:

- **Writing the hours** stops the clock;
- **Writing the tenths** starts it again.

So write in the order hours, minutes, seconds, tenths: the clock starts from the exact time written, at the moment of the last write.

Writing 12 into the hours flips the AM/PM flag written with it, a quirk of the 6526: writing `$12` gives 12 PM, writing `$92` gives 12 AM. Avoid hour 12 when a program only measures durations, and start from 1 AM (`$01`).

## Alarm {#tod-alarm}

Each clock has an alarm with the same four registers, at the same addresses. Bit 7 (`ALARM`) of control register B chooses what the writes set:

| `ALARM` (CRB bit 7) | Writes to `$8-$B` set |
|---|---|
| 0 | The time |
| 1 | The alarm |

Reads always return the time: the alarm cannot be read back. When the time becomes equal to the alarm, bit 2 of the interrupt register is set, and the interrupt fires if enabled (`$84` written into the ICR).

```asm
lda $dc0f
ora #%10000000   // writes set the alarm
sta $dc0f
lda #$01         // 1:00:30.0 AM
sta $dc0b
lda #$00
sta $dc0a
lda #$30
sta $dc09
lda #$00
sta $dc08
lda $dc0f
and #%01111111   // writes set the time again
sta $dc0f
```

## 50 or 60 Hz {#tod-frequency}

The chip divides the frequency of its TOD pin by 5 or 6 to get tenths of seconds. Bit 7 (`TODIN`) of control register A tells it which mains frequency it receives:

| `TODIN` (CRA bit 7) | Frequency | Machines |
|---|---|---|
| 0 | 60 Hz | North America, Japan |
| 1 | 50 Hz | Europe and most PAL countries |

A wrong setting makes the clock run at 5/6 or 6/5 of the right speed. The KERNAL clears the bit in both CIAs at every reset, even on PAL machines: left as it is, the chip divides 50 Hz by 6 and the clock of a 50 Hz machine runs slow, at 5/6 of the right speed: each of its seconds lasts 1.2 s. Set the bit to match the machine before relying on the clock, and keep it in all later writes to CRA (read-modify-write). On a machine where the mains frequency is not known, a program can compare the clock with a timer: one tenth of second is about 98,525 cycles on PAL, 102,273 on NTSC.
