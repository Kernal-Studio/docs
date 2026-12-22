# Fichiers et canaux {#file-routines}

Les routines qui ouvrent les fichiers, choisissent les canaux et transfèrent les octets. Elles fonctionnent de la même façon pour tous les périphériques : le numéro de périphérique donné à [SETLFS](#setlfs) choisit le clavier, l’écran, le lecteur de cassettes, le port RS-232 ou un périphérique du bus série. Voir [Fichiers logiques et canaux](#files-channels) pour la vue d’ensemble.

## SETLFS {#setlfs}

Adresse `$FFBA`. Fixe le numéro de fichier logique, le périphérique et l’adresse secondaire.

| | |
|---|---|
| Entrées | A = numéro de fichier logique, X = périphérique, Y = adresse secondaire (`$FF` pour aucune) |
| Sorties | aucune |
| Registres modifiés | aucun |
| Préparation | aucune |
| Erreurs | aucune |

Range les trois valeurs dans [LA](c64-memory#la) (`$B8`), [FA](c64-memory#fa) (`$BA`) et [SA](c64-memory#sa) (`$B9`), pour le prochain [OPEN](#open), [LOAD](#load) ou [SAVE](#save). Le numéro de fichier logique ne compte pas pour LOAD et SAVE. Rien n’est vérifié ici : une valeur fausse ne se manifeste que dans la routine qui s’en sert.

Une adresse secondaire de `$80` ou plus signifie « aucune » : [OPEN](#open) n’envoie alors ni adresse secondaire ni nom de fichier à un périphérique du bus série. Sur le lecteur de cassettes, seuls les bits 0 et 1 de l’adresse secondaire comptent (voir [SAVE](#save)).

```asm
        lda #2          // fichier logique 2
        ldx #8          // lecteur 8
        ldy #2          // canal de données 2
        jsr $ffba       // SETLFS
```

## SETNAM {#setnam}

Adresse `$FFBD`. Fixe le nom du fichier.

| | |
|---|---|
| Entrées | A = longueur du nom, X/Y = son adresse |
| Sorties | aucune |
| Registres modifiés | aucun |
| Préparation | aucune |
| Erreurs | aucune |

Range la longueur dans [FNLEN](c64-memory#fnlen) (`$B7`) et l’adresse dans [FNADR](c64-memory#fnadr) (`$BB-$BC`). Le nom n’est pas recopié : il doit rester en mémoire jusqu’à l’ouverture du fichier. Une longueur de 0 signifie pas de nom ; X et Y sont alors ignorés. Pour un lecteur de disquettes, le nom peut contenir plus que le nom du fichier : `"DATA,S,W"` ouvre un fichier séquentiel en écriture, `"@0:DATA"` remplace un fichier existant, et sur le canal de commande le nom est une commande. Pour le port RS-232, les quatre premiers octets du nom sont les réglages du port (voir [OPEN](#open)).

```asm
        lda #name_end - name
        ldx #<name
        ldy #>name
        jsr $ffbd       // SETNAM
        // ...
        .encoding "petscii_upper"
name:   .text "SCORES"
name_end:
```

## OPEN {#open}

Adresse `$FFC0`, par le vecteur [IOPEN](c64-memory#iopen) (`$031A`). Ouvre un fichier logique.

| | |
|---|---|
| Entrées | les valeurs fixées par SETLFS et SETNAM |
| Sorties | retenue à 0 si le fichier est ouvert |
| Registres modifiés | A, X, Y |
| Préparation | [SETLFS](#setlfs), [SETNAM](#setnam) |
| Erreurs | 1 trop de fichiers, 2 fichier déjà ouvert, 6 numéro de fichier logique 0, 5 périphérique absent (bus série) ; lecteur de cassettes : 0 STOP enfoncée, 4 fichier introuvable, 5 marque de fin de bande atteinte, 9 pas de tampon cassette |

Ajoute le fichier à la table des fichiers ouverts (10 fichiers au plus), puis prépare le périphérique. Le numéro de fichier logique 0 est refusé avec l’erreur 6. L’adresse secondaire est rangée dans la table avec `$60` ajouté (bits 5 et 6 à 1), la forme qu’utilisent les commandes du bus série ; une valeur de `$80` ou plus garde son bit 7, qui signifie « pas d’adresse secondaire ».

- **Clavier et écran** : rien de plus à faire.
- **Bus série** : avec un nom et une adresse secondaire inférieure à `$80`, OPEN envoie LISTEN, `$F0` + canal, le nom, puis UNLISTEN ; erreur 5 si le périphérique ne répond pas. Sans nom, il n’envoie rien : un périphérique absent ne se manifeste alors qu’à [CHKIN](#chkin) ou [CHKOUT](#chkout).
- **RS-232** : jusqu’à quatre octets du nom sont copiés en `$0293-$0296` : le registre de contrôle, le registre de commande, et une durée de bit personnalisée, utilisée quand le champ de vitesse du registre de contrôle vaut 0. OPEN règle les lignes, choisit la durée des bits pour PAL ou NTSC, et prend deux tampons de 256 octets sous le [haut de la mémoire](#memtop). Il ne renvoie jamais d’erreur : une absence de DSR apparaît dans l’état du RS-232.
- **Lecteur de cassettes** : l’adresse secondaire 0 lit : OPEN attend PLAY, puis cherche sur la bande un en-tête portant le nom donné, ou prend l’en-tête suivant quand il n’y a pas de nom. L’adresse secondaire 1 écrit, et 2 écrit et ajoute une marque de fin de bande au [CLOSE](#close) : OPEN attend RECORD et PLAY et écrit l’en-tête.

La réussite d’OPEN ne signifie pas que le lecteur a trouvé le fichier : lire son [canal d’erreur](#recipe-error-channel) pour le savoir. Un fichier doit être fermé par [CLOSE](#close), même après une erreur du périphérique.

```asm
        lda #2
        ldx #8
        ldy #2
        jsr $ffba       // SETLFS : fichier 2, lecteur 8, canal 2
        lda #4
        ldx #<name
        ldy #>name
        jsr $ffbd       // SETNAM
        jsr $ffc0       // OPEN
        bcs error
        // ...
        .encoding "petscii_upper"
name:   .text "DATA"
```

## CLOSE {#close}

Adresse `$FFC3`, par le vecteur [ICLOSE](c64-memory#iclose) (`$031C`). Ferme un fichier logique.

| | |
|---|---|
| Entrées | A = numéro de fichier logique |
| Sorties | aucune |
| Registres modifiés | A, X, Y |
| Préparation | [CLRCHN](#clrchn) si le fichier est le canal courant |
| Erreurs | aucune en pratique : fermer un fichier qui n’est pas ouvert ne fait rien |

Retire le fichier de la table (la dernière entrée prend sa place) et prévient le périphérique :

- **Bus série** : LISTEN, `$E0` + canal, UNLISTEN, sauf si l’adresse secondaire valait `$80` ou plus. Un lecteur termine alors l’écriture d’un fichier ouvert en écriture. Fermer le canal de commande (adresse secondaire 15) d’un lecteur ferme aussi tous les fichiers ouverts sur ce lecteur, du côté du lecteur seulement : fermer d’abord les fichiers de données.
- **RS-232** : les deux tampons sont rendus et le [haut de la mémoire](#memtop) remonte.
- **Lecteur de cassettes** : pour un fichier en écriture, le dernier bloc est écrit ; avec l’adresse secondaire 2, une marque de fin de bande suit.

CLOSE ne change pas les canaux courants : appeler d’abord [CLRCHN](#clrchn) quand le fichier en fait partie.

```asm
        jsr $ffcc       // CLRCHN
        lda #2
        jsr $ffc3       // CLOSE du fichier 2
```

## CHKIN {#chkin}

Adresse `$FFC6`, par le vecteur [ICHKIN](c64-memory#ichkin) (`$031E`). Fait d’un fichier ouvert le canal d’entrée.

| | |
|---|---|
| Entrées | X = numéro de fichier logique |
| Sorties | aucune |
| Registres modifiés | A, X |
| Préparation | [OPEN](#open) |
| Erreurs | 3 fichier non ouvert, 5 périphérique absent, 6 pas un fichier d’entrée |

Après CHKIN, [CHRIN](#chrin) et [GETIN](#getin) lisent dans le fichier au lieu du clavier. Le périphérique d’entrée est gardé dans [DFLTN](c64-memory#dfltn) (`$99`).

CHKIN commence par remettre [ST](#status) à zéro, et recopie le fichier logique, le périphérique et l’adresse secondaire du fichier dans LA, FA et SA. Pour un périphérique du bus série, il envoie TALK et l’adresse secondaire, puis retourne le bus ; erreur 5 si le périphérique ne répond pas. Un fichier du lecteur de cassettes doit avoir été ouvert en lecture (erreur 6 sinon). Le clavier, l’écran et le port RS-232 sont toujours acceptés.

```asm
        ldx #2
        jsr $ffc6       // CHKIN : lire dans le fichier 2
        bcs error
```

## CHKOUT {#chkout}

Adresse `$FFC9`, par le vecteur [ICKOUT](c64-memory#ickout) (`$0320`). Fait d’un fichier ouvert le canal de sortie.

| | |
|---|---|
| Entrées | X = numéro de fichier logique |
| Sorties | aucune |
| Registres modifiés | A, X |
| Préparation | [OPEN](#open) |
| Erreurs | 3 fichier non ouvert, 5 périphérique absent, 7 pas un fichier de sortie |

Après CHKOUT, [CHROUT](#chrout) écrit dans le fichier au lieu de l’écran. Le périphérique de sortie est gardé dans [DFLTO](c64-memory#dflto) (`$9A`).

Comme CHKIN, CHKOUT remet ST à zéro et recopie les numéros du fichier dans LA, FA et SA. Pour un périphérique du bus série, il envoie LISTEN et l’adresse secondaire ; erreur 5 si le périphérique ne répond pas. Le clavier et un fichier du lecteur de cassettes ouvert en lecture donnent l’erreur 7. Pour le port RS-232, CHKOUT gère les lignes de contrôle du dialogue ; une absence de DSR va dans l’état du RS-232, pas dans la retenue.

```asm
        ldx #4
        jsr $ffc9       // CHKOUT : imprimer dans le fichier 4
        bcs error
```

## CLRCHN {#clrchn}

Adresse `$FFCC`, par le vecteur [ICLRCH](c64-memory#iclrch) (`$0322`). Rétablit les canaux par défaut.

| | |
|---|---|
| Entrées | aucune |
| Sorties | aucune |
| Registres modifiés | A, X |
| Préparation | aucune |
| Erreurs | aucune |

Envoie UNLISTEN si la sortie était un périphérique du bus série, UNTALK si l’entrée en était un, puis remet l’entrée sur le clavier et la sortie sur l’écran. Les fichiers restent ouverts. L’appeler à la fin du transfert, avant [CLOSE](#close), et avant d’afficher à l’écran quand la sortie était redirigée.

Toute routine qui échoue avec un code d’erreur de 1 à 9 appelle elle-même CLRCHN avant de revenir.

```asm
        jsr $ffcc       // CLRCHN
```

## CHRIN {#chrin}

Adresse `$FFCF`, par le vecteur [IBASIN](c64-memory#ibasin) (`$0324`). Lit un octet sur le canal d’entrée.

| | |
|---|---|
| Entrées | aucune |
| Sorties | A = octet lu |
| Registres modifiés | A ; Y aussi en lecture sur le lecteur de cassettes |
| Préparation | [OPEN](#open) et [CHKIN](#chkin), sauf pour le clavier |
| Erreurs | par [READST](#readst) |

Depuis un fichier, CHRIN renvoie l’octet suivant ; vérifier ST avec [READST](#readst) après chacun : le bit 6 à 1 signifie que cet octet était le dernier.

Le comportement dépend du périphérique :

- **Clavier** : CHRIN lit une ligne entière. Le premier appel montre le curseur et laisse l’utilisateur taper et corriger jusqu’à RETURN, puis chaque appel renvoie un caractère de la ligne, et enfin `$0D`. Utiliser [GETIN](#getin) pour lire des touches isolées sans attendre.
- **Écran** (périphérique 3) : CHRIN lit la ligne logique du curseur, du curseur jusqu’à sa fin, un caractère par appel, sans attendre de touche, et termine par `$0D`.
- **Bus série** : CHRIN appelle [ACPTR](#acptr), mais seulement tant que ST vaut 0. Dès qu’un bit de ST est à 1 (fin de fichier, dépassement de délai), elle renvoie `$0D` sans lire le bus : une boucle qui ne teste pas ST ne se termine jamais.
- **Lecteur de cassettes** : les octets viennent du tampon cassette, rechargé bloc par bloc ; le bit 6 de ST marque le dernier octet.
- **RS-232** : CHRIN attend qu’un octet différent de 0 soit dans le tampon de réception.

```asm
        ldx #2
        jsr $ffc6       // CHKIN du fichier 2
loop:   jsr $ffcf       // CHRIN
        jsr $ffd2       // CHROUT : l’afficher
        jsr $ffb7       // READST
        and #$40        // fin de fichier ?
        beq loop
        jsr $ffcc       // CLRCHN
```

## CHROUT {#chrout}

Adresse `$FFD2`, par le vecteur [IBSOUT](c64-memory#ibsout) (`$0326`). Écrit un octet sur le canal de sortie.

| | |
|---|---|
| Entrées | A = octet |
| Sorties | retenue à 0 |
| Registres modifiés | aucun (sur le lecteur de cassettes, A revient à 0 quand un bloc n’a pas pu être écrit) |
| Préparation | [OPEN](#open) et [CHKOUT](#chkout), sauf pour l’écran |
| Erreurs | par [READST](#readst) |

À l’écran, l’octet est un caractère PETSCII affiché au curseur, ou un code de contrôle : `$0D` nouvelle ligne, `$93` effacement de l’écran, `$13` retour en haut à gauche, `$11`/`$91` curseur en bas/en haut, `$1D`/`$9D` à droite/à gauche, `$12`/`$92` inversion activée/désactivée, et les codes de couleur. Écrire les textes avec `.encoding "petscii_upper"` (voir [.encoding](kernalkompiler#encoding)), pas en codes d’écran.

Sur un périphérique du bus série, l’octet est envoyé tel quel, par [CIOUT](#ciout) : il part réellement à l’appel suivant, ou au [CLRCHN](#clrchn). Sur le lecteur de cassettes, il va dans le tampon cassette, écrit sur la bande chaque fois qu’il est plein ; sur le port RS-232, dans le tampon d’émission.

```asm
        lda #$93
        jsr $ffd2       // effacer l’écran
        lda #'A'
        jsr $ffd2       // afficher A
```

## GETIN {#getin}

Adresse `$FFE4`, par le vecteur [IGETIN](c64-memory#igetin) (`$032A`). Prend un caractère sans attendre.

| | |
|---|---|
| Entrées | aucune |
| Sorties | A = caractère, 0 s’il n’y en a pas |
| Registres modifiés | A, X, Y |
| Préparation | aucune pour le clavier ; [OPEN](#open) et [CHKIN](#chkin) sinon |
| Erreurs | par [READST](#readst) |

Depuis le clavier, GETIN prend la plus ancienne touche du tampon clavier ([KEYD](c64-memory#keyd)) et renvoie 0 quand le tampon est vide. Le tampon est rempli par l’IRQ : les interruptions doivent fonctionner, et GETIN les autorise de nouveau quand elle prend une touche. Depuis le port RS-232, elle renvoie 0 quand rien n’est arrivé ; un octet 0 reçu ne se distingue d’un tampon vide que par le bit 3 de l’état du RS-232. Depuis l’écran, le lecteur de cassettes et le bus série, elle fait comme [CHRIN](#chrin).

```asm
wait:   jsr $ffe4       // GETIN
        beq wait        // pas encore de touche
        cmp #' '
        bne wait        // attendre la barre d’espace
```

## CLALL {#clall}

Adresse `$FFE7`, par le vecteur [ICLALL](c64-memory#iclall) (`$032C`). Oublie tous les fichiers ouverts et rétablit les canaux.

| | |
|---|---|
| Entrées | aucune |
| Sorties | aucune |
| Registres modifiés | A, X |
| Préparation | aucune |
| Erreurs | aucune |

Vide la table des fichiers ouverts ([LDTND](c64-memory#ldtnd) = 0) puis fait [CLRCHN](#clrchn). Les fichiers ne sont **pas** fermés sur les périphériques : un fichier en cours d’écriture sur un lecteur reste inachevé, et les tampons du RS-232 restent alloués. Fermer plutôt chaque fichier avec [CLOSE](#close) quand cela compte.

```asm
        jsr $ffe7       // CLALL
```

## READST {#readst}

Adresse `$FFB7`. Lit l’octet d’état.

| | |
|---|---|
| Entrées | aucune |
| Sorties | A = état ; les indicateurs N et Z suivent A |
| Registres modifiés | A |
| Préparation | une opération d’entrée ou de sortie |
| Erreurs | aucune |

Renvoie l’[octet d’état](#status) ST ([STATUS](c64-memory#status), `$90`), qui décrit la dernière opération sur le bus série ou le lecteur de cassettes. Quand le dernier périphérique utilisé est le port RS-232, READST renvoie à la place l’[état du RS-232](#rs232-status), et le remet à zéro.

« Le dernier périphérique utilisé » est le contenu de [FA](c64-memory#fa) (`$BA`) : le périphérique donné à [SETLFS](#setlfs), ou celui du dernier fichier choisi par [CHKIN](#chkin), [CHKOUT](#chkout) ou [CLOSE](#close). Ce n’est pas forcément l’entrée ou la sortie courante.

```asm
        jsr $ffb7       // READST
        and #$40
        bne end_of_file
```

## LOAD {#load}

Adresse `$FFD5`, par le vecteur [ILOAD](c64-memory#iload) (`$0330`). Charge un fichier en mémoire, ou le compare à la mémoire.

| | |
|---|---|
| Entrées | A = 0 pour charger, toute autre valeur pour vérifier ; X/Y = adresse de chargement, utilisée quand l’adresse secondaire vaut 0 |
| Sorties | X/Y = adresse qui suit le dernier octet chargé |
| Registres modifiés | A, X, Y |
| Préparation | [SETLFS](#setlfs), [SETNAM](#setnam) |
| Erreurs | 0 arrêt par la touche STOP, 4 fichier introuvable, 5 périphérique absent, 8 nom de fichier manquant, 9 périphérique interdit ; erreurs de vérification dans ST |

L’adresse secondaire donnée à SETLFS choisit où va le fichier : avec 0, à l’adresse contenue dans X/Y ; avec toute autre valeur (1 par convention), à l’adresse écrite dans les deux premiers octets du fichier (un fichier PRG garde sa propre adresse). Le clavier, l’écran et le port RS-232 ne peuvent pas charger (erreur 9). En mode vérification, la mémoire n’est pas modifiée : une différence met à 1 le bit 4 de [ST](#status), et LOAD revient quand même avec la retenue à 0.

- **Bus série** (tout périphérique au-dessus de 3, imprimantes comprises) : un nom est obligatoire (erreur 8). LOAD envoie le nom sur le canal 0, demande au périphérique de parler, et lit les deux octets d’adresse : erreur 5 si le périphérique ne répond pas, erreur 4 si le premier octet n’arrive pas (le lecteur n’a pas trouvé le fichier). La touche STOP est testée avant chaque octet ; quand elle est enfoncée, LOAD ferme le canal et revient avec la retenue à 1 et A = 0, sans message.
- **Lecteur de cassettes** : le nom peut être vide, ce qui charge le programme suivant sur la bande. Un programme sauvegardé comme non relogeable (voir [SAVE](#save)) retourne toujours à sa propre adresse, même avec l’adresse secondaire 0. Atteindre une marque de fin de bande pendant la recherche renvoie l’erreur 5 ; une erreur de lecture revient avec la retenue à 1 et le bit 4 de ST à 1.

LOAD et SAVE n’utilisent pas la table des fichiers ouverts : ni OPEN ni CLOSE ne sont nécessaires. L’adresse de fin est aussi laissée dans [EAL](c64-memory#eal) (`$AE-$AF`) ; X/Y n’ont de sens que si la retenue est à 0.

Les octets sont écrits par de simples écritures, sous la configuration mémoire courante : un fichier chargé sur `$A000-$BFFF` ou `$E000-$FFFF` arrive dans la RAM sous les ROM, mais sur `$D000-$DFFF` il va dans les circuits d’entrées-sorties quand ils sont visibles.

```asm
        lda #1
        ldx #8
        ldy #1          // charger à l’adresse du fichier
        jsr $ffba       // SETLFS
        lda #4
        ldx #<name
        ldy #>name
        jsr $ffbd       // SETNAM
        lda #0          // charger, pas vérifier
        jsr $ffd5       // LOAD
        bcs error
        // ...
        .encoding "petscii_upper"
name:   .text "GAME"
```

## SAVE {#save}

Adresse `$FFD8`, par le vecteur [ISAVE](c64-memory#isave) (`$0332`). Sauvegarde un bloc de mémoire dans un fichier.

| | |
|---|---|
| Entrées | A = adresse d’un pointeur de page zéro vers le début ; X/Y = adresse qui suit le dernier octet |
| Sorties | aucune |
| Registres modifiés | A, X, Y |
| Préparation | [SETLFS](#setlfs), [SETNAM](#setnam), le pointeur de début |
| Erreurs | 0 arrêt par la touche STOP, 5 périphérique absent, 8 nom de fichier manquant, 9 périphérique interdit ; erreurs de disquette dans le lecteur |

L’adresse de début n’est pas passée directement : elle est rangée dans deux octets de la page zéro (poids faible d’abord) et A donne l’adresse de ces deux octets. X/Y donnent la fin, **un de plus que le dernier octet** sauvegardé ; le dernier octet qui peut être sauvegardé est donc `$FFFE`. Le fichier commence par l’adresse de début, pour que LOAD avec une adresse secondaire autre que 0 le remette au même endroit.

- **Bus série** : un nom est obligatoire (erreur 8). L’adresse secondaire donnée à SETLFS est ignorée : SAVE ouvre toujours le canal 1 du périphérique. La touche STOP est testée après chaque octet (retenue à 1, A = 0).
- **Lecteur de cassettes** : le nom peut être vide. Le bit 0 de l’adresse secondaire écrit un programme non relogeable, que LOAD remet toujours à sa propre adresse ; le bit 1 écrit une marque de fin de bande après le programme.
- Le clavier, l’écran et le port RS-232 donnent l’erreur 9.

Une disquette pleine ou un nom de fichier existant sont des erreurs du lecteur, pas de SAVE : lire le [canal d’erreur](#recipe-error-channel) pour savoir si le fichier a été écrit.

```asm
        lda #<$c000
        sta $fb
        lda #>$c000
        sta $fc         // début : $c000
        lda #1
        ldx #8
        ldy #0
        jsr $ffba       // SETLFS
        lda #4
        ldx #<name
        ldy #>name
        jsr $ffbd       // SETNAM
        lda #$fb        // le pointeur de début est en $fb
        ldx #<$c100
        ldy #>$c100     // fin : $c0ff compris
        jsr $ffd8       // SAVE
        bcs error
        // ...
        .encoding "petscii_upper"
name:   .text "DATA"
```
