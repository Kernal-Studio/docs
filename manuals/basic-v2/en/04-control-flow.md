# Control flow {#control-flow}

A program runs line after line, in order of line numbers, and statement after statement within a line. The statements below change that order.

## Conditions {#conditions}

[IF](#if) evaluates an expression; if it is non-zero (true), the rest of the line is executed, otherwise BASIC goes straight to the next **line**:

```basic
10 INPUT "AGE";A
20 IF A<18 THEN PRINT "MINOR":GOTO 40
30 PRINT "ADULT"
40 END
```

Every statement after `THEN` on the same line depends on the condition. `IF A THEN 100` and `IF A GOTO 100` both jump to line 100. There is no ELSE: the usual pattern is to jump over the alternative, as above.

## Loops {#loops}

[FOR](#for) and [NEXT](#next) repeat a block with a counter:

```basic
10 FOR I=1 TO 10 STEP 2
20 PRINT I;
30 NEXT I
```

- The counter must be a simple floating-point variable (not an integer `%` and not an array element).
- [STEP](#step) is optional (1 by default) and may be negative or fractional.
- The test is made at NEXT, so the body is always executed at least once, even with `FOR I=1 TO 0`.
- `NEXT` alone closes the innermost loop; `NEXT J,I` closes two nested loops at once.
- Starting a FOR on a variable that already has an open loop discards that loop and every loop opened inside it.

Leaving a loop early with GOTO is allowed but leaves its entry on the stack; it is freed when a new FOR uses the same variable. Loops without a counter are written with IF and GOTO.

## Jumps and subroutines {#jumps-and-subroutines}

[GOTO](#goto) continues at the given line. [GOSUB](#gosub) does the same but remembers where it came from; [RETURN](#return) goes back to the statement after the GOSUB:

```basic
10 FOR I=1 TO 3:GOSUB 100:NEXT
20 END
100 PRINT "LINE";I
110 RETURN
```

The target must be a constant line number; a missing line gives `?UNDEF'D STATEMENT ERROR`. To find a line, BASIC searches from the start of the program (or from the current line when the target is further down), so frequently called subroutines are faster near the beginning.

FOR loops and GOSUB calls share the processor stack: deep nesting ends in `?OUT OF MEMORY ERROR`. RETURN without a pending GOSUB gives `?RETURN WITHOUT GOSUB ERROR`.

## Computed jumps {#computed-jumps}

[ON](#on) chooses a target from a list according to a value:

```basic
10 GET K$:IF K$="" THEN 10
20 ON VAL(K$) GOSUB 100,200,300
30 GOTO 10
```

The value is truncated to an integer; 1 selects the first line, 2 the second, and so on. If it is 0 or larger than the number of lines, the statement does nothing and the program continues. A negative value, or one above 255, gives `?ILLEGAL QUANTITY ERROR`.

## Stopping and resuming {#stopping-and-resuming}

[END](#end) stops the program silently; [STOP](#stop) stops it with `BREAK IN line`. Pressing RUN/STOP has the same effect as STOP. After a stop, variables can be examined or changed in direct mode, and [CONT](#cont) resumes execution where it stopped, as long as the program has not been edited.

The program also stops on any error. [RUN](#run) restarts it from the beginning, after clearing all variables; `GOTO line` in direct mode restarts it from a given line while keeping the variables.
