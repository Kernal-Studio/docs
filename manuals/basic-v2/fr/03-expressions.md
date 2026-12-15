# Expressions et opérateurs {#expressions}

Une expression combine des constantes, des variables, des appels de fonctions et des opérateurs : `A*2+1`, `LEFT$(N$,3)+"!"`, `X>0 AND Y>0`. Les expressions numériques et les expressions de chaîne ne se mélangent pas : `"A"+1` provoque `?TYPE MISMATCH ERROR`.

## Arithmétique {#arithmetic}

| Opérateur | Rôle | Exemple |
|---|---|---|
| `+` | addition (ou concaténation de chaînes) | `A+B`, `A$+B$` |
| `-` | soustraction, ou changement de signe | `A-B`, `-A` |
| `*` | multiplication | `A*B` |
| `/` | division | `A/B` |
| `^` | puissance | `A^2`, `2^0.5` |

Une division par zéro provoque `?DIVISION BY ZERO ERROR` ; un résultat trop grand pour le format flottant provoque `?OVERFLOW ERROR`. Les calculs se font avec environ 9 chiffres significatifs, d'où de petites erreurs d'arrondi : un résultat comme `0.1*3` peut différer de `0.3` sur son dernier chiffre binaire. Comparer des valeurs flottantes avec une tolérance est plus sûr qu'avec `=`.

## Priorité des opérateurs {#precedence}

Les opérateurs s'appliquent de la priorité la plus haute à la plus basse ; à priorité égale, de gauche à droite. Les parenthèses modifient cet ordre.

| Priorité | Opérateurs |
|---|---|
| 1 (la plus haute) | `^` |
| 2 | `-` unaire (changement de signe) |
| 3 | `*` `/` |
| 4 | `+` `-` |
| 5 | `=` `<>` `<` `>` `<=` `>=` |
| 6 | `NOT` |
| 7 | `AND` |
| 8 (la plus basse) | `OR` |

Deux conséquences sont à retenir : `-2^2` vaut -4 (la puissance est calculée d'abord), et `NOT A=B` signifie `NOT (A=B)`.

## Comparaisons {#comparisons}

Une comparaison est elle-même une expression numérique : elle vaut **-1** si elle est vraie et **0** si elle est fausse. [IF](#if) considère toute valeur non nulle comme vraie.

```basic
PRINT 3>2, 3<2
-1         0
```

Cela permet des calculs sans IF : `X=X-(X<39)` ajoute 1 à X tant que X est inférieur à 39. Les opérateurs `<>`, `<=` et `>=` peuvent aussi s'écrire `><`, `=<` et `=>`.

Les chaînes se comparent caractère par caractère, selon leur code PETSCII ; une chaîne plus courte qui est le début d'une plus longue est la plus petite : `"AB"<"ABC"` est vrai.

## Opérateurs logiques {#logical-operators}

[AND](#and), [OR](#or) et [NOT](#not) agissent **bit à bit sur des entiers signés de 16 bits**. Leurs opérandes sont d'abord convertis en entiers compris entre -32768 et 32767 (sinon `?ILLEGAL QUANTITY ERROR`).

Comme vrai vaut -1 (tous les bits à 1) et faux vaut 0, ils combinent aussi des conditions : `IF A>0 AND A<10 THEN …`. Avec d'autres valeurs, ce sont des masques de bits :

```basic
PRINT 12 AND 10, 12 OR 3, NOT 0
 8         15       -1
```

`NOT X` vaut `-X-1`. Pour tester ou modifier un bit d'une case mémoire : `IF PEEK(56320) AND 16 THEN …`, `POKE 53265,PEEK(53265) OR 8`. Le BASIC V2 n'a pas d'opérateur XOR ; [WAIT](#wait) est la seule instruction comportant un ou exclusif.

## Fonctions {#functions-overview}

Les fonctions renvoient une valeur et prennent leur argument entre parenthèses.

| Groupe | Fonctions |
|---|---|
| Numériques | [ABS](#abs), [INT](#int), [SGN](#sgn), [SQR](#sqr), [EXP](#exp), [LOG](#log), [RND](#rnd) |
| Trigonométrie (radians) | [SIN](#sin), [COS](#cos), [TAN](#tan), [ATN](#atn) |
| Chaînes | [LEN](#len), [LEFT$](#left), [RIGHT$](#right), [MID$](#mid), [STR$](#str), [VAL](#val), [ASC](#asc), [CHR$](#chr) |
| Système | [PEEK](#peek), [FRE](#fre), [POS](#pos), [USR](#usr) |
| Dans PRINT seulement | [TAB(](#tab), [SPC(](#spc) |

La constante [π](#π) (SHIFT+↑) vaut 3.14159265. Un programme peut définir ses propres fonctions numériques d'une ligne avec [DEF](#def) et les appeler avec [FN](#fn).
