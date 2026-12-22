# Lire le SID {#reading}

Quatre registres peuvent être lus : deux donnent l’état de la voix 3, deux la position de potentiomètres branchés sur un port de commande.

| Adresse | Nom | Contenu |
|---|---|---|
| `$D419` | POTX | Potentiomètre X du port de commande choisi |
| `$D41A` | POTY | Potentiomètre Y du port de commande choisi |
| `$D41B` | OSC3 | 8 bits de poids fort de la forme d’onde de la voix 3 |
| `$D41C` | ENV3 | Niveau d’enveloppe de la voix 3 |

## OSC3 {#osc3}

`$D41B` ([RANDOM](c64-memory#random) dans la carte mémoire) renvoie les 8 bits de poids fort de la sortie de forme d’onde de la voix 3, avant l’enveloppe : la valeur ne dépend ni de GATE, ni de l’enveloppe, ni du volume. Avec la dent de scie, elle montre l’octet haut de l’accumulateur ; avec le triangle, une valeur qui monte et descend ; avec l’impulsion, `$00` ou `$FF` ; avec le bruit, un octet pseudo-aléatoire.

La voix 3 peut donc servir de source de modulation : un programme lit OSC3 à chaque image et l’ajoute à la hauteur d’une autre voix (vibrato), à une largeur d’impulsion ou à la coupure du filtre. La voix 3 est en général rendue muette par [3OFF](#filter-modes) (ou par son enveloppe à 0) pendant cet usage.

Sur le **8580**, OSC3 montre la forme d’onde telle qu’elle était un cycle plus tôt (pour les formes calculées à partir de l’accumulateur ; le bruit est à l’heure). Cela ne compte que pour les programmes qui le lisent au cycle près, comme les routines qui détectent le modèle.

## ENV3 {#env3}

`$D41C` ([ENV3](c64-memory#env3) dans la carte mémoire) renvoie le niveau d’enveloppe courant de la voix 3, de 0 à 255. Il suit l’attaque, le déclin, le maintien et le relâchement réglés pour la voix 3, sous la conduite de son bit GATE, même quand la voix 3 ne produit aucun son (pas de forme d’onde, ou 3OFF).

Un programme peut s’en servir comme enveloppe pour autre chose : le recopier, mis à l’échelle, dans la coupure du filtre à chaque image fait s’ouvrir et se fermer le filtre au rythme des notes de la voix 3 ; de même pour la largeur d’impulsion d’une autre voix.

## Nombres aléatoires {#random-numbers}

La forme d’onde bruit de la voix 3 est une source commode de nombres aléatoires :

- régler la fréquence de la voix 3 sur une valeur élevée, par exemple `$FFFF` ;
- choisir la forme d’onde bruit dans `$D412` (`$80`, GATE à 0 suffit) ;
- lire `$D41B` chaque fois qu’un octet aléatoire est nécessaire.

Avec GATE à 0, l’enveloppe de la voix 3 reste à 0 : rien ne s’entend et 3OFF est inutile.

Le registre de bruit se décale chaque fois que le bit 19 de l’accumulateur monte : avec une fréquence de `$FFFF`, environ tous les 16 cycles. Deux lectures plus rapprochées renvoient la même valeur, et des lectures à intervalle régulier peuvent faire apparaître des motifs. Pour des octets lus dans une boucle serrée, mêler une autre source (une minuterie, la ligne de balayage) ou espacer les lectures.

Comme indiqué dans [Le registre de bruit](#noise-register), choisir le bruit avec une autre forme d’onde vide le registre. Un programme qui n’écrit jamais que `$80` dans `$D412` ne rencontre pas ce problème.

## Paddles {#paddles}

Chaque port de commande possède deux lignes de potentiomètre, POTX et POTY. Les paddles (deux par port : la paddle 1 sur POTX, la paddle 2 sur POTY) et d’autres périphériques les utilisent. Le SID mesure la résistance sur ces lignes et donne une valeur de 0 à 255 dans `$D419` (POTX) et `$D41A` (POTY). Une ligne sur laquelle rien n’est branché lit `$FF`.

Le SID n’a qu’une paire d’entrées ; un commutateur analogique choisit le port mesuré. Les bits 6 et 7 du port A du CIA 1 (`$DC00`, [CIAPRA](c64-memory#ciapra)) le commandent :

| Bits 7-6 de `$DC00` | Port mesuré |
|---|---|
| `01` | port 1 |
| `10` | port 2 |

Les deux bits doivent être des sorties dans le registre de direction `$DC02` ([CIDDRA](c64-memory#ciddra)), ce qui est le cas après l’initialisation du KERNAL. Avec les deux bits à 1, les deux ports sont reliés à la fois et la plus faible résistance l’emporte ; avec les deux à 0, rien n’est mesuré.

Le SID mesure les lignes selon un cycle de **512 cycles d’horloge** : la valeur lue reste la même pendant toute une période, puis change. Après être passé à un autre port, attendre au moins deux périodes (environ 1 000 cycles) avant de lire, pour être sûr que la valeur vient du nouveau port.

Le KERNAL écrit dans `$DC00` en lisant le clavier pendant son interruption, ce qui change la sélection ; entre deux lectures, il y laisse `$7F`, qui sélectionne le port 1. Un programme qui lit des paddles masque donc les interruptions (`SEI`) ou les lit depuis sa propre routine d’interruption : choisir le port, attendre, puis lire.

Les boutons de tir des paddles ne passent pas par le SID : ils utilisent les lignes de joystick du port, lues par le CIA 1 comme un joystick. Le bouton de la paddle 1 est la ligne « gauche » (bit 2), celui de la paddle 2 la ligne « droite » (bit 3), dans `$DC01` pour le port 1 et `$DC00` pour le port 2.

Tourner une paddle dans le sens des aiguilles d’une montre diminue sa résistance : la valeur lue baisse.

## Souris 1351 {#mouse}

La souris Commodore 1351, dans son mode normal (proportionnel), utilise aussi POTX et POTY, mais ne donne pas une position : elle donne deux compteurs qui bougent avec la souris.

- Les bits 1-6 de POTX et POTY contiennent un compteur de 6 bits pour le mouvement horizontal et pour le mouvement vertical. Le bit 0 n’est pas fiable et le bit 7 n’est pas utilisé.
- Un programme lit les deux registres régulièrement, par exemple une fois par image, et soustrait la valeur précédente pour obtenir le mouvement depuis la dernière lecture, en tenant compte du rebouclage du compteur de 6 bits (une différence de plus de la moitié de l’étendue est un mouvement dans l’autre sens).
- Déplacer la souris vers le haut augmente le compteur vertical.
- Le bouton gauche est la ligne de tir du port (bit 4), le bouton droit la ligne « haut » (bit 0), lues par le CIA 1 comme un joystick.

Comme pour les paddles, le port doit être choisi par les bits 6-7 de `$DC00`, et les compteurs sont mis à jour une fois par période de 512 cycles : les lire plus souvent n’apporte rien de nouveau.
