# Variables et types {#variables-and-types}

Le BASIC V2 connaît trois sortes de valeurs : les nombres en virgule flottante, les entiers et les chaînes. Le type d'une variable est donné par le dernier caractère de son nom. Les variables n'ont pas besoin d'être déclarées : une variable jamais affectée vaut 0 (ou la chaîne vide).

| Type | Suffixe | Exemple | Plage |
|---|---|---|---|
| Virgule flottante | aucun | `A`, `XY` | environ ±2,9E-39 à ±1,7E38, 9 chiffres significatifs |
| Entier | `%` | `N%` | -32768 à 32767 |
| Chaîne | `$` | `NA$` | 0 à 255 caractères |

## Nombres {#numbers}

Tous les calculs se font en virgule flottante, sur 5 octets (exposant de 8 bits, mantisse de 32 bits). Les nombres s'écrivent avec un point décimal ou en notation scientifique : `3.5`, `.25`, `1E6`, `-2.5E-3`. Les résultats très grands ou très petits s'affichent en notation scientifique (`1E+10`).

Les variables entières (`%`) sont converties en virgule flottante pour chaque calcul, puis reconverties au stockage : elles ne sont pas plus rapides. Leur intérêt est la mémoire : un tableau d'entiers occupe 2 octets par élément au lieu de 5. Affecter à une variable entière une valeur hors de -32768…32767 provoque `?ILLEGAL QUANTITY ERROR` ; la partie décimale est abandonnée.

Le BASIC V2 n'a ni notation hexadécimale ni notation binaire : les adresses s'écrivent en décimal (`POKE 53280,0`).

## Noms de variables {#variable-names}

Un nom commence par une lettre, suivie de lettres ou de chiffres, puis du suffixe facultatif `%` ou `$`. Seuls les **deux premiers caractères** comptent : `COUNT` et `CO` désignent la même variable. Les noms plus longs sont permis et rendent les programmes plus lisibles, mais ils masquent les collisions (`SCORE` et `SCREEN` sont tous deux `SC`).

Un nom ne doit contenir aucun mot-clé, même en son milieu : `TOTAL` contient `TO` et provoque `?SYNTAX ERROR`, `FORM` contient `FOR`. Les trois types sont indépendants : `A`, `A%` et `A$` sont trois variables différentes.

## Chaînes {#strings}

Une chaîne constante s'écrit entre guillemets droits : `"HELLO"`. Les chaînes se concatènent avec `+` :

```basic
10 N$="COMMODORE":M$=N$+" 64"
20 PRINT M$;LEN(M$)
```

[LEFT$](#left), [RIGHT$](#right) et [MID$](#mid) extraient des morceaux, [LEN](#len) donne la longueur, [STR$](#str) et [VAL](#val) convertissent entre nombres et chaînes, [ASC](#asc) et [CHR$](#chr) entre caractères et codes PETSCII. Une chaîne peut contenir tout code de 0 à 255, y compris les codes de couleur et de déplacement du curseur ; le guillemet lui-même s'obtient par `CHR$(34)`.

Les chaînes sont rangées en haut de la mémoire BASIC. Quand cet espace est plein, le BASIC regroupe les chaînes encore utilisées (*ramasse-miettes*), ce qui peut figer un programme plusieurs secondes lorsqu'il existe beaucoup de chaînes. [FRE](#fre) force ce regroupement.

## Tableaux {#arrays}

Un tableau se déclare avec [DIM](#dim), en donnant l'indice le plus élevé de chaque dimension. Les indices commencent à 0 : `DIM A(10)` crée donc 11 éléments :

```basic
10 DIM T(10),G$(5,5),C%(99)
20 FOR I=0 TO 10:T(I)=I*I:NEXT
```

Un tableau utilisé sans DIM est créé automatiquement avec les indices 0 à 10 dans chaque dimension. Un tableau ne se dimensionne qu'une fois : un second DIM provoque `?REDIM'D ARRAY ERROR` (jusqu'au prochain [CLR](#clr) ou [RUN](#run)). Un indice hors de la plage déclarée provoque `?BAD SUBSCRIPT ERROR`. Le tableau `A()` et la variable simple `A` sont distincts.

## Variables réservées {#reserved-variables}

Trois noms sont réservés par le système et ne peuvent pas servir de variables ordinaires :

- **ST** : état de la dernière opération d'entrée-sortie (0 = aucun problème ; 64 = fin de fichier ; les autres bits signalent des erreurs ou un dépassement de délai). À lire juste après chaque `GET#` ou `INPUT#` sur un fichier.
- **TI** : l'horloge interne, qui compte les soixantièmes de seconde depuis la mise sous tension (lecture seule).
- **TI$** : la même horloge sous forme d'une chaîne de 6 caractères `HHMMSS`. L'affecter règle l'heure : `TI$="120000"`.

L'horloge est entretenue par une interruption et prend du retard pendant les opérations sur cassette et disquette. Les noms commençant par `ST` ou `TI` (`STOP`, `TIME`) entrent en conflit avec ces variables ou avec des mots-clés et sont à éviter.
