# The debugger {#debugger}

The debugger stops the program where you want and shows the state of the machine. It works in assembly and in BASIC.

![Stopped at a breakpoint: source, screen, processor, memory and watches](images/debugger.png)

## Step by step {#stepping}

| Command | Keys | Effect |
|---|---|---|
| Step into | F11 | one instruction, entering subroutines |
| Step over | F10 | one instruction; a subroutine is run in one go |
| Step out | Shift+F11 | runs until the subroutine returns |
| Run to cursor | Ctrl+F10 | runs until the line of the cursor |
| Set next statement | Ctrl+Shift+F10 | continues from the line of the cursor, without running what lies between (assembly) |
| Run | F8 | resumes |

The editor follows the program: the line about to be executed is highlighted.

## Breakpoints {#breakpoints}

Click in the margin of the editor, or press **F9**, to stop on a line. Click a line of the **Disassembly** panel to stop on an address.

The **Breakpoints** panel lists them all, and adds breakpoints on the memory: give an address (`$D020`), a range (`$0400-$07E7`) or a label, then choose **write**, **read** or **read or write**.

![The Breakpoints panel, between the stack and the screen](images/breakpoints.png)

Each breakpoint accepts:

- a **condition**: the program stops only if it is true;
- **from hit**: the number of the first pass that stops. The passes are counted.

Breakpoints are kept with the project.

### Conditions {#conditions}

| Written | Means |
|---|---|
| `x == 5` | register X is 5; also A, Y, SP, PC, P |
| `z == 1` | flag Z is set; also C, I, D, V, N |
| `[counter] >= 3` | the byte at the label `counter` |
| `w[ptr] == $0400` | the word (two bytes) at the label `ptr` |
| `a == 7 && [$d012] > 100` | both |

Accepted operators: `==`, `!=`, `<`, `<=`, `>`, `>=`, `&&`, `||`, `!`, `+`, `-`, `&`, `^` and the vertical bar.

## Watches {#watches}

The **Watches** panel follows values while the program runs.

| Typed | Shows |
|---|---|
| `counter` or `$0830` | the byte at this address |
| `ptr,w` | the word at this address |
| `table,8` | 8 bytes (16 at most) |
| `[ptr] + 1` | the result of an expression |

## Memory {#memory}

The **Memory** panel shows the memory as the processor sees it (**CPU view**) or the RAM itself, even under the ROMs (**RAM**). Bytes that change are highlighted. While the program is paused, click a byte to change it. A right-click on a byte sets a breakpoint on it.

On the C64 and C128, **Zones** colours the parts of the memory and explains the known addresses when the pointer rests on them.

**Go to** accepts an address, a label, or a label and an offset (`table+8`).

## Processor, disassembly, stack {#processor}

- **6510 CPU**: registers and flags, which can be changed while paused, with the line and the cycle of the raster.
- **Disassembly**: the instructions in memory, with the labels of the program.
- **Stack**: the bytes on the stack.
- **Execution history**: the last 1,000 instructions run while this panel is open. It tells how the program got there.
- **Processor port and banking**: which ROMs are visible.

## Picture {#debug-picture}

**Show the beam position**, above the screen, shows the whole picture with its hidden borders, and the place of the electron beam when the program is paused. Above the beam is the picture being drawn; below it, the previous one.

![The position of the beam when the program stopped](images/beam.png)

The **VIC-II memory** panel shows the sprites, the characters, the bitmap and the screen that the video chip uses at this moment. A sprite missing on the screen but present there is only at the wrong place, or behind something.

![The sprites used by the VIC-II](images/vic-memory.png)

## Sound {#debug-sound}

The **SID voices** panel shows, for each voice, its note, its waveform, its envelope and an oscilloscope.

![Two of the three voices of the SID](images/sid-voices.png)

## BASIC {#debug-basic}

Breakpoints and steps go line by line. Watches accept variables and expressions: `SC`, `A$`, `T(3)`, `G*2`, `PEEK(828)`. Conditions too: `I=5`, `A$="YES"`.

![A BASIC program stopped at line 60, with three watches](images/basic-debugger.png)

## The program of the disk drive {#debug-drive}

The 1541 is a computer of its own. When the drive is on, three panels show its processor, its disassembly and its memory. Click a line of the disassembly to stop there; Ctrl+Shift+F11 and Ctrl+Shift+F9 step into and over in the drive.

![The panels of the 1541](images/drive-debugger.png)

## The calculator {#calculator}

**F6** opens a calculator that shows a value in hexadecimal, decimal, octal and binary at once, in 8 to 64 bits, signed or not. Click a bit to flip it. The copy buttons give the value as it is written in a source.

![The calculator](images/calculator.png)
