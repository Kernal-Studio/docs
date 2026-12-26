# Sprites, fontes et images {#graphics}

Les dessins sont des fichiers du projet, ouverts dans des onglets comme les sources. Ils sont enregistrés à chaque modification, Ctrl+Z annule et Ctrl+Y rétablit.

## Du dessin au programme {#asset-exports}

Avec **Exporter à l’enregistrement**, actif au départ, chaque modification écrit aussi deux fichiers à côté du dessin :

- `ship.sprites.asm`, un source à importer dans le programme : voir [Utiliser les dessins et la musique](#using-assets) ;
- `ship.sprites.bin`, les octets bruts.

Ne pas les modifier : ils sont réécrits au prochain changement. Le début du fichier `.asm` explique où placer les données et comment les afficher.

## Sprites {#sprites}

![L’éditeur de sprites](images/sprites.png)

Un fichier `.sprites` contient autant de sprites que nécessaire. Le bouton gauche dessine avec la couleur choisie, le bouton droit efface.

- **Multicolore** donne quatre couleurs, avec des pixels deux fois plus larges.
- Les boutons de la barre d’outils inversent, retournent et décalent le dessin.
- **Sélectionner** choisit une zone, à copier, couper, effacer ou déplacer. Une copie peut être collée dans un autre sprite, un caractère ou un autre fichier : elle suit le pointeur jusqu’au clic qui la dépose.
- L’aperçu joue les sprites l’un après l’autre et les montre en double largeur ou hauteur.
- **Importer…** prend un fichier `.bin`, ou une image PNG découpée en cases de 24 × 21 pixels.

## Fontes {#fonts}

![L’éditeur de fontes](images/font.png)

Un fichier `.font` contient de 1 à 256 caractères de 8 × 8 pixels. Les outils sont ceux des sprites. Choisir un caractère dans la table, à gauche. Le champ du bas montre un texte libre écrit avec la fonte.

**Importer CHARGEN** copie les caractères du C64, majuscules ou minuscules. **Importer…** prend les fichiers `.bin` et `.64c`, et les images PNG.

## Images {#bitmaps}

![L’éditeur de bitmaps](images/bitmap.png)

Un fichier `.bitmap` est une image dans l’un des deux modes du C64 :

| Mode | Pixels | Couleurs d’une case |
|---|---|---|
| haute résolution | 320 × 200 | deux |
| multicolore | 160 × 200, deux fois plus larges | trois, et un fond commun à toute l’image |

Le bouton **Multicolore** change le mode et convertit le dessin. Le fond se choisit sous la palette.

**Troisième couleur dans une case** (**Quatrième couleur dans une case** en multicolore) dit quoi faire d’une couleur de trop : la refuser, prendre celles de la case, ou remplacer la moins utilisée.

| Touche | Outil | Touche | Action |
|---|---|---|---|
| P | dessiner | X | échanger les deux couleurs |
| L | ligne | T | règle suivante pour une couleur de trop |
| R | rectangle | G | grille |
| O | ellipse | 0-9, A-F | couleur 1 (avec Maj : couleur 2) |
| K | remplir | + et - | zoom |
| S | sélectionner | Ctrl+Z, Ctrl+Y | annuler, rétablir |

Le bouton gauche peint avec la couleur 1, le droit avec la couleur 2. La molette zoome, le bouton du milieu déplace l’image. Maj+clic prend la couleur sous le pointeur. **Tramage** peint un pixel sur deux, pour mélanger deux couleurs.

**Importer…** remplace l’image par un fichier Art Studio, Doodle, Koala Painter ou PNG. Un PNG garde le mode de l’image, les autres apportent le leur. **Exporter l’image…** écrit un PNG, ou un fichier Art Studio (Koala Painter en multicolore).
