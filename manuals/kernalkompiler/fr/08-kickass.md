# KernalKompiler et KickAss {#kickass}

## Ce qui manque {#missing}

KernalKompiler refuse ce qu'il ne connaît pas, avec un message qui le nomme. Le programme peut souvent s'écrire autrement :

| KickAss | Avec KernalKompiler |
|---|---|
| `BasicUpstart2(start)` | la ligne BASIC du [premier programme](#first-program) |
| `.macro`, `.pseudocommand` | une routine appelée par `jsr`, ou le code réécrit |
| `.for`, `.while`, `.var`, `.eval` | des lignes écrites une à une, des valeurs énumérées dans `.byte` |
| `.if` | [`#if`](#preprocessor), avec des symboles au lieu de valeurs |
| `#importif`, `#importonce` | un `#import` dans un `#if` ; un fichier importé une seule fois |
| `!loop:` et `!loop-` | un label nommé : `loop:` |
| `{ }`, `.namespace` | des noms plus longs : `screen_clear` |
| `.fill 256, i` | une table de valeurs dans `.byte` |
| `BLACK`, `WHITE`… | `.const BLACK = 0` |
| `lda.z`, `lda.a` | rien : la forme est choisie [automatiquement](#zero-page) |
| `.by`, `.wo`, `.te`, `.dword` | `.byte`, `.word`, `.text` |
| `.segment`, `.pseudopc` | rien |
| `.import source`, `.import text` | `#import`, `.text` |

## Plus strict que KickAss {#stricter}

Certains programmes acceptés par KickAss sont refusés ici, parce que le résultat surprendrait :

- les valeurs trop grandes : KickAss garde l'octet bas de `lda #300`, KernalKompiler le signale ;
- la division par zéro ;
- les lettres accentuées dans un texte ;
- un `#if` fermé dans un autre fichier, une condition vide, et `==` ou `!=` dans une condition.

Cela ne change jamais rien dans l'autre sens : ce que KernalKompiler accepte, KickAss l'accepte avec le même résultat.

## Passer à KickAss {#moving-to-kickass}

Quand les macros ou les boucles deviennent nécessaires, les mêmes sources se donnent à KickAss : rien n'est à réécrire, et les octets produits sont les mêmes. Les possibilités de KickAss s'ajoutent ensuite petit à petit.

Le retour en arrière reste possible tant qu'aucune n'est utilisée.

## Limites {#limits}

- Un seul programme à la fois, à partir d'un seul fichier principal.
- Un bloc ne peut pas être assemblé pour une autre adresse que la sienne.
- Les expressions sont limitées à 1000 opérateurs et 64 niveaux de parenthèses.
