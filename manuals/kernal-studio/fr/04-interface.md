# L’interface {#interface}

Une seule fenêtre contient tout. Ce chapitre montre ses parties, comment les disposer et comment trouver une commande.

## La fenêtre principale {#main-window}

- Les **menus** sont dans la barre de titre.
- La **barre d’outils** contient les commandes les plus utilisées. Laisser le pointeur sur un bouton pour lire ce qu’il fait.
- Les **barres latérales**, à gauche et à droite, affichent et masquent les panneaux.
- L’**éditeur** est au milieu : sources, dessins, musiques et manuels s’y ouvrent, dans des onglets.
- La **barre d’état** montre le projet, le fichier, la place du curseur, le dernier message, le standard vidéo et l’[emplacement rapide](#quick-slots) courant.

## Rechercher partout {#search-everywhere}

**Ctrl+Espace** ouvre une boîte unique qui trouve les commandes, le texte du projet et les pages des manuels. C’est le chemin le plus court vers une commande dont le menu est oublié.

![Rechercher partout : les commandes, la documentation et le code qui contiennent le mot « sprite »](images/search.png)

Saisir un ou plusieurs mots, choisir avec les flèches, valider avec Entrée. Tab passe de **Tout** à **Commandes**, **Code** et **Documentation**. Échap ferme la boîte.

## Les panneaux {#panels}

Cliquer sur une icône d’une barre latérale pour afficher ou masquer son panneau. Les panneaux se déplacent :

- glisser l’icône à une autre place ou vers l’autre barre, ou faire un clic droit dessus pour choisir **À gauche**, **À droite**, **En bas** ou **Dans une fenêtre** ;
- le premier bouton du titre d’un panneau le détache dans une fenêtre, puis l’ancre de nouveau ;
- glisser la ligne entre deux panneaux pour changer leur taille.

Seuls les panneaux utiles sont proposés : **Mémoire du VIC-II** n’existe pas sur un Plus/4, et ceux du 1541 apparaissent quand le lecteur est allumé.

## Deux dispositions {#layouts}

L’IDE a deux dispositions, **Édition** et **Débogage**, chacune avec ses panneaux. Il passe en Débogage au lancement d’un programme et revient en Édition à son arrêt. Les boutons à droite de la barre d’outils permettent de changer à la main.

**Affichage ▸ Profil ▸ Réinitialiser ce profil** remet les panneaux à leur place d’origine.

## Onglets et vue découpée {#split-view}

Faire un clic droit sur un onglet et choisir **Scinder à droite** ou **Scinder en bas** pour voir deux fichiers, ou deux endroits du même fichier, en même temps. Les onglets se glissent d’une zone à l’autre. Une zone se ferme avec son dernier onglet.

![Un source et un sprite côte à côte](images/split-view.png)

Onglets, zones, curseurs et blocs repliés reviennent à la prochaine ouverture du projet.

## Plein écran et taille du texte {#full-screen}

Ctrl+Maj+Entrée passe en plein écran et en sort ; pour l’écran émulé seul, voir [Plein écran et effet CRT](#crt). Ctrl+plus et Ctrl+moins changent la taille du texte, Ctrl+0 la rétablit.
