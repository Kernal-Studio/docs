# Disks, tapes and cartridges {#media}

## Load a program {#load-program}

**Emulator ▸ Load a program…** opens PRG, D64, G64, T64, TAP and CRT files. For a disk or an archive, a list shows the programs: choose one, then **Run** or **Load without running**, which pauses at its first instruction.

Loading is sped up when a program is started this way.

## The disk drive {#disk-drive}

The commands of the drive are in **Emulator ▸ Drive 8** and in the toolbar.

![The commands of the disk drive](images/drive-menu.png)

- **Drive 8 switched on** turns the drive on or off. The emulation is faster when it is off. It needs the ROM of the 1541.
- **Insert a disk…** takes a D64 or G64 file.
- **Save the disk as…** writes what the programs have changed. G64 keeps the whole disk, D64 only its standard sectors.

The 1541 is emulated with its own processor, so fast loaders work. With a C16 or a Plus/4, the project settings also offer the 1551, a faster drive.

**Note:** what a program writes on a disk, a tape or a cartridge stays in the emulator until you save it. A sign in the toolbar tells that something is not saved.

## The datasette {#datasette}

**Emulator ▸ Datasette** inserts a tape (TAP or T64) or a blank one, and has the keys of the real machine: PLAY, RECORD, STOP, rewind, fast forward.

As on the real machine, the tape only moves when the computer starts the motor. To load by hand: type `LOAD`, then press PLAY. To save: type `SAVE"NAME"`, then press RECORD and PLAY, and keep the tape with **Save the tape as…**.

## Cartridges {#cartridges}

**Emulator ▸ Cartridge ▸ Plug a cartridge in…** takes a CRT file, for a C64 or a C128. The machine restarts.

| Kind | Notes |
|---|---|
| Standard 8K, 16K, Ultimax | |
| Magic Desk, Ocean, Simons' BASIC, Epyx FastLoad | |
| Freezers: Action Replay, Retro Replay, Nordic Power, Atomic Power, Final Cartridge I and III, KCS Power, Super Snapshot V5, Freeze Frame | **Freeze** interrupts the program and opens the menu of the cartridge; **Reset** restarts the machine and keeps its memory |
| EasyFlash | **Save the cartridge as…** keeps what was written in its memory |

**Freeze** and **Reset** are the two buttons of the real cartridge. They are in **Emulator ▸ Cartridge** and in the toolbar.

Super Snapshot V4, Final Cartridge Plus, Expert and Magic Formel are not supported.

The manual [C64 peripherals and file formats](peripherals#overview) details the drive, the tapes and these files.
