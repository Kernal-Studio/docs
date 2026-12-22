# Recettes {#recipes}

Des exemples complets, à assembler en `$C000` et à lancer par `SYS 49152`. Ils nomment les routines avec `.label` et écrivent leurs textes en PETSCII.

## Afficher une chaîne {#recipe-print}

```asm
* = $c000
        .label CHROUT = $ffd2

        ldx #0
print:  lda message,x
        beq done        // 0 termine le texte
        jsr CHROUT      // X est préservé
        inx
        bne print
done:   rts

        .encoding "petscii_upper"
message:
        .text "HELLO FROM THE KERNAL"
        .byte $0d, 0
```

[CHROUT](#chrout) préserve X, qui peut donc servir d’index. Pour des textes de plus de 255 octets, utiliser un pointeur en page zéro et `lda ($fb),y`.

## Lire une touche {#recipe-key}

```asm
* = $c000
        .label GETIN  = $ffe4
        .label CHROUT = $ffd2

wait:   jsr GETIN
        beq wait        // 0 : pas encore de touche
        cmp #'Q'
        beq quit
        jsr CHROUT      // afficher la touche
        jmp wait
quit:   rts
```

[GETIN](#getin) revient tout de suite ; la boucle attend qu’une touche arrive. Le tampon clavier est rempli par l’IRQ : le programme ne doit pas tourner interruptions coupées. Les lettres arrivent en PETSCII, en majuscules avec le jeu de caractères par défaut. Pour lire une ligne entière tapée par l’utilisateur, avec correction, appeler [CHRIN](#chrin) jusqu’à ce qu’elle renvoie `$0D`.

## Charger un fichier depuis le lecteur 8 {#recipe-load}

```asm
* = $c000
        .label SETLFS = $ffba
        .label SETNAM = $ffbd
        .label LOAD   = $ffd5

        lda #1          // fichier logique (inutilisé par LOAD)
        ldx #8          // lecteur 8
        ldy #0          // 0 : charger à l’adresse donnée dans X/Y
        jsr SETLFS
        lda #name_end - name
        ldx #<name
        ldy #>name
        jsr SETNAM
        lda #0          // 0 : charger
        ldx #<$2000
        ldy #>$2000
        jsr LOAD
        bcs error       // A = code d’erreur
        stx $fb         // X/Y : fin des données chargées
        sty $fc
        rts
error:  sta $d020       // montrer le code dans la bordure
        rts

        .encoding "petscii_upper"
name:   .text "PICTURE"
name_end:
```

Avec `ldy #1` (ou toute valeur autre que 0) à la place de `ldy #0`, [LOAD](#load) utilise l’adresse écrite dans le fichier et ignore X/Y.

## Sauvegarder un fichier sur le lecteur 8 {#recipe-save}

```asm
* = $c000
        .label SETLFS = $ffba
        .label SETNAM = $ffbd
        .label SAVE   = $ffd8

        lda #<$2000     // adresse de début, en page zéro
        sta $fb
        lda #>$2000
        sta $fc
        lda #1
        ldx #8
        ldy #0          // ignorée par un lecteur
        jsr SETLFS
        lda #name_end - name
        ldx #<name
        ldy #>name
        jsr SETNAM
        lda #$fb        // emplacement de l’adresse de début
        ldx #<$3f40     // fin + 1 : sauvegarde $2000-$3f3f
        ldy #>$3f40
        jsr SAVE
        bcs error
        rts
error:  sta $d020
        rts

        .encoding "petscii_upper"
name:   .text "@0:PICTURE"     // @0: remplace un fichier existant
name_end:
```

[SAVE](#save) revient sans erreur même quand le lecteur refuse le fichier (disquette pleine, protégée en écriture) : lire ensuite le canal d’erreur pour en être sûr.

## Lire le canal d’erreur du lecteur {#recipe-error-channel}

Le canal 15 d’un lecteur renvoie une ligne comme `00, OK,00,00` ou `62,FILE NOT FOUND,00,00`. Ce programme l’affiche.

```asm
* = $c000
        .label SETLFS = $ffba
        .label SETNAM = $ffbd
        .label OPEN   = $ffc0
        .label CLOSE  = $ffc3
        .label CHKIN  = $ffc6
        .label CLRCHN = $ffcc
        .label CHRIN  = $ffcf
        .label CHROUT = $ffd2
        .label READST = $ffb7

        lda #15         // fichier logique 15
        ldx #8          // lecteur 8
        ldy #15         // canal de commande et d’erreur
        jsr SETLFS
        lda #0          // pas de nom
        jsr SETNAM
        jsr OPEN
        bcs close
        ldx #15
        jsr CHKIN       // erreur 5 ici en l’absence de lecteur
        bcs close
read:   jsr CHRIN
        jsr CHROUT      // la sortie reste l’écran
        jsr READST
        beq read        // jusqu’à la fin (bit 6) ou une erreur
close:  jsr CLRCHN
        lda #15
        jsr CLOSE
        rts
```

Pour envoyer une commande au lecteur, la donner comme nom du fichier ouvert sur le canal 15 : `"S0:OLDFILE"` efface un fichier, `"I0"` initialise la disquette. Lire le canal après la commande en donne le résultat.

## Détourner l’IRQ {#recipe-irq}

```asm
* = $c000
install:
        sei
        lda #<irq
        sta $0314       // CINV
        lda #>irq
        sta $0315
        cli
        rts

irq:    inc $d020       // travail fait 60 fois par seconde
        jmp $ea31       // puis le KERNAL : horloge, clavier, curseur
```

Le KERNAL a déjà sauvegardé A, X et Y avant de sauter par [CINV](c64-memory#cinv), et `$EA31` les restaure à la fin (voir [Entrée des interruptions](#interrupt-entry)). Comme le gestionnaire continue vers `$EA31`, le clavier, l’horloge et la touche STOP continuent de fonctionner. Pour retirer le détournement, réécrire `$EA31` dans `$0314-$0315` interruptions coupées, ou appeler [RESTOR](#restor).
