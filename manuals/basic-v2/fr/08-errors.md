# Messages d'erreur {#errors}

Lorsqu'il rencontre un problème, le BASIC arrête le programme et affiche un message de la forme `?NOM ERROR IN ligne` (sans `IN ligne` en mode direct), puis `READY.`. Les variables sont conservées et leurs valeurs peuvent être examinées ; [CONT](#cont) ne peut pas reprendre après une erreur.

## Table des erreurs {#error-table}

| Message | Signification |
|---|---|
| `?BAD SUBSCRIPT` | indice de tableau hors de la plage déclarée, ou nombre de dimensions incorrect |
| `BREAK IN ligne` | pas une erreur : programme arrêté par RUN/STOP ou [STOP](#stop) |
| `?CAN'T CONTINUE` | [CONT](#cont) employé après une erreur, après une modification du programme ou sans programme arrêté |
| `?DEVICE NOT PRESENT` | le périphérique n'a pas répondu sur le bus série |
| `?DIVISION BY ZERO` | division par 0 |
| `?EXTRA IGNORED` | pas une erreur : INPUT a reçu plus de valeurs que de variables (voir plus bas) |
| `?FILE DATA` | `INPUT#` a lu une chaîne là où un nombre était attendu |
| `?FILE NOT FOUND` | le fichier nommé n'existe pas sur la disquette ou la cassette |
| `?FILE NOT OPEN` | opération sur un numéro de fichier logique non ouvert |
| `?FILE OPEN` | OPEN avec un numéro de fichier logique déjà utilisé |
| `?FORMULA TOO COMPLEX` | expression de chaîne demandant trop de chaînes intermédiaires |
| `?ILLEGAL DEVICE NUMBER` | opération impossible sur cette unité (par exemple LOAD depuis l'écran) |
| `?ILLEGAL DIRECT` | instruction permise seulement dans un programme (INPUT, GET, DEF) |
| `?ILLEGAL QUANTITY` | argument hors limites (valeur de POKE supérieure à 255, SQR d'un négatif, CHR$ au-delà de 255…) |
| `?LOAD` | erreur pendant un chargement (en général une cassette défectueuse) |
| `?MISSING FILE NAME` | un nom de fichier est obligatoire (opérations sur disquette) |
| `?NEXT WITHOUT FOR` | NEXT sans boucle FOR ouverte correspondante |
| `?NOT INPUT FILE` | lecture dans un fichier ouvert en écriture |
| `?NOT OUTPUT FILE` | écriture dans un fichier ouvert en lecture |
| `?OUT OF DATA` | READ ne trouve plus d'élément DATA |
| `?OUT OF MEMORY` | programme et variables remplissent la mémoire, ou trop de FOR, GOSUB ou parenthèses imbriqués |
| `?OVERFLOW` | nombre supérieur à environ 1,7E38 |
| `?REDIM'D ARRAY` | DIM d'un tableau qui existe déjà (peut-être créé automatiquement) |
| `?RETURN WITHOUT GOSUB` | RETURN sans GOSUB en attente |
| `?STRING TOO LONG` | chaîne de plus de 255 caractères |
| `?SYNTAX` | instruction incomprise : faute de frappe, parenthèse manquante, mot-clé dans un nom… |
| `?TOO MANY FILES` | plus de 10 fichiers ouverts |
| `?TYPE MISMATCH` | nombre donné là où une chaîne est attendue, ou l'inverse |
| `?UNDEF'D FUNCTION` | FN appelé avant l'exécution de son DEF |
| `?UNDEF'D STATEMENT` | GOTO, GOSUB, RUN ou THEN vers une ligne inexistante |
| `?VERIFY` | le fichier diffère du programme en mémoire |

## Messages d'INPUT {#input-messages}

[INPUT](#input) n'arrête pas le programme pour une erreur de saisie ; il affiche un avertissement :

- `?REDO FROM START` : un nombre était attendu et la réponse n'en est pas un. La question est reposée.
- `?EXTRA IGNORED` : plus de valeurs ont été tapées que de variables ; les valeurs en trop sont abandonnées.
- `??` : moins de valeurs ont été tapées que de variables ; INPUT demande les suivantes.

Avec `INPUT#` sur un fichier, une valeur incorrecte provoque plutôt `?FILE DATA ERROR`.
