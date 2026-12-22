# Recettes {#recipes}

De courts programmes en syntaxe Kick Assembler, pour une machine PAL. Chacun s’assemble seul et se lance par `SYS 49152`.

## Jouer une note {#recipe-note}

Efface le SID, puis joue un La (440 Hz) en triangle sur la voix 1 et le relâche au bout d’une seconde environ.

```text
        * = $c000
        ldx #$18
        lda #$00
clear:  sta $d400,x       // les 25 registres en écriture seule à 0
        dex
        bpl clear

        lda #$0f
        sta $d418         // volume 15, pas de filtre
        lda #$45
        sta $d400         // fréquence $1D45 : La4 en PAL
        lda #$1d
        sta $d401
        lda #$09
        sta $d405         // attaque 0 (2 ms), déclin 9 (750 ms)
        lda #$a9
        sta $d406         // maintien 10 ($AA), relâchement 9 (750 ms)
        lda #$11
        sta $d404         // triangle, GATE à 1 : la note commence

        ldx #50           // attendre 50 images (environ 1 s en PAL)
wait:   lda $d012
        cmp #$ff
        bne wait          // attendre la ligne de balayage 255...
line:   lda $d012
        cmp #$ff
        beq line          // ...puis sa fin : une fois par image
        dex
        bne wait

        lda #$10
        sta $d404         // triangle, GATE à 0 : le relâchement commence
        rts
```

La voix continue de sonner pendant le relâchement, après `RTS`. Pour jouer une autre note, écrire sa fréquence, puis de nouveau `$10` et `$11` dans le registre de contrôle (ou garder `$11` pour un legato, sans nouvelle attaque).

## Un effet sonore {#recipe-effect}

Une explosion : du bruit sur la voix 1, une attaque rapide, un long déclin jusqu’à un maintien de 0, pour que le son s’éteigne de lui-même sans que le programme ait à effacer GATE. Effacer GATE avant l’explosion suivante la fait repartir avec une nouvelle attaque.

```text
        * = $c000
        lda #$0f
        sta $d418         // volume 15
        lda #$00
        sta $d400
        lda #$06
        sta $d401         // bruit grave : un grondement
        lda #$0a
        sta $d405         // attaque 0, déclin 10 (1,5 s)
        lda #$00
        sta $d406         // maintien 0, relâchement 0
        lda #$80
        sta $d404         // bruit, GATE à 0 (relance l’enveloppe)
        lda #$81
        sta $d404         // bruit, GATE à 1 : boum
        rts
```

