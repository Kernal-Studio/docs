# Interruptions {#interrupts}

Le VIC-II a quatre sources d’interruption. Chacune met à 1 un indicateur dans `$D019` ; si le même bit est à 1 dans `$D01A`, le VIC-II tire aussi à 0 la ligne IRQ du processeur. L’interruption du timer du CIA 1, utilisée par le KERNAL, emprunte la même ligne : un gestionnaire qui laisse les deux actives doit déterminer quel circuit l’a appelé.

## Registre raster {#raster-register}

La position du faisceau est un numéro de ligne sur 9 bits : les bits 0-7 dans `$D012`, le bit 8 dans le bit 7 de `$D011` (RST8). Les lignes vont de 0 à 311 sur une machine PAL et de 0 à 262 sur une machine NTSC (voir [Lignes et images](#frame-timing)). La ligne 0 est en haut, dans le retour vertical ; la fenêtre d’affichage de 25 rangées couvre les lignes `$33` à `$FA`.

Les mêmes adresses ont deux sens :

- en **lecture**, elles donnent la ligne en cours ;
- en **écriture**, elles fixent la **ligne de comparaison** : quand le compteur l’atteint, l’indicateur raster passe à 1. La lecture ne renvoie jamais la ligne de comparaison.

Comme le bit 7 de `$D011` fait partie de la ligne de comparaison, chaque écriture dans `$D011` le fixe aussi. Un programme qui écrit une constante comme `$1B` dans `$D011` pour changer le défilement déplace aussi son interruption raster dans les lignes 0-255 : conserver ce bit par une lecture-modification-écriture, ou le fixer volontairement.

Une ligne de comparaison que le compteur n’atteint jamais (au-delà de 311 en PAL, de 262 en NTSC) ne met jamais l’indicateur à 1. Le KERNAL s’en sert : il fixe la ligne de comparaison à 311 et regarde si l’indicateur a été levé pour distinguer une machine PAL d’une machine NTSC (voir [Valeurs fixées par le KERNAL](#kernal-init)).

Attendre une ligne sans interruption se fait par une simple boucle, souvent utilisée pour se synchroniser sur le bas de l’écran :

```asm
wait:
lda $d012
cmp #$fb            // première ligne de la bordure du bas (25 rangées)
bne wait
```

Le test ignore le bit 8 : en PAL, une valeur inférieure à `$38` correspond à deux lignes, dont une au-delà de 255, que le bit 7 de `$D011` permet de distinguer.

## Registres d’interruption {#interrupt-registers}

| Bit | Indicateur de `$D019` | Source |
|---|---|---|
| 0 | IRST | Le compteur raster a atteint la ligne de comparaison |
| 1 | IMBC | Première collision sprite-fond depuis la lecture de `$D01F` |
| 2 | IMMC | Première collision sprite-sprite depuis la lecture de `$D01E` |
| 3 | ILP | Le crayon optique a mémorisé une position (voir [Crayon optique](#light-pen)) |
| 7 | IRQ | Au moins un indicateur est à 1 et son bit est aussi à 1 dans `$D01A` |

`$D01A` a les mêmes bits 0-3 : 1 autorise l’interruption de la source. Les indicateurs de `$D019` passent à 1 que la source soit autorisée ou non : un programme peut donc les surveiller sans interruption.

L’indicateur raster passe à 1 au début de la ligne de comparaison. Écrire la ligne de comparaison alors que le compteur se trouve déjà sur cette ligne le met à 1 immédiatement.

## Acquitter une interruption {#acknowledging}

Un indicateur reste à 1, et la ligne IRQ reste à 0, jusqu’à ce que le programme **écrive un 1** dans son bit de `$D019`. Écrire 0 ne change rien. Si le gestionnaire l’oublie, le processeur reprend l’interruption dès son retour, et la machine semble bloquée.

Méthodes habituelles, toutes au début ou à la fin du gestionnaire :

```asm
lda #$01            // acquitter l’indicateur raster seul
sta $d019

lda #$ff            // tout acquitter
sta $d019

asl $d019           // lecture-modification-écriture : acquitte aussi les indicateurs à 1
```

`ASL`, `LSR`, `INC` et `DEC` conviennent parce qu’une instruction de lecture-modification-écriture du 6510 réécrit d’abord la valeur lue, avant la valeur modifiée : les indicateurs à 1 à cet instant sont écrits à 1.

L’interruption du CIA 1 s’acquitte à sa façon, en lisant `$DC0D`. Un gestionnaire dédié au VIC-II commence en général par désactiver les interruptions du CIA 1 (voir [Une interruption raster avec le KERNAL](#recipe-raster-irq)).

## Chronologie raster et gigue {#raster-jitter}

Le processeur ne prend une interruption qu’à la fin de l’instruction en cours, et les instructions durent de 2 à 7 cycles. Le gestionnaire démarre donc quelques cycles plus tard sur certaines images que sur d’autres : un changement de couleur fait aussitôt apparaît comme une ligne qui tremble horizontalement de quelques caractères. D’autres délais s’y ajoutent : le code du KERNAL exécuté avant le saut par `$0314`, et les cycles que le VIC-II prend lors d’une [badline](#badlines) ou pour les [sprites](#sprite-dma).

Les changements qui doivent seulement se produire quelque part dans la bordure ou entre deux rangées de caractères ne s’en soucient pas. Les effets qui demandent un cycle précis (barres de couleur dans la fenêtre d’affichage, bordures latérales ouvertes, [FLI](#fli)) commencent par une routine de **raster stable**. Les techniques courantes :

- la double interruption : la première interruption en programme une seconde à la ligne suivante et attend dans une suite de `NOP` ; la seconde arrive alors avec au plus un cycle d’incertitude, supprimé par une dernière comparaison avec `$D012` ;
- la lecture d’un timer du CIA lancé en phase avec l’image, suivie d’un délai selon ses bits de poids faible ;
- la comparaison de `$D012` tout à la fin d’une ligne, dans une boucle dont la durée est réglée sur celle de la ligne.

## Crayon optique {#light-pen}

Un crayon optique voit passer le faisceau d’électrons sous sa pointe et envoie une impulsion. Le VIC-II mémorise alors la position du faisceau :

- `$D013` reçoit la coordonnée X divisée par 2 (pas de 2 pixels) ;
- `$D014` reçoit la ligne raster (ses 8 bits de poids faible) ;
- l’indicateur ILP (bit 3 de `$D019`) passe à 1, avec une interruption si elle est autorisée dans `$D01A`.

L’entrée crayon optique du VIC-II est reliée au **bit 4 du port B du CIA 1**, qui est aussi le bouton de tir du **port de manette 1** et une ligne de la matrice du clavier. Ses règles :

- la position est mémorisée sur un **front descendant** de la ligne (passage de haut à bas), à l’instant où le crayon voit la lumière ;
- seul le **premier** front d’une image est pris en compte ; les registres gardent ensuite leur valeur jusqu’à l’image suivante : une lecture par image suffit ;
- comme le bouton de tir et le clavier tirent la même ligne, appuyer sur le tir du port 1 ou sur certaines touches peut aussi mémoriser une position ;
- si la ligne est encore à 0 au début d’une nouvelle image (tir maintenu, par exemple), le VIC-II mémorise aussitôt la ligne 0 et la position X du début de l’image, et lève ILP : un programme doit ignorer une position à la ligne 0.

Les coordonnées correspondent à peu près à la coordonnée X des sprites et à la ligne raster, mais chaque crayon et chaque moniteur ajoutent leur propre petit retard : les programmes demandent en général de viser une cible une fois pour l’étalonnage, et font la moyenne de quelques images. La génération récente du VIC-II mémorise un X inférieur de un à celui de la première (voir [Deux générations](#generations)). Un crayon a besoin d’un point assez lumineux pour voir le faisceau : les programmes de dessin utilisent souvent un fond clair.
