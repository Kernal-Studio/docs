# Vecteurs en RAM {#vectors}

Le KERNAL ne saute pas directement à ses gestionnaires d’interruption ni à ses principales routines d’entrée-sortie : il saute par des adresses rangées en RAM, en `$0314-$0333`. En changeant l’une de ces adresses, un programme met son propre code à la place de la routine, ou devant elle. [RESTOR](#restor) rétablit les valeurs par défaut ; [VECTOR](#vector) les lit ou les écrit toutes d’un coup.

## Table des vecteurs {#vector-table}

| Adresse | Nom | Utilisé par | Défaut |
|---|---|---|---|
| `$0314` | [CINV](c64-memory#cinv) | IRQ | `$EA31` |
| `$0316` | [CBINV](c64-memory#cbinv) | instruction `BRK` | `$FE66` |
| `$0318` | [NMINV](c64-memory#nminv) | NMI (touche RESTORE, CIA 2) | `$FE47` |
| `$031A` | [IOPEN](c64-memory#iopen) | [OPEN](#open) | `$F34A` |
| `$031C` | [ICLOSE](c64-memory#iclose) | [CLOSE](#close) | `$F291` |
| `$031E` | [ICHKIN](c64-memory#ichkin) | [CHKIN](#chkin) | `$F20E` |
| `$0320` | [ICKOUT](c64-memory#ickout) | [CHKOUT](#chkout) | `$F250` |
| `$0322` | [ICLRCH](c64-memory#iclrch) | [CLRCHN](#clrchn) | `$F333` |
| `$0324` | [IBASIN](c64-memory#ibasin) | [CHRIN](#chrin) | `$F157` |
| `$0326` | [IBSOUT](c64-memory#ibsout) | [CHROUT](#chrout) | `$F1CA` |
| `$0328` | [ISTOP](c64-memory#istop) | [STOP](#stop) | `$F6ED` |
| `$032A` | [IGETIN](c64-memory#igetin) | [GETIN](#getin) | `$F13E` |
| `$032C` | [ICLALL](c64-memory#iclall) | [CLALL](#clall) | `$F32F` |
| `$032E` | [USRCMD](c64-memory#usrcmd) | inutilisé par la ROM du C64 (point d’accroche du moniteur sur des machines Commodore plus anciennes) | `$FE66` |
| `$0330` | [ILOAD](c64-memory#iload) | [LOAD](#load) | `$F4A5` |
| `$0332` | [ISAVE](c64-memory#isave) | [SAVE](#save) | `$F5ED` |

[LOAD](#load) et [SAVE](#save) rangent d’abord leurs paramètres (adresse de chargement, pointeur de début, adresse de fin), puis sautent par leur vecteur.

## Détourner un vecteur {#hooking}

Pour exécuter du code avant une routine tout en laissant le KERNAL faire son travail, un programme garde l’ancienne valeur du vecteur, met l’adresse de son propre code, et termine ce code par un saut à la valeur gardée. Chaîner ainsi, plutôt que sauter à l’adresse en ROM, préserve les détournements déjà installés par d’autres programmes (un chargeur rapide, une cartouche).

- Changer les deux octets interruptions coupées (`SEI` … `CLI`) : une interruption qui arriverait entre les deux écritures sauterait à une adresse moitié ancienne, moitié nouvelle. Pour les vecteurs d’entrée-sortie, cela ne compte que si un gestionnaire d’interruption s’en sert.
- Préserver les registres attendus par la routine du KERNAL : quand le détournement appelle l’ancienne routine, A, X, Y et la retenue doivent contenir les entrées.
- Un gestionnaire qui remplace entièrement la routine revient comme elle le ferait (`RTS`, retenue et A pour les erreurs).

```asm
        // Compter les caractères affichés par CHROUT.
install:
        lda $0326
        sta old+1
        lda $0327
        sta old+2
        sei
        lda #<count
        sta $0326
        lda #>count
        sta $0327
        cli
        rts

count:  inc counter
        bne old
        inc counter+1
old:    jmp $0000       // adresse du gestionnaire précédent, fixée par install
counter: .word 0
```

Le `jmp $0000` est modifié par `install` : `old+1` et `old+2` sont les octets de son adresse.

## Entrée des interruptions {#interrupt-entry}

Une IRQ ou une instruction `BRK` mène le processeur au vecteur matériel en `$FFFE` ([IRQVEC](c64-memory#irqvec)). Le gestionnaire du KERNAL qui s’y trouve empile A, X et Y, puis saute par [CBINV](c64-memory#cbinv) pour un `BRK` et par [CINV](c64-memory#cinv) pour une IRQ. Un gestionnaire installé dans CINV trouve donc les registres déjà sauvegardés, et se termine par :

- `jmp $ea31` pour poursuivre avec le travail du KERNAL (horloge, touche STOP, clignotement du curseur, lecture du clavier), qui restaure ensuite les registres et revient ;
- ou `jmp $ea81` pour seulement restaurer les registres et revenir de l’interruption.

La NMI (touche RESTORE, CIA 2) passe par `$FFFA` ([NMIVEC](c64-memory#nmivec)), et le KERNAL saute par [NMINV](c64-memory#nminv) **sans** sauvegarder les registres : un gestionnaire installé dans NMINV sauvegarde et restaure ce qu’il utilise et se termine par `RTI`, ou saute à l’ancienne valeur.

L’IRQ du KERNAL est produite par le timer A du CIA 1 ; le gestionnaire en `$EA31` l’acquitte en lisant [CIAICR](c64-memory#ciaicr) (`$DC0D`). Un gestionnaire pour une autre source, comme une interruption raster du VIC-II, acquitte sa propre source ([VICIRQ](c64-memory#vicirq), `$D019`).

La valeur par défaut de [CBINV](c64-memory#cbinv) et d’[USRCMD](c64-memory#usrcmd), `$FE66`, est le redémarrage à chaud du KERNAL : il appelle [RESTOR](#restor) et [IOINIT](#ioinit), réinitialise l’éditeur d’écran (la partie de [CINT](#cint) qui ne mesure pas PAL ou NTSC), puis saute par `$A002` au redémarrage à chaud du BASIC, qui affiche `READY.`. Un `BRK` dans un programme y met donc fin comme RUN/STOP et RESTORE, sauf si un moniteur a détourné CBINV.

## Vecteurs matériels {#hardware-vectors}

Les six derniers octets de la ROM sont lus par le processeur lui-même. Ils sont en ROM : un programme ne les change qu’en masquant la ROM du KERNAL (voir [Commutation de banques](c64-memory#banking)) et en écrivant dans la RAM située dessous ; les vecteurs en RAM ci-dessus sont la voie habituelle.

| Adresse | Nom | Événement | Désigne |
|---|---|---|---|
| `$FFFA` | [NMIVEC](c64-memory#nmivec) | NMI : touche RESTORE, CIA 2, cartouche | `$FE43` |
| `$FFFC` | [RESETVEC](c64-memory#resetvec) | Mise sous tension et réinitialisation | `$FCE2` |
| `$FFFE` | [IRQVEC](c64-memory#irqvec) | IRQ et instruction `BRK` | `$FF48` |

- `$FE43` coupe les interruptions et saute par [NMINV](c64-memory#nminv), rien de plus.
- `$FCE2` lance la [séquence de démarrage](#reset-sequence).
- `$FF48` sauvegarde A, X et Y sur la pile, examine l’indicateur B dans l’octet d’état empilé par le processeur, et saute par [CBINV](c64-memory#cbinv) pour un `BRK`, par [CINV](c64-memory#cinv) sinon.

Les octets `$FFF6-$FFF9`, entre la table de sauts et les vecteurs matériels, ne sont pas du code : ils contiennent les initiales `RRBY`. L’octet en `$FF80` donne la version du KERNAL, `$03` pour la ROM 901227-03.

## Séquence de démarrage {#reset-sequence}

À la mise sous tension ou à la réinitialisation, le code en `$FCE2` :

1. met le pointeur de pile à `$FF`, coupe les interruptions et quitte le mode décimal ;
2. cherche une cartouche : si les cinq octets en `$8004-$8008` contiennent la signature `CBM80` (`$C3 $C2 $CD $38 $30`), il saute par `$8000`, le vecteur de démarrage à froid de la cartouche, et ne fait rien d’autre ;
3. sinon appelle [IOINIT](#ioinit), [RAMTAS](#ramtas), [RESTOR](#restor) et [CINT](#cint), autorise les interruptions, et saute par `$A000` au démarrage à froid du BASIC.

Une cartouche qui démarre ainsi s’exécute avant RAMTAS et RESTOR : elle appelle elle-même les routines d’initialisation dont elle a besoin.

## RUN/STOP et RESTORE {#restore-key}

La touche RESTORE est reliée à la ligne NMI, comme la sortie d’interruption du CIA 2, dont se sert le port RS-232. Le gestionnaire par défaut de [NMINV](c64-memory#nminv), en `$FE47`, sauvegarde A, X et Y, puis :

- si le CIA 2 a causé la NMI, il traite le transfert RS-232 et revient ;
- sinon (touche RESTORE), si une cartouche portant la signature `CBM80` est présente, il saute par `$8002`, le vecteur de redémarrage à chaud de la cartouche ;
- sinon il lit la touche STOP : quand STOP est tenue, il fait le redémarrage à chaud en `$FE66` décrit plus haut ; sinon il revient, et RESTORE seule n’a aucun effet.

Un programme qui veut ignorer RESTORE fait pointer NMINV vers un `RTI`.

## Points d’entrée de la ROM hors de la table {#rom-entry-points}

Les programmes sautent souvent à quelques adresses internes au KERNAL qui ne figurent pas dans la table de sauts. Les adresses ci-dessous sont celles de la ROM 901227-03 décrite ici, et elles ne sont **pas** garanties : d’autres versions de la ROM, d’autres machines et des KERNAL modifiés peuvent les déplacer. Préférer la table de sauts et les vecteurs en RAM quand c’est possible.

| Adresse | Effet |
|---|---|
| `$EA31` | Gestionnaire d’IRQ par défaut : horloge, touche STOP, clignotement du curseur, moteur du lecteur de cassettes, lecture du clavier, puis `$EA7E` |
| `$EA7E` | Acquitte l’interruption du CIA 1, puis `$EA81` |
| `$EA81` | Restaure Y, X et A depuis la pile et revient de l’interruption par `RTI` |
| `$FEBC` | Identique à `$EA81`, à la fin du gestionnaire de NMI |
| `$E544` | Efface l’écran (en remplissant la RAM couleur avec la couleur de fond) et ramène le curseur en haut à gauche |
| `$E566` | Ramène le curseur en haut à gauche |
| `$E9FF` | Efface la ligne d’écran dont le numéro est dans X |
| `$FCE2` | Séquence de démarrage, comme si la ligne de réinitialisation avait été activée |
| `$FE66` | Redémarrage à chaud : RESTOR, IOINIT, éditeur d’écran, puis `READY.` du BASIC |
