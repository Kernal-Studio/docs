# Messages d'erreur {#errors}

Chaque erreur donne le fichier, la ligne et la colonne. KernalKompiler signale toutes les erreurs qu'il trouve, pas seulement la première ; commencer par celle du haut, qui explique parfois les suivantes.

## Écriture {#errors-syntax}

| Message | Cause et remède |
|---|---|
| Les instructions s'écrivent en minuscules | écrire `lda` au lieu de `LDA` |
| Instruction inconnue | faute de frappe, ou label sans ses deux-points |
| Pour définir un nom, écrire .const | `width = 40` s'écrit `.const width = 40` |
| Une espace manque avant l'opérande | écrire `lda #1` au lieu de `lda#1` |
| un commentaire commence par //, « ; » sépare deux instructions | le commentaire a été écrit après un `;` |
| Ligne incomplète : une valeur manque | un opérateur ou une virgule sans rien derrière |
| Texte non fermé, Commentaire non fermé | le `"` ou le `*/` final manque |
| n'est pas géré par KernalKompiler | la directive n'existe que dans KickAss : voir [Ce qui manque](#missing) |

## Noms {#errors-names}

| Message | Cause et remède |
|---|---|
| Symbole inconnu | le nom n'est pas défini, ou ses majuscules diffèrent |
| Symbole inconnu « a » : pour l'accumulateur, écrire l'instruction seule | écrire `asl` au lieu de `asl a` |
| est déjà défini | deux labels portent le même nom ; le message donne la place du premier |
| La constante est utilisée avant sa définition | remonter le `.const` |
| est défini à partir de lui-même | deux définitions s'attendent l'une l'autre |
| Cette valeur ne doit utiliser que des noms définis plus haut | une adresse ou une taille (`* =`, `.align`, `.fill`) ne peut pas dépendre de la suite |

## Valeurs et adresses {#errors-values}

| Message | Cause et remède |
|---|---|
| Valeur hors limites | la valeur ne tient pas dans sa place : voir [Valeurs permises](#ranges) |
| attend un opérande, ne prend pas d'opérande | `lda` seul, ou `inx` suivi de quelque chose |
| n'a pas ce mode d'adressage | l'instruction existe, mais pas sous cette forme : voir [Modes d'adressage](#addressing-modes) |
| n'accepte ici qu'une adresse de page zéro | cette forme n'existe qu'au-dessous de $100 |
| Branchement trop loin | la cible est à plus de 127 octets : voir [Branchements](#branches) |
| Le code placé en … chevauche le bloc … | deux `* =` partagent des adresses : en déplacer un |
| Le programme dépasse $FFFF | la fin de la mémoire est atteinte |
| Le programme est vide | aucune instruction ni donnée dans le fichier principal |

## Préprocesseur {#errors-preprocessor}

| Message | Cause et remède |
|---|---|
| #endif sans #if, #else sans #if, #elif sans #if | une directive isolée : il manque un `#if` au-dessus, ou il est dans un autre fichier |
| #if sans #endif dans ce fichier | il manque le `#endif` ; un `#if` se termine dans son propre fichier |
| #else après #else, #elif après #else | `#else` est la dernière branche d'un `#if` |
| Il manque une condition après #if | écrire un symbole : `#if NTSC` |
| Nom de symbole du préprocesseur attendu | une condition n'est faite que de noms, de `!`, `&&`, `\|\|` et de parenthèses |
| doit être en début de ligne | une directive ne peut pas suivre un label ou une instruction |
| Écrire la directive du préprocesseur sans espace après « # » | écrire `#if` au lieu de `# if` |
| Directive du préprocesseur inconnue | faute de frappe, vérifiée aussi dans les lignes écartées |

## La compilation réussit, mais rien ne marche {#errors-runtime}

L'assembleur vérifie l'écriture, pas l'intention. Les causes les plus fréquentes :

- un `#` oublié : `lda 0` lit l'adresse 0 ;
- une routine sans `rts` : le processeur continue et exécute ce qui suit, données comprises ;
- un `#import` au milieu du code : son contenu est exécuté au passage ;
- le mauvais [encodage](#encoding) pour un texte ;
- un saut par une adresse en fin de page : `jmp ($12ff)` lit son second octet en $1200. C'est un défaut du processeur.

Relire le programme instruction par instruction, en notant la valeur de A, X et Y à chaque ligne, suffit souvent à trouver la cause.
