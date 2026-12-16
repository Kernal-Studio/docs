# Directives {#directives}

A directive is an order for the assembler, not for the processor. It starts with a dot, except `* =` and `#import`.

| Directive | Effect |
|---|---|
| [`* =`](#origin) | chooses where the code goes |
| [`.const`](#const) | names a value |
| [`.label`](#label) | names an address |
| [`.byte`](#byte) | writes bytes |
| [`.word`](#word) | writes 16-bit values |
| [`.text`](#text) | writes characters |
| [`.encoding`](#encoding) | chooses the code of the characters |
| [`.fill`](#fill) | repeats a byte |
| [`.align`](#align) | moves to a round address |
| [`#import`](#import-source) | inserts a source |
| [`.import binary`](#import-binary) | inserts a file as it is |

## * = {#origin}

`* = address` places what follows at that address. A name between quotes may follow, to describe the block; it has no effect on the program.

```asm
* = $0810 "Code"
        rts
* = $2000 "Data"
        .byte 1, 2, 3
```

Blocks can be written in any order but must not overlap. The space between two blocks is filled with zeros in the PRG: a block at $0810 and another at $c000 give a file of 46 KB.

Without `* =`, the code starts at $2000. The address can only use names defined above; `* = * + 16` skips 16 bytes.

## .const {#const}

```asm
        .const WIDTH = 40
        .const LAST = WIDTH - 1
        ldx #LAST
```

Names a value. A constant is used **after** its definition only, but its value may depend on labels that come later, as in `.const SIZE = end - start`.

## .label {#label}

```asm
        .label border = $d020
        .label screen = $0400
        lda #2
        sta border
        sta screen + 40
```

Names an address that is not in the program: a register, a screen position, a zero page byte. Unlike a constant, it can be used before its definition. Its value is an integer from 0 to 65535.

## .byte {#byte}

```asm
        .byte 1, $ff, %1010, 'a', -1
```

Writes one byte per value, separated by commas. For a text, use [`.text`](#text).

## .word {#word}

```asm
table:  .word routine, $1234
routine:
        rts
```

Writes each value on two bytes, low byte first, as the 6510 reads addresses: `$1234` gives `$34 $12`.

## .text {#text}

```asm
        .text "hello world"
        .byte 0             // end marker, for the program that reads it
```

Writes the characters between quotes, with the current [encoding](#encoding). No end marker is added. The text cannot contain a double quote: write it with `.byte '"'`. Accented letters do not exist on the C64.

## .encoding {#encoding}

```asm
        .encoding "petscii_upper"
        .text "HELLO"
```

Chooses how characters become bytes, for everything that follows, including the files imported afterwards.

| Encoding | Use |
|---|---|
| `"screencode_mixed"` | written directly to the screen memory ($0400), lower and upper case set; the default |
| `"screencode_upper"` | written directly to the screen memory, upper case and graphics set |
| `"petscii_mixed"` | printed by the Kernal ($ffd2), lower and upper case set |
| `"petscii_upper"` | printed by the Kernal, upper case and graphics set |
| `"ascii"` | ASCII codes, for exchanges with other machines |

The C64 starts with the upper case and graphics set: use an `_upper` encoding and write in capitals, unless the program changes the set.

A text that shows up as strange symbols almost always has the wrong encoding: screen codes sent to the Kernal, or PETSCII written to the screen memory.

## .fill {#fill}

```asm
        .fill 64, 0         // 64 zeros
        .fill 8, %10101010
```

Writes the same byte several times. The count can only use names defined above. Every byte is the same: to fill with a calculated table, list its values in `.byte`, or use KickAss.

## .align {#align}

```asm
        nop
        .align $100
table:  .byte 1, 2, 3   // starts a page
```

Adds zeros up to the next multiple of the value. Useful for sprites (64), character sets (2048) or a table that must not cross a page (256).

## #import {#import-source}

```asm imports
#import "lib/screen.asm"
```

Inserts another source here, as if it were typed in place of the line. The path is relative to the file that contains the `#import`.

- `#import` is alone on its line; a comment may follow.
- The code goes to the current address: imports are often placed at the end of the main file, so as not to be executed by accident.
- Importing the same file twice inserts it twice, and its labels are then defined twice, which is an error.

## .import binary {#import-binary}

```asm imports
music:  .import binary "music.dat"
```

Inserts the bytes of a file as they are: graphics, music, tables made elsewhere. The path is relative to the source. A PRG file starts with two bytes of load address, which are inserted too.
