# Le TED {#ted}

Le TED (Text Editing Device ; 7360 sur les machines PAL, 8360 sur les NTSC) dessine l'image, joue le son, compte trois minuteries, lit le clavier et les manettes et produit l'horloge du processeur. Ses registres sont en $FF00-$FF1F.

## Registres {#ted-registers}

| Adresse | Rôle |
|---|---|
| $FF00-$FF01 | Minuterie 1, octet bas et octet haut |
| $FF02-$FF03 | Minuterie 2 |
| $FF04-$FF05 | Minuterie 3 |
| $FF06 | Bit 6 couleur étendue, bit 5 bitmap, bit 4 affichage allumé, bit 3 25 lignes (0 : 24), bits 0-2 défilement vertical |
| $FF07 | Bit 7 256 caractères sans inversion, bit 6 NTSC, bit 4 multicolore, bit 3 40 colonnes (0 : 38), bits 0-2 défilement horizontal |
| $FF08 | Clavier et manettes : écrire la manette à lire, lire les rangées ([Clavier](#ted-keyboard)) |
| $FF09 | Interruptions demandées : bit 1 balayage, bit 3 minuterie 1, bit 4 minuterie 2, bit 6 minuterie 3, bit 7 l'une d'elles ; écrire un 1 efface le bit |
| $FF0A | Interruptions autorisées (mêmes bits) ; le bit 0 est le bit 8 de la ligne de balayage où interrompre |
| $FF0B | Ligne de balayage où interrompre, bits 0-7 |
| $FF0C-$FF0D | Position du curseur, de 0 à 999 (bits 8-9 dans $FF0C) |
| $FF0E | Fréquence de la voix 1, bits 0-7 |
| $FF0F | Fréquence de la voix 2, bits 0-7 |
| $FF10 | Fréquence de la voix 2, bits 8-9 |
| $FF11 | Bit 7 mode N/A, bit 6 bruit sur la voix 2, bit 5 voix 2 allumée, bit 4 voix 1 allumée, bits 0-3 volume (0 à 8) |
| $FF12 | Bits 3-5 adresse du bitmap / 8 Ko, bit 2 caractères et bitmap lus en ROM, bits 0-1 fréquence de la voix 1, bits 8-9 |
| $FF13 | Bits 2-7 adresse du jeu de caractères / 1 Ko, bit 1 horloge simple forcée, bit 0 (lecture seule) ROM visible |
| $FF14 | Bits 3-7 adresse de l'écran / 2 Ko : les attributs là, les codes d'écran 1 Ko plus loin |
| $FF15-$FF18 | Couleurs de fond 0 à 3 |
| $FF19 | Couleur de la bordure |
| $FF1A-$FF1B | Compteur de position des caractères de la rangée (bits 8-9 dans $FF1A) |
| $FF1C-$FF1D | Ligne de balayage, de 0 à 311 en PAL, de 0 à 261 en NTSC (bit 8 dans $FF1C) ; une écriture déplace le faisceau |
| $FF1E | Position horizontale du faisceau, par pas de deux pixels |
| $FF1F | Bits 3-6 compteur de clignotement, bits 0-2 ligne dans la rangée de caractères |

## Modes vidéo {#ted-video}

L'écran fait 40 × 25 caractères (320 × 200 pixels) dans une image de 312 lignes en PAL, 262 en NTSC. Chaque caractère a deux octets : son **code d'écran** et son **attribut**, à 1 Ko l'un de l'autre, les attributs d'abord. Un attribut contient une couleur : bits 0-3 la teinte, bits 4-6 la luminance, le bit 7 fait clignoter le caractère.

| $FF06 bit 6 | $FF06 bit 5 | $FF07 bit 4 | Mode |
|---|---|---|---|
| 0 | 0 | 0 | Texte : 128 caractères et leur inverse (bit 7 du code), ou 256 avec le bit 7 de $FF07 |
| 0 | 0 | 1 | Texte multicolore, pour les caractères dont l'attribut a le bit 3 : les paires de bits donnent le fond 0, 1, 2 ou la couleur de l'attribut (teintes 0-7) |
| 1 | 0 | 0 | Couleur étendue : les bits 6-7 du code choisissent l'un des quatre fonds, 64 caractères |
| 0 | 1 | 0 | Bitmap haute résolution, 320 × 200 |
| 0 | 1 | 1 | Bitmap multicolore, 160 × 200 |

Tout autre mélange affiche du noir.

Dans les bitmaps, les deux octets de chaque case de 8 × 8 donnent ses couleurs : les pixels allumés (haute résolution) et les paires 01 (multicolore) prennent la teinte des bits hauts du code d'écran et la luminance des bits 0-2 de l'attribut ; les pixels éteints et les paires 10 prennent la teinte des bits bas du code et la luminance des bits 4-6 de l'attribut. Les paires 00 et 11 sont les fonds 0 et 1.

Le TED dessine lui-même le **curseur** : le caractère à la position de $FF0C-$FF0D est montré inversé une période de clignotement sur deux, hors des modes multicolore et couleur étendue. Les caractères clignotants et le curseur changent d'état chaque fois que le compteur de $FF1F revient à zéro : 16 images allumés, 16 éteints.

Le jeu de caractères et le bitmap peuvent être lus dans la ROM (bit 2 de $FF12) : les jeux de caractères du KERNAL sont en $D000 (majuscules et graphismes) et $D400 (minuscules) de sa ROM.

## Couleurs {#ted-colours}

Une couleur est un octet : bits 0-3 la **teinte**, bits 4-6 la **luminance** (0 sombre à 7 claire). La teinte 0 est noire à toutes les luminances, la teinte 1 est un gris ; cela donne 121 couleurs différentes.

| Teinte | Couleur | Teinte | Couleur |
|---|---|---|---|
| 0 | Noir | 8 | Orange |
| 1 | Blanc (gris) | 9 | Brun |
| 2 | Rouge | 10 | Vert-jaune |
| 3 | Cyan | 11 | Rose |
| 4 | Violet | 12 | Bleu-vert |
| 5 | Vert | 13 | Bleu clair |
| 6 | Bleu | 14 | Bleu foncé |
| 7 | Jaune | 15 | Vert clair |

Le [COLOR](#color) du BASIC numérote les teintes à partir de 1 : COLOR 1 est la teinte 0.

## Balayage et interruptions {#ted-interrupts}

Le TED a une seule ligne d'interruption, vers l'IRQ du processeur : la ligne de balayage de $FF0A bit 0 et $FF0B, et la fin de compte de chaque minuterie. $FF09 indique lesquelles sont arrivées ; une interruption atteint le processeur tant que l'une d'elles est aussi autorisée dans $FF0A. Écrire dans $FF09 avec un bit à 1 acquitte cette source. Il n'y a pas de NMI.

Le KERNAL se sert de l'interruption de balayage pour son travail à 60 ou 50 Hz : clavier, horloge, clignotement du curseur, durées des sons.

## Minuteries {#ted-timers}

Trois minuteries de 16 bits décomptent une fois par cycle d'horloge simple (886 724 fois par seconde en PAL, 894 886 en NTSC). Écrire l'octet bas arrête une minuterie ; écrire l'octet haut la lance. À 0, une minuterie demande son interruption ; la minuterie 1 repart alors de la dernière valeur écrite, les minuteries 2 et 3 continuent à partir de $FFFF. Une lecture donne le compte en cours.

## Horloge {#ted-clock}

Le processeur tourne en **horloge double**, 1,77 MHz en PAL, pendant que le TED dessine la bordure et les lignes sans caractères, et en **horloge simple**, la moitié, pendant les 25 rangées de l'écran, quand le TED a besoin du bus pour lire les caractères. Au début de chaque rangée de caractères, le TED retient aussi le processeur pendant la plus grande partie de deux lignes pour lire les codes et les attributs. Le bit 1 de $FF13 le garde partout en horloge simple ; éteindre l'affichage (bit 4 de $FF06) donne l'horloge double partout et accélère les programmes.

## Son {#ted-sound}

Deux voix : la voix 1 joue un signal carré, la voix 2 un signal carré ou un bruit (bit 6 de $FF11). Chacune compte de sa valeur de fréquence sur 10 bits jusqu'à 1023, puis change de niveau, si bien qu'une valeur `f` donne `horloge / (16 × (1023 − f))` Hz : avec l'horloge PAL de 1 773 447 Hz, 110 840 / (1023 − f). Le volume (0 à 8) s'applique aux deux. En mode N/A (bit 7 de $FF11), les voix allumées restent hautes et le volume seul règle la sortie : c'est ainsi que se joue le son numérisé.

## Clavier et manettes {#ted-keyboard}

Le clavier est une matrice de 8 colonnes sur 8 rangées. Un programme écrit les colonnes à balayer (un 0 par colonne choisie) en $FD30, écrit $FF en $FF08 pour qu'aucune manette ne soit choisie, puis lit les rangées en $FF08 : un bit à 0 est une touche enfoncée dans l'une des colonnes choisies.

Les manettes utilisent les mêmes lignes de rangée. Écrire en $FF08 avec le bit 2 à 0 choisit la manette 1, avec le bit 1 à 0 la manette 2 ; lire $FF08 donne alors les bits 0-3 haut, bas, gauche et droite, le bit 6 le bouton de tir de la manette 1 et le bit 7 celui de la manette 2, tous à 0 quand ils sont pressés.
