# Snapshots, rewind and recording {#snapshots}

## Rewind {#rewind}

Hold **Ctrl+Shift+Backspace**: the machine goes back in time, up to 10 seconds. Release the keys: it goes on from there. This is handy to see again what came just before a fault.

## Quick slots {#quick-slots}

| Keys | Action |
|---|---|
| Shift+F12 | saves the whole machine in the current slot |
| F12 | restores it |
| Ctrl+Shift+0 to 9 | chooses the current slot |

The slots are kept with the project.

## The Snapshots panel {#snapshots-panel}

The panel lists the snapshots of the project with their picture. Type a name, then **Take a snapshot**. **Restore** brings the machine back to that instant, for example just before the level being worked on.

![A snapshot named by hand](images/snapshots.png)

**Emulator ▸ Snapshots** also saves and loads files. The VICE format (`.vsf`) can be read and written for the C64: disks, tapes and cartridges are not included in it.

A snapshot holds the machine, its disk and its tape. It does not hold the ROMs, nor the program of a cartridge: plug the cartridge in before restoring.

## Pictures and videos {#recording}

**Save a PNG screenshot…**, above the screen, writes the current picture. The arrow beside it, or **Emulator ▸ Record a video**, records the screen in one of three formats:

| Format | Use |
|---|---|
| MP4 with sound, 768 × 544 | To share: it plays everywhere, and the file is small |
| MP4 with sound, 1536 × 1088 | The same, sharper on a large screen |
| Animated GIF without sound, 384 × 272 | For a page that accepts only pictures |

The sizes are those of PAL; they differ a little on NTSC. The recording goes on until **Stop the video recording**, in the same menu, or the button above the screen. Pausing the machine pauses it. The sound is recorded even when it is muted in the IDE, but not while the machine runs at full speed: the video is then silent.
