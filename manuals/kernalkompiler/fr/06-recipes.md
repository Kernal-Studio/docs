# Recettes {#recipes}

Ces programmes sont complets : chacun est une source entière, prête à assembler. Ils commencent par la même ligne BASIC, expliquée dans [Un premier programme](#first-program).

## Écrire un texte à l'écran {#recipe-text}

```asm run
* = $0801
        .word next, 10
        .byte $9e
        .text "2064"
        .byte 0
next:   .word 0

* = $0810
        .const ROW = 12
        .const COLUMN = 15
        .label place = $0400 + ROW * 40 + COLUMN

start:  ldx #0
print:  lda message,x
        beq done
        sta place,x
        inx
        bne print
done:   jmp done

        .encoding "screencode_upper"
message:
        .text "FINISH HIM"
        .byte 0
```

La mémoire écran commence en $0400 et compte 40 caractères par ligne. Le texte finit par un zéro, que `beq` détecte. Comme X tient sur un octet, le texte est limité à 255 caractères.

## Afficher avec le Kernal {#recipe-chrout}

```asm run
* = $0801
        .word next, 10
        .byte $9e
        .text "2064"
        .byte 0
next:   .word 0

* = $0810
        .label CHROUT = $ffd2
        .const CLEAR = 147

start:  lda #CLEAR
        jsr CHROUT
        ldx #0
print:  lda message,x
        beq done
        jsr CHROUT
        inx
        bne print
done:   rts

        .encoding "petscii_upper"
message:
        .text "HELLO WORLD"
        .byte 13, 0
```

CHROUT affiche à la position du curseur le caractère contenu dans A, et obéit aussi aux codes de contrôle : 147 efface l'écran, 13 passe à la ligne. Le texte est cette fois en PETSCII, et `rts` revient au BASIC.

## Un programme pour PAL et NTSC {#recipe-pal-ntsc}

```asm run
* = $0801
        .word next, 10
        .byte $9e
        .text "2064"
        .byte 0
next:   .word 0

* = $0810
        .label CHROUT = $ffd2

start:  ldx #0
print:  lda message,x
        beq done
        jsr CHROUT
        inx
        bne print
done:   rts

        .encoding "petscii_upper"
message:
#if NTSC
        .text "BUILT FOR NTSC: 60 FRAMES A SECOND"
#elif PAL
        .text "BUILT FOR PAL: 50 FRAMES A SECOND"
#else
        .text "BUILT WITHOUT A STANDARD"
#endif
        .byte 13, 0
```

L'IDE définit `PAL` ou `NTSC` selon le standard du projet ([PAL et NTSC](#pal-ntsc)). Un programme qui compte les images, attend une ligne raster ou joue une musique à vitesse fixe a besoin de ses valeurs pour chaque standard : un écran NTSC a 263 lignes et 60 images par seconde, un écran PAL 312 lignes et 50 images. Assemblé hors de l'IDE, aucun des deux symboles n'est défini, d'où le `#else`.

## Remplir l'écran {#recipe-fill}

```asm run
* = $0801
        .word next, 10
        .byte $9e
        .text "2064"
        .byte 0
next:   .word 0

* = $0810
        .label screen = $0400
        .label colors = $d800

start:  ldx #0
fill:   lda #160            // bloc plein
        sta screen,x
        sta screen + $100,x
        sta screen + $200,x
        sta screen + $2e8,x
        lda #2              // rouge
        sta colors,x
        sta colors + $100,x
        sta colors + $200,x
        sta colors + $2e8,x
        inx
        bne fill
        jmp *
```

L'écran contient 1000 caractères, mais X ne compte que jusqu'à 255 : quatre blocs de 256 sont écrits en même temps. Le dernier commence à $2e8 (744) pour finir exactement au 1000e caractère, sans toucher aux pointeurs de sprites qui suivent.

## Copier une grande zone {#recipe-copy}

```asm run
* = $0801
        .word next, 10
        .byte $9e
        .text "2064"
        .byte 0
next:   .word 0

* = $0810
        .label from = $fb   // deux octets en page zéro
        .label to = $fd
        .const PAGES = 4

start:  lda #<$a000
        sta from
        lda #>$a000
        sta from + 1
        lda #<$0400
        sta to
        lda #>$0400
        sta to + 1

        ldx #PAGES
        ldy #0
copy:   lda (from),y
        sta (to),y
        iny
        bne copy
        inc from + 1        // page suivante
        inc to + 1
        dex
        bne copy
        jmp *
```

Les adresses sont en page zéro, où `(adresse),y` peut les utiliser. Y parcourt une page de 256 octets, puis l'octet haut des deux adresses avance. Ici, le début de la ROM BASIC est copié à l'écran, ce qui rend le résultat visible.

## Une barre raster {#recipe-raster}

```asm run
* = $0801
        .word next, 10
        .byte $9e
        .text "2064"
        .byte 0
next:   .word 0

* = $0810
        .label border = $d020
        .label background = $d021
        .const TOP = 100
        .const BOTTOM = 130

start:  sei
        lda #$7f
        sta $dc0d           // plus d'interruptions du timer
        lda $dc0d
        lda $d011
        and #$7f            // ligne raster inférieure à 256
        sta $d011
        lda #TOP
        sta $d012
        lda #<top
        sta $0314
        lda #>top
        sta $0315
        lda #1
        sta $d01a           // interruptions raster
        cli
        jmp *

top:    lda #2              // rouge
        sta border
        sta background
        lda #BOTTOM
        sta $d012
        lda #<bottom
        sta $0314
        lda #>bottom
        sta $0315
        asl $d019           // interruption traitée
        jmp $ea81

bottom: lda #0
        sta border
        sta background
        lda #TOP
        sta $d012
        lda #<top
        sta $0314
        lda #>top
        sta $0315
        asl $d019
        jmp $ea31           // routine du Kernal : clavier, curseur
```

La puce vidéo interrompt le processeur à la ligne 100, puis à la ligne 130. Chaque routine change les couleurs et prépare l'autre. Les bords de la barre tremblent un peu : des bords parfaitement fixes demandent de compter les cycles.

## Afficher un sprite {#recipe-sprites}

Un sprite occupe 63 octets (21 lignes de 3 octets), alignés sur 64. Celui-ci est un bloc plein :

```asm run
* = $0801
        .word next, 10
        .byte $9e
        .text "2064"
        .byte 0
next:   .word 0

* = $0810
start:  lda #player / 64    // quel bloc de 64 octets
        sta $07f8
        lda #160
        sta $d000           // X
        sta $d001           // Y
        lda #1
        sta $d027           // blanc
        sta $d015           // sprite 0 affiché
        jmp *

* = $2000
player: .fill 63, $ff
```

`player / 64` est valable au-dessous de $4000, dans la mémoire que la puce vidéo voit au démarrage.
