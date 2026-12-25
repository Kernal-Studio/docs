# Le débogueur {#debugger}

Le débogueur arrête le programme à l’endroit voulu et montre l’état de la machine. Il fonctionne en assembleur et en BASIC.

![Arrêt sur un point d’arrêt : source, écran, processeur, mémoire et surveillance](images/debugger.png)

## Pas à pas {#stepping}

| Commande | Touches | Effet |
|---|---|---|
| Pas à pas détaillé | F11 | une instruction, en entrant dans les sous-programmes |
| Pas à pas principal | F10 | une instruction ; un sous-programme est exécuté d’une traite |
| Pas sortant | Maj+F11 | exécute jusqu’à la fin du sous-programme |
| Exécuter jusqu’au curseur | Ctrl+F10 | exécute jusqu’à la ligne du curseur |
| Définir la prochaine instruction | Ctrl+Maj+F10 | continue à la ligne du curseur, sans exécuter ce qui sépare (assembleur) |
| Lancer | F8 | reprend |

L’éditeur suit le programme : la ligne sur le point d’être exécutée est mise en évidence.

## Points d’arrêt {#breakpoints}

Cliquer dans la marge de l’éditeur, ou appuyer sur **F9**, pour s’arrêter sur une ligne. Cliquer sur une ligne du panneau **Désassemblage** pour s’arrêter sur une adresse.

Le panneau **Points d’arrêt** les liste tous et en ajoute sur la mémoire : donner une adresse (`$D020`), une plage (`$0400-$07E7`) ou une étiquette, puis choisir **écriture**, **lecture** ou **lecture ou écriture**.

![Le panneau Points d’arrêt, entre la pile et l’écran](images/breakpoints.png)

Chaque point d’arrêt accepte :

- une **condition** : le programme ne s’arrête que si elle est vraie ;
- **à partir du passage** : le numéro du premier passage qui arrête. Les passages sont comptés.

Les points d’arrêt sont gardés avec le projet.

### Conditions {#conditions}

| Écriture | Signification |
|---|---|
| `x == 5` | le registre X vaut 5 ; aussi A, Y, SP, PC, P |
| `z == 1` | l’indicateur Z est à 1 ; aussi C, I, D, V, N |
| `[compteur] >= 3` | l’octet à l’étiquette `compteur` |
| `w[ptr] == $0400` | le mot (deux octets) à l’étiquette `ptr` |
| `a == 7 && [$d012] > 100` | les deux |

Opérateurs acceptés : `==`, `!=`, `<`, `<=`, `>`, `>=`, `&&`, `||`, `!`, `+`, `-`, `&`, `^` et la barre verticale.

## Surveillance {#watches}

Le panneau **Surveillance** suit des valeurs pendant l’exécution.

| Saisie | Affichage |
|---|---|
| `compteur` ou `$0830` | l’octet à cette adresse |
| `ptr,w` | le mot à cette adresse |
| `table,8` | 8 octets (16 au plus) |
| `[ptr] + 1` | le résultat d’une expression |

## Mémoire {#memory}

Le panneau **Mémoire** montre la mémoire telle que le processeur la voit (**Vue CPU**) ou la RAM elle-même, y compris sous les ROM (**RAM**). Les octets qui changent sont mis en évidence. Programme en pause, cliquer sur un octet pour le modifier. Un clic droit sur un octet y pose un point d’arrêt.

Sur C64 et C128, **Zones** colore les parties de la mémoire et explique les adresses connues quand le pointeur s’y arrête.

**Aller à** accepte une adresse, une étiquette, ou une étiquette et un décalage (`table+8`).

## Processeur, désassemblage, pile {#processor}

- **CPU 6510** : les registres et les indicateurs, modifiables en pause, avec la ligne et le cycle du raster.
- **Désassemblage** : les instructions en mémoire, avec les étiquettes du programme.
- **Pile** : les octets de la pile.
- **Historique d’exécution** : les 1 000 dernières instructions exécutées pendant que ce panneau est ouvert. Il dit comment le programme est arrivé là.
- **Port processeur et banking** : les ROM visibles.

## Image {#debug-picture}

**Afficher la position du faisceau**, au-dessus de l’écran, montre l’image entière avec ses bords cachés, et la place du faisceau d’électrons quand le programme est en pause. Au-dessus du faisceau se trouve l’image en cours de tracé ; au-dessous, la précédente.

![La position du faisceau à l’arrêt du programme](images/beam.png)

Le panneau **Mémoire du VIC-II** montre les sprites, les caractères, le bitmap et l’écran que la puce vidéo utilise à cet instant. Un sprite absent de l’écran mais présent ici est seulement mal placé, ou caché derrière autre chose.

![Les sprites utilisés par le VIC-II](images/vic-memory.png)

## Son {#debug-sound}

Le panneau **Voix du SID** montre, pour chaque voix, sa note, sa forme d’onde, son enveloppe et un oscilloscope.

![Deux des trois voix du SID](images/sid-voices.png)

## BASIC {#debug-basic}

Les points d’arrêt et le pas à pas vont ligne par ligne. La surveillance accepte des variables et des expressions : `SC`, `A$`, `T(3)`, `G*2`, `PEEK(828)`. Les conditions aussi : `I=5`, `A$="OUI"`.

![Un programme BASIC arrêté à la ligne 60, avec trois valeurs surveillées](images/basic-debugger.png)

## Le programme du lecteur de disquette {#debug-drive}

Le 1541 est un ordinateur à part entière. Quand le lecteur est allumé, trois panneaux montrent son processeur, son désassemblage et sa mémoire. Cliquer sur une ligne du désassemblage pour s’y arrêter ; Ctrl+Maj+F11 et Ctrl+Maj+F9 font le pas à pas détaillé et principal dans le lecteur.

![Les panneaux du 1541](images/drive-debugger.png)

## La calculatrice {#calculator}

**F6** ouvre une calculatrice qui montre une valeur en hexadécimal, décimal, octal et binaire à la fois, sur 8 à 64 bits, signée ou non. Cliquer sur un bit pour l’inverser. Les boutons de copie donnent la valeur telle qu’elle s’écrit dans un source.

![La calculatrice](images/calculator.png)
