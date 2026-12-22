# Formes d’onde {#waveforms}

Les bits 4 à 7 du registre de contrôle choisissent la forme d’onde de la voix. Chaque forme d’onde est une valeur de 12 bits calculée à partir de l’accumulateur de l’oscillateur (ou, pour le bruit, à partir d’un registre à décalage qu’il entraîne). OSC3 (`$D41B`) montre les 8 bits de poids fort de la forme d’onde de la voix 3 : c’est le moyen le plus simple d’observer ces formes (voir [OSC3](#osc3)).

## Les quatre formes de base {#basic-waveforms}

| Forme d’onde | Bit | Allure | Son |
|---|---|---|---|
| Triangle | 4 | monte pendant la première moitié de la période, descend pendant la seconde | doux, proche d’une flûte |
| Dent de scie | 5 | monte pendant toute la période, puis retombe à 0 | brillant, cuivré |
| Impulsion | 6 | haute ou basse, selon la [largeur d’impulsion](#pulse-width) | creux (carré) à fin et nasillard |
| Bruit | 7 | valeurs pseudo-aléatoires | souffle, percussions, explosions, vent |

Le triangle et la dent de scie ont la même fréquence pour la même valeur : le triangle monte deux fois plus vite et redescend dans la même période.

Le **bruit** provient d’un registre à décalage de 23 bits (à rétroaction linéaire). Il se décale chaque fois que le bit 19 de l’accumulateur passe de 0 à 1, soit 16 fois par période de l’oscillateur, et huit de ses bits forment la sortie. La valeur de fréquence règle donc la « couleur » du bruit : les petites valeurs donnent un grondement, les grandes un souffle. La séquence ne se répète qu’après des millions de pas.

## Formes d’onde combinées {#combined-waveforms}

Plusieurs bits de forme d’onde peuvent être mis à 1 en même temps. Le résultat n’est **pas** le ET logique des formes d’onde, contrairement à ce qui est souvent écrit : les sorties des générateurs sont reliées entre elles dans le circuit et se tirent mutuellement vers le bas d’une façon qui dépend des propriétés analogiques du circuit. Le résultat est en général plus faible que chacune des formes, avec un timbre propre.

| Valeur (GATE à 1) | Combinaison |
|---|---|
| `$31` | triangle + dent de scie |
| `$51` | impulsion + triangle |
| `$61` | impulsion + dent de scie |
| `$71` | impulsion + triangle + dent de scie |

À savoir avant de les utiliser :

- Le **6581** et le **8580** donnent des résultats différents. Sur le 6581, la plupart des combinaisons sont faibles, certaines presque muettes ; sur le 8580, elles sont plus fortes et plus pleines. Chaque 6581 diffère aussi un peu du suivant.
- Les combinaisons avec l’impulsion ne sonnent que lorsque l’impulsion est haute : elles dépendent donc aussi de la largeur d’impulsion.
- Sur le 6581, une combinaison avec la dent de scie peut retenir l’oscillateur : tant que le bit de poids fort de la sortie combinée vaut 0, le bit de poids fort de l’accumulateur est maintenu à 0, si bien que la forme d’onde n’atteint jamais la moitié haute de son cycle.
- Combiner le **bruit** avec une autre forme d’onde vide le registre de bruit (voir [Le registre de bruit](#noise-register)). L’éviter, ou relancer le bruit ensuite avec le bit TEST.

## Le bit TEST {#test-bit}

Tant que le bit 3 du registre de contrôle (TEST) vaut 1 :

- l’accumulateur est maintenu à 0, quelle que soit la valeur de fréquence ;
- la sortie impulsion est haute ;
- le registre de bruit ne se décale plus.

Quand TEST revient à 0, l’oscillateur repart de 0. Usages :

- **redémarrer la forme d’onde** à une phase connue, par exemple au début de chaque note, pour qu’une note commence toujours de la même façon ;
- **aligner des voix** : mettre puis effacer TEST sur plusieurs voix avec les mêmes instructions les fait partir en phase ;
- **relancer le bruit** après qu’une forme combinée l’a vidé (ci-dessous) ;
- certains lecteurs d’échantillons et certaines routines de redémarrage forcé (voir [Redémarrage forcé](#hard-restart)).

TEST n’agit pas sur l’enveloppe : une voix avec TEST et GATE à 1 a toujours son enveloppe en marche.

## Le registre de bruit {#noise-register}

Le registre de bruit de 23 bits ne produit du bruit que s’il contient un mélange de 0 et de 1. Deux choses modifient son contenu d’une façon qu’un programme peut remarquer :

- **Les formes combinées le vident.** Quand le bruit est choisi avec une autre forme d’onde, chaque bit du registre qui alimente la sortie est effacé dès que la sortie combinée a un 0 à cet endroit. Au bout d’un court moment, le registre ne contient plus que des 0 et y reste : la sortie bruit est muette, même quand le bruit est de nouveau choisi seul.
- **Maintenir TEST le remplit.** Tant que TEST est maintenu, le registre se remplit lentement de 1 à partir de son bit le plus bas. Sur le 6581, les premiers bits changent après environ 35 000 cycles (environ 36 ms) et le registre est plein après quelque 60 000 cycles ; sur le 8580, cela prend plusieurs secondes. Relâcher TEST décale alors le registre une fois et le bruit repart.

Pour récupérer le bruit après une combinaison, maintenir donc TEST pendant trois ou quatre images (60 000 cycles ou plus) sur le 6581 ; sur le 8580, cela prend plusieurs secondes, et mieux vaut ne jamais combiner le bruit avec une autre forme d’onde. Ces délais sont approximatifs et peuvent varier d’un circuit à l’autre.

## Synchronisation {#sync}

Quand SYNC (bit 1 du registre de contrôle) est à 1, l’accumulateur de la voix est remis à 0 chaque fois que le bit de poids fort de l’accumulateur de sa voix **source** passe de 0 à 1, soit une fois par période de la source. Les sources sont fixes :

| Voix | Synchronisée par |
|---|---|
| 1 | la voix 3 |
| 2 | la voix 1 |
| 3 | la voix 2 |

La voix synchronisée s’entend alors à la fréquence de la source, mais avec un timbre fixé par sa propre fréquence : plus celle-ci est haute au-dessus de la source, plus le son est riche en harmoniques. Balayer la fréquence de la voix synchronisée pendant que la source reste sur une note donne le son classique de « sync lead ».

La source ne fait que prêter son oscillateur : sa forme d’onde, son enveloppe et son GATE n’ont pas d’importance, et elle peut rester muette (enveloppe à 0) pendant qu’elle entraîne l’autre voix.

## Modulation en anneau {#ring-modulation}

Quand RING (bit 2 du registre de contrôle) est à 1 et que la voix joue le **triangle**, son triangle est retourné pendant la moitié de chaque période de la voix source (mêmes sources que pour la [synchronisation](#sync) : la voix 1 par la voix 3, la 2 par la 1, la 3 par la 2). Le résultat contient la somme et la différence des deux fréquences au lieu des fréquences elles-mêmes : sons métalliques, de cloche, de gong.

- La modulation en anneau n’agit que sur le triangle. Avec une autre forme d’onde seule, le bit RING n’a aucun effet.
- Comme pour la synchronisation, la voix source ne fait que prêter son oscillateur et peut rester muette.
- Des fréquences dans des rapports simples (1:2, 2:3) donnent des résultats plus musicaux ; des fréquences sans rapport donnent des sons inharmoniques, de cloche.

La valeur `$15` choisit le triangle avec RING et GATE à 1 ; `$13` le triangle avec SYNC ; `$17` les deux.
