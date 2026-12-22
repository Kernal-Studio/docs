# Clavier et ports de commande {#keyboard}

Le CIA 1 lit le clavier et les deux ports de commande. Son port A ([`$DC00`](c64-memory#ciapra)) pilote les 8 colonnes de la matrice du clavier, son port B ([`$DC01`](c64-memory#ciaprb)) en lit les 8 lignes. Les joysticks sont câblés sur les mêmes fils, d’où les perturbations possibles entre clavier et joysticks.

## Lecture de la matrice {#keyboard-scan}

Les 64 touches sont placées aux croisements de 8 fils de colonnes et de 8 fils de lignes : une touche enfoncée relie sa colonne à sa ligne. Avec le port A en sortie et le port B en entrée (`$FF` dans `$DC02`, `$00` dans `$DC03`, comme le KERNAL les règle) :

- écrire dans `$DC00` un octet avec un 0 dans le bit de chaque colonne à tester, 1 ailleurs ;
- lire `$DC01` : un bit à 0 indique qu’une touche de cette ligne est enfoncée dans l’une des colonnes choisies.

Écrire `$00` sélectionne toutes les colonnes d’un coup : `$DC01` se lit alors `$FF` si aucune touche n’est enfoncée, un test rapide avant une lecture complète. Une lecture complète sélectionne une colonne à la fois (`%11111110`, `%11111101`… `%01111111`) et lit 8 octets (voir [lire le clavier](#recipe-keyboard)).

La matrice fonctionne aussi dans l’autre sens : avec le port B en sortie et le port A en entrée, écrire les lignes dans `$DC01` et lire les colonnes dans `$DC00`.

Le KERNAL lit le clavier dans son gestionnaire d’interruption, 60 fois par seconde (routine `SCNKEY`), et range le résultat dans son tampon clavier. Un programme qui lit lui-même le clavier ne doit pas laisser ce gestionnaire s’exécuter entre son écriture dans `$DC00` et sa lecture de `$DC01` : interdire les interruptions (`SEI`), arrêter l’interruption du KERNAL ([recette](#recipe-stop-kernal-irq)) ou masquer le KERNAL.

## Table des touches {#keyboard-matrix}

Les colonnes sont les bits du port A (`$DC00`), les lignes les bits du port B (`$DC01`).

| | PB0 | PB1 | PB2 | PB3 | PB4 | PB5 | PB6 | PB7 |
|---|---|---|---|---|---|---|---|---|
| **PA0** | INST/DEL | RETURN | CRSR ←→ | F7 | F1 | F3 | F5 | CRSR ↑↓ |
| **PA1** | 3 | W | A | 4 | Z | S | E | SHIFT gauche |
| **PA2** | 5 | R | D | 6 | C | F | T | X |
| **PA3** | 7 | Y | G | 8 | B | H | U | V |
| **PA4** | 9 | I | J | 0 | M | K | O | N |
| **PA5** | + | P | L | - | . | : | @ | , |
| **PA6** | £ | \* | ; | CLR/HOME | SHIFT droit | = | ↑ | / |
| **PA7** | 1 | ← | CTRL | 2 | SPACE | C= | Q | RUN/STOP |

Remarques :

- SHIFT LOCK est un interrupteur à verrouillage câblé en parallèle avec le SHIFT gauche : il se lit comme un SHIFT gauche maintenu.
- Les touches de curseur et de fonction n’ont qu’une position chacune : le KERNAL obtient CRSR ← à partir de CRSR → avec SHIFT, F2 à partir de F1 avec SHIFT, etc.
- RESTORE ne fait pas partie de la matrice (voir [RESTORE](#restore)).

Pour tester une seule touche, sélectionner sa colonne et tester le bit de sa ligne. Pour SPACE (colonne 7, ligne 4) :

```asm
lda #%01111111   // colonne 7
sta $dc00
lda $dc01
and #%00010000   // ligne 4
beq space_down   // 0 = enfoncée
```

## Touches multiples et touches fantômes {#ghosting}

La matrice n’a pas de diodes. Quand trois touches situées à trois coins d’un rectangle de la matrice sont maintenues (deux dans la même colonne, deux dans la même ligne), le courant traverse les trois et la touche du quatrième coin se lit aussi comme enfoncée : c’est une **touche fantôme** (ghosting). Un programme ne peut pas distinguer le fantôme d’une vraie touche. Les jeux qui lisent plusieurs touches à la fois choisissent des touches qui ne peuvent pas former un tel rectangle, ou acceptent le risque.

Maintenir plusieurs touches d’une même colonne, ou d’une même ligne, ne pose pas de problème : chaque touche se lit toujours à sa place.

## RESTORE {#restore}

La touche RESTORE ne fait pas partie de la matrice et ne peut pas être lue par le CIA 1. Elle est reliée, à travers un petit circuit anti-rebond, à la ligne NMI du processeur, qu’elle partage avec la sortie d’interruption du CIA 2. Un appui lance le gestionnaire de NMI désigné par `$FFFA-$FFFB` (avec le KERNAL : à travers le vecteur en `$0318-$0319`).

Le gestionnaire du KERNAL vérifie d’abord si le CIA 2 est la cause de la NMI (RS-232). Sinon, sauf si une cartouche à démarrage automatique prend la NMI, il vérifie si RUN/STOP est maintenue et, dans ce cas, effectue un démarrage à chaud (RUN/STOP + RESTORE), qui initialise aussi de nouveau les CIA. Comme la NMI réagit à un front, RESTORE reste sans effet tant que la ligne NMI est maintenue basse par une interruption du CIA 2 non acquittée (voir [NMI du CIA 2](#cia2-nmi)).

## Joysticks {#joysticks}

Les deux ports de commande se lisent à travers le CIA 1, un bit par contact, à 0 quand le contact est fermé :

| Bit | Joystick 2 : `$DC00` | Joystick 1 : `$DC01` |
|---|---|---|
| 0 | Haut | Haut |
| 1 | Bas | Bas |
| 2 | Gauche | Gauche |
| 3 | Droite | Droite |
| 4 | Tir | Tir |

Les bits 5-7 appartiennent au clavier (et à la sélection des paddles pour `$DC00`) : les masquer. Une diagonale ferme deux contacts à la fois, par exemple haut et gauche donnent `%xxx11010`. Haut et bas, ou gauche et droite, ne sont jamais fermés ensemble avec un joystick normal.

Le joystick 2 se lit dans le port A bien que le port A soit en sortie : le joystick tire les lignes vers le bas à travers les broches, et la lecture renvoie le niveau des broches (voir [registres de données et de direction](#ddr)). Pour que cela fonctionne, les bits 0-4 écrits dans `$DC00` doivent être à 1, ce qui est le cas quand le KERNAL a fini sa lecture du clavier (il laisse `$7F` dans `$DC00`) ou après l’écriture de `$FF`.

## Joysticks et clavier {#joystick-conflicts}

Les joysticks tirent les mêmes fils que le clavier :

- Le **joystick 1** tire des lignes (port B) vers le bas. Pendant une lecture du clavier, cela ressemble à des touches enfoncées dans les colonnes choisies : bouger le joystick 1 ou appuyer sur son bouton de tir fait voir des touches au KERNAL, qui tape des caractères (le tir est la ligne 4, ce qui donne SPACE dans la colonne 7, par exemple).
- Le **joystick 2** tire des colonnes (port A) vers le bas. Il agit comme si d’autres colonnes étaient choisies : seul, il ne change rien, mais avec une touche enfoncée en même temps, la lecture peut voir une mauvaise touche.
- Inversement, une touche enfoncée pendant qu’un programme lit un joystick peut changer la valeur : la touche relie une colonne à une ligne, et une colonne choisie (écrite à 0) tire la ligne vers le bas.

C’est pourquoi la plupart des jeux utilisent le port 2 pour le joueur principal. Pour lire le joystick 1 sans le clavier, écrire d’abord `$FF` dans `$DC00` (aucune colonne choisie) : `$DC01` ne montre plus que le joystick. Pour distinguer une touche d’un joystick pendant une lecture du clavier, un programme peut lire `$DC01` sans colonne choisie et ignorer les lignes déjà à 0.

## Paddles et boutons de tir {#paddles}

Les paddles (et les lignes analogiques d’autres manettes) sont lus par le SID dans `$D419` (POTX) et `$D41A` (POTY), pas par le CIA. Le SID n’a qu’une paire d’entrées : les bits 6 et 7 de `$DC00` choisissent le port de commande qui lui est relié.

| Bits 7-6 de `$DC00` | Paddles lus par le SID |
|---|---|
| `%01` | Port 1 |
| `%10` | Port 2 |

La lecture du clavier par le KERNAL réécrit `$DC00`, ce qui change la sélection : lire les paddles avec l’interruption du KERNAL arrêtée, ou depuis un gestionnaire d’interruption. Entre deux lectures, le KERNAL y laisse `$7F`, qui sélectionne le port 1. Le SID mesure par périodes de 512 cycles : après un changement de port, attendre deux périodes (environ 1 000 cycles) pour être sûr que la valeur vient du nouveau port (voir [Paddles](sid#paddles) dans le manuel du SID).

Les boutons de tir des paddles sont câblés sur les lignes de joystick de leur port : le bouton du premier paddle (X, lu dans POTX) sur le bit 2 (gauche), celui du second paddle (Y, POTY) sur le bit 3 (droite). Les boutons du port 1 se lisent dans `$DC01`, ceux du port 2 dans `$DC00`, à 0 quand ils sont enfoncés.
