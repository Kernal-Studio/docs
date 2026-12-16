# KernalKompiler {#introduction}

KernalKompiler est un assembleur pour le Commodore 64. Il transforme une source `.asm` en programme (`.prg`), sans outil externe : ni Java, ni rien d'autre à installer.

Il connaît les instructions du processeur, les labels, les constantes, les données et guère plus. C'est voulu : ce qui est écrit est ce qui se retrouve en mémoire, octet pour octet.

## KernalKompiler ou KickAss {#choose}

KernalKompiler couvre l'essentiel ; KickAss va beaucoup plus loin :

| | KernalKompiler | KickAss |
|---|---|---|
| Installation | aucune | Java et `KickAss.jar` |
| Instructions, labels, données, imports | oui | oui |
| Macros, boucles, conditions, fonctions | non | oui |
| Segments, portées, scripts | non | oui |

KernalKompiler lit un **sous-ensemble strict** du langage de KickAss : une source qui se compile avec KernalKompiler se compile aussi avec KickAss, sans rien changer, et donne les mêmes octets. L'inverse n'est pas vrai. Commencer ici ne ferme aucune porte : voir [Passer à KickAss](#moving-to-kickass).

## Un premier programme {#first-program}

Ce programme met en noir la bordure et le fond :

```asm
* = $0801 "BASIC stub"
        .word next      // adresse de la ligne BASIC suivante
        .word 10        // numéro de ligne
        .byte $9e       // SYS
        .text "2064"    // $0810 en décimal
        .byte 0         // fin de la ligne
next:   .word 0         // fin du programme BASIC

* = $0810 "Program"
start:  lda #0
        sta $d020       // bordure
        sta $d021       // fond
        rts
```

La première partie est un programme BASIC d'une ligne, `10 SYS 2064`, écrit octet par octet. Il permet à `RUN` de lancer le code machine placé en $0810 (2064 en décimal). Il est le même dans presque tous les programmes et peut être copié tel quel.

## Le programme produit {#build}

Le résultat est un fichier `.prg` : deux octets d'adresse de chargement, octet bas en premier, puis le contenu de la mémoire de la plus basse adresse utilisée à la plus haute. C'est le format que le C64 charge avec `LOAD "NOM",8,1`.

S'il reste une seule erreur, aucun programme n'est produit.
