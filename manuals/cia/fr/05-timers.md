# Temporisateurs {#timers}

Chaque CIA dispose de deux décompteurs de 16 bits, les temporisateurs A et B. Ils comptent les cycles de l’horloge du système (985 248 par seconde en PAL, 1 022 727 en NTSC), ou les impulsions sur la broche CNT ; le temporisateur B peut aussi compter les passages sous zéro du temporisateur A. À chaque passage sous zéro, un temporisateur met à 1 son indicateur dans le registre d’interruptions, peut déclencher une interruption, et se recharge.

## Compteur et valeur de rechargement {#timer-latch}

Chaque temporisateur se compose de deux parties :

- le **compteur**, qui décompte ;
- le **registre de rechargement** (latch), registre de 16 bits qui contient la valeur de départ.

Les deux registres d’un temporisateur (décalages `$4-$5` pour le temporisateur A, `$6-$7` pour le B) donnent accès à l’un ou à l’autre selon le sens :

| Accès | Effet |
|---|---|
| Lire l’octet de poids faible ou fort | Renvoie la valeur actuelle du compteur |
| Écrire l’octet de poids faible | Le range dans le registre de rechargement seulement |
| Écrire l’octet de poids fort | Le range dans le registre de rechargement ; si le temporisateur est arrêté, copie aussi toute la valeur dans le compteur |

Le compteur est aussi chargé depuis le registre de rechargement à chaque passage sous zéro et lors d’un chargement forcé (bit 4 du registre de contrôle). Écrire l’octet de poids faible d’abord, puis l’octet de poids fort.

Un temporisateur dont le registre de rechargement vaut *n* passe sous zéro tous les *n* + 1 décomptes : il descend de *n* à 0, et le décompte qui suit 0 recharge *n*. Une valeur de `$4025` (16421) donne donc un passage sous zéro tous les 16 422 cycles. La valeur 0 est permise.

## Registres de contrôle {#control-registers}

Le registre de contrôle A (CRA, décalage `$E`) pilote le temporisateur A, le registre de contrôle B (CRB, décalage `$F`) le temporisateur B. Leurs cinq bits de poids faible ont le même sens :

| Bit | Nom | 0 | 1 |
|---|---|---|---|
| 0 | `START` | Temporisateur arrêté | Temporisateur en marche |
| 1 | `PBON` | PB6 (A) ou PB7 (B) est une ligne normale du port | Sortie du temporisateur sur PB6 ou PB7 |
| 2 | `OUTMODE` | Sortie : impulsion d’un cycle | Sortie : bascule à chaque passage sous zéro |
| 3 | `RUNMODE` | Continu | Coup unique |
| 4 | `LOAD` | | Copie tout de suite le registre de rechargement dans le compteur |

Les bits de poids fort diffèrent :

