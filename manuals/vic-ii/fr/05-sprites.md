# Sprites {#sprites}

Un sprite est une petite image de 24 × 21 pixels que le VIC-II dessine par-dessus ou par-dessous le graphisme, à n’importe quelle position, sans toucher à la mémoire d’écran. Il y en a huit, numérotés de 0 à 7. Chaque registre qui concerne tous les sprites a un bit par sprite, le bit n pour le sprite n :

| Registre | Bit n = 1 signifie |
|---|---|
| `$D015` | Le sprite n est affiché |
| `$D010` | Bit 8 de la position X du sprite n |
| `$D017` | Le sprite n est agrandi verticalement |
| `$D01D` | Le sprite n est agrandi horizontalement |
| `$D01C` | Le sprite n est multicolore |
| `$D01B` | Le sprite n est derrière le graphisme de premier plan |
| `$D01E` | Le sprite n a touché un autre sprite |
| `$D01F` | Le sprite n a touché le graphisme de premier plan |

## Formes et pointeurs {#sprite-pointers}

La forme d’un sprite occupe 63 octets : 21 lignes de 3 octets, l’octet de gauche en premier, bit 7 à gauche. Les formes se rangent sur des limites de 64 octets dans la banque du VIC-II : une banque en contient donc 256.

Les **pointeurs de sprites** sont les 8 derniers octets du kilo-octet de l’écran : écran + `$3F8` pour le sprite 0 jusqu’à écran + `$3FF` pour le sprite 7 (`$07F8-$07FF` avec l’écran par défaut). La forme du sprite n commence à l’adresse pointeur × 64 dans la banque. Le pointeur 13 par exemple désigne `$0340` dans la banque 0, dans le tampon cassette, emplacement classique d’un premier sprite.

Changer le pointeur suffit à animer un sprite : le VIC-II le relit à chaque ligne où le sprite est affiché. Comme les pointeurs suivent l’écran, deux écrans choisis par `$D018` donnent aussi deux jeux de pointeurs.

## Position {#sprite-positions}

Chaque sprite a une position X sur 9 bits (`$D000`, `$D002`… pour les bits 0-7, plus son bit de `$D010`) et une position Y sur 8 bits (`$D001`, `$D003`…). La position est celle du coin supérieur gauche, dans les coordonnées de [la fenêtre d’affichage](#window-size) :

| Coordonnée | Fenêtre de 40 × 25 | Sprite non agrandi entièrement visible |
|---|---|---|
| X | 24 à 343 | 24 à 320 |
| Y | 50 (haut) à 249 (bas) | 50 à 229 |

Un sprite en X = 24, Y = 50 se trouve exactement au coin supérieur gauche de la fenêtre de 25 rangées et 40 colonnes. Des valeurs plus petites le placent dans la bordure, où il est toujours dessiné (et caché par la bordure, sauf si elle a été [ouverte](#open-borders)).

Placer un sprite au-delà de X = 255 demande le bit 8 de `$D010`. Une position sur 16 bits s’écrit ainsi :

```asm
lda xpos            // octet de poids faible
sta $d000
lda $d010
and #%11111110
ldy xpos+1          // octet de poids fort, 0 ou 1
beq lowx
ora #%00000001
lowx:
sta $d010
```

## Agrandissement {#sprite-expansion}

Les bits de `$D017` (vertical) et `$D01D` (horizontal) doublent la taille d’un sprite dans ce sens : chaque pixel est dessiné deux fois plus haut ou deux fois plus large, jusqu’à 48 × 42. La résolution ne change pas, et la position donne toujours le coin supérieur gauche.

## Couleurs et sprites multicolores {#sprite-multicolor}

Un sprite normal a une seule couleur, son propre registre `$D027`-`$D02E`. Ses bits à 1 sont dessinés dans cette couleur, ses bits à 0 sont transparents.

Avec son bit à 1 dans `$D01C`, un sprite est **multicolore** : ses bits se lisent par paires, chacune donnant un pixel large de deux, la forme mesure donc 12 × 21 pixels larges :

| Paire de bits | Couleur |
|---|---|
| `%00` | Transparent |
| `%01` | `$D025`, commune à tous les sprites |
| `%10` | La couleur propre du sprite, `$D027` + n |
| `%11` | `$D026`, commune à tous les sprites |

## Priorités {#sprite-priority}

Entre sprites, l’ordre est fixe : le sprite 0 est devant le sprite 1, qui est devant le sprite 2, et ainsi de suite jusqu’au sprite 7, tout au fond. Seuls les pixels transparents laissent voir les sprites situés derrière.

Face au graphisme, chaque sprite a son bit dans `$D01B` :

- 0 : le sprite est devant tout le graphisme ;
- 1 : le sprite est derrière les pixels de **premier plan** du graphisme, et devant les pixels de fond (voir [Modes d’affichage](#display-modes) pour savoir quels pixels sont de premier plan dans chaque mode).

Les deux règles se combinent d’une façon parfois surprenante : un sprite de petit numéro placé derrière le graphisme cache quand même un sprite de numéro plus grand placé devant le graphisme ; là où le graphisme a des pixels de premier plan, il apparaît alors à la place des deux sprites.

## Collisions {#sprite-collisions}

Le VIC-II détecte les collisions pendant qu’il dessine, pixel par pixel, dans deux registres :

- `$D01E` (sprite-sprite) : les bits de tous les sprites dont des pixels non transparents ont rencontré ceux d’un autre sprite ;
- `$D01F` (sprite-fond) : les bits des sprites dont des pixels non transparents ont rencontré un pixel de premier plan du graphisme.

Les pixels transparents n’entrent jamais en collision, et les pixels de fond (y compris la paire multicolore `%01`) ne comptent pas pour `$D01F`. Les bits de priorité n’y changent rien : un sprite derrière le graphisme entre quand même en collision avec lui.

Les bits s’accumulent jusqu’à la **lecture** du registre, qui l’efface. Lire chaque registre une seule fois et garder la valeur. Une collision peut aussi déclencher une interruption (bits 1 et 2 de `$D019`, voir [Registres d’interruption](#interrupt-registers)) : l’indicateur d’interruption passe à 1 quand un registre de collision reçoit son premier bit après avoir été effacé, et non à chaque collision.

Un sprite non activé dans `$D015` n’entre en collision avec rien. La bordure, elle, n’empêche pas le test : elle est dessinée par-dessus les sprites après la détection, si bien que deux sprites qui se chevauchent sous la bordure mettent quand même leurs bits à 1 dans `$D01E`.

## Afficher plus de huit sprites {#multiplexing}

Le VIC-II ne lit chaque sprite que sur les lignes qu’il couvre. Une fois un sprite dessiné, une interruption raster située plus bas peut lui donner une nouvelle position Y, un nouveau pointeur et une nouvelle couleur : le même sprite réapparaît plus bas sur l’écran. Ce **multiplexage de sprites** permet aux jeux d’afficher des dizaines d’objets, avec deux limites : pas plus de huit sur une même ligne, et assez de temps entre la fin d’une utilisation et le début de la suivante pour réécrire les registres.

Chaque sprite affiché coûte des cycles au processeur sur chaque ligne où il apparaît (voir [DMA des sprites](#sprite-dma)).