Une fréquence plus haute (`$20` ou plus dans `$D401`) donne un souffle plutôt qu’un grondement ; un déclin plus court (2 ou 3), une percussion. Pour un laser ou un sifflement descendant, utiliser une impulsion ou une dent de scie au lieu du bruit et baisser un peu la fréquence à chaque image, depuis une interruption comme dans le [lecteur de musique](#recipe-player).

## Nombres aléatoires {#recipe-random}

Règle une fois la voix 3 en générateur de bruit, puis remplit l’écran de caractères aléatoires. La voix reste muette : son GATE n’est jamais mis à 1.

```text
        * = $c000
        lda #$ff
        sta $d40e         // voix 3 : fréquence $FFFF
        sta $d40f
        lda #$80
        sta $d412         // bruit, GATE à 0

        ldx #$00
fill:   lda $d41b         // octet aléatoire
        sta $0400,x
        nop               // 4 NOP : lectures espacées de 17 cycles
        nop
        nop
        nop
        lda $d41b
        sta $0500,x
        nop
        nop
        nop
        nop
        lda $d41b
        sta $0600,x
        nop
        nop
        nop
        nop
        lda $d41b
        sta $06e8,x
        nop
        nop
        inx
        bne fill
        rts
```

Le bruit change environ tous les 16 cycles, d’où les `NOP` : sans eux, deux lectures espacées de 9 cycles renverraient souvent le même octet. Pour un nombre dans un intervalle, masquer l’octet (`AND #$0F` pour 0 à 15) ou, pour un intervalle qui n’est pas une puissance de deux, recommencer tant que la valeur est trop grande.

## Un lecteur de musique sur l’interruption du KERNAL {#recipe-player}

Un lecteur minimal pour une voix. Il se branche sur l’interruption du KERNAL (appelée 60 fois par seconde, en PAL comme en NTSC, par le temporisateur A du CIA 1), lit une table de notes et de durées, et fait un [redémarrage forcé](#hard-restart) deux appels avant chaque note pour éviter le [bogue de l’ADSR](#adsr-bug). Le lancer par `SYS 49152` ; la musique joue pendant que le BASIC continue.

```text
        .const SID = $d400
        * = $c000

init:   sei
        lda #<irq
        sta $0314         // vecteur d’IRQ du KERNAL
        lda #>irq
        sta $0315
        ldx #$18
        lda #$00
clear:  sta SID,x
        dex
        bpl clear
        lda #$0f
        sta SID+24        // volume 15
        lda #$00
        sta pos
        lda #3            // première note dans 3 appels
        sta wait
        cli
        rts

irq:    jsr play
        jmp $ea31         // suite de l’interruption du KERNAL

play:   dec wait
        beq note
        lda wait
        cmp #2
        bne done
        lda #$00          // redémarrage forcé, 2 appels avant la note :
        sta SID+5         // vitesses les plus rapides
        sta SID+6
        lda #$40
        sta SID+4         // impulsion, GATE à 0
done:   rts

note:   ldx pos
        lda song,x        // numéro de note, $FF = fin du morceau
        cmp #$ff
        bne play1
        ldx #0            // retour au début
        lda song
play1:  tay
        lda freqlo,y
        sta SID+0
        lda freqhi,y
        sta SID+1
        lda #$00
        sta SID+2
        lda #$08
        sta SID+3         // largeur d’impulsion $800 : carré
        lda #$09
        sta SID+5         // attaque 0, déclin 9
        lda #$41
        sta SID+4         // impulsion, GATE à 1
        lda #$a9
        sta SID+6         // maintien 10, relâchement 9
        lda song+1,x      // durée en appels de 1/60 s (3 ou plus)
        sta wait
        inx
        inx
        stx pos
        rts

pos:    .byte 0
wait:   .byte 0

        // numéro de note, durée en 1/60 s
song:   .byte 0,12, 1,12, 2,12, 3,12, 4,24, 4,24
        .byte 5,12, 5,12, 5,12, 5,12, 4,48
        .byte $ff

        // Do4 Ré4 Mi4 Fa4 Sol4 La4 Si4 Do5, PAL
freqlo: .byte $67, $89, $ed, $3b, $13, $45, $da, $ce
freqhi: .byte $11, $13, $15, $17, $1a, $1d, $20, $22
```

Pour aller plus loin :

- plus de voix : le même code trois fois, avec les décalages 0, 7 et 14 et leurs propres `pos`, `wait` et morceau ;
- des effets : modifier la largeur d’impulsion, la fréquence (vibrato, glissés) ou la coupure du filtre à chaque appel ;
- une table de notes complète : la calculer avec la formule de [Valeurs des notes](#note-table) ;
- NTSC : l’interruption arrive aussi 60 fois par seconde, mais les valeurs des notes diffèrent ; un lecteur prévu pour les deux lit le type de machine dans [`PALNTS`](c64-memory#palnts) et choisit sa table ;
- tempo : la plupart des musiques du C64 sont jouées une fois par image depuis une interruption raster, 50 fois par seconde en PAL ; une musique écrite ainsi joue 20 % plus vite depuis l’interruption à 60 Hz du KERNAL.

Avant de rendre définitivement la main au BASIC, rétablir le vecteur (`$EA31` dans `$0314-$0315`) interruptions masquées, et remettre le volume à 0.
