# Codes écran {#screen-codes}

Un code écran est le numéro d’un caractère dans le jeu de caractères : le VIC-II le multiplie par 8 pour trouver le dessin. Chaque octet de la mémoire d’écran (1000 octets, `$0400-$07E7` par défaut) contient le code écran d’une position, rangée après rangée, 40 par rangée. Un programme qui écrit dans la mémoire d’écran, comme `POKE 1024,1`, emploie des codes écran ; un programme qui affiche par `PRINT` emploie le [PETSCII](#petscii).

Les codes 0-127 sont les caractères du jeu ; les codes 128-255 sont les mêmes caractères en inverse (voir [caractères inverses](#reverse)). La couleur de chaque position est rangée à part, dans la [RAM couleur](#colour-ram).

## Codes écran 0 à 63 {#screen-codes-0-63}

La colonne PETSCII donne les codes que `CHROUT` affiche avec ce code écran (hors vidéo inverse).

#### Codes écran 0-31

| Code | Hex | Majuscules/graphiques | Minuscules/majuscules | PETSCII |
|---|---|---|---|---|
| 0 | $00 | `@` | identique | 64 |
| 1 | $01 | `A` | `a` | 65 |
| 2 | $02 | `B` | `b` | 66 |
| 3 | $03 | `C` | `c` | 67 |
| 4 | $04 | `D` | `d` | 68 |
| 5 | $05 | `E` | `e` | 69 |
| 6 | $06 | `F` | `f` | 70 |
| 7 | $07 | `G` | `g` | 71 |
| 8 | $08 | `H` | `h` | 72 |
| 9 | $09 | `I` | `i` | 73 |
| 10 | $0A | `J` | `j` | 74 |
| 11 | $0B | `K` | `k` | 75 |
| 12 | $0C | `L` | `l` | 76 |
| 13 | $0D | `M` | `m` | 77 |
| 14 | $0E | `N` | `n` | 78 |
| 15 | $0F | `O` | `o` | 79 |
| 16 | $10 | `P` | `p` | 80 |
| 17 | $11 | `Q` | `q` | 81 |
| 18 | $12 | `R` | `r` | 82 |
| 19 | $13 | `S` | `s` | 83 |
| 20 | $14 | `T` | `t` | 84 |
| 21 | $15 | `U` | `u` | 85 |
| 22 | $16 | `V` | `v` | 86 |
| 23 | $17 | `W` | `w` | 87 |
| 24 | $18 | `X` | `x` | 88 |
| 25 | $19 | `Y` | `y` | 89 |
| 26 | $1A | `Z` | `z` | 90 |
| 27 | $1B | `[` | identique | 91 |
| 28 | $1C | `£` | identique | 92 |
| 29 | $1D | `]` | identique | 93 |
| 30 | $1E | `↑` | identique | 94 |
| 31 | $1F | `←` | identique | 95 |

#### Codes écran 32-63

| Code | Hex | Majuscules/graphiques | Minuscules/majuscules | PETSCII |
|---|---|---|---|---|
| 32 | $20 | espace | identique | 32 |
| 33 | $21 | `!` | identique | 33 |
| 34 | $22 | `"` | identique | 34 |
| 35 | $23 | `#` | identique | 35 |
| 36 | $24 | `$` | identique | 36 |
| 37 | $25 | `%` | identique | 37 |
| 38 | $26 | `&` | identique | 38 |
| 39 | $27 | `'` | identique | 39 |
| 40 | $28 | `(` | identique | 40 |
| 41 | $29 | `)` | identique | 41 |
| 42 | $2A | `*` | identique | 42 |
| 43 | $2B | `+` | identique | 43 |
| 44 | $2C | `,` | identique | 44 |
| 45 | $2D | `-` | identique | 45 |
| 46 | $2E | `.` | identique | 46 |
| 47 | $2F | `/` | identique | 47 |
| 48 | $30 | `0` | identique | 48 |
| 49 | $31 | `1` | identique | 49 |
| 50 | $32 | `2` | identique | 50 |
| 51 | $33 | `3` | identique | 51 |
| 52 | $34 | `4` | identique | 52 |
| 53 | $35 | `5` | identique | 53 |
| 54 | $36 | `6` | identique | 54 |
| 55 | $37 | `7` | identique | 55 |
| 56 | $38 | `8` | identique | 56 |
| 57 | $39 | `9` | identique | 57 |
| 58 | $3A | `:` | identique | 58 |
| 59 | $3B | `;` | identique | 59 |
| 60 | $3C | `<` | identique | 60 |
| 61 | $3D | `=` | identique | 61 |
| 62 | $3E | `>` | identique | 62 |
| 63 | $3F | `?` | identique | 63 |

## Codes écran 64 à 127 {#screen-codes-64-127}

Les descriptions suivent le dessin de 8 × 8 pixels : un « trait » fait 2 pixels d’épaisseur, sauf s’il est dit « fin » (1 pixel) ; le « bord » est la limite de la case du caractère, là où elle touche le caractère voisin.

#### Codes écran 64-95

| Code | Hex | Majuscules/graphiques | Minuscules/majuscules | PETSCII |
|---|---|---|---|---|
| 64 | $40 | trait horizontal, milieu | identique | 96, 192 |
| 65 | $41 | pique | `A` | 97, 193 |
| 66 | $42 | trait vertical, milieu | `B` | 98, 194 |
| 67 | $43 | trait horizontal, milieu (comme 64) | `C` | 99, 195 |
| 68 | $44 | trait horizontal, un peu au-dessus du milieu | `D` | 100, 196 |
| 69 | $45 | trait horizontal, haut | `E` | 101, 197 |
| 70 | $46 | trait horizontal, un peu sous le milieu | `F` | 102, 198 |
| 71 | $47 | trait vertical, un peu à gauche du milieu | `G` | 103, 199 |
| 72 | $48 | trait vertical, un peu à droite du milieu | `H` | 104, 200 |
| 73 | $49 | coin arrondi, de la gauche vers le bas | `I` | 105, 201 |
| 74 | $4A | coin arrondi, du haut vers la droite | `J` | 106, 202 |
| 75 | $4B | coin arrondi, du haut vers la gauche | `K` | 107, 203 |
| 76 | $4C | coin le long des bords gauche et bas | `L` | 108, 204 |
| 77 | $4D | diagonale, du haut à gauche au bas à droite | `M` | 109, 205 |
| 78 | $4E | diagonale, du bas à gauche au haut à droite | `N` | 110, 206 |
| 79 | $4F | coin le long des bords haut et gauche | `O` | 111, 207 |
| 80 | $50 | coin le long des bords haut et droit | `P` | 112, 208 |
| 81 | $51 | disque plein | `Q` | 113, 209 |
| 82 | $52 | trait horizontal, bas | `R` | 114, 210 |
| 83 | $53 | cœur | `S` | 115, 211 |
| 84 | $54 | trait vertical, à gauche | `T` | 116, 212 |
| 85 | $55 | coin arrondi, de la droite vers le bas | `U` | 117, 213 |
| 86 | $56 | croix diagonale | `V` | 118, 214 |
| 87 | $57 | cercle vide | `W` | 119, 215 |
| 88 | $58 | trèfle | `X` | 120, 216 |
| 89 | $59 | trait vertical, à droite | `Y` | 121, 217 |
| 90 | $5A | carreau | `Z` | 122, 218 |
| 91 | $5B | croix des traits du milieu | identique | 123, 219 |
| 92 | $5C | damier, moitié gauche | identique | 124, 220 |
| 93 | $5D | trait vertical, milieu (comme 66) | identique | 125, 221 |
| 94 | $5E | π | damier (décalé par rapport à 102) | 126, 222, 255 |
| 95 | $5F | triangle, moitié haut droite pleine | rayures diagonales, descendant vers la droite | 127, 223 |

#### Codes écran 96-127

| Code | Hex | Majuscules/graphiques | Minuscules/majuscules | PETSCII |
|---|---|---|---|---|
| 96 | $60 | vide (comme l’espace) | identique | 160, 224 |
| 97 | $61 | moitié gauche pleine | identique | 161, 225 |
| 98 | $62 | moitié basse pleine | identique | 162, 226 |
| 99 | $63 | trait fin le long du bord haut | identique | 163, 227 |
| 100 | $64 | trait fin le long du bord bas | identique | 164, 228 |
| 101 | $65 | trait le long du bord gauche | identique | 165, 229 |
| 102 | $66 | damier | identique | 166, 230 |
| 103 | $67 | trait le long du bord droit | identique | 167, 231 |
| 104 | $68 | damier, moitié basse | identique | 168, 232 |
| 105 | $69 | triangle, moitié haut gauche pleine | rayures diagonales, montant vers la droite | 169, 233 |
| 106 | $6A | trait le long du bord droit (comme 103) | identique | 170, 234 |
| 107 | $6B | jonction en T : trait vertical du milieu avec une branche à droite | identique | 171, 235 |
| 108 | $6C | quart bas droit plein | identique | 172, 236 |
| 109 | $6D | coin, du haut vers la droite | identique | 173, 237 |
| 110 | $6E | coin, de la gauche vers le bas | identique | 174, 238 |
| 111 | $6F | trait épais le long du bord bas | identique | 175, 239 |
| 112 | $70 | coin, de la droite vers le bas | identique | 176, 240 |
| 113 | $71 | jonction en T : trait horizontal du milieu avec une branche vers le haut | identique | 177, 241 |
| 114 | $72 | jonction en T : trait horizontal du milieu avec une branche vers le bas | identique | 178, 242 |
| 115 | $73 | jonction en T : trait vertical du milieu avec une branche à gauche | identique | 179, 243 |
| 116 | $74 | trait le long du bord gauche (comme 101) | identique | 180, 244 |
| 117 | $75 | trois huitièmes gauches pleins | identique | 181, 245 |
| 118 | $76 | trois huitièmes droits pleins | identique | 182, 246 |
| 119 | $77 | trait épais le long du bord haut | identique | 183, 247 |
| 120 | $78 | trois huitièmes hauts pleins | identique | 184, 248 |
| 121 | $79 | trois huitièmes bas pleins | identique | 185, 249 |
| 122 | $7A | coin le long des bords droit et bas | coche | 186, 250 |
| 123 | $7B | quart bas gauche plein | identique | 187, 251 |
| 124 | $7C | quart haut droit plein | identique | 188, 252 |
| 125 | $7D | coin, du haut vers la gauche | identique | 189, 253 |
| 126 | $7E | quart haut gauche plein | identique | 190, 254 |
| 127 | $7F | quarts haut gauche et bas droit pleins | identique | 191 |

Certains caractères graphiques sont dessinés deux fois dans la ROM : 64 et 67, 66 et 93 (jeu des majuscules seulement), 101 et 116, 103 et 106. Le code écran 96 est vide, comme l’espace (32).

## Caractères inverses {#reverse}

Ajouter 128 à un code écran donne le même caractère en vidéo inverse : les pixels allumés s’éteignent et inversement. La ROM contient ces dessins inversés dans la seconde moitié de chaque jeu, si bien que la vidéo inverse ne coûte rien au VIC-II ; dans un jeu propre au programme, les codes 128-255 peuvent contenir 128 autres caractères.

L’éditeur d’écran ajoute lui-même 128 entre les codes `{RVS ON}` (18) et `{RVS OFF}` (146), ou jusqu’au RETURN suivant ; l’indicateur est `RVS` (`$C7`).

```asm
        lda #$01 + $80      // reversed A
        sta $0400           // top left corner
```

Le curseur du KERNAL clignote en inversant le bit 7 du code écran sous lui.

## Du PETSCII aux codes écran {#petscii-to-screen}

La conversion ne dépend que du code, pas du jeu choisi :

| PETSCII | Code écran | Règle |
|---|---|---|
| 0-31 | — | codes de contrôle : rien n’est affiché |
| 32-63 | 32-63 | inchangé |
| 64-95 | 0-31 | soustraire 64 |
| 96-127 | 64-95 | soustraire 32 |
| 128-159 | — | codes de contrôle : rien n’est affiché |
| 160-191 | 96-127 | soustraire 64 |
| 192-254 | 64-126 | soustraire 128 |
| 255 | 94 | même caractère que 126 |

L’éditeur d’écran procède ainsi, puis ajoute 128 en vidéo inverse. Une routine qui fait de même, pour un programme qui écrit lui-même dans la mémoire d’écran :

```asm
// In: A = PETSCII code.
// Out: C = 0 and A = screen code, or C = 1 for a control code.
petscii_to_screen:
        cmp #$20
        bcc control         // 0-31
        cmp #$40
        bcc done            // 32-63: unchanged
        cmp #$60
        bcc minus64         // 64-95
        cmp #$80
        bcc minus32         // 96-127
        cmp #$a0
        bcc control         // 128-159
        cmp #$c0
        bcc minus64         // 160-191
        cmp #$ff
        beq pi              // 255
        and #$7f            // 192-254: minus 128
        clc
        rts
minus32:
        sec
        sbc #$20
        clc
        rts
minus64:
        sec
        sbc #$40
done:   clc
        rts
pi:     lda #$5e
        clc
        rts
control:
        sec
        rts
```

Dans l’autre sens, les codes écran 64-95 et 96-126 ont chacun deux codes PETSCII : 96-127 ou 192-223, et 160-190 ou 224-254 ; 94 en a un troisième, 255. Le clavier donne 192-223 (avec SHIFT) et 160-191 (avec C=).

## Encodages de l’assembleur {#assembler-encodings}

Dans KickAss et dans KernalKompiler, l’assembleur intégré, la directive [`.encoding`](kernalkompiler#encoding) choisit comment `.text` convertit les caractères d’une chaîne en octets. Les deux assembleurs produisent les mêmes octets. L’encodage par défaut est `screencode_mixed`.

| Encodage | Octets destinés à | Les lettres tapées en minuscules apparaissent comme |
|---|---|---|
| `screencode_mixed` | la mémoire d’écran, jeu minuscules et majuscules | des minuscules |
| `screencode_upper` | la mémoire d’écran, jeu majuscules et graphiques | des caractères graphiques (codes écran 97-122) |
| `petscii_mixed` | `CHROUT`, jeu minuscules et majuscules | des minuscules |
| `petscii_upper` | `CHROUT`, jeu majuscules et graphiques | des caractères graphiques (PETSCII 97-122) |
| `ascii` | d’autres machines : les octets du source inchangés | — |

Ce que `.text` écrit, par caractère du source :

| Source | `screencode_mixed` | `screencode_upper` | `petscii_mixed` | `petscii_upper` |
|---|---|---|---|---|
| `a`-`z` | 1-26 | 97-122 | 65-90 | 97-122 |
| `A`-`Z` | 65-90 | 1-26 | 193-218 | 65-90 |
| `@` `[` `]` | 0, 27, 29 | 0, 27, 29 | 64, 91, 93 | 64, 91, 93 |
| `£` | 28 | 28 | 92 | 92 |
| espace à `?` (chiffres, ponctuation) | inchangés (32-63) | inchangés (32-63) | inchangés (32-63) | inchangés (32-63) |
| `^` `_` | 94, 95 | 94, 95 | 94, 95 | 94, 95 |

L’accent grave et `{` `|` `}` `~` gardent aussi leur code ASCII (96, 123-126), qui affiche des caractères graphiques ; comme code écran, 96 est un blanc. `^` et `_` affichent `↑` et `←` avec un encodage PETSCII, mais donnent des caractères graphiques comme codes écran : y écrire `.byte 30` et `.byte 31` pour les flèches.

Le même mot dans chaque encodage :

| Encodage | Octets de `"Hello"` |
|---|---|
| `screencode_mixed` | $48 $05 $0C $0C $0F |
| `screencode_upper` | $08 $65 $6C $6C $6F |
| `petscii_mixed` | $C8 $45 $4C $4C $4F |
| `petscii_upper` | $48 $65 $6C $6C $6F |
| `ascii` | $48 $65 $6C $6C $6F |

```asm
        .encoding "screencode_upper"
msg:    .text "HELLO"               // 8 5 12 12 15
        ldx #4
loop:   lda msg,x
        sta $0400,x
        dex
        bpl loop
```

Avec le jeu des majuscules (celui de la mise sous tension), écrire les textes en capitales avec un encodage `_upper`. Avec les encodages `_mixed`, employer les deux casses comme en ASCII et choisir d’abord le jeu des minuscules (PETSCII 14, ou `$D018`, voir [choisir le jeu](#choosing-set)).
