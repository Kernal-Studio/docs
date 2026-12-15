# Program storage and limits {#internals}

Knowing how BASIC stores a program helps to understand some of its behaviours, and it is needed to generate or analyse `.prg` files outside the C64.

## Tokens {#tokens}

When a line is entered, BASIC converts every keyword into a single byte, its **token**, between $80 and $CB (128 to 203); the constant π is stored as $FF. Everything else (numbers, variable names, punctuation, spaces) is kept as PETSCII text. Each keyword page gives its token.

| Range | Content |
|---|---|
| $80–$A2 | statements, from END to NEW |
| $A3–$A9 | words used inside statements: TAB(, TO, FN, SPC(, THEN, NOT, STEP |
| $AA–$B3 | operators `+ - * / ^ AND OR > = <` |
| $B4–$CA | functions, from SGN to MID$ |
| $CB | GO (allows `GO TO`) |

Nothing is tokenized between double quotes, nor after [REM](#rem) until the end of the line, nor in a [DATA](#data) statement until the next colon outside quotes. Spaces are kept as typed: removing them saves memory and makes the program slightly faster. Numbers are stored as text and converted each time they are executed, which is why a frequently used constant is faster in a variable.

The tokenizer reads keywords greedily, without caring about word boundaries: this is why a variable name containing a keyword is impossible, and why abbreviations work.

## Program format {#program-format}

A program is a chain of lines stored from the start of BASIC memory (2049). Each line is made of:

| Bytes | Content |
|---|---|
| 2 | address of the next line (low byte, high byte) |
| 2 | line number (low byte, high byte) |
| n | the line text, tokenized |
| 1 | 0, end of line |

The program ends with a link of two zero bytes. For example `10 PRINT "HI"` at 2049 is stored as:

```text
0C 08  0A 00  99 20 22 48 49 22  00   00 00
link   10     PRINT " H  I  "    end  end of program
```

A `.prg` file saved on disk or tape adds two bytes in front: the load address (usually $01 $08). After a LOAD, BASIC recomputes the links, so a program loaded at another address still works.

## Limits {#limits}

| Item | Limit |
|---|---|
| line number | 0 to 63999 |
| typed line | 80 characters (two screen rows) |
| string | 255 characters |
| integer | -32768 to 32767 |
| floating point | about 9 digits, up to ±1.7E38 |
| significant characters of a name | 2 (plus `%` or `$`) |
| open files | 10 |
| array dimensions | 255, size limited by memory |
| default array size | indices 0 to 10 |
| FOR / GOSUB nesting | limited by the processor stack |

A string expression that needs too many intermediate strings at once gives `?FORMULA TOO COMPLEX ERROR`. Deeply nested parentheses, FOR loops or GOSUB calls fill the stack and give `?OUT OF MEMORY ERROR`.
