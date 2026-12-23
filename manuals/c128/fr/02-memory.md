# Banques de mémoire {#memory-banks}

Le 8502 ne voit toujours que 64 Ko à la fois. Le **MMU** (unité de gestion de la mémoire, puce 8722) décide de ce qui remplit ces 64 Ko : banque de RAM 0 ou 1, ROM, puces d'entrées-sorties. Il remplace les trois bits de configuration du port du processeur du C64.

## Carte du mode C128 {#c128-memory-map}

| Adresses | Contenu habituel |
|---|---|
| $0000-$03FF | Page zéro, pile, variables système : RAM commune aux deux banques |
| $0400-$07E7 | Écran 40 colonnes du VIC-II |
| $0A00-$1BFF | Autres variables système, tampons, formes des lutins, textes des touches de fonction |
| $1C00-$3FFF | Écran bitmap du BASIC 7.0 quand [GRAPHIC](#graphic) le réserve ; sinon texte du programme |
| $1C01 | Début d'un programme BASIC 7.0 (dans la banque 0) |
| $4000-$7FFF | ROM du BASIC, partie basse |
| $8000-$BFFF | ROM du BASIC, partie haute, avec le moniteur en langage machine |
| $C000-$CFFF | ROM de l'éditeur d'écran |
| $D000-$DFFF | Entrées-sorties : VIC-IIe $D000, SID $D400, MMU $D500, VDC $D600, RAM couleur $D800, CIA 1 $DC00, CIA 2 $DD00 |
| $E000-$FFFF | ROM du KERNAL |
| $FF00-$FF04 | Registres du MMU, visibles dans toutes les configurations |

Un programme BASIC se trouve dans la banque 0, de $1C01 à $FEFF ; ses variables, tableaux et chaînes dans la banque 1, de $0400 à $FEFF. D'où les 122365 octets libres.

Sous chaque ROM se trouve de la RAM. Une configuration du MMU dit, zone par zone, si le processeur voit la ROM, les entrées-sorties ou la RAM, et quelle banque de RAM.

## Les registres du MMU {#mmu}

Le MMU a onze registres en $D500-$D50A, dans la zone des entrées-sorties, et une copie de certains en $FF00-$FF04, qui reste visible même quand les entrées-sorties sont masquées.

| Adresse | Nom | Rôle |
|---|---|---|
| $D500 / $FF00 | CR | Registre de configuration : ce que voit le processeur maintenant |
| $D501-$D504 | PCR A-D | Quatre configurations préparées |
| $FF01-$FF04 | LCR A-D | Y écrire n'importe quelle valeur copie PCR A-D dans CR |
| $D505 | MCR | Mode : 8502 ou Z80, mode C64 ou C128, lignes de cartouche, touche 40/80 |
| $D506 | RCR | RAM commune et banque de RAM du VIC-II |
| $D507-$D508 | P0L, P0H | Emplacement de la page zéro |
| $D509-$D50A | P1L, P1H | Emplacement de la page de la pile |
| $D50B | VR | Version : $20 sur un C128 (deux banques de 64 Ko) |

### Registre de configuration {#mmu-cr}

| Bits | Zone | Valeurs |
|---|---|---|
| 0 | $D000-$DFFF | 0 : entrées-sorties ; 1 : ROM ou RAM selon les bits 4-5 |
| 1 | $4000-$7FFF | 0 : ROM basse du BASIC ; 1 : RAM |
| 2-3 | $8000-$BFFF | 00 : ROM haute du BASIC ; 01 : ROM de fonctions interne ; 10 : ROM de fonctions externe ; 11 : RAM |
| 4-5 | $C000-$FFFF | 00 : ROM du KERNAL et de l'éditeur ; 01 : ROM de fonctions interne ; 10 : ROM de fonctions externe ; 11 : RAM |
| 6 | tout | Banque de RAM 0 ou 1 |
| 7 | | Inutilisé sur une machine de 128 Ko |

Ainsi $00 donne toutes les ROM, les entrées-sorties et la banque de RAM 0 (la « banque 15 » du BASIC), $3F la banque de RAM 0 seule et $7F la banque de RAM 1 seule.

```asm
    lda #$3f
    sta $ff00      // toute la RAM, banque 0 : $FF00 reste là
    ...
    lda #$00
    sta $ff00      // retour aux ROM et entrées-sorties
```

Les programmes préparent leurs configurations dans PCR A-D une fois, puis changent par une seule écriture à une adresse LCR : `sta $ff01` met PCR A dans CR quelle que soit la valeur écrite.

### RAM commune {#shared-ram}

RCR ($D506) rend une partie de la RAM identique dans les deux banques, pour que le code et les données qui s'y trouvent soient vus quelle que soit la banque choisie :

| Bits | Rôle |
|---|---|
| 0-1 | Taille de la zone commune : 1, 4, 8 ou 16 Ko |
| 2 | Commune en bas de la mémoire (à partir de $0000) |
| 3 | Commune en haut de la mémoire (jusqu'à $FFFF) |
| 6 | Banque de RAM vue par le VIC-II |

Le KERNAL rend commun le premier kilo-octet ($0000-$03FF). Les lectures et écritures y vont toujours dans la banque 0.

### Page zéro et pile {#page-pointers}

P0H/P0L et P1H/P1L déplacent la page zéro et la page de la pile vers n'importe quelle page de n'importe quelle banque. L'octet haut (la banque) doit être écrit d'abord ; le déplacement a lieu à l'écriture de l'octet bas. La page qui prend leur place voit à son adresse la page 0 ou 1 d'origine.

## Le port du 8502 {#processor-port}

Le port en $00/$01 garde ses bits du magnétophone (3 à 5), mais ses bits 0 à 2 ne choisissent plus la configuration mémoire. En mode C128 :

| Bit | Rôle |
|---|---|
| 0 | Banque de RAM couleur vue par le processeur en $D800 |
| 1 | Banque de RAM couleur vue par le VIC-II |
| 2 | Le VIC-II lit la ROM des caractères ou la RAM |
| 6 | Entrée : touche CAPS LOCK, 0 quand elle est enfoncée |

La RAM couleur a deux banques de 1 Ko, pour que l'écran de texte 40 colonnes et un écran bitmap gardent chacun leurs couleurs.
