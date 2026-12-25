# En cas de problème {#troubleshooting}

## La machine ne démarre pas {#problem-roms}

Les ROM manquent ou ne sont pas les bonnes. Ouvrir **Fichier ▸ Paramètres… ▸ Émulateur** et regarder le message sous chaque fichier : voir [Indiquer les ROM](#roms). Un projet C128, C16 ou Plus/4 a besoin des ROM de sa machine.

## Les raccourcis ne marchent plus {#problem-shortcuts}

Le clavier est relié à la machine émulée. Cliquer hors de son écran.

## Les flèches ne déplacent pas le curseur du C64 {#problem-arrows}

Elles contrôlent la manette. Choisir **aucun** dans la liste **Manette** au-dessus de l’écran.

## La manette ne fait rien {#problem-joystick}

Cliquer d’abord sur l’écran. Essayer ensuite l’autre port : la plupart des jeux utilisent le port 2, certains le port 1.

## Il n’y a pas de son {#problem-sound}

Regarder **Son coupé** et **Volume** dans le menu Émulateur, ainsi que le volume de l’ordinateur.

## Un programme ne trouve pas ses fichiers sur la disquette {#problem-disk}

Le lecteur doit être allumé et la disquette insérée : voir [Le lecteur de disquette](#disk-drive). Le lecteur a besoin de sa propre ROM.

## L’aide au survol ne s’affiche pas {#problem-hover}

Les manuels ne sont pas installés : voir [Obtenir les manuels](#get-manuals).

## KickAss est introuvable {#problem-kickass}

Indiquer l’emplacement de `KickAss.jar` dans **Fichier ▸ Paramètres… ▸ Outils ▸ Assembleur**, et celui de Java s’il n’est pas trouvé tout seul. **Vérifier les outils** dit ce qui manque. Sans KickAss, choisir KernalKompiler dans les [paramètres du projet](#project-settings).

## Un programme marche dans VICE mais pas ici {#problem-emulation}

L’émulateur peut se tromper. Merci de le signaler, avec le plus petit programme qui montre la différence.

## Signaler un problème {#report}

Les problèmes se signalent sur `https://github.com/Kernal-Studio/kernal-studio/issues`. Donner le système, la version (**Aide ▸ À propos de Kernal Studio**) et les étapes qui mènent au problème. Ne joindre ni ROM ni programmes soumis au droit d’auteur.
