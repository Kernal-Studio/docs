# Compiler un programme {#building}

**F7** compile le fichier principal. **F5** le compile, puis l’exécute. Les fichiers sont d’abord enregistrés. Le programme est écrit dans le dossier `build` du projet, dans un fichier `.prg`.

## Erreurs et avertissements {#build-errors}

Le panneau **Sortie du compilateur** donne le résultat. Cliquer sur un message pour ouvrir le fichier à cette ligne.

Dans l’éditeur, le mot en cause est souligné et le numéro de sa ligne encadré : en rouge pour une erreur, en orange pour un avertissement. Laisser le pointeur sur l’un ou l’autre pour lire le message. Une marque disparaît dès que sa ligne change ; les autres restent jusqu’à la compilation suivante. Un bloc replié montre les marques de ses lignes cachées.

![Un symbole inconnu, trouvé par l’assembleur](images/build-errors.png)

**Journal de l’assembleur** montre le texte complet écrit par l’assembleur.

## Les assembleurs {#assemblers}

| | KernalKompiler | KickAss | 64tass | ACME |
|---|---|---|---|---|
| Installation | inclus | Java et `KickAss.jar`, à installer séparément | le programme `64tass`, à installer séparément | le programme `acme`, à installer séparément |
| Propose | constantes, étiquettes, données, textes, imports, conditions, opcodes illégaux | la même chose, avec macros, boucles et scripts | macros, boucles, fonctions, sections | macros, boucles, zones, conditions |
| Syntaxe | celle de KickAss | la sienne | celle de Turbo Assembler | la sienne |

Ce que KernalKompiler accepte est aussi valable pour KickAss : un projet peut commencer avec le premier et passer au second sans être réécrit. Le [manuel de KernalKompiler](kernalkompiler#introduction) décrit tout le langage.

Pour utiliser KickAss, indiquer l’emplacement de `KickAss.jar` dans **Fichier ▸ Paramètres… ▸ Outils ▸ Assembleur**, puis le choisir dans les [paramètres du projet](#project-settings).

## 64tass {#tass}

Une fois 64tass installé, le choisir à la création du projet ou dans les [paramètres du projet](#project-settings). Si le système ne le trouve pas, indiquer son emplacement dans **Fichier ▸ Paramètres… ▸ Outils ▸ Assembleur** ; **Vérifier les outils** montre sa version. La version 1.60 est recommandée.

Les fichiers `.asm` du projet sont alors lus dans sa syntaxe : couleurs, repli, complétion, aide, définitions et exports des éditeurs. Les sources déjà écrits ne sont pas traduits.

```64tass
        .if NTSC
speed   .byte 60
        .else
speed   .byte 50
        .fi
```

- Les noms `PAL`, `NTSC`, `C64`, `C128`, `C16`, `PLUS4` et `TED` sont vrais ou faux, selon le projet. Un source qui définit lui-même l’un d’eux ne se compile pas : retirer sa ligne.
- **Distinguer majuscules et minuscules dans les noms**, dans les paramètres du projet, fait de `Loop` et `LOOP` deux noms. Les instructions et les directives doivent alors être en minuscules.
- Pour s’arrêter dans une macro, poser le point d’arrêt à l’intérieur : la ligne qui l’appelle ne contient pas de code à elle.

Les [directives de 64tass](64tass-directives#home) sont décrites dans leur propre manuel.

## ACME {#acme}

Une fois ACME installé, le choisir à la création du projet ou dans les [paramètres du projet](#project-settings). Si le système ne le trouve pas, indiquer son emplacement dans **Fichier ▸ Paramètres… ▸ Outils ▸ Assembleur** ; **Vérifier les outils** montre sa version. La version 0.97 est recommandée.

Les fichiers `.a` et `.asm` du projet sont alors lus dans sa syntaxe : couleurs, repli, complétion, aide, définitions et exports des éditeurs. Les sources déjà écrits ne sont pas traduits.

```acme
!ifdef NTSC {
speed   !byte 60
} else {
speed   !byte 50
}
```

- `PAL` ou `NTSC`, et le nom de l’ordinateur (`C64`, `C128`, `C16`, `PLUS4`, `TED`), sont définis selon le projet ; les autres n’existent pas. Les tester avec `!ifdef`, pas avec `!if`.
- Le projet choisit le nom et le format du programme : une ligne `!to` est sans effet.
- Chaque chemin part du dossier du fichier principal, même dans un source d’un autre dossier.
- Un source ancien est refusé, ou donne d’autres octets ? Dans les paramètres du projet, choisir sous **Sources écrits pour** la version d’ACME pour laquelle il a été écrit.
- Pour s’arrêter dans une macro, poser le point d’arrêt à l’intérieur : la ligne qui l’appelle ne contient pas de code à elle. Dans une boucle, le poser sur la ligne de l’accolade fermante, qui porte tout le code de la boucle.
- Dans un bloc `!pseudopc`, les points d’arrêt suivent l’adresse où le code tourne. Si cette adresse utilise un nom local, comme `.ici`, ils n’y sont pas possibles, et un avertissement le dit.
- Le débogueur connaît les noms globaux, pas les noms locaux (`.nom`, `@nom`).
- ACME donne la ligne d’une erreur, pas l’endroit dans la ligne.

Les [pseudo-opcodes d’ACME](acme-directives#home) sont décrits dans leur propre manuel.

## Utiliser les dessins et la musique {#using-assets}

Les éditeurs de sprites, de fontes, d’images et de musique écrivent un source à côté du dessin. L’importer à l’endroit où ses données doivent aller :

```asm
* = $3000 "Sprites"
#import "assets/ship.sprites.asm"
```

Le bouton **Copier la ligne d’import** de ces éditeurs donne la ligne à coller, dans la syntaxe de l’assembleur du projet.

## Le BASIC {#building-basic}

Un programme BASIC se saisit comme du texte, une ligne numérotée après l’autre. Les codes de contrôle ont des noms lisibles : `{CLR}`, `{DOWN}`, `{F1}`. Le dialecte est celui de l’ordinateur du projet : V2, 7.0 ou 3.5.

Le programme est vérifié avant son exécution : syntaxe, types, lignes manquantes, nombres hors limites, et pièges comme un mot-clé caché dans le nom d’une variable.

![Le nom SCORE contient le mot-clé OR](images/basic-check.png)

Le [manuel du BASIC V2](basic-v2#introduction) décrit le langage.

## Distribuer un programme {#distributing}

Le fichier PRG fonctionne sur n’importe quel émulateur. Dans les paramètres du projet, les cases de **Créer aussi, à côté du PRG** ajoutent à chaque compilation :

| Fichier | Machines | Sur la machine |
|---|---|---|
| Disquette (D64) | toutes | `LOAD"*",8,1` puis `RUN` |
| Cassette (TAP) | toutes | `LOAD` puis `RUN` |
| Cartouche (CRT) | C64 | démarre toute seule |

La Sortie du compilateur rappelle les commandes à saisir. Quand un fichier ne peut pas être créé, un avertissement dit pourquoi, et le programme est compilé malgré tout.
