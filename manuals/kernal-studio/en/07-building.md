# Building a program {#building}

**F7** builds the main file. **F5** builds it, then runs it. The files are saved first. The program is written in the `build` folder of the project, as a `.prg` file.

## Errors and warnings {#build-errors}

The **Compiler output** panel gives the result. Click a message to open the file at this line.

In the editor, the word at fault is underlined and the number of its line framed: red for an error, orange for a warning. Rest the pointer on either to read the message. A mark goes away as soon as its line changes; the others stay until the next build. A folded block shows the marks of its hidden lines.

![An unknown symbol, found by the assembler](images/build-errors.png)

**Assembler log** shows the full text written by the assembler.

## Assemblers {#assemblers}

| | KernalKompiler | KickAss | 64tass | ACME |
|---|---|---|---|---|
| Installation | included | Java and `KickAss.jar`, to be installed separately | the `64tass` program, to be installed separately | the `acme` program, to be installed separately |
| Offers | constants, labels, data, text, imports, conditions, illegal opcodes | the same, with macros, loops, scripts | macros, loops, functions, sections | macros, loops, zones, conditions |
| Syntax | that of KickAss | its own | that of Turbo Assembler | its own |

What KernalKompiler accepts is also valid for KickAss: a project can start with the first and move to the second without being rewritten. The [KernalKompiler manual](kernalkompiler#introduction) describes the whole language.

To use KickAss, give the location of `KickAss.jar` in **File ▸ Settings… ▸ Tools ▸ Assembler**, then choose it in the [project settings](#project-settings).

## 64tass {#tass}

Once 64tass is installed, choose it when creating the project or in the [project settings](#project-settings). If the system does not find it, give its location in **File ▸ Settings… ▸ Tools ▸ Assembler**; **Check the tools** shows its version. Version 1.60 is recommended.

The `.asm` files of the project are then read in its syntax: colours, folding, completion, help, definitions and exports of the editors. The sources already written are not translated.

```64tass
        .if NTSC
speed   .byte 60
        .else
speed   .byte 50
        .fi
```

- The names `PAL`, `NTSC`, `C64`, `C128`, `C16`, `PLUS4` and `TED` are true or false, following the project. A source that defines one of them itself does not build: remove its line.
- **Case-sensitive names**, in the project settings, makes `Loop` and `LOOP` two names. Instructions and directives must then be in lower case.
- To stop in a macro, set the breakpoint inside it: the line that calls it holds no code of its own.

The [64tass directives](64tass-directives#home) are described in their own manual.

## ACME {#acme}

Once ACME is installed, choose it when creating the project or in the [project settings](#project-settings). If the system does not find it, give its location in **File ▸ Settings… ▸ Tools ▸ Assembler**; **Check the tools** shows its version. Version 0.97 is recommended.

The `.a` and `.asm` files of the project are then read in its syntax: colours, folding, completion, help, definitions and exports of the editors. The sources already written are not translated.

```acme
!ifdef NTSC {
speed   !byte 60
} else {
speed   !byte 50
}
```

- `PAL` or `NTSC`, and the name of the computer (`C64`, `C128`, `C16`, `PLUS4`, `TED`), are defined following the project; the others do not exist. Test them with `!ifdef`, not with `!if`.
- The project chooses the name and the format of the program: a `!to` line has no effect.
- Every path starts from the folder of the main file, even in a source of another folder.
- An old source is refused, or gives other bytes? In the project settings, choose under **Sources written for** the version of ACME it was written for.
- To stop in a macro, set the breakpoint inside it: the line that calls it holds no code of its own. In a loop, set it on the line of the closing brace, which holds all the code of the loop.
- In a `!pseudopc` block, breakpoints follow the address where the code runs. If this address uses a local name, such as `.there`, they are not possible there, and a warning says so.
- The debugger knows the global names, not the local ones (`.name`, `@name`).
- ACME gives the line of an error, not the place in the line.

The [ACME pseudo opcodes](acme-directives#home) are described in their own manual.

## Using drawings and music {#using-assets}

The editors of sprites, fonts, pictures and music write a source next to the drawing. Import it where its data must go:

```asm
* = $3000 "Sprites"
#import "assets/ship.sprites.asm"
```

The **Copy the import line** button of these editors gives the line to paste, in the syntax of the assembler of the project.

## BASIC {#building-basic}

A BASIC program is typed as plain text, one numbered line after the other. Control codes have readable names: `{CLR}`, `{DOWN}`, `{F1}`. The dialect is that of the computer of the project: V2, 7.0 or 3.5.

The program is checked before it runs: syntax, types, missing lines, numbers out of range, and traps such as a keyword hidden in the name of a variable.

![The name SCORE contains the keyword OR](images/basic-check.png)

The [BASIC V2 manual](basic-v2#introduction) describes the language.

## Distributing a program {#distributing}

The PRG file runs on any emulator. In the project settings, the boxes of **Also create, next to the PRG** add to each build:

| File | Machines | On the machine |
|---|---|---|
| Disk (D64) | all | `LOAD"*",8,1` then `RUN` |
| Tape (TAP) | all | `LOAD` then `RUN` |
| Cartridge (CRT) | C64 | starts by itself |

The Compiler output repeats the commands to type. When a file cannot be made, a warning says why, and the program is built all the same.
