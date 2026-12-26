# The interface {#interface}

One window holds everything. This chapter shows its parts, how to arrange them, and how to find a command.

## The main window {#main-window}

- The **menus** are in the title bar.
- The **toolbar** holds the most used commands. Rest the pointer on a button to read what it does.
- The **side bars**, on the left and on the right, show and hide the panels.
- The **editor** is in the middle: sources, drawings, music and manuals open there, in tabs.
- The **status bar** shows the project, the file, the place of the cursor, the last message, the video standard and the current [quick slot](#quick-slots).

## Search everywhere {#search-everywhere}

**Ctrl+Space** opens one box that finds commands, text of the project and pages of the manuals. It is the fastest way to a command whose menu you do not remember.

![Search everywhere: commands, documentation and code that contain the word "sprite"](images/search.png)

Type one or more words, choose with the arrows, confirm with Enter. Tab goes from **All** to **Commands**, **Code** and **Documentation**. Escape closes the box.

## Panels {#panels}

Click an icon in a side bar to show or hide its panel. The panels can be moved:

- drag the icon to another place or to the other bar, or right-click it to choose **On the left**, **On the right**, **At the bottom** or **In a window**;
- the first button in the title of a panel detaches it into a window, and docks it back;
- drag the line between two panels to resize them.

Only the panels that make sense are offered: **VIC-II memory** is not there on a Plus/4, and those of the 1541 appear when the drive is switched on.

## Two layouts {#layouts}

The IDE has two layouts, **Editing** and **Debugging**, each with its own panels. It goes to Debugging when a program starts and comes back to Editing when it stops. The buttons at the right of the toolbar switch by hand.

**View ▸ Profile ▸ Reset this profile** brings the panels back to their first places.

## Tabs and split view {#split-view}

Right-click a tab and choose **Split right** or **Split down** to see two files, or two places of the same file, at the same time. Tabs can be dragged from one area to another. An area closes with its last tab.

![A source and a sprite side by side](images/split-view.png)

Tabs, areas, cursors and folded blocks come back the next time the project is opened.

## Full screen and text size {#full-screen}

Ctrl+Shift+Enter switches to full screen and back; for the emulated screen alone, see [Full screen and CRT effect](#crt). Ctrl+plus and Ctrl+minus change the size of the text, Ctrl+0 restores it.
