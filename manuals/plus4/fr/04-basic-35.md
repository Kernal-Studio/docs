# BASIC 3.5 {#basic-35}

Le BASIC 3.5 garde tous les mots-clés du BASIC V2 et en ajoute 50, listés dans [Mots-clés](#keywords). Un programme en BASIC V2 qui ne fait ni PEEK, ni POKE, ni SYS dans la mémoire du C64 tourne en général sans changement.

## Différences avec le BASIC V2 {#differences}

- Les programmes commencent en **$1001** ($4001 une fois qu'un bitmap est réservé par [GRAPHIC](#graphic)).
- Instructions structurées : [DO](#do) … [LOOP](#loop) avec [WHILE](#while) / [UNTIL](#until) et [EXIT](#exit) ; [IF](basic-v2#if) … [ELSE](#else) sur une ligne.
- Le programme peut traiter les erreurs : [TRAP](#trap), [RESUME](#resume), les variables `ER` et `EL`, [ERR$](#err). [HELP](#help) montre où était la dernière erreur.
- Édition du programme : [AUTO](#auto), [DELETE](#delete), [RENUMBER](#renumber), [TRON](#tron) / [TROFF](#troff), [KEY](#key) pour les touches de fonction.
- Graphisme : [GRAPHIC](#graphic), [COLOR](#color) avec une luminance, [DRAW](#draw), [BOX](#box), [CIRCLE](#circle), [PAINT](#paint), [CHAR](#char), [LOCATE](#locate), [SSHAPE](#sshape) / [GSHAPE](#gshape), [SCALE](#scale).
- Son sans POKE : [SOUND](#sound) et [VOL](#vol).
- Commandes de disquette : [DIRECTORY](#directory), [DLOAD](#dload), [DSAVE](#dsave), [SCRATCH](#scratch), [HEADER](#header), [RENAME](#rename), [COPY](#copy), [COLLECT](#collect), [BACKUP](#backup), avec le numéro de lecteur et l'unité sous la forme `D0` et `U8`.
- Et aussi : [PRINT USING](#using) et [PUDEF](#pudef), `GETKEY` (attendre une touche), [INSTR](#instr), [HEX$](#hex) et [DEC](#dec), [JOY](#joy), `MID$(…)=` comme instruction, [MONITOR](#monitor).
- Les variables `TI`, `TI$`, `ST`, `ER`, `EL` et `DS`, `DS$` (état de la dernière commande de disquette) sont réservées.

Pas de sprites, ni d'instructions pour un second écran, une seconde banque de RAM ou le SID : celles-là sont du BASIC 7.0.

## Jetons {#tokens}

Les mots-clés sont rangés sur un octet, comme en BASIC V2, de $CC ([RGR](#rgr)) à $FD ([WHILE](#while)) : les mêmes octets que les cinquante premiers mots-clés du BASIC 7.0 du C128, avec [RLUM](#rlum) en $CE, là où le BASIC 7.0 a le préfixe de ses fonctions sur deux octets. Le BASIC 3.5 n'a aucun mot-clé sur deux octets.

```basic-3.5
10 COLOR 0,2,7:COLOR 4,2,3:SCNCLR
20 DO:J=JOY(2):IF J AND 128 THEN SOUND 1,800,10
30 LOOP UNTIL J=1
```
