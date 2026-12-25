# Installation {#installation}

Les paquets se trouvent sur la page des versions du projet : `https://github.com/Kernal-Studio/kernal-studio/releases`.

## Linux {#install-linux}

Télécharger le fichier `.AppImage`, le rendre exécutable, puis l’ouvrir :

```text
chmod +x kernal-studio-*.AppImage
```

Il fonctionne sur Debian 12, Ubuntu 22.04, Fedora, RHEL 9 et les versions suivantes. S’il ne démarre pas sur un système sans FUSE, le lancer avec `--appimage-extract-and-run`.

## Windows {#install-windows}

Décompresser le `.zip` et lancer `kernal-studio.exe`. Le programme n’est pas signé : Windows affiche un avertissement au premier lancement. Choisir **Informations complémentaires**, puis **Exécuter quand même**.

## macOS {#install-macos}

Ouvrir le `.dmg` et glisser Kernal Studio dans Applications. Le programme n’est pas signé : après la première tentative d’ouverture, aller dans **Réglages Système ▸ Confidentialité et sécurité** et choisir **Ouvrir quand même**.

Les touches de fonction peuvent nécessiter Fn. macOS garde F11 (pas à pas détaillé) pour lui tant que ce raccourci n’est pas désactivé dans **Réglages Système ▸ Clavier**.

**Note :** les paquets pour Windows et macOS n’ont pas encore été essayés sur de vraies machines. Les retours sont bienvenus.

## Mises à jour {#updates}

**Aide ▸ À propos de Kernal Studio** affiche la version et en cherche une plus récente avec **Rechercher les mises à jour**. **Mettre à jour** la télécharge et remplace le programme, puis **Redémarrer Kernal Studio** la lance.

Cocher **Vérifier au lancement** pour être prévenu des nouvelles versions. GitHub est alors interrogé à chaque lancement ; rien n’est vérifié sinon.

Un programme compilé à partir des sources se met à jour à partir des sources.

## Où sont rangés les fichiers {#stored-files}

Les paramètres, les thèmes de l’éditeur et les manuels téléchargés sont dans un seul dossier :

| Système | Dossier |
|---|---|
| Linux | `~/.config/kernal-studio` |
| Windows | `%APPDATA%\kernal-studio` |
| macOS | `~/Library/Application Support/kernal-studio` |

Les paramètres sont dans le fichier `c64.toml` de ce dossier. Ce qui concerne un projet est dans le projet lui-même : voir [Le dossier .c64](#c64-folder).
