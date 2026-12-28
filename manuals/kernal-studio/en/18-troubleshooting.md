# Troubleshooting {#troubleshooting}

## The machine does not start {#problem-roms}

The ROMs are missing or wrong. Open **File ▸ Settings… ▸ Emulator** and look at the message under each file: see [Give the ROMs](#roms). A C128, C16 or Plus/4 project needs the ROMs of its machine.

## The shortcuts no longer work {#problem-shortcuts}

The keyboard is connected to the emulated machine. Click outside its screen.

## The arrows do not move the cursor of the C64 {#problem-arrows}

They move it when BASIC waits for a line. While a program runs, they control the joystick: choose **none** in the **Joystick** list above the screen.

## The joystick does nothing {#problem-joystick}

Click the screen first. Then try the other port: most games use port 2, some use port 1.

## There is no sound {#problem-sound}

Look at **Sound muted** and **Volume** in the Emulator menu, and at the volume of the computer.

## A program cannot find its files on the disk {#problem-disk}

The drive must be on and the disk inserted: see [The disk drive](#disk-drive). The drive needs its own ROM.

## There is no help on hover {#problem-hover}

The manuals are not installed: see [Get the manuals](#get-manuals).

## KickAss is not found {#problem-kickass}

Give the location of `KickAss.jar` in **File ▸ Settings… ▸ Tools ▸ Assembler**, and of Java if it is not found by itself. **Check the tools** says what is missing. Without KickAss, choose KernalKompiler in the [project settings](#project-settings).

## 64tass is not found {#problem-tass}

Install it, then give its location in **File ▸ Settings… ▸ Tools ▸ Assembler** if the system does not find it by itself.

## ACME is not found {#problem-acme}

Install it, then give its location in **File ▸ Settings… ▸ Tools ▸ Assembler** if the system does not find it by itself.

## A program works in VICE but not here {#problem-emulation}

The emulator can be wrong. Please report it, with the smallest program that shows the difference.

## Kernal Studio stopped unexpectedly {#problem-crash}

Unsaved changes are kept apart every two seconds. After a crash or a power cut, they are offered when the project is next opened:

| Choice | Effect |
|---|---|
| **Restore** | Opens the files with their changes, not saved yet. Ctrl+Z goes back to the file on disk |
| **Discard the changes** | Forgets them for good |
| **Later** | Asks again at the next opening of the project |

If a file changed on disk since, a bar asks which version to keep: see [Files changed by another program](#changed-files).

A crash also leaves a report. **Copy the last crash report**, in **Help ▸ About Kernal Studio**, copies it to paste it in a message. Nothing is sent by itself.

## The emulator stopped because of an internal error {#problem-emulator-crash}

Only the emulator crashed: a bar under the toolbar says so, and files can still be edited and saved. The panels keep the last state of the machine.

| Button | Effect |
|---|---|
| **Start a new machine** | A stopped machine, with the same settings and breakpoints. The program in memory, the disk, the tape and the cartridge are lost, with their changes not saved |
| **Copy the last crash report** | Copies the report, to paste it in a message |

Without a project, the [quick slots](#quick-slots) are lost too.

## Report a problem {#report}

Problems are reported at `https://github.com/Kernal-Studio/kernal-studio/issues`. Give the system, the version (**Help ▸ About Kernal Studio**), the steps that lead to the problem and, after a crash, its [report](#problem-crash). Please do not attach ROMs or copyrighted programs.
