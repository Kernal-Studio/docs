# Interrupts {#interrupts}

Each CIA gathers five interrupt sources. When an enabled source occurs, the chip pulls its interrupt output low: CIA 1 drives the IRQ line of the processor, CIA 2 the NMI line. The line stays low until the program reads the interrupt control register.

## Interrupt control register {#icr}

The interrupt control register (ICR, offset `$D`: [`$DC0D`](c64-memory#ciaicr), [`$DD0D`](c64-memory#ci2icr)) is two registers at one address: reading gives the **flags** of the events, writing changes the **mask** of the enabled sources.

| Bit | Source |
|---|---|
| 0 | Timer A underflow |
| 1 | Timer B underflow |
| 2 | Time of day clock equals the alarm |
| 3 | Shift register: 8 bits received or sent |
| 4 | Falling edge on the FLAG pin |
| 7 | Read: at least one flag of an enabled source is set (the chip is pulling its interrupt line); write: see below |

#### Reading

A flag is set when its event occurs, **whether the source is enabled or not**: a program can poll the register for any event without using interrupts. Bit 7 is set only when a flag is set whose source is enabled.

Reading the register **clears all the flags** and releases the interrupt line. A program that polls one source therefore loses the other flags read at the same time: keep the byte read and test every bit needed in it.

#### Writing

Bit 7 of the value written says what to do with the bits at 1; the bits at 0 leave their source unchanged:

| Value written | Effect |
|---|---|
| `%1xxxxxxx` | Enables the sources whose bits are 1 |
| `%0xxxxxxx` | Disables the sources whose bits are 1 |

For example, `$81` enables timer A, `$01` disables it, `$7F` disables everything, `$82` enables timer B and keeps timer A as it was. The mask cannot be read back.

If a source is enabled while its flag is already set, the interrupt line goes low at once. Read the register to clear old flags before enabling a source, or before `CLI`.

## Acknowledging an interrupt {#acknowledge}

An interrupt handler must read the ICR of the CIA that caused it; otherwise the line stays low:

```asm
lda $dc0d        // acknowledge CIA 1 (and learn the cause)
```

The usual handler reads `$DC0D` once, keeps the value, and tests the bits of the sources it enabled. If the handler serves the VIC-II too (same IRQ line), it must also acknowledge the VIC-II in `$D019` when that chip is the cause.

A forgotten acknowledgement has different effects on the two lines:

- **IRQ** (CIA 1) is level sensitive: as soon as the handler returns with `RTI`, the processor takes the interrupt again. The program seems to freeze, running the handler over and over.
- **NMI** (CIA 2) is edge sensitive: the processor only reacts to the falling edge. If the handler does not read `$DD0D`, the line stays low, no new edge can occur, and neither CIA 2 nor RESTORE can cause an NMI again.

The flag appears in the register at the underflow; the interrupt reaches the processor a cycle or two later, then the processor finishes its current instruction. Timing-critical code (stable raster effects started by a timer) has to account for this variable delay.

## IRQ from CIA 1 {#cia1-irq}

After reset the KERNAL programs timer A of CIA 1 to underflow 60 times per second and enables its interrupt. The handler (vector `$0314-$0315` in RAM, normally `$EA31`) updates the jiffy clock `TI`, blinks the cursor, checks the cassette buttons, scans the keyboard, then reads `$DC0D` and returns.

A program can keep this interrupt and add its own code: point `$0314-$0315` to its routine and end it with `JMP $EA31`. It can also disable it (see [stopping the KERNAL interrupt](#recipe-stop-kernal-irq)): the keyboard buffer, the jiffy clock and the cursor then stop.

With the KERNAL banked out (`$01` = `$35`), the processor takes its vector from the RAM at `$FFFE-$FFFF` and the program's handler has to do everything itself, acknowledgement included.

## NMI from CIA 2 {#cia2-nmi}

The KERNAL leaves all CIA 2 interrupts disabled, except while RS-232 is open. The NMI vector is `$FFFA-$FFFB` in ROM, which goes through `$0318-$0319` in RAM. An NMI handler must save and restore the registers it uses, and read `$DD0D`.

Since `SEI` does not mask it, a CIA 2 timer interrupt is the way to interrupt code that runs with interrupts disabled. The same property makes it a hazard: a program that banks the KERNAL out without an NMI handler at `$FFFA` crashes when RESTORE is pressed. A common protection points `$FFFA-$FFFB` to an `RTI`. Another one starts a CIA 2 timer interrupt and never acknowledges it: the NMI line stays low and RESTORE no longer has any effect.
