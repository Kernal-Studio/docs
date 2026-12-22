# Astuces de bordure et effets de démo {#effects}

Beaucoup d’effets vus dans les jeux et les démos ne sont pas des fonctions du VIC-II mais des conséquences de son fonctionnement, découvertes par des programmeurs qui ont modifié des registres à des moments inhabituels. Ce chapitre explique le principe des plus connus ; chacun demande une chronologie précise, en général un [raster stable](#raster-jitter), et s’étudie au mieux sur un exemple qui fonctionne, exécuté pas à pas dans le débogueur.

## Découpages raster {#raster-splits}

L’astuce la plus simple : le VIC-II utilise ses registres au fur et à mesure qu’il dessine, si bien qu’une valeur changée à une ligne donnée s’applique à partir de cette ligne. Avec des interruptions raster à plusieurs lignes, un même écran peut avoir :

- des couleurs de fond et de bordure différentes par bandes (barres de couleur, ciel et sol colorés) ;
- un bitmap en haut et du texte en bas, en changeant les bits de mode et `$D018` ;
- un autre jeu de caractères ou un autre écran pour un panneau d’état ;
- une zone qui défile à côté d’une zone fixe, en changeant XSCROLL pour certaines lignes seulement.

Les changements entre deux rangées de caractères, ou dans la bordure, ne demandent aucune précision particulière. À l’intérieur d’une rangée, le changement apparaît au milieu de la ligne, sauf s’il est fait au bon cycle.

## État inactif {#idle-state}

En dehors des rangées de caractères (au-dessus de la première, au-dessous de la dernière, et dans les trous créés par les effets ci-dessous), le VIC-II est en **état inactif** (idle) : il ne lit pas l’écran et affiche, sur chaque ligne, l’octet situé au décalage `$3FFF` de sa banque (`$39FF` avec ECM à 1). Ses bits à 1 sont dessinés en noir sur la couleur de fond.

Cet octet apparaît dans les bordures ouvertes et dans les trous de FLD sous forme de rayures noires. Les programmes le mettent à 0 (fond uni), ou s’en servent volontairement comme motif bon marché. Dans la banque 0, il se trouve en `$3FFF`, dans la banque 3 en `$FFFF`, sous le KERNAL.

## Ouvrir les bordures haute et basse {#open-borders}

La bordure verticale commence quand le faisceau atteint le bas de la fenêtre d’affichage, que le VIC-II compare à **une seule** ligne : `$FB` en 25 rangées, `$F7` en 24. Si le programme passe en 24 rangées (RSEL à 0) pendant que le faisceau se trouve entre ces deux lignes, le VIC-II a déjà dépassé `$F7` et ne comparera pas à `$FB` : la bordure ne se ferme jamais, et toute l’image jusqu’au haut de la fenêtre suivante n’a plus de bordure haute ni basse.

- 1\. Une interruption raster sur une ligne entre `$F8` et `$FA` met à 0 le bit 3 de `$D011`.
- 2\. Plus loin dans l’image, après la ligne `$FB` et avant la ligne `$F7` suivante, le remettre à 1 (par exemple en haut de l’écran).

Des sprites peuvent alors s’afficher dans les bordures haute et basse ; la zone graphique y montre l’[octet inactif](#idle-state). Garder le bit 7 de `$D011` (bit 8 de la ligne de comparaison) correct en l’écrivant.

## Ouvrir les bordures latérales {#side-borders}

Le même principe fonctionne horizontalement : les bords gauche et droit de la fenêtre sont comparés à des positions fixes de chaque ligne, et un passage en 38 colonnes (CSEL à 0) entre les deux bords droits possibles garde la bordure ouverte pour le reste de la ligne. Le passage doit être répété, puis annulé, à **chaque** ligne, quelques cycles avant la fin de la ligne visible, ce qui demande une boucle au cycle près sur toute la hauteur. Les badlines laissent peu de cycles et modifient la durée de la boucle : ces effets utilisent donc souvent les bordures haute et basse ouvertes, où il n’y a pas de badline, ou le [FLD](#fld). Les sprites s’affichent alors sur toute la largeur de l’image.

## FLD : flexible line distance {#fld}

Sur la ligne qui précède une badline, le programme change YSCROLL pour que les bits de poids faible de la ligne suivante ne correspondent plus : la badline n’a pas lieu, et le VIC-II reste en état inactif. En répétant l’opération ligne après ligne, les rangées de caractères suivantes descendent sur l’écran, d’autant de lignes que voulu, sans déplacer un octet de mémoire. Quand le programme s’arrête, la prochaine ligne qui correspond devient une badline et l’affichage reprend là où il en était.

Les trous de FLD montrent l’[octet inactif](#idle-state). Comme il n’y a pas de badline dans le trou, le processeur dispose même de plus de cycles. Les logos qui rebondissent et les écrans qui glissent depuis le bas sont souvent du FLD.

## FLI : flexible line interpretation {#fli}

Normalement, les octets d’écran, qui donnent les couleurs de chaque case, sont lus une fois par rangée de caractères. Le FLI force une badline à **chaque** ligne, en donnant à YSCROLL les bits de poids faible de la ligne qui arrive, et change `$D018` à chaque ligne pour désigner un écran différent. Le VIC-II lit alors de nouvelles couleurs pour chaque ligne de pixels de chaque case : en mode bitmap multicolore, chaque bloc de 4 × 1 reçoit ses deux couleurs d’écran propres, au lieu de chaque case de 4 × 8.

Le coût est élevé : 40 cycles pris à chaque ligne de la zone FLI, ce qui laisse peu de temps pour autre chose. Les 3 colonnes de caractères de gauche de chaque ligne montrent des couleurs fausses (le « bug du FLI »), parce que le VIC-II commence à lire avant que le processeur ait rendu le bus ; les images les laissent en général vides ou les couvrent de sprites. Une image FLI demande un écran par ligne de pixels d’une case, soit 8 Ko d’écrans à côté des 8 Ko du bitmap.

## VSP : variable screen position {#vsp}

Une badline forcée au milieu d’une ligne, après le point où la rangée commencerait normalement, fait commencer la lecture de l’écran en retard. Tout l’affichage qui suit est décalé vers la droite d’autant de caractères que de cycles de retard. Combiné avec XSCROLL, l’écran peut défiler horizontalement de n’importe quelle quantité sans copier la mémoire d’écran, ce qui rend possibles des jeux à défilement très rapide.

Le VSP présente un danger connu : sur certaines machines, la badline lancée à un moment inhabituel peut corrompre des octets de la RAM, selon les puces mémoire et leur chronologie. Les programmes qui l’utilisent tiennent les données critiques à l’écart des adresses touchées, ou emploient des variantes reconnues sûres.

## Line crunch {#line-crunch}

L’inverse du FLD : en annulant la condition de badline au bon moment sur la première ligne d’une rangée de caractères, le programme fait quitter cette rangée au VIC-II après une seule ligne pour passer à la suivante. Chaque rangée ainsi écrasée remonte le reste de l’écran d’une rangée de caractères en ne prenant qu’une ligne raster. En haut de l’écran, cela fait défiler l’affichage verticalement par rangées entières sans déplacer la mémoire ; avec le VSP, cela permet de défiler dans toutes les directions sur une grande carte.
