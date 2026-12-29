# Installation {#installation}

The packages are on the releases page of the project: `https://github.com/Kernal-Studio/kernal-studio/releases`.

## Linux {#install-linux}

Download the `.AppImage` file, make it executable, then open it:

```text
chmod +x kernal-studio-*.AppImage
```

It runs on Debian 12, Ubuntu 22.04, Fedora, RHEL 9 and later versions. If it does not start on a system without FUSE, run it with `--appimage-extract-and-run`.

### Applications menu {#applications-menu}

The first time, the AppImage offers to add itself to the applications menu, with its icon and its file types. The launcher then follows the AppImage when it is updated or moved. **File ▸ Settings… ▸ Applications menu** adds or removes it later.

The file manager can then open these files with Kernal Studio:

| Files | Opened in |
|---|---|
| `.prg` `.d64` `.g64` `.t64` `.tap` | the emulator |
| `.asm` `.bas` `.sprites` `.font` `.bitmap` `.music` `.sid` | the editor, in their project if they are in one |

Each file opens a new window of Kernal Studio. Cartridges (`.crt`) are not in the list, because security certificates have the same extension: open them with **Emulator ▸ Cartridge**.

## Windows {#install-windows}

Unpack the `.zip` and run `kernal-studio.exe`. The program is not signed, so Windows shows a warning at the first start: choose **More info**, then **Run anyway**.

## macOS {#install-macos}

Open the `.dmg` and drag Kernal Studio to Applications. The program is not signed: after the first attempt to open it, go to **System Settings ▸ Privacy & Security** and choose **Open Anyway**.

The function keys may need Fn. macOS keeps F11 (step into) for itself until that shortcut is turned off in **System Settings ▸ Keyboard**.

**Note:** the Windows and macOS packages have not been tried on real machines yet. Reports are welcome.

## Updates {#updates}

**Help ▸ About Kernal Studio** shows the version and looks for a newer one with **Check for updates**. **Update** downloads it and replaces the program, then **Restart Kernal Studio** starts it.

Tick **Check when the IDE starts** to be told of new versions. This asks GitHub at each start; nothing is checked otherwise.

A program built from the sources is updated from the sources.

## Where things are stored {#stored-files}

The settings, the editor themes and the downloaded manuals are in one folder:

| System | Folder |
|---|---|
| Linux | `~/.config/kernal-studio` |
| Windows | `%APPDATA%\kernal-studio` |
| macOS | `~/Library/Application Support/kernal-studio` |

The settings are in the file `c64.toml` of this folder. What belongs to a project is in the project itself: see [The .c64 folder](#c64-folder).
