# Volume et échantillons {#volume}

Les 4 bits de poids faible de `$D418` règlent le volume général du circuit, de 0 (silence) à 15 (maximum). Le même registre contient les [modes du filtre](#filter-modes) et 3OFF dans ses bits de poids fort : chaque écriture doit donc porter les deux moitiés :

```text
lda filtermode     // copie des bits de poids fort, gardée en RAM
ora #$0f           // volume 15
sta $d418
```

## Volume général {#master-volume}

Le volume s’applique à tout : les trois voix, directes ou filtrées, et l’entrée externe. Rien ne s’entend tant qu’il vaut 0, sa valeur après une réinitialisation ; un programme qui produit du son doit d’abord le régler. Le KERNAL écrit 0 dans `$D418` à chaque réinitialisation et sur RUN/STOP + RESTORE (routine `IOINIT`), et ne touche à aucun autre registre du SID : fréquences, enveloppes et registres de contrôle gardent leur contenu, d’où l’effacement des 25 registres au début des [recettes](#recipes). Les lecteurs le mettent en général à 15 et façonnent l’intensité avec les enveloppes ; un fondu de sortie sur tout un morceau s’obtient en le baissant pas à pas.

Sur le 6581 surtout, le volume s’applique aussi à une tension continue constante du circuit (voir plus bas) : le modifier déplace le niveau de sortie même quand les voix sont muettes.

## Jouer des échantillons par le volume {#digis}

Sur le 6581, la sortie du circuit porte une tension continue constante : même avec toutes les voix muettes, changer le volume change le niveau de sortie, et chaque écriture dans `$D418` produit un petit clic. Écrire rapidement dans le volume les valeurs successives d’un son enregistré le restitue : c’est la méthode classique pour jouer des **échantillons numérisés** (« digis ») sur un C64, avec 4 bits de résolution.

Principe :

- les échantillons sont rangés sous forme de valeurs de 4 bits, souvent deux par octet ;
- une interruption de minuterie, souvent une NMI d’une minuterie du CIA 2, se déclenche à la fréquence de restitution (en général quelques kHz) et écrit l’échantillon suivant dans les bits de poids faible de `$D418`, en conservant les bits du filtre dans les bits de poids fort ;
- la musique des trois voix peut continuer en même temps.

Chaque échantillon coûte une interruption : une restitution à fréquence élevée prend donc une grande part du temps du processeur, et les « bad lines » et les sprites du VIC-II rendent la cadence irrégulière si le programme n’en tient pas compte.

Sur le **8580**, la tension continue est très faible et cette technique est presque inaudible. Les programmes qui doivent jouer des échantillons sur les deux modèles utilisent d’autres techniques, hors du cadre de ce manuel.

Pour la même raison, un 6581 produit un clic quand un programme règle le volume pour la première fois, au début d’un morceau.
