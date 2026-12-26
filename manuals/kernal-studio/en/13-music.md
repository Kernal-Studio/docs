# Music {#music}

A `.music` file is a tune for the three voices of the SID, written in a tracker: time goes from top to bottom, each voice has its column.

![The music editor: the order on the left, the patterns in the middle, the instruments on the right](images/music.png)

## How a tune is made {#music-structure}

- A **pattern** is a list of rows for one voice. A row holds a note, an instrument and a command, for example `C-4 01 37F`.
- The **order** lists the positions: each one names the pattern played by each voice. The same pattern can be used many times; changing it changes it everywhere.
- A file holds up to 16 **songs**, which share their patterns and their instruments.

## Entering notes {#music-notes}

The keyboard of the PC is a piano: the row of Z gives an octave, the row of Q the next one. The note is heard, and the cursor goes down by the number of rows given by **Step**.

| Keys | Action |
|---|---|
| Space | play from the selected position, stop |
| 1 | end of the note |
| Delete | clear |
| Insert, Backspace | shift the rows |
| Ctrl+Up, Ctrl+Down | octave of the keyboard |
| Shift+arrows | select a block |
| Ctrl+Z, Ctrl+Y | undo, redo |
| Ctrl+C, Ctrl+X, Ctrl+V | copy, cut, paste the block or the pattern |
| Ctrl+Shift+Up, Ctrl+Shift+Down | transpose the block by a semitone |
| Ctrl+Shift+Page Up, Ctrl+Shift+Page Down | transpose by an octave |

Click the title of a voice to mute it. The tune can be changed while it plays.

## Commands {#music-commands}

| Command | Effect |
|---|---|
| `1xx`, `2xx` | slide up, slide down |
| `3xx` | glide to the note |
| `5xx` | attack and decay |
| `6xx` | sustain and release |
| `Cxx` | cutoff of the filter |
| `D0x` | volume |
| `Fxx` | speed, in pictures per row (03 to 3F) |

## Instruments {#music-instruments}

An instrument has an envelope (attack, decay, sustain, release), one or more waveforms, a pulse width, a vibrato and a filter. Its waveforms are read one line per picture: one line gives a steady sound, several give arpeggios and drums. Six instruments are ready to use. **Try** plays a C.

The [SID manual](sid#overview) explains these settings.

## Sound effects {#sound-effects}

The **Sound effects** tab makes short sounds from an instrument, a note and a length. In the game, an effect replaces voice 3 for its duration, and the music goes on.

## In the program {#music-in-program}

The export contains the tune and its player. For a file named `theme.music`:

```asm
    lda #0              // first song
    jsr theme_init

// then, once per picture:
    jsr theme_play

// sound effect number 2:
    lda #2
    jsr theme_sfx
```

The music is written for PAL or NTSC. **Adapt to the machine**, in the settings of the music, keeps the pitch and the tempo on the other standard.

## SID files {#sid-files}

**Export .sid…** makes a file for the SID players, with all the songs. A `.sid` file of the project opens in a tab and can be listened to; if it was made by Kernal Studio, **Open as a music** makes it editable again. Files that use their own interrupt cannot be played.
