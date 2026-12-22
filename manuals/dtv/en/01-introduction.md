# DTV instructions {#home}

The C64 Direct-to-TV (DTV) is a joystick with built-in games that plugs straight into a television. A single chip replaces the processor, the video and sound chips and the logic of the C64. It was sold in 2004 and 2005, in three hardware versions: DTV1, DTV2 and DTV3. This reference follows DTV2 and DTV3, which have 2 MiB of RAM and 2 MiB of flash memory, and which VICE emulates (`x64dtv`).

Its processor runs C64 programs: it has the instructions, addressing modes and flags of the 6510, described in the [6510 reference](6510#home). It adds:

- 16 internal registers, of which A, Y and X are only a default choice: see [Internal registers](#registers);
- three instructions, BRA, SAC and SIR, on opcodes that stop a 6510 (`$12`, `$32`, `$42`): see the [list of instructions](#instructions);
- faster execution modes: see [CPU control](#cpu-control).

Every instruction that is not on this list works as on the 6510: its page is in the [6510 reference](6510#instructions).

#### Illegal opcodes on the DTV

The DTV keeps the quirks of the NMOS 6502 and most of its illegal opcodes, with these differences:

- `$12`, `$32` and `$42` are BRA, SAC and SIR; the nine other JAM opcodes still freeze the processor.
- `$9B` (TAS/SHS absolute,Y) does not store anything: it acts as a NOP absolute,Y.
- `$2B` (ANC2) is reported not to work as on the 6510 (one source describes it as a two-byte NOP): use ANC with opcode `$0B` instead.
- The illegal opcodes that depend on the chip (marked unstable in the 6510 reference) are not guaranteed to give the same results.

#### Selecting the DTV in KickAss

```asm
.cpu dtv

        sac #$21        // A is read from R1 (Y) and written to R2 (X)
        lda #$01
        bra next        // always taken
```

`.cpu dtv` accepts the official 6502 mnemonics, the illegal opcodes of the 6510 and the three DTV additions. The default, `.cpu _6502`, rejects BRA, SAC and SIR.

# Internal registers {#registers}

The DTV processor has 16 registers of 8 bits, R0 to R15. The accumulator and the index registers are not separate registers: they are mappings onto these 16, changed by two instructions.

| Register | Role |
|---|---|
| R0 | Accumulator after reset. |
| R1 | Y after reset. |
| R2 | X after reset. |
| R3 to R7 | Reserved: not implemented. |
| R8 | Access mode of the four 16 KiB banks: see "Bank access mode" below. |
| R9 | CPU control: see [CPU control](#cpu-control). |
| R10 | Page used as zero page (`$00` after reset). |
| R11 | Page used as stack (`$01` after reset). |
| R12 to R15 | Bank of 16 KiB seen in `$0000-$3FFF`, `$4000-$7FFF`, `$8000-$BFFF` and `$C000-$FFFF` (`$00`, `$01`, `$02`, `$03` after reset). |

#### Accumulator mapping: SAC

`SAC #$ds` sets two register numbers: the high nibble `d` is the register that receives what an instruction writes into A (destination), the low nibble `s` the register read as A (source). After `SAC #$21`, `ADC #$01` reads R1 (the usual Y), adds 1 and the carry, and stores the result in R2 (the usual X). `SAC #$00` restores the usual accumulator.

#### Index mapping: SIR

`SIR #$yx` sets the register used as Y (high nibble) and the one used as X (low nibble), for reads and writes alike. After `SIR #$21`, X and Y are swapped: `LDX` and `INX` act on R1, `LDY` and `STY` on R2. `SIR #$12` restores the usual X and Y.

#### Reaching the other registers

Mapping A onto a register is the way to read or write it. For example, this sequence moves the zero page to `$2000-$20FF`:

```asm
        sac #$a0        // A is written to R10
        lda #$20
        sac #$00        // usual accumulator again
```

The mapping is global: an interrupt handler runs with the mapping in force when the interrupt occurs, and the KERNAL expects the usual registers. Disable interrupts (SEI) while another mapping is active, or restore `SAC #$00` and `SIR #$12` before they can occur. The VICE monitor shows the mappings as `ACM` (SAC operand) and `YXM` (SIR operand), next to R3 to R15.

#### Bank access mode

R8 holds two bits per bank: bits 1-0 for bank 0 (`$0000-$3FFF`, segment in R12), bits 3-2 for bank 1, bits 5-4 for bank 2 and bits 7-6 for bank 3. `%00` selects ROM (the flash memory), `%01` RAM; `%10` and `%11` are reserved. After reset R8 is `%01010101`: every bank is in RAM.

# CPU control {#cpu-control}

R9 selects two ways of running faster than a 6510. Write it through the accumulator mapping (`SAC #$90`, `LDA #value`, `SAC #$00`).

| Bit of R9 | Mode | Effect |
|---|---|---|
| 0 | Skip internal cycles | Internal cycles, where a 6510 does nothing useful on the bus, are skipped: `NOP`, for example, takes 1 cycle instead of 2. |
| 1 | Burst mode | Instructions are fetched faster, and most of them take fewer cycles. |

Some base timings in skip mode, for comparison with the 6510:

| Instruction | 6510 | Skip mode |
|---|---|---|
| Implied or accumulator (`NOP`, `INX`, `ASL`…) | 2 | 1 |
| `PHA`, `PHP` / `PLA`, `PLP` | 3 / 4 | 2 |
| Branch, BRA | 2 to 4 | 2 |
| `INC`, `ASL`… zero page / absolute / absolute,X | 5 / 6 / 7 | 4 / 5 / 5 |
| `JSR` / `RTS`, `RTI` | 6 | 5 / 4 |
| `JMP ($nnnn)` | 5 | 5 |
| `BRK` | 7 | 6 |

Loads and stores without indexing (`LDA $nnnn`, `STA $nn`…) keep their 6510 timing; indexed modes lose their internal cycle (`STA $nnnn,X`: 4 instead of 5).

In burst mode, the processor reads instructions four bytes at a time, from addresses that are multiples of 4. A write, or a read at a non-sequential address, ends the burst. Up to two immediate or four implied instructions can then run in one 1 MHz cycle; code aligned on 4-byte boundaries gains the most.

Both bits are 0 after reset: timings are then those of the 6510. The cycles given in the instruction pages are for this normal mode. With either mode on, code that counts cycles (raster effects, delays, serial transfers) no longer has the expected timing.
