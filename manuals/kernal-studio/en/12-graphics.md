# Sprites, fonts and pictures {#graphics}

Drawings are files of the project, opened in tabs like sources. They are saved at each change, Ctrl+Z undoes and Ctrl+Y redoes.

## From the drawing to the program {#asset-exports}

With **Export on save**, on at first, each change also writes two files next to the drawing:

- `ship.sprites.asm`, a source to import in the program: see [Using drawings and music](#using-assets);
- `ship.sprites.bin`, the raw bytes.

Do not edit them: they are written again at the next change. The head of the `.asm` file explains where to place the data and how to show it.

## Sprites {#sprites}

![The sprite editor](images/sprites.png)

A `.sprites` file holds as many sprites as needed. The left button draws with the chosen colour, the right button erases.

- **Multicolor** gives four colours, with pixels twice as wide.
- The buttons of the toolbar invert, mirror and shift the drawing.
- **Select** chooses an area, to be copied, cut, erased or moved. A copy can be pasted in another sprite, a character or another file: it follows the pointer until a click drops it.
- The preview plays the sprites one after the other, and shows them in double width or height.
- **Import…** takes a `.bin` file, or a PNG picture cut into cells of 24 × 21 pixels.

## Fonts {#fonts}

![The font editor](images/font.png)

A `.font` file holds 1 to 256 characters of 8 × 8 pixels. The tools are those of the sprites. Choose a character in the table, on the left. The field at the bottom shows a text of your own with the font.

**Import CHARGEN** copies the characters of the C64, uppercase or lowercase. **Import…** takes `.bin` and `.64c` files, and PNG pictures.

## Pictures {#bitmaps}

![The bitmap editor](images/bitmap.png)

A `.bitmap` file is a picture in one of the two modes of the C64:

| Mode | Pixels | Colours of a cell |
|---|---|---|
| high resolution | 320 × 200 | two |
| multicolour | 160 × 200, twice as wide | three, and a background common to the whole picture |

The **Multicolor** button changes the mode and converts the drawing. The background is chosen under the palette.

**Third color in a cell** (**Fourth color in a cell** in multicolour) says what to do with a colour too many: refuse it, use the colours of the cell, or replace the less used one.

| Key | Tool | Key | Action |
|---|---|---|---|
| P | draw | X | exchange the two colours |
| L | line | T | next rule for a colour too many |
| R | rectangle | G | grid |
| O | ellipse | 0-9, A-F | colour 1 (with Shift: colour 2) |
| K | fill | + and - | zoom |
| S | select | Ctrl+Z, Ctrl+Y | undo, redo |

The left button paints with colour 1, the right one with colour 2. The wheel zooms, the middle button moves the picture. Shift+click takes the colour under the pointer. **Dithering** paints every other pixel, to mix two colours.

**Import…** replaces the picture by an Art Studio, Doodle, Koala Painter or PNG file. A PNG keeps the mode of the picture, the others bring theirs. **Export picture…** writes a PNG, or an Art Studio file (Koala Painter in multicolour).
