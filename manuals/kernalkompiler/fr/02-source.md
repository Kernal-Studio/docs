# Écrire une source {#source}

Une source est un fichier texte en UTF-8. Chaque ligne contient une instruction, une [directive](#directives), un label, ou rien. L'indentation est libre ; la présentation habituelle place les labels à gauche et les instructions un cran à droite.

```asm
// Attend la barre d'espace, puis rend la main.
wait:
        lda $dc01
        and #$10
        bne wait
        rts
```

## Commentaires {#comments}

`//` commence un commentaire qui va jusqu'à la fin de la ligne. `/*` et `*/` entourent un commentaire qui peut s'étendre sur plusieurs lignes.

```asm
        lda #1          // une ligne
/* Plusieurs
   lignes */
        sta $d020
```

**Le point-virgule n'est pas un commentaire.** Il l'est dans beaucoup d'assembleurs ; ici, il sépare deux instructions écrites sur la même ligne :

```asm
        inx ; inx ; inx
```

## Majuscules et espaces {#case}

- Les instructions et les directives s'écrivent en **minuscules** : `lda`, pas `LDA`.
- Les noms distinguent majuscules et minuscules : `Loop` et `loop` sont deux noms.
- Une espace est obligatoire entre une instruction et son opérande : `lda #1`, pas `lda#1`. Ailleurs, les espaces sont libres : `lda table , x` est accepté.
- Les registres `x` et `y` d'un opérande peuvent s'écrire en majuscules.

## Labels {#labels}

Un nom suivi de deux-points donne un nom à l'adresse courante. Les deux-points touchent le nom.

```asm
        ldx #10
loop:   dex
        bne loop
        rts
```

Un label peut être seul sur sa ligne, et plusieurs labels peuvent désigner la même adresse. Il est utilisable avant sa définition : `jmp end` fonctionne même si `end:` est plus bas.

Les labels sont connus partout, dans tous les fichiers du programme. Il n'y a pas de labels locaux : deux boucles demandent deux noms (`clear_loop`, `copy_loop`).

## Noms {#names}

Un nom commence par une lettre ou `_`, suivie de lettres, de chiffres ou de `_`, sans accents. Un nom n'est défini qu'une fois, comme label, `.label` ou `.const`. Les mots `true`, `false` et `null` sont réservés.

## Plusieurs fichiers {#files}

`#import` insère une autre source à la place de la ligne :

```asm imports
#import "lib/screen.asm"
```

Le chemin est relatif au fichier qui contient la ligne. Les noms définis dans le fichier importé sont visibles partout. Détails dans [#import](#import-source).

Un programme s'assemble à partir d'un seul **fichier principal**, qui importe les autres.
