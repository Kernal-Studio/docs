# Recettes {#recipes}

Des routines courtes pour les tâches courantes, en syntaxe Kick Assembler. Elles utilisent le CIA 1 sauf indication contraire.

## Lire le clavier directement {#recipe-keyboard}

Avec le KERNAL masqué (`$01` = `$35`), rien ne lit le clavier : le programme lit lui-même la matrice. Cette routine range un octet par colonne dans `matrix`, avec un bit à 0 pour chaque touche maintenue (voir la [table des touches](#keyboard-matrix)).

```asm
scan_keys:
        lda #$ff
        sta $dc02        // port A : sorties (colonnes)
        lda #$00
        sta $dc03        // port B : entrées (lignes)
        ldx #0
        lda #%11111110   // colonne 0 d’abord
next:   sta $dc00
        ldy $dc01        // lignes de cette colonne
        sty matrix,x
        sec
        rol              // choisit la colonne suivante
        inx
        cpx #8
        bne next
        lda #$ff
        sta $dc00        // aucune colonne choisie
        rts

matrix: .fill 8, 0
```

Une touche se teste ensuite avec sa colonne et sa ligne : SPACE est en colonne 7, ligne 4, donc `lda matrix+7` puis `and #%00010000` donnent 0 quand elle est maintenue. Appeler la routine une fois par image, depuis la boucle principale ou depuis un gestionnaire d’interruption, mais jamais depuis deux endroits à la fois.

Le joystick 1 apparaît dans les lignes comme des touches (voir [joysticks et clavier](#joystick-conflicts)). Pour le filtrer, lire `$DC01` avec `$FF` dans `$DC00` avant la lecture, et ignorer les lignes déjà à 0.

## Lire un joystick {#recipe-joystick}

Les contacts se lisent à 0 quand ils sont fermés ; les inverser donne 1 pour chaque direction active, plus simple à tester :

```asm
read_joy2:
        lda $dc00        // joystick 2 (joystick 1 : $dc01)
        and #%00011111
        eor #%00011111   // 1 = actif
        sta joy
        rts

joy:    .byte 0
```

Ensuite, `lsr` fait passer les bits dans la retenue l’un après l’autre : haut, bas, gauche, droite, tir. Les bits 0-4 de `$DC00` doivent avoir été écrits à 1 (voir [joysticks](#joysticks)) ; un programme qui lit lui-même le clavier écrit `$FF` dans `$DC00` à la fin de sa lecture.

## Une interruption de temporisateur à 50 Hz {#recipe-timer-irq}

Ce code remplace l’interruption du KERNAL par un gestionnaire appelé 50 fois par seconde par le temporisateur A du CIA 1, avec le KERNAL masqué :

```asm
        sei
        lda #$35         // RAM, E/S, RAM
        sta $01
        lda #<irq
        sta $fffe
        lda #>irq
        sta $ffff
        lda #$7f
        sta $dc0d        // interdit toutes les interruptions du CIA 1
        sta $dd0d        // et celles du CIA 2
        lda #<19704      // PAL : 985248 / 50 = 19705 cycles
        sta $dc04
        lda #>19704
        sta $dc05
        lda $dc0e
        and #%10000000   // conserve le bit de fréquence de l’horloge
        ora #%00010001   // chargement, marche, continu
        sta $dc0e
        lda #$81
        sta $dc0d        // autorise le temporisateur A
        lda $dc0d        // efface les anciens indicateurs
        lda $dd0d
        cli
        // ... suite du programme

irq:    pha
        txa
        pha
        tya
        pha
        // travail fait 50 fois par seconde
        lda $dc0d        // acquittement
        pla
        tay
        pla
        tax
        pla
        rti
```

Sur une machine NTSC, utiliser une valeur de rechargement de 20454. La cadence est proche de celle de l’écran sans lui être égale : une image PAL dure 312 × 63 = 19 656 cycles. Pour un gestionnaire calé sur l’écran, utiliser une interruption de trame du VIC-II, ou une valeur de 19655 lancée à une ligne de trame connue.

Pour garder le KERNAL, il suffit de changer son temporisateur : écrire la valeur de rechargement dans `$DC04-$DC05` et faire pointer `$0314-$0315` sur une routine qui se termine par `JMP $EA31`. Tout ce que pilote l’interruption suit alors la nouvelle cadence, horloge `TI` et répétition des touches comprises.

## Arrêter l’interruption du KERNAL {#recipe-stop-kernal-irq}

```asm
        sei
        lda #$7f
        sta $dc0d        // interdit toutes les interruptions du CIA 1
        lda $dc0d        // efface une interruption en attente
        cli
```

Le temporisateur A continue de tourner, mais ne déclenche plus d’interruption. Le clavier n’est plus lu (`GETIN` ne renvoie rien), l’horloge `TI` et le curseur s’arrêtent. Pour la relancer, écrire `$81` dans `$DC0D`. Le KERNAL la réautorise lui-même dans quelques routines, comme les routines cassette et le démarrage à chaud de RUN/STOP + RESTORE.

## Mesurer le temps avec l’horloge {#recipe-tod}

Pour des durées d’un dixième de seconde à presque une heure, l’horloge temps réel n’a besoin d’aucune interruption :

```asm
start:  lda $dc0e
        ora #%10000000   // secteur à 50 Hz ; and #%01111111 pour 60 Hz
        sta $dc0e
        lda $dc0f
        and #%01111111   // les écritures règlent l’heure
        sta $dc0f
        lda #$01         // 1 AM : écrire les heures arrête l’horloge
        sta $dc0b
        lda #$00
        sta $dc0a
        sta $dc09
        sta $dc08        // écrire les dixièmes la remet en marche
        rts

stop:   lda $dc0b        // lire les heures fige l’heure
        lda $dc0a
        sta minutes
        lda $dc09
        sta seconds
        lda $dc08        // lire les dixièmes libère l’heure
        sta tenths
        rts
```

Les valeurs sont en BCD : `minutes` = `$02`, `seconds` = `$35`, `tenths` = `$07` signifient 2 minutes 35,7 secondes. Pour des mesures plus fines, utiliser un temporisateur (voir [temporisateur B comptant le temporisateur A](#timer-cascade)).

## Changer de banque du VIC-II {#recipe-vic-bank}

```asm
        lda $dd02
        ora #%00000011   // bits 0-1 : sorties
        sta $dd02
        lda $dd00
        and #%11111100
        ora #%00000010   // banque 1 : $4000-$7FFF
        sta $dd00
```

La valeur est inversée : `%11` pour la banque 0, `%10` pour la banque 1, `%01` pour la banque 2, `%00` pour la banque 3 (voir [banques du VIC-II](c64-memory#vic-banks)). Les adresses de l’écran et du jeu de caractères dans `$D018` sont relatives à la nouvelle banque (voir [pointeurs d’écran et de caractères](c64-memory#vic-pointers)) ; si le KERNAL affiche sur l’écran déplacé, mettre aussi à jour `$0288`.
