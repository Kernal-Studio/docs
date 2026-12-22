# Commutation de banques {#banking}

Le 6510 possède un petit port d’entrées-sorties intégré, aux adresses `$00` (direction) et `$01` (données). Trois de ses lignes choisissent ce que le processeur voit dans les zones `$A000-$BFFF`, `$D000-$DFFF` et `$E000-$FFFF`. Deux autres lignes, venues du port d’extension, `EXROM` et `GAME`, permettent à une cartouche de modifier encore la carte.

## Le port du processeur {#processor-port}

`$00` fixe la direction de chaque ligne (1 = sortie) ; le KERNAL y place `$2F`. `$01` contient les valeurs :

| Bit | Nom | Rôle |
|---|---|---|
| 0 | `LORAM` | 1 = ROM BASIC visible en `$A000-$BFFF` |
| 1 | `HIRAM` | 1 = ROM KERNAL visible en `$E000-$FFFF` |
| 2 | `CHAREN` | 1 = entrées-sorties en `$D000-$DFFF`, 0 = ROM de caractères à cet endroit |
| 3 | | Ligne d’écriture de la cassette |
| 4 | | Détection des touches du lecteur de cassette (entrée, 0 = une touche est enfoncée) |
| 5 | | Moteur de la cassette (0 = moteur en marche) |

Les trois bits n’agissent pas indépendamment. Le BASIC a besoin à la fois de `LORAM` et de `HIRAM` (il appelle le KERNAL). Quand `LORAM` et `HIRAM` valent tous deux 0, la zone `$D000-$DFFF` est de la RAM, quelle que soit la valeur de `CHAREN`.

## Configurations courantes {#configurations}

Seuls les trois bits de poids faible comptent ; les valeurs habituelles conservent les bits de la cassette tels que le KERNAL les règle, d’où la forme `$3x`.

| `$01` | `$A000-$BFFF` | `$D000-$DFFF` | `$E000-$FFFF` | Usage typique |
|---|---|---|---|---|
| `$37` | ROM BASIC | Entrées-sorties | ROM KERNAL | Par défaut |
| `$36` | RAM | Entrées-sorties | ROM KERNAL | Code machine utilisant le KERNAL, 8 Ko de RAM en plus |
| `$35` | RAM | Entrées-sorties | RAM | Jeux et démos avec leurs propres gestionnaires d’interruption |
| `$34` | RAM | RAM | RAM | Copie vers ou depuis la RAM située sous les entrées-sorties |
| `$33` | ROM BASIC | ROM de caractères | ROM KERNAL | Lecture de la ROM de caractères |
| `$32` | RAM | ROM de caractères | ROM KERNAL | Idem, sans le BASIC |
| `$31` | RAM | ROM de caractères | RAM | Idem, sans ROM |
| `$30` | RAM | RAM | RAM | Tout en RAM |

Points à retenir :

- Quand le KERNAL est masqué (`$35`, `$34`, `$30`…), le processeur prend ses vecteurs d’interruption dans la RAM en `$FFFA-$FFFF` : il faut les renseigner avant d’autoriser les interruptions, ou bien interdire celles-ci avec `SEI`.
- Quand les entrées-sorties sont masquées, le VIC-II, le SID et les CIA continuent de fonctionner ; seul le processeur ne peut plus atteindre leurs registres. Il convient d’interdire les interruptions tant que la ROM de caractères est visible, car le gestionnaire d’interruption du KERNAL suppose les entrées-sorties présentes.
- Le VIC-II n’est pas concerné par `$01` : il lit toujours la RAM, et la ROM de caractères au travers de ses propres banques.

## Cartouches {#cartridges}

Une cartouche met `EXROM` et/ou `GAME` à l’état bas pour placer sa ROM :

| `EXROM` | `GAME` | Mode | Effet |
|---|---|---|---|
| 1 | 1 | Aucun | Carte normale |
| 0 | 1 | 8 Ko | ROM de la cartouche (ROML) en `$8000-$9FFF` |
| 0 | 0 | 16 Ko | ROML en `$8000-$9FFF`, ROMH en `$A000-$BFFF` |
| 1 | 0 | Ultimax | ROML en `$8000-$9FFF`, ROMH en `$E000-$FFFF`, la plus grande partie de la RAM n’est plus accessible |

