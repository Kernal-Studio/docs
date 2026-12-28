# Premiers pas {#first-steps}

Du premier lancement à un programme qui tourne, en quatre étapes.

![L’écran d’accueil](images/welcome.png)

## Indiquer les ROM {#roms}

L’émulateur a besoin des ROM de la machine : les programmes que Commodore a placés dans ses puces. Elles sont soumises au droit d’auteur et ne sont pas fournies. Utiliser celles d’une machine possédée.

Ouvrir **Fichier ▸ Paramètres…** (Ctrl+,), puis **Émulateur ▸ ROM du C64**. Choisir chaque fichier avec le bouton **…**. Une ligne verte confirme que la ROM est la bonne ; sinon, un message dit ce qui ne va pas.

![La page des ROM du C64 dans les paramètres](images/settings-roms.png)

| Machine | Page | Fichiers |
|---|---|---|
| C64 | ROM du C64 | KERNAL, BASIC et CHARGEN ; 1541 pour le lecteur de disquette (facultative) |
| C128 | ROM du C128 | celles du C128, pour les projets C128 seulement |
| C16, Plus/4 | ROM du C16 et du Plus/4 | KERNAL et BASIC ; les programmes intégrés et le lecteur 1551 sont facultatifs |

La machine redémarre quand les paramètres sont appliqués.

## Créer un projet {#create-project}

Choisir **Nouveau projet…** sur l’écran d’accueil ou dans le menu Fichier. Donner un nom, le dossier qui le contiendra et le type : **Assembleur** ou **BASIC**.

![La fenêtre de création d’un projet](images/new-project.png)

En assembleur, garder **KernalKompiler**, l’assembleur inclus. [Compiler un programme](#assemblers) explique quand lui préférer KickAss, 64tass ou ACME.

Le projet commence avec un petit programme, prêt à être exécuté.

## Compiler et exécuter {#first-run}

Appuyer sur **F5**. Le programme est compilé, la machine démarre et le programme s’exécute dans le panneau **Écran C64**.

![Star Drift, tout juste compilé et lancé](images/first-run.png)

Cliquer sur l’écran pour donner le clavier au C64. Cliquer ailleurs pour le reprendre. Maj+F8 arrête la machine.

Si la compilation échoue, le panneau **Sortie du compilateur** dit où : cliquer sur un message pour aller à sa ligne.

## Obtenir les manuels {#get-manuals}

Ouvrir **Fichier ▸ Paramètres… ▸ Outils ▸ Documentation**, choisir **Afficher la documentation disponible**, puis **Sélectionner les documents manquants** et **Télécharger**. Les manuels sont gratuits. Ils apportent l’aide affichée quand le pointeur reste sur une instruction, le nom des adresses dans la vue mémoire et les pages ouvertes par F1.

## Essayer l’exemple {#example}

Le projet Star Drift se trouve à l’adresse `https://github.com/Kernal-Studio/demo-project` : choisir **Code**, puis **Download ZIP**, le décompresser et ouvrir son dossier avec **Fichier ▸ Ouvrir un projet…**. Son source utilise l’essentiel de ce que décrit ce manuel : des sprites, une fonte, une image, une musique, des régions à replier.
