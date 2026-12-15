# Error messages {#errors}

When BASIC meets a problem it stops the program and prints a message of the form `?NAME ERROR IN line` (without `IN line` in direct mode), then `READY.`. The variables are kept, so their values can be examined; [CONT](#cont) cannot resume after an error.

## Error table {#error-table}

| Message | Meaning |
|---|---|
| `?BAD SUBSCRIPT` | array index outside the declared range, or wrong number of dimensions |
| `BREAK IN line` | not an error: program stopped by RUN/STOP or [STOP](#stop) |
| `?CAN'T CONTINUE` | [CONT](#cont) used after an error, after editing the program or when no program was stopped |
| `?DEVICE NOT PRESENT` | the device did not answer on the serial bus |
| `?DIVISION BY ZERO` | division by 0 |
| `?EXTRA IGNORED` | not an error: INPUT received more values than variables (see below) |
| `?FILE DATA` | `INPUT#` read a string where a number was expected |
| `?FILE NOT FOUND` | the named file does not exist on the disk or tape |
| `?FILE NOT OPEN` | file operation on a logical file number that was not opened |
| `?FILE OPEN` | OPEN with a logical file number already in use |
| `?FORMULA TOO COMPLEX` | string expression needing too many intermediate strings |
| `?ILLEGAL DEVICE NUMBER` | operation not possible on that device (for example LOAD from the screen) |
| `?ILLEGAL DIRECT` | statement allowed only in a program (INPUT, GET, DEF) |
| `?ILLEGAL QUANTITY` | argument out of range (POKE value above 255, negative SQR, CHR$ above 255…) |
| `?LOAD` | error while loading (usually a bad tape) |
| `?MISSING FILE NAME` | a file name is required (disk operations) |
| `?NEXT WITHOUT FOR` | NEXT with no matching open FOR loop |
| `?NOT INPUT FILE` | reading from a file opened for writing |
| `?NOT OUTPUT FILE` | writing to a file opened for reading |
| `?OUT OF DATA` | READ found no more DATA items |
| `?OUT OF MEMORY` | program and variables fill memory, or too many nested FOR, GOSUB or parentheses |
| `?OVERFLOW` | number larger than about 1.7E38 |
| `?REDIM'D ARRAY` | DIM of an array that already exists (perhaps created automatically) |
| `?RETURN WITHOUT GOSUB` | RETURN with no pending GOSUB |
| `?STRING TOO LONG` | string longer than 255 characters |
| `?SYNTAX` | statement not understood: misspelling, missing parenthesis, keyword inside a name… |
| `?TOO MANY FILES` | more than 10 files open |
| `?TYPE MISMATCH` | number given where a string is expected, or the reverse |
| `?UNDEF'D FUNCTION` | FN called before its DEF was executed |
| `?UNDEF'D STATEMENT` | GOTO, GOSUB, RUN or THEN to a line that does not exist |
| `?VERIFY` | the file differs from the program in memory |

## INPUT messages {#input-messages}

[INPUT](#input) does not stop the program for a typing mistake; it prints a warning instead:

- `?REDO FROM START`: a number was expected and the answer is not one. The question is asked again.
- `?EXTRA IGNORED`: more values were typed than there are variables; the extra ones are dropped.
- `??`: fewer values were typed than variables; INPUT asks for the remaining ones.

With `INPUT#` on a file, a wrong value gives `?FILE DATA ERROR` instead.