| Bit | CRA | CRB |
|---|---|---|
| 5 | `INMODE` : 0 = compter les cycles d’horloge, 1 = compter les impulsions CNT | Bits 5-6, `INMODE` : `%00` cycles d’horloge, `%01` impulsions CNT, `%10` passages sous zéro du temporisateur A, `%11` passages sous zéro du temporisateur A pendant que CNT est haute |
| 6 | `SPMODE` : sens du registre à décalage (voir [registre à décalage](#shift-register)) | (fait partie d’`INMODE`) |
| 7 | `TODIN` : entrée de l’horloge, 0 = 60 Hz, 1 = 50 Hz (voir [horloge temps réel](#tod)) | `ALARM` : les écritures de l’horloge règlent 0 = l’heure, 1 = l’alarme |

`LOAD` est une impulsion : il agit au moment de l’écriture et se lit toujours à 0. Chaque écriture dans un registre de contrôle règle tous ses bits : réécrire les bits qui appartiennent à d’autres fonctions (en particulier le bit 7 de CRA) par une lecture-modification-écriture.

## Modes de fonctionnement {#timer-modes}

**Continu** (`RUNMODE` = 0) : à chaque passage sous zéro, le compteur se recharge et continue de compter. Le temporisateur donne un battement régulier jusqu’à ce que `START` soit remis à 0. Une nouvelle valeur de rechargement écrite pendant la marche prend effet au passage sous zéro suivant, sans perturber la période en cours.

**Coup unique** (`RUNMODE` = 1) : au passage sous zéro, le compteur se recharge et le temporisateur s’arrête : le circuit remet lui-même `START` à 0. Remettre `START` à 1 lance un nouveau décompte. Le mode coup unique sert à mesurer un délai, ou à produire une seule impulsion.

**Chargement forcé** : écrire un registre de contrôle avec `LOAD` à 1 copie tout de suite la valeur de rechargement dans le compteur, en marche ou non. Un démarrage typique écrit donc `%00010001` (chargement et marche, continu) ou `%00011001` (chargement et marche, coup unique).

Arrêter un temporisateur (`START` = 0) fige le compteur : il peut alors être lu tranquillement et repart de la même valeur à la remise en marche.

Le décompte ne commence pas au cycle même de l’écriture qui met le temporisateur en marche : le compteur commence à bouger quelques cycles plus tard. Un code qui mesure des cycles doit être étalonné en chronométrant une mesure à vide.

## Temporisateur B comptant le temporisateur A {#timer-cascade}

Avec `INMODE` = `%10` dans CRB, le temporisateur B décompte une fois par passage sous zéro du temporisateur A au lieu d’une fois par cycle. Les deux temporisateurs forment alors un compteur de 32 bits : le temporisateur A fixe la période de base, le temporisateur B compte les périodes. Avec les deux valeurs de rechargement à `$FFFF`, la paire déborde après environ 72 minutes sur une machine PAL.

```asm
lda #$ff
sta $dc04        // rechargement du temporisateur A = $FFFF
sta $dc05
sta $dc06        // rechargement du temporisateur B = $FFFF
sta $dc07
lda #%01010001   // temporisateur B : chargement, marche, compte les passages de A
sta $dc0f
lda $dc0e
and #%10000000   // conserve le bit de fréquence de l’horloge
ora #%00010001   // temporisateur A : chargement, marche, continu
sta $dc0e
```

Le nombre de cycles écoulés vaut alors (`$FFFF` - temporisateur B) × 65 536 + (`$FFFF` - temporisateur A), à quelques cycles de rechargement près. Avec `INMODE` = `%11`, le temporisateur B ne compte que les passages sous zéro du temporisateur A qui ont lieu pendant que CNT est haute.

## Sortie sur PB6 et PB7 {#timer-output}

Avec `PBON` à 1, le temporisateur pilote une ligne du port B (PB6 pour le temporisateur A, PB7 pour le B), qui passe en sortie quoi qu’indique le registre de direction :

- `OUTMODE` = 0, **impulsion** : la ligne passe à l’état haut pendant un cycle à chaque passage sous zéro ;
- `OUTMODE` = 1, **bascule** : la ligne change d’état à chaque passage sous zéro, ce qui donne un signal carré de fréquence moitié. La ligne passe à l’état haut au démarrage du temporisateur.

Sur le CIA 1, ces lignes sont les lignes 6 et 7 du clavier : les activer perturbe la lecture du clavier. Sur le CIA 2, elles arrivent au port utilisateur.

## Lire un temporisateur en marche {#timer-reading}

Les deux octets d’un compteur en marche se lisent l’un après l’autre, et le compteur n’est pas figé pendant la lecture : l’octet de poids faible peut repasser par zéro entre les deux lectures. Une lecture sûre courante prend l’octet de poids fort, puis celui de poids faible, puis de nouveau celui de poids fort, et recommence si les deux octets de poids fort diffèrent :

```asm
retry:  ldx $dc05        // poids fort
        lda $dc04        // poids faible
        cpx $dc05        // poids fort inchangé ?
        bne retry
```

Le résultat (poids fort dans X, poids faible dans A) est la valeur du compteur au moment de la lecture de l’octet de poids faible.

## Usage des temporisateurs par le KERNAL {#kernal-timers}

Les programmes qui gardent le KERNAL partagent les temporisateurs avec lui. Ses usages :

| Temporisateur | Usage | Détails |
|---|---|---|
| CIA 1, temporisateur A | L’interruption à 60 Hz | Continu, valeur de rechargement `$4025` (16 421) en PAL, `$4295` (17 045) en NTSC : un passage sous zéro tous les 16 422 ou 17 046 cycles, environ 59,99 Hz sur les deux. Le type de machine vient de [`PALNTS`](c64-memory#palnts), mesuré au reset. |
| CIA 1, temporisateur B | Délais d’attente du bus série | Coup unique, octet de poids fort `$04` (environ 1 ms), lancé puis surveillé par les routines qui envoient et reçoivent des octets sur le bus série. |
| CIA 1, temporisateurs A et B, FLAG | Cassette | Le temporisateur B mesure le temps entre les impulsions lues sur FLAG et cadence les impulsions écrites ; les routines prennent le vecteur IRQ pendant le transfert et le rendent à la fin. |
| CIA 2, temporisateur A | Émission RS-232 | Continu au rythme des bits, une NMI par bit envoyé. |
| CIA 2, temporisateur B, FLAG | Réception RS-232 | Un front descendant sur FLAG (le bit de départ) lance le temporisateur B pour une demi-durée de bit, puis une NMI par bit échantillonné. |

Conséquences :

- Tout accès au disque ou à l’imprimante relance le temporisateur B du CIA 1 et lit `$DC0D` pendant l’attente, ce qui efface les indicateurs du CIA 1 : un programme qui utilise lui-même le temporisateur B ou surveille les indicateurs du CIA 1 ne peut pas se servir du bus série en même temps.
- Après un transfert sur cassette, le KERNAL réécrit le masque d’interruptions du CIA 1 et relance le temporisateur A avec sa valeur pour 60 Hz.
- Pendant qu’une liaison RS-232 est ouverte, le KERNAL garde le masque d’interruptions du CIA 2 en RAM, dans [`ENABL`](c64-memory#enabl) (`$02A1`), puisque ce masque ne peut pas être relu.
