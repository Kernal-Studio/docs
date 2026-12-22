# Overview {#overview}

The C64 holds two MOS 6526 CIAs (Complex Interface Adapters). Each one has two 8-bit parallel ports, two 16-bit interval timers, a time of day clock, a serial shift register and an interrupt controller. The two chips are identical; only their wiring differs.

## The two CIAs {#two-cias}

| | CIA 1 | CIA 2 |
|---|---|---|
| Registers | `$DC00-$DC0F` | `$DD00-$DD0F` |
| Interrupt output | IRQ | NMI |
| Port A | Keyboard columns, joystick 2, paddle selection | VIC-II bank, serial bus (IEC), RS-232 output |
| Port B | Keyboard rows, joystick 1 | User port, RS-232 lines |
| FLAG pin | Cassette read, serial bus SRQ | User port (pin B) |
| KERNAL use | Timer A: the 60 Hz interrupt (keyboard scan, jiffy clock, cursor); timer B: serial bus time-outs; both timers and FLAG for tape | Timer A: RS-232 sending; timer B and FLAG: RS-232 receiving |

CIA 1 pulls the processor's IRQ line: its interrupts are masked by `SEI`, like those of the VIC-II, which shares the line. CIA 2 pulls the NMI line, which `SEI` cannot mask; the RESTORE key shares this line (see [RESTORE](#restore)).

Both chips are clocked by the system clock: their timers count 985,248 cycles per second on a PAL machine, 1,022,727 on an NTSC one. Their time of day clocks count the mains frequency (50 or 60 Hz) brought from the power supply.

The registers are only visible to the processor when the I/O area is mapped (bit `CHAREN` of `$01` at 1, see [banking](c64-memory#banking)). The chips keep running when it is not: timers count and interrupts still arrive.

## Register map {#register-map}

Each CIA has 16 registers. The address decoding ignores bits 4-7 of the address, so the 16 registers repeat every 16 bytes through the whole page: `$DC10`, `$DC20`… `$DCF0` are the same register as `$DC00`, and likewise in `$DD00-$DDFF`. Programs use the first copy.

| Offset | CIA 1 | CIA 2 | Name | Role |
|---|---|---|---|---|
| `$0` | [`$DC00`](c64-memory#ciapra) | [`$DD00`](c64-memory#ci2pra) | PRA | Port A data |
| `$1` | [`$DC01`](c64-memory#ciaprb) | [`$DD01`](c64-memory#ci2prb) | PRB | Port B data |
| `$2` | [`$DC02`](c64-memory#ciddra) | [`$DD02`](c64-memory#c2ddra) | DDRA | Port A data direction (1 = output) |
| `$3` | [`$DC03`](c64-memory#ciddrb) | [`$DD03`](c64-memory#c2ddrb) | DDRB | Port B data direction (1 = output) |
| `$4` | [`$DC04`](c64-memory#timalo) | [`$DD04`](c64-memory#ti2alo) | TA LO | Timer A, low byte |
| `$5` | [`$DC05`](c64-memory#timahi) | [`$DD05`](c64-memory#ti2ahi) | TA HI | Timer A, high byte |
| `$6` | [`$DC06`](c64-memory#timblo) | [`$DD06`](c64-memory#ti2blo) | TB LO | Timer B, low byte |
| `$7` | [`$DC07`](c64-memory#timbhi) | [`$DD07`](c64-memory#ti2bhi) | TB HI | Timer B, high byte |
| `$8` | [`$DC08`](c64-memory#todten) | [`$DD08`](c64-memory#to2ten) | TOD 10THS | Clock: tenths of seconds |
| `$9` | [`$DC09`](c64-memory#todsec) | [`$DD09`](c64-memory#to2sec) | TOD SEC | Clock: seconds |
| `$A` | [`$DC0A`](c64-memory#todmin) | [`$DD0A`](c64-memory#to2min) | TOD MIN | Clock: minutes |
| `$B` | [`$DC0B`](c64-memory#todhrs) | [`$DD0B`](c64-memory#to2hrs) | TOD HR | Clock: hours and AM/PM |
| `$C` | [`$DC0C`](c64-memory#ciasdr) | [`$DD0C`](c64-memory#ci2sdr) | SDR | Serial shift register |
| `$D` | [`$DC0D`](c64-memory#ciaicr) | [`$DD0D`](c64-memory#ci2icr) | ICR | Interrupt control and status |
| `$E` | [`$DC0E`](c64-memory#ciacra) | [`$DD0E`](c64-memory#ci2cra) | CRA | Control register A |
| `$F` | [`$DC0F`](c64-memory#ciacrb) | [`$DD0F`](c64-memory#ci2crb) | CRB | Control register B |

Several registers do different things when read and when written: the timer registers read the counter but write the latch ([timers](#timers)), the interrupt register reads the flags but writes the mask ([interrupts](#icr)), and the clock registers may write the alarm instead of the time ([alarm](#tod-alarm)).

## State after reset {#reset-state}

A reset stops the timers, sets their latches to `$FFFF`, clears the interrupt mask and the control registers, and turns all port lines into inputs. The KERNAL then initializes both chips (routine `IOINIT`, completed by `CINT`) and leaves them as follows:

| Register | CIA 1 | CIA 2 |
|---|---|---|
| PRA | `$7F` (written again by every keyboard scan) | Outputs (bits 0-5) at `%010111`: VIC-II bank 0, RS-232 output high, serial CLK pulled low, ATN and DATA released |
| DDRA | `$FF`: all outputs (keyboard columns) | `$3F`: bits 0-5 outputs, 6-7 inputs |
| DDRB | `$00`: all inputs (keyboard rows) | `$00`: all inputs |
| Timer A | About 1/60 s, continuous, running, interrupt enabled | Stopped |
| Timer B | Stopped | Stopped |
| CRA bit 7 (`TODIN`) | 0 (60 Hz) | 0 (60 Hz) |
| Other interrupts | Disabled | Disabled |

The timer A value depends on the machine: `$4025` on a PAL machine, `$4295` on an NTSC one, so that the KERNAL interrupt comes 60 times per second on both (see [KERNAL use of the timers](#kernal-timers)). `IOINIT` writes `$08` (one-shot, stopped) into all four control registers, which also clears `TODIN`: on a 50 Hz machine the time of day clocks run slow (at 5/6 of the right speed) until a program sets that bit (see [50 or 60 Hz](#tod-frequency)). It does not touch the clock registers themselves, nor the timer latches other than timer A of CIA 1.

The same routine runs again on RUN/STOP + RESTORE and on `SYS 64738`, a jump to the reset routine: a program that relies on its own CIA settings has to set them again afterwards.
