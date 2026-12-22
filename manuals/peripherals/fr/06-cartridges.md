# Cartouches {#cartridges}

Une cartouche se branche sur le port d’extension. Elle peut placer jusqu’à 16 Ko de ROM dans l’espace d’adressage du C64 sans aucun chargement, répondre dans deux pages d’entrées-sorties, et changer à tout moment ce qu’elle présente par commutation de banques. Jeux, utilitaires, langages de programmation et cartouches de gel sont venus ainsi.

## EXROM, GAME et les modes de mémoire {#cartridge-modes}

Deux lignes du port d’extension, EXROM et GAME, vont au PLA, qui décide de ce que le processeur voit à chaque adresse. Toutes deux sont tirées à l’état haut dans le C64 : une cartouche en tire une ou les deux à l’état bas pour apparaître. Avec le port du processeur à sa valeur habituelle (`$37` : LORAM, HIRAM et CHAREN à 1), les quatre combinaisons donnent :

| EXROM | GAME | Mode | `$8000-$9FFF` | `$A000-$BFFF` | `$E000-$FFFF` |
|---|---|---|---|---|---|
| haut | haut | Pas de cartouche | RAM | ROM du BASIC | ROM du KERNAL |
| bas | haut | 8K | ROML | ROM du BASIC | ROM du KERNAL |
| bas | bas | 16K | ROML | ROMH | ROM du KERNAL |
| haut | bas | Ultimax | ROML | rien | ROMH |

- **ROML** est la fenêtre de la cartouche en `$8000-$9FFF`, **ROMH** celle en `$A000-$BFFF`, ou en `$E000-$FFFF` en mode Ultimax.
- En modes 8K et 16K, les bits LORAM et HIRAM de `$01` comptent toujours : ROML demande les deux à 1, ROMH en `$A000` demande HIRAM. Un programme peut ainsi masquer la cartouche et utiliser la RAM dessous. Les écritures dans les fenêtres vont toujours dans la RAM du dessous.
- Le mode **Ultimax** reproduit la machine Commodore MAX : seul `$0000-$0FFF` est en RAM, `$1000-$7FFF` et `$A000-$CFFF` sont vides (une lecture donne ce qui traîne sur le bus), les entrées-sorties restent en `$D000`, et la cartouche fournit les vecteurs du processeur en `$FFFA-$FFFF`. Le VIC-II voit alors les 4 Ko du haut de ROMH en `$3000-$3FFF` de chacune de ses banques. Les cartouches de gel utilisent ce mode pour prendre la main sur la machine.

