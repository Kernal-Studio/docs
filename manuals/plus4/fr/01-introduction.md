# Introduction {#introduction}

Le Commodore 16, le C116 et le Plus/4 (1984) forment une famille construite autour du **TED** (7360 ou 8360), une puce qui fait à la fois la vidéo, le son, les minuteries et la lecture du clavier. Ils ne sont pas compatibles avec le C64 : ni VIC-II, ni SID, ni CIA, pas de sprites, une autre carte mémoire et d'autres connecteurs. Leur BASIC 3.5 est proche du BASIC 7.0 du C128.

## Les machines {#machines}

| | C16 | C116 | Plus/4 |
|---|---|---|---|
| RAM | 16 Ko | 16 Ko | 64 Ko |
| Clavier | taille normale | touches en caoutchouc | taille normale |
| Programmes intégrés | aucun | aucun | le 3-plus-1 : traitement de texte, tableur, base de données, graphiques |
| Port série, cassette, manettes | oui | oui | oui |
| Port utilisateur, RS-232 (6551) | non | non | oui |
| Libre pour le BASIC au démarrage | 12277 octets | 12277 octets | 60671 octets |

Les trois ont :

- le processeur **7501** ou **8501**, un 6502 doté d'un port de six bits en $00-$01 comme le 6510 ; il tourne à 1,77 MHz (PAL) pendant que le TED dessine la bordure, à la moitié de cette vitesse pendant que le TED lit l'écran ([Horloge](#ted-clock)) ;
- le **TED** : texte 40 × 25, bitmaps de 320 × 200 ou 160 × 200, 121 couleurs (16 teintes en 8 luminances, le noir une seule fois), un curseur matériel, des caractères clignotants, trois minuteries, deux voix en signal carré et un bruit ([Le TED](#ted)) ;
- le **bus série** du 1541 et des autres lecteurs Commodore, le **magnétophone 1531** (sa propre prise, pas celle du C64) et deux ports de manette à prises mini-DIN rondes ;
- le **BASIC 3.5**, avec graphisme, son, boucles structurées, gestion des erreurs et commandes de disquette ([BASIC 3.5](#basic-35)), et **TEDMON**, un moniteur en langage machine ([MONITOR](#monitor)).

## Démarrage {#starting-up}

Le processeur démarre au vecteur de réinitialisation de la ROM KERNAL, en haut de la mémoire comme sur le C64. Le KERNAL mesure la RAM, efface l'écran et lance le BASIC, qui affiche :

```
COMMODORE BASIC V3.5 60671 BYTES FREE
3-PLUS-1 ON KEY F1
```

sur un Plus/4, ou `12277 BYTES FREE` sans la seconde ligne sur un C16.

## Dans Kernal Studio {#in-kernal-studio}

- Un projet devient un projet C16 ou Plus/4 dans Projet ▸ Paramètres du projet ▸ Ordinateur. Les images des ROM se règlent dans Paramètres ▸ Émulateur ▸ ROM du C16 et du Plus/4 : le KERNAL (un pour le PAL, un pour le NTSC) et le BASIC sont nécessaires ; les deux moitiés du 3-plus-1 sont facultatives.
- Un fichier `.bas` est un programme en BASIC 3.5 : coloré et vérifié comme du BASIC 3.5, tokenisé comme le fait le Plus/4 et chargé en $1001. Les points d'arrêt et les pas sur ses lignes fonctionnent comme sur le C64, et le pas principal et le pas sortant suivent ses `GOSUB`.
- Les compilations définissent les symboles `C16` ou `PLUS4`, et `TED` pour les deux, en plus de `PAL` ou `NTSC`.
- Le panneau TED décode les registres : mode, adresses, couleurs, faisceau, interruptions, minuteries et voix. Le panneau du port du processeur montre la carte des ROM. La vue mémoire ne colore pas les zones du C64 sur ces machines : leur carte est dans [Mémoire](#memory).
- Depuis le clavier du PC : Échap est RUN/STOP, Fin est HELP et F9 est ESC ; les flèches donnent les quatre touches de curseur.
- Les instantanés, les emplacements rapides et le retour arrière fonctionnent ; un instantané VICE ne peut être ni enregistré ni chargé sur ces machines.
- Non émulés : le lecteur 1551, le 6551 et le port utilisateur, les extensions mémoire du C16.
