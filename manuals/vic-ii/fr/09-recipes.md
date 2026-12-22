# Recettes {#recipes}

De courts programmes pour les tâches les plus courantes, dans la syntaxe de KickAss et de KernalKompiler. Chacun commence en `$C000` et revient au BASIC : le lancer par `SYS 49152`.

## Une interruption raster avec le KERNAL {#recipe-raster-irq}

Le KERNAL reste visible et continue de lire le clavier. Deux interruptions se succèdent : l’une à la ligne `$80` passe la bordure en rouge, l’autre à la ligne `$F8` lui rend son bleu clair et appelle le travail normal du KERNAL.

```asm
* = $c000
        sei
        lda #$7f
        sta $dc0d           // CIA 1 : plus d’interruptions du timer
        lda $dc0d           // abandonner celle qui serait en attente
        lda #<top
        sta $0314           // le KERNAL saute par $0314
        lda #>top
        sta $0315
        lda #$80
        sta $d012           // ligne de comparaison $080...
        lda $d011
        and #$7f            // ...avec le bit 8 à 0
        sta $d011
        lda #$01
        sta $d01a           // autoriser l’interruption raster
        cli
        rts

top:    lda #$01
        sta $d019           // acquitter
        lda #2
        sta $d020           // bordure rouge à partir de la ligne $80
        lda #$f8
        sta $d012           // interruption suivante à la ligne $F8
        lda #<bottom
        sta $0314
        lda #>bottom
        sta $0315
        jmp $ea81           // restaurer Y, X, A et revenir

bottom: lda #$01
        sta $d019
        lda #14
        sta $d020           // de nouveau bleu clair
        lda #$80
        sta $d012
        lda #<top
        sta $0314
        lda #>top
        sta $0315
        jmp $ea31           // travail du KERNAL : clavier, curseur, horloge
```

Points à noter :

- Avec le KERNAL visible, le processeur entre par le gestionnaire du KERNAL, qui sauvegarde A, X et Y puis saute par `$0314`. `$EA81` les restaure et revient ; `$EA31` effectue d’abord le travail périodique du KERNAL.
- L’interruption du timer du CIA 1 étant désactivée, le travail du KERNAL s’exécute une fois par image, depuis `bottom`, au lieu de 60 fois par seconde : le clavier fonctionne toujours, mais l’horloge `TI` avance au rythme des images (plus lentement en PAL).
- Le changement de couleur tremble de quelques pixels d’une image à l’autre : voir [Chronologie raster et gigue](#raster-jitter).
- Sans le KERNAL (`$01` = `$35`), le gestionnaire est appelé directement par `$FFFE-$FFFF`, doit sauvegarder et restaurer lui-même les registres et se termine par `RTI`.

## Déplacer l’écran {#recipe-move-screen}

Pour placer l’écran texte en `$0C00`, toujours dans la banque 0 avec les caractères de la ROM, mettre à 3 les bits d’écran de `$D018` (`$0C00` / `$0400`) en gardant les bits de caractères, puis prévenir le KERNAL :

```asm
* = $c000
        lda $d018
        and #%00001111      // garder le jeu de caractères
        ora #%00110000      // écran en $0C00
        sta $d018
        lda #$0c
        sta $0288           // HIBASE : le KERNAL affiche en $0C00
        jsr $e544           // effacer le nouvel écran
        rts
```

Pour utiliser plutôt la banque 2 (écran en `$8400`, caractères de la ROM vus en `$9000`), choisir la banque dans `$DD00`, puis faire désigner par `$D018` le décalage `$0400` pour l’écran et `$1000` pour les caractères :

```asm
* = $c000
        lda $dd00
        and #%11111100
        ora #%00000001      // banque 2 : $8000-$BFFF
        sta $dd00
        lda #$14            // écran au décalage $0400, caractères au décalage $1000
        sta $d018
        lda #$84
        sta $0288           // HIBASE
        jsr $e544
        rts
```

La RAM couleur reste en `$D800`. `$0C00` se trouve dans la zone du programme BASIC : un programme BASIC de plus de 1 Ko écraserait l’écran, ou l’écran le programme. Dans la banque 2, les programmes BASIC ne doivent pas dépasser `$8000` (abaisser d’abord le haut de la mémoire du BASIC, voir [Mémoire du BASIC](c64-memory#basic-memory)). Les pointeurs de sprites suivent l’écran, en `$0FF8` ou `$87F8`.

## Afficher un sprite {#recipe-sprite}

Un carré jaune plein au milieu de l’écran, avec sa forme dans le tampon cassette en `$0340` (pointeur 13 = `$0340` / 64) :

```asm
* = $c000
        ldx #62
        lda #$ff
fill:   sta $0340,x         // 63 octets, tous les pixels allumés
        dex
        bpl fill
        lda #13
        sta $07f8           // pointeur du sprite 0 (écran en $0400)
        lda #172
        sta $d000           // X = 172
        lda #139
        sta $d001           // Y = 139
        lda $d010
        and #%11111110      // X inférieur à 256
        sta $d010
        lda #7
        sta $d027           // jaune
        lda $d015
        ora #%00000001
        sta $d015           // sprite 0 actif
        rts
```

Pour aller plus loin : changer `$D000` et `$D001` à chaque image (depuis une interruption raster) pour le déplacer, mettre à 1 son bit dans `$D017` et `$D01D` pour doubler sa taille, ou dans `$D01C` pour une forme multicolore. Voir [Sprites](#sprites).
