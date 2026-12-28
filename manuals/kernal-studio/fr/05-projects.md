# Projets et fichiers {#projects}

Un projet est un dossier. N’importe quel dossier s’ouvre avec **Fichier ▸ Ouvrir un projet…** (Ctrl+O), même créé avec un autre outil. Le dernier projet revient au lancement suivant, et **Fichier ▸ Projets récents** liste les précédents.

## Le panneau Fichiers {#files-panel}

Le panneau montre les fichiers du projet. Un clic droit sur un fichier ou un dossier propose ce qui peut être fait : ouvrir, renommer, supprimer, créer un fichier ou un dossier. Les fichiers se déplacent en les glissant.

- **Renommer ou déplacer** un fichier met à jour les imports des sources qui l’utilisent.
- **Supprimer** met à la corbeille du système : rien n’est perdu par mégarde.
- Les fichiers exportés d’un dessin ou d’une musique sont regroupés sous lui.

Le **fichier principal** est celui qui est compilé. Pour en changer, faire un clic droit sur un source et choisir **Définir comme fichier principal**.

## Nouveaux fichiers {#new-files}

**Fichier ▸ Nouveau fichier…** (Ctrl+N) propose les types de fichiers que l’IDE sait modifier : BASIC, Assembleur, Sprites, Fonte, Bitmap et Musique. **Autre fichier…** crée n’importe quel fichier texte.

## Paramètres du projet {#project-settings}

**Projet ▸ Paramètres du projet…** choisit la cible du programme.

![Les paramètres d’un projet](images/project-settings.png)

| Paramètre | Rôle |
|---|---|
| Fichier principal | le source donné à l’assembleur |
| Assembleur | KernalKompiler, KickAss, 64tass ou ACME : voir [Les assembleurs](#assemblers) |
| Créer aussi | une disquette, une cassette ou une cartouche : voir [Distribuer un programme](#distributing) |
| Ordinateur | C64, C128, C16 ou Plus/4, avec la mémoire du C16 et le type de lecteur de disquette |
| Standard vidéo | PAL (Europe, 50 images par seconde) ou NTSC (Amérique, 60) |
| Modèle de SID | 6581 (premiers C64) ou 8580 (C64C) : leur son diffère |

**Par défaut** suit le choix fait pour tous les projets dans **Fichier ▸ Paramètres… ▸ Émulateur ▸ Machine**.

## Le dossier .c64 {#c64-folder}

Les paramètres d’un projet sont dans son dossier `.c64`, un fichier texte par sujet. Le partager avec le projet : toute personne qui l’ouvre obtient la même machine et le même assembleur. Les points d’arrêt, les blocs repliés et les onglets ouverts sont personnels et restent hors de Git.

## Fichiers modifiés par un autre programme {#changed-files}

Un fichier modifié ailleurs est remarqué en moins d’une seconde. Sans modification en attente, il est rechargé, et Ctrl+Z revient en arrière. Sinon, une barre demande quelle version garder : **Recharger** ou **Garder la version de l’éditeur**.