Le résultat exact dépend aussi de `LORAM` et de `HIRAM`. Une cartouche en `$8000` démarre automatiquement quand les octets `$8004-$8008` contiennent `CBM80` (`$C3 $C2 $CD $38 $30`, lettres en PETSCII avec le bit 7 à 1) ; le KERNAL saute alors par le vecteur de démarrage à froid en `$8000` lors d’une réinitialisation, et par `$8002` lors d’une NMI (touche RESTORE). Les cartouches peuvent aussi placer des registres dans les zones I/O1 (`$DE00-$DEFF`) et I/O2 (`$DF00-$DFFF`). En mode Ultimax, le VIC-II voit lui aussi la ROMH de la cartouche au lieu de la RAM dans les 4 derniers Ko de chacune de ses banques.

## Banques du VIC-II {#vic-banks}

Le VIC-II dispose de 14 lignes d’adresse : il voit 16 Ko. Les deux bits de poids fort manquants viennent du port A du CIA 2 (`$DD00`), bits 0 et 1, **inversés** :

| Bits 0-1 de `$DD00` | Banque | Adresses | ROM de caractères vue en |
|---|---|---|---|
| `%11` (3) | 0 | `$0000-$3FFF` | `$1000-$1FFF` |
| `%10` (2) | 1 | `$4000-$7FFF` | aucune |
| `%01` (1) | 2 | `$8000-$BFFF` | `$9000-$9FFF` |
| `%00` (0) | 3 | `$C000-$FFFF` | aucune |

Dans les banques 0 et 2, le VIC-II voit la ROM de caractères à la place de la RAM à l’intervalle `$1000-$1FFF` de la banque ; le processeur, lui, y voit toujours la RAM. La banque 0 est celle par défaut. Les autres bits de `$DD00` pilotent le bus série et le RS-232 : seuls les bits 0-1 doivent être modifiés, et ils doivent être des sorties dans `$DD02`.

```asm
lda $dd00
and #%11111100
ora #%00000010   // banque 1, $4000-$7FFF
sta $dd00
```

## Pointeurs d’écran et de caractères {#vic-pointers}

Dans sa banque, le VIC-II trouve l’écran (matrice vidéo) et le jeu de caractères grâce à `$D018` :

| Bits | Rôle | Adresse dans la banque |
|---|---|---|
| 4-7 | Écran | valeur × `$0400` (pas de 1 Ko) |
| 1-3 | Jeu de caractères | valeur × `$0800` (pas de 2 Ko) |
| 3 | Bitmap, en mode bitmap | 0 = `$0000`, 1 = `$2000` |

La valeur par défaut `$15` place l’écran en `$0400` et les caractères en `$1000` (jeu majuscules de la ROM) ; `$17` choisit `$1800`, le jeu minuscules. Les **pointeurs de sprites** sont les 8 derniers octets de l’écran (`$07F8-$07FF` pour un écran en `$0400`) : le sprite *n* prend sa forme de 64 octets à l’adresse pointeur × 64 dans la banque.

L’éditeur d’écran du KERNAL écrit selon sa propre variable `HIBASE` (`$0288`), octet de poids fort de l’adresse de l’écran : quand l’écran est déplacé, il faut la mettre à jour aussi si le KERNAL doit y afficher du texte.

## RAM couleur {#color-ram}

La RAM couleur en `$D800-$DBFF` est un circuit séparé de 1024 cellules de **4 bits**, relié directement au VIC-II : elle ne suit pas la banque du VIC-II. Chacune des 1000 premières cellules donne la couleur d’un caractère de l’écran (`$D800` pour celui en haut à gauche). Seul le quartet de poids faible existe : les bits de poids fort se lisent avec des valeurs aléatoires, d’où la nécessité de les masquer (`AND #$0F`) à la lecture. La RAM couleur n’est visible du processeur que lorsque les entrées-sorties le sont (`CHAREN` = 1).

| Code | Couleur | Code | Couleur |
|---|---|---|---|
| 0 | Noir | 8 | Orange |
| 1 | Blanc | 9 | Marron |
| 2 | Rouge | 10 | Rouge clair |
| 3 | Cyan | 11 | Gris foncé |
| 4 | Violet | 12 | Gris |
| 5 | Vert | 13 | Vert clair |
| 6 | Bleu | 14 | Bleu clair |
| 7 | Jaune | 15 | Gris clair |
