# Le magnétophone {#datasette}

Le magnétophone (Datasette, modèles 1530 et C2N) enregistre sur des cassettes audio ordinaires. Il n’a presque pas d’électronique : il change le signal d’écriture du C64 en un son sur la bande, et le son relu en un signal carré. Tout le reste, y compris le codage des bits et des octets, est l’affaire du processeur du C64, par le KERNAL ou par un chargeur turbo.

## Lignes du port cassette {#tape-lines}

| Ligne | Où le C64 la voit | Sens | Signification |
|---|---|---|---|
| Moteur | Bit 5 de `$01` ([R6510](c64-memory#r6510)) | Sortie | 0 = moteur alimenté, 1 = arrêté |
| Détection | Bit 4 de `$01` | Entrée | 0 = PLAY, RECORD, REWIND ou FAST FORWARD est enfoncée ; 1 = toutes les touches relevées |
| Écriture | Bit 3 de `$01` | Sortie | Niveau enregistré sur la bande |
| Lecture | Broche FLAG du CIA 1 | Entrée | Un front descendant à la fin de chaque impulsion lue |

Le sens des bits de `$01` se règle dans `$00` ([D6510](c64-memory#d6510)) : le KERNAL y écrit `$2F`, bits 3 et 5 en sortie, bit 4 en entrée. Le magnétophone ne peut pas dire au C64 quelle touche est enfoncée : le KERNAL sait seulement qu’une l’est, il demande donc « PRESS PLAY ON TAPE » ou « PRESS RECORD & PLAY ON TAPE » et fait confiance à l’utilisateur.

Chaque front descendant du signal lu met à 1 le bit 4 du registre de contrôle des interruptions du CIA 1 (`$DC0D`, [ICR](cia#icr)) et, s’il y est autorisé, déclenche une IRQ. Un chargeur mesure le temps entre deux fronts avec un temporisateur d’un CIA : ce temps est toute l’information que porte une impulsion (voir [broche FLAG](cia#flag-pin)).

Le gestionnaire d’interruption du KERNAL surveille aussi les touches, 60 fois par seconde : quand aucune touche n’est enfoncée, il arrête le moteur et remet à 0 le drapeau de verrouillage en `$C0` ([CAS1](c64-memory#cas1)) ; quand une touche est enfoncée et que ce drapeau vaut 0, il démarre le moteur. C’est pourquoi la bande avance dès l’appui sur PLAY à l’invite du BASIC. Les routines de cassette mettent ce drapeau pour garder le moteur sous leur propre contrôle, et un programme qui remplace l’interruption du KERNAL pilote lui-même le bit 5.

## Impulsions {#tape-pulses}

Le KERNAL écrit trois longueurs d’impulsion (une période complète du signal carré, d’un front descendant au suivant). Leurs longueurs habituelles, en cycles d’une machine PAL et sous la forme de la valeur rangée dans un fichier [TAP](#tap) (cycles divisés par 8) :

| Impulsion | Valeur TAP | Cycles | Durée (PAL) |
|---|---|---|---|
| Courte (S) | `$30` | environ 384 | environ 390 µs |
| Moyenne (M) | `$42` | environ 528 | environ 536 µs |
| Longue (L) | `$56` | environ 688 | environ 698 µs |

Les cassettes varient selon la vitesse du magnétophone qui les a faites, et les lecteurs acceptent donc des plages autour de ces valeurs ; les outils qui analysent les fichiers TAP prennent couramment `$24-$36` pour courte, `$37-$49` pour moyenne et `$4A-$64` pour longue.

## Bits et octets {#tape-bytes}

| Symbole | Impulsions |
|---|---|
| Bit 0 | S M |
| Bit 1 | M S |
| Marque d’octet | L M |
| Marque de fin de données | L S |

Un octet s’écrit comme une marque d’octet, ses 8 bits en commençant par le bit 0, puis un bit de parité : 1 si l’octet contient un nombre pair de bits à 1, pour que les neuf bits ensemble en contiennent un nombre impair. Cela fait 20 impulsions, environ 9 500 cycles, près de 100 octets par seconde.

## Blocs {#tape-blocks}

Chaque bloc de données est enregistré deux fois, pour que le KERNAL puisse réparer un octet mal lu dans une copie avec l’autre.

| Partie | Contenu |
|---|---|
| Amorce | Impulsions courtes : environ 10 secondes avant le premier en-tête d’un fichier, quelques secondes avant les autres blocs |
| Compte à rebours | Octets `$89`, `$88`… `$81` |
| Données | Les octets du bloc |
| Somme de contrôle | Le OU exclusif de tous les octets de données |
| Fin de données | Marque L S |
| Intervalle | Environ 80 impulsions courtes |
| Compte à rebours | Octets `$09`, `$08`… `$01` : la copie répétée |
| Données, somme de contrôle, fin de données | Comme dans la première copie |
| Fin | Environ 80 impulsions courtes |

Le compte à rebours indique au lecteur que l’amorce est finie et quelle copie suit. Après la seconde copie, LOAD n’affiche `?LOAD ERROR` que si un octet était mauvais dans les deux copies.

#### Un fichier sur cassette

Un programme fait deux blocs : un bloc d’en-tête (192 octets, lus dans le tampon cassette en `$033C`), puis le programme lui-même comme un seul bloc de données de longueur quelconque. Un fichier de données séquentiel est un en-tête suivi de blocs de données de 192 octets.

## Le bloc d’en-tête {#tape-header}

| Position | Taille | Contenu |
|---|---|---|
| `$00` | 1 | Type du bloc (voir plus bas) |
| `$01-$02` | 2 | Adresse de début, octet de poids faible en premier |
| `$03-$04` | 2 | Adresse de fin : l’adresse qui suit le dernier octet |
| `$05-$14` | 16 | Nom du fichier |
| `$15-$BF` | 171 | Complété par des espaces (`$20`) ; libre pour l’usage du programme |

| Type | Bloc |
|---|---|
| 1 | En-tête d’un programme relogeable : LOAD le place au début du BASIC, sauf avec l’adresse secondaire 1. SAVE l’écrit pour une adresse secondaire paire |
| 2 | Bloc de données d’un fichier séquentiel : l’octet de type, puis 191 octets de données |
| 3 | En-tête d’un programme qui se charge toujours à sa propre adresse. SAVE l’écrit pour une adresse secondaire impaire |
| 4 | En-tête d’un fichier de données séquentiel |
| 5 | Fin de bande : le KERNAL ne cherche pas au-delà. SAVE l’écrit après le fichier pour une adresse secondaire de 2 ou 3 |

Pendant la recherche d’un fichier, le KERNAL lit chaque en-tête et affiche `FOUND name` ; avec un nom donné, il saute les fichiers dont le nom ne commence pas ainsi.

## PAL et NTSC {#tape-timing}

Le KERNAL mesure les impulsions en cycles de l’horloge du processeur, les mêmes nombres dans les deux normes. L’horloge d’une machine NTSC est plus rapide (1 022 727 Hz contre 985 248 Hz), et ses impulsions sont donc environ 4 % plus courtes. En lecture, le KERNAL ajuste ses seuils à la vitesse qu’il mesure, et les cassettes enregistrées dans une norme se chargent dans l’autre. Les chargeurs turbo à seuils fixes peuvent être plus exigeants.

Un fichier [TAP](#tap) compte les impulsions en cycles de la machine qui l’a fait, et indique de quelle norme il s’agit. L’émulateur convertit chaque impulsion pour qu’une cassette défile à la même vitesse dans les deux normes, comme une vraie cassette.
