# Codes de couleur {#colours}

Le C64 a une palette fixe de 16 couleurs, numérotées de 0 à 15. Le même numéro choisit une couleur partout : dans la RAM couleur, dans les registres de couleur du VIC-II (bordure, fond, sprites) et dans la couleur courante du texte du KERNAL. Le VIC-II ne lit que les 4 bits bas de ces registres.

## Les 16 couleurs {#colour-table}

La colonne PETSCII donne le code qui fixe la couleur du texte quand il est affiché ; les touches tapent ce code.

| Code | Hex | Couleur | PETSCII | PETSCII hex | Nom | Touches |
|---|---|---|---|---|---|---|
| 0 | $0 | noir | 144 | $90 | BLK | CTRL+1 |
| 1 | $1 | blanc | 5 | $05 | WHT | CTRL+E, CTRL+2 |
| 2 | $2 | rouge | 28 | $1C | RED | CTRL+3, CTRL+`£` |
| 3 | $3 | cyan | 159 | $9F | CYN | CTRL+4 |
| 4 | $4 | violet | 156 | $9C | PUR | CTRL+5 |
| 5 | $5 | vert | 30 | $1E | GRN | CTRL+6, CTRL+`↑` |
| 6 | $6 | bleu | 31 | $1F | BLU | CTRL+7, CTRL+`=` |
| 7 | $7 | jaune | 158 | $9E | YEL | CTRL+8 |
| 8 | $8 | orange | 129 | $81 | ORNG | C=+1 |
| 9 | $9 | marron | 149 | $95 | BRN | C=+2 |
| 10 | $A | rouge clair | 150 | $96 | LRED | C=+3 |
| 11 | $B | gris foncé | 151 | $97 | GRY1 | C=+4 |
| 12 | $C | gris | 152 | $98 | GRY2 | C=+5 |
| 13 | $D | vert clair | 153 | $99 | LGRN | C=+6 |
| 14 | $E | bleu clair | 154 | $9A | LBLU | C=+7 |
| 15 | $F | gris clair | 155 | $9B | GRY3 | C=+8 |

L’ordre des 16 codes PETSCII dans le KERNAL (table en `$E8DA`) est celui des numéros de couleur : afficher l’un d’eux range son rang dans [`COLOR`](c64-memory#color) (`$0286`), la couleur donnée aux caractères affichés ensuite. Les teintes exactes varient selon les révisions du VIC-II et entre machines PAL et NTSC (voir [la palette](vic-ii#palette)).

À la réinitialisation, le KERNAL met la bordure ([`$D020`](c64-memory#extcol)) à 14, bleu clair, le fond ([`$D021`](c64-memory#bgcol0)) à 6, bleu, et la couleur du texte à 14.

```basic
10 POKE 53280,0:POKE 53281,0:REM BLACK BORDER AND BACKGROUND
20 PRINT CHR$(5);"WHITE TEXT"
```

## RAM couleur {#colour-ram}

La RAM couleur donne à chaque position de l’écran sa propre couleur. C’est un circuit à part de 1024 cases de 4 bits, en [`$D800-$DBFF`](c64-memory#color-ram) pour le processeur ; les 1000 premières cases (`$D800-$DBE7`) correspondent aux 1000 positions de l’écran, dans le même ordre que la mémoire d’écran : position `rangée × 40 + colonne`.

- Seuls les bits 0-3 existent. À la lecture, les bits 4-7 ne sont pas définis : les masquer par `AND #$0F` avant toute comparaison.
- La RAM couleur est dans la zone d’entrées-sorties : elle disparaît quand `$01` masque les entrées-sorties (comme lorsque la [ROM de caractères](#character-rom) est présente).
- Le VIC-II la lit par son propre bus de 4 bits, quels que soient sa banque et l’emplacement de l’écran : déplacer l’écran par `$D018` ne déplace pas la RAM couleur.

L’éditeur d’écran écrit la couleur courante dans la RAM couleur pour chaque caractère affiché, et quand il efface l’écran. Un programme qui écrit lui-même dans la mémoire d’écran doit aussi écrire la couleur, sinon le caractère prend la couleur que contenait la case :

```asm
        lda #$01            // screen code of A
        sta $0400 + 12 * 40 + 20
        lda #7              // yellow
        sta $d800 + 12 * 40 + 20
```

En mode texte multicolore, le bit 3 d’une case de la RAM couleur active le multicolore pour ce caractère et les bits 0-2 donnent sa couleur : seules les couleurs 0-7 y sont donc disponibles (voir [texte multicolore](vic-ii#multicolor-text)).
