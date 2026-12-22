# Horloge temps réel {#tod}

Chaque CIA contient une horloge qui compte dixièmes de seconde, secondes, minutes et heures, avec une alarme. Elle fonctionne à partir de la fréquence du secteur que l’alimentation amène à la broche TOD des deux circuits, et non de l’horloge du système : elle garde l’heure indépendamment de la vitesse du processeur et du standard vidéo PAL ou NTSC. Le KERNAL n’utilise pas ces horloges (son horloge `TI` est comptée par l’interruption à 60 Hz) : elles sont libres pour les programmes. Le seul usage système est dans le BASIC : `RND(0)` forme son nombre à partir du temporisateur A et des dixièmes et secondes de l’horloge du CIA 1.

Comme le KERNAL n’écrit jamais les registres de l’horloge, l’heure survit à un redémarrage à chaud (RUN/STOP + RESTORE, `SYS 64738`) ; seul `TODIN` est alors effacé (voir [50 ou 60 Hz](#tod-frequency)).

## Registres de l’horloge {#tod-registers}

Les quatre registres contiennent des valeurs en **BCD** : chaque groupe de 4 bits est un chiffre décimal, si bien que 59 secondes se lisent `$59`.

| Décalage | CIA 1 | CIA 2 | Contenu | Bits utilisés |
|---|---|---|---|---|
| `$8` | [`$DC08`](c64-memory#todten) | [`$DD08`](c64-memory#to2ten) | Dixièmes de seconde, 0-9 | 0-3 |
| `$9` | [`$DC09`](c64-memory#todsec) | [`$DD09`](c64-memory#to2sec) | Secondes, 00-59 | 0-6 |
| `$A` | [`$DC0A`](c64-memory#todmin) | [`$DD0A`](c64-memory#to2min) | Minutes, 00-59 | 0-6 |
| `$B` | [`$DC0B`](c64-memory#todhrs) | [`$DD0B`](c64-memory#to2hrs) | Heures, 1-12, et AM/PM | 0-4, 7 |

Les heures vont de 1 à 12, comme sur une horloge de 12 heures ; le bit 7 du registre des heures est l’indicateur PM (0 = AM, 1 = PM). Il change quand l’horloge passe de 11:59:59.9 à 12:00:00.0.

Les valeurs BCD conviennent au mode `SED` du processeur et à l’affichage de chiffres : chaque quartet plus `$30` donne un chiffre en PETSCII.

## Lire et régler l’horloge {#tod-latch}

Les quatre registres changent pendant qu’ils sont lus l’un après l’autre. Pour donner une heure cohérente, le circuit les fige :

- **lire les heures** fige les quatre valeurs vues par le processeur ; l’horloge continue de tourner à l’intérieur ;
- **lire les dixièmes** libère les valeurs.

Toujours lire dans l’ordre heures, minutes, secondes, dixièmes, et toujours terminer par les dixièmes, même quand seules les heures sont utiles : sinon les registres restent figés. Lire les dixièmes seuls, sans les heures avant, ne fige rien.

L’écriture fonctionne de la même façon :

- **écrire les heures** arrête l’horloge ;
- **écrire les dixièmes** la remet en marche.

Écrire donc dans l’ordre heures, minutes, secondes, dixièmes : l’horloge repart de l’heure exacte écrite, au moment de la dernière écriture.

Écrire 12 dans les heures inverse l’indicateur AM/PM écrit avec, une bizarrerie du 6526 : écrire `$12` donne 12 PM, écrire `$92` donne 12 AM. Éviter l’heure 12 quand un programme ne fait que mesurer des durées, et partir de 1 AM (`$01`).

## Alarme {#tod-alarm}

Chaque horloge a une alarme faite des mêmes quatre registres, aux mêmes adresses. Le bit 7 (`ALARM`) du registre de contrôle B choisit ce que règlent les écritures :

| `ALARM` (bit 7 de CRB) | Les écritures dans `$8-$B` règlent |
|---|---|
| 0 | L’heure |
| 1 | L’alarme |

Les lectures renvoient toujours l’heure : l’alarme ne peut pas être relue. Quand l’heure devient égale à l’alarme, le bit 2 du registre d’interruptions passe à 1, et l’interruption se déclenche si elle est autorisée (`$84` écrit dans l’ICR).

```asm
lda $dc0f
ora #%10000000   // les écritures règlent l’alarme
sta $dc0f
lda #$01         // 1:00:30.0 AM
sta $dc0b
lda #$00
sta $dc0a
lda #$30
sta $dc09
lda #$00
sta $dc08
lda $dc0f
and #%01111111   // les écritures règlent de nouveau l’heure
sta $dc0f
```

## 50 ou 60 Hz {#tod-frequency}

Le circuit divise la fréquence de sa broche TOD par 5 ou par 6 pour obtenir des dixièmes de seconde. Le bit 7 (`TODIN`) du registre de contrôle A lui indique la fréquence du secteur qu’il reçoit :

| `TODIN` (bit 7 de CRA) | Fréquence | Machines |
|---|---|---|
| 0 | 60 Hz | Amérique du Nord, Japon |
| 1 | 50 Hz | Europe et la plupart des pays PAL |

Un mauvais réglage fait tourner l’horloge à 5/6 ou à 6/5 de la bonne vitesse. Le KERNAL efface ce bit dans les deux CIA à chaque reset, même sur les machines PAL : laissé ainsi, le circuit divise 50 Hz par 6 et l’horloge d’une machine à 50 Hz retarde, à 5/6 de la bonne vitesse : chacune de ses secondes dure 1,2 s. Régler le bit selon la machine avant de se fier à l’horloge, et le conserver dans toutes les écritures suivantes de CRA (lecture-modification-écriture). Sur une machine dont la fréquence du secteur n’est pas connue, un programme peut comparer l’horloge avec un temporisateur : un dixième de seconde vaut environ 98 525 cycles en PAL, 102 273 en NTSC.
