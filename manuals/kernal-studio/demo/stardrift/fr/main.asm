// Star Drift : un vaisseau dirigé à la manette
* = $0801 "Amorce BASIC"
    .word next, 10       // RUN lance le programme
    .byte $9e
    .text "2064"
    .byte 0
next:
    .word 0

.const SCREEN = $0400
.const COLORS = $d800
.const JOYSTICK = $dc00

.const BLACK = 0
.const YELLOW = 7
.const LIGHT_BLUE = 14

* = $0810 "Program"

start:
    sei
    //region Initialisation
    lda #BLACK
    sta $d020            // couleur de la bordure
    sta $d021
    jsr clear_screen
    jsr draw_title

    lda #ship / 64
    sta SCREEN + $03f8   // le sprite 0 montre le vaisseau
    lda #LIGHT_BLUE
    sta $d027
    lda #1
    sta $d015            // sprite 0 actif

    lda #0
    jsr theme_init
    jsr show_title       // image de titre, puis le jeu
    //endregion

main_loop:
    lda #$f8             // attendre la ligne $f8, sous l’écran
wait:
    cmp $d012
    bne wait

    jsr theme_play
    jsr move_ship
    jsr animate_ship
    inc frame
    jmp main_loop

//region Manette dans le port 2
move_ship:
    lda JOYSTICK
    lsr                  // chaque décalage donne une direction dans la retenue
    bcs down
    dec ship_y
down:
    lsr
    bcs left
    inc ship_y
left:
    lsr
    bcs right
    dec ship_x
right:
    lsr
    bcs place
    inc ship_x
place:
    lda ship_x
    sta $d000
    lda ship_y
    sta $d001
    rts
//endregion

//region Flamme du moteur
animate_ship:
    lda frame
    lsr
    lsr
    and #3
    tax
    lda flame, x
    sta SCREEN + $03f8
    rts

flame:
    .byte ship / 64, ship / 64 + 1, ship / 64 + 2, ship / 64 + 1
//endregion

//region Texte
clear_screen:
    ldx #0
    lda #' '
clear:
    sta SCREEN, x
    sta SCREEN + $0100, x
    sta SCREEN + $0200, x
    sta SCREEN + $02e8, x
    inx
    bne clear
    rts

draw_title:
    ldx #0
letter:
    lda title_text, x
    beq end
    sta SCREEN + 40 * 3 + 15, x
    lda #YELLOW
    sta COLORS + 40 * 3 + 15, x
    inx
    bne letter
end:
    rts

title_text:
    .text "star drift"
    .byte 0
//endregion

//region Image de titre
show_title:
    lda #0
    sta $d015
    tax
copy:
    lda title_colors, x
    sta $4400, x
    lda title_colors + $0100, x
    sta $4500, x
    lda title_colors + $0200, x
    sta $4600, x
    lda title_colors + $02e8, x
    sta $46e8, x
    inx
    bne copy
    lda #%10             // le VIC-II lit la deuxième banque ($4000-$7fff)
    sta $dd00
    lda #$18             // écran en $4400, image en $6000
    sta $d018
    lda #$3b             // mode bitmap
    sta $d011

title_wait:              // quatre secondes, ou tir
    lda #$f8
title_line:
    cmp $d012
    bne title_line
    jsr theme_play
    lda JOYSTICK
    and #%00010000
    beq title_end
    dec title_time
    bne title_wait

title_end:               // retour à la première banque, en mode texte
    lda #%11
    sta $dd00
    lda #$1b
    sta $d011
    lda #$1e             // les lettres du projet
    sta $d018
    lda #1
    sta $d015
    rts

title_time: .byte 200
//endregion

ship_x: .byte 172
ship_y: .byte 150
frame:  .byte 0

#import "assets/theme.music.asm"

* = $3000 "Sprites"
#import "assets/ship.sprites.asm"

* = $3800 "Lettres"
#import "assets/letters.font.asm"

* = $6000 "Image de titre"
#import "assets/title.bitmap.asm"
