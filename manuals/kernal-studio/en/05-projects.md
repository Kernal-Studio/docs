# Projects and files {#projects}

A project is a folder. Any folder can be opened with **File ▸ Open project…** (Ctrl+O), even one made with another tool. The last project comes back at the next start, and **File ▸ Recent projects** lists the previous ones.

## The Files panel {#files-panel}

The panel shows the files of the project. A right-click on a file or a folder offers what can be done with it: open, rename, delete, create a file or a folder. Files are moved by dragging them.

- **Renaming or moving** a file updates the imports of the sources that use it.
- **Deleting** moves to the trash of the system: nothing is lost by a slip.
- The files exported from a drawing or a tune are grouped under it.

The **main file** is the one that is built. To change it, right-click a source and choose **Set as main file**.

## New files {#new-files}

**File ▸ New file…** (Ctrl+N) offers the kinds of files that the IDE can edit: BASIC, Assembly, Sprites, Font, Bitmap and Music. **Other file…** creates any text file.

## Project settings {#project-settings}

**Project ▸ Project settings…** chooses what the program is made for.

![The settings of a project](images/project-settings.png)

| Setting | Use |
|---|---|
| Main file | the source given to the assembler |
| Assembler | KernalKompiler, KickAss, 64tass or ACME: see [Assemblers](#assemblers) |
| Also create | a disk, a tape or a cartridge: see [Distributing a program](#distributing) |
| Computer | C64, C128, C16 or Plus/4, with the memory of the C16 and the type of disk drive |
| Video standard | PAL (Europe, 50 pictures per second) or NTSC (America, 60) |
| SID model | 6581 (first C64) or 8580 (C64C): they do not sound the same |

**Default** follows the choice made for all projects in **File ▸ Settings… ▸ Emulator ▸ Machine**.

## The .c64 folder {#c64-folder}

The settings of a project are in its `.c64` folder, one text file per subject. Share it with the project: whoever opens it gets the same machine and the same assembler. Breakpoints, folded blocks and open tabs are personal, and are left out of Git.

## Files changed by another program {#changed-files}

A file changed elsewhere is noticed within a second. If it has no unsaved change, it is reloaded, and Ctrl+Z goes back. Otherwise a bar asks which version to keep: **Reload** or **Keep the editor version**.
