# Formats de fichiers {#formats}

Les fichiers qu’utilisent les émulateurs et les outils pour transporter programmes, disquettes, cassettes et cartouches du C64. Les nombres de plus d’un octet sont en petit-boutiste (octet de poids faible d’abord), sauf dans les fichiers CRT, en gros-boutiste.

| Format | Contient | Dans Kernal Studio |
|---|---|---|
| [PRG](#prg) | Un programme | Chargé en mémoire |
| [P00](#p00) | Un fichier avec son nom C64 | Non lu |
| [D64](#d64) | Une disquette 1541, secteur par secteur | Insérée dans le lecteur 8, ou programmes extraits |
| [G64](#g64) | Une disquette 1541, bit par bit comme sur la surface | Insérée dans le lecteur 8, lue et écrite |
| [T64](#t64) | Les programmes d’une cassette, comme fichiers | Programmes extraits, ou lus comme une cassette |
| [TAP](#tap) | Une cassette, impulsion par impulsion | Lue par le magnétophone (versions 0 et 1), enregistrée en version 1 |
| [CRT](#crt) | Une cartouche : ses ROM et son type matériel | Branchée sur le port d’extension |

## PRG {#prg}

Un fichier PRG est un fichier C64 de type PRG sorti de la disquette : deux octets d’adresse de chargement, poids faible d’abord, puis les octets à charger à cette adresse.

| Position | Taille | Contenu |
|---|---|---|
| `$00` | 2 | Adresse de chargement (`$01 $08` pour un programme BASIC en `$0801`) |
| `$02` | n | Données, chargées à partir de cette adresse |

`LOAD"name",8` place un programme au début du BASIC quelle que soit son adresse ; `LOAD"name",8,1` utilise l’adresse du fichier. Un PRG n’a ni adresse de fin ni nom : le nom est celui du fichier sur l’hôte.

## P00 {#p00}

Les fichiers P00 gardent un fichier C64 avec son vrai nom, pour les systèmes hôtes aux noms de fichiers courts. L’extension donne le type et un numéro : `.P00` pour un PRG, `.S00` pour un SEQ, `.U00` pour un USR, `.R00` pour un REL, les chiffres augmentant quand deux noms sur l’hôte se confondraient.

| Position | Taille | Contenu |
|---|---|---|
| `$00` | 8 | Signature : « C64File » suivi de `$00` |
| `$08` | 16 | Nom du fichier C64 en PETSCII, complété par des `$00` |
| `$18` | 1 | `$00` |
| `$19` | 1 | Longueur d’enregistrement d’un fichier REL, sinon `$00` |
| `$1A` | n | Le fichier lui-même ; pour un P00, un PRG entier, adresse de chargement en tête |

## D64 {#d64}

Une image D64 est le contenu de chaque secteur de la disquette, l’un après l’autre : piste 1 secteur 0, piste 1 secteur 1… jusqu’au dernier secteur de la dernière piste, 256 octets chacun. Elle ne contient ni GCR, ni synchronisations, ni en-têtes : seulement ce qu’un DOS lirait. Certaines images ajoutent à la fin un octet d’erreur par secteur.

| Pistes | Secteurs | Taille | Taille avec octets d’erreur |
|---|---|---|---|
| 35 | 683 | 174 848 octets | 175 531 octets |
| 40 | 768 | 196 608 octets | 197 376 octets |
| 42 | 802 | 205 312 octets | 206 114 octets |

La taille indique la variante. La position d’un secteur vaut 256 fois le nombre de secteurs qui le précèdent :

| Piste | Position du secteur 0 |
|---|---|
| *t* de 1 à 17 | (*t* − 1) × 21 × 256 |
| *t* de 18 à 24 | (357 + (*t* − 18) × 19) × 256 |
| *t* de 25 à 30 | (490 + (*t* − 25) × 18) × 256 |
| *t* de 31 à 42 | (598 + (*t* − 31) × 17) × 256 |

Ainsi la piste 18, secteur 0 (la [BAM](#bam)) est en `$16500`, et le secteur *s* de la piste *t* est à la position du secteur 0 plus *s* × 256.

Chaque octet d’erreur est le code d’erreur du DOS que donnerait la lecture du secteur, écrit 1 pour aucune erreur, 2 pour 20, 3 pour 21 et ainsi de suite jusqu’à `$0B` pour 29. Kernal Studio les ignore : une image avec octets d’erreur se lit comme une image sans.

## G64 {#g64}

Une image G64 garde les pistes telles que la tête les lit : bits GCR, synchronisations, espaces, et tout ce qu’une protection contre la copie y a mis, avec la longueur et la zone de vitesse propres à chaque piste.

| Position | Taille | Contenu |
|---|---|---|
| `$00` | 8 | Signature « GCR-1541 » |
| `$08` | 1 | Version : `$00` |
| `$09` | 1 | Nombre de demi-pistes des tables, en général 84 |
| `$0A` | 2 | Taille de la plus grande piste, en octets (souvent 7 928) |
| `$0C` | 4 × n | Positions des pistes : une par demi-piste, à partir de la demi-piste 2 (piste 1) ; 0 quand la demi-piste est vide |
| `$0C + 4 × n` | 4 × n | Table des vitesses : une par demi-piste |

Chaque valeur de vitesse de 0 à 3 est la zone de vitesse de toute la piste (voir [géométrie du disque](#disk-geometry)). Une valeur plus grande est la position d’une table donnant une zone pour chaque octet de la piste, pour les pistes dont la densité change au cours d’un tour ; Kernal Studio refuse ces images.

À chaque position de piste : deux octets donnent la longueur de la piste en octets, puis viennent les octets GCR, bit de poids fort d’abord, complétés jusqu’à la taille de la plus grande piste. Les entrées des demi-pistes (numéros impairs) valent en général 0.

## T64 {#t64}

Une archive T64 contient les fichiers d’une cassette, comme simples données : ni impulsions, ni blocs. Elle ressemble plus à une petite disquette qu’à une cassette.

| Position | Taille | Contenu |
|---|---|---|
| `$00` | 32 | Signature, commençant par « C64 » (souvent « C64 tape image file » complété par des `$00`) |
| `$20` | 2 | Version : `$0100` ou `$0101` |
| `$22` | 2 | Nombre d’entrées du répertoire |
| `$24` | 2 | Nombre d’entrées utilisées |
| `$26` | 2 | Inutilisés |
| `$28` | 24 | Nom de la cassette, complété par des espaces |
| `$40` | 32 × n | Entrées du répertoire |

| Position dans l’entrée | Taille | Contenu |
|---|---|---|
| `$00` | 1 | Type d’entrée : 0 libre, 1 fichier normal, 3 instantané de la mémoire (les autres valeurs sont rares) |
| `$01` | 1 | Type de fichier C64, souvent celui du 1541 (`$82` pour un PRG) ou 1 |
| `$02` | 2 | Adresse de début |
| `$04` | 2 | Adresse de fin : l’adresse qui suit le dernier octet |
| `$06` | 2 | Inutilisés |
| `$08` | 4 | Position des données dans l’archive |
| `$0C` | 4 | Inutilisés |
| `$10` | 16 | Nom du fichier, complété par des espaces |

Les données d’un fichier font fin − début octets, sans adresse de chargement. Beaucoup d’archives viennent d’un convertisseur qui écrit des comptes faux et une adresse de fin `$C3C6` pour chaque fichier : un lecteur doit se fier aux données présentes et à la position du fichier suivant plutôt qu’à ces champs, comme le fait Kernal Studio.

## TAP {#tap}

Une image TAP est une cassette telle que la voit la ligne de lecture du magnétophone : la longueur de chaque impulsion, d’un front descendant au suivant.

| Position | Taille | Contenu |
|---|---|---|
| `$00` | 12 | Signature « C64-TAPE-RAW » |
| `$0C` | 1 | Version : 0, 1 ou 2 |
| `$0D` | 1 | Machine (fichiers récents) : 0 C64, 1 VIC-20, 2 C16 ou Plus/4 |
| `$0E` | 1 | Norme vidéo (fichiers récents) : 0 PAL, 1 NTSC |
| `$0F` | 1 | Réservé |
| `$10` | 4 | Longueur des données d’impulsions en octets |
| `$14` | n | Données d’impulsions |

Les fichiers anciens laissent les octets `$0D-$0F` à 0. Un octet d’impulsion de 1 à 255 est une longueur de 8 fois ce nombre de cycles. L’octet 0 dépend de la version :

| Version | Octet `$00` |
|---|---|
| 0 | Un dépassement : une impulsion de plus de 255 × 8 cycles, de longueur inconnue (Kernal Studio compte 20 000 cycles) |
| 1 | Suivi de trois octets, poids faible d’abord : la longueur exacte en cycles, non divisée par 8 |
| 2 | Comme en version 1, mais chaque valeur est une demi-période : d’un front au suivant, quel que soit son sens (cassettes C16 et Plus/4) |

La version 1 est celle qu’écrivent la plupart des outils ; un fichier fait à partir d’une vraie cassette y note silences et bruit avec leur longueur exacte. Le champ de longueur est parfois faux : Kernal Studio ne lit pas au-delà des données présentes.

## CRT {#crt}

Un fichier CRT contient une cartouche : un en-tête de 64 octets qui nomme son type matériel, puis un paquet CHIP par puce de ROM ou par banque. Tous les nombres sont en gros-boutiste (poids fort d’abord).

| Position | Taille | Contenu |
|---|---|---|
| `$00` | 16 | Signature « C64 CARTRIDGE » suivie de trois espaces |
| `$10` | 4 | Longueur de l’en-tête : `$00000040` (certains fichiers indiquent `$20`, mais les paquets commencent quand même en `$40`) |
| `$14` | 2 | Version du format : `$0100` (1.0) |
| `$16` | 2 | Type matériel (voir plus bas) |
| `$18` | 1 | Ligne EXROM : 0 = active (basse), 1 = inactive |
| `$19` | 1 | Ligne GAME : 0 = active (basse), 1 = inactive |
| `$1A` | 1 | Révision ou sous-type du matériel (versions récentes), sinon 0 |
| `$1B` | 5 | Réservés, 0 |
| `$20` | 32 | Nom de la cartouche, complété par des `$00` |
| `$40` | | Paquets CHIP |

Les octets EXROM et GAME donnent le mode de mémoire après une réinitialisation. Seul le type générique s’en sert ; les autres ont leur propre logique, et Kernal Studio prend leur mode dans le type matériel.

| EXROM | GAME | Mode |
|---|---|---|
| 0 | 1 | 8K |
| 0 | 0 | 16K |
| 1 | 0 | Ultimax |
| 1 | 1 | Absente (la cartouche ne place rien à la réinitialisation) |

#### Types matériels {#crt-types}

| Id | Cartouche | Émulée |
|---|---|---|
| 0 | Cartouche générique (normale), 8K, 16K ou Ultimax | oui |
| 1 | Action Replay (4.2, 5, 6) | oui |
| 2 | KCS Power Cartridge | |
| 3 | Final Cartridge III | |
| 4 | Simons' BASIC | oui |
| 5 | Ocean | oui |
| 6 | Expert Cartridge | |
| 7 | Fun Play, Power Play | |
| 8 | Super Games | |
| 9 | Atomic Power | |
| 10 | Epyx FastLoad | oui |
| 11 | Westermann Learning | |
| 12 | Rex Utility | |
| 13 | Final Cartridge I | |
| 14 | Magic Formel | |
| 15 | C64 Game System, System 3 | |
| 16 | Warp Speed | |
| 17 | Dinamic | |
| 18 | Zaxxon, Super Zaxxon | |
| 19 | Magic Desk, Domark, HES Australia | oui |
| 20 | Super Snapshot 5 | |
| 21 | Comal-80 | |
| 32 | EasyFlash | oui |
| 85 | Magic Desk 16K | oui |

La liste continue bien au-delà de 85 pour des cartes moins courantes ; le chapitre [Cartouches](#cartridges) décrit celles qui sont émulées.

#### Paquets CHIP {#crt-chip}

| Position | Taille | Contenu |
|---|---|---|
| `$00` | 4 | Signature « CHIP » |
| `$04` | 4 | Longueur du paquet, ces 16 octets compris |
| `$08` | 2 | Type de puce : 0 ROM, 1 RAM (aucune donnée ne suit), 2 ROM flash |
| `$0A` | 2 | Numéro de banque |
| `$0C` | 2 | Adresse de chargement : `$8000` (ROML), `$A000` ou `$E000` (ROMH) |
| `$0E` | 2 | Taille des données en octets : en général `$2000` ou `$4000` |
| `$10` | n | Les données |

Une puce de 16 Ko en `$8000` couvre ROML et ROMH ensemble. Une cartouche Ultimax de 4 Ko se charge en `$F000`. Les paquets se suivent jusqu’à la fin du fichier, dans n’importe quel ordre de banques.
