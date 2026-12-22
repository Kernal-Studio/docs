# Vue d’ensemble {#overview}

Le C64 affiche le texte avec deux jeux de caractères intégrés de 128 caractères chacun, et chaque caractère de l’écran existe aussi en vidéo inverse. Un programme qui manipule du texte rencontre quatre sortes de nombres :

| Sorte | Plage | Usage |
|---|---|---|
| [Codes PETSCII](#petscii) | 0-255 | `CHR$`, chaînes, `PRINT`, routines du KERNAL `CHROUT` (`$FFD2`) et `GETIN` (`$FFE4`), tampon du clavier, fichiers |
| [Codes écran](#screen-codes) | 0-255 | octets de la mémoire d’écran (`$0400` par défaut), lus par le VIC-II |
| [Codes de couleur](#colours) | 0-15 | RAM couleur, registres de couleur du VIC-II, couleur courante du texte |
| [Codes de touche](#keyboard-codes) | 0-64 | position d’une touche dans la matrice, telle que le KERNAL la laisse en `$CB` et `$C5` |

Un code PETSCII dit quoi afficher ou faire ; l’éditeur d’écran du KERNAL le convertit en code écran, qui dit quel dessin le VIC-II trace. Les deux numérotations diffèrent : c’est la cause habituelle des caractères erronés à l’écran.

## Les deux jeux de caractères {#two-sets}

| Jeu | Codes écran 1-26 | Codes écran 65-90 | Choisi à la mise sous tension |
|---|---|---|---|
| Majuscules et graphiques | `A`-`Z` | caractères graphiques | oui |
| Minuscules et majuscules | `a`-`z` | `A`-`Z` | non |

Les deux jeux partagent les chiffres, la ponctuation et la plupart des caractères graphiques (traits, blocs, damiers). En dehors des lettres, seuls quatre codes écran diffèrent : 94, 95, 105 et 122 (voir [codes écran](#screen-codes)). Les couleurs de cartes, les cercles et les diagonales des codes écran 65-90 manquent donc au jeu des minuscules : ils cèdent la place aux majuscules.

La mémoire d’écran contient des codes, pas des images. Changer de jeu redessine tout d’un coup : un écran de majuscules devient un écran de minuscules, et les caractères graphiques tapés avec SHIFT deviennent des majuscules.

## La ROM de caractères {#character-rom}

Les dessins sont dans une ROM de 4 Ko, 8 octets par caractère, un octet par rangée de 8 pixels (le bit 7 est le pixel le plus à gauche) :

| Position dans la ROM | Contenu |
|---|---|
| `$0000-$03FF` | Jeu majuscules et graphiques, codes écran 0-127 |
| `$0400-$07FF` | Les mêmes caractères en inverse, codes écran 128-255 |
| `$0800-$0BFF` | Jeu minuscules et majuscules, codes écran 0-127 |
| `$0C00-$0FFF` | Les mêmes caractères en inverse, codes écran 128-255 |

L’adresse d’un dessin est `base du jeu + code écran × 8`. La moitié inverse est une copie bit à bit inversée de la moitié normale, à une exception près : le `@` inverse (code écran 128) diffère d’un pixel de l’inverse du `@`, dans les deux jeux.

Deux circuits voient cette ROM à des adresses différentes :

| Vue par | Adresse | Condition |
|---|---|---|
| Le processeur | `$D000-$DFFF` | bit `CHAREN` (bit 2) de [`$01`](c64-memory#r6510) à 0, avec `HIRAM` ou `LORAM` à 1 ; la zone d’entrées-sorties est alors masquée |
| Le VIC-II | `$1000-$1FFF` et `$9000-$9FFF` | toujours, dans les banques 0 et 2 du VIC-II seulement (voir [l’ombre de la ROM de caractères](vic-ii#character-rom)) |

Le processeur voit normalement les circuits d’entrées-sorties en `$D000` : pour lire les dessins (les copier en RAM avant d’en modifier quelques-uns), il faut faire apparaître la ROM un instant, interruptions coupées puisque les registres d’entrées-sorties disparaissent pendant ce temps :

```asm
        sei
        lda $01
        and #%11111011      // CHAREN = 0: character ROM at $D000
        sta $01
        ldx #0
copy:   lda $d000,x         // first 256 bytes of the upper case set
        sta $3000,x
        inx
        bne copy
        lda $01
        ora #%00000100      // I/O back at $D000
        sta $01
        cli
```

Un jeu complet fait 2 Ko : répéter la boucle pour les pages `$D100` à `$D7FF` (ou `$D800-$DFFF` pour le jeu des minuscules).

## Choisir le jeu {#choosing-set}

Les bits 1-3 de [`$D018`](c64-memory#vmcsb) donnent l’adresse du jeu de caractères dans la banque du VIC-II, par pas de 2 Ko. Dans la banque 0 (celle par défaut, `$0000-$3FFF`) :

| Bits 1-3 de `$D018` | Adresse dans la banque 0 | Ce que lit le VIC-II |
|---|---|---|
| 2 (`%010`) | `$1000` | ROM, majuscules et graphiques |
| 3 (`%011`) | `$1800` | ROM, minuscules et majuscules |
| autres valeurs | `$0000`, `$0800`, `$2000`… | RAM : un jeu propre au programme |

Le KERNAL écrit `$14` dans `$D018` à la réinitialisation : écran en `$0400`, jeu des majuscules. Le bit 0 n’existe pas et se lit à 1 : un `PEEK(53272)` donne donc 21, et 23 avec le jeu des minuscules. Les deux changements de jeu du KERNAL ne font qu’inverser le bit 1 : ils fonctionnent encore avec un écran déplacé, mais ne peuvent pas atteindre un jeu en RAM.

En BASIC : `POKE 53272,23` choisit le jeu des minuscules, `POKE 53272,21` celui des majuscules.

## Changer de jeu au clavier {#switching}

Appuyer ensemble sur SHIFT et C= inverse le bit 1 de `$D018` : l’utilisateur passe d’un jeu à l’autre. Le KERNAL le fait dans sa routine du clavier, quand cette paire de touches apparaît (la maintenir ne change pas de nouveau le jeu).

Les programmes contrôlent ce changement avec des codes PETSCII, envoyés par `PRINT CHR$(…)` ou `CHROUT` :

| Code | Effet |
|---|---|
| 14 | choisit le jeu minuscules et majuscules |
| 142 | choisit le jeu majuscules et graphiques |
| 8 | verrouille le jeu : SHIFT+C= ne fait plus rien |
| 9 | le déverrouille : SHIFT+C= change de nouveau le jeu |

Le verrou est le bit 7 de `$0291` (`MODE`) : `$80` verrouillé, `$00` libre. Les codes 14 et 142 changent le jeu même verrouillé ; seules les touches sont bloquées. L’initialisation de l’écran par le KERNAL, à la réinitialisation et par RUN/STOP+RESTORE, déverrouille le changement et choisit de nouveau le jeu des majuscules.

```basic
10 PRINT CHR$(14);CHR$(8);"Mixed Case, Locked"
```
