# Clavier et manettes {#input}

Le clavier et les deux ports de manettes partagent les lignes du CIA 1 ; les entrées analogiques des ports de manettes vont au SID. Ce chapitre donne les tables dont un programme a besoin pour les lire directement. Le [manuel des CIA](cia#keyboard) explique plus en détail l’électronique des ports.

## La matrice du clavier {#keyboard-matrix}

Les 64 touches (toutes sauf RESTORE) sont aux croisements de 8 colonnes et 8 lignes. Les colonnes sont reliées au port A du CIA 1 (`$DC00`, [CIAPRA](c64-memory#ciapra)), réglé en sortie ; les lignes au port B (`$DC01`, [CIAPRB](c64-memory#ciaprb)), réglé en entrée. Pour lire une colonne, écrire dans `$DC00` un octet avec son bit à 0 et les autres à 1 (la valeur figure sous chaque colonne ci-dessous), puis lire `$DC01` : chaque bit de ligne à 0 est une touche enfoncée dans cette colonne.

Le nombre après chaque touche est son code de matrice, colonne × 8 + ligne, le code que le KERNAL garde en `$CB` et `$C5`.

| | PA0 (`$FE`) | PA1 (`$FD`) | PA2 (`$FB`) | PA3 (`$F7`) | PA4 (`$EF`) | PA5 (`$DF`) | PA6 (`$BF`) | PA7 (`$7F`) |
|---|---|---|---|---|---|---|---|---|
| PB0 | INST/DEL (0) | 3 (8) | 5 (16) | 7 (24) | 9 (32) | `+` (40) | £ (48) | 1 (56) |
| PB1 | RETURN (1) | W (9) | R (17) | Y (25) | I (33) | P (41) | `*` (49) | ← (57) |
| PB2 | CRSR → (2) | A (10) | D (18) | G (26) | J (34) | L (42) | `;` (50) | CTRL (58) |
| PB3 | F7 (3) | 4 (11) | 6 (19) | 8 (27) | 0 (35) | `-` (43) | CLR/HOME (51) | 2 (59) |
| PB4 | F1 (4) | Z (12) | C (20) | B (28) | M (36) | `.` (44) | SHIFT droit (52) | ESPACE (60) |
| PB5 | F3 (5) | S (13) | F (21) | H (29) | K (37) | `:` (45) | `=` (53) | C= (61) |
| PB6 | F5 (6) | E (14) | T (22) | U (30) | O (38) | `@` (46) | ↑ (54) | Q (62) |
| PB7 | CRSR ↓ (7) | SHIFT gauche (15) | X (23) | V (31) | N (39) | `,` (47) | `/` (55) | RUN/STOP (63) |

Remarques :

- CRSR ← et CRSR ↑ sont CRSR → et CRSR ↓ avec SHIFT ; F2, F4, F6 et F8 sont F1, F3, F5 et F7 avec SHIFT. Le clavier n’a pas d’autres touches pour eux.
- SHIFT LOCK est un interrupteur à verrouillage câblé en parallèle avec SHIFT gauche : le programme ne peut pas les distinguer.
- Trois touches enfoncées aux coins d’un rectangle font paraître enfoncé le quatrième coin (« ghosting ») : la matrice n’a pas de diodes. Voir [touches fantômes](cia#ghosting).
- La matrice peut aussi se lire dans l’autre sens : lignes en sortie, colonnes en entrée.

## RESTORE {#restore}

RESTORE n’est pas dans la matrice : elle est reliée, par un petit circuit d’impulsion, à la ligne NMI du processeur, partagée avec le CIA 2. Un appui donne une NMI, quelles que soient les interruptions masquées. Le gestionnaire de NMI du KERNAL laisse d’abord une [cartouche](#cbm80) prendre la main ; sinon, si RUN/STOP est enfoncée au même moment, il réinitialise les circuits d’entrées-sorties et l’écran et revient à l’invite du BASIC sans effacer le programme (RUN/STOP + RESTORE). Un programme qui change le vecteur NMI en `$0318` (NMINV) peut ignorer la touche ou lui donner un autre usage. Voir aussi [la touche RESTORE](kernal#restore-key).

## Variables clavier du KERNAL {#keyboard-variables}

Le KERNAL parcourt la matrice dans son gestionnaire d’interruption, 60 fois par seconde (routine [SCNKEY](kernal#scnkey)), change la touche en code PETSCII (voir [codes du clavier](charsets#keyboard-codes)) et la range dans un tampon lu par [GETIN](kernal#getin).

| Adresse | Nom | Contenu |
|---|---|---|
| `$C5` | [LSTX](c64-memory#lstx) | Code de matrice de la touche trouvée au balayage précédent ; 64 = aucune |
| `$C6` | [NDX](c64-memory#ndx) | Nombre de caractères en attente dans le tampon du clavier |
| `$CB` | [SFDX](c64-memory#sfdx) | Code de matrice de la touche trouvée à ce balayage ; 64 = aucune |
| `$F5-$F6` | [KEYTAB](c64-memory#keytab) | Adresse de la table qui change les codes de matrice en PETSCII, choisie selon les touches de modification |
| `$0277-$0280` | [KEYD](c64-memory#keyd) | Tampon du clavier, 10 octets, premier caractère en tête |
| `$0289` | [XMAX](c64-memory#xmax) | Taille permise pour le tampon, 10 par défaut (10 au plus) |
| `$028A` | [RPTFLG](c64-memory#rptflg) | Répétition des touches : `$00` seuls espace, flèches du curseur et INST/DEL se répètent (par défaut) ; `$80` toutes les touches ; `$40` aucune |
| `$028B` | [KOUNT](c64-memory#kount) | Décompte entre deux répétitions |
| `$028C` | DELAY | Décompte avant la première répétition |
| `$028D` | [SHFLAG](c64-memory#shflag) | Touches de modification enfoncées : bit 0 SHIFT, bit 1 C=, bit 2 CTRL |
| `$028E` | [LSTSHF](c64-memory#lstshf) | Touches de modification du balayage précédent, pour ne changer de jeu de caractères qu’une fois |
| `$028F-$0290` | [KEYLOG](c64-memory#keylog) | Vecteur de la routine qui choisit la table de décodage : un point d’accroche pour des claviers particuliers |
| `$0291` | [MODE](c64-memory#mode) | `$00` : SHIFT + C= change de jeu de caractères ; `$80` : bloqué |

Les touches de modification (les deux SHIFT, C=, CTRL) ne donnent pas de code de matrice : elles mettent seulement des bits de `$028D` à 1. Un programme peut taper à la place de l’utilisateur en écrivant jusqu’à 10 codes PETSCII en `$0277` et leur nombre en `$C6` : ils sont lus comme s’ils avaient été tapés, une fois le programme revenu au BASIC (par exemple `RUN` suivi du code 13).

## Joysticks {#joysticks}

Un joystick, ce sont cinq interrupteurs reliés à la masse, lus par le CIA 1 : le joystick 2 sur le port A (`$DC00`), le joystick 1 sur le port B (`$DC01`). Un bit se lit 0 quand son interrupteur est fermé.

| Bit | Valeur seul | Interrupteur |
|---|---|---|
| 0 | `$01` | Haut |
| 1 | `$02` | Bas |
| 2 | `$04` | Gauche |
| 3 | `$08` | Droite |
| 4 | `$10` | Tir |

Comme ils partagent les lignes du clavier :

- Le joystick 1 tire des lignes à l’état bas : pendant un balayage du clavier, il ressemble à des touches (son bouton de tir apparaît comme ESPACE, C=… selon la colonne balayée). Le bouger à l’invite du BASIC tape des caractères.
- Le joystick 2 tire des colonnes à l’état bas : seul, il est invisible pour le balayage, mais avec une touche enfoncée en même temps il peut faire voir une mauvaise touche.
- Pour lire proprement le joystick 2, les bits 0-4 de `$DC00` doivent avoir été écrits à 1 (le KERNAL laisse `$7F`) ; pour lire le joystick 1 sans gêne du clavier, écrire d’abord `$FF` dans `$DC00`.

C’est pourquoi la plupart des jeux lisent le joystick 2. Voir [joysticks et clavier](cia#joystick-conflicts) pour les détails.

## Paddles {#paddles}

Un paddle est un potentiomètre de 470 kΩ avec un bouton de tir. Un port de manettes en accepte deux : le paddle X sur la ligne POT X et le paddle Y sur POT Y. Le SID mesure les lignes et donne une valeur de 0 à 255 :

| Registre | Nom | Contenu |
|---|---|---|
| `$D419` | [POTX](c64-memory#potx) | Position du paddle X du port choisi |
| `$D41A` | POTY | Position du paddle Y du port choisi |

Le SID n’a qu’une paire d’entrées. Un commutateur analogique choisit le port mesuré, piloté par les bits 6 et 7 du port A du CIA 1 (`$DC00`) :

| Bits 7-6 de `$DC00` | Port mesuré |
|---|---|
| `%01` | Port de manettes 1 |
| `%10` | Port de manettes 2 |

- Le SID charge et décharge un condensateur à travers le paddle en un cycle de 512 cycles d’horloge ; la valeur lue change une fois par cycle. Après un changement de port, attendre au moins deux cycles (environ 1 000 cycles du processeur) avant de lire.
- Le KERNAL réécrit `$DC00` en balayant le clavier : lire les paddles avec les interruptions masquées ou depuis un gestionnaire d’interruption.
- Tourner un paddle dans le sens des aiguilles d’une montre baisse sa valeur. Une ligne sans rien de branché se lit `$FF`.
- Les boutons de tir sont sur des lignes du joystick : paddle X sur la ligne gauche (bit 2), paddle Y sur la ligne droite (bit 3), dans `$DC01` pour le port 1 et `$DC00` pour le port 2, 0 quand ils sont enfoncés.

Dans Kernal Studio, la souris du PC au-dessus de l’écran du C64, ou le paddle à l’écran du panneau Manette, tourne le paddle X d’un port réglé sur paddles ; le paddle Y se lit `$FF`. Le côté SID est détaillé dans [Paddles](sid#paddles).

## La souris 1351 {#mouse-1351}

La souris Commodore 1351 a deux modes. Tenue avec son bouton droit enfoncé à la mise sous tension, elle se comporte comme un joystick. Sinon elle est en **mode proportionnel**, celui qu’utilisent les programmes : elle pilote les lignes POT de façon que le SID lise deux compteurs de déplacement au lieu d’une position.

| Registre | Bits 1-6 | Bit 0 | Bit 7 |
|---|---|---|---|
| `$D419` (POTX) | Compteur horizontal, modulo 64 | Bruit : à ignorer | À ignorer |
| `$D41A` (POTY) | Compteur vertical, modulo 64 (augmente quand la souris monte) | Bruit : à ignorer | À ignorer |

| Bouton | Ligne | Lu dans |
|---|---|---|
| Gauche | Tir (bit 4) | `$DC01` pour le port 1, `$DC00` pour le port 2 |
| Droit | Haut (bit 0) | Même registre |

Pour suivre la souris, lire les deux registres régulièrement (une fois par image est courant) et calculer la différence avec les valeurs précédentes, modulo 128. Une différence de `$00` à `$3F` est un déplacement dans le sens positif, de `$40` à `$7F` un déplacement dans l’autre sens ; la décaler d’un bit vers la droite donne des pas, puisque le bit 0 est du bruit. Les compteurs ne changent qu’une fois par mesure de 512 cycles, et le port se choisit par `$DC00` comme pour les paddles. Plus de détails dans [Souris 1351](sid#mouse).

Dans Kernal Studio, un port réglé sur une souris 1351 suit la souris du PC tant que le pointeur est au-dessus de l’écran du C64 ; les boutons gauche et droit du PC sont ceux de la 1351.
