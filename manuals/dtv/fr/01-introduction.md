# Instructions du DTV {#home}

Le C64 Direct-to-TV (DTV) est une manette avec des jeux intégrés qui se branche directement sur un téléviseur. Une seule puce remplace le processeur, les puces vidéo et son et la logique du C64. Il a été vendu en 2004 et 2005, en trois versions matérielles : DTV1, DTV2 et DTV3. Cette référence suit les DTV2 et DTV3, qui ont 2 Mio de RAM et 2 Mio de mémoire flash, et que VICE émule (`x64dtv`).

Son processeur exécute les programmes du C64 : il a les instructions, les modes d'adressage et les drapeaux du 6510, décrits dans la [référence du 6510](6510#home). Il y ajoute :

- 16 registres internes, dont A, Y et X ne sont qu'un choix par défaut : voir [Registres internes](#registers) ;
- trois instructions, BRA, SAC et SIR, sur des opcodes qui bloquent un 6510 (`$12`, `$32`, `$42`) : voir la [liste des instructions](#instructions) ;
- des modes d'exécution plus rapides : voir [Contrôle du processeur](#cpu-control).

Toute instruction absente de cette liste fonctionne comme sur le 6510 : sa fiche est dans la [référence du 6510](6510#instructions).

#### Opcodes illégaux sur le DTV

Le DTV garde les particularités du 6502 NMOS et la plupart de ses opcodes illégaux, avec ces différences :

- `$12`, `$32` et `$42` sont BRA, SAC et SIR ; les neuf autres opcodes JAM bloquent toujours le processeur.
- `$9B` (TAS/SHS absolu,Y) n'écrit rien : il agit comme un NOP absolu,Y.
- `$2B` (ANC2) ne fonctionnerait pas comme sur le 6510 (une source le décrit comme un NOP de deux octets) : utiliser plutôt ANC, d'opcode `$0B`.
- Les opcodes illégaux qui dépendent de la puce (marqués instables dans la référence du 6510) ne donnent pas forcément les mêmes résultats.

#### Choisir le DTV dans KickAss

```asm
.cpu dtv

        sac #$21        // A est lu dans R1 (Y) et écrit dans R2 (X)
        lda #$01
        bra next        // toujours pris
```

`.cpu dtv` accepte les mnémoniques officiels du 6502, les opcodes illégaux du 6510 et les trois ajouts du DTV. Le choix par défaut, `.cpu _6502`, refuse BRA, SAC et SIR.

# Registres internes {#registers}

Le processeur du DTV a 16 registres de 8 bits, R0 à R15. L'accumulateur et les registres d'index ne sont pas des registres à part : ce sont des associations à ces 16 registres, que deux instructions modifient.

| Registre | Rôle |
|---|---|
| R0 | Accumulateur après la réinitialisation. |
| R1 | Y après la réinitialisation. |
| R2 | X après la réinitialisation. |
| R3 à R7 | Réservés : non implémentés. |
| R8 | Mode d'accès des quatre banques de 16 Kio : voir « Mode d'accès des banques » plus bas. |
| R9 | Contrôle du processeur : voir [Contrôle du processeur](#cpu-control). |
| R10 | Page utilisée comme page zéro (`$00` après la réinitialisation). |
| R11 | Page utilisée comme pile (`$01` après la réinitialisation). |
| R12 à R15 | Banque de 16 Kio vue en `$0000-$3FFF`, `$4000-$7FFF`, `$8000-$BFFF` et `$C000-$FFFF` (`$00`, `$01`, `$02`, `$03` après la réinitialisation). |

#### Association de l'accumulateur : SAC

`SAC #$ds` fixe deux numéros de registre : le quartet haut `d` est le registre qui reçoit ce qu'une instruction écrit dans A (destination), le quartet bas `s` le registre lu comme A (source). Après `SAC #$21`, `ADC #$01` lit R1 (le Y habituel), lui ajoute 1 et la retenue, et range le résultat dans R2 (le X habituel). `SAC #$00` rétablit l'accumulateur habituel.

#### Association des index : SIR

`SIR #$yx` fixe le registre utilisé comme Y (quartet haut) et celui utilisé comme X (quartet bas), en lecture comme en écriture. Après `SIR #$21`, X et Y sont échangés : `LDX` et `INX` agissent sur R1, `LDY` et `STY` sur R2. `SIR #$12` rétablit les X et Y habituels.

#### Accéder aux autres registres

Associer A à un registre est le moyen de le lire ou de l'écrire. Par exemple, cette séquence déplace la page zéro en `$2000-$20FF` :

```asm
        sac #$a0        // A est écrit dans R10
        lda #$20
        sac #$00        // accumulateur habituel
```

L'association est globale : un gestionnaire d'interruption s'exécute avec l'association en vigueur au moment de l'interruption, et le KERNAL attend les registres habituels. Masquer les interruptions (SEI) tant qu'une autre association est active, ou rétablir `SAC #$00` et `SIR #$12` avant qu'elles puissent survenir. Le moniteur de VICE affiche les associations sous les noms `ACM` (opérande de SAC) et `YXM` (opérande de SIR), à côté de R3 à R15.

#### Mode d'accès des banques

R8 contient deux bits par banque : bits 1-0 pour la banque 0 (`$0000-$3FFF`, segment dans R12), bits 3-2 pour la banque 1, bits 5-4 pour la banque 2 et bits 7-6 pour la banque 3. `%00` choisit la ROM (la mémoire flash), `%01` la RAM ; `%10` et `%11` sont réservés. Après la réinitialisation, R8 vaut `%01010101` : toutes les banques sont en RAM.

# Contrôle du processeur {#cpu-control}

R9 choisit deux façons d'aller plus vite qu'un 6510. L'écrire par l'association de l'accumulateur (`SAC #$90`, `LDA #valeur`, `SAC #$00`).

| Bit de R9 | Mode | Effet |
|---|---|---|
| 0 | Saut des cycles internes | Les cycles internes, où un 6510 ne fait rien d'utile sur le bus, sont sautés : `NOP`, par exemple, prend 1 cycle au lieu de 2. |
| 1 | Mode rafale | Les instructions sont lues plus vite, et la plupart prennent moins de cycles. |

Quelques durées de base en mode saut des cycles internes, comparées au 6510 :

| Instruction | 6510 | Saut des cycles |
|---|---|---|
| Implicite ou accumulateur (`NOP`, `INX`, `ASL`…) | 2 | 1 |
| `PHA`, `PHP` / `PLA`, `PLP` | 3 / 4 | 2 |
| Branchement, BRA | 2 à 4 | 2 |
| `INC`, `ASL`… page zéro / absolu / absolu,X | 5 / 6 / 7 | 4 / 5 / 5 |
| `JSR` / `RTS`, `RTI` | 6 | 5 / 4 |
| `JMP ($nnnn)` | 5 | 5 |
| `BRK` | 7 | 6 |

Les lectures et écritures sans index (`LDA $nnnn`, `STA $nn`…) gardent la durée du 6510 ; les modes indexés perdent leur cycle interne (`STA $nnnn,X` : 4 au lieu de 5).

En mode rafale, le processeur lit les instructions quatre octets à la fois, à partir d'adresses multiples de 4. Une écriture, ou une lecture à une adresse non consécutive, interrompt la rafale. Jusqu'à deux instructions immédiates ou quatre instructions implicites peuvent alors s'exécuter en un cycle à 1 MHz ; le code aligné sur 4 octets y gagne le plus.

Les deux bits sont à 0 après la réinitialisation : les durées sont alors celles du 6510. Les cycles indiqués dans les fiches des instructions valent pour ce mode normal. Avec l'un des deux modes, le code qui compte les cycles (effets raster, temporisations, transferts série) n'a plus la durée attendue.
