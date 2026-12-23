# Mémoire {#memory}

Le processeur voit 64 Ko. Sur un C16, les 16 Ko de RAM apparaissent quatre fois : $4000, $8000 et $C000 redonnent $0000. La ROM et les entrées-sorties couvrent le haut de la carte.

## Carte mémoire {#plus4-memory-map}

| Adresses | Contenu habituel |
|---|---|
| $0000-$0001 | Port du processeur : direction, puis données ([Port du processeur](#processor-port)) |
| $0002-$00FF | Page zéro : variables du BASIC et du KERNAL |
| $0100-$01FF | Pile |
| $0200-$07FF | Variables du système, tampons, tampon du clavier en $0527, textes des touches de fonction à partir de $055D ; pile propre au BASIC, des cadres FOR, GOSUB et DO, sous $07B0 |
| $0800-$0BFF | Attributs de l'écran de texte : couleur et luminance de chaque caractère |
| $0C00-$0FFF | Codes d'écran de l'écran de texte |
| $1001 | Début d'un programme BASIC ; $4001 une fois qu'un bitmap est réservé par [GRAPHIC](#graphic) |
| $1800-$1FFF | Couleurs du bitmap, quand GRAPHIC le réserve |
| $2000-$3FFF | Bitmap, quand GRAPHIC le réserve |
| $3FFF / $FCFF | Dernier octet du texte et des variables du BASIC sur un C16 / un Plus/4 |
| $8000-$BFFF | ROM : BASIC 3.5, ou la banque choisie ([Banques de ROM](#rom-banks)) |
| $C000-$FBFF | ROM : KERNAL, ou la banque choisie |
| $FC00-$FCFF | KERNAL, quelle que soit la banque : le code qui change de banque |
| $FD00-$FF3F | Entrées-sorties ([Entrées-sorties](#io)) |
| $FF40-$FFFF | KERNAL, quelle que soit la banque : table de sauts et vecteurs |

Sous chaque ROM il y a de la RAM. Une écriture va toujours dans la RAM, même là où la ROM est visible.

## Banques de ROM {#rom-banks}

Deux écritures choisissent ce que le processeur lit en $8000-$FFFF :

- une écriture de n'importe quelle valeur en **$FF3E** montre les ROM, en **$FF3F** la RAM (sauf les entrées-sorties en $FD00-$FF3F, toujours là) ;
- une écriture en **$FDD0-$FDDF** choisit les banques de ROM par les bits bas de l'*adresse*, non par la valeur : bits 0-1 la banque en $8000, bits 2-3 celle en $C000.

| Banque | $8000-$BFFF | $C000-$FFFF |
|---|---|---|
| 0 | BASIC 3.5 | KERNAL |
| 1 | 3-plus-1, première moitié (Plus/4) | 3-plus-1, seconde moitié (Plus/4) |
| 2 | Cartouche 1, partie basse | Cartouche 1, partie haute |
| 3 | Cartouche 2, partie basse | Cartouche 2, partie haute |

$FC00-$FCFF et $FF40-$FFFF restent au KERNAL dans toutes les banques : les interruptions et le code de changement de banque continuent de fonctionner. La banque 0 du KERNAL est choisie à la réinitialisation. Sur un C16, seule la banque 0 contient quelque chose.

```asm
        sta $ff3f       // RAM en $8000-$FCFF et $FF40-$FFFF
        lda $c000       // lit la RAM
        sta $ff3e       // de nouveau les ROM
```

## Entrées-sorties {#io}

| Adresses | Puce | Rôle |
|---|---|---|
| $FD00-$FD0F | 6551 ACIA | Port série RS-232 (Plus/4) |
| $FD10-$FD1F | 6529 | Port utilisateur (Plus/4) ; le bit 2 indique si une touche du magnétophone est enfoncée (0) |
| $FD30-$FD3F | 6529 | Clavier : les colonnes à balayer, écrites ici, puis lues en [$FF08](#ted-keyboard) |
| $FDD0-$FDDF | | Choix des banques de ROM, par l'adresse ([Banques de ROM](#rom-banks)) |
| $FEC0-$FEFF | | Les lecteurs 1551, sur leur câble parallèle |
| $FF00-$FF1F | TED | Vidéo, son, minuteries, clavier ([Registres du TED](#ted-registers)) |
| $FF3E / $FF3F | | Une écriture montre les ROM / la RAM |

Les autres adresses de la zone ne répondent pas.

## Port du processeur {#processor-port}

Comme sur le C64, $0000 est le registre de direction (1 = sortie) et $0001 le registre de données. Les bits du 7501 servent au bus série et au magnétophone :

| Bit | Sens | Rôle |
|---|---|---|
| 0 | sortie | DATA du bus série (1 tire la ligne à l'état bas) |
| 1 | sortie | CLK du bus série (1 tire la ligne à l'état bas) ; aussi la ligne d'écriture du magnétophone |
| 2 | sortie | ATN du bus série (1 tire la ligne à l'état bas) |
| 3 | sortie | Moteur du magnétophone, en marche tant que le bit vaut 0 |
| 4 | entrée | Ligne de lecture du magnétophone : elle change à chaque impulsion de la bande |
| 6 | entrée | CLK du bus série, tel qu'est le bus |
| 7 | entrée | DATA du bus série, tel qu'est le bus |

Contrairement à celui du C64, ce port ne choisit pas les ROM.
