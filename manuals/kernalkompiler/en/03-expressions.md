# Numbers and expressions {#expressions}

Wherever a value is expected, an expression is accepted: `lda #width - 1`, `sta screen + 40 * 10,x`.

## Numbers {#numbers}

| Writing | Base | Example |
|---|---|---|
| `$` then digits | hexadecimal | `$d020` |
| `%` then digits | binary | `%00011000` |
| digits | decimal | `53280` |
| a character in quotes | its code | `'A'` |

The code of a character depends on the current [encoding](#encoding): `'A'` is 65 with the default encoding. Decimal fractions (`2.5`) are not accepted.

## Names and current address {#names-in-expressions}

A name is worth the address of its label, or the value of its constant. `*` alone is worth the address of the current statement:

```asm
forever:
        jmp *           // an endless loop, the simplest possible
```

## Operators {#operators}

From the first applied to the last:

| Operators | Meaning |
|---|---|
| `-a` | opposite |
| `a * b`, `a / b` | multiplication, division |
| `a + b`, `a - b` | addition, subtraction |
| `a << n`, `a >> n` | shift left, right by n bits |
| `a & b` | bitwise AND |
| `a ^ b` | bitwise exclusive OR |
| `a \| b` | bitwise OR |
| `<a`, `>a` | low byte, high byte |

Parentheses `( )` and square brackets `[ ]` group a calculation. Both are equivalent, but brackets are never mistaken for an indirect address.

## Low byte, high byte {#low-high}

The 6510 handles addresses one byte at a time. `<` takes the low byte and `>` the high byte:

```asm
        lda #<message
        sta $fb
        lda #>message
        sta $fc
        rts
message:
        .text "hello"
```

These two operators apply to **everything on their right**: `>table + 256` is the high byte of `table + 256`. To act on the result instead, use parentheses: `(>table) + 1`.

## Fractions {#fractions}

Divisions keep their fractional part until the end of the calculation; only the final result is cut to an integer:

```asm
        .byte 7 / 2         // 3
        .byte 7 / 2 * 2     // 7, not 6
```

## Allowed values {#ranges}

A value that does not fit is an error, never silently cut.

| Place | Values |
|---|---|
| `#` operand, `.byte`, `.fill` | -128 to 255 |
| `.word` | -32768 to 65535 |
| address | 0 to 65535 |
| zero page address | 0 to 255 |

To keep only one byte of a larger value, say so: `<value` or `value & $ff`.
