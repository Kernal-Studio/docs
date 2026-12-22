# Résumé des routines {#summary}

Les 39 routines de la [table de sauts](#jump-table), par ordre d’adresse. Les routines munies d’un vecteur passent par un [vecteur en RAM](#vectors) qu’un programme peut rediriger. La dernière colonne donne l’endroit où commence le code de chaque routine dans la ROM 901227-03, ce qui aide à lire un désassemblage ou à poser un point d’arrêt ; il change d’une ROM à l’autre, si bien que les programmes appellent toujours la table. LOAD et SAVE commencent par quelques instructions qui rangent leurs paramètres avant de sauter par leur vecteur.

| Adresse | Nom | Rôle | Vecteur | Corps |
|---|---|---|---|---|
| `$FF81` | [CINT](#cint) | Initialiser le VIC-II et l’éditeur d’écran | | `$FF5B` |
| `$FF84` | [IOINIT](#ioinit) | Initialiser les CIA, le SID et le port du processeur | | `$FDA3` |
| `$FF87` | [RAMTAS](#ramtas) | Effacer les pages 0, 2 et 3, tester la RAM, fixer les limites de la mémoire | | `$FD50` |
| `$FF8A` | [RESTOR](#restor) | Rétablir les vecteurs en RAM par défaut | | `$FD15` |
| `$FF8D` | [VECTOR](#vector) | Lire ou fixer tous les vecteurs en RAM | | `$FD1A` |
| `$FF90` | [SETMSG](#setmsg) | Choisir les messages affichés par le KERNAL | | `$FE18` |
| `$FF93` | [SECOND](#second) | Envoyer une adresse secondaire après LISTEN | | `$EDB9` |
| `$FF96` | [TKSA](#tksa) | Envoyer une adresse secondaire après TALK | | `$EDC7` |
| `$FF99` | [MEMTOP](#memtop) | Lire ou fixer le haut de la mémoire | | `$FE25` |
| `$FF9C` | [MEMBOT](#membot) | Lire ou fixer le bas de la mémoire | | `$FE34` |
| `$FF9F` | [SCNKEY](#scnkey) | Lire le clavier | | `$EA87` |
| `$FFA2` | [SETTMO](#settmo) | Fixer l’indicateur de délai des cartouches IEEE-488 | | `$FE21` |
| `$FFA5` | [ACPTR](#acptr) | Recevoir un octet du bus série | | `$EE13` |
| `$FFA8` | [CIOUT](#ciout) | Envoyer un octet sur le bus série | | `$EDDD` |
| `$FFAB` | [UNTLK](#untlk) | Envoyer UNTALK sur le bus série | | `$EDEF` |
| `$FFAE` | [UNLSN](#unlsn) | Envoyer UNLISTEN sur le bus série | | `$EDFE` |
| `$FFB1` | [LISTEN](#listen) | Ordonner à un périphérique d’écouter | | `$ED0C` |
| `$FFB4` | [TALK](#talk) | Ordonner à un périphérique de parler | | `$ED09` |
| `$FFB7` | [READST](#readst) | Lire l’octet d’état | | `$FE07` |
| `$FFBA` | [SETLFS](#setlfs) | Fixer le fichier logique, le périphérique et l’adresse secondaire | | `$FE00` |
| `$FFBD` | [SETNAM](#setnam) | Fixer le nom du fichier | | `$FDF9` |
| `$FFC0` | [OPEN](#open) | Ouvrir un fichier logique | `IOPEN` | `$F34A` |
| `$FFC3` | [CLOSE](#close) | Fermer un fichier logique | `ICLOSE` | `$F291` |
| `$FFC6` | [CHKIN](#chkin) | Faire d’un fichier le canal d’entrée | `ICHKIN` | `$F20E` |
| `$FFC9` | [CHKOUT](#chkout) | Faire d’un fichier le canal de sortie | `ICKOUT` | `$F250` |
| `$FFCC` | [CLRCHN](#clrchn) | Rétablir les canaux clavier et écran | `ICLRCH` | `$F333` |
| `$FFCF` | [CHRIN](#chrin) | Lire un octet sur le canal d’entrée | `IBASIN` | `$F157` |
| `$FFD2` | [CHROUT](#chrout) | Écrire un octet sur le canal de sortie | `IBSOUT` | `$F1CA` |
| `$FFD5` | [LOAD](#load) | Charger ou vérifier un fichier en mémoire | `ILOAD` | `$F49E` |
| `$FFD8` | [SAVE](#save) | Sauvegarder la mémoire dans un fichier | `ISAVE` | `$F5DD` |
| `$FFDB` | [SETTIM](#settim) | Régler l’horloge des jiffies | | `$F6E4` |
| `$FFDE` | [RDTIM](#rdtim) | Lire l’horloge des jiffies | | `$F6DD` |
| `$FFE1` | [STOP](#stop) | Tester la touche STOP | `ISTOP` | `$F6ED` |
| `$FFE4` | [GETIN](#getin) | Prendre un caractère sans attendre | `IGETIN` | `$F13E` |
| `$FFE7` | [CLALL](#clall) | Oublier tous les fichiers ouverts et rétablir les canaux | `ICLALL` | `$F32F` |
| `$FFEA` | [UDTIM](#udtim) | Avancer l’horloge des jiffies et lire la touche STOP | | `$F69B` |
| `$FFED` | [SCREEN](#screen) | Donner la taille de l’écran | | `$E505` |
| `$FFF0` | [PLOT](#plot) | Lire ou fixer la position du curseur | | `$E50A` |
| `$FFF3` | [IOBASE](#iobase) | Donner l’adresse des circuits d’entrées-sorties | | `$E500` |

## Routines par thème {#by-subject}

- Système : [CINT](#cint), [IOINIT](#ioinit), [RAMTAS](#ramtas), [RESTOR](#restor), [VECTOR](#vector), [SETMSG](#setmsg), [MEMTOP](#memtop), [MEMBOT](#membot), [SETTMO](#settmo), [IOBASE](#iobase).
- Fichiers et canaux : [SETLFS](#setlfs), [SETNAM](#setnam), [OPEN](#open), [CLOSE](#close), [CHKIN](#chkin), [CHKOUT](#chkout), [CLRCHN](#clrchn), [CHRIN](#chrin), [CHROUT](#chrout), [GETIN](#getin), [CLALL](#clall), [READST](#readst), [LOAD](#load), [SAVE](#save).
- Bus série : [LISTEN](#listen), [SECOND](#second), [CIOUT](#ciout), [UNLSN](#unlsn), [TALK](#talk), [TKSA](#tksa), [ACPTR](#acptr), [UNTLK](#untlk).
- Clavier, écran et horloge : [SCNKEY](#scnkey), [STOP](#stop), [SCREEN](#screen), [PLOT](#plot), [SETTIM](#settim), [RDTIM](#rdtim), [UDTIM](#udtim).
