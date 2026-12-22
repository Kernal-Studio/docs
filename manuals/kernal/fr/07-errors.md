# Erreurs et état {#errors}

Le KERNAL signale les problèmes de deux façons : un code d’erreur avec la retenue à 1, quand la routine elle-même échoue, et l’octet d’état ST, pour ce qui arrive pendant un transfert. Voir [Erreurs et octet d’état](#error-handling) pour les tester.

## Codes d’erreur {#error-codes}

Renvoyés dans A, avec la retenue à 1, par [OPEN](#open), [CHKIN](#chkin), [CHKOUT](#chkout), [LOAD](#load), [SAVE](#save) et les autres routines qui manipulent des fichiers. Pour les codes 1 à 9, le KERNAL appelle aussi [CLRCHN](#clrchn) avant de revenir, et affiche `I/O ERROR #` suivi du code quand le bit 6 de [MSGFLG](c64-memory#msgflg) est à 1 (voir [SETMSG](#setmsg)). Le code 0 revient sans message et sans CLRCHN.

| Code | Sens | Cause typique |
|---|---|---|
| 0 | Arrêt par la touche STOP | STOP enfoncée pendant LOAD, SAVE, ou pendant que le lecteur de cassettes attend une touche ou cherche un fichier |
| 1 | Trop de fichiers | OPEN avec 10 fichiers déjà ouverts |
| 2 | Fichier ouvert | OPEN avec un numéro de fichier logique déjà utilisé |
| 3 | Fichier non ouvert | CHKIN ou CHKOUT avec un numéro qui n’a pas été ouvert |
| 4 | Fichier introuvable | LOAD d’un nom que le lecteur ne possède pas ; une recherche sur cassette qui échoue |
| 5 | Périphérique absent | Rien ne répond sur le bus série à ce numéro ; une recherche sur cassette qui rencontre une marque de fin de bande |
| 6 | Pas un fichier d’entrée | CHKIN sur un fichier ouvert en écriture ; OPEN avec le numéro de fichier logique 0 |
| 7 | Pas un fichier de sortie | CHKOUT sur un fichier ouvert en lecture, ou sur le clavier |
| 8 | Nom de fichier manquant | LOAD ou SAVE sur le bus série sans nom (le lecteur de cassettes accepte un nom vide) |
| 9 | Numéro de périphérique interdit | LOAD ou SAVE sur le clavier, l’écran ou le port RS-232 ; usage du lecteur de cassettes quand le pointeur du tampon cassette [TAPE1](c64-memory#tape1) est sous `$0200` |

Le BASIC affiche les mêmes erreurs en toutes lettres : `?FILE NOT FOUND ERROR`, `?DEVICE NOT PRESENT ERROR`…

## Octet d’état ST {#status}

L’octet d’état se trouve en `$90` ([STATUS](c64-memory#status)), et [READST](#readst) le renvoie. C’est la variable `ST` du BASIC. Les routines du bus série et du lecteur de cassettes en positionnent les bits ; leur sens dépend du périphérique.

| Bit | Valeur | Bus série | Lecteur de cassettes |
|---|---|---|---|
| 0 | `$01` | Dépassement de délai en émission (avec le bit 1) | |
| 1 | `$02` | Dépassement de délai en réception, ou en émission | |
| 2 | `$04` | | Bloc trop court |
| 3 | `$08` | | Bloc trop long |
| 4 | `$10` | Erreur de vérification (LOAD) | Erreur de lecture non corrigée, ou erreur de vérification |
| 5 | `$20` | | Erreur de somme de contrôle |
| 6 | `$40` | Fin de fichier (dernier octet reçu) | Fin de fichier |
| 7 | `$80` | Périphérique absent | Inutilisé par cette ROM |

Les routines ne font qu’ajouter des bits à ST ; [OPEN](#open), [CHKIN](#chkin), [CHKOUT](#chkout), [LOAD](#load), [SAVE](#save) et le début d’une lecture sur cassette le remettent à zéro. Un programme qui pilote lui-même le bus le remet à zéro d’abord. Avec un lecteur de disquettes, le bit 1 juste après l’ouverture d’un fichier en lecture signifie souvent que le fichier n’existe pas ; le [canal d’erreur](#recipe-error-channel) en donne la raison exacte.

Le lecteur de cassettes ne met jamais le bit 7 à 1 dans cette version du KERNAL, bien qu’il soit souvent présenté comme « fin de bande » : une marque de fin de bande rencontrée pendant une recherche se traduit plutôt par l’erreur 5.

## État du RS-232 {#rs232-status}

Le port RS-232 a son propre octet d’état, RSSTAT en `$0297`. [READST](#readst) le renvoie, et le remet à zéro, quand le dernier périphérique utilisé est le port RS-232 (périphérique 2). Les routines d’interruption du port en positionnent les bits :

| Bit | Valeur | Sens |
|---|---|---|
| 0 | `$01` | Erreur de parité |
| 1 | `$02` | Erreur de trame (bit de stop absent) |
| 2 | `$04` | Débordement du tampon de réception |
| 3 | `$08` | Tampon de réception vide |
| 4 | `$10` | Signal CTS absent |
| 5 | `$20` | Inutilisé |
| 6 | `$40` | Signal DSR absent |
| 7 | `$80` | Interruption de ligne (break) détectée |
