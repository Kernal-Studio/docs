# Git {#git}

Git keeps the history of a project. The program `git` must be installed on the computer. The **Git** panel covers everyday use:

![The Git panel, and the change of a line shown from the margin](images/git-panel.png)

- **Initialise a Git repository**, for a project that has none;
- create a branch, or switch to another one;
- choose the files to record with **+**, write a message, then **Commit**;
- **Push** the commits to the remote repository.

## Changes in the editor {#git-margin}

The files that changed are coloured in the Files panel, with a letter: M for modified, U for new. In the margin of the editor, a mark shows the lines changed since the last commit: green for added, blue for modified, red for deleted. Click a mark to see the former text; **Restore the last commit version** brings it back.

## What is done elsewhere {#git-limits}

Pulling, merging and reading the history are done in a terminal or another program. The panel follows by itself.

A push that asks for a password fails: use an SSH key or a credential manager.
