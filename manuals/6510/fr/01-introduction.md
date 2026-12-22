# Instructions du 6510 {#home}

Le 6510 du C64 est un 6502 avec un port d'entrée-sortie en `$00-$01`. Cette référence décrit ses 56 instructions officielles et les opcodes illégaux acceptés par KickAss, avec leurs modes d'adressage, leurs opcodes et leurs durées.

Dans les tableaux, les cycles sont ceux du cas le plus court ; la colonne précise les cycles en plus quand une adresse indexée franchit une page ou qu'une branche est prise.

La [liste de toutes les instructions](#instructions) donne une ligne par instruction, avec un lien vers sa fiche. Les programmes écrits pour un autre processeur de la famille sont décrits dans les références du [65C02](65c02#home) et du [C64 DTV](dtv#home).

# Registres et drapeaux {#registers}

| Registre | Rôle |
|---|---|
| A | Accumulateur : calculs et la plupart des transferts (8 bits). |
| X, Y | Registres d'index (8 bits). |
| S | Pointeur de pile : la pile occupe `$0100-$01FF` et descend. |
| PC | Compteur ordinal (16 bits). |
| P | Registre d'état : les drapeaux N V - B D I Z C. |

| Bit | Drapeau | Signification |
|---|---|---|
| 7 | N | Négatif : copie du bit 7 du résultat. |
| 6 | V | Dépassement signé (ADC, SBC), ou bit 6 de la mémoire (BIT). |
| 5 | — | Toujours à 1 dans l'octet empilé. |
| 4 | B | N'existe que dans l'octet empilé : 1 pour BRK et PHP, 0 pour IRQ et NMI. |
| 3 | D | Mode décimal pour ADC et SBC. |
| 2 | I | Masque des IRQ (les NMI passent toujours). |
| 1 | Z | Zéro : le résultat vaut 0. |
| 0 | C | Retenue : sortie des additions, décalages et comparaisons. |

Notation des drapeaux dans les fiches : le nom seul indique que le drapeau suit le résultat ; « C=0 » ou « I=1 » qu'il est forcé ; « N=M » qu'il est copié de la mémoire.

# Modes d'adressage {#modes}

| Mode | Exemple | Octets | Description |
|---|---|---|---|
| Implicite | `clc` | 1 | Pas d'opérande. |
| Accumulateur | `asl` | 1 | Agit sur A. Écrire l'instruction seule : `asl a` est une erreur, `a` étant lu comme un symbole. |
| Immédiat | `lda #$nn` | 2 | La valeur suit l'opcode. |
| Page zéro | `lda $nn` | 2 | Adresse sur un octet, en `$0000-$00FF` : plus court et plus rapide. |
| Page zéro,X | `lda $nn,X` | 2 | Adresse page zéro + X ; reste en page zéro. |
| Page zéro,Y | `ldx $nn,Y` | 2 | Adresse page zéro + Y (LDX et STX seulement). |
| Absolu | `lda $nnnn` | 3 | Adresse sur deux octets. |
| Absolu,X | `lda $nnnn,X` | 3 | Adresse + X ; +1 cycle en lecture si une page est franchie. |
| Absolu,Y | `lda $nnnn,Y` | 3 | Adresse + Y ; même règle. |
| Indirect | `jmp ($nnnn)` | 3 | Adresse lue en mémoire (JMP seulement). |
| Indirect,X | `lda ($nn,X)` | 2 | Pointeur en page zéro à l'adresse `$nn` + X. |
| Indirect,Y | `lda ($nn),Y` | 2 | Pointeur en page zéro à `$nn`, puis + Y. |
| Relatif | `bne étiquette` | 2 | Déplacement signé pour les branchements. |

Les modes indexés lisent la mémoire une fois de plus. Quand absolu,X, absolu,Y ou (zp),Y franchit une page, le processeur lit d'abord à l'adresse avec l'ancien octet fort, puis à la bonne ; les écritures et les instructions de lecture-modification-écriture font toujours cette lecture en plus, que la page soit franchie ou non. Sur un registre d'entrée-sortie, cette lecture peut avoir un effet : lire `$DC0D` acquitte par exemple les interruptions du CIA.

KickAss choisit la page zéro dès que l'adresse est connue et inférieure à `$100`. Les suffixes `.z` et `.a` forcent la page zéro ou l'absolu : `lda.a $10`.
