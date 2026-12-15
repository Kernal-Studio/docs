# Expressions and operators {#expressions}

An expression combines constants, variables, function calls and operators: `A*2+1`, `LEFT$(N$,3)+"!"`, `X>0 AND Y>0`. Numeric and string expressions cannot be mixed: `"A"+1` gives `?TYPE MISMATCH ERROR`.

## Arithmetic {#arithmetic}

| Operator | Meaning | Example |
|---|---|---|
| `+` | addition (or joining strings) | `A+B`, `A$+B$` |
| `-` | subtraction, or negation | `A-B`, `-A` |
| `*` | multiplication | `A*B` |
| `/` | division | `A/B` |
| `^` | power | `A^2`, `2^0.5` |

Division by zero gives `?DIVISION BY ZERO ERROR`; a result too large for the floating-point format gives `?OVERFLOW ERROR`. Calculations are done with about 9 significant digits, so small rounding errors appear: a result such as `0.1*3` may differ from `0.3` in its last binary digit. Comparing floating-point values with a tolerance is safer than with `=`.

## Operator precedence {#precedence}

Operators are applied from the highest priority to the lowest; at equal priority, from left to right. Parentheses change the order.

| Priority | Operators |
|---|---|
| 1 (highest) | `^` |
| 2 | unary `-` (negation) |
| 3 | `*` `/` |
| 4 | `+` `-` |
| 5 | `=` `<>` `<` `>` `<=` `>=` |
| 6 | `NOT` |
| 7 | `AND` |
| 8 (lowest) | `OR` |

Two consequences are worth remembering: `-2^2` is -4 (the power is done first), and `NOT A=B` means `NOT (A=B)`.

## Comparisons {#comparisons}

A comparison is itself a numeric expression: it is worth **-1** when true and **0** when false. [IF](#if) treats any non-zero value as true.

```basic
PRINT 3>2, 3<2
-1         0
```

This allows calculations without IF: `X=X-(X<39)` adds 1 to X as long as X is below 39. The operators `<>`, `<=` and `>=` may also be typed `><`, `=<` and `=>`.

Strings are compared character by character, by PETSCII code; a shorter string that is the beginning of a longer one is the smaller: `"AB"<"ABC"` is true.

## Logical operators {#logical-operators}

[AND](#and), [OR](#or) and [NOT](#not) work **bit by bit on 16-bit signed integers**. Their operands are first converted to integers between -32768 and 32767 (otherwise `?ILLEGAL QUANTITY ERROR`).

Because true is -1 (all bits set) and false is 0, they also combine conditions: `IF A>0 AND A<10 THEN …`. With other values they are bit masks:

```basic
PRINT 12 AND 10, 12 OR 3, NOT 0
 8         15       -1
```

`NOT X` equals `-X-1`. To test or change a bit of a memory location: `IF PEEK(56320) AND 16 THEN …`, `POKE 53265,PEEK(53265) OR 8`. BASIC V2 has no XOR operator; [WAIT](#wait) is the only statement with an exclusive-or.

## Functions {#functions-overview}

Functions return a value and take their argument between parentheses.

| Group | Functions |
|---|---|
| Numeric | [ABS](#abs), [INT](#int), [SGN](#sgn), [SQR](#sqr), [EXP](#exp), [LOG](#log), [RND](#rnd) |
| Trigonometry (radians) | [SIN](#sin), [COS](#cos), [TAN](#tan), [ATN](#atn) |
| Strings | [LEN](#len), [LEFT$](#left), [RIGHT$](#right), [MID$](#mid), [STR$](#str), [VAL](#val), [ASC](#asc), [CHR$](#chr) |
| System | [PEEK](#peek), [FRE](#fre), [POS](#pos), [USR](#usr) |
| Printing only | [TAB(](#tab), [SPC(](#spc) |

The constant [π](#π) (SHIFT+↑) is worth 3.14159265. A program can define its own one-line numeric functions with [DEF](#def) and call them with [FN](#fn).
