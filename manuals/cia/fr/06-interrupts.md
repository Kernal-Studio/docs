# Interruptions {#interrupts}

Chaque CIA regroupe cinq sources d’interruption. Quand une source autorisée se produit, le circuit tire sa sortie d’interruption vers le bas : le CIA 1 pilote la ligne IRQ du processeur, le CIA 2 la ligne NMI. La ligne reste basse jusqu’à ce que le programme lise le registre de contrôle des interruptions.

## Registre de contrôle des interruptions {#icr}

Le registre de contrôle des interruptions (ICR, décalage `$D` : [`$DC0D`](c64-memory#ciaicr), [`$DD0D`](c64-memory#ci2icr)) réunit deux registres à une même adresse : la lecture donne les **indicateurs** des événements, l’écriture modifie le **masque** des sources autorisées.

| Bit | Source |
|---|---|
| 0 | Passage sous zéro du temporisateur A |
| 1 | Passage sous zéro du temporisateur B |
| 2 | L’horloge temps réel atteint l’alarme |
| 3 | Registre à décalage : 8 bits reçus ou envoyés |
| 4 | Front descendant sur la broche FLAG |
| 7 | Lecture : au moins un indicateur d’une source autorisée est à 1 (le circuit tire sa ligne d’interruption) ; écriture : voir plus bas |

#### Lecture

Un indicateur passe à 1 quand son événement se produit, **que la source soit autorisée ou non** : un programme peut surveiller le registre pour n’importe quel événement sans utiliser d’interruption. Le bit 7 ne passe à 1 que si un indicateur est à 1 et que sa source est autorisée.

La lecture du registre **efface tous les indicateurs** et relâche la ligne d’interruption. Un programme qui surveille une source perd donc les autres indicateurs lus en même temps : conserver l’octet lu et y tester tous les bits nécessaires.

#### Écriture

Le bit 7 de la valeur écrite indique quoi faire des bits à 1 ; les bits à 0 laissent leur source inchangée :

| Valeur écrite | Effet |
|---|---|
| `%1xxxxxxx` | Autorise les sources dont les bits sont à 1 |
| `%0xxxxxxx` | Interdit les sources dont les bits sont à 1 |

Par exemple, `$81` autorise le temporisateur A, `$01` l’interdit, `$7F` interdit tout, `$82` autorise le temporisateur B et laisse le temporisateur A tel quel. Le masque ne peut pas être relu.

Si une source est autorisée alors que son indicateur est déjà à 1, la ligne d’interruption passe tout de suite à l’état bas. Lire le registre pour effacer les anciens indicateurs avant d’autoriser une source, ou avant `CLI`.

## Acquitter une interruption {#acknowledge}

Un gestionnaire d’interruption doit lire l’ICR du CIA qui l’a provoquée ; sinon la ligne reste basse :

```asm
lda $dc0d        // acquitte le CIA 1 (et donne la cause)
```

Le gestionnaire habituel lit `$DC0D` une seule fois, conserve la valeur et teste les bits des sources qu’il a autorisées. S’il sert aussi le VIC-II (même ligne IRQ), il doit également acquitter le VIC-II dans `$D019` quand ce circuit en est la cause.

Un acquittement oublié n’a pas le même effet sur les deux lignes :

- **IRQ** (CIA 1) est sensible au niveau : dès que le gestionnaire revient par `RTI`, le processeur reprend l’interruption. Le programme semble figé et exécute le gestionnaire en boucle.
- **NMI** (CIA 2) est sensible au front : le processeur ne réagit qu’au front descendant. Si le gestionnaire ne lit pas `$DD0D`, la ligne reste basse, aucun nouveau front ne peut se produire, et ni le CIA 2 ni RESTORE ne peuvent plus provoquer de NMI.

L’indicateur apparaît dans le registre au passage sous zéro ; l’interruption atteint le processeur un cycle ou deux plus tard, puis le processeur termine son instruction en cours. Un code dont le minutage est critique (effets de trame stables lancés par un temporisateur) doit tenir compte de ce délai variable.

## IRQ du CIA 1 {#cia1-irq}

Après une réinitialisation, le KERNAL programme le temporisateur A du CIA 1 pour qu’il passe sous zéro 60 fois par seconde et autorise son interruption. Le gestionnaire (vecteur `$0314-$0315` en RAM, normalement `$EA31`) met à jour l’horloge `TI`, fait clignoter le curseur, vérifie les touches du lecteur de cassettes, lit le clavier, puis lit `$DC0D` et revient.

Un programme peut garder cette interruption et y ajouter son propre code : faire pointer `$0314-$0315` sur sa routine et terminer celle-ci par `JMP $EA31`. Il peut aussi l’interdire (voir [arrêter l’interruption du KERNAL](#recipe-stop-kernal-irq)) : le tampon clavier, l’horloge `TI` et le curseur s’arrêtent alors.

Avec le KERNAL masqué (`$01` = `$35`), le processeur prend son vecteur dans la RAM en `$FFFE-$FFFF`, et le gestionnaire du programme doit tout faire lui-même, acquittement compris.

## NMI du CIA 2 {#cia2-nmi}

Le KERNAL laisse toutes les interruptions du CIA 2 interdites, sauf quand le RS-232 est ouvert. Le vecteur de NMI est `$FFFA-$FFFB` en ROM, qui passe par `$0318-$0319` en RAM. Un gestionnaire de NMI doit sauvegarder et restaurer les registres qu’il utilise, et lire `$DD0D`.

Comme `SEI` ne la masque pas, une interruption de temporisateur du CIA 2 permet d’interrompre un code qui s’exécute avec les interruptions interdites. La même propriété en fait un piège : un programme qui masque le KERNAL sans placer de gestionnaire de NMI en `$FFFA` plante à l’appui sur RESTORE. Une protection courante fait pointer `$FFFA-$FFFB` sur un `RTI`. Une autre lance une interruption de temporisateur du CIA 2 et ne l’acquitte jamais : la ligne NMI reste basse et RESTORE n’a plus aucun effet.
