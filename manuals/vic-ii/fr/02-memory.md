# Accès à la mémoire {#memory-access}

Le VIC-II lit la mémoire de lui-même, sans le processeur. Sa vue de la mémoire diffère de celle du processeur sur trois points :

- il dispose de 14 lignes d’adresse et ne voit que **16 Ko** à la fois, une banque choisie par le CIA 2 ;
- il ignore le port du processeur `$01` : il lit toujours la **RAM**, même sous les ROM BASIC et KERNAL et sous la zone d’entrées-sorties ;
- dans deux des quatre banques, il voit la **ROM de caractères** à la place de 4 Ko de RAM.

La RAM couleur fait exception aux trois : elle a ses propres lignes de données vers le VIC-II et se trouve toujours au même endroit (voir [RAM couleur](#color-ram)).

## Les quatre banques {#banks}

Les bits 0 et 1 du port A du CIA 2 (`$DD00`, [`CI2PRA`](c64-memory#ci2pra)) donnent les deux bits d’adresse de poids fort du VIC-II, **inversés** :

| Bits 0-1 de `$DD00` | Banque | Adresses | ROM de caractères vue en |
|---|---|---|---|
| `%11` | 0 | `$0000-$3FFF` | `$1000-$1FFF` |
| `%10` | 1 | `$4000-$7FFF` | aucune |
| `%01` | 2 | `$8000-$BFFF` | `$9000-$9FFF` |
| `%00` | 3 | `$C000-$FFFF` | aucune |

La banque 0 est celle par défaut. Les autres bits de `$DD00` appartiennent au bus série et au RS-232 : ne modifier que les bits 0-1, par une lecture-modification-écriture :

```asm
lda $dd00
and #%11111100
ora #%00000010      // banque 1 : $4000-$7FFF
sta $dd00
```

Choix d’une banque :

- **La banque 0** contient la page zéro, la pile, la zone système et l’écran par défaut en `$0400`. Sa RAM libre est réduite, et `$1000-$1FFF` ne peut pas contenir de graphismes propres.
- **La banque 1** est entièrement en RAM, ses 16 Ko sont utilisables, mais elle n’a pas de ROM de caractères : un écran texte demande d’y copier un jeu de caractères.
- **La banque 2** voit les caractères de la ROM en `$9000`, et la ROM BASIC couvre `$A000-$BFFF` sans que le VIC-II la voie : des graphismes peuvent loger dans la RAM sous le BASIC.
- **La banque 3** couvre `$C000-$FFFF` : le VIC-II lit la RAM sous les entrées-sorties et sous le KERNAL, un bon emplacement pour un bitmap en `$E000` pendant que le processeur garde le KERNAL visible. Le processeur y écrit normalement (les écritures atteignent toujours la RAM), mais ne peut relire ces graphismes qu’avec la ROM masquée.

Voir aussi [Banques du VIC-II](c64-memory#vic-banks) dans la carte mémoire.

## Pointeurs d’écran, de caractères et de bitmap {#pointers}

Dans la banque, `$D018` ([`VMCSB`](c64-memory#vmcsb)) place l’écran et le jeu de caractères ou le bitmap. Toutes les adresses sont des décalages depuis le début de la banque.

| Bits de `$D018` | Désigne | Pas | Décalages possibles |
|---|---|---|---|
| 4-7 | Écran (matrice vidéo) | 1 Ko | `$0000`, `$0400`… `$3C00` |
| 1-3 | Jeu de caractères | 2 Ko | `$0000`, `$0800`… `$3800` |
| 3 | Bitmap, en mode bitmap | 8 Ko | `$0000` ou `$2000` |
| 0 | inutilisé, se lit à 1 | | |

Valeur de `$D018` = (décalage de l’écran / `$0400`) × 16 + (décalage des caractères / `$0800`) × 2. La valeur par défaut, relue `$15`, place l’écran en `$0400` et les caractères en `$1000`, le jeu majuscules et graphiques de la ROM ; `$17` donne `$1800`, le jeu minuscules.

L’**écran** occupe 1000 octets (40 × 25), un par position de caractère, lus ligne après ligne. Les 8 derniers octets de son kilo-octet (décalage `$3F8-$3FF`) sont les [pointeurs de sprites](#sprite-pointers) ; les 16 octets intermédiaires sont inutilisés.

Un **jeu de caractères** fait 2 Ko : 256 caractères de 8 octets, un octet par ligne de pixels, ligne du haut en premier, bit 7 à gauche. En [mode couleur de fond étendue](#extended-background-mode), seuls les 64 premiers caractères servent.

En mode bitmap, les bits 1-2 sont ignorés : seul le bit 3 compte, et le bitmap occupe 8 Ko au début ou au milieu de la banque. Dans les banques 0 et 2, un bitmap en `$0000` recouvrirait l’ombre de la ROM de caractères ; y utiliser `$2000`.

## L’ombre de la ROM de caractères {#character-rom}

Dans les banques 0 et 2, les décalages `$1000-$1FFF` de la banque lisent la ROM de caractères de 4 Ko, quel que soit le contenu de la RAM à cet endroit :

| Décalage dans la banque | Jeu de caractères |
|---|---|
| `$1000-$17FF` | Majuscules et graphiques (bits 1-3 de `$D018` = 2) |
| `$1800-$1FFF` | Majuscules et minuscules (bits 1-3 de `$D018` = 3) |

Chaque jeu compte 128 caractères suivis de leurs copies inversées : la vidéo inverse du KERNAL n’est qu’un autre code de caractère, avec le bit 7 à 1.

Conséquences :

- dans ces banques, aucun écran, jeu de caractères, bitmap ou sprite propre ne peut se placer en `$1000-$1FFF` (ou `$9000-$9FFF`) : le VIC-II y montrerait la ROM ;
- la RAM à cet endroit reste utilisable pour du code et des données, puisque le processeur y voit la RAM ;
- un jeu de caractères modifié demande une copie en RAM ; le processeur lit la ROM en `$D000-$DFFF` avec `CHAREN` à 0 dans `$01` (voir [Commutation de banques](c64-memory#banking)), interruptions désactivées pendant la copie.

## RAM couleur {#color-ram}

La RAM couleur en `$D800-$DBFF` est une mémoire séparée de 1 Ko × 4 bits, lue par le VIC-II sur des lignes dédiées en même temps que l’octet d’écran. Elle ne suit ni la banque ni `$D018` : quelle que soit l’adresse de l’écran, la cellule `$D800` + n de la RAM couleur va avec la position n de l’écran.

Seuls les 4 bits de poids faible existent ; les bits de poids fort se lisent comme du bruit et doivent être masqués. La RAM couleur sert aux modes texte (couleur de chaque caractère) et au mode bitmap multicolore (couleur de la paire de bits `%11`) ; le bitmap haute résolution l’ignore. Voir [RAM couleur](c64-memory#color-ram) dans la carte mémoire.
