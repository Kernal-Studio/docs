# Le SID {#overview}

Le SID (Sound Interface Device) est le circuit sonore du Commodore 64. Il possède trois **voix**, chacune formée d’un oscillateur qui produit une forme d’onde et d’un générateur d’enveloppe qui en règle le volume au fil du temps. Les voix sont mélangées, éventuellement à travers un **filtre** programmable, et le résultat passe par un volume général avant la sortie audio. Le circuit lit aussi deux potentiomètres (paddles, souris) et permet au processeur de lire la forme d’onde et l’enveloppe de la voix 3.

Le SID est cadencé par l’horloge du système : 985 248 Hz sur une machine PAL, 1 022 727 Hz sur une machine NTSC. Toutes les fréquences et toutes les durées de ce manuel dépendent de cette horloge : les mêmes valeurs de registre donnent donc une note un peu plus grave en PAL qu’en NTSC.

Ses registres se trouvent dans la zone d’entrées-sorties en `$D400`, visible seulement quand les entrées-sorties sont présentes (le cas par défaut ; voir [Commutation de banques](c64-memory#banking)).

## Carte des registres {#register-map}

Le SID possède 29 registres, de `$D400` à `$D41C`. Les trois voix ont les mêmes sept registres, espacés de 7 octets : la voix 1 en `$D400`, la voix 2 en `$D407`, la voix 3 en `$D40E`.

| Adresse | Voix 1 | Voix 2 | Voix 3 | Contenu |
|---|---|---|---|---|
| +0 | `$D400` | `$D407` | `$D40E` | Fréquence, octet bas |
| +1 | `$D401` | `$D408` | `$D40F` | Fréquence, octet haut |
| +2 | `$D402` | `$D409` | `$D410` | Largeur d’impulsion, octet bas |
| +3 | `$D403` | `$D40A` | `$D411` | Largeur d’impulsion, quartet haut (bits 0-3) |
| +4 | `$D404` | `$D40B` | `$D412` | Contrôle : forme d’onde, GATE, SYNC, RING, TEST |
| +5 | `$D405` | `$D40C` | `$D413` | Attaque (bits 4-7), déclin (bits 0-3) |
| +6 | `$D406` | `$D40D` | `$D414` | Maintien (bits 4-7), relâchement (bits 0-3) |

Les autres registres sont communs à tout le circuit :

| Adresse | Nom | Accès | Contenu |
|---|---|---|---|
| `$D415` | FC LO | écriture | Fréquence de coupure du filtre, bits 0-2 |
| `$D416` | FC HI | écriture | Fréquence de coupure du filtre, bits 3-10 |
| `$D417` | RES/FILT | écriture | Résonance (bits 4-7) ; voix envoyées au filtre (bits 0-2), entrée externe (bit 3) |
| `$D418` | MODE/VOL | écriture | Volume (bits 0-3) ; passe-bas (bit 4), passe-bande (bit 5), passe-haut (bit 6) ; 3OFF (bit 7) |
| `$D419` | POTX | lecture | Potentiomètre X |
| `$D41A` | POTY | lecture | Potentiomètre Y |
| `$D41B` | OSC3 | lecture | Forme d’onde de la voix 3, 8 bits de poids fort |
| `$D41C` | ENV3 | lecture | Enveloppe de la voix 3 |

Chaque registre a une page détaillant ses bits dans la carte mémoire, par exemple [`$D404` VCREG1](c64-memory#vcreg1), [`$D418` SIGVOL](c64-memory#sigvol) ou [`$D41B` RANDOM](c64-memory#random).

## Copies et adresses inutilisées {#mirrors}

Le SID ne décode que les 5 bits de poids faible de l’adresse. Les 32 octets `$D400-$D41F` se répètent donc tous les 32 octets jusqu’en `$D7FF` : écrire en `$D420` revient à écrire en `$D400`, et `$D51B` lit OSC3. Les programmes utilisent `$D400-$D41C` ; les copies ne comptent que lorsqu’une boucle ou un pointeur y déborde par erreur.

Les adresses `$D41D-$D41F` (et leurs copies) ne contiennent aucun registre.

La plage `$D400-$D7FF` est reliée à l’unique SID de la machine. Les extensions qui ajoutent un second SID le placent en général dans cette plage (en `$D420`, `$D500`…) ou dans les zones d’entrées-sorties en `$DE00` et `$DF00` ; cela demande une machine modifiée ou une cartouche.

## Lecture des registres {#reading-registers}

Seuls les quatre derniers registres peuvent être lus : POTX, POTY, OSC3 et ENV3. Les 25 premiers sont en **écriture seule** : les lire ne renvoie pas ce qui y a été écrit. Sur un vrai circuit, la lecture renvoie la dernière valeur écrite dans le SID, qui s’efface au bout d’un moment ; un programme ne doit pas en dépendre.

Conséquences pour un programme :

- Garder en RAM une copie de tout registre dont la valeur doit être modifiée bit par bit (registres de contrôle, `$D417`, `$D418`), et écrire l’octet entier depuis cette copie.
- Les instructions qui lisent puis écrivent leur opérande (`INC`, `DEC`, `ASL`, `ROL`, `LSR`, `ROR`) donnent des résultats imprévisibles sur un registre du SID. `INC $D401` n’élève pas la note d’un cran.

## 6581 et 8580 {#models}

Deux modèles de SID ont équipé le C64 :

- le **6581**, dans les premières machines (à partir de 1982) ;
- le **8580**, dans les machines plus récentes (le C64C, à partir de 1987 environ).

Les deux ont les mêmes registres et la même partie numérique (oscillateurs, enveloppes), mais ne sonnent pas pareil :

| | 6581 | 8580 |
|---|---|---|
| Formes d’onde combinées | faibles, beaucoup presque muettes | plus fortes et plus pleines |
| Coupure du filtre | courbe en S, différente sur chaque circuit | presque linéaire, semblable d’un circuit à l’autre |
| Filtre à fort niveau | sature | reste propre |
| Clics du registre de volume (échantillons) | nettement audibles | presque inaudibles |
| OSC3 | valeur courante | un cycle en retard |

Une musique écrite sur un modèle sonne souvent faux sur l’autre, surtout à cause du filtre. Quand un morceau vise un modèle, l’indiquer ; quand il doit fonctionner sur les deux, éviter de compter sur la coupure exacte du filtre et sur les formes d’onde combinées.
