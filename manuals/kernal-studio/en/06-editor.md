# The code editor {#editor}

The editor colours assembly, BASIC V2, BASIC 7.0 (C128) and BASIC 3.5 (C16 and Plus/4). The margin shows the line numbers, the breakpoints, the line about to be executed, the lines changed since the last commit and the [errors of the last build](#build-errors).

## Folding {#folding}

The arrows in the margin fold the blocks. In assembly, the lines indented under a label make a block. A region gathers what you want, under a name of your own:

```asm
//region Joystick in port 2
move_ship:
    lda $dc00
    rts
//endregion
```

In a 64tass project, the markers are `;region` and `;endregion`, and the pairs of directives, such as `.proc` and `.pend`, make blocks too. In an ACME project, the markers are the same, and the braces make blocks too.

![A source with all its blocks folded](images/folding.png)

F4 folds or unfolds the block of the cursor, Shift+F4 folds everything, Ctrl+F4 unfolds everything.

## Completion {#completion}

A list opens under the word being typed. It suggests what fits this place: instructions and directives, labels, constants, macros and functions of the whole project, or the BASIC keywords of the computer of the project.

![Names of the project that contain "title"](images/completion.png)

Nothing is chosen at first, so Enter and Tab keep their usual effect. The down arrow enters the list, Enter or Tab inserts the chosen word, Escape closes the list. A click inserts a word too.

**Ctrl+Shift+Space** opens the list at any time, with its first word already chosen. To have it only on demand, untick **Suggest words while typing** in **File ▸ Settings… ▸ Editor**.

## Help on hover {#hover-help}

Rest the pointer on an instruction: its action, flags, addressing modes, sizes and cycles appear. The mode used on the line is highlighted. Directives have their help too. **F1** opens the page of the word under the cursor.

![The help of STA](images/hover-help.png)

This help comes from the manuals: see [Get the manuals](#get-manuals).

## Find and replace {#find-replace}

Ctrl+F finds in the file, Ctrl+H replaces. F3 and Shift+F3 go to the next and the previous result. **Aa** matches the case, **Word** finds whole words only.

Ctrl+Shift+F and Ctrl+Shift+H do the same in the whole project. Before replacing, each line is shown as it will be: untick the lines or the files to leave alone.

![Replacing in the whole project](images/project-search.png)

## Moving around {#navigation}

| Keys | Goes to |
|---|---|
| F2 or Ctrl+click | the definition of a label, a constant, a macro, an imported file, or the BASIC line named by GOTO or GOSUB |
| Alt+Left | the place before the jump |
| Ctrl+G | a line, or `line:column` |
| Ctrl+Shift+click | the address or the name, in the Memory panel |

## Indentation {#indentation}

A new line starts like the previous one. Tab and Shift+Tab move the selected lines. The width of a tab, and the choice between tabs and spaces, are in **File ▸ Settings… ▸ Editor**.

**Edit ▸ Comment or uncomment lines** (Ctrl+Shift+K) puts the selected lines, or that of the cursor, in comments. The same command brings them back.
