# Variables and types {#variables-and-types}

BASIC V2 knows three kinds of values: floating-point numbers, integers and strings. The type of a variable is given by the last character of its name. Variables do not need to be declared: a variable that has never been assigned is worth 0 (or the empty string).

| Type | Suffix | Example | Range |
|---|---|---|---|
| Floating point | none | `A`, `XY` | about ±2.9E-39 to ±1.7E38, 9 significant digits |
| Integer | `%` | `N%` | -32768 to 32767 |
| String | `$` | `NA$` | 0 to 255 characters |

## Numbers {#numbers}

All calculations are done in floating point, stored in 5 bytes (8-bit exponent, 32-bit mantissa). Numbers can be written with a decimal point or in scientific notation: `3.5`, `.25`, `1E6`, `-2.5E-3`. Very large or very small results are printed in scientific notation (`1E+10`).

Integer variables (`%`) are converted to floating point for every calculation and back when stored: they are not faster. Their interest is memory: an integer array uses 2 bytes per element instead of 5. Assigning a value outside -32768…32767 to an integer variable gives `?ILLEGAL QUANTITY ERROR`; the fractional part is dropped.

BASIC V2 has no hexadecimal or binary notation: addresses are written in decimal (`POKE 53280,0`).

## Variable names {#variable-names}

A name starts with a letter, followed by letters or digits, then the optional suffix `%` or `$`. Only the **first two characters** are significant: `COUNT` and `CO` are the same variable. Longer names are allowed and make programs easier to read, but they hide collisions (`SCORE` and `SCREEN` are both `SC`).

A name must not contain a keyword, even inside: `TOTAL` contains `TO` and gives `?SYNTAX ERROR`, `FORM` contains `FOR`. The three types are independent: `A`, `A%` and `A$` are three different variables.

## Strings {#strings}

A string constant is written between double quotes: `"HELLO"`. Strings are joined with `+`:

```basic
10 N$="COMMODORE":M$=N$+" 64"
20 PRINT M$;LEN(M$)
```

[LEFT$](#left), [RIGHT$](#right) and [MID$](#mid) cut pieces, [LEN](#len) gives the length, [STR$](#str) and [VAL](#val) convert between numbers and strings, [ASC](#asc) and [CHR$](#chr) between characters and PETSCII codes. A string may hold any code from 0 to 255, including colour and cursor control codes; the double quote itself is obtained with `CHR$(34)`.

String values are stored at the top of BASIC memory. When that space is full, BASIC gathers the strings still in use (*garbage collection*), which can freeze a program for several seconds when many strings exist. [FRE](#fre) forces this collection.

## Arrays {#arrays}

An array is declared with [DIM](#dim), giving the highest index of each dimension. Indices start at 0, so `DIM A(10)` creates 11 elements:

```basic
10 DIM T(10),G$(5,5),C%(99)
20 FOR I=0 TO 10:T(I)=I*I:NEXT
```

An array used without DIM is created automatically with indices 0 to 10 in each dimension. An array can be dimensioned only once: a second DIM gives `?REDIM'D ARRAY ERROR` (until [CLR](#clr) or [RUN](#run)). An index outside the declared range gives `?BAD SUBSCRIPT ERROR`. The array `A()` and the simple variable `A` are distinct.

## Reserved variables {#reserved-variables}

Three names are reserved by the system and cannot be used for ordinary variables:

- **ST**: status of the last input/output operation (0 = no problem; 64 = end of file; other bits signal errors or a timeout). Read it right after each `GET#` or `INPUT#` on a file.
- **TI**: the jiffy clock, counting sixtieths of a second since power-on (read only).
- **TI$**: the same clock as a 6-character string `HHMMSS`. Assigning it sets the time: `TI$="120000"`.

The clock is driven by an interrupt and loses time during tape and disk operations. Names starting with `ST` or `TI` (`STOP`, `TIME`) clash with these variables or with keywords and should be avoided.
