# BASIC 7.0 {#basic-7}

Le BASIC 7.0 garde tous les mots-clés du BASIC V2 et en ajoute 93, listés dans [Mots-clés](#keywords). Un programme en BASIC V2 qui ne fait pas de PEEK, POKE ou SYS dans la mémoire du C64 tourne en général sans changement.

## Différences avec le BASIC V2 {#differences}

- Les programmes commencent en **$1C01** dans la banque 0 (en $4001 une fois que [GRAPHIC](#graphic) a réservé un bitmap) ; les variables sont dans la banque 1.
- [PEEK](basic-v2#peek), [POKE](basic-v2#poke), [SYS](basic-v2#sys) et [WAIT](basic-v2#wait) agissent dans la configuration choisie par [BANK](#bank), la banque 15 par défaut : RAM 0 avec les ROM et les entrées-sorties.
- Instructions structurées : [DO](#do) … [LOOP](#loop) avec [WHILE](#while) / [UNTIL](#until) et [EXIT](#exit) ; [IF](basic-v2#if) … [ELSE](#else), et [BEGIN](#begin) … [BEND](#bend) pour des blocs sur plusieurs lignes.
- Le programme peut traiter les erreurs : [TRAP](#trap), [RESUME](#resume), les variables `ER` et `EL`, [ERR$](#err). [HELP](#help) montre où était la dernière erreur.
- Édition du programme : [AUTO](#auto), [DELETE](#delete), [RENUMBER](#renumber), [TRON](#tron) / [TROFF](#troff).
- Graphisme sur les deux écrans : [GRAPHIC](#graphic), [COLOR](#color), [DRAW](#draw), [BOX](#box), [CIRCLE](#circle), [PAINT](#paint), [CHAR](#char), [SSHAPE](#sshape) / [GSHAPE](#gshape).
- Lutins sans POKE : [SPRITE](#sprite), [MOVSPR](#movspr), [SPRCOLOR](#sprcolor), [SPRDEF](#sprdef), [COLLISION](#collision).
- Son sans POKE : [SOUND](#sound), [PLAY](#play), [ENVELOPE](#envelope), [FILTER](#filter), [TEMPO](#tempo), [VOL](#vol).
- Commandes disque : [DIRECTORY](#directory), [DLOAD](#dload), [DSAVE](#dsave), [DOPEN](#dopen), [SCRATCH](#scratch), [HEADER](#header)… avec le numéro de lecteur et l'unité sous la forme `D0` et `U8`.
- Les variables `TI`, `TI$`, `ST`, `ER`, `EL` et `DS`, `DS$` (état de la dernière commande disque) sont réservées.

## Jetons {#tokens}

Les mots-clés sont rangés sur un octet, comme en BASIC V2, de $CC (RGR) à $FD (WHILE). Deux de ces octets sont des préfixes : $CE est suivi d'un second octet pour neuf fonctions ([POT](#pot) à [POINTER](#pointer)), $FE d'un second octet pour 37 instructions ([BANK](#bank) à [SLOW](#slow)). À la saisie d'une ligne, les mots-clés sur deux octets sont cherchés d'abord : `DOPEN` se lit DOPEN, et non DO suivi de PEN.
