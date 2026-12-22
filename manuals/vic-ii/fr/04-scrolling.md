# Fenêtre d’affichage et défilement {#scrolling}

L’image se compose de la **fenêtre d’affichage**, où le graphisme est dessiné, entourée de la **bordure** dans la couleur de `$D020`. Les positions sur l’image s’expriment dans deux systèmes de coordonnées utilisés par les registres :

- verticalement, la **ligne raster**, le numéro lu dans `$D012` (voir [Registre raster](#raster-register)) ;
- horizontalement, la **coordonnée X des sprites**, en pixels, celle qui s’écrit dans les registres des sprites.

## Taille de la fenêtre : 24 ou 25 lignes, 38 ou 40 colonnes {#window-size}

RSEL (bit 3 de `$D011`) et CSEL (bit 3 de `$D016`) réduisent légèrement la fenêtre, afin que le bord qui défile soit caché par la bordure :

| Réglage | Fenêtre | Première et dernière lignes | Premier et dernier X |
|---|---|---|---|
| RSEL = 1 | 25 rangées, 200 lignes | `$33` à `$FA` (51-250) | |
| RSEL = 0 | 24 rangées, 192 lignes | `$37` à `$F6` (55-246) | |
| CSEL = 1 | 40 colonnes, 320 pixels | | 24 à 343 |
| CSEL = 0 | 38 colonnes, 304 pixels | | 31 à 334 |

La fenêtre réduite ne déplace que la bordure : le graphisme reste où il était. En mode 24 rangées, la bordure couvre 4 lignes de plus en haut et 4 en bas ; en mode 38 colonnes, elle couvre 7 pixels de plus à gauche et 9 à droite. La mémoire d’écran contient toujours 25 rangées de 40 caractères.

## Défilement fin {#fine-scroll}

XSCROLL (bits 0-2 de `$D016`) décale le graphisme de 0 à 7 pixels vers la droite. YSCROLL (bits 0-2 de `$D011`) le descend de 0 à 7 lignes ; il agit en choisissant quelles lignes sont des [badlines](#badlines), si bien que la première rangée de caractères commence à la ligne `$30` + YSCROLL. La valeur par défaut 3 la place en `$33`, le haut de la fenêtre de 25 rangées.

Un défilement doux combine ces bits avec une copie de l’écran :

- 1\. Utiliser la fenêtre réduite (38 colonnes pour un défilement horizontal, 24 rangées pour un défilement vertical), afin que la colonne ou la rangée qui entre reste cachée.
- 2\. À chaque image, déplacer le défilement fin d’un pixel (ou plus, pour aller vite).
- 3\. Quand il dépasse la fin de sa plage (de 0 à 7 en défilant vers la gauche), le remettre au départ et déplacer tout l’écran, et la RAM couleur si nécessaire, d’un caractère, puis dessiner la nouvelle colonne ou rangée dans le bord caché.

Le déplacement grossier doit se faire pendant que le faisceau ne dessine pas la zone copiée, sinon l’écran se déchire. Les solutions courantes : copier en deux moitiés en suivant le faisceau, ou préparer l’écran déplacé dans un second tampon et basculer `$D018` en même temps que le défilement fin. La RAM couleur ne peut pas avoir de second tampon : il faut la déplacer en une seule image, ou la garder constante.

Écrire XSCROLL et YSCROLL pendant que le faisceau est dans la bordure (depuis une interruption raster en bas de l’écran), pour qu’aucune image ne soit dessinée à moitié avec l’ancienne valeur.

## Écran éteint {#blanking}

Mettre DEN à 0 (bit 4 de `$D011`) remplit toute l’image de la couleur de la bordure. DEN est examiné à la ligne `$30` : s’il reste à 0 pendant toute cette ligne, aucune badline n’a lieu dans l’image, le VIC-II cesse de prendre des cycles au processeur, qui tourne alors à pleine vitesse. Les chargeurs de disque et de cassette et les longs calculs s’en servent ; le KERNAL met DEN à 0 pendant la lecture ou l’écriture d’une cassette, et le remet à 1 à la fin.

Le changement prend effet à l’image suivante : remettre DEN à 1 au milieu d’une image ne rétablit pas le graphisme avant la ligne `$30` de la suivante.
