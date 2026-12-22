# Vue d’ensemble {#overview}

Ce manuel décrit ce qui se branche sur un Commodore 64 et les fichiers qui transportent le contenu des disquettes, des cassettes et des cartouches. Chaque chapitre donne la vue matérielle (lignes, registres, temps) et l’organisation des données dont un programme ou un outil a besoin, octet par octet.

| Chapitre | Sujet |
|---|---|
| [Le lecteur de disquettes 1541](#drive-1541) | Le lecteur, la géométrie du disque, la BAM et le répertoire, les commandes et erreurs du DOS, l’enregistrement GCR |
| [Le magnétophone](#datasette) | Le lecteur de cassettes, ses lignes et le format cassette du KERNAL |
| [Formats de fichiers](#formats) | Fichiers PRG, P00, D64, G64, T64, TAP et CRT |
| [Cartouches](#cartridges) | EXROM et GAME, signature de démarrage, commutation de banques de chaque type émulé |
| [Clavier et manettes](#input) | Matrice du clavier, variables clavier du KERNAL, joysticks, paddles, souris 1351 |
| [Le bus série](#serial-bus) | Lignes, échange d’un octet et commandes du bus des lecteurs et imprimantes |
| [Recettes](#recipes) | Routines courtes : canal d’erreur, joystick, paddle, une touche, une cartouche |

## Les ports du C64 {#ports}

À l’arrière et sur le côté droit, le C64 offre ces connecteurs :

| Port | Connecteur | Lu ou piloté par | Appareils courants | Chapitre |
|---|---|---|---|---|
| Ports de manettes 1 et 2 | Deux prises D-sub à 9 broches sur le côté droit | CIA 1 (`$DC00`, `$DC01`), SID (`$D419`, `$D41A`), VIC-II (crayon optique, port 1 seulement) | Joysticks, paddles, souris 1351, crayon optique | [Clavier et manettes](#input) |
| Port d’extension | Connecteur à 44 contacts sur la tranche, à l’arrière gauche | Le PLA (EXROM, GAME), les bus d’adresses et de données | Cartouches, cartouches de gel, extensions de mémoire | [Cartouches](#cartridges) |
| Port cassette | Connecteur à 12 contacts sur la tranche (6 signaux) | Port du processeur `$01`, FLAG du CIA 1 | Magnétophone (1530, C2N) | [Le magnétophone](#datasette) |
| Port série | Prise DIN à 6 broches | Port A du CIA 2 (`$DD00`) | 1541 et autres lecteurs, imprimantes | [Le bus série](#serial-bus) |
| Port utilisateur | Connecteur à 24 contacts sur la tranche | Port B du CIA 2 (`$DD01`) et quelques lignes du port A | Modems (RS-232), câbles parallèles des chargeurs rapides, montages maison | [Manuel des CIA](cia#user-port) |
| Audio/vidéo | Prise DIN à 5 ou 8 broches | VIC-II, SID | Moniteur, amplificateur | |
| Sortie RF | Prise RCA | VIC-II, SID par le modulateur | Téléviseur | |

Le clavier n’est pas sur un port : il est câblé à l’intérieur de la machine sur le CIA 1, sur les mêmes lignes que les ports de manettes (voir [la matrice du clavier](#keyboard-matrix)).

## Broches des ports de manettes {#control-port-pins}

| Broche | Signal | Usage |
|---|---|---|
| 1 | Haut | Joystick haut ; bouton droit de la souris 1351 |
| 2 | Bas | Joystick bas |
| 3 | Gauche | Joystick gauche ; bouton du paddle X |
| 4 | Droite | Joystick droite ; bouton du paddle Y |
| 5 | POT Y | Second potentiomètre, lu par le SID |
| 6 | Tir | Bouton de tir ; déclencheur du crayon optique sur le port 1 ; bouton gauche de la 1351 |
| 7 | +5 V | Alimentation, pour un faible courant seulement |
| 8 | GND | Masse |
| 9 | POT X | Premier potentiomètre, lu par le SID |

Les quatre directions et le tir sont des interrupteurs reliés à la masse : un interrupteur fermé se lit 0.

## Port cassette {#cassette-port}

| Contact | Signal | Relié à |
|---|---|---|
| A-1 | GND | Masse |
| B-2 | +5 V | Alimentation de l’électronique du magnétophone |
| C-3 | Moteur | Alimentation du moteur, commutée par le bit 5 de `$01` |
| D-4 | Lecture | Entrée FLAG du CIA 1 |
| E-5 | Écriture | Bit 3 de `$01` |
| F-6 | Détection | Bit 4 de `$01` (0 : une touche du magnétophone est enfoncée) |

Les contacts du dessus et du dessous de chaque paire portent le même signal.

## Port d’extension {#expansion-port}

Le port d’extension porte tout le bus du système : les 16 lignes d’adresse, les 8 lignes de données, R/W, les horloges (Φ2 et l’horloge des points), les lignes d’interruption IRQ et NMI, RESET, DMA et BA, l’alimentation +5 V et la masse. Une cartouche dispose en plus de :

- **ROML** et **ROMH**, à l’état bas quand le processeur (ou le VIC-II) lit les fenêtres de ROM de la cartouche ;
- **I/O 1** et **I/O 2**, à l’état bas lors des accès à `$DE00-$DEFF` et `$DF00-$DFFF` ;
- **EXROM** et **GAME**, deux entrées du PLA que la cartouche tire à l’état bas pour placer sa ROM (voir [modes de mémoire](#cartridge-modes)).

## Port utilisateur {#user-port}

Le port utilisateur donne accès au CIA 2 : son port B de 8 bits (`$DD01`, broches C à L), le bit 2 du port A (broche M), l’entrée FLAG (broche B) et la sortie PC (broche 8), les lignes CNT et SP du registre série des deux CIA, la ligne de réinitialisation, la masse, le +5 V et du 9 V alternatif. Le KERNAL s’en sert pour le RS-232 aux niveaux TTL. Ses registres sont décrits dans le [manuel des CIA](cia#user-port).

## Dans Kernal Studio {#in-kernal-studio}

L’émulateur de Kernal Studio fournit :

- un **lecteur 1541** comme périphérique 8, avec son propre 6502 qui exécute la ROM du DOS, quand le fichier ROM du lecteur est indiqué ; les disquettes viennent d’images D64 et G64 ;
- un **magnétophone**, toujours présent, qui lit les images TAP (versions 0 et 1) et les archives T64 transformées en cassettes ;
- des **cartouches** depuis des fichiers CRT, des huit types matériels de [Cartouches](#cartridges) ;
- sur chaque port de manettes, un **joystick** (touches du PC, manettes de jeu, joystick à l’écran), une **souris 1351**, des **paddles** ou rien.

Les fichiers PRG et les images D64, G64, T64, TAP et CRT sont tous acceptés par Charger un programme… ; les autres formats de [Formats de fichiers](#formats) sont décrits pour référence.
