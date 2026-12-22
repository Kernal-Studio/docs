# 6510 instructions {#home}

The C64's 6510 is a 6502 with an I/O port at `$00-$01`. This reference describes its 56 official instructions and the illegal opcodes accepted by KickAss, with their addressing modes, opcodes and timings.

In the tables, cycles are those of the shortest case; the column tells the extra cycles when an indexed address crosses a page or a branch is taken.

The [list of all instructions](#instructions) gives one line per instruction, with a link to its page. Programs written for another processor of the family are described in the [65C02](65c02#home) and [C64 DTV](dtv#home) references.

# Registers and flags {#registers}

| Register | Role |
|---|---|
| A | Accumulator: computations and most transfers (8 bits). |
| X, Y | Index registers (8 bits). |
| S | Stack pointer: the stack takes `$0100-$01FF` and grows downwards. |
| PC | Program counter (16 bits). |
| P | Status register: the flags N V - B D I Z C. |

| Bit | Flag | Meaning |
|---|---|---|
| 7 | N | Negative: copy of bit 7 of the result. |
| 6 | V | Signed overflow (ADC, SBC), or bit 6 of memory (BIT). |
| 5 | — | Always 1 in the pushed byte. |
| 4 | B | Only exists in the pushed byte: 1 for BRK and PHP, 0 for IRQ and NMI. |
| 3 | D | Decimal mode for ADC and SBC. |
| 2 | I | IRQ mask (NMIs always get through). |
| 1 | Z | Zero: the result is 0. |
| 0 | C | Carry: output of additions, shifts and comparisons. |

Flag notation in the instruction pages: the name alone means the flag follows the result; "C=0" or "I=1" that it is forced; "N=M" that it is copied from memory.

# Addressing modes {#modes}

| Mode | Example | Bytes | Description |
|---|---|---|---|
| Implied | `clc` | 1 | No operand. |
| Accumulator | `asl` | 1 | Acts on A. Write the instruction alone: `asl a` is an error, `a` being read as a symbol. |
| Immediate | `lda #$nn` | 2 | The value follows the opcode. |
| Zero page | `lda $nn` | 2 | One-byte address, in `$0000-$00FF`: shorter and faster. |
| Zero page,X | `lda $nn,X` | 2 | Zero page address + X; stays in the zero page. |
| Zero page,Y | `ldx $nn,Y` | 2 | Zero page address + Y (LDX and STX only). |
| Absolute | `lda $nnnn` | 3 | Two-byte address. |
| Absolute,X | `lda $nnnn,X` | 3 | Address + X; +1 cycle on reads if a page is crossed. |
| Absolute,Y | `lda $nnnn,Y` | 3 | Address + Y; same rule. |
| Indirect | `jmp ($nnnn)` | 3 | Address read from memory (JMP only). |
| Indirect,X | `lda ($nn,X)` | 2 | Pointer in the zero page at address `$nn` + X. |
| Indirect,Y | `lda ($nn),Y` | 2 | Pointer in the zero page at `$nn`, then + Y. |
| Relative | `bne label` | 2 | Signed offset for branches. |

Indexed modes read memory one extra time. When absolute,X, absolute,Y or (zp),Y crosses a page, the processor first reads at the address with the old high byte, then at the right one; stores and read-modify-write instructions always do this extra read, page crossed or not. On an I/O register, this read can have an effect: reading `$DC0D` acknowledges the CIA interrupts, for example.

KickAss picks the zero page as soon as the address is known and lower than `$100`. The suffixes `.z` and `.a` force zero page or absolute: `lda.a $10`.
