# Introduction {#introduction}

Commodore 64 BASIC (version 2) is the language the machine starts in. It lives in ROM at $A000–$BFFF and works together with the Kernal, which handles the screen, the keyboard and the peripherals. At power-on the screen shows the free memory (38911 bytes) and the `READY.` prompt: BASIC is waiting for a command.

This manual describes the language as the C64 interprets it. Each keyword has its own page (see [PRINT](#print), [FOR](#for), [PEEK](#peek)…), listed in [Keywords](#keywords).

## Direct mode and program mode {#direct-and-program-mode}

A line typed **without** a line number is executed as soon as RETURN is pressed: this is *direct mode*. It is handy for quick calculations or for testing a statement:

```basic
PRINT 2*3+1
 7
```

A line typed **with** a number is not executed; it is stored in the program, in order of its number: this is *program mode*. [RUN](#run) then executes the stored program from its first line.

A few statements only make sense in a program ([INPUT](#input), [GET](#get), [DEF](#def)) and give `?ILLEGAL DIRECT ERROR` in direct mode.

## Program lines {#program-lines}

A program line starts with a number between 0 and 63999, followed by one or more statements separated by colons:

```basic
10 PRINT "HELLO"
20 X=X+1:IF X<5 THEN 10
30 END
```

- Typing a line with an existing number replaces it.
- Typing a number alone, then RETURN, deletes that line.
- Lines are kept sorted, whatever the order they are typed in. Numbering by tens leaves room to insert lines later.

[LIST](#list) shows the program (all of it, one line, or a range such as `LIST 100-200`), [NEW](#new) erases it and [RUN](#run) starts it. RUN/STOP interrupts a running program or a listing.

## Screen editor {#screen-editor}

The C64 has a full-screen editor: the cursor can be moved anywhere on the screen with the cursor keys, and pressing RETURN on any line sends that whole line to BASIC, as if it had just been typed. To fix a listed line, move onto it, change the characters and press RETURN.

- **Logical lines**: one BASIC line may span two screen rows, so up to 80 characters.
- **INST/DEL** deletes the character to the left of the cursor; SHIFT+INST/DEL opens a space for insertion.
- **CLR/HOME** puts the cursor in the top left corner; SHIFT+CLR/HOME also clears the screen.
- **Quote mode**: after an opening `"`, cursor and colour keys are not executed but stored as reverse-video control characters inside the string. They act when the string is printed. Typing the closing `"` or pressing RETURN ends quote mode.
- **RUN/STOP + RESTORE** stops the program, resets the screen and the I/O, without erasing the program.
- **Commodore key + SHIFT** switches between the uppercase/graphics character set and the lowercase/uppercase one.

## Keyword abbreviations {#abbreviations}

Most keywords can be typed in a short form: the first letter (or two) followed by the next letter **shifted**. For example `P` then SHIFT+`O` gives [POKE](#poke), and `?` is accepted for [PRINT](#print). In the uppercase/graphics set the shifted letter shows as a graphic character; in this documentation it is written in lowercase (`pO`).

The abbreviation is turned into the same token as the full word, so [LIST](#list) shows the keyword spelled out. Since the 80-character limit applies to what is typed, a line entered with abbreviations may list longer than 80 characters; such a line can no longer be edited on screen without being cut, so it must be retyped with abbreviations.

Each keyword page gives its abbreviation, if it has one. Some keywords have none (`IF`, `ON`, `NEW`, `OR`…), and some abbreviations need two letters before the shifted one because a shorter form already belongs to another keyword (`rE` is READ, `reS` is RESTORE).
