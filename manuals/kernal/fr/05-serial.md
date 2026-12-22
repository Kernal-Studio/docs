# Routines du bus série {#serial-routines}

Les routines de bas niveau du bus série, le câble qui relie le C64 à ses lecteurs de disquettes et à ses imprimantes. [OPEN](#open), [CHKIN](#chkin), [CHKOUT](#chkout) et [CLRCHN](#clrchn) s’en servent pour les périphériques 4 à 30 ; un programme peut aussi les appeler directement, sans ouvrir de fichier, pour envoyer une commande ou lire quelques octets.

Un seul périphérique à la fois est **auditeur** (il reçoit) ou **orateur** (il envoie). Un dialogue a toujours la même forme :

- pour envoyer : [LISTEN](#listen), [SECOND](#second), autant de [CIOUT](#ciout) que nécessaire, [UNLSN](#unlsn) ;
- pour recevoir : [TALK](#talk), [TKSA](#tksa), autant d’[ACPTR](#acptr) que nécessaire, [UNTLK](#untlk).

L’adresse secondaire envoyée après LISTEN ou TALK est un octet de commande : `$60` + canal pour envoyer ou recevoir des données, `$F0` + canal pour ouvrir un canal (le nom du fichier suit), `$E0` + canal pour le fermer. Ces routines signalent leurs problèmes dans [ST](#status), pas par la retenue : mettre ST à zéro (`lda #0`, `sta $90`) avant un dialogue, et le lire avec [READST](#readst). Elles ne font qu’ajouter des bits à ST et ne le remettent jamais à zéro ; parmi les routines de fichiers, seules [OPEN](#open), [CHKIN](#chkin), [CHKOUT](#chkout), [LOAD](#load) et [SAVE](#save) le font.

Les bits qu’elles positionnent sont : le bit 7 (`$80`) quand aucun périphérique ne répond, les bits 0 et 1 ensemble (`$03`) quand un auditeur n’accepte pas un octet à temps, le bit 1 (`$02`) quand un orateur n’envoie rien, et le bit 6 (`$40`) pour le dernier octet d’un transfert. Toutes se terminent par `CLI` : elles autorisent les interruptions même si l’appelant les avait coupées.

## LISTEN {#listen}

Adresse `$FFB1`. Ordonne à un périphérique du bus série d’écouter.

| | |
|---|---|
| Entrées | A = numéro de périphérique (4 à 30) |
| Sorties | aucune |
| Registres modifiés | A |
| Préparation | aucune |
| Erreurs | bit 7 de ST : périphérique absent |

Envoie la commande LISTEN au périphérique (`$20` + numéro de périphérique), ligne ATN tenue. Un octet encore gardé par [CIOUT](#ciout) est d’abord envoyé, marqué comme le dernier. Si un transfert RS-232 est en cours, LISTEN attend sa fin et arrête la réception RS-232, puisque les deux se servent du CIA 2. Une adresse secondaire doit suivre avec [SECOND](#second).

```asm
        lda #8
        jsr $ffb1       // LISTEN : lecteur 8
        lda #$6f
        jsr $ff93       // SECOND : canal 15, données
```

## SECOND {#second}

Adresse `$FF93`. Envoie une adresse secondaire après LISTEN.

| | |
|---|---|
| Entrées | A = commande d’adresse secondaire (`$60`, `$E0` ou `$F0` + canal) |
| Sorties | aucune |
| Registres modifiés | A |
| Préparation | [LISTEN](#listen) |
| Erreurs | par ST |

Indique à l’auditeur à quoi servent les octets qui suivent, puis relâche la ligne ATN. La valeur est l’octet de commande lui-même, pas le simple numéro de canal : `$6F` pour des données vers le canal 15.

```asm
        lda #$62        // $60 + canal 2
        jsr $ff93       // SECOND
```

## CIOUT {#ciout}

Adresse `$FFA8`. Envoie un octet à l’auditeur.

| | |
|---|---|
| Entrées | A = octet |
| Sorties | aucune |
| Registres modifiés | aucun |
| Préparation | [LISTEN](#listen), [SECOND](#second) |
| Erreurs | bits 0 et 1 de ST : dépassement de délai ; bit 7 : pas d’auditeur |

Le KERNAL garde chaque octet jusqu’à l’arrivée du suivant, pour pouvoir marquer le dernier octet d’un transfert : un octet n’est réellement envoyé qu’au CIOUT suivant, et le dernier à [UNLSN](#unlsn). L’erreur d’un octet n’apparaît donc dans ST qu’un appel plus tard. L’octet en attente est gardé dans [BSOUR](c64-memory#bsour) (`$95`), et le bit 7 de [C3P0](c64-memory#c3p0) (`$94`) indique qu’il y en a un.

```asm
        ldx #0
send:   lda command,x
        jsr $ffa8       // CIOUT
        inx
        cpx #command_end - command
        bne send
        jsr $ffae       // UNLSN : envoie le dernier octet, termine le dialogue
```

## UNLSN {#unlsn}

Adresse `$FFAE`. Envoie UNLISTEN sur le bus série.

| | |
|---|---|
| Entrées | aucune |
| Sorties | aucune |
| Registres modifiés | A |
| Préparation | [LISTEN](#listen) |
| Erreurs | par ST |

Envoie le dernier octet gardé par [CIOUT](#ciout), marqué comme la fin du transfert, puis la commande UNLISTEN (`$3F`), et libère le bus. Pour un lecteur de disquettes, une commande envoyée sur le canal 15 s’exécute à ce moment.

```asm
        jsr $ffae       // UNLSN
```

## TALK {#talk}

Adresse `$FFB4`. Ordonne à un périphérique du bus série de parler.

| | |
|---|---|
| Entrées | A = numéro de périphérique (4 à 30) |
| Sorties | aucune |
| Registres modifiés | A |
| Préparation | aucune |
| Erreurs | bit 7 de ST : périphérique absent |

Envoie la commande TALK au périphérique (`$40` + numéro de périphérique), de la même façon que [LISTEN](#listen). Une adresse secondaire doit suivre avec [TKSA](#tksa).

```asm
        lda #8
        jsr $ffb4       // TALK : lecteur 8
        lda #$6f
        jsr $ff96       // TKSA : canal 15
```

## TKSA {#tksa}

Adresse `$FF96`. Envoie une adresse secondaire après TALK.

| | |
|---|---|
| Entrées | A = commande d’adresse secondaire (`$60` + canal) |
| Sorties | aucune |
| Registres modifiés | A |
| Préparation | [TALK](#talk) |
| Erreurs | par ST |

Indique à l’orateur quel canal envoyer, puis retourne le bus pour que le périphérique parle et que le C64 écoute.

```asm
        lda #$62
        jsr $ff96       // TKSA : canal 2
```

## ACPTR {#acptr}

Adresse `$FFA5`. Reçoit un octet de l’orateur.

| | |
|---|---|
| Entrées | aucune |
| Sorties | A = octet reçu |
| Registres modifiés | A |
| Préparation | [TALK](#talk), [TKSA](#tksa) |
| Erreurs | bit 1 de ST : dépassement de délai ; bit 6 : dernier octet |

Attend l’octet suivant de l’orateur. Quand le bit 6 de ST est à 1 après l’appel, l’octet reçu est le dernier : arrêter la lecture et envoyer [UNTLK](#untlk). L’orateur signale le dernier octet en attendant avant de l’envoyer ; ACPTR remarque la pause, met le bit 6 à 1 et reçoit quand même l’octet. Si l’orateur reste ensuite muet, ACPTR abandonne avec le bit 1 à 1 et renvoie un octet sans signification.

```asm
read:   jsr $ffa5       // ACPTR
        jsr $ffd2       // CHROUT : l’afficher
        bit $90         // ST : le bit 6 passe dans V
        bvc read
        jsr $ffab       // UNTLK
```

## UNTLK {#untlk}

Adresse `$FFAB`. Envoie UNTALK sur le bus série.

| | |
|---|---|
| Entrées | aucune |
| Sorties | aucune |
| Registres modifiés | A |
| Préparation | [TALK](#talk) |
| Erreurs | par ST |

Envoie la commande UNTALK (`$5F`) ligne ATN tenue, ce qui demande à tous les orateurs de cesser de parler, et rend le bus au C64.

```asm
        jsr $ffab       // UNTLK
```
