# Ports du CIA 2 {#cia2-ports}

Le port A du CIA 2 ([`$DD00`](c64-memory#ci2pra)) est partagé entre trois utilisateurs : le VIC-II, le bus série et l’interface RS-232. Le port B ([`$DD01`](c64-memory#ci2prb)) va au port utilisateur.

| Bit de `$DD00` | Direction réglée par le KERNAL | Usage |
|---|---|---|
| 0 | Sortie | Banque du VIC-II, bit d’adresse 14 (inversé) |
| 1 | Sortie | Banque du VIC-II, bit d’adresse 15 (inversé) |
| 2 | Sortie | Port utilisateur PA2 : données RS-232 émises (TXD) |
| 3 | Sortie | Bus série, sortie ATN |
| 4 | Sortie | Bus série, sortie CLK |
| 5 | Sortie | Bus série, sortie DATA |
| 6 | Entrée | Bus série, entrée CLK |
| 7 | Entrée | Bus série, entrée DATA |

Chaque écriture dans `$DD00` touche tous ces utilisateurs : modifier un groupe de bits par une lecture-modification-écriture qui conserve les autres (voir [modifier une seule ligne](#ddr)).

## Banque du VIC-II {#vic-bank}

Le VIC-II voit 16 Ko à la fois. Les bits 0 et 1 de `$DD00` lui donnent les deux bits d’adresse manquants, **inversés** : `%11` choisit la banque 0 (`$0000-$3FFF`, par défaut), `%10` la banque 1, `%01` la banque 2, `%00` la banque 3 (`$C000-$FFFF`). La table complète, avec les emplacements où le VIC-II voit la ROM de caractères, se trouve dans [banques du VIC-II](c64-memory#vic-banks).

Les bits 0 et 1 doivent être en sortie dans `$DD02`, ce que règle le KERNAL. S’ils étaient en entrée, les résistances de rappel les feraient lire à 1, ce qui choisit la banque 0.

## Bus série {#serial-bus}

Le bus série (IEC) relie le C64 aux lecteurs de disquettes et aux imprimantes par trois lignes : ATN, CLK et DATA. Chaque ligne est à collecteur ouvert : n’importe quel appareil peut la tirer vers le bas, et elle n’est haute que lorsque tous les appareils la relâchent. Le C64 pilote les lignes à travers des inverseurs, si bien que les bits de sortie agissent à l’inverse des lignes :

| Bits | Écrire 1 | Écrire 0 |
|---|---|---|
| 3, 4, 5 (sorties ATN, CLK, DATA) | Tire la ligne vers le bas (active) | Relâche la ligne |

Les bits d’entrée lisent les lignes elles-mêmes : le bit 6 est CLK, le bit 7 DATA, à 1 quand la ligne est haute (relâchée par tous), à 0 quand un appareil, C64 compris, la tire vers le bas. Le C64 ne peut pas relire ATN.

Les routines du KERNAL (`LISTEN`, `TALK`, `CIOUT`, `ACPTR`…) gèrent le protocole ; les chargeurs rapides les remplacent par leur propre code des deux côtés du bus. Ce code lit `$DD00` à des instants précis, et les bits de banque du VIC-II réécrits doivent y être conservés comme partout ailleurs.

## Port utilisateur et RS-232 {#user-port}

Le port B du CIA 2 amène 8 lignes, PB0-PB7, au port utilisateur, avec PA2, les broches de dialogue PC2 et FLAG2 (voir [PC et FLAG](#flag-pin)), et les broches CNT et SP des deux CIA. Le KERNAL laisse le port B en entrée. Un programme peut utiliser ces lignes pour son propre matériel : régler la direction dans [`$DD03`](c64-memory#c2ddrb), puis lire ou écrire `$DD01`.

Les routines RS-232 du KERNAL (périphérique 2) utilisent les lignes ainsi, avec des niveaux TTL ; un convertisseur de niveaux est nécessaire pour un vrai port RS-232 :

| Ligne | Broche du port utilisateur | Signal | Direction |
|---|---|---|---|
| PB0 (et FLAG2) | C (et B) | RXD, données reçues | Entrée |
| PB1 | D | RTS, demande d’émission | Sortie |
| PB2 | E | DTR, terminal prêt | Sortie |
| PB3 | F | RI, indicateur d’appel | Entrée |
| PB4 | H | DCD, détection de porteuse | Entrée |
| PB5 | J | inutilisée par le RS-232 | |
| PB6 | K | CTS, prêt à émettre | Entrée |
| PB7 | L | DSR, modem prêt | Entrée |
| PA2 | M | TXD, données émises | Sortie |

Les autres broches du connecteur : masse (1, 12, A, N), +5 V (2), la ligne de reset (3), CNT et SP des deux CIA (4 à 7), PC2 (8), la ligne ATN du bus série (9) et 9 V alternatif (10, 11). L’ouverture d’un fichier RS-232 passe PB1 et PB2 en sortie.

Le KERNAL cadence les bits avec les temporisateurs du CIA 2 et les reçoit sous NMI. Tant que le RS-232 est ouvert, un programme doit laisser tranquilles les interruptions et les temporisateurs du CIA 2.
