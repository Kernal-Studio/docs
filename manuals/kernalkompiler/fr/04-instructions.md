# Instructions {#instructions}

KernalKompiler connaît les 56 instructions du 6510 et ses opcodes illégaux. Chacune est décrite dans la [référence 6510](6510#home).

## Modes d'adressage {#addressing-modes}

| Mode | Écriture | Exemple |
|---|---|---|
| Implicite | rien | `inx` |
| Accumulateur | rien | `asl` |
| Immédiat | `#valeur` | `lda #5` |
| Page zéro | `adresse` | `lda $fb` |
| Page zéro, indexé | `adresse,x` ou `,y` | `lda $10,x` |
| Absolu | `adresse` | `lda $d012` |
| Absolu, indexé | `adresse,x` ou `,y` | `sta $0400,x` |
| Indirect | `(adresse)` | `jmp ($0314)` |
| Indexé indirect | `(adresse,x)` | `lda ($10,x)` |
| Indirect indexé | `(adresse),y` | `lda ($fb),y` |
| Relatif | `label` | `bne loop` |

Toutes les instructions n'ont pas tous les modes : la [référence 6510](6510#modes) indique ceux qui existent.

Les décalages de l'accumulateur s'écrivent seuls : `asl`, pas `asl a`, où `a` serait un nom.

`lda 5` et `lda #5` sont très différents : le premier lit la mémoire à l'adresse 5, le second charge la valeur 5. Oublier le `#` est une erreur fréquente, que l'assembleur ne peut pas détecter.

## Page zéro ou absolu {#zero-page}

Une adresse inférieure à 256 tient sur un octet : l'instruction est plus courte et plus rapide. KernalKompiler choisit cette forme tout seul, **s'il connaît déjà la valeur** quand il lit la ligne :

```asm
        .label pointer = $fb
        lda pointer     // 2 octets : la valeur est connue

        lda later       // 3 octets : pas encore connue
        .label later = $fc
```

Les deux fonctionnent, mais mieux vaut définir les adresses de page zéro en haut du programme. Certaines formes n'existent qu'en page zéro (`stx adresse,y`) : là, l'adresse doit être définie plus haut.

## Branchements {#branches}

`bne`, `beq`, `bcc`, `bcs`, `bmi`, `bpl`, `bvc` et `bvs` atteignent au plus 128 octets en arrière et 127 octets en avant. Au-delà, inverser la condition et sauter par-dessus un `jmp` :

```asm
        lda $dc01
        bne near        // au lieu de : beq far
        jmp far
near:   rts

        .fill 200, 0
far:    rts
```

## Opcodes illégaux {#illegal}

Ces instructions ne sont pas documentées par le fabricant mais fonctionnent sur tous les C64 : `slo`, `rla`, `sre`, `rra`, `sax`, `lax`, `dcp`, `isc`, `anc`, `alr`, `arr`, `sbx`, `las`. D'autres, `xaa`, `sha`, `shx`, `shy` et `tas`, dépendent de la puce et sont à éviter.

Les autres noms utilisés par KickAss sont acceptés aussi : `axs`, `ahx`, `asr`, `dcm`, `ins`, `isb`, `lae`, `lds`, `ane`, `shs`.

Ils raccourcissent le code mais le rendent plus difficile à lire : un commentaire est recommandé.
