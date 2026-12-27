# L’émulateur {#emulator}

Le panneau **Écran C64** montre la machine émulée. Son nom suit l’ordinateur du projet : Écran C128, Écran C16, Écran Plus/4.

| Commande | Touches | Effet |
|---|---|---|
| Compiler et exécuter | F5 | compile le projet et le lance |
| Lancer / Pause | F8 | démarre la machine, la met en pause, reprend |
| Arrêter | Maj+F8 | arrête et réinitialise la machine |
| Réinitialiser | | redémarre la machine, comme à l’allumage |

## Clavier {#keyboard}

Cliquer sur l’écran pour y relier le clavier : un cadre coloré l’indique. Les raccourcis de l’IDE sont alors inactifs, sauf le pas à pas, les instantanés, le retour en arrière et le plein écran. Cliquer hors de l’écran pour les retrouver.

| PC | C64 |
|---|---|
| Échap | RUN/STOP |
| Page préc. | RESTORE |
| Tab | CTRL |
| Ctrl | C= |
| Origine | CLR/HOME |
| Retour arrière, Suppr | INST/DEL |

Sur C128, C16 ou Plus/4, F9 est ESC et Fin est HELP. Sur C128, Alt est ALT et Page suiv. est NO SCROLL.

Deux façons de saisir sont proposées dans **Fichier ▸ Paramètres… ▸ Émulateur ▸ Clavier** :

- **Par caractère** : chaque touche saisit ce qui est gravé dessus, quelle que soit la disposition du clavier du PC. Convient au texte.
- **Par position** : chaque touche est celle qui se trouve à la même place sur le C64. Convient aux jeux.

**Ajouter une touche…**, sur la même page, donne une touche du C64 à une touche du PC.

Le panneau **Clavier du C64** dessine le clavier de la machine, avec ses symboles graphiques. Un clic sur SHIFT, C= ou CTRL maintient la touche pour la suivante ; un double clic la verrouille.

![Le clavier du C64 à l’écran](images/keyboard.png)

## Plein écran et effet CRT {#crt}

**Affichage ▸ Écran émulé en plein écran** (Ctrl+Maj+M) ne montre que l’image de la machine, qui reçoit alors le clavier, Échap compris. Le même raccourci revient à l’IDE, comme le bouton qui apparaît en haut quand la souris bouge. Un programme qui s’arrête sur un point d’arrêt ramène aussi l’IDE. Sur C128, un second bouton montre l’autre écran, 40 ou 80 colonnes.

L’image a les proportions qu’elle avait sur un téléviseur, où les pixels n’étaient pas carrés : sur un C64, un peu plus étroits que hauts en PAL, et davantage en NTSC. L’image d’un C64 PAL remplit un écran 4/3.

L’effet CRT donne à l’écran l’aspect d’un moniteur cathodique. Il est désactivé au départ : cocher **Afficher l’effet CRT** dans **Fichier ▸ Paramètres… ▸ Émulateur ▸ Écran**. Les curseurs règlent les lignes de balayage, la largeur du faisceau, la courbure et la bavure des couleurs ; l’écran derrière la fenêtre les suit aussitôt.

![Les réglages de l’effet CRT](images/settings-screen.png)

Les lignes apparaissent quand l’écran est agrandi à environ deux fois sa taille, et sont les plus nettes en plein écran. Les captures et les vidéos gardent l’image brute. L’écran 80 colonnes du C128 n’a pas de bavure des couleurs, et l’effet est coupé tant que **Afficher la position du faisceau** est coché.

## Manettes {#joysticks}

La liste au-dessus de l’écran choisit le port de la manette jouée au clavier du PC : les flèches, et Ctrl droit pour tirer. La plupart des jeux utilisent le port 2. Pendant qu’un programme tourne, ces touches ne saisissent plus rien sur le C64 ; quand le BASIC attend une ligne, elles le font, et les flèches déplacent le curseur.

Le panneau **Manette** donne plus de choix pour chaque port :

![Le panneau Manette](images/joystick.png)

- **Manette**, contrôlée par les touches du PC, une manette du PC ou le dessin du panneau, avec tir automatique et second bouton au besoin ;
- **Souris 1351**, **Paddles** et **Crayon optique**, qui suivent la souris du PC sur l’écran (C64 et C128) ;
- **Rien**.

Les touches et les commandes des manettes du PC sont dans **Fichier ▸ Paramètres… ▸ Émulateur ▸ Manette**. Ce qui est branché est retenu pour chaque projet.

## Vitesse et son {#speed-sound}

Dans le menu Émulateur :

- **Accéléré : vitesse maximale** va aussi vite que l’ordinateur le permet ;
- **Son coupé** et **Volume** agissent sur l’émulateur et sur l’éditeur de musique ;
- **SID** et **VIC-II** choisissent la génération de ces puces : 6581 et 6569 pour les premiers C64, 8580 et 8565 pour le C64C ;
- **Passer en NTSC** (ou en PAL) redémarre la machine dans l’autre standard vidéo. Les paramètres du projet ne changent pas.

## Les quatre machines {#machines}

| Machine | Ce qui est émulé | À savoir |
|---|---|---|
| C64 | PAL et NTSC, cycle par cycle | les effets qui dépendent d’une synchronisation exacte fonctionnent |
| C128 | 128 Ko, BASIC 7.0, mode rapide, mode C64 | l’**Écran 80 colonnes** a son propre panneau ; ni CP/M, ni lecteur 1571 |
| C16 | 16, 32 ou 64 Ko, BASIC 3.5 | les effets qui changent l’affichage au milieu d’une ligne ne sont pas montrés |
| Plus/4 | 64 Ko, BASIC 3.5, programmes intégrés | même limite que le C16 |

Le panneau **TED** montre l’état de la puce qui produit l’image et le son du C16 et du Plus/4.

![Un programme BASIC sur un Plus/4, et le panneau TED](images/plus4.png)

Les manuels [Commodore 128](c128#introduction) et [Commodore 16 et Plus/4](plus4#introduction) décrivent ces machines.
