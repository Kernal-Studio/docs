# Mémoire et langage machine {#memory}

Le BASIC V2 n'a aucune instruction pour le graphisme, le son ou les sprites : tout ce qui dépasse le texte se fait en lisant et en écrivant directement la mémoire et les registres des circuits, ou en appelant des routines en langage machine.

## PEEK et POKE {#peek-and-poke}

[PEEK](#peek) renvoie l'octet (0 à 255) situé à une adresse de 0 à 65535 ; [POKE](#poke) en écrit un :

```basic
10 POKE 53280,0:POKE 53281,0
20 PRINT PEEK(53280) AND 15
```

La ligne 10 met la bordure et le fond en noir (registres du VIC-II en 53280 et 53281). Les registres de couleur ne conservent que 4 bits ; les autres bits se relisent avec une valeur quelconque : le masque `AND 15` donne la couleur.

Quelques adresses utiles : 1024–2023 pour la mémoire d'écran, 55296–56295 pour la mémoire de couleur, 53248 pour le VIC-II, 54272 pour le SID, 56320 pour le premier CIA (clavier et joysticks). Aux adresses couvertes par les ROM du BASIC et du Kernal (40960–49151 et 57344–65535), PEEK renvoie le contenu de la ROM, tandis que POKE écrit dans la RAM située dessous.

## Organisation de la mémoire BASIC {#memory-layout}

Par défaut, le programme commence en 2049 ($0801) et le BASIC peut utiliser la mémoire jusqu'en 40959 ($9FFF). Dans cette zone, le BASIC tient des pointeurs en page zéro, de deux octets chacun, octet de poids faible en premier :

| Adresses | Pointe sur |
|---|---|
| 43–44 | début du texte du programme (2049) |
| 45–46 | début des variables simples, juste après le programme |
| 47–48 | début des tableaux |
| 49–50 | fin des tableaux |
| 51–52 | bas de la zone des chaînes (les chaînes croissent vers le bas) |
| 53–54 | dernière chaîne utilisée (usage interne) |
| 55–56 | sommet de la mémoire utilisée par le BASIC (40960) |

La mémoire comprise entre la fin des tableaux et le bas des chaînes constitue l'espace libre indiqué par [FRE](#fre). Un pointeur se lit par `PEEK(43)+256*PEEK(44)`.

Pour protéger une zone destinée au code machine ou aux graphismes en haut de la mémoire BASIC, abaisser le pointeur de sommet puis effacer les variables ; par exemple, pour réserver 8 Ko à partir de 32768 :

```basic
POKE 55,0:POKE 56,128:CLR
```

La zone de 49152 à 53247 ($C000–$CFFF) n'est jamais utilisée par le BASIC : c'est l'emplacement classique des routines en langage machine.

## Appel de code machine {#machine-code}

[SYS](#sys) exécute une routine en langage machine à une adresse donnée ; la routine se termine par `RTS` pour revenir au BASIC. Avant l'appel, les registres A, X, Y et P du processeur sont chargés depuis 780, 781, 782 et 783, et y sont recopiés au retour, ce qui offre un moyen simple d'échanger des valeurs :

```basic
10 POKE 781,10:POKE 782,5:POKE 783,0
20 SYS 65520
```

Cet exemple appelle la routine PLOT du Kernal pour placer le curseur ligne 10, colonne 5 (retenue à zéro : *positionner le curseur*).

[USR](#usr) est une fonction : elle place son argument dans l'accumulateur flottant et saute à l'adresse rangée en 785–786 ; la routine laisse son résultat dans ce même accumulateur. Elle est peu employée, car la conversion des valeurs demande d'appeler les routines internes du BASIC.

## Attente du matériel {#waiting-for-hardware}

[WAIT](#wait) suspend le programme jusqu'à l'apparition d'une combinaison de bits à une adresse. `WAIT A,M` attend que `PEEK(A) AND M` soit non nul ; `WAIT A,M,X` inverse d'abord les bits indiqués par X, et attend donc que `(PEEK(A) XOR X) AND M` soit non nul.

```basic
WAIT 198,255
```

attend qu'une touche soit dans le tampon du clavier (son compteur est en 198). Seul RUN/STOP + RESTORE peut interrompre un WAIT qui ne se termine jamais : à utiliser avec précaution.

[FRE](#fre) renvoie la mémoire libre ; au-delà de 32767 octets libres, le résultat est négatif et se corrige par `FRE(0)+65536`. L'appel de FRE force aussi le regroupement des chaînes inutilisées.
