# Vue d’ensemble {#overview}

Le VIC-II (Video Interface Chip II) fabrique l’image du Commodore 64. Il lit lui-même en mémoire l’écran, le jeu de caractères, le bitmap et les formes des sprites, les transforme en signal vidéo, rafraîchit la RAM dynamique et peut interrompre le processeur à une ligne donnée de l’image.

Le circuit partage le bus mémoire avec le 6510. La plupart du temps, chacun utilise sa propre moitié de chaque cycle d’horloge, mais sur certaines lignes le VIC-II a besoin de davantage et arrête le processeur (voir [Chronologie](#timing)). Les programmes qui modifient des registres à des instants précis de l’image reposent sur cette chronologie : écrans partagés, barres de couleur, bordures ouvertes et la plupart des effets de démo.

Ce qu’offre le VIC-II :

- un écran texte de 40 × 25 caractères de 8 × 8 pixels, avec un jeu de caractères en RAM ou en ROM ;
- un bitmap de 320 × 200, ou de 160 × 200 avec des pixels plus larges et plus de couleurs ;
- 8 sprites de 24 × 21 pixels, déplaçables partout, agrandissables, avec détection des collisions ;
- une bordure autour de la fenêtre d’affichage, un défilement fin au pixel, 16 couleurs fixes ;
- une interruption raster, des interruptions de collision et une entrée crayon optique.

## Carte des registres {#register-map}

Les 47 registres se trouvent en `$D000-$D02E`, visibles du processeur seulement quand la zone d’entrées-sorties est présente (voir [Commutation de banques](c64-memory#banking)). Les noms de la deuxième colonne sont ceux de la carte mémoire, où chaque registre a sa propre page avec ses bits.

| Adresse | Nom | Rôle |
|---|---|---|
| `$D000-$D00F` | [`M0X`](c64-memory#m0x)…[`M7Y`](c64-memory#m7y) | Positions des sprites : X puis Y pour les sprites 0 à 7 |
| `$D010` | [`MSIGX`](c64-memory#msigx) | Bit 8 de la position X de chaque sprite |
| `$D011` | [`SCROLY`](c64-memory#scroly) | Contrôle 1 : bit 8 du raster, ECM, BMM, DEN, RSEL, YSCROLL |
| `$D012` | [`RASTER`](c64-memory#raster) | Ligne raster (lecture), ligne d’interruption (écriture) |
| `$D013` | [`LPENX`](c64-memory#lpenx) | Position X du crayon optique, divisée par 2 |
| `$D014` | [`LPENY`](c64-memory#lpeny) | Ligne du crayon optique |
| `$D015` | [`SPENA`](c64-memory#spena) | Activation des sprites, un bit par sprite |
| `$D016` | [`SCROLX`](c64-memory#scrolx) | Contrôle 2 : MCM, CSEL, XSCROLL |
| `$D017` | [`YXPAND`](c64-memory#yxpand) | Agrandissement vertical des sprites |
| `$D018` | [`VMCSB`](c64-memory#vmcsb) | Adresses de l’écran et du jeu de caractères (ou du bitmap) |
| `$D019` | [`VICIRQ`](c64-memory#vicirq) | Indicateurs d’interruption ; écrire 1 pour acquitter |
| `$D01A` | [`IRQMSK`](c64-memory#irqmsk) | Autorisation des interruptions |
| `$D01B` | [`SPBGPR`](c64-memory#spbgpr) | Sprite derrière le graphisme de premier plan |
| `$D01C` | [`SPMC`](c64-memory#spmc) | Mode multicolore des sprites |
| `$D01D` | [`XXPAND`](c64-memory#xxpand) | Agrandissement horizontal des sprites |
| `$D01E` | [`SPSPCL`](c64-memory#spspcl) | Collisions sprite-sprite (effacé à la lecture) |
| `$D01F` | [`SPBGCL`](c64-memory#spbgcl) | Collisions sprite-fond (effacé à la lecture) |
| `$D020` | [`EXTCOL`](c64-memory#extcol) | Couleur de la bordure |
| `$D021-$D024` | [`BGCOL0`](c64-memory#bgcol0)…[`BGCOL3`](c64-memory#bgcol3) | Couleurs de fond 0 à 3 |
| `$D025-$D026` | [`SPMC0`](c64-memory#spmc0), [`SPMC1`](c64-memory#spmc1) | Couleurs communes aux sprites multicolores |
| `$D027-$D02E` | [`SP0COL`](c64-memory#sp0col)…[`SP7COL`](c64-memory#sp7col) | Couleur de chaque sprite |

#### Détail des registres de contrôle

| Registre | Bit 7 | Bit 6 | Bit 5 | Bit 4 | Bit 3 | Bits 0-2 |
|---|---|---|---|---|---|---|
| `$D011` | RST8 | ECM | BMM | DEN | RSEL | YSCROLL |
| `$D016` | – | – | RES | MCM | CSEL | XSCROLL |

| Bit | Signification |
|---|---|
| RST8 | Bit 8 de la ligne raster (voir [Registre raster](#raster-register)) |
| ECM | Mode couleur de fond étendue (voir [Modes d’affichage](#display-modes)) |
| BMM | Mode bitmap |
| DEN | Affichage actif : 0 remplit tout l’écran de la couleur de la bordure |
| RSEL | 1 = 25 lignes, 0 = 24 lignes (voir [Défilement](#scrolling)) |
| YSCROLL | Défilement fin vertical, de 0 à 7 pixels ; 3 par défaut |
| RES | Sans effet sur les circuits du C64 |
| MCM | Mode multicolore |
| CSEL | 1 = 40 colonnes, 0 = 38 colonnes |
| XSCROLL | Défilement fin horizontal, de 0 à 7 pixels |

Après l’initialisation du KERNAL, `$D011` contient le mode texte, l’affichage actif, 25 lignes et YSCROLL à 3 (`$1B` dans les bits 0-6), et `$D016` 40 colonnes sans défilement (`$08`, relu `$C8`). La liste complète figure dans [Valeurs fixées par le KERNAL](#kernal-init).

## Valeurs fixées par le KERNAL {#kernal-init}

Au reset, puis à chaque RUN/STOP + RESTORE, le KERNAL recopie une table de 47 octets dans `$D000-$D02E` (routine en `$E5A0`, appelée par `CINT`). Valeurs trouvées ensuite par un programme :

| Registre | Écrit | Relu | Signification |
|---|---|---|---|
| `$D000-$D010` | `$00` | `$00` | Tous les sprites en position 0 |
| `$D011` | `$9B` | `$1B` ou `$9B` | Texte, affichage actif, 25 lignes, YSCROLL 3 ; le bit 7 est le bit 8 de la ligne de comparaison |
| `$D012` | `$37` | ligne courante | Ligne de comparaison `$137` (311) |
| `$D015` | `$00` | `$00` | Aucun sprite affiché |
| `$D016` | `$08` | `$C8` | 40 colonnes, pas de multicolore, XSCROLL 0 |
| `$D017`, `$D01B-$D01D` | `$00` | `$00` | Pas d’agrandissement, sprites devant, sprites haute résolution |
| `$D018` | `$14` | `$15` | Écran en `$0400`, caractères en `$1000` (majuscules et graphiques) |
| `$D019` | `$0F` | | Acquitte les quatre indicateurs |
| `$D01A` | `$00` | `$F0` | Aucune interruption du VIC-II autorisée |
| `$D020`, `$D021` | 14, 6 | `$FE`, `$F6` | Bordure bleu clair, fond bleu |
| `$D022-$D024` | 1, 2, 3 | | Fonds supplémentaires : blanc, rouge, cyan |
| `$D025`, `$D026` | 4, 0 | | Couleurs multicolores des sprites : violet, noir |
| `$D027-$D02E` | 1 à 7, puis 12 | | Couleurs des sprites : blanc, rouge, cyan, violet, vert, bleu, jaune, gris |

Deux valeurs méritent une explication :

- **`$D011` et `$D012`.** La ligne de comparaison `$137` (311) n’existe que sur une machine PAL, dont elle est la dernière ligne. Juste après la table, `CINT` attend la ligne 0 et regarde l’indicateur raster de `$D019` : s’il est levé, la ligne 311 a été atteinte et la machine est PAL. Le résultat va dans [`PALNTS`](c64-memory#palnts) (`$02A6` : 1 = PAL, 0 = NTSC), qui choisit ensuite la valeur du timer du CIA 1. La lecture de `$D011` ne donne `$9B` que tant que le faisceau est sur une ligne au-delà de 255. La toute première révision du KERNAL écrivait `$1B` et ne faisait pas ce test : un programme qui fixe `$D012` sans effacer le bit 7 de `$D011` obtient son interruption sur une ligne au-delà de 255, ou jamais en NTSC.
- **Sprite 7.** La table ne compte que 46 octets à elle : le 47e, lu pour `$D02E`, est le premier octet de la table suivante (la lettre `L`, `$4C`), dont les 4 bits de poids faible donnent la couleur 12.

Le KERNAL n’autorise jamais d’interruption du VIC-II : son interruption à 60 Hz vient du CIA 1. Pendant la lecture ou l’écriture d’une cassette, il efface DEN (voir [Écran éteint](#blanking)).

## Bits inutilisés et images des registres {#mirrors}

Le VIC-II ne décode que les 6 bits de poids faible de l’adresse : ses 64 positions de registres se répètent tous les 64 octets dans toute la zone `$D000-$D3FF`. `$D040`, `$D080`… `$D3C0` équivalent tous à `$D000`. Les programmes utilisent normalement le premier exemplaire.

Les positions `$D02F-$D03F` ne contiennent aucun registre : elles se lisent `$FF` et ignorent les écritures. Les bits qui n’existent pas se lisent à 1 :

- les registres de couleur `$D020-$D02E` ne gardent que 4 bits : la bordure à sa couleur par défaut 14 se lit donc `$FE` ;
- les bits 6-7 de `$D016`, le bit 0 de `$D018`, les bits 4-6 de `$D019`, les bits 4-7 de `$D01A`.

Comparer les couleurs après un `AND #$0F`. Écrire dans les registres de collision `$D01E` et `$D01F` n’a aucun effet.

## La palette {#palette}

Le VIC-II dispose de 16 couleurs fixes. Les mêmes codes de 4 bits servent partout : bordure, fonds, RAM couleur, couleurs des sprites et du bitmap.

| Code | Couleur | Code | Couleur |
|---|---|---|---|
| 0 | Noir | 8 | Orange |
| 1 | Blanc | 9 | Marron |
| 2 | Rouge | 10 | Rouge clair |
| 3 | Cyan | 11 | Gris foncé |
| 4 | Violet | 12 | Gris |
| 5 | Vert | 13 | Vert clair |
| 6 | Bleu | 14 | Bleu clair |
| 7 | Jaune | 15 | Gris clair |

Le circuit fabrique ces couleurs à partir de quelques niveaux de luminance et de teintes ; leur aspect exact dépend de la révision du circuit et du moniteur. Certaines paires ont la même luminance (par exemple bleu et marron, ou gris et bleu clair) : elles donnent peu de contraste sur un téléviseur noir et blanc, point à vérifier pour du texte.

Sur la plupart des circuits, les 16 couleurs se répartissent sur 9 niveaux de luminance, du plus sombre au plus clair :

| Niveau | Couleurs |
|---|---|
| 1 | Noir (0) |
| 2 | Bleu (6), marron (9) |
| 3 | Rouge (2), gris foncé (11) |
| 4 | Violet (4), orange (8) |
| 5 | Gris (12), bleu clair (14) |
| 6 | Vert (5), rouge clair (10) |
| 7 | Cyan (3), gris clair (15) |
| 8 | Jaune (7), vert clair (13) |
| 9 | Blanc (1) |

Deux couleurs d’un même niveau ne diffèrent que par leur teinte ; les tout premiers 6569 ont encore moins de niveaux, si bien que davantage de couleurs ont la même clarté. Les fondus de couleurs et les dégradés progressifs parcourent les niveaux dans cet ordre.

Les couleurs à la mise sous tension sont une bordure bleu clair (14), un fond bleu (6) et un texte bleu clair (14).
