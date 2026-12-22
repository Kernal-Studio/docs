# Chronologie {#timing}

Le VIC-II produit l’horloge de toute la machine : le processeur avance au rythme d’un caractère de 8 pixels. Chaque cycle d’horloge a deux moitiés. Dans la première (phi1), le VIC-II lit la mémoire : données de caractères ou de bitmap, pointeurs et données des sprites, ou adresse de rafraîchissement de la DRAM. Dans la seconde (phi2), le processeur dispose normalement du bus. Ce partage ne coûte rien au processeur, sauf sur les lignes où le VIC-II a aussi besoin de la seconde moitié : il arrête alors le processeur.

## Lignes et images {#frame-timing}

| | PAL | NTSC |
|---|---|---|
| Circuit, première génération | 6569 | 6567R8 |
| Circuit, génération récente | 8565 | 8562 |
| Horloge du processeur | 985 248 Hz | 1 022 727 Hz |
| Cycles par ligne | 63 | 65 |
| Lignes par image | 312 | 263 |
| Cycles par image | 19 656 | 17 095 |
| Images par seconde | environ 50,1 | environ 59,8 |

Les toutes premières machines NTSC ont un 6567R56A, avec 64 cycles par ligne et 262 lignes ; les programmes au cycle près pour le NTSC visent en général le 6567R8.

En coordonnées X des sprites, une ligne compte 8 pixels par cycle : 504 positions en PAL, 520 en NTSC. Seule une partie des lignes, et de chaque ligne, est visible : le reste correspond au retour du faisceau du moniteur. Le nombre de cycles d’une image est ce qu’un programme doit partager entre son propre travail et le VIC-II.

## Badlines {#badlines}

L’écran texte fournit 40 octets de mémoire d’écran et 40 de RAM couleur par rangée de caractères. Le VIC-II les lit une seule fois, sur la première ligne de la rangée, et les garde dans un tampon interne pour les 7 lignes suivantes. Comme sa moitié phi1 est déjà occupée par les données de caractères, il prend aussi la moitié phi2 pendant 40 cycles : le processeur est arrêté. Une telle ligne est une **badline**.

Une ligne est une badline quand toutes ces conditions sont réunies :

- la ligne raster est comprise entre `$30` et `$F7` ;
- ses 3 bits de poids faible sont égaux à YSCROLL (bits 0-2 de `$D011`) ;
- DEN (bit 4 de `$D011`) a été à 1 pendant au moins un cycle de la ligne `$30` dans cette image.

Avec YSCROLL à 3 par défaut, les badlines sont `$33`, `$3B`, `$43`… `$F3` : 25 par image, une par rangée de caractères. Les modes bitmap ont aussi des badlines : les octets d’écran y donnent les couleurs.

Sur une badline PAL, le VIC-II lit l’écran pendant les cycles 15 à 54. Il prévient le processeur 3 cycles plus tôt (voir [BA et AEC](#ba-aec)) : le processeur perd ainsi entre 40 et 43 des 63 cycles, selon l’instruction en cours. Un code minuté en comptant les cycles doit compter les badlines qu’il traverse, ou les éviter.

Comme la condition est examinée à chaque cycle, un programme peut créer une badline là où il n’y en aurait pas, ou en empêcher une, en écrivant YSCROLL au bon moment. Les effets de démo [FLD](#fld), [FLI](#fli), [VSP](#vsp) et [line crunch](#line-crunch) en découlent tous.

## DMA des sprites {#sprite-dma}

Chaque sprite affiché sur une ligne demande 4 lectures par ligne : son pointeur et 3 octets de forme. Le pointeur et un octet utilisent phi1, les deux autres octets utilisent les moitiés phi2 de deux cycles, que le processeur perd.

Ces cycles occupent des places fixes dans la ligne. En PAL, le pointeur du sprite 0 est lu au cycle 58, et les sprites suivants se succèdent tous les 2 cycles : les sprites 0 à 2 à la fin de la ligne, les sprites 3 à 7 au début de la suivante. Comme pour les badlines, le processeur est prévenu 3 cycles avant le premier sprite.

Le coût sur une ligne où des sprites sont affichés est à peu près :

| Sprites sur la ligne | Cycles perdus |
|---|---|
| Aucun | 0 |
| Un | environ 5 (2, plus les 3 cycles d’avertissement) |
| Les huit | environ 19 (16, plus 3) |

Des sprites de numéros voisins partagent les cycles d’avertissement ; des sprites éloignés (par exemple 0 et 7) peuvent avoir chacun besoin des leurs. Ces cycles s’ajoutent à ceux d’une badline quand les deux tombent sur la même ligne.

## BA et AEC {#ba-aec}

Deux signaux du VIC-II contrôlent le processeur :

- **BA** (bus available) passe à 0 trois cycles avant que le VIC-II ait besoin de phi2. Il est relié à l’entrée RDY du 6510, qui s’arrête alors à son prochain cycle de **lecture**. Les écritures ne sont pas arrêtées, et une instruction peut écrire jusqu’à 3 cycles de suite (une interruption empile 3 octets, `JSR` 2, une instruction de lecture-modification-écriture écrit deux fois) : les 3 cycles d’avertissement laissent ces écritures se terminer.
- **AEC** (address enable control) donne le bus d’adresses au VIC-II. Il est à 0 dans chaque moitié phi1 et, quand BA est à 0 et que les 3 cycles sont écoulés, en phi2 aussi.

Le processeur s’arrête donc à sa première lecture après le passage de BA à 0 : 3 cycles avant que le VIC-II prenne le bus, ou moins s’il avait encore des écritures à faire. Le nombre de cycles perdus varie avec l’instruction en cours, une source de plus de [gigue](#raster-jitter) pour une routine raster.

## Deux générations du VIC-II {#generations}

Le VIC-II a été fabriqué en deux générations, compatibles pour presque tous les programmes :

| Standard | Première génération | Génération récente |
|---|---|---|
| PAL | 6569 | 8565 |
| NTSC | 6567R8 | 8562 |

La première génération équipe le C64 d’origine (la « boîte à pain ») ; la récente, le C64C et les dernières cartes mères. Chronologie, modes et registres sont identiques. Les différences qu’un programmeur peut rencontrer :

- **Points gris.** Sur les circuits récents, écrire dans un registre de couleur (`$D020-$D02E`, même avec la valeur qu’il contient déjà) rend gris clair, pendant un pixel, le point dessiné avec ce registre à cet instant. Les barres de couleur qui changent `$D020` ou `$D021` dans la zone visible montrent alors de petites marques grises. Une écriture faite pendant que le registre n’est pas dessiné (par exemple la couleur de fond pendant que le faisceau est dans la bordure) ne laisse aucune marque.
- **Crayon optique.** La position X mémorisée dans `$D013` est inférieure de un sur les circuits récents.
- **Couleurs.** Les couleurs paraissent légèrement différentes à l’écran.
- **Changements de mode au milieu d’une ligne** (écriture d’ECM, BMM ou MCM pendant que la ligne est dessinée) : ils apparaissent à des pixels légèrement différents, ce qui ne compte que pour les effets au cycle près.
