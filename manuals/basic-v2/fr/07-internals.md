# Stockage des programmes et limites {#internals}

Connaître la façon dont le BASIC range un programme aide à comprendre certains de ses comportements, et c'est indispensable pour produire ou analyser des fichiers `.prg` hors du C64.

## Tokens {#tokens}

À la saisie d'une ligne, le BASIC remplace chaque mot-clé par un octet unique, son **token**, compris entre $80 et $CB (128 à 203) ; la constante π est codée $FF. Tout le reste (nombres, noms de variables, ponctuation, espaces) est conservé en texte PETSCII. Chaque page de mot-clé indique son token.

| Plage | Contenu |
|---|---|
| $80–$A2 | instructions, de END à NEW |
| $A3–$A9 | mots employés à l'intérieur des instructions : TAB(, TO, FN, SPC(, THEN, NOT, STEP |
| $AA–$B3 | opérateurs `+ - * / ^ AND OR > = <` |
| $B4–$CA | fonctions, de SGN à MID$ |
| $CB | GO (permet `GO TO`) |

Rien n'est converti entre guillemets, ni après [REM](#rem) jusqu'à la fin de la ligne, ni dans une instruction [DATA](#data) jusqu'au deux-points suivant hors guillemets. Les espaces sont conservés tels que tapés : les supprimer économise de la mémoire et accélère un peu le programme. Les nombres sont stockés en texte et reconvertis à chaque exécution : une constante très utilisée est donc plus rapide dans une variable.

L'analyseur reconnaît les mots-clés dès qu'il les rencontre, sans tenir compte des limites de mots : d'où l'impossibilité d'un nom de variable contenant un mot-clé, et le fonctionnement des abréviations.

## Format d'un programme {#program-format}

Un programme est une chaîne de lignes rangée à partir du début de la mémoire BASIC (2049). Chaque ligne se compose de :

| Octets | Contenu |
|---|---|
| 2 | adresse de la ligne suivante (poids faible, poids fort) |
| 2 | numéro de ligne (poids faible, poids fort) |
| n | texte de la ligne, converti en tokens |
| 1 | 0, fin de ligne |

Le programme se termine par un chaînage de deux octets nuls. Par exemple, `10 PRINT "HI"` en 2049 est stocké ainsi :

```text
0C 08  0A 00  99 20 22 48 49 22  00   00 00
lien   10     PRINT " H  I  "    fin  fin du programme
```

Un fichier `.prg` enregistré sur disquette ou cassette ajoute deux octets en tête : l'adresse de chargement (en général $01 $08). Après un LOAD, le BASIC recalcule les chaînages : un programme chargé à une autre adresse fonctionne donc toujours.

## Limites {#limits}

| Élément | Limite |
|---|---|
| numéro de ligne | 0 à 63999 |
| ligne saisie | 80 caractères (deux lignes d'écran) |
| chaîne | 255 caractères |
| entier | -32768 à 32767 |
| virgule flottante | environ 9 chiffres, jusqu'à ±1,7E38 |
| caractères significatifs d'un nom | 2 (plus `%` ou `$`) |
| fichiers ouverts | 10 |
| dimensions d'un tableau | 255, taille limitée par la mémoire |
| taille par défaut d'un tableau | indices 0 à 10 |
| imbrication FOR / GOSUB | limitée par la pile du processeur |

Une expression de chaîne qui demande trop de chaînes intermédiaires à la fois provoque `?FORMULA TOO COMPLEX ERROR`. Des parenthèses, des boucles FOR ou des appels GOSUB trop imbriqués remplissent la pile et provoquent `?OUT OF MEMORY ERROR`.
