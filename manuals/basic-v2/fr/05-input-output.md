# Entrées, sorties et fichiers {#input-output}

Le BASIC lit et écrit par l'intermédiaire du Kernal, qui désigne chaque périphérique par un **numéro d'unité**. L'écran et le clavier sont utilisés par défaut ; les autres périphériques s'atteignent par des fichiers logiques numérotés.

## Affichage à l'écran {#printing}

[PRINT](#print) (abrégé `?`) écrit une liste d'expressions. Les séparateurs règlent la mise en page :

- `;` ou rien : la valeur suivante est collée à la précédente.
- `,` : le curseur passe à la zone suivante de 10 colonnes.
- Un `;` ou une `,` en fin d'instruction maintient le curseur sur la même ligne ; sinon un retour à la ligne suit.

Les nombres s'affichent précédés d'un espace (ou d'un signe moins) et suivis d'un espace : `PRINT 1;2` affiche ` 1  2`. Les chaînes s'affichent telles quelles, et les codes de contrôle qu'elles contiennent agissent : `PRINT CHR$(147)` efface l'écran, `CHR$(5)` choisit le blanc, `CHR$(18)` active la vidéo inverse.

[TAB(](#tab) déplace le curseur à une colonne donnée, [SPC(](#spc) saute des colonnes et [POS](#pos) indique la colonne courante. Le curseur peut aussi être placé directement en affichant des codes de curseur ou, pour un usage avancé, par la routine PLOT du Kernal appelée avec [SYS](#sys).

## Saisie au clavier {#keyboard-input}

[INPUT](#input) affiche une invite, attend une ligne tapée par l'utilisateur et l'affecte à une ou plusieurs variables :

```basic
10 INPUT "NAME";N$
20 INPUT "X,Y";X,Y
```

Un point d'interrogation et un espace s'ajoutent après l'invite. Plusieurs valeurs se séparent par des virgules à la saisie. [GET](#get) lit une touche sans attendre et renvoie une chaîne vide si aucune touche n'est enfoncée ; c'est l'outil des boucles clavier et des jeux :

```basic
10 GET K$:IF K$="" THEN 10
20 PRINT ASC(K$)
```

INPUT ne peut lire ni virgule ni deux-points dans une chaîne, sauf si l'utilisateur la tape entre guillemets ; GET n'a pas cette limite.

## Périphériques {#devices}

| Numéro | Périphérique |
|---|---|
| 0 | clavier |
| 1 | lecteur de cassettes (Datassette) |
| 2 | interface RS-232 (port utilisateur) |
| 3 | écran |
| 4, 5 | imprimantes sur le bus série |
| 6, 7 | traceurs et autres périphériques série |
| 8 à 11 | lecteurs de disquettes (8 est le plus courant) |

Les unités 0 à 3 sont intégrées à l'ordinateur ou branchées directement ; les unités à partir de 4 sont sur le bus série.

## Fichiers logiques {#logical-files}

[OPEN](#open) associe un **numéro de fichier logique** (1 à 255) à une unité, une adresse secondaire et un nom facultatif :

```basic
10 OPEN 1,8,2,"SCORES,S,W"
20 PRINT#1,"ALICE":PRINT#1,1200
30 CLOSE 1
```

`PRINT#`, `INPUT#` et `GET#` fonctionnent alors comme PRINT, INPUT et GET sur ce fichier. [CLOSE](#close) termine le fichier ; sur disquette, un fichier en écriture non fermé reste endommagé. Dix fichiers au plus peuvent être ouverts en même temps (`?TOO MANY FILES ERROR`).

[CMD](#cmd) redirige la sortie de PRINT et de LIST vers un fichier ouvert, par exemple pour lister un programme sur l'imprimante :

```basic
OPEN 4,4:CMD 4:LIST
PRINT#4:CLOSE 4
```

Le `PRINT#` avant CLOSE envoie un dernier retour chariot et libère le périphérique.

Après chaque opération sur fichier, la variable réservée `ST` indique si la fin du fichier est atteinte (valeur 64) ou si une erreur s'est produite.

## Chargement et sauvegarde {#loading-and-saving}

[SAVE](#save) enregistre le programme en mémoire, [LOAD](#load) le relit et [VERIFY](#verify) compare le fichier enregistré avec la mémoire :

```basic
SAVE "GAME",8
LOAD "GAME",8
VERIFY "GAME",8
LOAD "$",8
```

Sans numéro d'unité, la cassette (unité 1) est utilisée. `LOAD "$",8` charge le répertoire de la disquette comme un programme, que LIST affiche ensuite (il remplace le programme en mémoire). `LOAD "*",8` charge le premier fichier, ou le dernier utilisé.

Un LOAD exécuté dans un programme en cours charge le nouveau programme et le lance depuis sa première ligne en conservant les variables : c'est ainsi que l'on enchaîne des programmes. Le nouveau programme ne doit pas être plus long que celui qui l'a chargé, car les variables restent après la fin de l'ancien programme.

## Adresses secondaires {#secondary-addresses}

L'adresse secondaire indique au périphérique ce qu'il doit faire du fichier.

| Unité | Adresse secondaire | Signification |
|---|---|---|
| cassette | 0 | lecture |
| cassette | 1 | écriture |
| cassette | 2 | écriture suivie d'une marque de fin de bande |
| disquette | 0 | LOAD (lecture d'un programme) |
| disquette | 1 | SAVE (écriture d'un programme) |
| disquette | 2 à 14 | canaux de données des fichiers séquentiels ou relatifs |
| disquette | 15 | canal de commande et d'erreur |
| imprimante | 0 / 7 | majuscules-graphiques / minuscules-majuscules |

Pour [LOAD](#load), l'adresse secondaire a un sens particulier : `LOAD "NAME",8` charge au début de la mémoire BASIC (le programme est translaté), tandis que `LOAD "NAME",8,1` charge à l'adresse inscrite dans les deux premiers octets du fichier, ce qui est l'usage pour charger du code machine ou des graphismes.

## Canal de commande des disquettes {#disk-commands}

Le canal 15 d'un lecteur de disquettes reçoit les commandes du DOS et renvoie l'état du lecteur :

```basic
10 OPEN 15,8,15
20 INPUT#15,E,E$,T,S
30 PRINT E;E$;T;S
40 CLOSE 15
```

L'état se compose d'un numéro d'erreur (0 = OK), d'un message, d'une piste et d'un secteur. Les commandes s'envoient sous forme de chaînes : `OPEN 15,8,15,"S:OLD"` efface un fichier, `PRINT#15,"R:NEW=OLD"` en renomme un, `"N:NAME,ID"` formate une disquette, `"I"` initialise le lecteur. Le détail de ces commandes relève du manuel du lecteur.
