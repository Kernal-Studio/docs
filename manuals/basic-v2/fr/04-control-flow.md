# Structures de contrôle {#control-flow}

Un programme s'exécute ligne après ligne, dans l'ordre des numéros, et instruction après instruction à l'intérieur d'une ligne. Les instructions ci-dessous modifient cet ordre.

## Conditions {#conditions}

[IF](#if) évalue une expression ; si elle est non nulle (vraie), le reste de la ligne est exécuté, sinon le BASIC passe directement à la **ligne** suivante :

```basic
10 INPUT "AGE";A
20 IF A<18 THEN PRINT "MINOR":GOTO 40
30 PRINT "ADULT"
40 END
```

Toutes les instructions placées après `THEN` sur la même ligne dépendent de la condition. `IF A THEN 100` et `IF A GOTO 100` sautent tous deux à la ligne 100. Il n'existe pas de ELSE : l'usage est de sauter par-dessus l'alternative, comme ci-dessus.

## Boucles {#loops}

[FOR](#for) et [NEXT](#next) répètent un bloc avec un compteur :

```basic
10 FOR I=1 TO 10 STEP 2
20 PRINT I;
30 NEXT I
```

- Le compteur doit être une variable flottante simple (ni entière `%`, ni élément de tableau).
- [STEP](#step) est facultatif (1 par défaut) et peut être négatif ou fractionnaire.
- Le test a lieu au NEXT : le corps de boucle est donc toujours exécuté au moins une fois, même avec `FOR I=1 TO 0`.
- `NEXT` seul ferme la boucle la plus intérieure ; `NEXT J,I` ferme deux boucles imbriquées d'un coup.
- Lancer un FOR sur une variable dont une boucle est déjà ouverte abandonne cette boucle et toutes celles ouvertes à l'intérieur.

Sortir d'une boucle avant la fin par GOTO est permis mais laisse son entrée sur la pile ; elle est libérée quand un nouveau FOR utilise la même variable. Les boucles sans compteur s'écrivent avec IF et GOTO.

## Sauts et sous-programmes {#jumps-and-subroutines}

[GOTO](#goto) poursuit l'exécution à la ligne indiquée. [GOSUB](#gosub) fait de même mais mémorise le point de départ ; [RETURN](#return) revient à l'instruction qui suit le GOSUB :

```basic
10 FOR I=1 TO 3:GOSUB 100:NEXT
20 END
100 PRINT "LINE";I
110 RETURN
```

La cible doit être un numéro de ligne constant ; une ligne absente provoque `?UNDEF'D STATEMENT ERROR`. Pour trouver une ligne, le BASIC la cherche depuis le début du programme (ou depuis la ligne courante quand la cible est plus loin) : les sous-programmes appelés souvent sont donc plus rapides placés au début.

Les boucles FOR et les appels GOSUB partagent la pile du processeur : une imbrication trop profonde se termine par `?OUT OF MEMORY ERROR`. Un RETURN sans GOSUB en attente provoque `?RETURN WITHOUT GOSUB ERROR`.

## Branchements calculés {#computed-jumps}

[ON](#on) choisit une cible dans une liste selon une valeur :

```basic
10 GET K$:IF K$="" THEN 10
20 ON VAL(K$) GOSUB 100,200,300
30 GOTO 10
```

La valeur est tronquée en entier ; 1 choisit la première ligne, 2 la deuxième, etc. Si elle vaut 0 ou dépasse le nombre de lignes, l'instruction ne fait rien et le programme continue. Une valeur négative, ou supérieure à 255, provoque `?ILLEGAL QUANTITY ERROR`.

## Arrêt et reprise {#stopping-and-resuming}

[END](#end) arrête le programme sans message ; [STOP](#stop) l'arrête en affichant `BREAK IN ligne`. L'appui sur RUN/STOP a le même effet que STOP. Après un arrêt, les variables peuvent être examinées ou modifiées en mode direct, et [CONT](#cont) reprend l'exécution là où elle s'est arrêtée, tant que le programme n'a pas été modifié.

Le programme s'arrête aussi sur toute erreur. [RUN](#run) le relance depuis le début après avoir effacé toutes les variables ; `GOTO ligne` en mode direct le relance depuis une ligne donnée en conservant les variables.
