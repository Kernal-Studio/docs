# Error messages {#errors}

Every error gives the file, the line and the column. KernalKompiler reports all the errors it finds, not just the first one; start with the top one, which sometimes explains the following ones.

## Writing {#errors-syntax}

| Message | Cause and remedy |
|---|---|
| Instructions are written in lower case | write `lda` instead of `LDA` |
| Unknown instruction | typing error, or a label without its colon |
| To define a name, write .const | `width = 40` is written `.const width = 40` |
| A space is missing before the operand | write `lda #1` instead of `lda#1` |
| a comment starts with //, ';' separates two instructions | the comment was written after a `;` |
| Incomplete line: a value is missing | an operator or a comma with nothing after it |
| Text not closed, Comment not closed | the closing `"` or `*/` is missing |
| is not handled by KernalKompiler | the directive exists in KickAss only: see [What is missing](#missing) |

## Names {#errors-names}

| Message | Cause and remedy |
|---|---|
| Unknown symbol | the name is not defined, or its case differs |
| Unknown symbol 'a': for the accumulator, write the instruction alone | write `asl` instead of `asl a` |
| is already defined | two labels have the same name; the message gives the place of the first one |
| The constant is used before its definition | move the `.const` up |
| is defined from itself | two definitions wait for each other |
| This value must only use names defined above | an address or a size (`* =`, `.align`, `.fill`) cannot depend on what follows |

## Values and addresses {#errors-values}

| Message | Cause and remedy |
|---|---|
| Value out of range | the value does not fit in the place: see [Allowed values](#ranges) |
| needs an operand, takes no operand | `lda` alone, or `inx` followed by something |
| does not have this addressing mode | the instruction exists, but not in this form: see [Addressing modes](#addressing-modes) |
| only accepts a zero page address here | this form only exists below $100 |
| Branch too far | the target is more than 127 bytes away: see [Branches](#branches) |
| The code placed at … overlaps the block … | two `* =` share addresses: move one of them |
| The program goes beyond $FFFF | the end of the memory is reached |
| The program is empty | no instruction or data in the main file |

## Preprocessor {#errors-preprocessor}

| Message | Cause and remedy |
|---|---|
| #endif without #if, #else without #if, #elif without #if | a directive left alone: an `#if` is missing above, or it is in another file |
| #if without #endif in this file | the `#endif` is missing; an `#if` ends in its own file |
| #else after #else, #elif after #else | `#else` is the last branch of an `#if` |
| A condition is missing after #if | write a symbol: `#if NTSC` |
| Name of a preprocessor symbol expected | a condition is made of names, `!`, `&&`, `\|\|` and parentheses only |
| must be at the start of its line | a directive cannot follow a label or an instruction |
| Write the preprocessor directive without a space after '#' | write `#if` instead of `# if` |
| Unknown preprocessor directive | typing error, also checked in the lines left out |

## It builds, but it does not work {#errors-runtime}

The assembler checks the writing, not the intention. The most common causes:

- a missing `#`: `lda 0` reads the address 0;
- a routine without `rts`: the processor goes on and executes whatever follows, data included;
- an `#import` in the middle of the code: what it contains is executed on the way;
- the wrong [encoding](#encoding) for a text;
- a jump through an address at the end of a page: `jmp ($12ff)` reads its second byte at $1200. It is a bug of the processor.

Reading the program instruction by instruction, with the value of A, X and Y noted at each line, is often enough to find the cause.
