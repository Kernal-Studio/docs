# Timers {#timers}

Each CIA has two 16-bit down counters, timer A and timer B. They count system clock cycles (985,248 per second on PAL, 1,022,727 on NTSC), or pulses on the CNT pin; timer B can also count the underflows of timer A. At each underflow a timer sets its flag in the interrupt register, can raise an interrupt, and reloads itself.

## Counter and latch {#timer-latch}

Each timer is made of two parts:

- the **counter**, which counts down;
- the **latch**, a 16-bit register holding the start value.

The two registers of a timer (offsets `$4-$5` for timer A, `$6-$7` for timer B) give access to both, depending on the direction:

| Access | Effect |
|---|---|
| Read the low or high byte | Returns the current value of the counter |
| Write the low byte | Stores it into the latch only |
| Write the high byte | Stores it into the latch; if the timer is stopped, also copies the whole latch into the counter |

The counter is also loaded from the latch at each underflow and on a forced load (bit 4 of the control register). Write the low byte first, then the high byte.

A timer whose latch holds *n* underflows every *n* + 1 counts: it goes from *n* down to 0, and the count after 0 reloads *n*. A latch of `$4025` (16421) therefore gives an underflow every 16,422 cycles. A latch of 0 is allowed.

## Control registers {#control-registers}

Control register A (CRA, offset `$E`) drives timer A, control register B (CRB, offset `$F`) timer B. Their low five bits have the same meaning:

| Bit | Name | 0 | 1 |
|---|---|---|---|
| 0 | `START` | Timer stopped | Timer running |
| 1 | `PBON` | PB6 (A) or PB7 (B) is a normal port line | Timer output on PB6 or PB7 |
| 2 | `OUTMODE` | Output: one-cycle pulse | Output: toggles at each underflow |
| 3 | `RUNMODE` | Continuous | One-shot |
| 4 | `LOAD` | | Copies the latch into the counter now |

The high bits differ:

| Bit | CRA | CRB |
|---|---|---|
| 5 | `INMODE`: 0 = count clock cycles, 1 = count CNT pulses | Bits 5-6, `INMODE`: `%00` clock cycles, `%01` CNT pulses, `%10` underflows of timer A, `%11` underflows of timer A while CNT is high |
| 6 | `SPMODE`: shift register direction (see [shift register](#shift-register)) | (part of `INMODE`) |
| 7 | `TODIN`: clock input, 0 = 60 Hz, 1 = 50 Hz (see [time of day clock](#tod)) | `ALARM`: clock writes set 0 = the time, 1 = the alarm |

`LOAD` is a strobe: it acts at the moment of the write and always reads 0. Every write to a control register sets all its bits: write back the bits that belong to other functions (bit 7 of CRA especially) with a read-modify-write.

## Run modes {#timer-modes}

**Continuous** (`RUNMODE` = 0): at each underflow the counter reloads from the latch and keeps counting. The timer gives a regular tick until `START` is cleared. Writing a new latch value while it runs takes effect at the next underflow, without disturbing the current period.

**One-shot** (`RUNMODE` = 1): at the underflow the counter reloads from the latch and the timer stops: the chip clears `START` itself. Setting `START` again starts another count. One-shot mode measures one delay, or makes one pulse.

**Forced load**: writing a control register with `LOAD` set copies the latch into the counter at once, running or not. A typical start therefore writes `%00010001` (load and start, continuous) or `%00011001` (load and start, one-shot).

Stopping a timer (`START` = 0) freezes the counter: it can be read at leisure and goes on from the same value when restarted.

Counting does not begin on the very cycle of the write that starts the timer: the counter starts moving a couple of cycles later. Code that measures cycles should be calibrated by timing an empty measurement.

## Timer B counting timer A {#timer-cascade}

With `INMODE` = `%10` in CRB, timer B counts down once per underflow of timer A instead of once per cycle. The two timers then form a 32-bit counter: timer A sets the base period, timer B counts the periods. With both latches at `$FFFF`, the pair overflows after about 72 minutes on a PAL machine.

```asm
lda #$ff
sta $dc04        // timer A latch = $FFFF
sta $dc05
sta $dc06        // timer B latch = $FFFF
sta $dc07
lda #%01010001   // timer B: load, start, count timer A underflows
sta $dc0f
lda $dc0e
and #%10000000   // keep the clock frequency bit
ora #%00010001   // timer A: load, start, continuous
sta $dc0e
```

Elapsed cycles are then (`$FFFF` - timer B) × 65,536 + (`$FFFF` - timer A), give or take the reload cycles. With `INMODE` = `%11`, timer B only counts timer A underflows that occur while CNT is high.

## Output on PB6 and PB7 {#timer-output}

With `PBON` set, the timer drives a line of port B (PB6 for timer A, PB7 for timer B), which becomes an output whatever the direction register says:

- `OUTMODE` = 0, **pulse**: the line goes high for one cycle at each underflow;
- `OUTMODE` = 1, **toggle**: the line changes state at each underflow, giving a square wave of half the underflow rate. The line is set high when the timer starts.

On CIA 1, these lines are rows 6 and 7 of the keyboard: enabling them disturbs the keyboard scan. On CIA 2 they reach the user port.

## Reading a running timer {#timer-reading}

The two bytes of a running counter are read one after the other, and the counter is not latched: the low byte can wrap around between the two reads. A common safe read takes the high byte, then the low byte, then the high byte again, and starts over if the two high bytes differ:

```asm
retry:  ldx $dc05        // high byte
        lda $dc04        // low byte
        cpx $dc05        // high byte unchanged?
        bne retry
```

The result (high byte in X, low byte in A) is the value of the counter at the moment the low byte was read.

## KERNAL use of the timers {#kernal-timers}

Programs that keep the KERNAL share the timers with it. Its uses:

| Timer | Use | Details |
|---|---|---|
| CIA 1 timer A | The 60 Hz interrupt | Continuous, latch `$4025` (16,421) on PAL, `$4295` (17,045) on NTSC: one underflow every 16,422 or 17,046 cycles, about 59.99 Hz on both. The machine type comes from [`PALNTS`](c64-memory#palnts), measured at reset. |
| CIA 1 timer B | Serial bus time-outs | One-shot, high byte `$04` (about 1 ms), started and polled by the routines that send and receive bytes on the serial bus. |
| CIA 1 timers A and B, FLAG | Tape | Timer B measures the time between the pulses read on FLAG, and drives the pulses written; the routines take over the IRQ vector during the transfer and give it back at the end. |
| CIA 2 timer A | RS-232 sending | Continuous at the bit rate, one NMI per bit sent. |
| CIA 2 timer B, FLAG | RS-232 receiving | A falling edge on FLAG (the start bit) starts timer B at half a bit, then one NMI per bit sampled. |

Consequences:

- Any disk or printer access restarts CIA 1 timer B and reads `$DC0D` while it waits, which clears the flags of CIA 1: a program that uses timer B or polls the flags of CIA 1 for itself cannot use the serial bus at the same time.
- After a tape transfer, the KERNAL rewrites the CIA 1 interrupt mask and restarts timer A with its 60 Hz latch.
- While RS-232 is open, the KERNAL keeps the CIA 2 interrupt mask in RAM, in [`ENABL`](c64-memory#enabl) (`$02A1`), since the mask cannot be read back.
