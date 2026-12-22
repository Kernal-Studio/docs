# Introduction {#introduction}

Le KERNAL est le système d’exploitation du Commodore 64, logé dans la ROM de 8 Ko en `$E000-$FFFF`. Il démarre la machine, fait fonctionner l’éditeur d’écran et le clavier, tient l’horloge et pilote tous les périphériques : lecteur de cassettes, port RS-232, bus série (lecteurs de disquettes et imprimantes). Le BASIC lui-même passe par lui pour toutes ses entrées-sorties, et un programme en langage machine peut faire de même.

Ce manuel décrit la version présente dans la plupart des machines, la ROM 901227-03 ; l’octet en `$FF80` contient son numéro de version, `$03`. Chaque routine de la [table de sauts](#jump-table) a sa propre section ; le [résumé](#summary) les énumère toutes. Les [codes d’erreur](#error-codes), l’[octet d’état](#status) et les [vecteurs en RAM](#vectors) ont leurs propres chapitres, et les [recettes](#recipes) donnent des exemples complets.

Les routines ne sont utilisables que si la ROM KERNAL est visible, ce qui est le cas avec la commutation de banques par défaut (voir [Commutation de banques](c64-memory#banking) dans la carte mémoire). Un programme qui masque la ROM doit la rendre visible avant chaque appel.

## La table de sauts {#jump-table}

La fin de la ROM, de `$FF81` à `$FFF5`, contient une table de 39 entrées de trois octets. Chacune est un `JMP` vers le corps d’une routine (directement, ou par un [vecteur en RAM](#vectors)). Un programme appelle la routine par un `JSR` sur l’adresse de l’entrée :

```asm
        lda #'A'
        jsr $ffd2       // CHROUT : affiche le caractère contenu dans A
```

Toujours appeler la table, jamais le corps de la routine situé ailleurs dans la ROM. La table garde les mêmes adresses dans toutes les versions du KERNAL, et sur les autres machines Commodore ; les corps changent de place d’une ROM à l’autre, et un appel par la table passe aussi par les vecteurs en RAM que d’autres programmes ont pu détourner.

Donner un nom aux routines rend un programme plus lisible :

```asm
        .label SETLFS = $ffba
        .label SETNAM = $ffbd
        .label OPEN   = $ffc0
        .label CHROUT = $ffd2
```

## Conventions d’appel {#conventions}

- Les paramètres passent par les registres A, X et Y, parfois par l’indicateur de retenue (carry). Une adresse de 16 bits se donne avec son octet de poids faible dans X et son octet de poids fort dans Y.
- Les résultats reviennent de la même manière.
- Chaque section indique les registres modifiés par la routine. Les autres gardent leur valeur. Les indicateurs ne sont jamais conservés, sauf ceux donnés comme résultat. Quand un [vecteur en RAM](#vectors) a été détourné par un autre programme, son remplaçant peut en modifier davantage.
- Beaucoup de routines attendent des paramètres fixés au préalable par d’autres : celles-ci sont indiquées comme routines préparatoires. Par exemple [OPEN](#open) demande d’abord [SETLFS](#setlfs) et [SETNAM](#setnam).
- Les routines autorisent les interruptions ou en dépendent : le clavier, l’horloge et la touche STOP sont mis à jour par l’IRQ tous les 1/60 s. Un programme qui coupe les interruptions longtemps ne doit pas compter sur eux. Plusieurs routines se terminent par `CLI` quel que soit l’état au moment de l’appel : les routines du bus série, [RDTIM](#rdtim), [SETTIM](#settim) et [GETIN](#getin) quand elle prend une touche.

## Erreurs et octet d’état {#error-handling}

Les routines qui peuvent échouer reviennent avec **la retenue à 1**, et un [code d’erreur](#error-codes) de 0 à 9 dans A. Avec la retenue à 0, l’appel a réussi :

```asm
        jsr $ffc0       // OPEN
        bcs failed      // A = code d’erreur
```

Un code d’erreur de 1 à 9 rétablit aussi les canaux : le KERNAL appelle [CLRCHN](#clrchn) avant de revenir, si bien que l’entrée est de nouveau le clavier et la sortie l’écran. Le code 0 signifie que l’utilisateur a appuyé sur STOP.

Tout n’est pas signalé ainsi. Les transferts sur le bus série et le lecteur de cassettes signalent leurs problèmes dans l’**octet d’état** ST, en `$90` ([STATUS](c64-memory#status)) : fin de fichier, dépassement de délai, périphérique absent, erreur de lecture. [READST](#readst) le lit. Lire ST après chaque octet reçu d’un fichier pour en trouver la fin.

Les erreurs propres au lecteur de disquettes (fichier introuvable à l’ouverture, disquette pleine, protégée en écriture…) ne sont connues que du lecteur : elles se lisent sur son [canal d’erreur](#recipe-error-channel).

## Périphériques {#devices}

Chaque périphérique a un numéro :

| Numéro | Périphérique |
|---|---|
| 0 | Clavier |
| 1 | Lecteur de cassettes |
| 2 | Port RS-232 (port utilisateur) |
| 3 | Écran |
| 4, 5 | Imprimantes (bus série) |
| 8 à 11 | Lecteurs de disquettes (bus série), 8 pour le premier |

Les numéros 4 à 30 sont des périphériques du bus série : le KERNAL leur parle avec les mêmes routines, quel que soit le périphérique. Les numéros 0 à 3 sont gérés à l’intérieur de l’ordinateur. Le KERNAL ne vérifie pas l’intervalle : tout numéro au-dessus de 3 va au bus série, et un numéro au-dessus de 30 devient une commande de bus erronée.

L’entrée vient du clavier et la sortie va à l’écran, sauf si un programme choisit un autre [canal](#files-channels).

## Fichiers logiques et canaux {#files-channels}

Pour utiliser un périphérique, un programme ouvre d’abord un **fichier logique** : un numéro de 1 à 255, choisi par le programme, qui désigne un périphérique et une adresse secondaire. [SETLFS](#setlfs) donne ces trois nombres, [SETNAM](#setnam) donne le nom du fichier s’il y en a un, et [OPEN](#open) inscrit le fichier dans la table des fichiers ouverts (10 fichiers au plus en même temps, tables [LAT](c64-memory#lat), [FAT](c64-memory#fat) et [SAT](c64-memory#sat)).

L’**adresse secondaire** est un nombre de 0 à 15 envoyé à un périphérique du bus série pour lui dire quoi faire. Pour un lecteur de disquettes, 0 et 1 sont réservés au chargement et à la sauvegarde, 2 à 14 sont des canaux de données pour les fichiers ouverts par leur nom, et 15 est le canal de commande et d’erreur. Pour une imprimante, elle choisit un mode (le sens dépend de l’imprimante). Donner `$FF` quand le périphérique n’en demande pas.

Le programme fait ensuite du fichier l’entrée courante avec [CHKIN](#chkin) ou la sortie courante avec [CHKOUT](#chkout). Dès lors, [CHRIN](#chrin) et [GETIN](#getin) y lisent, et [CHROUT](#chrout) y écrit. [CLRCHN](#clrchn) revient au clavier et à l’écran, et [CLOSE](#close) ferme le fichier.

[LOAD](#load) et [SAVE](#save) n’utilisent pas la table des fichiers ouverts : [SETLFS](#setlfs) et [SETNAM](#setnam) suffisent.

Le bus série se pilote aussi à plus bas niveau, avec [LISTEN](#listen), [TALK](#talk) et les autres [routines du bus série](#serial-routines), sans ouvrir de fichier.
