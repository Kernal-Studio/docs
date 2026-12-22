# Instructions du 65C02 {#home}

Le 65C02 est la version CMOS du 6502, fabriquée par WDC, Rockwell et d'autres. Il garde toutes les instructions officielles du 6502, en ajoute de nouvelles ainsi que de nouveaux modes d'adressage, et corrige plusieurs défauts de la puce d'origine. On le trouve dans l'Apple IIc et l'Apple IIe amélioré, dans de nombreux systèmes embarqués et, sous le nom W65C02S de WDC, il est encore fabriqué aujourd'hui.

Le C64 n'en a pas : son 6510 est un 6502 NMOS. Cette référence sert pour écrire avec Kick Assembler du code destiné à une autre machine, ou à une cible 65C02. Choisir le processeur en tête du source :

```asm
.cpu _65c02
```

KickAss accepte alors les instructions et les modes décrits ici, et n'accepte plus les opcodes illégaux du 6510.

Cette référence décrit le W65C02S de WDC, qui a toutes les instructions de la famille (y compris les instructions sur les bits de Rockwell, STP et WAI). Elle ne donne que les instructions nouvelles ou qui changent sur le 65C02 ; les autres sont les mêmes que dans la [référence du 6510](6510#home). La [liste de toutes les instructions](#instructions) donne une ligne par instruction, avec un lien vers sa fiche.

Dans les tableaux, les cycles sont ceux du cas le plus court ; la colonne précise les cycles en plus quand une adresse indexée franchit une page ou qu'une branche est prise.

# Différences avec le 6510 {#differences}

En plus des nouvelles instructions, le 65C02 se comporte autrement que le 6502 NMOS et le 6510 sur ces points :

- **Pas d'opcodes illégaux.** Les opcodes que le 6502 laissait indéfinis ne font rien sur le 65C02 : ce sont des NOP d'un, deux ou trois octets, qui prennent de 1 à 8 cycles selon l'opcode (voir [Opcodes non définis](#undefined)). Le code qui utilise LAX, SAX, DCP et autres n'y fonctionne pas.
- **JMP ($xxFF) corrigé.** Le saut indirect lit l'octet fort de l'adresse dans la page suivante, et non au début de la même page. Il prend 6 cycles au lieu de 5.
- **Mode décimal.** Avec D=1, ADC et SBC positionnent N et Z d'après le résultat décimal : ils peuvent donc être testés (V n'a toujours pas de sens utile). Chacune prend un cycle de plus en mode décimal.
- **D mis à 0 par les interruptions.** IRQ, NMI et BRK mettent le drapeau D à 0 : un gestionnaire commence toujours en mode binaire. Sur le 6510, D garde sa valeur.
- **BRK et interruptions.** Sur le 6502, une NMI qui arrive pendant un BRK peut faire perdre le BRK. Le 65C02 exécute le BRK, puis l'interruption.
- **Lecture-modification-écriture.** ASL, LSR, ROL, ROR, INC et DEC ne réécrivent plus l'ancienne valeur avant la nouvelle : l'octet est lu deux fois et écrit une fois. ASL, LSR, ROL et ROR en mode absolu,X prennent 6 cycles, 7 seulement si une page est franchie (toujours 7 sur le 6510) ; INC et DEC absolu,X prennent toujours 7 cycles.
- **Lectures fantômes.** Quand une adresse indexée franchit une page, le cycle en plus ne lit plus à une adresse fausse : un registre d'entrée-sortie ne peut pas être touché par accident.
- **BIT immédiat.** Le nouveau `bit #$nn` ne positionne que Z ; N et V ne changent pas, la valeur immédiate n'étant pas de la mémoire.
- **Bits inutilisés.** Le bit 5 du registre d'état vaut toujours 1 dans l'octet empilé, et B n'existe toujours que dans l'octet empilé, comme sur le 6510.

Le jeu d'instructions dépend du fabricant : STP et WAI n'existent que sur les puces WDC, et les instructions sur les bits (RMB, SMB, BBR, BBS) sur les puces Rockwell et WDC. KickAss les accepte toutes avec `.cpu _65c02` ; sur une puce qui ne les a pas, ces opcodes sont des NOP.

# Opcodes non définis {#undefined}

Chaque opcode que le 65C02 laisse libre est un NOP : il lit ses octets d'opérande, s'il en a, et ne change ni les registres ni les drapeaux. La taille et la durée dépendent de l'opcode :

| Opcodes | Octets | Cycles |
|---|---|---|
| `$x3` et `$xB` (sauf `$CB` et `$DB`, voir plus bas) | 1 | 1 |
| `$02`, `$22`, `$42`, `$62`, `$82`, `$C2`, `$E2` | 2 | 2 |
| `$44` | 2 | 3 |
| `$54`, `$D4`, `$F4` | 2 | 4 |
| `$DC`, `$FC` | 3 | 4 |
| `$5C` | 3 | 8 |

Sur un 65C02 sans les instructions sur les bits (le 65C02 WDC d'origine, aussi appelé 65SC02), `$x7` et `$xF` sont eux aussi des NOP d'un octet et d'un cycle ; sur une puce sans STP ni WAI, `$DB` et `$CB` aussi. Le W65C02S décrit ici les utilise tous.

# Modes d'adressage {#modes}

Le 65C02 a tous les modes du [6510](6510#modes) et ajoute ceux-ci :

| Mode | Exemple | Octets | Description |
|---|---|---|---|
| Indirect page zéro | `lda ($nn)` | 2 | Pointeur en page zéro à `$nn`, sans index. Utilisé par ADC, AND, CMP, EOR, LDA, ORA, SBC et STA. |
| Indirect absolu,X | `jmp ($nnnn,X)` | 3 | Adresse lue en `$nnnn` + X (JMP seulement) : saut par une table d'adresses. |
| Page zéro, relatif | `bbr0 $nn,étiquette` | 3 | Adresse en page zéro, puis déplacement signé (BBR et BBS seulement). |

L'indirect page zéro remplace `($nn),Y` avec Y = 0 : plus besoin de mettre Y à 0, et l'instruction prend 5 cycles dans tous les cas.

Certaines instructions existantes gagnent des modes déjà présents ailleurs : BIT a l'immédiat, la page zéro,X et l'absolu,X ; INC et DEC ont l'accumulateur (écrits `inc` et `dec` seuls).

Pour BBR et BBS, le déplacement compte depuis la fin de l'instruction, longue de 3 octets. L'adresse en page zéro vient d'abord, puis la cible, séparées par une virgule.
