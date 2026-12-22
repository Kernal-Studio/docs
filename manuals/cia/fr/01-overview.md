# Vue d’ensemble {#overview}

Le C64 contient deux CIA MOS 6526 (Complex Interface Adapter). Chacun dispose de deux ports parallèles de 8 bits, de deux temporisateurs de 16 bits, d’une horloge temps réel, d’un registre à décalage série et d’un contrôleur d’interruptions. Les deux circuits sont identiques ; seul leur câblage diffère.

## Les deux CIA {#two-cias}

| | CIA 1 | CIA 2 |
|---|---|---|
| Registres | `$DC00-$DC0F` | `$DD00-$DD0F` |
| Sortie d’interruption | IRQ | NMI |
| Port A | Colonnes du clavier, joystick 2, sélection des paddles | Banque du VIC-II, bus série (IEC), sortie RS-232 |
| Port B | Lignes du clavier, joystick 1 | Port utilisateur, lignes RS-232 |
| Broche FLAG | Lecture cassette, SRQ du bus série | Port utilisateur (broche B) |
| Usage par le KERNAL | Temporisateur A : l’interruption à 60 Hz (lecture du clavier, horloge `TI`, curseur) ; temporisateur B : délais d’attente du bus série ; les deux temporisateurs et FLAG pour la cassette | Temporisateur A : émission RS-232 ; temporisateur B et FLAG : réception RS-232 |

