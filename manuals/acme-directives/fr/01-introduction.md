# Pseudo-opcodes d'ACME {#home}

Une courte référence des pseudo-opcodes et des fonctions d'ACME : une ligne pour chacun, avec un exemple. L'éditeur montre le même texte quand le pointeur reste sur l'un d'eux dans un projet compilé avec ACME, et F1 ouvre sa fiche.

La documentation d'ACME, fournie avec lui, décrit chacun en entier.

## Un programme {#program}

```acme
; Change la couleur du cadre.
* = $0801
        !word next, 10
        !byte $9e, '2', '0', '6', '4', 0
next    !word 0

BORDER = $d020

!macro color .value {
        lda #.value
        sta BORDER
}

* = 2064
start   ldx #5
.wait   dex
        bne .wait
        +color 5
        rts
```

- Un nom placé avant une instruction est une étiquette. Il se passe de deux-points.
- `NOM = valeur` définit une constante, `!set nom = valeur` une variable.
- Un commentaire commence par `;` ou `//`. Deux-points séparent deux instructions sur une ligne.
- `.nom` n'est connu que dans sa zone ou sa macro, `@nom` qu'entre deux étiquettes ordinaires.
- `-` et `+` seuls sont des étiquettes sans nom : `bne -` revient au dernier `-`, `beq +` avance au prochain `+`.
- `+nom` appelle une macro.
- L'accolade qui ouvre un bloc est sur la même ligne que son pseudo-opcode.

[Compiler un programme](kernal-studio#acme) explique comment utiliser ACME dans un projet.
