## Commandes du DOS {#dos-commands}

Les commandes passent par le canal de commande du lecteur, adresse secondaire 15. Depuis le BASIC :

```basic
OPEN 15,8,15,"I0":CLOSE 15
OPEN 15,8,15:PRINT#15,"S0:OLDFILE":CLOSE 15
```

En langage machine, la commande est le nom de fichier donné à [SETNAM](kernal#setnam) avant [OPEN](kernal#open), ou des octets envoyés par [CHROUT](kernal#chrout) après `CHKOUT`. Le `0` qui suit la lettre de la commande est le numéro du lecteur ; le 1541 n’a qu’un lecteur et l’accepte comme son absence. Les commandes peuvent être abrégées à leur première lettre.

| Commande | Syntaxe | Effet |
|---|---|---|
| NEW | `N0:name,id` | Formate la disquette, avec ce nom et cet identifiant de deux caractères. Sans `,id`, efface seulement la BAM et le répertoire d’une disquette déjà formatée (rapide) |
| SCRATCH | `S0:name` | Efface des fichiers ; jokers `*` et `?` acceptés, plusieurs noms séparés par des virgules. Le canal d’erreur donne ensuite `01, FILES SCRATCHED,nn,00`, nn étant le nombre de fichiers |
| RENAME | `R0:new=old` | Renomme un fichier |
| COPY | `C0:new=old` | Copie un fichier sur la même disquette ; `C0:new=a,b,c` réunit plusieurs fichiers en un seul |
| INITIALIZE | `I0` | Relit la BAM de la disquette présente (après un changement de disquette) |
| VALIDATE | `V0` | Reconstruit la BAM à partir du répertoire et des chaînes des fichiers, libère les secteurs des fichiers non fermés et retire leurs entrées |
| BLOCK-READ | `U1:ch,0,t,s` | Lit le secteur s de la piste t dans le tampon du canal ch (ouvert par `OPEN n,8,ch,"#"`) |
| BLOCK-WRITE | `U2:ch,0,t,s` | Écrit le tampon du canal ch dans le secteur s de la piste t |
| BUFFER-POINTER | `B-P:ch,pos` | Fixe la position du prochain octet lu ou écrit dans le tampon du canal ch |
| BLOCK-ALLOCATE | `B-A:0,t,s` | Marque un secteur comme occupé dans la BAM. Erreur 65 s’il l’est déjà : la piste et le secteur du message donnent le prochain libre |
| BLOCK-FREE | `B-F:0,t,s` | Marque un secteur comme libre dans la BAM |
| BLOCK-EXECUTE | `B-E:ch,0,t,s` | Lit un secteur dans un tampon et l’exécute comme code 6502 |
| MEMORY-READ | `M-R` lo hi n | Place n octets de la mémoire du lecteur depuis l’adresse hi×256+lo dans le canal d’erreur, à lire avec `GET#` ou [CHRIN](kernal#chrin) |
| MEMORY-WRITE | `M-W` lo hi n data… | Écrit n octets (34 au plus) dans la mémoire du lecteur |
| MEMORY-EXECUTE | `M-E` lo hi | Exécute du code 6502 dans le lecteur à cette adresse (`JSR` ; la routine finit par `RTS`) |
| USER | `U3` à `U8` | Saut en `$0500`, `$0503`… `$050F` : points d’entrée d’une routine placée dans le tampon 2 par `M-W` |
| RESET | `UI` | Réinitialisation à chaud du lecteur, par son vecteur NMI |
| POWER-ON | `UJ` | Réinitialisation complète, comme à la mise sous tension |
| SPEED | `UI-` / `UI+` | Temps du bus pour un VIC-20 / pour un C64 (par défaut) |
| POSITION | `P` ch lo hi pos | Fichiers REL : place le canal ch (augmenté de 96) sur l’enregistrement hi×256+lo, octet pos |
| EXECUTE | `&name` | Charge dans le lecteur un fichier USR contenant du code 6502 et l’exécute |

Après `M-R`, `M-W` et `M-E`, l’adresse et le nombre sont des octets, pas du texte : en BASIC, `PRINT#15,"M-R"CHR$(0)CHR$(7)CHR$(1)` lit un octet en `$0700`. `B-R` et `B-W` existent aussi, mais traitent mal le premier octet du tampon ; `U1` et `U2` les remplacent.

#### Changer le numéro de périphérique

Le numéro de périphérique est en RAM du lecteur : sa valeur plus `$20` en `$77` (adresse d’écoute) et plus `$40` en `$78` (adresse d’émission). Écrire les deux change le numéro jusqu’à la prochaine réinitialisation :

```basic
OPEN 15,8,15:PRINT#15,"M-W"CHR$(119)CHR$(0)CHR$(2)CHR$(9+32)CHR$(9+64):CLOSE 15
```

## Codes d’erreur du DOS {#dos-errors}

La lecture du canal de commande donne une ligne : `code,message,piste,secteur` suivie d’un retour chariot, par exemple `00, OK,00,00` ou `62,FILE NOT FOUND,00,00`. La lecture efface l’erreur. Le voyant clignote tant qu’une erreur est en attente. Les codes inférieurs à 20 ne sont pas des erreurs.

| Code | Message | Signification |
|---|---|---|
| 00 | OK | Pas d’erreur |
| 01 | FILES SCRATCHED | Réponse à `S` : le champ piste donne le nombre de fichiers effacés |
| 20 | READ ERROR | Bloc d’en-tête du secteur introuvable |
| 21 | READ ERROR | Aucune marque de synchronisation sur la piste : disquette non formatée, absente, ou tête mal alignée |
| 22 | READ ERROR | Bloc de données introuvable (son octet d’identification n’est pas `$07`) |
| 23 | READ ERROR | Somme de contrôle du bloc de données fausse |
| 24 | READ ERROR | Code GCR invalide au décodage (une suite de bits absente de la table) |
| 25 | WRITE ERROR | La vérification après écriture a échoué |
| 26 | WRITE PROTECT ON | Écriture sur une disquette protégée |
| 27 | READ ERROR | Somme de contrôle du bloc d’en-tête fausse |
| 28 | WRITE ERROR | Le bloc de données écrit a débordé sur la synchronisation du secteur suivant |
| 29 | DISK ID MISMATCH | L’identifiant des en-têtes diffère de celui en mémoire : disquette changée sans initialisation, ou en-tête abîmé |
| 30 | SYNTAX ERROR | La commande ne peut pas être analysée |
| 31 | SYNTAX ERROR | Commande inconnue |
| 32 | SYNTAX ERROR | Ligne de commande de plus de 58 caractères |
| 33 | SYNTAX ERROR | Nom de fichier invalide, par exemple un joker là où un seul nom est attendu |
| 34 | SYNTAX ERROR | Pas de nom de fichier là où il en faut un |
| 39 | SYNTAX ERROR | Commande inconnue sur le canal de commande, ou fichier `&` introuvable |
| 50 | RECORD NOT PRESENT | Fichier REL : enregistrement au-delà de la fin (normal pendant l’agrandissement d’un fichier) |
| 51 | OVERFLOW IN RECORD | Fichier REL : plus de données que la longueur d’un enregistrement |
| 52 | FILE TOO LARGE | Fichier REL : l’enregistrement ne tient pas sur la disquette |
| 60 | WRITE FILE OPEN | Ouverture en lecture d’un fichier encore ouvert en écriture |
| 61 | FILE NOT OPEN | Accès à un fichier non ouvert |
| 62 | FILE NOT FOUND | Aucun fichier de ce nom |
| 63 | FILE EXISTS | Création d’un fichier dont le nom est pris |
| 64 | FILE TYPE MISMATCH | Le type donné à l’ouverture diffère de celui du fichier |
| 65 | NO BLOCK | `B-A` sur un secteur occupé ; la piste et le secteur donnent le prochain libre |
| 66 | ILLEGAL TRACK AND SECTOR | Piste ou secteur hors du disque |
| 67 | ILLEGAL SYSTEM T OR S | Idem, pour un secteur demandé par le DOS lui-même (un lien cassé) |
| 70 | NO CHANNEL | Tous les canaux ou tampons sont pris |
| 71 | DIR ERROR | Le compte de la BAM ne correspond pas aux bits : valider la disquette |
| 72 | DISK FULL | Plus de secteur libre, ou répertoire plein |
| 73 | CBM DOS V2.6 1541 | Après la mise sous tension ou une réinitialisation : version du DOS (pas une erreur) |
| 74 | DRIVE NOT READY | Pas de disquette dans le lecteur |

Le KERNAL lui-même ne signale que les problèmes de périphérique, par [STATUS](kernal#status) (par exemple `$80` : périphérique absent) ; les erreurs liées aux fichiers, comme 62, ne se connaissent qu’en lisant le canal de commande (voir la [recette](#recipe-error-channel)).

## Enregistrement GCR {#gcr}

Le 1541 n’écrit jamais les octets tels quels. Un disque magnétique ne supporte qu’une suite limitée de bits identiques : l’électronique de lecture voit des changements de flux (bits à 1) et compte le temps qui les sépare pour placer les bits à 0. Le GCR (Group Code Recording) change chaque quartet de 4 bits en un code de 5 bits qui n’a jamais plus de deux bits à 0 de suite, ni plus de huit bits à 1 de suite. Quatre octets deviennent ainsi cinq sur le disque.

| Quartet | GCR | Quartet | GCR |
|---|---|---|---|
| `$0` | `01010` | `$8` | `01001` |
| `$1` | `01011` | `$9` | `11001` |
| `$2` | `10010` | `$A` | `11010` |
| `$3` | `10011` | `$B` | `11011` |
| `$4` | `01110` | `$C` | `01101` |
| `$5` | `01111` | `$D` | `11101` |
| `$6` | `10110` | `$E` | `11110` |
| `$7` | `10111` | `$F` | `10101` |

Un octet est codé quartet de poids fort d’abord, et les bits passent sous la tête bit de poids fort en premier.

#### Marque de synchronisation

Dix bits à 1 de suite ou plus ne peuvent pas apparaître dans des données GCR : une telle suite est une marque de synchronisation. Le matériel du lecteur la détecte (PB7 du VIA 2 passe à 0) et le compteur d’octets repart du premier bit à 0 qui la suit, ce qui aligne les octets sur le disque. Le DOS écrit cinq octets `$FF` (40 bits à 1) comme synchronisation.

#### Organisation d’un secteur

Chaque secteur se compose de deux blocs, chacun après sa propre synchronisation :

| Partie | Octets avant GCR | Sur le disque |
|---|---|---|
| Synchronisation | | 5 × `$FF` |
| Bloc d’en-tête | `$08`, somme de contrôle, secteur, piste, octet 2 de l’identifiant, octet 1 de l’identifiant, `$0F`, `$0F` | 10 octets GCR |
| Espace après l’en-tête | | Environ 9 × `$55` (pas en GCR) |
| Synchronisation | | 5 × `$FF` |
| Bloc de données | `$07`, 256 octets de données, somme de contrôle, `$00`, `$00` | 325 octets GCR |
| Espace entre secteurs | | Octets `$55` ; leur nombre dépend de la zone, pour que les secteurs remplissent la piste |

La somme de contrôle de l’en-tête est le OU exclusif du secteur, de la piste et des deux octets de l’identifiant ; celle des données est le OU exclusif des 256 octets de données. Les octets de l’identifiant sont dans l’ordre inverse : l’octet en `$A3` de la BAM d’abord, puis celui en `$A2`. Pour lire un secteur, le DOS attend une synchronisation, lit un en-tête et le compare à celui qu’il cherche, puis attend la synchronisation suivante et lit le bloc de données. L’espace après l’en-tête laisse au lecteur le temps de passer en écriture quand il remplace un bloc de données sans toucher à l’en-tête.
