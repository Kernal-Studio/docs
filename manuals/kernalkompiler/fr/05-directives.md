# Directives {#directives}

Une directive est un ordre donné à l'assembleur, pas au processeur. Elle commence par un point, sauf `* =` et les lignes qui commencent par `#`.

| Directive | Effet |
|---|---|
| [`* =`](#origin) | choisit où va le code |
| [`.const`](#const) | nomme une valeur |
| [`.label`](#label) | nomme une adresse |
| [`.byte`](#byte) | écrit des octets |
| [`.word`](#word) | écrit des valeurs de 16 bits |
| [`.text`](#text) | écrit des caractères |
| [`.encoding`](#encoding) | choisit le code des caractères |
| [`.fill`](#fill) | répète un octet |
| [`.align`](#align) | avance jusqu'à une adresse ronde |
| [`#import`](#import-source) | insère une source |
| [`#if`, `#elif`, `#else`, `#endif`](#preprocessor) | garde ou écarte des lignes |
| [`#define`, `#undef`](#define) | définit un symbole pour `#if` |
| [`.import binary`](#import-binary) | insère un fichier tel quel |

## * = {#origin}

`* = adresse` place la suite à cette adresse. Un nom entre guillemets peut suivre, pour décrire le bloc ; il n'a aucun effet sur le programme.

```asm
* = $0810 "Code"
        rts
* = $2000 "Data"
        .byte 1, 2, 3
```

Les blocs s'écrivent dans n'importe quel ordre, mais ne doivent pas se chevaucher. L'espace entre deux blocs est rempli de zéros dans le PRG : un bloc en $0810 et un autre en $c000 donnent un fichier de 46 Ko.

Sans `* =`, le code commence en $2000. L'adresse ne peut utiliser que des noms définis plus haut ; `* = * + 16` saute 16 octets.

## .const {#const}

```asm
        .const WIDTH = 40
        .const LAST = WIDTH - 1
        ldx #LAST
```

Nomme une valeur. Une constante ne s'utilise qu'**après** sa définition, mais sa valeur peut dépendre de labels situés plus bas, comme dans `.const SIZE = end - start`.

## .label {#label}

```asm
        .label border = $d020
        .label screen = $0400
        lda #2
        sta border
        sta screen + 40
```

Nomme une adresse extérieure au programme : un registre, une position à l'écran, un octet de page zéro. Contrairement à une constante, il s'utilise aussi avant sa définition. Sa valeur est un entier de 0 à 65535.

## .byte {#byte}

```asm
        .byte 1, $ff, %1010, 'a', -1
```

Écrit un octet par valeur, séparées par des virgules. Pour un texte, utiliser [`.text`](#text).

## .word {#word}

```asm
table:  .word routine, $1234
routine:
        rts
```

Écrit chaque valeur sur deux octets, octet bas en premier, comme le 6510 lit les adresses : `$1234` donne `$34 $12`.

## .text {#text}

```asm
        .text "hello world"
        .byte 0             // marque de fin, pour le programme qui lit
```

Écrit les caractères entre guillemets, avec l'[encodage](#encoding) en cours. Aucune marque de fin n'est ajoutée. Le texte ne peut pas contenir de guillemet : l'écrire avec `.byte '"'`. Les lettres accentuées n'existent pas sur le C64.

## .encoding {#encoding}

```asm
        .encoding "petscii_upper"
        .text "HELLO"
```

Choisit comment les caractères deviennent des octets, pour toute la suite, y compris les fichiers importés ensuite.

| Encodage | Usage |
|---|---|
| `"screencode_mixed"` | écrit directement dans la mémoire écran ($0400), jeu minuscules et majuscules ; par défaut |
| `"screencode_upper"` | écrit directement dans la mémoire écran, jeu majuscules et graphismes |
| `"petscii_mixed"` | affiché par le Kernal ($ffd2), jeu minuscules et majuscules |
| `"petscii_upper"` | affiché par le Kernal, jeu majuscules et graphismes |
| `"ascii"` | codes ASCII, pour les échanges avec d'autres machines |

Le C64 démarre avec le jeu majuscules et graphismes : utiliser un encodage `_upper` et écrire en capitales, sauf si le programme change de jeu.

Un texte qui s'affiche en symboles étranges a presque toujours le mauvais encodage : codes écran envoyés au Kernal, ou PETSCII écrit dans la mémoire écran.

## .fill {#fill}

```asm
        .fill 64, 0         // 64 zéros
        .fill 8, %10101010
```

Écrit plusieurs fois le même octet. Le nombre ne peut utiliser que des noms définis plus haut. Tous les octets sont identiques : pour une table calculée, énumérer ses valeurs dans `.byte`, ou utiliser KickAss.

## .align {#align}

```asm
        nop
        .align $100
table:  .byte 1, 2, 3   // commence une page
```

Ajoute des zéros jusqu'au prochain multiple de la valeur. Utile pour les sprites (64), les jeux de caractères (2048) ou une table qui ne doit pas franchir de page (256).

## #import {#import-source}

```asm imports
#import "lib/screen.asm"
```

Insère ici une autre source, comme si elle était tapée à la place de la ligne. Le chemin est relatif au fichier qui contient le `#import`.

- `#import` est seul sur sa ligne ; un commentaire peut suivre.
- Le code va à l'adresse courante : les imports se placent souvent à la fin du fichier principal, pour ne pas être exécutés par accident.
- Importer deux fois le même fichier l'insère deux fois, et ses labels sont alors définis deux fois, ce qui est une erreur.

## #if, #elif, #else, #endif {#preprocessor}

```asm
#if NTSC
        .const LINES = 263
#else
        .const LINES = 312
#endif
```

Garde ou écarte des lignes avant qu'elles soient assemblées. La condition est faite de symboles, qui sont définis ou non : ils n'ont pas de valeur, et ce ne sont ni des labels ni des constantes.

| Condition | Vraie quand |
|---|---|
| `NOM` | le symbole est défini |
| `!a` | `a` est fausse |
| `a && b` | les deux sont vraies |
| `a \|\| b` | au moins une est vraie |
| `( )` | regroupe : `&&` passe avant `\|\|` |

`#elif` est un `#else` suivi d'un `#if` : la première branche vraie est gardée, les autres sont écartées ; `#else` garde ses lignes quand aucune condition avant lui n'était vraie. Les conditions peuvent s'imbriquer.

```asm
#if PAL && !DEBUG
        lda #0
#elif NTSC || (PAL && DEBUG)
        lda #1
#endif
```

- Une directive commence la ligne, espaces mis à part, et `#` est collé à son nom ; un commentaire peut suivre.
- Les noms distinguent les majuscules : `ntsc` n'est pas `NTSC`.
- Les lignes écartées ne sont pas assemblées, mais elles doivent rester lisibles : un texte ou un commentaire doit être fermé, et une ligne qui commence par `#` doit être une directive connue.
- Un `#if` se termine par son `#endif` dans le même fichier.

### PAL et NTSC {#pal-ntsc}

L'IDE définit `PAL` ou `NTSC` à chaque build, selon le standard du projet (Projet ▸ Paramètres du projet ▸ Machine, ou le standard par défaut dans Fichier ▸ Paramètres ▸ Émulateur ▸ Machine). Le bouton de la barre d'outils ne change que le C64 émulé : un programme construit pour PAL et lancé en NTSC montre comment il se comporte sur une machine américaine. Voir la recette [Un programme pour PAL et NTSC](#recipe-pal-ntsc).

KickAss reçoit le même symbole (`-define PAL` ou `-define NTSC`) : une source donne le même programme avec les deux assembleurs.

### La machine {#machine-symbols}

L'IDE définit aussi la machine du projet : `C64`, `C128`, `C16` ou `PLUS4`. Pour le C16 et le Plus/4, il ajoute `TED`, puisque la plupart des programmes tournent sur les deux :

```asm
#if TED
        lda #$71
        sta $ff19               // bordure du TED
#else
        lda #1
        sta $d020               // bordure du VIC-II
#endif
```

KickAss reçoit les mêmes symboles.

## #define, #undef {#define}

```asm
#define DEBUG
#undef DEBUG
```

`#define` définit un symbole à partir de cette ligne, `#undef` le retire. Un symbole défini dans un fichier importé reste défini après le `#import`. Ils ne servent qu'aux conditions : `DEBUG` ne peut pas s'utiliser dans une instruction.

## .import binary {#import-binary}

```asm imports
music:  .import binary "music.dat"
```

Insère les octets d'un fichier tels quels : graphismes, musique, tables préparées ailleurs. Le chemin est relatif à la source. Un fichier PRG commence par deux octets d'adresse de chargement, qui sont insérés aussi.
