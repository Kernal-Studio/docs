# Recettes {#recipes}

Des routines courtes en syntaxe Kick Assembler (l’assembleur intégré KernalKompiler les accepte aussi). Elles supposent la carte mémoire habituelle, KERNAL et entrées-sorties visibles (`$01` = `$37`), sauf indication contraire.

## Lire le canal d’erreur du lecteur {#recipe-error-channel}

Ouvre le canal de commande du lecteur 8, envoie une commande et affiche la réponse du lecteur, par exemple `00, OK,00,00`. Sans rien entre `cmd` et `cmd_end`, la routine lit seulement l’état actuel.

```asm
read_status:
        lda #15          // fichier logique 15
        ldx #8           // périphérique 8
        ldy #15          // adresse secondaire 15 : canal de commande
        jsr $ffba        // SETLFS
        lda #cmd_end-cmd // longueur de la commande
        ldx #<cmd
        ldy #>cmd
        jsr $ffbd        // SETNAM : la commande est le nom de fichier
        jsr $ffc0        // OPEN : envoie la commande
        bcs close
        ldx #15
        jsr $ffc6        // CHKIN : lire depuis le fichier 15
        bcs close
next:   jsr $ffcf        // CHRIN : un caractère de la réponse
        jsr $ffd2        // CHROUT : l’afficher
        cmp #13          // fin de la ligne ?
        beq close
        lda $90          // STATUS
        beq next         // 0 : encore à lire
close:  jsr $ffcc        // CLRCHN : retour au clavier et à l’écran
        lda #15
        jsr $ffc3        // CLOSE
        rts

        .encoding "petscii_upper"
cmd:    .text "I0"       // initialiser ; laisser vide pour lire seulement l’état
cmd_end:
```

Les deux premiers caractères sont le code d’erreur : un premier caractère `"0"` signale un succès (`00`, `01`), tout autre une erreur (voir [codes d’erreur du DOS](#dos-errors)). Les routines du KERNAL sont décrites dans [OPEN](kernal#open), [CHKIN](kernal#chkin) et [CHRIN](kernal#chrin).

## Lire un joystick {#recipe-joystick}

Déplace deux coordonnées avec le joystick 2 et indique si le tir est enfoncé. La valeur lue est inversée pour que 1 signifie « actif ».

```asm
joystick:
        lda $dc00        // joystick 2 (joystick 1 : $dc01)
        eor #$ff         // 1 = actif
        and #%00011111
        sta joy
        lsr              // bit 0 : haut
        bcc no_up
        dec ypos
no_up:  lsr              // bit 1 : bas
        bcc no_down
        inc ypos
no_down:
        lsr              // bit 2 : gauche
        bcc no_left
        dec xpos
no_left:
        lsr              // bit 3 : droite
        bcc no_right
        inc xpos
no_right:
        lsr              // bit 4 : tir, maintenant dans la retenue
        rts              // retenue à 1 : tir enfoncé

joy:    .byte 0
xpos:   .byte 0
ypos:   .byte 0
```

L’appeler une fois par image. Les bits 0-4 de `$DC00` doivent avoir été écrits à 1, comme le KERNAL les laisse (voir [joysticks](#joysticks)).

## Lire un paddle {#recipe-paddle}

Lit les deux paddles du port de manettes 1 et leurs boutons. Les interruptions sont masquées pour que le balayage du clavier par le KERNAL ne change pas le port choisi.

```asm
paddles:
        sei
        lda #%01111111   // bits 7-6 = %01 : mesurer le port 1
        sta $dc00
        ldx #0           // attendre deux mesures de 512 cycles
wait:   nop
        dex
        bne wait         // 256 × 7 cycles
        lda $d419        // POTX : paddle X
        sta pad_x
        lda $d41a        // POTY : paddle Y
        sta pad_y
        lda $dc01        // boutons du port 1
        and #%00001100   // bit 2 : paddle X, bit 3 : paddle Y (0 = enfoncé)
        sta pad_fire
        cli
        rts

pad_x:    .byte 0
pad_y:    .byte 0
pad_fire: .byte 0
```

Pour le port 2, écrire `%10111111` et lire les boutons dans `$DC00`. La boucle dure environ 1 800 cycles, un peu plus de trois mesures.

## Tester une touche {#recipe-key}

Indique si ESPACE est enfoncée, sans passer par le tampon du KERNAL. ESPACE est dans la colonne 7 (PA7) et la ligne 4 (PB4) de la [matrice](#keyboard-matrix).

```asm
space_held:
        sei              // le balayage du KERNAL ne doit pas changer $dc00 entre-temps
        lda #%01111111   // choisir la colonne 7 seule
        sta $dc00
        lda $dc01        // lignes de cette colonne
        ldx #$7f
        stx $dc00        // ce que le KERNAL laisse entre deux balayages
        cli
        and #%00010000   // ligne 4
        rts              // Z à 1 : ESPACE enfoncée
```

Le joystick 1 tire les mêmes lignes : son bouton de tir se lit aussi comme ESPACE ici. Pour les distinguer, lire aussi `$DC01` avec `$FF` dans `$DC00` : une ligne déjà basse à ce moment-là vient du joystick.

## Une cartouche minimale {#recipe-cartridge}

Une cartouche de 8 Ko en `$8000` qui démarre seule, prépare la machine avec les routines qu’appelle une réinitialisation normale, affiche un message et fait clignoter le bord. Quand le KERNAL saute en `cold`, il a déjà masqué les interruptions, placé la pile et coupé le mode décimal.

```asm
        * = $8000
        .word cold       // $8000 : démarrage à froid, après une réinitialisation
        .word warm       // $8002 : démarrage à chaud, après RESTORE
        .byte $c3, $c2, $cd, $38, $30   // signature « CBM80 »

cold:   jsr $fda3        // IOINIT : CIA, SID, port du processeur
        jsr $fd50        // RAMTAS : efface les pages 0, 2 et 3, cherche la RAM
        jsr $fd15        // RESTOR : vecteurs du KERNAL
        jsr $ff5b        // CINT : VIC-II et éditeur d’écran
        cli
        ldx #0
print:  lda message,x
        beq loop
        jsr $ffd2        // CHROUT
        inx
        bne print
loop:   inc $d020        // couleur du bord
        jmp loop

warm:   pla              // RESTORE : le KERNAL a empilé A, X et Y
        tay
        pla
        tax
        pla
        rti              // ignorer la touche

        .encoding "petscii_upper"
message:
        .text "HELLO FROM THE CARTRIDGE"
        .byte 13, 0

        .fill $a000 - *, $ff   // remplir les 8 Ko
```

L’assembler en binaire brut de 8 192 octets, sans les deux octets d’adresse de chargement d’un PRG (option `-binfile` de KickAss). Pour en faire un [fichier CRT](#crt), placer devant ces 80 octets : l’en-tête d’une cartouche générique 8K (type 0, EXROM 0, GAME 1), puis un paquet CHIP pour une ROM de `$2000` octets en `$8000`.

```text
43 36 34 20 43 41 52 54 52 49 44 47 45 20 20 20   "C64 CARTRIDGE   "
00 00 00 40 01 00 00 00 00 01 00 00 00 00 00 00   longueur de l’en-tête, version, type 0, EXROM, GAME
44 45 4D 4F 00 00 00 00 00 00 00 00 00 00 00 00   nom "DEMO"
00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
43 48 49 50 00 00 20 10 00 00 00 00 80 00 20 00   "CHIP", longueur, ROM, banque 0, $8000, $2000
```

Charger un programme… dans Kernal Studio accepte le fichier `.crt` et redémarre le C64 avec la cartouche branchée.
