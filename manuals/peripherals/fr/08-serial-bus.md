# Le bus série {#serial-bus}

Les lecteurs de disquettes et les imprimantes se relient au C64 par le bus série, une version série du bus IEEE-488 de l’ancien Commodore PET. Les appareils se branchent en chaîne : chacun a deux prises, et tous partagent les mêmes lignes. Chaque appareil a un numéro : 4 et 5 pour les imprimantes, 8 à 11 pour les lecteurs en règle générale. Le C64 est toujours le contrôleur : il décide qui parle et qui écoute.

## Le connecteur {#serial-connector}

| Broche | Signal | Usage |
|---|---|---|
| 1 | SRQ | Demande de service ; lue sur la broche FLAG du CIA 1, inutilisée par le KERNAL du C64 (le C128 s’en sert comme horloge rapide) |
| 2 | GND | Masse |
| 3 | ATN | Attention : pilotée par le C64 seul, à l’état bas pendant qu’il envoie des commandes |
| 4 | CLK | Horloge, pilotée par celui qui parle |
| 5 | DATA | Données, et acquittements de ceux qui écoutent |
| 6 | RESET | Réinitialisation des appareils, reliée à celle du C64 |

Tous les signaux sont actifs à l’état bas et à collecteur ouvert : chaque appareil peut seulement tirer une ligne à l’état bas ou la relâcher, et une ligne n’est haute (environ 5 V) que si tous les appareils la relâchent. Une ligne tirée à l’état bas par l’un d’eux est « vraie ». Deux appareils peuvent ainsi piloter la même ligne sans dommage, et un appareil peut tenir une ligne pour faire attendre les autres.

## Les lignes sur le CIA 2 {#serial-cia2}

Le C64 pilote et lit les lignes par le port A du CIA 2 (`$DD00`, [CI2PRA](c64-memory#ci2pra)). Les bits de sortie passent par des inverseurs : écrire 1 tire la ligne à l’état bas. Les bits d’entrée lisent la ligne elle-même : 0 signifie basse.

| Bit de `$DD00` | Sens | Ligne |
|---|---|---|
| 3 | Sortie | ATN (1 = tirée à l’état bas) |
| 4 | Sortie | CLK (1 = tirée à l’état bas) |
| 5 | Sortie | DATA (1 = tirée à l’état bas) |
| 6 | Entrée | CLK (0 = basse) |
| 7 | Entrée | DATA (0 = basse) |

Les bits 0-1 du même registre choisissent la banque du VIC-II et le bit 2 est une ligne du port utilisateur : un programme doit les conserver quand il écrit les bits du bus. Voir [port A du CIA 2](cia#serial-bus).

## Envoi d’un octet {#serial-handshake}

Un appareil parle, un ou plusieurs écoutent. Un octet passe bit par bit, poids faible d’abord, celui qui parle pilotant CLK et DATA, et ceux qui écoutent acquittant sur DATA.

- 1\. **Émetteur prêt.** Entre deux octets, celui qui parle tient CLK à l’état bas et ceux qui écoutent tiennent DATA à l’état bas. Quand l’émetteur a un octet, il relâche CLK.
- 2\. **Récepteurs prêts.** Chaque récepteur relâche DATA quand il peut prendre un octet ; DATA monte quand le plus lent est prêt. Il n’y a pas de délai maximal ici.
- 3\. **Bits.** L’émetteur remet CLK à l’état bas, puis pour chacun des 8 bits : il place DATA (relâchée pour 1, tirée à l’état bas pour 0), relâche CLK pour dire que le bit est valide, la tient quelques dizaines de microsecondes, puis remet CLK à l’état bas et relâche DATA. Les récepteurs lisent DATA pendant que CLK est haute.
- 4\. **Acquittement.** Après le huitième bit, l’émetteur garde CLK à l’état bas ; un récepteur doit tirer DATA à l’état bas dans la milliseconde pour dire qu’il a pris l’octet. Sans cela, l’émetteur signale une erreur.

Les routines du KERNAL transfèrent ainsi quelques centaines d’octets par seconde ; les chargeurs rapides vont bien plus vite en faisant tourner leur propre protocole des deux côtés du bus (deux bits à la fois sur CLK et DATA, pas d’échange pour chaque bit, temps comptés en cycles).

## Fin de transfert (EOI) {#serial-eoi}

Le dernier octet d’un transfert est signalé par un délai. À l’étape 2, une fois DATA haute, l’émetteur attend au lieu de commencer les bits. Si CLK n’est pas redescendue après environ 200 µs, le récepteur sait que le prochain octet est le dernier : il tire DATA à l’état bas pendant au moins 60 µs, puis la relâche, en guise d’acquittement. L’émetteur envoie ensuite l’octet comme d’habitude.

Le KERNAL met à 1 le bit 6 de [STATUS](kernal#status) (`$90`) après avoir reçu un octet ainsi marqué : un programme qui lit un fichier s’arrête quand il le voit.

## Commandes {#serial-commands}

Tant qu’ATN est à l’état bas, tous les appareils écoutent et les octets envoyés par le C64 sont des commandes. Quand le C64 tire ATN, chaque appareil doit tirer DATA à l’état bas dans la milliseconde ; si DATA reste haute, personne n’est là, et le KERNAL met à 1 le bit 7 de STATUS : « périphérique absent ».

| Octet | Commande | Signification |
|---|---|---|
| `$20` + périphérique | LISTEN | L’appareil (0 à 30) recevra les données suivantes |
| `$3F` | UNLISTEN | Tous les récepteurs cessent d’écouter |
| `$40` + périphérique | TALK | L’appareil enverra des données |
| `$5F` | UNTALK | L’émetteur s’arrête |
| `$60` + canal | Adresse secondaire (DATA) | Après LISTEN ou TALK : le canal (0 à 15) à utiliser |
| `$E0` + canal | CLOSE | Après LISTEN : ferme le canal |
| `$F0` + canal | OPEN | Après LISTEN : ouvre le canal ; le nom du fichier suit comme données |

Le périphérique 31 n’existe pas : ses valeurs LISTEN et TALK sont UNLISTEN et UNTALK. Les routines du KERNAL [LISTEN](kernal#listen), [SECOND](kernal#second), [TALK](kernal#talk), [TKSA](kernal#tksa), [UNLSN](kernal#unlsn) et [UNTLK](kernal#untlk) les envoient ; [CIOUT](kernal#ciout) et [ACPTR](kernal#acptr) envoient et reçoivent les octets de données.

Après TALK et son adresse secondaire, les rôles s’inversent : le C64 relâche ATN et CLK et tient DATA, et l’appareil prend CLK en tant qu’émetteur.

#### Un LOAD sur le bus

`LOAD"GAME",8` donne cet échange :

| Étape | Sous ATN | Données |
|---|---|---|
| Ouvrir le fichier | LISTEN 8 (`$28`), OPEN 0 (`$F0`) | « GAME », dernier octet avec EOI |
| | UNLISTEN (`$3F`) | |
| Le lire | TALK 8 (`$48`), canal 0 (`$60`) | Le lecteur envoie l’adresse de chargement et le programme, dernier octet avec EOI |
| | UNTALK (`$5F`) | |
| Le fermer | LISTEN 8 (`$28`), CLOSE 0 (`$E0`) | |
| | UNLISTEN (`$3F`) | |

Les adresses secondaires 0 et 1 sont les canaux du lecteur pour LOAD et SAVE ; 2 à 14 sont libres pour les fichiers de données ; 15 est le [canal de commande](#dos-commands).
