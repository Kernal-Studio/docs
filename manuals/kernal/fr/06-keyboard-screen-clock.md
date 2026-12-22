# Clavier, écran et horloge {#keyboard-screen-clock}

Les routines du clavier, du curseur et de l’horloge des jiffies. [SCNKEY](#scnkey) et [UDTIM](#udtim) sont appelées 60 fois par seconde par l’IRQ du KERNAL : un programme n’en a besoin que s’il remplace cette IRQ.

## SCNKEY {#scnkey}

Adresse `$FF9F`. Lit le clavier.

| | |
|---|---|
| Entrées | aucune |
| Sorties | la touche enfoncée, s’il y en a une, est ajoutée au tampon clavier |
| Registres modifiés | A, X, Y |
| Préparation | [IOINIT](#ioinit) (ports du CIA 1) |
| Erreurs | aucune |

Lit la matrice du clavier par le CIA 1, gère SHIFT, CTRL et la touche Commodore, ainsi que la répétition des touches, puis met le code PETSCII d’une nouvelle touche dans le tampon clavier ([KEYD](c64-memory#keyd), nombre dans [NDX](c64-memory#ndx)). Un programme dont l’IRQ ne passe pas par le gestionnaire du KERNAL l’appelle pour que [GETIN](#getin) continue de fonctionner.

Le code matriciel de la touche tenue est laissé dans [SFDX](c64-memory#sfdx) (`$CB`, 64 quand aucune touche) et l’état de SHIFT, Commodore et CTRL dans [SHFLAG](c64-memory#shflag) (`$028D`, bits 0, 1 et 2). Le choix de la table de décodage passe par le vecteur [KEYLOG](c64-memory#keylog) (`$028F`), fixé par [CINT](#cint) : un programme peut le rediriger pour changer la disposition du clavier. SHIFT et Commodore enfoncées ensemble font passer d’un jeu de caractères à l’autre, sauf si [MODE](c64-memory#mode) (`$0291`) l’interdit.

```asm
myirq:  // ... travail propre ...
        jsr $ff9f       // SCNKEY
        jsr $ffea       // UDTIM
        jmp $ea81       // restaurer les registres, retour d’interruption
```

## STOP {#stop}

Adresse `$FFE1`, par le vecteur [ISTOP](c64-memory#istop) (`$0328`). Teste la touche STOP.

| | |
|---|---|
| Entrées | aucune |
| Sorties | indicateur Z (et retenue) à 1 si STOP est enfoncée |
| Registres modifiés | A, X |
| Préparation | [UDTIM](#udtim), appelée par l’IRQ |
| Erreurs | aucune |

Examine la valeur lue sur le clavier par [UDTIM](#udtim) ([STKEY](c64-memory#stkey), `$91`). Quand STOP est enfoncée, la routine fait aussi [CLRCHN](#clrchn) et vide le tampon clavier, puis revient avec l’indicateur Z à 1 ; sinon seul A est modifié. STOP n’est vue que si elle est la seule touche enfoncée dans sa colonne de la matrice du clavier : tenir en même temps Q, ESPACE, CTRL, la touche Commodore, 1, 2 ou ← la masque.

[LOAD](#load), [SAVE](#save) et les routines du lecteur de cassettes appellent STOP par la table de sauts, donc par [ISTOP](c64-memory#istop) : un programme qui dirige ce vecteur vers une routine revenant avec Z à 0 les rend impossibles à interrompre.

```asm
loop:   // ... travail ...
        jsr $ffe1       // STOP
        bne loop        // pas enfoncée : continuer
        rts
```

## SCREEN {#screen}

Adresse `$FFED`. Donne la taille de l’écran.

| | |
|---|---|
| Entrées | aucune |
| Sorties | X = colonnes (40), Y = lignes (25) |
| Registres modifiés | X, Y |
| Préparation | aucune |
| Erreurs | aucune |

Existe pour qu’un programme s’adapte à des machines dotées d’autres écrans ; sur le C64 la réponse est toujours 40 × 25.

```asm
        jsr $ffed       // SCREEN
        stx columns
```

## PLOT {#plot}

Adresse `$FFF0`. Lit ou fixe la position du curseur.

| | |
|---|---|
| Entrées | retenue : 1 = lire, 0 = fixer ; X = ligne, Y = colonne pour fixer |
| Sorties | X = ligne (0-24), Y = colonne |
| Registres modifiés | X, Y, et A pour fixer |
| Préparation | aucune |
| Erreurs | aucune |

Attention à l’ordre : X contient la **ligne** et Y la **colonne**, l’inverse des coordonnées x/y. La position est gardée dans [TBLX](c64-memory#tblx) (`$D6`) et [PNTR](c64-memory#pntr) (`$D3`) ; le prochain [CHROUT](#chrout) affiche à cet endroit.

La colonne se compte dans la **ligne logique**, qui peut s’étendre sur deux lignes d’écran de 40 caractères (jusqu’à 80 caractères). Quand la ligne donnée est la seconde moitié d’une ligne logique, PLOT y reporte la colonne en ajoutant 40 : relire la position donne alors une colonne de 40 à 79. Pour fixer la position, PLOT calcule aussi les pointeurs vers la ligne d’écran et la ligne de couleur, ce qui explique que A change.

```asm
        ldx #12         // ligne 12
        ldy #15         // colonne 15
        clc
        jsr $fff0       // PLOT : déplacer le curseur
        lda #'*'
        jsr $ffd2       // CHROUT
```

## SETTIM {#settim}

Adresse `$FFDB`. Règle l’horloge des jiffies.

| | |
|---|---|
| Entrées | A = octet de poids faible, X = octet du milieu, Y = octet de poids fort |
| Sorties | aucune |
| Registres modifiés | aucun |
| Préparation | aucune |
| Erreurs | aucune |

L’horloge des jiffies ([TIME](c64-memory#time), `$A0-$A2`, poids fort en premier en mémoire) compte les IRQ, 60 par seconde, et revient à 0 après 24 heures (5 184 000 tops). C’est la variable `TI` du BASIC. SETTIM coupe les interruptions pendant qu’elle écrit les trois octets, et se termine toujours par `CLI` : les interruptions sont autorisées au retour, même si elles étaient coupées avant l’appel.

```asm
        lda #0
        tax
        tay
        jsr $ffdb       // SETTIM : horloge à zéro
```

## RDTIM {#rdtim}

Adresse `$FFDE`. Lit l’horloge des jiffies.

| | |
|---|---|
| Entrées | aucune |
| Sorties | A = octet de poids faible, X = octet du milieu, Y = octet de poids fort |
| Registres modifiés | A, X, Y |
| Préparation | aucune |
| Erreurs | aucune |

Lit les trois octets de [TIME](c64-memory#time) interruptions coupées, pour qu’ils appartiennent au même top. La routine continue ensuite dans le code de [SETTIM](#settim), qui réécrit les mêmes valeurs et se termine par `CLI` : comme SETTIM, RDTIM autorise les interruptions au retour. Dans un gestionnaire d’interruption ou une section exécutée après `SEI`, lire plutôt `$A0-$A2` directement.

```asm
        jsr $ffde       // RDTIM
        sta start       // octet de poids faible : pas de 1/60 s
```

## UDTIM {#udtim}

Adresse `$FFEA`. Avance l’horloge des jiffies et lit la touche STOP.

| | |
|---|---|
| Entrées | aucune |
| Sorties | [TIME](c64-memory#time) et [STKEY](c64-memory#stkey) mis à jour |
| Registres modifiés | A, X |
| Préparation | aucune |
| Erreurs | aucune |

Ajoute 1 à l’horloge des jiffies, la remet à zéro après 24 heures, et range l’état de la rangée du clavier qui porte la touche STOP, pour [STOP](#stop). Le test de remise à zéro a un top de retard : l’horloge garde la valeur 5 184 000 (`$4F1A00`, 24:00:00) pendant un top avant de revenir à 0, si bien que `TI$` peut afficher `240000` pendant 1/60 s. L’IRQ du KERNAL l’appelle à chaque top ; un programme qui remplace cette IRQ l’appelle 60 fois par seconde pour que l’horloge et la touche STOP continuent de fonctionner.

```asm
        jsr $ffea       // UDTIM, depuis un gestionnaire d’IRQ propre
```
