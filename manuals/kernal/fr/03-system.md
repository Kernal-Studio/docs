# Routines système {#system-routines}

Initialisation de la machine, limites de la mémoire et vecteurs. Les quatre premières sont les étapes de la [séquence de démarrage](#reset-sequence) : un programme en a rarement besoin, sauf pour remettre la machine dans un état connu.

## CINT {#cint}

Adresse `$FF81`. Initialise le VIC-II et l’éditeur d’écran.

| | |
|---|---|
| Entrées | aucune |
| Sorties | aucune |
| Registres modifiés | A, X, Y |
| Préparation | [IOINIT](#ioinit) au démarrage |
| Erreurs | aucune |

Copie une table de valeurs par défaut de la ROM dans les registres du VIC-II `$D000-$D02E` (écran allumé, 25 lignes, 40 colonnes, texte en `$0400`, bordure bleu clair sur fond bleu, aucun sprite), fait du clavier l’entrée et de l’écran la sortie, et réinitialise les variables de l’éditeur d’écran : couleur du texte bleu clair ([COLOR](c64-memory#color)), compteurs de répétition des touches, tampon clavier limité à 10 touches ([XMAX](c64-memory#xmax)), décodage du clavier par [KEYLOG](c64-memory#keylog). Elle efface ensuite l’écran et place le curseur en haut à gauche. Les touches qui attendent déjà dans le tampon clavier y restent.

Cette version du KERNAL détermine aussi si la machine est PAL ou NTSC : elle attend la ligne raster 0 et regarde si l’interruption raster de la ligne 311 a eu lieu, une ligne que seul un VIC-II PAL trace. La réponse va dans [PALNTS](c64-memory#palnts) (`$02A6`, 1 pour PAL), puis CINT recharge le timer A du CIA 1 pour une interruption tous les 1/60 s sur les deux systèmes (`$4025` cycles en PAL, `$4295` en NTSC) et le relance avec son interruption autorisée.

```asm
        jsr $ff81       // CINT : écran propre, registres vidéo par défaut
```

## IOINIT {#ioinit}

Adresse `$FF84`. Initialise les CIA, le SID et le port du processeur.

| | |
|---|---|
| Entrées | aucune |
| Sorties | aucune |
| Registres modifiés | A, X |
| Préparation | aucune |
| Erreurs | aucune |

Coupe les interruptions des deux CIA, arrête leurs timers, fixe le sens de leurs ports (clavier, bus série, lignes RS-232, banque 0 du VIC-II), met à 0 le registre de volume du SID (les voix elles-mêmes ne sont pas réinitialisées), règle le port du processeur `$00/$01` pour la configuration mémoire par défaut (`$2F` et `$E7`), puis charge le timer A du CIA 1 d’après [PALNTS](c64-memory#palnts) et le lance, ce qui produit l’IRQ du KERNAL.

Au démarrage, IOINIT s’exécute avant que [CINT](#cint) ait mesuré le système vidéo ; CINT reprogramme le timer une fois PALNTS connu.

```asm
        sei
        jsr $ff84       // IOINIT
        cli
```

## RAMTAS {#ramtas}

Adresse `$FF87`. Efface la RAM système, mesure la mémoire et en fixe les limites.

| | |
|---|---|
| Entrées | aucune |
| Sorties | pointeurs de la mémoire fixés |
| Registres modifiés | A, X, Y |
| Préparation | aucune |
| Erreurs | aucune |

Remplit de zéros `$0002-$0101`, `$0200-$02FF` et `$0300-$03FF`, place le tampon cassette en `$033C`, puis teste la RAM page après page à partir de `$0400`. Le test écrit deux motifs dans chaque octet et remet l’ancienne valeur, il ne détruit donc pas la mémoire ; il s’arrête au premier octet qui ne répond pas, normalement `$A000` où commence la ROM du BASIC. RAMTAS y fixe alors le haut de la mémoire ([MEMEND](c64-memory#memend)), met le bas de la mémoire à `$0800` ([MEMSTR](c64-memory#memstr)) et la page d’écran de l’éditeur à `$04` ([HIBASE](c64-memory#hibase)).

Elle efface la page zéro et les vecteurs en RAM : seul un programme qui redémarre tout le système l’appelle. La routine de démarrage appelle [IOINIT](#ioinit), RAMTAS, [RESTOR](#restor) et [CINT](#cint), dans cet ordre.

```asm
        jsr $ff87       // RAMTAS
        jsr $ff8a       // RESTOR
```

## RESTOR {#restor}

Adresse `$FF8A`. Rétablit les valeurs par défaut des vecteurs en RAM.

| | |
|---|---|
| Entrées | aucune |
| Sorties | `$0314-$0333` rétablis |
| Registres modifiés | A, X, Y |
| Préparation | aucune |
| Erreurs | aucune |

Copie les 16 vecteurs par défaut de la ROM vers `$0314-$0333` (voir [Vecteurs en RAM](#vectors)). Elle supprime tous les détournements installés par un programme, y compris celui de l’IRQ : l’appeler interruptions coupées si un détournement de l’IRQ désigne du code sur le point de disparaître.

RESTOR est le mode écriture de [VECTOR](#vector) appliqué à la table de la ROM en `$FD30`. Comme VECTOR réécrit aussi chaque octet à sa source, RESTOR écrit les 32 octets dans la RAM cachée sous le KERNAL en `$FD30-$FD4F` : un programme qui y garde des données les perd.

```asm
        sei
        jsr $ff8a       // RESTOR : retour aux gestionnaires du KERNAL
        cli
```

## VECTOR {#vector}

Adresse `$FF8D`. Lit ou fixe tous les vecteurs en RAM d’un coup.

| | |
|---|---|
| Entrées | X/Y = adresse d’une table de 32 octets ; retenue : 1 = lire, 0 = fixer |
| Sorties | avec la retenue à 1, la table est remplie |
| Registres modifiés | A, Y |
| Préparation | aucune |
| Erreurs | aucune |

La table contient les 16 vecteurs de `$0314-$0333`, dans le même ordre. Avec la retenue à 1, VECTOR copie les vecteurs actuels dans la table ; avec la retenue à 0, il copie la table dans les vecteurs. Pour changer plusieurs vecteurs, l’usage est de les lire, de modifier la table puis de la réécrire, interruptions coupées puisque le vecteur d’IRQ en fait partie.

L’adresse de la table est gardée dans [MEMUSS](c64-memory#memuss) (`$C3-$C4`), qui est écrasé. La boucle range chaque octet à la fois dans la table et dans les vecteurs, quel que soit le sens ; la valeur est la même, rien ne change donc, mais la table doit être en RAM même quand elle est seulement lue.

```asm
        ldx #<table
        ldy #>table
        sec
        jsr $ff8d       // VECTOR : lire les 16 vecteurs
        lda #<myirq
        sta table+0     // première entrée : CINV
        lda #>myirq
        sta table+1
        sei
        ldx #<table
        ldy #>table
        clc
        jsr $ff8d       // VECTOR : les réécrire
        cli
        rts
table:  .fill 32, 0
```

## SETMSG {#setmsg}

Adresse `$FF90`. Choisit les messages affichés par le KERNAL.

| | |
|---|---|
| Entrées | A = indicateurs : bit 7 = messages de contrôle, bit 6 = messages d’erreur |
| Sorties | A = octet d’état ST |
| Registres modifiés | A |
| Préparation | aucune |
| Erreurs | aucune |

Range A dans [MSGFLG](c64-memory#msgflg) (`$9D`). Avec le bit 7 à 1, le KERNAL affiche les messages de contrôle de [LOAD](#load), de [SAVE](#save) et du lecteur de cassettes : `SEARCHING FOR` suivi du nom, `FOUND`, `LOADING`, `VERIFYING`, `SAVING`. Avec le bit 6 à 1, il affiche `I/O ERROR #` suivi du code quand une routine échoue. `PRESS PLAY ON TAPE` et `PRESS RECORD & PLAY ON TAPE` s’affichent toujours, quels que soient les indicateurs. Le BASIC met `$80` en mode direct et `$00` pendant l’exécution d’un programme.

La routine se termine dans le code de [READST](#readst) : elle revient avec l’octet d’état dans A, et non avec la valeur donnée.

```asm
        lda #$00
        jsr $ff90       // SETMSG : chargement silencieux
```

## MEMTOP {#memtop}

Adresse `$FF99`. Lit ou fixe le haut de la mémoire.

| | |
|---|---|
| Entrées | retenue : 1 = lire, 0 = fixer ; X/Y = nouvelle adresse pour fixer |
| Sorties | X/Y = haut de la mémoire en lecture |
| Registres modifiés | X, Y |
| Préparation | aucune |
| Erreurs | aucune |

Le haut de la mémoire est la première adresse au-dessus de la RAM disponible pour les programmes, gardée dans [MEMEND](c64-memory#memend) (`$0283-$0284`), `$A000` après [RAMTAS](#ramtas). Le BASIC la recopie dans son propre pointeur à la mise sous tension.

[OPEN](#open) sur le port RS-232 prend deux tampons de 256 octets juste en dessous, pour la réception ([RIBUF](c64-memory#ribuf)) et l’émission ([ROBUF](c64-memory#robuf)), et abaisse le haut de la mémoire de 512 octets ; [CLOSE](#close) les rend. Un tampon qui existe déjà n’est pas alloué une seconde fois.

```asm
        sec
        jsr $ff99       // MEMTOP : lire
        stx top
        sty top+1
```

## MEMBOT {#membot}

Adresse `$FF9C`. Lit ou fixe le bas de la mémoire.

| | |
|---|---|
| Entrées | retenue : 1 = lire, 0 = fixer ; X/Y = nouvelle adresse pour fixer |
| Sorties | X/Y = bas de la mémoire en lecture |
| Registres modifiés | X, Y |
| Préparation | aucune |
| Erreurs | aucune |

Le bas de la mémoire est la première adresse de la RAM disponible pour les programmes, gardée dans [MEMSTR](c64-memory#memstr) (`$0281-$0282`), `$0800` par défaut. Le BASIC la lit à la mise sous tension pour placer ses programmes.

```asm
        ldx #$00
        ldy #$10
        clc
        jsr $ff9c       // MEMBOT : la mémoire commence en $1000
```

## SETTMO {#settmo}

Adresse `$FFA2`. Fixe l’indicateur de délai des cartouches d’interface IEEE-488.

| | |
|---|---|
| Entrées | A = indicateur : bit 7 à 1 = délais désactivés |
| Sorties | aucune |
| Registres modifiés | aucun |
| Préparation | aucune |
| Erreurs | aucune |

Range A en `$0285`. Aucun autre code de la ROM du C64 ne lit cet octet : la routine est conservée pour les cartouches d’interface IEEE-488, qui peuvent le tester, et l’appeler ne change rien sur le bus série. Les délais du bus série sont fixés dans le code de [CIOUT](#ciout) et d’[ACPTR](#acptr).

```asm
        lda #$00
        jsr $ffa2       // SETTMO
```

## IOBASE {#iobase}

Adresse `$FFF3`. Donne l’adresse des circuits d’entrées-sorties.

| | |
|---|---|
| Entrées | aucune |
| Sorties | X/Y = `$DC00` |
| Registres modifiés | X, Y |
| Préparation | aucune |
| Erreurs | aucune |

Donne l’adresse de base des registres du CIA 1 ([CIA 1](c64-memory#region-dc00-dcff-io)). Un programme destiné à plusieurs machines Commodore peut trouver ainsi ses entrées-sorties ; sur le C64 la réponse est toujours `$DC00`.

```asm
        jsr $fff3       // IOBASE
        stx $fb         // $fb/$fc désigne $DC00
        sty $fc
```
