# 65C02 instructions {#home}

The 65C02 is the CMOS version of the 6502, made by WDC, Rockwell and others. It keeps every official instruction of the 6502, adds new ones and new addressing modes, and fixes several faults of the original chip. It was used in the Apple IIc and enhanced IIe, in many embedded systems and, as the WDC W65C02S, is still made today.

The C64 does not have one: its 6510 is an NMOS 6502. This reference is useful when writing code for another machine, or for a 65C02 target, with Kick Assembler. Select the processor at the top of the source:

```asm
.cpu _65c02
```

KickAss then accepts the instructions and modes described here, and no longer accepts the illegal opcodes of the 6510.

This reference describes the WDC W65C02S, which has every instruction of the family (including the Rockwell bit instructions, STP and WAI). It only gives the instructions that are new or that change on the 65C02; the others are the same as in the [6510 reference](6510#home). The [list of all instructions](#instructions) gives one line per instruction, with a link to its page.

In the tables, cycles are those of the shortest case; the column tells the extra cycles when an indexed address crosses a page or a branch is taken.

# Differences from the 6510 {#differences}

Besides the new instructions, the 65C02 behaves differently from the NMOS 6502 and the 6510 in these points:

- **No illegal opcodes.** The opcodes that the 6502 left undefined do nothing on the 65C02: they are NOPs of one, two or three bytes, taking from 1 to 8 cycles depending on the opcode (see [Undefined opcodes](#undefined)). Code that uses LAX, SAX, DCP and the like does not run on it.
- **JMP ($xxFF) fixed.** The indirect jump reads the high byte of the address in the next page, instead of at the start of the same page. It takes 6 cycles instead of 5.
- **Decimal mode.** With D=1, ADC and SBC set N and Z from the decimal result, so they can be tested (V still has no useful meaning). Each of them takes one more cycle in decimal mode.
- **D cleared on interrupts.** IRQ, NMI and BRK clear the D flag, so a handler always starts in binary mode. On the 6510, D keeps its value.
- **BRK and interrupts.** On the 6502, an NMI arriving during a BRK can make the BRK be lost. The 65C02 executes the BRK, then the interrupt.
- **Read-modify-write.** ASL, LSR, ROL, ROR, INC and DEC no longer write the old value before the new one: the byte is read twice and written once. ASL, LSR, ROL and ROR in absolute,X mode take 6 cycles, 7 only if a page is crossed (always 7 on the 6510); INC and DEC absolute,X still take 7 cycles.
- **Dummy reads.** When an indexed address crosses a page, the extra cycle no longer reads at a wrong address: an I/O register cannot be touched by accident.
- **BIT immediate.** The new `bit #$nn` only sets Z; N and V are not changed, since the immediate value is not memory.
- **Unused bits.** Bit 5 of the status register is still always 1 in the pushed byte, and B still only exists in the pushed byte, as on the 6510.

The instruction set itself depends on the maker: STP and WAI only exist on WDC chips, and the bit instructions (RMB, SMB, BBR, BBS) on Rockwell and WDC chips. KickAss accepts all of them with `.cpu _65c02`; on a chip that lacks them, these opcodes are NOPs.

# Undefined opcodes {#undefined}

Every opcode that the 65C02 leaves free is a NOP: it reads its operand bytes, if any, and changes neither registers nor flags. Size and timing depend on the opcode:

| Opcodes | Bytes | Cycles |
|---|---|---|
| `$x3` and `$xB` (but see `$CB` and `$DB` below) | 1 | 1 |
| `$02`, `$22`, `$42`, `$62`, `$82`, `$C2`, `$E2` | 2 | 2 |
| `$44` | 2 | 3 |
| `$54`, `$D4`, `$F4` | 2 | 4 |
| `$DC`, `$FC` | 3 | 4 |
| `$5C` | 3 | 8 |

On a 65C02 without the bit instructions (the original WDC 65C02, also called 65SC02), `$x7` and `$xF` are one-byte NOPs of 1 cycle as well; on a chip without STP and WAI, so are `$DB` and `$CB`. The W65C02S described here uses all of them.

# Addressing modes {#modes}

The 65C02 has every mode of the [6510](6510#modes) and adds these:

| Mode | Example | Bytes | Description |
|---|---|---|---|
| Zero page indirect | `lda ($nn)` | 2 | Pointer in the zero page at `$nn`, without index. Used by ADC, AND, CMP, EOR, LDA, ORA, SBC and STA. |
| Absolute indirect,X | `jmp ($nnnn,X)` | 3 | Address read at `$nnnn` + X (JMP only): jump through a table of addresses. |
| Zero page, relative | `bbr0 $nn,label` | 3 | Address in the zero page, then a signed offset (BBR and BBS only). |

Zero page indirect replaces `($nn),Y` with Y = 0: Y no longer has to be cleared, and the instruction takes 5 cycles in every case.

Some existing instructions gain modes found elsewhere: BIT has immediate, zero page,X and absolute,X; INC and DEC have accumulator (written `inc` and `dec` alone).

For BBR and BBS, the offset is counted from the end of the instruction, which is 3 bytes long. The zero page address comes first, then the target, separated by a comma.
