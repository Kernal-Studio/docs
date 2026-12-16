# Instructions {#instructions}

KernalKompiler knows the 56 instructions of the 6510 and its illegal opcodes. Each one is described in the [6510 reference](6510#home).

## Addressing modes {#addressing-modes}

| Mode | Writing | Example |
|---|---|---|
| Implied | nothing | `inx` |
| Accumulator | nothing | `asl` |
| Immediate | `#value` | `lda #5` |
| Zero page | `address` | `lda $fb` |
| Zero page, indexed | `address,x` or `,y` | `lda $10,x` |
| Absolute | `address` | `lda $d012` |
| Absolute, indexed | `address,x` or `,y` | `sta $0400,x` |
| Indirect | `(address)` | `jmp ($0314)` |
| Indexed indirect | `(address,x)` | `lda ($10,x)` |
| Indirect indexed | `(address),y` | `lda ($fb),y` |
| Relative | `label` | `bne loop` |

Not every instruction has every mode: the [6510 reference](6510#modes) tells which ones exist.

Shifts of the accumulator are written alone: `asl`, not `asl a`, where `a` would be a name.

`lda 5` and `lda #5` are very different: the first one reads the memory at address 5, the second one loads the value 5. Forgetting the `#` is a common mistake, which the assembler cannot detect.

## Zero page or absolute {#zero-page}

An address below 256 fits in one byte: the instruction is shorter and faster. KernalKompiler chooses this form by itself, **if it already knows the value** when it reads the line:

```asm
        .label pointer = $fb
        lda pointer     // 2 bytes: the value is known

        lda later       // 3 bytes: not known yet
        .label later = $fc
```

Both work, but define your zero page addresses at the top of the program. Some forms only exist in the zero page (`stx address,y`): there, the address must be defined above.

## Branches {#branches}

`bne`, `beq`, `bcc`, `bcs`, `bmi`, `bpl`, `bvc` and `bvs` reach at most 128 bytes backwards and 127 bytes forwards. Beyond that, reverse the condition and jump over a `jmp`:

```asm
        lda $dc01
        bne near        // instead of: beq far
        jmp far
near:   rts

        .fill 200, 0
far:    rts
```

## Illegal opcodes {#illegal}

These instructions are not documented by the manufacturer but work on every C64: `slo`, `rla`, `sre`, `rra`, `sax`, `lax`, `dcp`, `isc`, `anc`, `alr`, `arr`, `sbx`, `las`. Others, `xaa`, `sha`, `shx`, `shy` and `tas`, depend on the chip and are best avoided.

The other names used by KickAss are accepted too: `axs`, `ahx`, `asr`, `dcm`, `ins`, `isb`, `lae`, `lds`, `ane`, `shs`.

They make the code shorter but harder to read: a comment is recommended.
