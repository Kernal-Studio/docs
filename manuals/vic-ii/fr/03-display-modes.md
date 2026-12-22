# Modes d’affichage {#display-modes}

Trois bits choisissent la façon dont le VIC-II transforme l’écran, la RAM couleur et les données de caractères ou de bitmap en pixels : ECM (bit 6 de `$D011`), BMM (bit 5 de `$D011`) et MCM (bit 4 de `$D016`).

| ECM | BMM | MCM | Mode |
|---|---|---|---|
| 0 | 0 | 0 | [Texte standard](#standard-text) |
| 0 | 0 | 1 | [Texte multicolore](#multicolor-text) |
| 1 | 0 | 0 | [Texte en couleur de fond étendue](#extended-background-mode) |
| 0 | 1 | 0 | [Bitmap haute résolution](#hires-bitmap) |
| 0 | 1 | 1 | [Bitmap multicolore](#multicolor-bitmap) |
| 1 | 0 | 1 | [Invalide](#invalid-modes) |
| 1 | 1 | 0 | [Invalide](#invalid-modes) |
| 1 | 1 | 1 | [Invalide](#invalid-modes) |

Dans tous les modes, la fenêtre d’affichage mesure 320 × 200 pixels à l’intérieur de la bordure, en 40 × 25 cases de 8 × 8 pixels. Chaque case a un octet dans l’écran et un dans la RAM couleur, lus une fois par rangée de caractères lors d’une [badline](#badlines). La couleur de fond 0 (`$D021`) et la bordure (`$D020`) s’appliquent partout.

Les pixels sont soit de **fond**, soit de **premier plan**. La différence ne se limite pas à la couleur : les sprites placés derrière le graphisme (`$D01B`) n’apparaissent qu’à travers les pixels de fond, et seuls les pixels de premier plan provoquent des [collisions sprite-fond](#sprite-collisions).

Les bits de mode peuvent changer au milieu de l’écran par une interruption raster, par exemple pour afficher un bitmap en haut et du texte en bas.

## Mode texte standard {#standard-text}

Chaque octet de l’écran est un code de caractère (0-255) dont les 8 octets sont lus dans le jeu de caractères. Sur chaque ligne du caractère, un bit à 1 est un pixel de premier plan, dans la couleur donnée par la cellule de RAM couleur ; un bit à 0 montre la couleur de fond 0 (`$D021`).

C’est le mode de l’écran du BASIC : une couleur de fond pour tout l’écran, une couleur de premier plan par caractère.

## Mode texte multicolore {#multicolor-text}

Mettre MCM à 1 (bit 4 de `$D016`). Le bit 3 de chaque cellule de RAM couleur choisit alors le mode de ce caractère :

- bit 3 = 0 : le caractère s’affiche comme en texte standard, dans la couleur 0-7 (bits 0-2 de la cellule) ;
- bit 3 = 1 : le caractère est multicolore. Ses pixels se lisent par paires de bits, chaque paire donnant un pixel large de deux : 4 × 8 pixels par caractère.

| Paire de bits | Couleur | Nature |
|---|---|---|
| `%00` | Fond 0 (`$D021`) | fond |
| `%01` | Fond 1 (`$D022`) | fond |
| `%10` | Fond 2 (`$D023`) | premier plan |
| `%11` | Bits 0-2 de la RAM couleur (couleurs 0-7) | premier plan |

Trois couleurs sont communes à tout l’écran et la quatrième vient de chaque case, limitée aux huit premières couleurs. Caractères haute résolution et multicolores se mélangent librement sur un même écran ; les décors de jeux faits de tuiles utilisent souvent ce mode.

## Mode couleur de fond étendue {#extended-background-mode}

Mettre ECM à 1 (bit 6 de `$D011`). Les deux bits de poids fort de chaque code d’écran choisissent la couleur de fond de la case, et seuls les 6 bits de poids faible désignent un caractère : seuls les 64 premiers caractères du jeu peuvent donc s’afficher.

| Bits 6-7 du code | Fond de la case |
|---|---|
| `%00` | `$D021` |
| `%01` | `$D022` |
| `%10` | `$D023` |
| `%11` | `$D024` |

Les pixels de premier plan prennent la couleur de la RAM couleur, comme en texte standard. Ce mode donne des caractères en pleine résolution sur quatre fonds différents, pour des entrées de menu en surbrillance ou des fenêtres de texte encadrées.

## Mode bitmap haute résolution {#hires-bitmap}

Mettre BMM à 1 (bit 5 de `$D011`). Le VIC-II ne lit plus de jeu de caractères : il lit un bitmap de 8000 octets au décalage `$0000` ou `$2000` de sa banque (bit 3 de `$D018`). Chaque bit est un pixel de l’image de 320 × 200.

Le bitmap est rangé par cases, comme un écran de caractères dont les 1000 caractères seraient tous différents : les 8 octets de la première case (en haut à gauche), puis les 8 octets de la case à sa droite, et ainsi de suite. L’octet qui contient le pixel (x, y) se trouve en :

```text
bitmap + (y / 8) * 320 + (x / 8) * 8 + (y AND 7)
```

et le pixel est le bit 7 - (x AND 7) de cet octet. Les couleurs viennent de l’**écran** et non de la RAM couleur : pour chaque case, le quartet de poids fort de son octet d’écran colore les bits à 1 (premier plan), le quartet de poids faible les bits à 0 (fond). Chaque case de 8 × 8 a donc deux couleurs propres.

Une mise en place courante dans la banque 0, écran en `$0400` et bitmap en `$2000` :

```asm
lda $d011
ora #%00100000      // BMM actif
sta $d011
lda #$18            // écran $0400, bitmap $2000
sta $d018
```

## Mode bitmap multicolore {#multicolor-bitmap}

Mettre BMM et MCM à 1. Le bitmap garde la même disposition, mais chaque paire de bits donne un pixel large de deux : 160 × 200 pixels, avec jusqu’à quatre couleurs dans chaque case de 4 × 8 :

| Paire de bits | Couleur | Nature |
|---|---|---|
| `%00` | Fond 0 (`$D021`) | fond |
| `%01` | Octet d’écran, quartet de poids fort | fond |
| `%10` | Octet d’écran, quartet de poids faible | premier plan |
| `%11` | Cellule de RAM couleur | premier plan |

C’est le format habituel des images C64 (la disposition « Koala » : bitmap, écran, RAM couleur et couleur de fond). Il demande aussi de remplir la RAM couleur, soit 1000 écritures en `$D800-$DBE7`.

## Modes invalides {#invalid-modes}

Les trois combinaisons d’ECM avec BMM ou MCM ne sont pas des modes utilisables : le VIC-II dessine la fenêtre d’affichage en **noir**. Il lit pourtant les données comme dans le mode valide correspondant, si bien que :

- les sprites restent visibles par-dessus la zone noire, avec leurs priorités ;
- le graphisme caché fournit toujours des pixels de premier plan pour les collisions sprite-fond.

Les programmes utilisent un mode invalide pour noircir une partie de l’écran pendant quelques lignes sans toucher à la mémoire, ou pour cacher une image pendant qu’elle se dessine, puis remettre ECM à 0 pour la révéler d’un coup.
