# Musique {#music}

Un fichier `.music` est un morceau pour les trois voix du SID, écrit dans un tracker : le temps va de haut en bas, chaque voix a sa colonne.

![L’éditeur de musique : l’ordre à gauche, les motifs au milieu, les instruments à droite](images/music.png)

## Comment un morceau est fait {#music-structure}

- Un **motif** est une liste de lignes pour une voix. Une ligne contient une note, un instrument et une commande, par exemple `C-4 01 37F`.
- L’**ordre** liste les positions : chacune nomme le motif joué par chaque voix. Le même motif peut servir plusieurs fois ; le modifier le change partout.
- Un fichier contient jusqu’à 16 **morceaux**, qui partagent leurs motifs et leurs instruments.

Les notes ont leur nom anglais : C est do, D ré, E mi, F fa, G sol, A la, B si.

## Saisir des notes {#music-notes}

Le clavier du PC est un piano. Sur un clavier AZERTY, la rangée du W donne une octave, la rangée du A la suivante. La note se fait entendre, et le curseur descend du nombre de lignes donné par **Pas**.

| Touches | Action |
|---|---|
| Espace | jouer depuis la position choisie, arrêter |
| 1 (& sans Maj) | fin de la note |
| Suppr | effacer |
| Inser, Retour arrière | décaler les lignes |
| Ctrl+Haut, Ctrl+Bas | octave du clavier |
| Maj+flèches | sélectionner un bloc |
| Ctrl+Z, Ctrl+Y | annuler, rétablir |
| Ctrl+C, Ctrl+X, Ctrl+V | copier, couper, coller le bloc ou le motif |
| Ctrl+Maj+Haut, Ctrl+Maj+Bas | transposer le bloc d’un demi-ton |
| Ctrl+Maj+Page préc., Ctrl+Maj+Page suiv. | transposer d’une octave |

Cliquer sur le titre d’une voix pour la couper. Le morceau peut être modifié pendant la lecture.

## Commandes {#music-commands}

| Commande | Effet |
|---|---|
| `1xx`, `2xx` | glisser vers l’aigu, vers le grave |
| `3xx` | glisser jusqu’à la note |
| `5xx` | attaque et déclin |
| `6xx` | maintien et relâchement |
| `Cxx` | coupure du filtre |
| `D0x` | volume |
| `Fxx` | vitesse, en images par ligne (03 à 3F) |

## Instruments {#music-instruments}

Un instrument a une enveloppe (attaque, déclin, maintien, relâchement), une ou plusieurs formes d’onde, une largeur d’impulsion, un vibrato et un filtre. Ses formes d’onde sont lues à raison d’une ligne par image : une seule ligne donne un son stable, plusieurs donnent arpèges et percussions. Six instruments sont prêts à l’emploi. **Essayer** joue un do.

Le [manuel du SID](sid#overview) explique ces réglages.

## Effets sonores {#sound-effects}

L’onglet **Effets sonores** fabrique des sons courts à partir d’un instrument, d’une note et d’une durée. Dans le jeu, un effet remplace la voix 3 le temps de sa durée, et la musique continue.

## Dans le programme {#music-in-program}

L’export contient le morceau et sa routine de lecture. Pour un fichier nommé `theme.music` :

```asm
    lda #0              // premier morceau
    jsr theme_init

// puis, une fois par image :
    jsr theme_play

// effet sonore numéro 2 :
    lda #2
    jsr theme_sfx
```

La musique est écrite pour PAL ou NTSC. **S’adapter à la machine**, dans les réglages de la musique, conserve la hauteur et le tempo sur l’autre standard.

## Fichiers SID {#sid-files}

**Exporter en .sid…** crée un fichier pour les lecteurs de SID, avec tous les morceaux. Un fichier `.sid` du projet s’ouvre dans un onglet et peut être écouté ; s’il a été créé par Kernal Studio, **Ouvrir comme musique** le rend de nouveau modifiable. Les fichiers qui utilisent leur propre interruption ne peuvent pas être joués.
