# 64tass directives {#home}

A short reference of the directives and functions of 64tass: one line for each, with an example. The editor shows the same text when the pointer rests on one of them in a project built with 64tass, and F1 opens its page.

A function has the name of the directive that writes the same bytes: `.word 5` writes two bytes, `word(5)` gives them to an expression.

The manual of 64tass, supplied with it, describes each directive in full.

## A program {#program}

```64tass
; Changes the border colour.
* = $0801
        .word next, 10
        .null $9e, format("%d", start)
next    .word 0

BORDER = $d020

color   .macro
        lda #\1
        sta BORDER
        .endm

start   #color 5
        rts
```

- A name at the start of a line is a label. The colon is optional.
- `NAME = value` defines a constant, `name := value` a variable.
- A comment starts with `;`.
- A name that starts with `_` belongs to the label above it: each routine can have its own `_loop`.
- `-` and `+` alone are labels without a name: `bne -` goes back to the last `-`, `beq +` forward to the next `+`.

[Building a program](kernal-studio#assemblers) explains how to use 64tass in a project.
