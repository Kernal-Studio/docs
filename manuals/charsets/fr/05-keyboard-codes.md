# Codes du clavier {#keyboard-codes}

Le KERNAL lit le clavier 60 fois par seconde, dans sa routine d’interruption (`SCNKEY`, `$FF9F`). Il parcourt la matrice de touches 8 × 8 du CIA 1, note la touche enfoncée sous forme de code de touche (0-63) et la traduit en code PETSCII par l’une de quatre tables, choisie selon les touches de modification. Le code PETSCII va dans le tampon du clavier, où `GET`, `INPUT` et `GETIN` le trouvent. Le câblage et la lecture de la matrice sont décrits dans le [paquet CIA](cia#keyboard-scan) ; les périphériques d’entrée de Kernal Studio dans [périphériques](peripherals#input).

## Codes de touche {#key-codes}

| Adresse | Nom | Contenu |
|---|---|---|
| `$CB` (203) | `SFDX` | touche enfoncée lors de la dernière lecture, 64 si aucune |
| `$C5` (197) | `LSTX` | touche de la lecture précédente, pour détecter un nouvel appui et la répétition |

Le code de touche est la position de la touche dans la matrice : **code = colonne × 8 + ligne**, où la colonne est le bit du port A (`$DC00`) mis à 0 et la ligne le bit du port B (`$DC01`) lu à 0. La lecture commence par la colonne 0 et teste les lignes à partir du bit 0 en comptant : les codes suivent donc la matrice.

Remarques :

- SHIFT, C= et CTRL n’apparaissent jamais en `$CB` : ils ne font que positionner des [indicateurs](#shift-flags). RUN/STOP apparaît (code 63).
- Avec plusieurs touches enfoncées, `$CB` garde la dernière trouvée, celle de plus grand code.
- RESTORE n’est pas dans la matrice et n’a pas de code.
- SHIFT LOCK maintient le SHIFT gauche enfoncé.

Les jeux lisent souvent `$CB` plutôt que le tampon : il indique si une touche est tenue maintenant, sans délai de répétition ni tampon à vider. La valeur reste valable entre deux lectures de l’interruption du KERNAL.

```asm
wait:   lda $cb
        cmp #60             // SPACE
        bne wait
```

## Table des codes de touche {#key-code-table}

Les quatre dernières colonnes donnent la valeur des quatre [tables de décodage](#decode-tables) pour la touche, en codes PETSCII décimaux ; « — » représente `$FF`, aucun caractère. Pour SHIFT, C= et CTRL, les valeurs 1, 2 et 4 sont des indicateurs, pas des caractères.

#### Codes de touche 0-31

| Code | Hex | Touche | Colonne (PA) | Ligne (PB) | Seule | SHIFT | C= | CTRL |
|---|---|---|---|---|---|---|---|---|
| 0 | $00 | INST/DEL | 0 | 0 | 20 | 148 | 148 | — |
| 1 | $01 | RETURN | 0 | 1 | 13 | 141 | 141 | — |
| 2 | $02 | CRSR ←→ | 0 | 2 | 29 | 157 | 157 | — |
| 3 | $03 | F7 | 0 | 3 | 136 | 140 | 140 | — |
| 4 | $04 | F1 | 0 | 4 | 133 | 137 | 137 | — |
| 5 | $05 | F3 | 0 | 5 | 134 | 138 | 138 | — |
| 6 | $06 | F5 | 0 | 6 | 135 | 139 | 139 | — |
| 7 | $07 | CRSR ↑↓ | 0 | 7 | 17 | 145 | 145 | — |
| 8 | $08 | 3 | 1 | 0 | 51 | 35 | 150 | 28 |
| 9 | $09 | W | 1 | 1 | 87 | 215 | 179 | 23 |
| 10 | $0A | A | 1 | 2 | 65 | 193 | 176 | 1 |
| 11 | $0B | 4 | 1 | 3 | 52 | 36 | 151 | 159 |
| 12 | $0C | Z | 1 | 4 | 90 | 218 | 173 | 26 |
| 13 | $0D | S | 1 | 5 | 83 | 211 | 174 | 19 |
| 14 | $0E | E | 1 | 6 | 69 | 197 | 177 | 5 |
| 15 | $0F | SHIFT gauche | 1 | 7 | 1 | 1 | 1 | — |
| 16 | $10 | 5 | 2 | 0 | 53 | 37 | 152 | 156 |
| 17 | $11 | R | 2 | 1 | 82 | 210 | 178 | 18 |
| 18 | $12 | D | 2 | 2 | 68 | 196 | 172 | 4 |
| 19 | $13 | 6 | 2 | 3 | 54 | 38 | 153 | 30 |
| 20 | $14 | C | 2 | 4 | 67 | 195 | 188 | 3 |
| 21 | $15 | F | 2 | 5 | 70 | 198 | 187 | 6 |
| 22 | $16 | T | 2 | 6 | 84 | 212 | 163 | 20 |
| 23 | $17 | X | 2 | 7 | 88 | 216 | 189 | 24 |
| 24 | $18 | 7 | 3 | 0 | 55 | 39 | 154 | 31 |
| 25 | $19 | Y | 3 | 1 | 89 | 217 | 183 | 25 |
| 26 | $1A | G | 3 | 2 | 71 | 199 | 165 | 7 |
| 27 | $1B | 8 | 3 | 3 | 56 | 40 | 155 | 158 |
| 28 | $1C | B | 3 | 4 | 66 | 194 | 191 | 2 |
| 29 | $1D | H | 3 | 5 | 72 | 200 | 180 | 8 |
| 30 | $1E | U | 3 | 6 | 85 | 213 | 184 | 21 |
| 31 | $1F | V | 3 | 7 | 86 | 214 | 190 | 22 |

#### Codes de touche 32-63

| Code | Hex | Touche | Colonne (PA) | Ligne (PB) | Seule | SHIFT | C= | CTRL |
|---|---|---|---|---|---|---|---|---|
| 32 | $20 | 9 | 4 | 0 | 57 | 41 | 41 | 18 |
| 33 | $21 | I | 4 | 1 | 73 | 201 | 162 | 9 |
| 34 | $22 | J | 4 | 2 | 74 | 202 | 181 | 10 |
| 35 | $23 | 0 | 4 | 3 | 48 | 48 | 48 | 146 |
| 36 | $24 | M | 4 | 4 | 77 | 205 | 167 | 13 |
| 37 | $25 | K | 4 | 5 | 75 | 203 | 161 | 11 |
| 38 | $26 | O | 4 | 6 | 79 | 207 | 185 | 15 |
| 39 | $27 | N | 4 | 7 | 78 | 206 | 170 | 14 |
| 40 | $28 | `+` | 5 | 0 | 43 | 219 | 166 | — |
| 41 | $29 | P | 5 | 1 | 80 | 208 | 175 | 16 |
| 42 | $2A | L | 5 | 2 | 76 | 204 | 182 | 12 |
| 43 | $2B | `-` | 5 | 3 | 45 | 221 | 220 | — |
| 44 | $2C | `.` | 5 | 4 | 46 | 62 | 62 | — |
| 45 | $2D | `:` | 5 | 5 | 58 | 91 | 91 | 27 |
| 46 | $2E | `@` | 5 | 6 | 64 | 186 | 164 | 0 |
| 47 | $2F | `,` | 5 | 7 | 44 | 60 | 60 | — |
| 48 | $30 | `£` | 6 | 0 | 92 | 169 | 168 | 28 |
| 49 | $31 | `*` | 6 | 1 | 42 | 192 | 223 | — |
| 50 | $32 | `;` | 6 | 2 | 59 | 93 | 93 | 29 |
| 51 | $33 | CLR/HOME | 6 | 3 | 19 | 147 | 147 | — |
| 52 | $34 | SHIFT droit | 6 | 4 | 1 | 1 | 1 | — |
| 53 | $35 | `=` | 6 | 5 | 61 | 61 | 61 | 31 |
| 54 | $36 | `↑` | 6 | 6 | 94 | 222 | 222 | 30 |
| 55 | $37 | `/` | 6 | 7 | 47 | 63 | 63 | — |
| 56 | $38 | 1 | 7 | 0 | 49 | 33 | 129 | 144 |
| 57 | $39 | `←` | 7 | 1 | 95 | 95 | 95 | 6 |
| 58 | $3A | CTRL | 7 | 2 | 4 | 4 | 4 | — |
| 59 | $3B | 2 | 7 | 3 | 50 | 34 | 149 | 5 |
| 60 | $3C | ESPACE | 7 | 4 | 32 | 160 | 160 | — |
| 61 | $3D | C= | 7 | 5 | 2 | 2 | 2 | — |
| 62 | $3E | Q | 7 | 6 | 81 | 209 | 171 | 17 |
| 63 | $3F | RUN/STOP | 7 | 7 | 3 | 131 | 131 | — |

## Touches de modification {#shift-flags}

| Adresse | Nom | Contenu |
|---|---|---|
| `$028D` (653) | [`SHFLAG`](c64-memory#shflag) | touches de modification tenues lors de la dernière lecture : bit 0 SHIFT (l’une ou l’autre, ou SHIFT LOCK), bit 1 C=, bit 2 CTRL |
| `$028E` (654) | `LSTSHF` | valeur de `SHFLAG` à la lecture précédente |

Après la lecture, le KERNAL choisit la table de décodage d’après `SHFLAG` :

| `SHFLAG` | Touches tenues | Table |
|---|---|---|
| 0 | aucune | normale |
| 1 | SHIFT | SHIFT |
| 2 | C= | C= |
| 3 | SHIFT et C= | change de jeu de caractères quand la paire apparaît, sauf [verrou](#switching) ; aucune autre touche n’est lue tant que la paire reste enfoncée. Verrouillé : normale |
| 4-7 | CTRL, avec ou sans les autres | CTRL |

CTRL l’emporte sur les autres touches de modification. SHIFT+C= ne change de jeu que lorsque `SHFLAG` passe à 3 : la comparaison avec `LSTSHF` évite un changement à chaque lecture tant que les touches restent enfoncées.

Un programme lit `$028D` pour savoir quelles touches de modification sont tenues, par exemple pour distinguer SHIFT+F1 de F1 sans passer par les codes.

## Tables de décodage {#decode-tables}

Les quatre tables du KERNAL comptent 65 octets chacune : un code PETSCII par code de touche, puis `$FF` pour le code 64 (aucune touche).

| Table | Adresse |
|---|---|
| Normale | `$EB81-$EBC1` |
| SHIFT | `$EBC2-$EC02` |
| C= | `$EC03-$EC43` |
| CTRL | `$EC78-$ECB8` |

La table d’adresses en `$EB79` contient leurs quatre adresses, dans cet ordre. La routine qui choisit la table (`$EB48`) est appelée par le vecteur `KEYLOG` en `$028F-$0290`, et laisse l’adresse de la table choisie dans `KEYTAB` (`$F5-$F6`). Le KERNAL lit ensuite le code en `KEYTAB + code de touche`.

Pour donner au clavier une autre disposition, copier les tables en RAM, les modifier, et faire pointer `KEYLOG` sur une routine qui range l’adresse de la bonne table en `$F5-$F6` et continue en `$EAE0`, le décodage du KERNAL. Dans les tables C= et SHIFT, les touches du curseur, RETURN, INST/DEL et les touches de fonction donnent les mêmes codes ; dans la table CTRL, les touches de la colonne 0 ne donnent rien.

## Répétition et tampon du clavier {#key-repeat}

| Adresse | Nom | Contenu |
|---|---|---|
| `$0277-$0280` | [`KEYD`](c64-memory#keyd) | tampon du clavier, codes PETSCII en attente de lecture |
| `$C6` (198) | `NDX` | nombre de codes dans le tampon |
| `$0289` (649) | `XMAX` | taille utilisée du tampon, 10 à la réinitialisation |
| `$028A` (650) | [`RPTFLG`](c64-memory#rptflg) | répétition : `$80` toutes les touches, `$40` aucune, `$00` (réinitialisation) seulement ESPACE, INST/DEL et les touches du curseur |

Une touche tenue attend d’abord 16 lectures (environ un quart de seconde), puis se répète toutes les 4 lectures, mais seulement quand le tampon est vide. Une touche qui arrive quand le tampon est plein est perdue.

Un programme peut taper à la place de l’utilisateur en remplissant le tampon : `POKE 631,13:POKE 198,1` laisse un RETURN que l’éditeur lit dès la fin du programme. Vider le tampon (`POKE 198,0`, ou `lda #0` / `sta $c6`) avant d’attendre une touche évite de lire des touches enfoncées plus tôt.
