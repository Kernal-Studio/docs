# First steps {#first-steps}

From the first start to a running program, in four steps.

![The welcome screen](images/welcome.png)

## Give the ROMs {#roms}

The emulator needs the ROMs of the machine: the programs that Commodore put in its chips. They are copyrighted and are not supplied. Use those of a machine you own.

Open **File ▸ Settings…** (Ctrl+,), then **Emulator ▸ C64 ROMs**. Choose each file with the **…** button. A green line confirms that the ROM is the right one; a message says what is wrong otherwise.

![The settings page of the C64 ROMs](images/settings-roms.png)

| Machine | Page | Files |
|---|---|---|
| C64 | C64 ROMs | KERNAL, BASIC and CHARGEN; 1541 for the disk drive (optional) |
| C128 | C128 ROMs | those of the C128, for C128 projects only |
| C16, Plus/4 | C16 and Plus/4 ROMs | KERNAL and BASIC; the built-in programs and the 1551 drive are optional |

The machine restarts when the settings are applied.

## Create a project {#create-project}

Choose **New project…** on the welcome screen or in the File menu. Give a name, the folder that will contain it, and the type: **Assembly** or **BASIC**.

![The new project window](images/new-project.png)

For assembly, keep **KernalKompiler**, the included assembler. [Building a program](#assemblers) explains when to choose KickAss, 64tass or ACME instead.

The project starts with a small program, ready to run.

## Build and run {#first-run}

Press **F5**. The program is built, the machine starts and the program runs in the **C64 screen** panel.

![Star Drift, just built and started](images/first-run.png)

Click the screen to give the keyboard to the C64. Click anywhere else to take it back. Shift+F8 stops the machine.

If the build fails, the **Compiler output** panel says where: click a message to go to its line.

## Get the manuals {#get-manuals}

Open **File ▸ Settings… ▸ Tools ▸ Documentation**, choose **Show the available documentation**, then **Select the missing documents** and **Download**. The manuals are free. They give the help shown when the pointer rests on an instruction, the names of the addresses in the memory view, and the pages opened by F1.

## Try the example {#example}

The Star Drift project is at `https://github.com/Kernal-Studio/demo-project`: choose **Code**, then **Download ZIP**, unpack it, and open its folder with **File ▸ Open project…**. Its source uses most of what this manual describes: sprites, a font, a picture, a tune, folding regions.
