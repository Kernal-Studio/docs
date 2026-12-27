# Instantanés, retour en arrière et enregistrement {#snapshots}

## Revenir en arrière {#rewind}

Maintenir **Ctrl+Maj+Retour arrière** : la machine remonte le temps, jusqu’à 10 secondes. Relâcher les touches : elle repart de là. Pratique pour revoir ce qui précède un défaut.

## Emplacements rapides {#quick-slots}

| Touches | Action |
|---|---|
| Maj+F12 | enregistre toute la machine dans l’emplacement courant |
| F12 | la restaure |
| Ctrl+Maj+0 à 9 | choisit l’emplacement courant |

Les emplacements sont gardés avec le projet.

## Le panneau Instantanés {#snapshots-panel}

Le panneau liste les instantanés du projet avec leur image. Saisir un nom, puis **Prendre un instantané**. **Restaurer** ramène la machine à cet instant, par exemple juste avant le niveau en cours de réalisation.

![Un instantané nommé à la main](images/snapshots.png)

**Émulateur ▸ Instantanés** enregistre et charge aussi des fichiers. Le format de VICE (`.vsf`) est lu et écrit pour le C64 : disquettes, cassettes et cartouches n’y sont pas incluses.

Un instantané contient la machine, sa disquette et sa cassette. Il ne contient ni les ROM, ni le programme d’une cartouche : brancher la cartouche avant de restaurer.

## Images et vidéos {#recording}

**Enregistrer une capture PNG…**, au-dessus de l’écran, écrit l’image courante. La flèche à côté, ou **Émulateur ▸ Enregistrer une vidéo**, enregistre l’écran dans l’un des trois formats :

| Format | Usage |
|---|---|
| MP4 avec le son, 768 × 544 | Pour partager : il se lit partout, et le fichier est petit |
| MP4 avec le son, 1536 × 1088 | Le même, plus net sur un grand écran |
| GIF animé sans le son, 384 × 272 | Pour une page qui n’accepte que des images |

Ces tailles sont celles du PAL ; elles changent un peu en NTSC. L’enregistrement continue jusqu’à **Arrêter l'enregistrement vidéo**, dans le même menu, ou au bouton au-dessus de l’écran. Mettre la machine en pause le suspend. Le son est enregistré même s’il est coupé dans l’IDE, mais pas pendant que la machine tourne en accéléré : la vidéo est alors muette.
