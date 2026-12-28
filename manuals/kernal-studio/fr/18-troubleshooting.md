# En cas de problème {#troubleshooting}

## La machine ne démarre pas {#problem-roms}

Les ROM manquent ou ne sont pas les bonnes. Ouvrir **Fichier ▸ Paramètres… ▸ Émulateur** et regarder le message sous chaque fichier : voir [Indiquer les ROM](#roms). Un projet C128, C16 ou Plus/4 a besoin des ROM de sa machine.

## Les raccourcis ne marchent plus {#problem-shortcuts}

Le clavier est relié à la machine émulée. Cliquer hors de son écran.

## Les flèches ne déplacent pas le curseur du C64 {#problem-arrows}

Elles le déplacent quand le BASIC attend une ligne. Pendant qu’un programme tourne, elles contrôlent la manette : choisir **aucun** dans la liste **Manette** au-dessus de l’écran.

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

## 64tass est introuvable {#problem-tass}

L’installer, puis indiquer son emplacement dans **Fichier ▸ Paramètres… ▸ Outils ▸ Assembleur** si le système ne le trouve pas tout seul.

## ACME est introuvable {#problem-acme}

L’installer, puis indiquer son emplacement dans **Fichier ▸ Paramètres… ▸ Outils ▸ Assembleur** si le système ne le trouve pas de lui-même.

## Un programme marche dans VICE mais pas ici {#problem-emulation}

L’émulateur peut se tromper. Merci de le signaler, avec le plus petit programme qui montre la différence.

## Kernal Studio s’est arrêté tout seul {#problem-crash}

Les modifications non enregistrées sont mises de côté toutes les deux secondes. Après un plantage ou une coupure de courant, elles sont proposées à la prochaine ouverture du projet :

| Choix | Effet |
|---|---|
| **Restaurer** | Ouvre les fichiers avec leurs modifications, pas encore enregistrées. Ctrl+Z revient au fichier du disque |
| **Abandonner les modifications** | Les oublie définitivement |
| **Plus tard** | Redemande à la prochaine ouverture du projet |

Si un fichier a changé sur le disque entre-temps, une barre demande quelle version garder : voir [Fichiers modifiés par un autre programme](#changed-files).

Un plantage laisse aussi un rapport. **Copier le dernier rapport de plantage**, dans **Aide ▸ À propos de Kernal Studio**, le copie pour le coller dans un message. Rien n’est envoyé tout seul.

## L’émulateur s’est arrêté à cause d’une erreur interne {#problem-emulator-crash}

Seul l’émulateur a planté : une barre sous la barre d’outils le signale, et les fichiers peuvent encore être modifiés et enregistrés. Les panneaux gardent le dernier état de la machine.

| Bouton | Effet |
|---|---|
| **Démarrer une nouvelle machine** | Une machine arrêtée, avec les mêmes réglages et points d’arrêt. Le programme en mémoire, la disquette, la cassette et la cartouche sont perdus, avec leurs modifications non enregistrées |
| **Copier le dernier rapport de plantage** | Copie le rapport, pour le coller dans un message |

Sans projet, les [emplacements rapides](#quick-slots) sont perdus aussi.

## Signaler un problème {#report}

Les problèmes se signalent sur `https://github.com/Kernal-Studio/kernal-studio/issues`. Donner le système, la version (**Aide ▸ À propos de Kernal Studio**), les étapes qui mènent au problème et, après un plantage, son [rapport](#problem-crash). Ne joindre ni ROM ni programmes soumis au droit d’auteur.
