# Troubleshooting {#troubleshooting}

## The machine does not start {#problem-roms}

The ROMs are missing or wrong. Open **File ▸ Settings… ▸ Emulator** and look at the message under each file: see [Give the ROMs](#roms). A C128, C16 or Plus/4 project needs the ROMs of its machine.

## The shortcuts no longer work {#problem-shortcuts}

The keyboard is connected to the emulated machine. Click outside its screen.

## The arrows do not move the cursor of the C64 {#problem-arrows}

They control the joystick. Choose **none** in the **Joystick** list above the screen.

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

## A program works in VICE but not here {#problem-emulation}

The emulator can be wrong. Please report it, with the smallest program that shows the difference.

## Report a problem {#report}

Problems are reported at `https://github.com/Kernal-Studio/kernal-studio/issues`. Give the system, the version (**Help ▸ About Kernal Studio**) and the steps that lead to the problem. Please do not attach ROMs or copyrighted programs.
