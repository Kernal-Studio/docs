# Nombres et expressions {#expressions}

Partout où une valeur est attendue, une expression est acceptée : `lda #width - 1`, `sta screen + 40 * 10,x`.

## Nombres {#numbers}

| Écriture | Base | Exemple |
|---|---|---|
| `$` puis des chiffres | hexadécimal | `$d020` |
| `%` puis des chiffres | binaire | `%00011000` |
| des chiffres | décimal | `53280` |
| un caractère entre apostrophes | son code | `'A'` |

Le code d'un caractère dépend de l'[encodage](#encoding) en cours : `'A'` vaut 65 avec l'encodage par défaut. Les nombres à virgule (`2.5`) ne sont pas acceptés.

## Noms et adresse courante {#names-in-expressions}

Un nom vaut l'adresse de son label, ou la valeur de sa constante. `*` seul vaut l'adresse de l'instruction en cours :

```asm
forever:
        jmp *           // une boucle sans fin, la plus simple possible
```

## Opérateurs {#operators}

Du premier appliqué au dernier :

| Opérateurs | Sens |
|---|---|
| `-a` | opposé |
| `a * b`, `a / b` | multiplication, division |
| `a + b`, `a - b` | addition, soustraction |
| `a << n`, `a >> n` | décalage à gauche, à droite de n bits |
| `a & b` | ET bit à bit |
| `a ^ b` | OU exclusif bit à bit |
| `a \| b` | OU bit à bit |
| `<a`, `>a` | octet bas, octet haut |

Les parenthèses `( )` et les crochets `[ ]` regroupent un calcul. Les deux sont équivalents, mais les crochets ne sont jamais pris pour une adresse indirecte.

## Octet bas, octet haut {#low-high}

Le 6510 manipule les adresses un octet à la fois. `<` prend l'octet bas et `>` l'octet haut :

```asm
        lda #<message
        sta $fb
        lda #>message
        sta $fc
        rts
message:
        .text "hello"
```

Ces deux opérateurs s'appliquent à **tout ce qui est à leur droite** : `>table + 256` est l'octet haut de `table + 256`. Pour agir sur le résultat, utiliser des parenthèses : `(>table) + 1`.

## Fractions {#fractions}

Les divisions gardent leur partie décimale jusqu'à la fin du calcul ; seul le résultat final est ramené à un entier :

```asm
        .byte 7 / 2         // 3
        .byte 7 / 2 * 2     // 7, pas 6
```

## Valeurs permises {#ranges}

Une valeur qui ne tient pas dans sa place est une erreur ; elle n'est jamais tronquée en silence.

| Place | Valeurs |
|---|---|
| opérande `#`, `.byte`, `.fill` | -128 à 255 |
| `.word` | -32768 à 65535 |
| adresse | 0 à 65535 |
| adresse de page zéro | 0 à 255 |

Pour ne garder qu'un octet d'une valeur plus grande, le dire : `<value` ou `value & $ff`.
