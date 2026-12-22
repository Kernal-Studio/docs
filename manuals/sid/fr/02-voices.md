# Voix {#voices}

Chacune des trois voix possède :

- un **oscillateur** : un accumulateur de 24 bits qui fixe la hauteur de la note, et quatre générateurs de formes d’onde qu’il alimente (voir [Formes d’onde](#waveforms)) ;
- un **générateur d’enveloppe** qui règle le volume de la voix au fil du temps (voir [Enveloppes](#envelopes)).

La forme d’onde, multipliée par l’enveloppe, forme la sortie de la voix. Elle va soit directement au mélangeur, soit à travers le [filtre](#filter).

## Oscillateur et fréquence {#frequency}

L’oscillateur est un accumulateur de 24 bits. À chaque cycle d’horloge, la valeur de fréquence sur 16 bits (`$D400-$D401` pour la voix 1) lui est ajoutée ; il repasse de `$FFFFFF` à 0. Un tour complet correspond à une période de la forme d’onde. La fréquence de sortie vaut donc :

```text
Hz = valeur × horloge / 16777216
valeur = Hz × 16777216 / horloge
```

avec l’horloge de la machine :

| Machine | Horloge | Hz par pas de la valeur | Valeur pour 1 Hz |
|---|---|---|---|
| PAL | 985 248 Hz | 0,0587 | 17,03 |
| NTSC | 1 022 727 Hz | 0,0610 | 16,40 |

La plus grande valeur, `$FFFF`, donne environ 3 848 Hz en PAL. La valeur 0 arrête l’oscillateur là où il se trouve : la forme d’onde reste à son niveau du moment.

L’octet bas s’écrit d’abord, puis l’octet haut, mais le circuit utilise chaque octet dès son écriture : entre les deux écritures, la voix joue brièvement une hauteur intermédiaire. En pratique, cela ne s’entend pas.

## Valeurs des notes {#note-table}

En gamme tempérée avec La4 = 440 Hz, les valeurs de l’octave 4 sont :

| Note | Hz | PAL | NTSC |
|---|---|---|---|
| Do4 (C4) | 261,63 | `$1167` | `$10C4` |
| Do♯4 (C♯4) | 277,18 | `$1270` | `$11C3` |
| Ré4 (D4) | 293,66 | `$1389` | `$12D1` |
| Ré♯4 (D♯4) | 311,13 | `$14B2` | `$13F0` |
| Mi4 (E4) | 329,63 | `$15ED` | `$151F` |
| Fa4 (F4) | 349,23 | `$173B` | `$1661` |
| Fa♯4 (F♯4) | 369,99 | `$189C` | `$17B6` |
| Sol4 (G4) | 392,00 | `$1A13` | `$191E` |
| Sol♯4 (G♯4) | 415,30 | `$1BA0` | `$1A9D` |
| La4 (A4) | 440,00 | `$1D45` | `$1C32` |
| La♯4 (A♯4) | 466,16 | `$1F02` | `$1DDF` |
| Si4 (B4) | 493,88 | `$20DA` | `$1FA6` |

Monter d’une octave double la valeur, descendre d’une octave la divise par deux. Une table complète pour un lecteur de musique couvre en général les octaves 0 à 7, dans la limite de la plus grande valeur (en PAL, Si7 à 3 951 Hz est déjà hors d’atteinte) ; les octaves les plus graves perdent en précision car les valeurs deviennent petites (Do0 vaut environ 278 en PAL : un demi-ton ne représente qu’environ 16 pas).

Une table se calcule facilement avec la formule ci-dessus, dans un tableur ou avec les scripts de l’assembleur. En KickAss :

```text
.const CLOCK = 985248
.function note(n) {          // n = demi-tons depuis La4
    .return round(440 * pow(2, n / 12) * 16777216 / CLOCK)
}
freqlo: .fill 95, <note(i - 57)    // Do0 à La#7
freqhi: .fill 95, >note(i - 57)
```

## Largeur d’impulsion {#pulse-width}

La forme d’onde impulsion (pulse) est un signal carré dont le rapport cyclique est fixé par une valeur de 12 bits : `$D402` contient les bits 0-7, les bits 0-3 de `$D403` contiennent les bits 8-11 (le quartet haut est ignoré). Les registres des voix 2 et 3 sont en `$D409-$D40A` et `$D410-$D411`.

La sortie impulsion est haute tant que les 12 bits de poids fort de l’accumulateur sont supérieurs ou égaux à la largeur d’impulsion. Ainsi :

| Largeur | Résultat |
|---|---|
| `$000` | toujours haute : un niveau constant, aucun son |
| `$400` | haute 75 % de la période |
| `$800` | haute 50 % : un signal carré |
| `$C00` | haute 25 % |
| `$FFF` | une impulsion très fine |

Les largeurs `$400` et `$C00` sonnent de la même façon, comme deux largeurs symétriques autour de `$800`. Faire varier lentement la largeur pendant une note (modulation de largeur d’impulsion) donne le son mouvant caractéristique de nombreuses musiques du C64 ; un lecteur de musique ajoute ou retranche en général une petite valeur à chaque image.

La largeur d’impulsion n’a d’effet que si la forme d’onde impulsion est choisie.

## Registre de contrôle {#control-register}

Le registre de contrôle (`$D404`, `$D40B`, `$D412`) choisit la forme d’onde et pilote la voix :

| Bit | Nom | Effet à 1 |
|---|---|---|
| 0 | GATE | Lance l’attaque ; le retour à 0 lance le relâchement (voir [Enveloppes](#envelopes)) |
| 1 | SYNC | Synchronise l’oscillateur sur la voix précédente (voir [Synchronisation](#sync)) |
| 2 | RING | Module en anneau le triangle par la voix précédente (voir [Modulation en anneau](#ring-modulation)) |
| 3 | TEST | Bloque l’oscillateur à 0 (voir [Le bit TEST](#test-bit)) |
| 4 | Triangle | Choisit la forme d’onde triangle |
| 5 | Dent de scie | Choisit la forme d’onde dent de scie |
| 6 | Impulsion | Choisit la forme d’onde impulsion |
| 7 | Bruit | Choisit la forme d’onde bruit |

Valeurs courantes, avec GATE à 1 :

| Valeur | Forme d’onde |
|---|---|
| `$11` | triangle |
| `$21` | dent de scie |
| `$41` | impulsion |
| `$81` | bruit |

Retrancher 1 (effacer GATE) relâche la note en gardant la forme d’onde : par exemple `$11` puis `$10`. Sans aucun bit de forme d’onde, la voix sort un niveau constant et ne produit aucun son.
