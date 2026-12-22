# KernalKompiler and KickAss {#kickass}

## What is missing {#missing}

KernalKompiler refuses what it does not know, with a message that names it. The program can often be written another way:

| KickAss | With KernalKompiler |
|---|---|
| `BasicUpstart2(start)` | the BASIC line of [the first program](#first-program) |
| `.macro`, `.pseudocommand` | a routine called with `jsr`, or the code written again |
| `.for`, `.while`, `.var`, `.eval` | lines written one by one, values listed in `.byte` |
| `.if` | [`#if`](#preprocessor), with symbols instead of values |
| `#importif`, `#importonce` | an `#import` inside an `#if`; a file imported once |
| `!loop:` and `!loop-` | a named label: `loop:` |
| `{ }`, `.namespace` | longer names: `screen_clear` |
| `.fill 256, i` | a table of values in `.byte` |
| `BLACK`, `WHITE`… | `.const BLACK = 0` |
| `lda.z`, `lda.a` | none: the form is chosen [automatically](#zero-page) |
| `.by`, `.wo`, `.te`, `.dword` | `.byte`, `.word`, `.text` |
| `.segment`, `.pseudopc` | none |
| `.import source`, `.import text` | `#import`, `.text` |

## Stricter than KickAss {#stricter}

Some programs accepted by KickAss are refused here, because the result would surprise:

- values that are too large: KickAss keeps the low byte of `lda #300`, KernalKompiler reports it;
- division by zero;
- accented letters in a text;
- an `#if` closed in another file, an empty condition, and `==` or `!=` in a condition.

This never makes a difference in the other direction: what KernalKompiler accepts, KickAss accepts with the same result.

## Moving to KickAss {#moving-to-kickass}

When macros or loops become necessary, the same sources can be given to KickAss: nothing has to be rewritten, and the bytes produced are the same. The KickAss features can then be added little by little.

Going back is possible as long as none of them is used.

## Limits {#limits}

- One program at a time, from a single main file.
- A block cannot be assembled for another address than its own.
- Expressions are limited to 1000 operators and 64 levels of parentheses.
