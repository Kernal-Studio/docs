# ACME pseudo opcodes {#home}

A short reference of the pseudo opcodes and functions of ACME: one line for each, with an example. The editor shows the same text when the pointer rests on one of them in a project built with ACME, and F1 opens its page.

The documentation of ACME, supplied with it, describes each one in full.

## A program {#program}

```acme
; Changes the border colour.
* = $0801
        !word next, 10
        !byte $9e, '2', '0', '6', '4', 0
next    !word 0

BORDER = $d020

!macro color .value {
        lda #.value
        sta BORDER
}

* = 2064
start   ldx #5
.wait   dex
        bne .wait
        +color 5
        rts
```

- A name before an instruction is a label. It needs no colon.
- `NAME = value` defines a constant, `!set name = value` a variable.
- A comment starts with `;` or `//`. A colon separates two instructions on one line.
- `.name` is only known in its zone or its macro, `@name` only between two ordinary labels.
- `-` and `+` alone are labels without a name: `bne -` goes back to the last `-`, `beq +` forward to the next `+`.
- `+name` calls a macro.
- The brace that opens a block is on the same line as its pseudo opcode.

[Building a program](kernal-studio#acme) explains how to use ACME in a project.
