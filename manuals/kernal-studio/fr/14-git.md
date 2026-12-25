# Git {#git}

Git garde l’historique d’un projet. Le programme `git` doit être installé sur l’ordinateur. Le panneau **Git** couvre l’usage quotidien :

![Le panneau Git, et la modification d’une ligne affichée depuis la marge](images/git-panel.png)

- **Initialiser un dépôt Git**, pour un projet qui n’en a pas ;
- créer une branche, ou passer sur une autre ;
- choisir les fichiers à enregistrer avec **+**, écrire un message, puis **Commiter** ;
- **Pousser** les commits vers le dépôt distant.

## Les modifications dans l’éditeur {#git-margin}

Les fichiers modifiés sont colorés dans le panneau Fichiers, avec une lettre : M pour modifié, U pour nouveau. Dans la marge de l’éditeur, une marque montre les lignes changées depuis le dernier commit : vert pour un ajout, bleu pour une modification, rouge pour une suppression. Cliquer sur une marque pour voir l’ancien texte ; **Rétablir la version du dernier commit** le ramène.

## Ce qui se fait ailleurs {#git-limits}

Récupérer, fusionner et lire l’historique se font dans un terminal ou un autre programme. Le panneau suit de lui-même.

Un envoi qui demande un mot de passe échoue : utiliser une clé SSH ou un gestionnaire d’identifiants.
