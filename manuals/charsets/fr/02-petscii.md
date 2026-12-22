# Codes PETSCII {#petscii}

Le PETSCII est le code de caractères des machines Commodore. Il ressemble à l’ASCII pour l’espace, les chiffres et la ponctuation (codes 32-63) et pour les majuscules (65-90 dans le jeu des majuscules), puis s’en écarte : pas de minuscules en 97-122 mais des caractères graphiques, et des codes de contrôle en deux blocs, 0-31 et 128-159.

Un code PETSCII est ce que manipulent `CHR$` et `ASC`, ce que [`PRINT`](basic-v2#printing) et la routine du KERNAL `CHROUT` (`$FFD2`) envoient à l’écran, et ce que [`GET`](basic-v2#keyboard-input) et `GETIN` (`$FFE4`) renvoient pour une touche. Quand la destination est l’écran, l’éditeur d’écran du KERNAL exécute un code de contrôle, ou convertit le code en [code écran](#screen-codes) et l’écrit au curseur.

Ce qu’affiche un code imprimable dépend du [jeu choisi](#two-sets). Dans le jeu minuscules et majuscules, la casse est l’inverse de l’ASCII : les codes 65-90 affichent des minuscules, les codes 97-122 et 193-218 des majuscules.

## Codes de contrôle {#control-codes}

Ces codes n’affichent rien ; l’éditeur d’écran agit sur certains et ignore les autres. Les noms sont ceux employés couramment dans les listings, comme `{CLR}`. La colonne des touches donne toutes les combinaisons dont la table du KERNAL produit le code. Tapées pendant que l’éditeur attend une saisie, ces touches agissent comme les codes affichés, sauf en [mode guillemets](#quote-mode).

#### Codes 0-31

| Déc | Hex | Nom | Effet à l’affichage | Touches |
|---|---|---|---|---|
| 0 | $00 | — | aucun | CTRL+`@` |
| 1 | $01 | — | aucun | CTRL+A |
| 2 | $02 | — | aucun | CTRL+B |
| 3 | $03 | STOP | rien à l’écran ; code de RUN/STOP | RUN/STOP, CTRL+C |
| 4 | $04 | — | aucun | CTRL+D |
| 5 | $05 | WHT | couleur du texte blanc | CTRL+E, CTRL+2 |
| 6 | $06 | — | aucun | CTRL+F, CTRL+`←` |
| 7 | $07 | — | aucun | CTRL+G |
| 8 | $08 | — | verrouille le changement par SHIFT+C= | CTRL+H |
| 9 | $09 | — | déverrouille le changement par SHIFT+C= | CTRL+I |
| 10 | $0A | — | aucun | CTRL+J |
| 11 | $0B | — | aucun | CTRL+K |
| 12 | $0C | — | aucun | CTRL+L |
| 13 | $0D | RETURN | nouvelle ligne ; met fin aux modes inverse, guillemets et insertion | RETURN, CTRL+M |
| 14 | $0E | — | jeu minuscules/majuscules | CTRL+N |
| 15 | $0F | — | aucun | CTRL+O |
| 16 | $10 | — | aucun | CTRL+P |
| 17 | $11 | CRSR DOWN | curseur vers le bas | CRSR ↑↓, CTRL+Q |
| 18 | $12 | RVS ON | vidéo inverse active | CTRL+R, CTRL+9 |
| 19 | $13 | HOME | curseur au coin haut gauche | CLR/HOME, CTRL+S |
| 20 | $14 | DEL | efface le caractère à gauche du curseur | INST/DEL, CTRL+T |
| 21 | $15 | — | aucun | CTRL+U |
| 22 | $16 | — | aucun | CTRL+V |
| 23 | $17 | — | aucun | CTRL+W |
| 24 | $18 | — | aucun | CTRL+X |
| 25 | $19 | — | aucun | CTRL+Y |
| 26 | $1A | — | aucun | CTRL+Z |
| 27 | $1B | — | aucun | CTRL+`:` |
| 28 | $1C | RED | couleur du texte rouge | CTRL+3, CTRL+`£` |
| 29 | $1D | CRSR RIGHT | curseur vers la droite | CRSR ←→, CTRL+`;` |
| 30 | $1E | GRN | couleur du texte vert | CTRL+6, CTRL+`↑` |
| 31 | $1F | BLU | couleur du texte bleu | CTRL+7, CTRL+`=` |

#### Codes 128-159

| Déc | Hex | Nom | Effet à l’affichage | Touches |
|---|---|---|---|---|
| 128 | $80 | — | aucun | — |
| 129 | $81 | ORNG | couleur du texte orange | C=+1 |
| 130 | $82 | — | aucun | — |
| 131 | $83 | — | rien à l’écran ; code de SHIFT+RUN/STOP | SHIFT+RUN/STOP, C=+RUN/STOP |
| 132 | $84 | — | aucun | — |
| 133 | $85 | F1 | rien à l’écran ; touche de fonction | F1 |
| 134 | $86 | F3 | rien à l’écran ; touche de fonction | F3 |
| 135 | $87 | F5 | rien à l’écran ; touche de fonction | F5 |
| 136 | $88 | F7 | rien à l’écran ; touche de fonction | F7 |
| 137 | $89 | F2 | rien à l’écran ; touche de fonction | SHIFT+F1, C=+F1 |
| 138 | $8A | F4 | rien à l’écran ; touche de fonction | SHIFT+F3, C=+F3 |
| 139 | $8B | F6 | rien à l’écran ; touche de fonction | SHIFT+F5, C=+F5 |
| 140 | $8C | F8 | rien à l’écran ; touche de fonction | SHIFT+F7, C=+F7 |
| 141 | $8D | SHIFT RETURN | nouvelle ligne, comme 13 | SHIFT+RETURN, C=+RETURN |
| 142 | $8E | — | jeu majuscules/graphiques | — |
| 143 | $8F | — | aucun | — |
| 144 | $90 | BLK | couleur du texte noir | CTRL+1 |
| 145 | $91 | CRSR UP | curseur vers le haut | SHIFT+CRSR ↑↓, C=+CRSR ↑↓ |
| 146 | $92 | RVS OFF | vidéo inverse coupée | CTRL+0 |
| 147 | $93 | CLR | efface l’écran, curseur au coin haut gauche | SHIFT+CLR/HOME, C=+CLR/HOME |
| 148 | $94 | INST | insère un espace au curseur | SHIFT+INST/DEL, C=+INST/DEL |
| 149 | $95 | BRN | couleur du texte marron | C=+2 |
| 150 | $96 | LRED | couleur du texte rouge clair | C=+3 |
| 151 | $97 | GRY1 | couleur du texte gris foncé | C=+4 |
| 152 | $98 | GRY2 | couleur du texte gris | C=+5 |
| 153 | $99 | LGRN | couleur du texte vert clair | C=+6 |
| 154 | $9A | LBLU | couleur du texte bleu clair | C=+7 |
| 155 | $9B | GRY3 | couleur du texte gris clair | C=+8 |
| 156 | $9C | PUR | couleur du texte violet | CTRL+5 |
| 157 | $9D | CRSR LEFT | curseur vers la gauche | SHIFT+CRSR ←→, C=+CRSR ←→ |
| 158 | $9E | YEL | couleur du texte jaune | CTRL+8 |
| 159 | $9F | CYN | couleur du texte cyan | CTRL+4 |

Remarques :

- RUN/STOP (3) et SHIFT+RUN/STOP (131) agissent surtout avant d’atteindre le tampon : le BASIC arrête le programme, et en mode direct l’éditeur tape `LOAD` et `RUN` pour SHIFT+RUN/STOP. `GET` ne reçoit le code 3 que si le test d’arrêt du KERNAL est désactivé.
- Les codes de couleur sont décrits dans [codes de couleur](#colours).
- Les codes 8, 9, 14 et 142 sont décrits dans [changer de jeu au clavier](#switching).
- Les codes sans effet passent tout de même par `CHROUT` : une imprimante ou un fichier les reçoit tels quels.

## Modes guillemets et insertion {#quote-mode}

Pour que les programmes puissent ranger des codes de contrôle dans des chaînes, l’éditeur a deux modes où la plupart des codes de contrôle sont montrés au lieu d’être exécutés :

- le mode guillemets, après un nombre impair de `"` sur la ligne, indicateur `QTSW` (`$D4`) ;
- le mode insertion, pour autant de caractères que INST a ouvert d’espaces, compteur `INSRT` (`$D8`).

Dans ces modes, un code de contrôle apparaît comme un caractère inverse : les codes 0-31 montrent le code écran inverse 128-159 (le `@`, le `A`… inverses), les codes 128-159 le code écran inverse 192-223 (graphiques inverses). `{CLR}` dans une chaîne apparaît ainsi comme un cœur inverse, `{HOME}` comme un `S` inverse. RETURN et SHIFT+RETURN agissent toujours. DEL efface encore en mode guillemets, mais apparaît en inverse en mode insertion.

## Touches de fonction {#function-keys}

Les touches de fonction ne font que renvoyer des codes ; ni le BASIC ni le KERNAL ne leur donnent de sens. F2, F4, F6 et F8 sont SHIFT avec F1, F3, F5 et F7.

| Touche | Code | Touche | Code |
|---|---|---|---|
| F1 | 133 | F2 | 137 |
| F3 | 134 | F4 | 138 |
| F5 | 135 | F6 | 139 |
| F7 | 136 | F8 | 140 |

```basic
10 GET K$:IF K$="" THEN 10
20 IF K$=CHR$(133) THEN PRINT "F1"
30 GOTO 10
```

## Codes 32 à 127 {#codes-32-127}

La colonne du code écran donne l’octet écrit dans la mémoire d’écran. La colonne des touches donne les combinaisons dont la table du KERNAL produit le code ; les codes 96-127 ne viennent d’aucune touche, puisque SHIFT+lettre donne 192-223.

#### Codes 32-63

| Déc | Hex | Code écran | Majuscules/graphiques | Minuscules/majuscules | Touches |
|---|---|---|---|---|---|
| 32 | $20 | 32 | espace | identique | ESPACE |
| 33 | $21 | 33 | `!` | identique | SHIFT+1 |
| 34 | $22 | 34 | `"` | identique | SHIFT+2 |
| 35 | $23 | 35 | `#` | identique | SHIFT+3 |
| 36 | $24 | 36 | `$` | identique | SHIFT+4 |
| 37 | $25 | 37 | `%` | identique | SHIFT+5 |
| 38 | $26 | 38 | `&` | identique | SHIFT+6 |
| 39 | $27 | 39 | `'` | identique | SHIFT+7 |
| 40 | $28 | 40 | `(` | identique | SHIFT+8 |
| 41 | $29 | 41 | `)` | identique | SHIFT+9, C=+9 |
| 42 | $2A | 42 | `*` | identique | `*` |
| 43 | $2B | 43 | `+` | identique | `+` |
| 44 | $2C | 44 | `,` | identique | `,` |
| 45 | $2D | 45 | `-` | identique | `-` |
| 46 | $2E | 46 | `.` | identique | `.` |
| 47 | $2F | 47 | `/` | identique | `/` |
| 48 | $30 | 48 | `0` | identique | 0, SHIFT+0, C=+0 |
| 49 | $31 | 49 | `1` | identique | 1 |
| 50 | $32 | 50 | `2` | identique | 2 |
| 51 | $33 | 51 | `3` | identique | 3 |
| 52 | $34 | 52 | `4` | identique | 4 |
| 53 | $35 | 53 | `5` | identique | 5 |
| 54 | $36 | 54 | `6` | identique | 6 |
| 55 | $37 | 55 | `7` | identique | 7 |
| 56 | $38 | 56 | `8` | identique | 8 |
| 57 | $39 | 57 | `9` | identique | 9 |
| 58 | $3A | 58 | `:` | identique | `:` |
| 59 | $3B | 59 | `;` | identique | `;` |
| 60 | $3C | 60 | `<` | identique | SHIFT+`,`, C=+`,` |
| 61 | $3D | 61 | `=` | identique | `=`, SHIFT+`=`, C=+`=` |
| 62 | $3E | 62 | `>` | identique | SHIFT+`.`, C=+`.` |
| 63 | $3F | 63 | `?` | identique | SHIFT+`/`, C=+`/` |

#### Codes 64-95

| Déc | Hex | Code écran | Majuscules/graphiques | Minuscules/majuscules | Touches |
|---|---|---|---|---|---|
| 64 | $40 | 0 | `@` | identique | `@` |
| 65 | $41 | 1 | `A` | `a` | A |
| 66 | $42 | 2 | `B` | `b` | B |
| 67 | $43 | 3 | `C` | `c` | C |
| 68 | $44 | 4 | `D` | `d` | D |
| 69 | $45 | 5 | `E` | `e` | E |
| 70 | $46 | 6 | `F` | `f` | F |
| 71 | $47 | 7 | `G` | `g` | G |
| 72 | $48 | 8 | `H` | `h` | H |
| 73 | $49 | 9 | `I` | `i` | I |
| 74 | $4A | 10 | `J` | `j` | J |
| 75 | $4B | 11 | `K` | `k` | K |
| 76 | $4C | 12 | `L` | `l` | L |
| 77 | $4D | 13 | `M` | `m` | M |
| 78 | $4E | 14 | `N` | `n` | N |
| 79 | $4F | 15 | `O` | `o` | O |
| 80 | $50 | 16 | `P` | `p` | P |
| 81 | $51 | 17 | `Q` | `q` | Q |
| 82 | $52 | 18 | `R` | `r` | R |
| 83 | $53 | 19 | `S` | `s` | S |
| 84 | $54 | 20 | `T` | `t` | T |
| 85 | $55 | 21 | `U` | `u` | U |
| 86 | $56 | 22 | `V` | `v` | V |
| 87 | $57 | 23 | `W` | `w` | W |
| 88 | $58 | 24 | `X` | `x` | X |
| 89 | $59 | 25 | `Y` | `y` | Y |
| 90 | $5A | 26 | `Z` | `z` | Z |
| 91 | $5B | 27 | `[` | identique | SHIFT+`:`, C=+`:` |
| 92 | $5C | 28 | `£` | identique | `£` |
| 93 | $5D | 29 | `]` | identique | SHIFT+`;`, C=+`;` |
| 94 | $5E | 30 | `↑` | identique | `↑` |
| 95 | $5F | 31 | `←` | identique | `←`, SHIFT+`←`, C=+`←` |

#### Codes 96-127

| Déc | Hex | Code écran | Majuscules/graphiques | Minuscules/majuscules | Touches |
|---|---|---|---|---|---|
| 96 | $60 | 64 | trait horizontal, milieu | identique | — |
| 97 | $61 | 65 | pique | `A` | — |
| 98 | $62 | 66 | trait vertical, milieu | `B` | — |
| 99 | $63 | 67 | trait horizontal, milieu (comme 64) | `C` | — |
| 100 | $64 | 68 | trait horizontal, un peu au-dessus du milieu | `D` | — |
| 101 | $65 | 69 | trait horizontal, haut | `E` | — |
| 102 | $66 | 70 | trait horizontal, un peu sous le milieu | `F` | — |
| 103 | $67 | 71 | trait vertical, un peu à gauche du milieu | `G` | — |
| 104 | $68 | 72 | trait vertical, un peu à droite du milieu | `H` | — |
| 105 | $69 | 73 | coin arrondi, de la gauche vers le bas | `I` | — |
| 106 | $6A | 74 | coin arrondi, du haut vers la droite | `J` | — |
| 107 | $6B | 75 | coin arrondi, du haut vers la gauche | `K` | — |
| 108 | $6C | 76 | coin le long des bords gauche et bas | `L` | — |
| 109 | $6D | 77 | diagonale, du haut à gauche au bas à droite | `M` | — |
| 110 | $6E | 78 | diagonale, du bas à gauche au haut à droite | `N` | — |
| 111 | $6F | 79 | coin le long des bords haut et gauche | `O` | — |
| 112 | $70 | 80 | coin le long des bords haut et droit | `P` | — |
| 113 | $71 | 81 | disque plein | `Q` | — |
| 114 | $72 | 82 | trait horizontal, bas | `R` | — |
| 115 | $73 | 83 | cœur | `S` | — |
| 116 | $74 | 84 | trait vertical, à gauche | `T` | — |
| 117 | $75 | 85 | coin arrondi, de la droite vers le bas | `U` | — |
| 118 | $76 | 86 | croix diagonale | `V` | — |
| 119 | $77 | 87 | cercle vide | `W` | — |
| 120 | $78 | 88 | trèfle | `X` | — |
| 121 | $79 | 89 | trait vertical, à droite | `Y` | — |
| 122 | $7A | 90 | carreau | `Z` | — |
| 123 | $7B | 91 | croix des traits du milieu | identique | — |
| 124 | $7C | 92 | damier, moitié gauche | identique | — |
| 125 | $7D | 93 | trait vertical, milieu (comme 66) | identique | — |
| 126 | $7E | 94 | π | damier (décalé par rapport à 102) | — |
| 127 | $7F | 95 | triangle, moitié haut droite pleine | rayures diagonales, descendant vers la droite | — |

## Plages en miroir {#mirror-ranges}

Au-delà de 160, plusieurs codes affichent le même caractère qu’un code plus bas :

| Codes | Mêmes caractères que | Règle |
|---|---|---|
| 192-223 | 96-127 | soustraire 96 |
| 224-254 | 160-190 | soustraire 64 |
| 255 | 126 | π, ou un damier dans le jeu des minuscules |

Avec SHIFT, le clavier donne la copie haute : SHIFT+lettre renvoie 193-218 et non 97-122, et SHIFT+`*` renvoie 192. Avec C=, il donne la copie basse, 160-191. Aucune touche ne donne 96-127 ni 224-255 : un programme qui teste une touche lue par `GET` doit comparer avec le code que donne le clavier. Le code 160 (SHIFT+ESPACE) affiche un blanc comme l’espace, mais son code écran est 96 et non 32.

## Codes 160 à 255 {#codes-160-255}

#### Codes 160-191

| Déc | Hex | Code écran | Majuscules/graphiques | Minuscules/majuscules | Touches |
|---|---|---|---|---|---|
| 160 | $A0 | 96 | vide (comme l’espace) | identique | SHIFT+ESPACE, C=+ESPACE |
| 161 | $A1 | 97 | moitié gauche pleine | identique | C=+K |
| 162 | $A2 | 98 | moitié basse pleine | identique | C=+I |
| 163 | $A3 | 99 | trait fin le long du bord haut | identique | C=+T |
| 164 | $A4 | 100 | trait fin le long du bord bas | identique | C=+`@` |
| 165 | $A5 | 101 | trait le long du bord gauche | identique | C=+G |
| 166 | $A6 | 102 | damier | identique | C=+`+` |
| 167 | $A7 | 103 | trait le long du bord droit | identique | C=+M |
| 168 | $A8 | 104 | damier, moitié basse | identique | C=+`£` |
| 169 | $A9 | 105 | triangle, moitié haut gauche pleine | rayures diagonales, montant vers la droite | SHIFT+`£` |
| 170 | $AA | 106 | trait le long du bord droit (comme 103) | identique | C=+N |
| 171 | $AB | 107 | jonction en T : trait vertical du milieu avec une branche à droite | identique | C=+Q |
| 172 | $AC | 108 | quart bas droit plein | identique | C=+D |
| 173 | $AD | 109 | coin, du haut vers la droite | identique | C=+Z |
| 174 | $AE | 110 | coin, de la gauche vers le bas | identique | C=+S |
| 175 | $AF | 111 | trait épais le long du bord bas | identique | C=+P |
| 176 | $B0 | 112 | coin, de la droite vers le bas | identique | C=+A |
| 177 | $B1 | 113 | jonction en T : trait horizontal du milieu avec une branche vers le haut | identique | C=+E |
| 178 | $B2 | 114 | jonction en T : trait horizontal du milieu avec une branche vers le bas | identique | C=+R |
| 179 | $B3 | 115 | jonction en T : trait vertical du milieu avec une branche à gauche | identique | C=+W |
| 180 | $B4 | 116 | trait le long du bord gauche (comme 101) | identique | C=+H |
| 181 | $B5 | 117 | trois huitièmes gauches pleins | identique | C=+J |
| 182 | $B6 | 118 | trois huitièmes droits pleins | identique | C=+L |
| 183 | $B7 | 119 | trait épais le long du bord haut | identique | C=+Y |
| 184 | $B8 | 120 | trois huitièmes hauts pleins | identique | C=+U |
| 185 | $B9 | 121 | trois huitièmes bas pleins | identique | C=+O |
| 186 | $BA | 122 | coin le long des bords droit et bas | coche | SHIFT+`@` |
| 187 | $BB | 123 | quart bas gauche plein | identique | C=+F |
| 188 | $BC | 124 | quart haut droit plein | identique | C=+C |
| 189 | $BD | 125 | coin, du haut vers la gauche | identique | C=+X |
| 190 | $BE | 126 | quart haut gauche plein | identique | C=+V |
| 191 | $BF | 127 | quarts haut gauche et bas droit pleins | identique | C=+B |

#### Codes 192-223

| Déc | Hex | Comme | Code écran | Majuscules/graphiques | Minuscules/majuscules | Touches |
|---|---|---|---|---|---|---|
| 192 | $C0 | 96 | 64 | trait horizontal, milieu | identique | SHIFT+`*` |
| 193 | $C1 | 97 | 65 | pique | `A` | SHIFT+A |
| 194 | $C2 | 98 | 66 | trait vertical, milieu | `B` | SHIFT+B |
| 195 | $C3 | 99 | 67 | trait horizontal, milieu (comme 64) | `C` | SHIFT+C |
| 196 | $C4 | 100 | 68 | trait horizontal, un peu au-dessus du milieu | `D` | SHIFT+D |
| 197 | $C5 | 101 | 69 | trait horizontal, haut | `E` | SHIFT+E |
| 198 | $C6 | 102 | 70 | trait horizontal, un peu sous le milieu | `F` | SHIFT+F |
| 199 | $C7 | 103 | 71 | trait vertical, un peu à gauche du milieu | `G` | SHIFT+G |
| 200 | $C8 | 104 | 72 | trait vertical, un peu à droite du milieu | `H` | SHIFT+H |
| 201 | $C9 | 105 | 73 | coin arrondi, de la gauche vers le bas | `I` | SHIFT+I |
| 202 | $CA | 106 | 74 | coin arrondi, du haut vers la droite | `J` | SHIFT+J |
| 203 | $CB | 107 | 75 | coin arrondi, du haut vers la gauche | `K` | SHIFT+K |
| 204 | $CC | 108 | 76 | coin le long des bords gauche et bas | `L` | SHIFT+L |
| 205 | $CD | 109 | 77 | diagonale, du haut à gauche au bas à droite | `M` | SHIFT+M |
| 206 | $CE | 110 | 78 | diagonale, du bas à gauche au haut à droite | `N` | SHIFT+N |
| 207 | $CF | 111 | 79 | coin le long des bords haut et gauche | `O` | SHIFT+O |
| 208 | $D0 | 112 | 80 | coin le long des bords haut et droit | `P` | SHIFT+P |
| 209 | $D1 | 113 | 81 | disque plein | `Q` | SHIFT+Q |
| 210 | $D2 | 114 | 82 | trait horizontal, bas | `R` | SHIFT+R |
| 211 | $D3 | 115 | 83 | cœur | `S` | SHIFT+S |
| 212 | $D4 | 116 | 84 | trait vertical, à gauche | `T` | SHIFT+T |
| 213 | $D5 | 117 | 85 | coin arrondi, de la droite vers le bas | `U` | SHIFT+U |
| 214 | $D6 | 118 | 86 | croix diagonale | `V` | SHIFT+V |
| 215 | $D7 | 119 | 87 | cercle vide | `W` | SHIFT+W |
| 216 | $D8 | 120 | 88 | trèfle | `X` | SHIFT+X |
| 217 | $D9 | 121 | 89 | trait vertical, à droite | `Y` | SHIFT+Y |
| 218 | $DA | 122 | 90 | carreau | `Z` | SHIFT+Z |
| 219 | $DB | 123 | 91 | croix des traits du milieu | identique | SHIFT+`+` |
| 220 | $DC | 124 | 92 | damier, moitié gauche | identique | C=+`-` |
| 221 | $DD | 125 | 93 | trait vertical, milieu (comme 66) | identique | SHIFT+`-` |
| 222 | $DE | 126 | 94 | π | damier (décalé par rapport à 102) | SHIFT+`↑`, C=+`↑` |
| 223 | $DF | 127 | 95 | triangle, moitié haut droite pleine | rayures diagonales, descendant vers la droite | C=+`*` |

#### Codes 224-255

| Déc | Hex | Comme | Code écran | Majuscules/graphiques | Minuscules/majuscules | Touches |
|---|---|---|---|---|---|---|
| 224 | $E0 | 160 | 96 | vide (comme l’espace) | identique | — |
| 225 | $E1 | 161 | 97 | moitié gauche pleine | identique | — |
| 226 | $E2 | 162 | 98 | moitié basse pleine | identique | — |
| 227 | $E3 | 163 | 99 | trait fin le long du bord haut | identique | — |
| 228 | $E4 | 164 | 100 | trait fin le long du bord bas | identique | — |
| 229 | $E5 | 165 | 101 | trait le long du bord gauche | identique | — |
| 230 | $E6 | 166 | 102 | damier | identique | — |
| 231 | $E7 | 167 | 103 | trait le long du bord droit | identique | — |
| 232 | $E8 | 168 | 104 | damier, moitié basse | identique | — |
| 233 | $E9 | 169 | 105 | triangle, moitié haut gauche pleine | rayures diagonales, montant vers la droite | — |
| 234 | $EA | 170 | 106 | trait le long du bord droit (comme 103) | identique | — |
| 235 | $EB | 171 | 107 | jonction en T : trait vertical du milieu avec une branche à droite | identique | — |
| 236 | $EC | 172 | 108 | quart bas droit plein | identique | — |
| 237 | $ED | 173 | 109 | coin, du haut vers la droite | identique | — |
| 238 | $EE | 174 | 110 | coin, de la gauche vers le bas | identique | — |
| 239 | $EF | 175 | 111 | trait épais le long du bord bas | identique | — |
| 240 | $F0 | 176 | 112 | coin, de la droite vers le bas | identique | — |
| 241 | $F1 | 177 | 113 | jonction en T : trait horizontal du milieu avec une branche vers le haut | identique | — |
| 242 | $F2 | 178 | 114 | jonction en T : trait horizontal du milieu avec une branche vers le bas | identique | — |
| 243 | $F3 | 179 | 115 | jonction en T : trait vertical du milieu avec une branche à gauche | identique | — |
| 244 | $F4 | 180 | 116 | trait le long du bord gauche (comme 101) | identique | — |
| 245 | $F5 | 181 | 117 | trois huitièmes gauches pleins | identique | — |
| 246 | $F6 | 182 | 118 | trois huitièmes droits pleins | identique | — |
| 247 | $F7 | 183 | 119 | trait épais le long du bord haut | identique | — |
| 248 | $F8 | 184 | 120 | trois huitièmes hauts pleins | identique | — |
| 249 | $F9 | 185 | 121 | trois huitièmes bas pleins | identique | — |
| 250 | $FA | 186 | 122 | coin le long des bords droit et bas | coche | — |
| 251 | $FB | 187 | 123 | quart bas gauche plein | identique | — |
| 252 | $FC | 188 | 124 | quart haut droit plein | identique | — |
| 253 | $FD | 189 | 125 | coin, du haut vers la gauche | identique | — |
| 254 | $FE | 190 | 126 | quart haut gauche plein | identique | — |
| 255 | $FF | 126 | 94 | π | damier (décalé par rapport à 102) | — |
