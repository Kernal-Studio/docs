# Filtre {#filter}

Le SID possède un filtre programmable, commun aux trois voix. Chaque voix peut passer par lui ou aller directement à la sortie. C’est un filtre à variables d’état à deux pôles, avec trois sorties, passe-bas, passe-bande et passe-haut, utilisables seules ou ensemble. Il donne leur caractère à de nombreuses musiques du C64, et c’est aussi la partie du circuit qui diffère le plus entre le 6581 et le 8580.

| Registre | Bits | Contenu |
|---|---|---|
| `$D415` | 0-2 | Coupure, bits 0-2 |
| `$D416` | 0-7 | Coupure, bits 3-10 |
| `$D417` | 0 | Voix 1 à travers le filtre |
| | 1 | Voix 2 à travers le filtre |
| | 2 | Voix 3 à travers le filtre |
| | 3 | Entrée externe à travers le filtre |
| | 4-7 | Résonance (0-15) |
| `$D418` | 4 | Sortie passe-bas active |
| | 5 | Sortie passe-bande active |
| | 6 | Sortie passe-haut active |
| | 7 | 3OFF : voix 3 coupée de la sortie directe |

`$D417` et `$D418` regroupent chacun plusieurs réglages et, comme tous les registres du SID, ne peuvent pas être relus : garder une copie en RAM et écrire l’octet entier (voir [Lecture des registres](#reading-registers)).

## Fréquence de coupure {#cutoff}

La coupure est une valeur de 11 bits (0 à 2047). Ses 3 bits de poids faible sont dans `$D415`, ses 8 bits de poids fort dans `$D416`. Pour écrire une valeur, ranger ses 3 bits de poids faible dans `$D415` et la valeur divisée par 8 dans `$D416`. Beaucoup de programmes n’écrivent que `$D416`, ce qui donne 256 pas, assez pour des balayages ; `$D415` affine le réglage.

La fréquence obtenue dépend du modèle :

- **8580** : presque linéaire, environ 30 Hz + 9 Hz par pas, jusqu’à 18 kHz environ pour 2047. Deux 8580 sonnent à peu près pareil.
- **6581** : une courbe en S. Les valeurs les plus basses donnent toutes une coupure de quelques centaines de hertz, les valeurs moyennes montent rapidement, et le haut atteint la limite de l’audition. La courbe varie beaucoup d’un circuit à l’autre : la même valeur peut sonner étouffée sur un 6581 et ouverte sur un autre.

Une coupure que le programme fait varier à chaque image donne le balayage de filtre classique. [ENV3](#env3) peut la piloter pour que le filtre suive l’enveloppe de la voix 3.

## Résonance {#resonance}

Les bits 4-7 de `$D417` règlent la résonance, de 0 à 15. La résonance renforce les fréquences proches de la coupure : à 0 le filtre est doux, à 15 il produit une crête marquée, qui fait « siffler » les balayages.

## Routage {#filter-routing}

Les bits 0-3 de `$D417` choisissent ce qui passe par le filtre : les voix 1, 2, 3 et l’entrée externe (une entrée audio du circuit, amenée à la broche 5 de la prise audio/vidéo du C64). Toute source dont le bit vaut 0 va directement à la sortie.

Une voix envoyée au filtre ne s’entend qu’à travers les sorties du filtre choisies dans `$D418`. Avec une voix envoyée au filtre et aucune sortie choisie (bits 4-6 de `$D418` tous à 0), cette voix est muette.

Le filtre reçoit la somme de ses sources : deux voix envoyées au filtre sont filtrées ensemble, avec les mêmes réglages.

## Modes du filtre et 3OFF {#filter-modes}

Les bits 4-6 de `$D418` choisissent les sorties du filtre à mélanger :

| Bits 6-4 | Mode | Effet |
|---|---|---|
| `001` | passe-bas | garde ce qui est sous la coupure (12 dB par octave) : basses, sons étouffés |
| `010` | passe-bande | garde une bande autour de la coupure (6 dB par octave de chaque côté) : sons fins, nasillards |
| `100` | passe-haut | garde ce qui est au-dessus de la coupure (12 dB par octave) : sons fins, brillants |
| `101` | coupe-bande | passe-bas + passe-haut : retire une bande autour de la coupure |
| `011`, `110`, `111` | combinaisons | autres formes, moins utilisées |

Les sorties passe-bas et passe-haut sont **inversées** par rapport aux voix qui vont directement à la sortie ; la sortie passe-bande ne l’est pas. Quand le même signal s’entend à la fois filtré et non filtré (deux voix jouant la même chose, l’une à travers le filtre), les deux peuvent s’annuler en partie au lieu de s’additionner.

**3OFF** (bit 7 de `$D418`) retire la voix 3 de la sortie directe. Il n’agit que si la voix 3 n’est pas envoyée au filtre. La voix 3 continue de tourner : son oscillateur et son enveloppe restent lisibles par [OSC3](#osc3) et [ENV3](#env3), ou utilisables comme source de [synchronisation](#sync) et de [modulation en anneau](#ring-modulation). C’est le réglage habituel quand la voix 3 sert de modulateur ou de générateur de nombres aléatoires.

## Filtres du 6581 et du 8580 {#filter-models}

| | 6581 | 8580 |
|---|---|---|
| Courbe de coupure | en S, quelques centaines de hertz en bas, différente sur chaque circuit | presque linéaire, de 30 Hz à 18 kHz environ |
| Distorsion | le filtre sature à fort niveau : les voix filtrées fortes sonnent rugueuses, « sales » | reste propre |
| Ensemble | plus chaud, moins prévisible | plus net, plus constant |

Les musiques écrites pour le 6581 exploitent souvent sa distorsion et sa courbe à dessein ; jouées sur un 8580, leurs parties filtrées peuvent sonner maigres ou trop brillantes. Les musiques écrites pour le 8580 peuvent sonner étouffées sur un 6581. Un programme qui doit bien sonner sur les deux peut choisir ses valeurs de filtre selon le modèle, qu’il sait détecter : les tests habituels lisent OSC3 juste après avoir choisi une forme d’onde combinée, dont les valeurs diffèrent entre les deux circuits.
