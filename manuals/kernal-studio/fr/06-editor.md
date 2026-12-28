# L’éditeur de code {#editor}

L’éditeur colore l’assembleur, le BASIC V2, le BASIC 7.0 (C128) et le BASIC 3.5 (C16 et Plus/4). La marge montre les numéros de ligne, les points d’arrêt, la ligne sur le point d’être exécutée, les lignes modifiées depuis le dernier commit et les [erreurs de la dernière compilation](#build-errors).

## Replier le code {#folding}

Les flèches de la marge replient les blocs. En assembleur, les lignes en retrait sous une étiquette forment un bloc. Une région rassemble les lignes voulues, sous un nom libre :

```asm
//region Manette dans le port 2
move_ship:
    lda $dc00
    rts
//endregion
```

Dans un projet 64tass, les marqueurs sont `;region` et `;endregion`, et les paires de directives, comme `.proc` et `.pend`, font aussi des blocs. Dans un projet ACME, les marqueurs sont les mêmes, et les accolades font aussi des blocs.

![Un source dont tous les blocs sont repliés](images/folding.png)

F4 replie ou déplie le bloc du curseur, Maj+F4 replie tout, Ctrl+F4 déplie tout.

## Complétion {#completion}

Une liste s’ouvre sous le mot en cours de frappe. Elle propose ce qui convient à cet endroit : instructions et directives, étiquettes, constantes, macros et fonctions de tout le projet, ou mots-clés BASIC de l’ordinateur du projet.

![Les noms du projet qui contiennent « title »](images/completion.png)

Rien n’est choisi au départ : Entrée et Tab gardent leur effet habituel. La flèche du bas entre dans la liste, Entrée ou Tab insère le mot choisi, Échap ferme la liste. Un clic insère aussi un mot.

**Ctrl+Maj+Espace** ouvre la liste à tout moment, avec le premier mot déjà choisi. Pour ne l’avoir qu’à la demande, décocher **Proposer des mots pendant la frappe** dans **Fichier ▸ Paramètres… ▸ Éditeur**.

## Aide au survol {#hover-help}

Laisser le pointeur sur une instruction : son action, ses drapeaux, ses modes d’adressage, ses tailles et ses cycles s’affichent. Le mode utilisé sur la ligne est mis en évidence. Les directives ont aussi leur aide. **F1** ouvre la page du mot sous le curseur.

![L’aide de STA](images/hover-help.png)

Cette aide vient des manuels : voir [Obtenir les manuels](#get-manuals).

## Rechercher et remplacer {#find-replace}

Ctrl+F cherche dans le fichier, Ctrl+H remplace. F3 et Maj+F3 vont au résultat suivant et au précédent. **Aa** respecte la casse, **Mot** ne trouve que les mots entiers.

Ctrl+Maj+F et Ctrl+Maj+H font de même dans tout le projet. Avant de remplacer, chaque ligne est montrée telle qu’elle sera : décocher les lignes ou les fichiers à laisser tels quels.

![Remplacer dans tout le projet](images/project-search.png)

## Se déplacer {#navigation}

| Touches | Destination |
|---|---|
| F2 ou Ctrl+clic | la définition d’une étiquette, d’une constante, d’une macro, un fichier importé, ou la ligne BASIC citée par GOTO ou GOSUB |
| Alt+Gauche | l’endroit d’avant le saut |
| Ctrl+G | une ligne, ou `ligne:colonne` |
| Ctrl+Maj+clic | l’adresse ou le nom, dans le panneau Mémoire |

## Indentation {#indentation}

Une nouvelle ligne commence comme la précédente. Tab et Maj+Tab décalent les lignes sélectionnées. La largeur d’une tabulation et le choix entre tabulations et espaces sont dans **Fichier ▸ Paramètres… ▸ Éditeur**.

**Édition ▸ Commenter ou décommenter les lignes** (Ctrl+Maj+K) met en commentaire les lignes sélectionnées, ou celle du curseur. La même commande les rétablit.