Voir aussi [Cartouches](c64-memory#cartridges) dans le manuel de la carte mémoire.

## Démarrage : la signature CBM80 {#cbm80}

Une cartouche 8K ou 16K ne remplace pas le KERNAL, qui doit donc lui passer la main. À la réinitialisation, avant toute autre chose, il compare `$8004-$8008` aux octets `$C3 $C2 $CD $38 $30` (« CBM80 » avec les lettres en majuscules décalées). S’ils correspondent, il saute par le vecteur en `$8000` :

| Adresse | Contenu |
|---|---|
| `$8000-$8001` | Adresse de démarrage à froid, appelée à la réinitialisation |
| `$8002-$8003` | Adresse de démarrage à chaud, appelée par la touche RESTORE |
| `$8004-$8008` | `$C3 $C2 $CD $38 $30` |
| `$8009` | Code ou données de la cartouche |

Au démarrage à froid, les interruptions sont masquées, le pointeur de pile vaut `$FF` et le mode décimal est coupé, mais rien d’autre n’est prêt : ni les CIA, ni le VIC-II, ni les variables du KERNAL ne sont initialisés. Une cartouche qui veut l’environnement habituel appelle elle-même les routines de la réinitialisation normale (voir la [recette](#recipe-cartridge)).

Sur une NMI (la touche RESTORE, ou le CIA 2), le KERNAL empile A, X et Y, puis vérifie la même signature : si elle est là, il saute par `$8002`, les trois registres toujours sur la pile. Sans la signature, une cartouche en mode 8K ou 16K est visible mais jamais lancée : le BASIC démarre comme d’habitude.

Une cartouche Ultimax n’a pas besoin de signature : sa ROMH contient le vecteur de réinitialisation en `$FFFC`, et le processeur démarre là.

## I/O 1 et I/O 2 {#cartridge-io}

Les pages `$DE00-$DEFF` (I/O 1) et `$DF00-$DFFF` (I/O 2) appartiennent au port d’extension : un accès y met la ligne I/O 1 ou I/O 2 à l’état bas. Les cartouches à banques y placent leurs registres ; certaines y mettent de la RAM ou une page de ROM en I/O 2. Sans périphérique qui réponde, une lecture donne le dernier octet laissé sur le bus, en général lu par le VIC-II. Les registres sont souvent en écriture seule, et comme les lignes d’adresse ne sont que partiellement décodées, un registre répond en général à toutes les adresses de sa page.

## Générique, 8K, 16K et Ultimax (type 0) {#cart-generic}

Ni banques ni registre : une ROM de 8 Ko en `$8000`, deux en `$8000` et `$A000` (ou une puce de 16 Ko), ou pour l’Ultimax une ROM de 8 Ko en `$E000` (ou 4 Ko en `$F000`) avec éventuellement une autre en `$8000`. Le mode vient des octets EXROM et GAME de l’[en-tête CRT](#crt). La plupart des premiers jeux et utilitaires sont de ce type.

## Action Replay (type 1) {#cart-action-replay}

Une cartouche de gel : 32 Ko de ROM en quatre banques de 8 Ko, 8 Ko de RAM et un bouton de gel. Un registre en `$DE00` (répété dans tout I/O 1), en écriture seule :

| Bit | Effet |
|---|---|
| 0 | 1 : GAME à l’état bas |
| 1 | 1 : EXROM à l’état haut |
| 2 | 1 : désactive la cartouche jusqu’à la prochaine réinitialisation |
| 3-4 | Banque de ROM, la même en ROML et en ROMH |
| 5 | 1 : RAM au lieu de la ROM en ROML |
| 6 | 1 : termine le gel (relâche NMI) |
| 7 | Inutilisé |

Les bits 0-1 choisissent ainsi 8K (`%00`), 16K (`%01`), absente (`%10`) ou Ultimax (`%11`). `$DF00-$DFFF` montre la dernière page de la banque de ROM choisie, ou de la RAM quand le bit 5 est à 1. Comme la carte ne regarde pas la ligne R/W, une lecture de `$DE00` écrit aussi le registre, avec l’octet présent sur le bus. À la réinitialisation, le registre vaut 0 : mode 8K, banque 0, ROM.

L’appui sur **gel** met NMI à l’état bas et passe en mode Ultimax, banque 0 : le vecteur NMI de la cartouche en `$FFFA` lance le programme de gel, qui sauvegarde l’état de la machine et affiche son menu. NMI reste à l’état bas jusqu’à ce que ce programme écrive le bit 6. Dans Kernal Studio : Émulateur ▸ Cartouche ▸ Geler, ou le bouton de la barre d’outils à côté de celui de la cartouche.

## Simons' BASIC (type 4) {#cart-simons-basic}

16 Ko de ROM, en mode 16K à la réinitialisation. Lire n’importe quelle adresse de `$DE00-$DEFF` passe en mode 8K (ROMH absente, la ROM du BASIC de retour en `$A000`) ; y écrire repasse en mode 16K. L’extension appelle ainsi les routines de la ROM du BASIC. Le registre ne donne aucune valeur en lecture.

## Ocean (type 5) {#cart-ocean}

Jeux publiés par Ocean sur cartouche, de 128 Ko à 512 Ko, en banques de 8 Ko. Écrire en `$DE00` choisit la banque avec les bits 0 à 5 ; le bit 7 est toujours mis par les jeux et ne gêne pas. La même banque apparaît en `$8000` et en `$A000` : la cartouche fonctionne en mode 16K, sauf celles de 512 Ko, qui utilisent le mode 8K. Le registre est en écriture seule.

## Epyx FastLoad (type 10) {#cart-epyx}

8 Ko de ROM en `$8000`, avec une astuce pour disparaître : un condensateur garde la ROM présente. Chaque lecture de ROML ou de `$DE00-$DEFF` le décharge et rend la ROM visible (mode 8K) ; après environ 512 cycles sans telle lecture, il est chargé et la ROM disparaît (les deux lignes à l’état haut), laissant la RAM libre. Le code du chargeur rapide continue de lire la ROM pendant qu’il travaille. `$DF00-$DFFF` montre toujours la dernière page de la ROM, et du code placé là peut donc rallumer la cartouche.

## Magic Desk, Domark, HES Australia (type 19) {#cart-magic-desk}

Jusqu’à 128 Ko (certaines cartes amateurs récentes jusqu’à 1 Mo) en banques de 8 Ko en `$8000`, mode 8K. Écrire en `$DE00` choisit la banque avec les bits 0 à 6 ; le bit 7 à 1 désactive la cartouche (les deux lignes à l’état haut) jusqu’à la prochaine écriture avec le bit 7 à 0, ou une réinitialisation. Le registre est en écriture seule.

## EasyFlash (type 32) {#cart-easyflash}

Une cartouche moderne et réinscriptible : deux puces flash de 512 Ko, l’une pour ROML et l’autre pour ROMH, en 64 banques de 8 Ko chacune, et 256 octets de RAM.

| Registre | Effet |
|---|---|
| `$DE00` | Banque, de 0 à 63, pour les deux puces |
| `$DE02` | Contrôle (voir plus bas) |
| `$DF00-$DFFF` | 256 octets de RAM, conservés à la réinitialisation |

| Bit de `$DE02` | Effet |
|---|---|
| 0 | GAME : 1 = bas, quand le bit 2 vaut 1 |
| 1 | EXROM : 1 = bas |
| 2 | 0 : GAME suit le cavalier de démarrage (bas : Ultimax à la réinitialisation) ; 1 : GAME suit le bit 0 |
| 7 | Voyant |

Valeurs courantes : `$04` cartouche absente, `$06` mode 8K, `$07` mode 16K, `$05` Ultimax. À la réinitialisation, le cavalier met la carte en mode Ultimax avec la banque 0 : un programme de démarrage en `$E000` dans ROMH choisit quoi lancer. Les deux registres sont répétés dans tout I/O 1 et sont en écriture seule.

Les puces flash sont des AM29F040B : en mode Ultimax, les écritures en ROML et ROMH les atteignent, et un programme peut les effacer et les programmer avec les séquences de commandes habituelles (écritures de déverrouillage en `$x555` et `$x2AA`). Kernal Studio le permet, et Émulateur ▸ Cartouche ▸ Enregistrer la cartouche sous… écrit le résultat dans un fichier CRT.

## Magic Desk 16K (type 85) {#cart-magic-desk-16k}

Le registre de la Magic Desk sur une carte à banques de 16 Ko : ROML et ROMH viennent d’une même banque, en mode 16K. Écrire en `$DE00` choisit la banque avec les bits 0 à 6 ; le bit 7 désactive la cartouche. Utilisée par quelques grands jeux modernes.
