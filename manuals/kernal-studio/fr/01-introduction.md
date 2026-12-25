# Introduction {#introduction}

Kernal Studio est une application de bureau pour créer des programmes pour Commodore 64, Commodore 128, Commodore 16 et Plus/4. Écrire un programme en assembleur ou en BASIC, dessiner ses graphismes, composer sa musique, l’exécuter et le déboguer : tout se fait dans une seule fenêtre.

![La fenêtre principale : les fichiers à gauche, le source au milieu, l’écran du C64 et son processeur à droite](images/main-window.png)

## Ce que fait l’application {#what-it-does}

| Tâche | Chapitre |
|---|---|
| Créer un projet et retrouver ses fichiers | [Projets et fichiers](#projects) |
| Écrire de l’assembleur ou du BASIC | [L’éditeur de code](#editor) |
| Transformer le source en programme | [Compiler un programme](#building) |
| L’essayer sur une machine émulée | [L’émulateur](#emulator) |
| Utiliser disquettes, cassettes et cartouches | [Disquettes, cassettes et cartouches](#media) |
| Revenir en arrière, enregistrer l’écran | [Instantanés, retour en arrière et enregistrement](#snapshots) |
| Trouver pourquoi il ne marche pas | [Le débogueur](#debugger) |
| Dessiner sprites, caractères et images | [Sprites, fontes et images](#graphics) |
| Composer un morceau et des effets sonores | [Musique](#music) |
| Garder l’historique d’un projet | [Git](#git) |

Un assembleur est inclus : rien d’autre n’est à installer pour compiler un programme. Seules les ROM des machines manquent, pour des raisons légales : voir [Premiers pas](#first-steps).

## À quoi sert l’émulateur {#emulator-purpose}

L’émulateur sert à tester les programmes en cours d’écriture. Il a été entièrement généré par IA, puis ajusté en comparant ses résultats à ceux de VICE, l’émulateur de référence des machines Commodore. Pour jouer ou pour utiliser un Commodore au quotidien, préférer VICE, et soutenir son équipe.

## Conventions de ce manuel {#conventions}

- **Fichier ▸ Paramètres…** signifie : ouvrir le menu Fichier, puis choisir Paramètres.
- Les raccourcis sont ceux de Linux et de Windows. Sur macOS, Cmd remplace Ctrl, sauf dans Ctrl+Espace et Ctrl+Tab.
- Les nombres qui commencent par `$` sont en hexadécimal, ceux qui commencent par `%` en binaire.
- « Le C64 » désigne souvent n’importe laquelle des quatre machines. Ce qui est propre à l’une d’elles est précisé.

Les images montrent Star Drift, un petit programme C64 écrit pour ce manuel : une image de titre, un vaisseau dirigé à la manette et une musique.
