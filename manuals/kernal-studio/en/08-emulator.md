# The emulator {#emulator}

The **C64 screen** panel shows the emulated machine. Its name follows the computer of the project: C128 screen, C16 screen, Plus/4 screen.

| Command | Keys | Effect |
|---|---|---|
| Build and run | F5 | builds the project and starts it |
| Run / Pause | F8 | starts the machine, pauses it, resumes |
| Stop | Shift+F8 | stops and resets the machine |
| Reset | | restarts the machine, as when it is switched on |

## Keyboard {#keyboard}

Click the screen to connect the keyboard: a coloured frame shows it. The shortcuts of the IDE are then off, except the steps, the snapshots, the rewind and the full screen. Click outside the screen to get them back.

| PC | C64 |
|---|---|
| Escape | RUN/STOP |
| Page Up | RESTORE |
| Tab | CTRL |
| Ctrl | C= |
| Home | CLR/HOME |
| Backspace, Delete | INST/DEL |

On a C128, C16 or Plus/4, F9 is ESC and End is HELP. On a C128, Alt is ALT and Page Down is NO SCROLL.

Two ways of typing are offered in **File ▸ Settings… ▸ Emulator ▸ Keyboard**:

- **By character**: each key types what is printed on it, whatever the layout of the PC keyboard. This suits text.
- **By position**: each key is the one at the same place on the C64. This suits games.

**Add a key…** on the same page gives any C64 key to a PC key.

The panel **C64 keyboard** draws the keyboard of the machine, with its graphic symbols. A click on SHIFT, C= or CTRL holds it for the next key; a double click locks it.

![The on-screen keyboard of the C64](images/keyboard.png)

## Full screen and CRT effect {#crt}

**View ▸ Emulated screen in full screen** (Ctrl+Shift+M) shows only the picture of the machine, which then has the keyboard, Escape included. The same keys go back to the IDE, as does the button that appears at the top when the mouse moves. A program that stops on a breakpoint brings the IDE back too. On a C128, a second button shows the other screen, 40 or 80 columns.

The picture has the proportions it had on a television set, where the pixels were not square: on a C64, slightly narrower than high in PAL, and more so in NTSC. A C64 PAL picture fills a 4:3 monitor.

The CRT effect gives the screen the look of a tube monitor. It is off at first: tick **Show the CRT effect** in **File ▸ Settings… ▸ Emulator ▸ Screen**. The sliders set the scanlines, the width of the beam, the curvature and the color bleed; the screen behind the window follows them at once.

![The settings of the CRT effect](images/settings-screen.png)

The lines show once the screen is enlarged to about twice its size, and best in full screen. Screenshots and videos keep the plain picture. The 80-column screen of the C128 has no color bleed, and the effect is off while **Show the beam position** is ticked.

## Joysticks {#joysticks}

The list above the screen chooses the port of the joystick played with the PC keyboard: the arrows, and right Ctrl to fire. Most games use port 2. While a program runs, these keys no longer type on the C64; when BASIC waits for a line, they do, and the arrows move the cursor.

The **Joystick** panel gives more choices for each port:

![The Joystick panel](images/joystick.png)

- **Joystick**, controlled by the PC keys, a gamepad or the drawing in the panel, with autofire and a second button if wanted;
- **1351 mouse**, **Paddles** and **Light pen**, which follow the mouse of the PC over the screen (C64 and C128);
- **Nothing**.

The keys and the controls of the gamepads are in **File ▸ Settings… ▸ Emulator ▸ Joystick**. What is plugged in is remembered for each project.

## Speed and sound {#speed-sound}

In the Emulator menu:

- **Warp: maximum speed** runs as fast as the computer can;
- **Sound muted** and **Volume** act on the emulator and on the music editor;
- **SID** and **VIC-II** choose the generation of these chips: 6581 and 6569 for the first C64, 8580 and 8565 for the C64C;
- **Switch to NTSC** (or PAL) restarts the machine in the other video standard. The project settings are not changed.

## The four machines {#machines}

| Machine | Emulated | To know |
|---|---|---|
| C64 | PAL and NTSC, cycle by cycle | effects that rely on exact timing work |
| C128 | 128 KB, BASIC 7.0, fast mode, C64 mode | the **80-column screen** has its own panel; no CP/M, no 1571 drive |
| C16 | 16, 32 or 64 KB, BASIC 3.5 | effects that change the display in the middle of a line are not shown |
| Plus/4 | 64 KB, BASIC 3.5, built-in programs | same limit as the C16 |

The **TED** panel shows the state of the chip that makes the picture and the sound of the C16 and Plus/4.

![A BASIC program on a Plus/4, and the TED panel](images/plus4.png)

The manuals [Commodore 128](c128#introduction) and [Commodore 16 and Plus/4](plus4#introduction) describe these machines.
