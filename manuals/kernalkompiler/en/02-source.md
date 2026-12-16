# Writing a source {#source}

A source is a text file in UTF-8. Each line holds an instruction, a [directive](#directives), a label, or nothing. Indentation is free; the usual layout puts labels on the left and instructions one step to the right.

```asm
// Waits for the space bar, then returns.
wait:
        lda $dc01
        and #$10
        bne wait
        rts
```

## Comments {#comments}

`//` starts a comment that runs to the end of the line. `/*` and `*/` surround a comment that may span several lines.

```asm
        lda #1          // one line
/* Several
   lines */
        sta $d020
```

**The semicolon is not a comment.** In many assemblers it is; here it separates two statements written on the same line:

```asm
        inx ; inx ; inx
```

## Case and spaces {#case}

- Instructions and directives are written in **lower case**: `lda`, not `LDA`.
- Names distinguish upper and lower case: `Loop` and `loop` are two names.
- A space is required between an instruction and its operand: `lda #1`, not `lda#1`. Elsewhere spaces are free: `lda table , x` is accepted.
- The registers `x` and `y` of an operand may be written in upper case.

## Labels {#labels}

A name followed by a colon gives a name to the current address. The colon touches the name.

```asm
        ldx #10
loop:   dex
        bne loop
        rts
```

A label can be alone on its line, and several labels can designate the same address. It can be used before it is defined: `jmp end` works even if `end:` is further down.

Labels are known everywhere, in every file of the program. There are no local labels: two loops need two names (`clear_loop`, `copy_loop`).

## Names {#names}

A name starts with a letter or `_`, followed by letters, digits or `_`, without accents. A name is defined only once, as a label, a `.label` or a `.const`. The words `true`, `false` and `null` are reserved.

## Several files {#files}

`#import` inserts another source in place of the line:

```asm imports
#import "lib/screen.asm"
```

The path is relative to the file that contains the line. The names defined in the imported file are visible everywhere. Details in [#import](#import-source).

A program is assembled from a single **main file**, which imports the others.
