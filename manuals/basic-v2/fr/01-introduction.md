# Introduction {#introduction}

Le BASIC du Commodore 64 (version 2) est le langage dans lequel la machine démarre. Il réside en ROM de $A000 à $BFFF et s'appuie sur le Kernal, qui gère l'écran, le clavier et les périphériques. À la mise sous tension, l'écran affiche la mémoire libre (38911 octets) et l'invite `READY.` : le BASIC attend une commande.

Ce manuel décrit le langage tel que le C64 l'interprète. Chaque mot-clé dispose de sa propre page (voir [PRINT](#print), [FOR](#for), [PEEK](#peek)…), toutes listées dans [Mots-clés](#keywords).

## Mode direct et mode programme {#direct-and-program-mode}

Une ligne tapée **sans** numéro est exécutée dès l'appui sur RETURN : c'est le *mode direct*. Il sert aux calculs rapides ou à l'essai d'une instruction :

```basic
PRINT 2*3+1
 7
```

Une ligne tapée **avec** un numéro n'est pas exécutée ; elle est rangée dans le programme, dans l'ordre des numéros : c'est le *mode programme*. [RUN](#run) exécute ensuite le programme mémorisé à partir de sa première ligne.

Quelques instructions n'ont de sens que dans un programme ([INPUT](#input), [GET](#get), [DEF](#def)) et provoquent `?ILLEGAL DIRECT ERROR` en mode direct.

## Lignes de programme {#program-lines}

Une ligne de programme commence par un numéro compris entre 0 et 63999, suivi d'une ou plusieurs instructions séparées par des deux-points :

```basic
10 PRINT "HELLO"
20 X=X+1:IF X<5 THEN 10
30 END
```

- Taper une ligne portant un numéro existant la remplace.
- Taper un numéro seul, puis RETURN, supprime la ligne correspondante.
- Les lignes restent triées, quel que soit l'ordre de saisie. Numéroter de dix en dix laisse la place d'insérer des lignes plus tard.

[LIST](#list) affiche le programme (en entier, une ligne, ou un intervalle comme `LIST 100-200`), [NEW](#new) l'efface et [RUN](#run) le lance. RUN/STOP interrompt un programme en cours ou un listage.

## Éditeur d'écran {#screen-editor}

Le C64 dispose d'un éditeur plein écran : le curseur se déplace partout avec les touches de curseur, et l'appui sur RETURN sur n'importe quelle ligne transmet cette ligne entière au BASIC, comme si elle venait d'être tapée. Pour corriger une ligne listée, se placer dessus, modifier les caractères et appuyer sur RETURN.

- **Lignes logiques** : une ligne BASIC peut occuper deux lignes d'écran, soit 80 caractères au plus.
- **INST/DEL** efface le caractère à gauche du curseur ; SHIFT+INST/DEL ouvre un espace pour insérer.
- **CLR/HOME** place le curseur en haut à gauche ; SHIFT+CLR/HOME efface aussi l'écran.
- **Mode guillemets** : après un `"` ouvrant, les touches de curseur et de couleur ne sont pas exécutées mais mémorisées dans la chaîne sous forme de caractères de contrôle en vidéo inverse. Elles agissent à l'affichage de la chaîne. Le `"` fermant ou l'appui sur RETURN termine ce mode.
- **RUN/STOP + RESTORE** arrête le programme, réinitialise l'écran et les entrées-sorties, sans effacer le programme.
- **Touche Commodore + SHIFT** bascule entre le jeu de caractères majuscules/graphiques et le jeu minuscules/majuscules.

## Abréviations des mots-clés {#abbreviations}

La plupart des mots-clés peuvent être tapés sous forme abrégée : la première lettre (ou les deux premières) suivie de la lettre suivante **avec SHIFT**. Par exemple `P` puis SHIFT+`O` donne [POKE](#poke), et `?` est accepté pour [PRINT](#print). Dans le jeu majuscules/graphiques, la lettre avec SHIFT s'affiche comme un caractère graphique ; cette documentation l'écrit en minuscule (`pO`).

L'abréviation produit le même token que le mot complet : [LIST](#list) affiche donc le mot-clé en entier. Comme la limite de 80 caractères porte sur la saisie, une ligne tapée avec des abréviations peut dépasser 80 caractères au listage ; une telle ligne ne peut plus être corrigée à l'écran sans être tronquée et doit être retapée avec les abréviations.

Chaque page de mot-clé indique son abréviation, s'il en a une. Certains mots-clés n'en ont pas (`IF`, `ON`, `NEW`, `OR`…), et certaines abréviations demandent deux lettres avant la lettre avec SHIFT, car une forme plus courte appartient déjà à un autre mot-clé (`rE` est READ, `reS` est RESTORE).
