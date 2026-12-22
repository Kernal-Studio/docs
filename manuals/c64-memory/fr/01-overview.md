# Vue d’ensemble {#overview}

Le processeur 6510 du Commodore 64 adresse 64 Ko, de `$0000` à `$FFFF`. La machine possède 64 Ko de RAM, qui occupent tout l’espace d’adressage, plus trois ROM (BASIC, KERNAL et générateur de caractères) et les circuits d’entrées-sorties. ROM et entrées-sorties se placent *par-dessus* certaines parties de la RAM : ce que le processeur voit réellement à une adresse dépend de la commutation de banques, réglée par le port du processeur en `$01` (voir [Commutation de banques](#banking)).

Les écritures atteignent toujours la RAM, même là où une ROM est visible : un programme peut remplir la RAM cachée sous la ROM BASIC ou KERNAL sans rien commuter, mais doit masquer la ROM pour la relire. La zone d’entrées-sorties fait exception : quand elle est visible, les écritures vont aux circuits et non à la RAM située dessous.

Le circuit vidéo (VIC-II) a sa propre vue de la mémoire : il voit 16 Ko à la fois et lit toujours la RAM, sauf la ROM de caractères, qu’il trouve dans deux de ses quatre banques (voir [Banques du VIC-II](#vic-banks)).

## L’espace d’adressage {#address-space}

Le tableau montre la disposition par défaut, telle qu’elle se présente à la mise sous tension (port du processeur à `$37`, sans cartouche).

| Adresses | Taille | Contenu par défaut |
|---|---|---|
| `$0000-$00FF` | 256 octets | Page zéro : port du processeur, variables du BASIC et du KERNAL |
| `$0100-$01FF` | 256 octets | Pile du processeur |
| `$0200-$03FF` | 512 octets | Zone système : tampon de saisie, tables, vecteurs en RAM, tampon cassette |
| `$0400-$07FF` | 1 Ko | Écran texte (1000 octets) et pointeurs de sprites |
| `$0800-$9FFF` | 38 Ko | Programme BASIC, variables et chaînes |
| `$A000-$BFFF` | 8 Ko | ROM BASIC (RAM dessous) |
| `$C000-$CFFF` | 4 Ko | RAM libre, jamais recouverte par une ROM |
| `$D000-$DFFF` | 4 Ko | Entrées-sorties et RAM couleur, ou ROM de caractères, ou RAM |
| `$E000-$FFFF` | 8 Ko | ROM KERNAL (RAM dessous) |

## Page zéro et zone système {#system-area}

La première page (`$0000-$00FF`) est la **page zéro** : le 6510 y accède avec des instructions plus courtes et plus rapides, et c’est seulement là qu’il peut utiliser l’adressage indirect par un pointeur `($nn),Y`. Le BASIC et le KERNAL l’occupent presque entièrement. Les octets `$FB-$FE` ne sont pas utilisés par le système et accueillent d’habitude les pointeurs d’un programme en langage machine ; bien d’autres se libèrent quand le BASIC n’est pas utilisé.

La page 1 (`$0100-$01FF`) est la pile matérielle : `JSR`, `PHA` et les interruptions y empilent, à partir de `$01FF` en descendant. Son bas sert aussi d’espace de travail, la pile descendant rarement aussi loin : le BASIC y convertit les nombres en texte (`$00FF-$010A`), et les routines de la cassette y notent les erreurs de lecture (`$0100-$013E`).

Les pages 2 et 3 contiennent le tampon de saisie du BASIC, les tables des fichiers ouverts, le tampon clavier, des variables de l’éditeur d’écran et, à partir de `$0300`, une table de **vecteurs en RAM**. Le KERNAL et le BASIC sautent par ces vecteurs pour les interruptions et les principales routines d’entrée-sortie : un programme peut donc les détourner, par exemple le vecteur d’IRQ `$0314-$0315`. La routine KERNAL `RESTOR` (`$FF8A`) rétablit les valeurs par défaut.

## Mémoire libre {#free-memory}

Outre les 4 Ko de `$C000-$CFFF`, quelques endroits de la mémoire basse ne sont jamais touchés par le BASIC ni par le KERNAL :

| Adresses | Taille | Remarque |
|---|---|---|
| `$0002` | 1 octet | Octet inutilisé de la page zéro |
| `$FB-$FE` | 4 octets | Octets libres de la page zéro, pour deux pointeurs |
| `$02A7-$02FF` | 89 octets | Octets système inutilisés |
| `$0313` | 1 octet | Octet inutilisé entre le vecteur USR et le vecteur IRQ |
| `$0334-$033B` | 8 octets | Octets inutilisés après les vecteurs en RAM |
| `$033C-$03FB` | 192 octets | Tampon cassette : libre tant qu’aucune opération sur cassette n’a lieu |
| `$03FC-$03FF` | 4 octets | Octets inutilisés après le tampon cassette |
| `$07E8-$07F7` | 16 octets | Entre l’écran par défaut et les pointeurs de sprites |

Un programme qui ne revient pas au BASIC peut aussi prendre la plupart des octets de travail du BASIC en page zéro (`$03-$8F`) ; ceux du KERNAL (`$90-$FA`) restent occupés tant que sa routine d’interruption ou ses routines d’entrée-sortie tournent. L’ouverture d’un fichier RS-232 prend 512 octets en haut de la mémoire BASIC pour ses tampons.

## Mémoire du BASIC {#basic-memory}

Un programme BASIC commence en `$0801` (l’octet en `$0800` doit valoir zéro). Après le texte du programme viennent les variables simples, puis les tableaux ; les chaînes sont rangées depuis le haut de la mémoire BASIC (`$9FFF`) en descendant. Des pointeurs de la page zéro décrivent cette disposition :

| Pointeur | Adresse | Désigne |
|---|---|---|
| `TXTTAB` | `$2B-$2C` | Début du texte du programme |
| `VARTAB` | `$2D-$2E` | Début des variables simples (fin du programme) |
| `ARYTAB` | `$2F-$30` | Début des tableaux |
| `STREND` | `$31-$32` | Fin des tableaux, premier octet libre |
| `FRETOP` | `$33-$34` | Bas de la zone des chaînes |
| `MEMSIZ` | `$37-$38` | Haut de la mémoire BASIC, plus un (`$A000`) |

Abaisser `MEMSIZ` (puis exécuter `CLR`) protège du BASIC la RAM située au-dessus : c’est une façon courante de réserver de la place pour du code machine ou des graphismes.