Le CIA 1 tire la ligne IRQ du processeur : ses interruptions sont masquées par `SEI`, comme celles du VIC-II, qui partage la ligne. Le CIA 2 tire la ligne NMI, que `SEI` ne peut pas masquer ; la touche RESTORE partage cette ligne (voir [RESTORE](#restore)).

Les deux circuits sont cadencés par l’horloge du système : leurs temporisateurs comptent 985 248 cycles par seconde sur une machine PAL, 1 022 727 sur une machine NTSC. Leurs horloges temps réel comptent la fréquence du secteur (50 ou 60 Hz) fournie par l’alimentation.

Les registres ne sont visibles du processeur que lorsque la zone d’entrées-sorties est présente (bit `CHAREN` de `$01` à 1, voir [commutation de banques](c64-memory#banking)). Les circuits continuent de fonctionner sinon : les temporisateurs comptent et les interruptions arrivent toujours.

## Table des registres {#register-map}

Chaque CIA a 16 registres. Le décodage d’adresse ignore les bits 4-7 de l’adresse, si bien que les 16 registres se répètent tous les 16 octets dans toute la page : `$DC10`, `$DC20`… `$DCF0` désignent le même registre que `$DC00`, et de même dans `$DD00-$DDFF`. Les programmes utilisent la première copie.

| Décalage | CIA 1 | CIA 2 | Nom | Rôle |
|---|---|---|---|---|
| `$0` | [`$DC00`](c64-memory#ciapra) | [`$DD00`](c64-memory#ci2pra) | PRA | Données du port A |
| `$1` | [`$DC01`](c64-memory#ciaprb) | [`$DD01`](c64-memory#ci2prb) | PRB | Données du port B |
| `$2` | [`$DC02`](c64-memory#ciddra) | [`$DD02`](c64-memory#c2ddra) | DDRA | Direction du port A (1 = sortie) |
| `$3` | [`$DC03`](c64-memory#ciddrb) | [`$DD03`](c64-memory#c2ddrb) | DDRB | Direction du port B (1 = sortie) |
| `$4` | [`$DC04`](c64-memory#timalo) | [`$DD04`](c64-memory#ti2alo) | TA LO | Temporisateur A, octet de poids faible |
| `$5` | [`$DC05`](c64-memory#timahi) | [`$DD05`](c64-memory#ti2ahi) | TA HI | Temporisateur A, octet de poids fort |
| `$6` | [`$DC06`](c64-memory#timblo) | [`$DD06`](c64-memory#ti2blo) | TB LO | Temporisateur B, octet de poids faible |
| `$7` | [`$DC07`](c64-memory#timbhi) | [`$DD07`](c64-memory#ti2bhi) | TB HI | Temporisateur B, octet de poids fort |
| `$8` | [`$DC08`](c64-memory#todten) | [`$DD08`](c64-memory#to2ten) | TOD 10THS | Horloge : dixièmes de seconde |
| `$9` | [`$DC09`](c64-memory#todsec) | [`$DD09`](c64-memory#to2sec) | TOD SEC | Horloge : secondes |
| `$A` | [`$DC0A`](c64-memory#todmin) | [`$DD0A`](c64-memory#to2min) | TOD MIN | Horloge : minutes |
| `$B` | [`$DC0B`](c64-memory#todhrs) | [`$DD0B`](c64-memory#to2hrs) | TOD HR | Horloge : heures et AM/PM |
| `$C` | [`$DC0C`](c64-memory#ciasdr) | [`$DD0C`](c64-memory#ci2sdr) | SDR | Registre à décalage série |
| `$D` | [`$DC0D`](c64-memory#ciaicr) | [`$DD0D`](c64-memory#ci2icr) | ICR | Contrôle et état des interruptions |
| `$E` | [`$DC0E`](c64-memory#ciacra) | [`$DD0E`](c64-memory#ci2cra) | CRA | Registre de contrôle A |
| `$F` | [`$DC0F`](c64-memory#ciacrb) | [`$DD0F`](c64-memory#ci2crb) | CRB | Registre de contrôle B |

Plusieurs registres n’ont pas le même effet en lecture et en écriture : les registres des temporisateurs lisent le compteur mais écrivent la valeur de rechargement ([temporisateurs](#timers)), le registre d’interruptions lit les indicateurs mais écrit le masque ([interruptions](#icr)), et les registres de l’horloge peuvent écrire l’alarme au lieu de l’heure ([alarme](#tod-alarm)).

## État après une réinitialisation {#reset-state}

Une réinitialisation arrête les temporisateurs, met leurs valeurs de rechargement à `$FFFF`, efface le masque d’interruptions et les registres de contrôle, et passe toutes les lignes des ports en entrée. Le KERNAL initialise ensuite les deux circuits (routine `IOINIT`, complétée par `CINT`) et les laisse ainsi :

| Registre | CIA 1 | CIA 2 |
|---|---|---|
| PRA | `$7F` (réécrit à chaque lecture du clavier) | Sorties (bits 0-5) à `%010111` : banque 0 du VIC-II, sortie RS-232 à 1, CLK du bus série tiré à 0, ATN et DATA relâchés |
| DDRA | `$FF` : tout en sortie (colonnes du clavier) | `$3F` : bits 0-5 en sortie, 6-7 en entrée |
| DDRB | `$00` : tout en entrée (lignes du clavier) | `$00` : tout en entrée |
| Temporisateur A | Environ 1/60 s, continu, en marche, interruption autorisée | Arrêté |
| Temporisateur B | Arrêté | Arrêté |
| Bit 7 de CRA (`TODIN`) | 0 (60 Hz) | 0 (60 Hz) |
| Autres interruptions | Interdites | Interdites |

La valeur du temporisateur A dépend de la machine : `$4025` sur une machine PAL, `$4295` sur une machine NTSC, pour que l’interruption du KERNAL arrive 60 fois par seconde sur les deux (voir [Usage des temporisateurs par le KERNAL](#kernal-timers)). `IOINIT` écrit `$08` (coup unique, arrêté) dans les quatre registres de contrôle, ce qui efface aussi `TODIN` : sur une machine à 50 Hz, les horloges temps réel retardent (5/6 de la bonne vitesse) tant qu’un programme ne met pas ce bit à 1 (voir [50 ou 60 Hz](#tod-frequency)). La routine ne touche ni aux registres de l’horloge, ni aux valeurs de rechargement autres que celle du temporisateur A du CIA 1.

La même routine s’exécute à nouveau sur RUN/STOP + RESTORE et sur `SYS 64738`, un saut dans la routine de reset : un programme qui compte sur ses propres réglages des CIA doit les refaire ensuite.
