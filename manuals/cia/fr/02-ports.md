# Ports parallèles {#ports}

Chaque CIA dispose de deux ports de 8 bits, A et B. Chaque ligne d’un port peut être une entrée ou une sortie, au choix bit par bit. Ce chapitre traite aussi des autres broches du circuit auxquelles les programmes ont affaire : les lignes de dialogue PC et FLAG, et le registre à décalage série.

## Registres de données et de direction {#ddr}

Un port utilise deux registres : le registre de données (PRA au décalage `$0`, PRB en `$1`) et le registre de direction (DDRA en `$2`, DDRB en `$3`).

- Un bit à 1 dans le registre de direction fait de la ligne une **sortie** : le circuit l’impose à la valeur du même bit du registre de données.
- Un bit à 0 en fait une **entrée** : le circuit laisse la ligne à l’extérieur. Chaque ligne a une résistance de rappel au niveau haut dans le circuit, si bien qu’une entrée que rien ne tire vers le bas se lit à 1.

L’écriture du registre de données mémorise toujours la valeur, même dans les bits en entrée : la valeur apparaît sur la ligne dès que le bit passe en sortie. La lecture du registre de données renvoie le **niveau des broches**, pour les entrées comme pour les sorties. Une sortie écrite à 1 se lit donc à 0 si un élément extérieur la tire vers le bas plus fort que le circuit ne la tire vers le haut : c’est ainsi qu’un joystick ou une touche enfoncée peut apparaître dans un port qui impose ses lignes (voir [joysticks et clavier](#joystick-conflicts)).

Sur le C64, la plupart des lignes sont actives à l’état bas : une touche enfoncée, un contact de joystick ou une entrée active du bus série se lisent à 0.

#### Modifier une seule ligne

Les autres lignes d’un port appartiennent souvent à autre chose (le KERNAL, le bus série, la banque du VIC-II). Pour modifier une ligne, faire une lecture-modification-écriture qui conserve les autres bits :

```asm
lda $dd00
and #%11111100   // efface les bits à changer
ora #%00000010   // place la nouvelle valeur
sta $dd00
```

Vérifier aussi le registre de direction : un bit écrit dans une ligne en entrée reste sans effet tant qu’elle ne passe pas en sortie.

## Sorties des temporisateurs sur le port B {#port-b-timer-output}

Les bits 6 et 7 du port B peuvent porter les temporisateurs : quand le bit 1 (`PBON`) d’un registre de contrôle est à 1, PB6 montre l’état du temporisateur A et PB7 celui du temporisateur B, quoi qu’indique DDRB (voir [sortie sur PB6 et PB7](#timer-output)). Remettre `PBON` à 0 rend les lignes au port. Sur le CIA 1, ces lignes sont aussi les lignes 6 et 7 du clavier ; sur le CIA 2, ce sont des lignes du port utilisateur.

## Les broches PC et FLAG {#flag-pin}

Chaque 6526 a deux broches de dialogue à côté de ses ports :

- **PC** passe à l’état bas pendant un cycle après chaque lecture ou écriture du port B. Sur le CIA 2, elle arrive au port utilisateur, pour signaler à un périphérique parallèle qu’un octet a été pris ou écrit. Sur le CIA 1, elle n’est pas utilisée.
- **FLAG** est une entrée : un front descendant (passage de l’état haut à l’état bas) met à 1 le bit 4 du registre d’interruptions, et déclenche une interruption si cette source est autorisée (voir [interruptions](#icr)).

| Circuit | FLAG reliée à | Utilisée par |
|---|---|---|
| CIA 1 | Ligne de lecture de la cassette, et ligne SRQ du bus série | Routines cassette du KERNAL : chaque impulsion de la bande donne un front |
| CIA 2 | Port utilisateur, broche B | RS-232 du KERNAL : bit de départ d’un octet reçu ; transferts parallèles avec dialogue |

## Registre à décalage série {#shift-register}

Le registre SDR (décalage `$C`) est un registre à décalage de 8 bits relié aux broches SP (données série) et CNT (horloge), que les deux CIA amènent au port utilisateur. Ni le KERNAL ni le lecteur 1541 ne s’en servent : le bus série du C64 est piloté bit par bit à travers le port A du CIA 2 (voir [bus série](#serial-bus)).

Le bit 6 (`SPMODE`) du registre de contrôle A choisit le sens :

| `SPMODE` | Mode | Fonctionnement |
|---|---|---|
| 0 | Entrée | Chaque front montant sur CNT fait entrer le bit présent sur SP. Après 8 bits, l’octet est copié dans SDR et le bit 3 du registre d’interruptions passe à 1. |
| 1 | Sortie | L’écriture de SDR lance l’envoi. Le temporisateur A fixe le débit : CNT change d’état à chaque passage sous zéro, un bit prend donc deux passages. Après 8 bits, le bit 3 du registre d’interruptions passe à 1. |

Les bits sortent par le poids fort en premier. En mode sortie, le temporisateur A doit fonctionner en mode continu. Écrire l’octet suivant dans SDR avant la fin de l’octet en cours permet d’enchaîner les octets sans interruption du flux.

Sur le port utilisateur, le CIA 1 amène CNT à la broche 4 et SP à la broche 5, le CIA 2 amène CNT à la broche 6 et SP à la broche 7. Deux C64 peuvent ainsi échanger des octets par leurs registres à décalage avec un simple câble. Les mêmes broches CNT alimentent les temporisateurs quand ils comptent des impulsions externes (`INMODE`, voir [registres de contrôle](#control-registers)).
