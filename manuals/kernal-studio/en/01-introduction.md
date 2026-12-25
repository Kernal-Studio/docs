# Introduction {#introduction}

Kernal Studio is a desktop application for making programs for the Commodore 64, Commodore 128, Commodore 16 and Plus/4. Write a program in assembly or in BASIC, draw its graphics, compose its music, run it and debug it, all in one window.

![The main window: files on the left, the source in the middle, the C64 screen and its processor on the right](images/main-window.png)

## What it does {#what-it-does}

| Task | Chapter |
|---|---|
| Create a project and find its files | [Projects and files](#projects) |
| Write assembly or BASIC | [The code editor](#editor) |
| Turn the source into a program | [Building a program](#building) |
| Try it on an emulated machine | [The emulator](#emulator) |
| Use disks, tapes and cartridges | [Disks, tapes and cartridges](#media) |
| Go back in time, record the screen | [Snapshots, rewind and recording](#snapshots) |
| Find out why it does not work | [The debugger](#debugger) |
| Draw sprites, characters and pictures | [Sprites, fonts and pictures](#graphics) |
| Compose a tune and sound effects | [Music](#music) |
| Keep the history of a project | [Git](#git) |

An assembler is included: nothing else has to be installed to build a program. Only the ROMs of the machines are missing, for legal reasons: see [First steps](#first-steps).

## What the emulator is for {#emulator-purpose}

The emulator is there to test the programs you write. It was generated entirely by AI, and adjusted by comparing its results with those of VICE, the reference emulator for Commodore machines. To play games or to use a Commodore every day, use VICE, and please support its team.

## Conventions of this manual {#conventions}

- **File ▸ Settings…** means: open the File menu, then choose Settings.
- Shortcuts are those of Linux and Windows. On macOS, Cmd replaces Ctrl, except in Ctrl+Space and Ctrl+Tab.
- Numbers starting with `$` are hexadecimal, those starting with `%` are binary.
- "The C64" often stands for any of the four machines. What is specific to one of them is said.

The pictures show Star Drift, a small C64 program written for this manual: a title picture, a ship moved with the joystick, and a tune.
