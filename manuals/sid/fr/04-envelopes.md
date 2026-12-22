# Enveloppes {#envelopes}

Chaque voix possède un générateur d’enveloppe : un niveau de 8 bits, de 0 (silence) à 255 (plein), qui multiplie la forme d’onde. Le niveau suit quatre phases, attaque, déclin, maintien et relâchement (ADSR en anglais : attack, decay, sustain, release), réglées par deux registres par voix :

| Registre | Bits 4-7 | Bits 0-3 |
|---|---|---|
| `$D405` / `$D40C` / `$D413` | Vitesse d’attaque | Vitesse de déclin |
| `$D406` / `$D40D` / `$D414` | Niveau de maintien | Vitesse de relâchement |

ENV3 (`$D41C`) montre le niveau courant de la voix 3 (voir [ENV3](#env3)).

## GATE et les quatre phases {#adsr-phases}

Le bit GATE (bit 0 du registre de contrôle) pilote l’enveloppe :

- **GATE 0 → 1** : l’**attaque** commence. Le niveau monte linéairement de sa valeur du moment jusqu’à 255, à la vitesse d’attaque.
- Arrivé à 255, le **déclin** commence : le niveau descend à la vitesse de déclin jusqu’au niveau de maintien.
- Le niveau reste ensuite au niveau de **maintien** tant que GATE reste à 1.
- **GATE 1 → 0** : le **relâchement** commence, à tout moment. Le niveau descend à la vitesse de relâchement jusqu’à 0, depuis là où il se trouvait : une note relâchée pendant son attaque passe directement au relâchement.

Remarques sur ce fonctionnement :

- L’attaque part du niveau du moment, pas de 0. Une note lancée pendant le relâchement de la précédente commence plus fort.
- Pour lancer une nouvelle note sur une voix, GATE doit d’abord repasser à 0 : réécrire 1 par-dessus un 1 ne fait rien. Un lecteur qui laisse GATE à 1 entre deux notes ne change que la hauteur (un legato).
- Une fois que le niveau atteint 0 pendant un déclin ou un relâchement, il reste à 0 jusqu’à l’attaque suivante.
- L’enveloppe ne dépend ni de la forme d’onde ni de TEST : une voix sans forme d’onde a quand même une enveloppe, qu’ENV3 montre pour la voix 3.

## Vitesses {#envelope-rates}

Chaque vitesse est une valeur de 4 bits. Les durées nominales (pour une horloge de 1 MHz) sont :

| Valeur | Attaque (0 à 255) | Déclin et relâchement (255 à 0) | Cycles par pas |
|---|---|---|---|
| 0 | 2 ms | 6 ms | 9 |
| 1 | 8 ms | 24 ms | 32 |
| 2 | 16 ms | 48 ms | 63 |
| 3 | 24 ms | 72 ms | 95 |
| 4 | 38 ms | 114 ms | 149 |
| 5 | 56 ms | 168 ms | 220 |
| 6 | 68 ms | 204 ms | 267 |
| 7 | 80 ms | 240 ms | 313 |
| 8 | 100 ms | 300 ms | 392 |
| 9 | 250 ms | 750 ms | 977 |
| 10 | 500 ms | 1,5 s | 1 954 |
| 11 | 800 ms | 2,4 s | 3 126 |
| 12 | 1 s | 3 s | 3 907 |
| 13 | 3 s | 9 s | 11 720 |
| 14 | 5 s | 15 s | 19 532 |
| 15 | 8 s | 24 s | 31 251 |

L’horloge PAL étant un peu plus lente que 1 MHz, les durées réelles sont environ 1,5 % plus longues en PAL, 2 % plus courtes en NTSC.

Le déclin et le relâchement durent trois fois plus longtemps que l’attaque parce qu’ils ne sont pas linéaires (voir [Décroissance exponentielle](#exponential-decay)). La durée de déclin correspond à une descente de 255 à 0 ; un déclin qui s’arrête à un niveau de maintien est plus court.

## Niveau de maintien {#sustain}

La valeur de maintien (bits 4-7 de `$D406`) est un niveau, pas une vitesse : le déclin s’arrête quand l’enveloppe atteint cette valeur multipliée par 17, c’est-à-dire le quartet répété dans les deux moitiés de l’octet.

| Maintien | Niveau |
|---|---|
| 0 | `$00` : la note s’éteint après le déclin |
| 1 | `$11` |
| 8 | `$88` : environ la moitié |
| 15 | `$FF` : aucun déclin |

Avec un maintien de 15, le déclin est sauté et la note reste au niveau maximal ; avec un maintien de 0, la note s’éteint d’elle-même après son attaque et son déclin, même si GATE reste à 1, ce qui convient aux sons percussifs.

## Décroissance exponentielle {#exponential-decay}

L’attaque est linéaire. Le déclin et le relâchement imitent une décroissance exponentielle : plus le niveau est bas, plus il descend lentement. Le circuit y parvient en ralentissant les pas quand le niveau franchit certaines valeurs :

| Niveau | Cycles par pas |
|---|---|
| `$FF` à `$5D` | période de la vitesse × 1 |
| `$5D` à `$36` | période de la vitesse × 2 |
| `$36` à `$1A` | période de la vitesse × 4 |
| `$1A` à `$0E` | période de la vitesse × 8 |
| `$0E` à `$06` | période de la vitesse × 16 |
| `$06` à `$00` | période de la vitesse × 30 |

Le diviseur change quand le niveau atteint l’une de ces valeurs, en descendant mais aussi en montant : une attaque interrompue au-dessus de `$5D` garde le diviseur qu’elle avait, si bien que son relâchement peut commencer plus lentement que prévu.

## Le bogue de l’ADSR {#adsr-bug}

Chaque enveloppe possède un compteur de vitesse de 15 bits qui compte les cycles et le compare à la période de la vitesse courante (les « cycles par pas » du [tableau des vitesses](#envelope-rates)). Quand il lui est **égal**, l’enveloppe fait un pas et le compteur repart de 0.

La comparaison est une égalité, et le compteur n’est pas remis à zéro quand la vitesse change. Si le programme choisit une vitesse plus rapide (une période plus courte) alors que le compteur a déjà dépassé cette période, le compteur ne correspond pas : il continue jusqu’à `$7FFF`, repasse à 0 et seulement alors correspond. Pendant ce temps, jusqu’à 32 768 cycles (environ 33 ms, deux images), l’enveloppe ne bouge pas.

C’est le célèbre **bogue de l’ADSR** : une note démarre parfois en retard, voire pas du tout si elle est courte, selon l’endroit où se trouvait le compteur. Cela arrive typiquement quand une note commence (GATE à 1, attaque rapide) juste après un déclin ou un relâchement lent, ou quand les registres AD/SR reçoivent des valeurs plus rapides pendant qu’une note joue.

La vitesse utilisée change :

- quand GATE passe à 1 (vitesse d’attaque) ;
- à la fin de l’attaque (vitesse de déclin) ;
- quand GATE passe à 0 (vitesse de relâchement) ;
- quand AD ou SR est écrit, pour la vitesse de la phase en cours.

## Redémarrage forcé {#hard-restart}

Les lecteurs de musique évitent le bogue de l’ADSR par un **redémarrage forcé** (hard restart) : peu avant chaque nouvelle note, deux ou trois images à l’avance, ils mettent l’enveloppe dans un état connu, pour que le compteur soit bas quand l’attaque suivante commence.

Une façon courante :

- deux images avant la note : écrire `$00` dans AD et dans SR, et effacer GATE. L’enveloppe se relâche alors à la vitesse la plus rapide (9 cycles par pas) et tombe à 0 ; si le compteur avait dépassé 9, il fait un tour complet, ce qui prend au plus 33 ms, moins de deux images ;
- à la note : écrire la fréquence et le nouvel AD, puis le registre de contrôle avec GATE à 1, puis le nouveau SR.

Les lecteurs diffèrent par les valeurs écrites pendant le redémarrage et par le nombre d’images d’avance ; le principe reste le même : une vitesse rapide, assez longtemps avant la note. En contrepartie, chaque note est un peu écourtée, ce qui s’entend à peine à un tempo habituel. Le [lecteur de musique](#recipe-player) des recettes utilise cette méthode.
