# Introduction {#introduction}

Le Commodore 128 (1985) réunit trois ordinateurs dans un même boîtier : un C128 avec son propre BASIC 7.0, un Commodore 64 complet, et un Z80 pour CP/M. Ce document porte sur le **mode C128** : ce qu'il ajoute au C64 et où se trouvent ses registres. Le mode C64 est un C64 ; les documents du C64 s'y appliquent sans changement.

Ce qu'ajoute le mode C128 :

- le processeur **8502**, un 6510 qui sait aussi tourner à 2 MHz ([Mode 2 MHz](#fast-mode)) ;
- **128 Ko de RAM** en deux banques, choisies par le **MMU** en même temps que les ROM et les entrées-sorties ([Banques de mémoire](#memory-banks)) ;
- le **BASIC 7.0**, avec environ 90 mots-clés de plus : boucles structurées, graphisme, lutins, son, commandes disque, interception des erreurs ([BASIC 7.0](#basic-7), [Mots-clés](#keywords)) ;
- le **VDC**, une seconde puce vidéo pour un écran de 80 colonnes en couleurs, avec ses propres 16 Ko de RAM ([Le VDC](#vdc)) ;
- un **clavier** plus grand : pavé numérique, ESC, TAB, ALT, HELP, LINE FEED, NO SCROLL et quatre touches de curseur sur la rangée du haut ([Clavier](#keyboard)) ;
- le **VIC-IIe**, un VIC-II avec deux registres de plus ($D02F et $D030).

## Démarrage {#starting-up}

À la mise sous tension le C128 démarre en mode C128, sauf si la touche Commodore est enfoncée ou si une cartouche de C64 est branchée : il démarre alors comme un C64. Depuis le BASIC 7.0, `GO64` passe en mode C64 ; seule une réinitialisation en fait sortir.

Le 8502 démarre au vecteur de réinitialisation comme sur le C64. Le KERNAL du C128 remet le MMU à zéro, cherche si une disquette peut démarrer, puis lance le BASIC 7.0, qui affiche `BASIC V7.0 122365 BYTES FREE` sur l'écran 40 colonnes. La touche 40/80 DISPLAY, lue à la réinitialisation, choisit l'écran que l'éditeur utilise d'abord. `ESC` puis `X` passe ensuite de l'un à l'autre.

## Dans Kernal Studio {#in-kernal-studio}

- Un projet devient un projet C128 dans Projet ▸ Paramètres du projet ▸ Ordinateur. Les quatre images ROM du C128 (KERNAL, BASIC bas, BASIC haut, jeu de caractères) se règlent dans Paramètres ▸ Émulateur ▸ ROM du C128.
- Un fichier `.bas` d'un projet C128 est un programme BASIC 7.0 : coloré et vérifié comme du BASIC 7.0, tokenisé comme le fait le C128 et chargé en $1C01. « Pas à pas principal » et « Pas sortant » suivent ses `GOSUB`.
- La vue mémoire montre la banque de RAM 0 ou 1, et « Aller à » accepte une banque : `1:$4000`.
- L'écran 80 colonnes est un panneau à part, à côté de l'écran 40 colonnes.
- Le panneau Clavier dessine la rangée du haut et le pavé numérique du C128 ; CAPS LOCK et 40/80 DISPLAY restent enfoncées jusqu'au clic suivant. Depuis le clavier du PC : Alt donne ALT, Fin donne HELP, F9 donne ESC et Page suivante donne NO SCROLL.
- Non émulés : le Z80 et CP/M, le lecteur 1571 (un 1541 est branché).
