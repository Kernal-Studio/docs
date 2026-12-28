# Directives de 64tass {#home}

Une courte référence des directives et des fonctions de 64tass : une ligne pour chacune, avec un exemple. L'éditeur montre le même texte quand le pointeur reste sur l'une d'elles dans un projet compilé avec 64tass, et F1 ouvre sa fiche.

Une fonction porte le nom de la directive qui écrit les mêmes octets : `.word 5` écrit deux octets, `word(5)` les donne à une expression.

Le manuel de 64tass, fourni avec lui, décrit chaque directive en entier.

## Un programme {#program}

```64tass
; Change la couleur du cadre.
* = $0801
        .word next, 10
        .null $9e, format("%d", start)
next    .word 0

BORDER = $d020

color   .macro
        lda #\1
        sta BORDER
        .endm

start   #color 5
        rts
```

- Un nom en début de ligne est une étiquette. Les deux-points sont facultatifs.
- `NOM = valeur` définit une constante, `nom := valeur` une variable.
- Un commentaire commence par `;`.
- Un nom qui commence par `_` appartient à l'étiquette au-dessus de lui : chaque routine peut avoir son propre `_loop`.
- `-` et `+` seuls sont des étiquettes sans nom : `bne -` revient au dernier `-`, `beq +` avance au prochain `+`.

[Compiler un programme](kernal-studio#assemblers) explique comment utiliser 64tass dans un projet.
