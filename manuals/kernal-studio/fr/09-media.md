# Disquettes, cassettes et cartouches {#media}

## Charger un programme {#load-program}

**Émulateur ▸ Charger un programme…** ouvre les fichiers PRG, D64, G64, T64, TAP et CRT. Pour une disquette ou une archive, une liste montre les programmes : en choisir un, puis **Lancer** ou **Charger sans lancer**, qui met en pause à sa première instruction.

Le chargement est accéléré quand un programme est lancé de cette façon.

## Le lecteur de disquette {#disk-drive}

Les commandes du lecteur sont dans **Émulateur ▸ Lecteur 8** et dans la barre d’outils.

![Les commandes du lecteur de disquette](images/drive-menu.png)

- **Lecteur 8 allumé** allume ou éteint le lecteur. L’émulation est plus rapide quand il est éteint. La ROM du 1541 est nécessaire.
- **Insérer une disquette…** prend un fichier D64 ou G64.
- **Enregistrer la disquette sous…** écrit ce que les programmes ont modifié. G64 garde toute la disquette, D64 seulement ses secteurs standard.

Le 1541 est émulé avec son propre processeur : les chargeurs rapides fonctionnent. Avec un C16 ou un Plus/4, les paramètres du projet proposent aussi le 1551, un lecteur plus rapide.

**Note :** ce qu’un programme écrit sur une disquette, une cassette ou une cartouche reste dans l’émulateur tant que ce n’est pas enregistré. Un signe dans la barre d’outils le rappelle.

## Le magnétophone {#datasette}

**Émulateur ▸ Magnétophone** insère une cassette (TAP ou T64) ou une cassette vierge, et offre les touches du vrai appareil : PLAY, RECORD, STOP, rembobinage, avance rapide.

Comme en vrai, la bande n’avance que lorsque l’ordinateur met le moteur en marche. Pour charger à la main : saisir `LOAD`, puis appuyer sur PLAY. Pour sauvegarder : saisir `SAVE"NOM"`, puis appuyer sur RECORD et PLAY, et garder la cassette avec **Enregistrer la cassette sous…**.

## Les cartouches {#cartridges}

**Émulateur ▸ Cartouche ▸ Brancher une cartouche…** prend un fichier CRT, pour C64 ou C128. La machine redémarre.

| Type | Remarques |
|---|---|
| 8K, 16K et Ultimax standard | |
| Magic Desk, Ocean, Simons’ BASIC, Epyx FastLoad | |
| Freezers : Action Replay, Retro Replay, Nordic Power, Atomic Power, Final Cartridge I et III, KCS Power, Super Snapshot V5, Freeze Frame | **Geler** interrompt le programme et ouvre le menu de la cartouche ; **Réinitialiser** redémarre la machine et garde sa mémoire |
| EasyFlash | **Enregistrer la cartouche sous…** garde ce qui a été écrit dans sa mémoire |

**Geler** et **Réinitialiser** sont les deux boutons de la vraie cartouche. Ils sont dans **Émulateur ▸ Cartouche** et dans la barre d’outils.

Super Snapshot V4, Final Cartridge Plus, Expert et Magic Formel ne sont pas prises en charge.

Le manuel [Périphériques et formats de fichiers du C64](peripherals#overview) détaille le lecteur, les cassettes et ces fichiers.
