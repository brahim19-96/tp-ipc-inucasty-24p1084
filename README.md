# TP IPC — INUCASTY GI3

Adama Abanda Brahim Arthur — matricule 24p1084.

## Compiler et vérifier sous Linux

```sh
make -B -j2
python3 test.py
```

Chaque fichier `codes/code_questions_..._fiche_IPC_exercice_NN.c` correspond aux questions de l'exercice NN. Le fichier `document/correspondance.json` donne la correspondance exacte. Les exercices 4, 6 et 8 reprennent le même moteur avec des modes distincts. Les commentaires expliquent les choix de synchronisation.

## Rapport LaTeX

Le rapport se trouve dans `document/rapport.pdf` et sa source commentée dans `document/rapport.tex`.

```sh
cd document
tectonic rapport.tex
```

Les captures PNG proviennent directement de l'affichage réel de la VM Parrot OS : bureau, fenêtre Konsole et invite Bash habituelle `adamaabanda@parrot` sont visibles. Chaque capture affiche le nom complet et la sortie de `/etc/os-release` identifiant Parrot Security 7.4. `outils/terminal_natif.py` transmet les commandes à un vrai Bash interactif, sans remplacer son invite ; `outils/session_capture_native.py` ouvre la fenêtre Konsole (dépendance Python : pexpect). `outils/essais_visuels.py` reproduit les scénarios multi-processus. L'horloge de la VM figure telle quelle dans les captures.

`resultats/essais.txt` conserve les essais de référence et `resultats/mesures.csv` leurs mesures. Les temps sont propres à la VM ; les essais de blocage utilisent volontairement `timeout` (retour 124 attendu). Aucun binaire n'est requis dans le dépôt.

Dépôt : https://github.com/brahim19-96/tp-ipc-inucasty-24p1084

## Correspondance des questions

| Exercice | Questions | Source | Commande de départ |
|---|---|---|---|
| 1 | 1 à 4 | [code_questions_01_02_03_04_fiche_IPC_exercice_01.c](codes/code_questions_01_02_03_04_fiche_IPC_exercice_01.c) | `bin/ex01` |
| 2 | 1 à 3 | [code_questions_01_02_03_fiche_IPC_exercice_02.c](codes/code_questions_01_02_03_fiche_IPC_exercice_02.c) | `bin/ex02` |
| 3 | 1 à 3 | [code_questions_01_02_03_fiche_IPC_exercice_03.c](codes/code_questions_01_02_03_fiche_IPC_exercice_03.c) | `bin/ex03` |
| 4 | 1 à 3 | [code_questions_01_02_03_fiche_IPC_exercice_04.c](codes/code_questions_01_02_03_fiche_IPC_exercice_04.c) | `bin/ex04 processus course` |
| 5 | 1 à 4 | [code_questions_01_02_03_04_fiche_IPC_exercice_05.c](codes/code_questions_01_02_03_04_fiche_IPC_exercice_05.c) | `bin/ex05 creer /tmp/fifo_tp` |
| 6 | 1 à 3 | [code_questions_01_02_03_fiche_IPC_exercice_06.c](codes/code_questions_01_02_03_fiche_IPC_exercice_06.c) | `bin/ex06 processus protege 1` |
| 7 | 1 à 4 | [code_questions_01_02_03_04_fiche_IPC_exercice_07.c](codes/code_questions_01_02_03_04_fiche_IPC_exercice_07.c) | `bin/ex07 serveur sem /ipc_tp` |
| 8 | 1 à 3 | [code_questions_01_02_03_fiche_IPC_exercice_08.c](codes/code_questions_01_02_03_fiche_IPC_exercice_08.c) | `bin/ex08 threads protege 1` |
| 9 | 1 à 3 | [code_questions_01_02_03_fiche_IPC_exercice_09.c](codes/code_questions_01_02_03_fiche_IPC_exercice_09.c) | `bin/ex09 threads` |
| 10 | 1 à 4 | [code_questions_01_02_03_04_fiche_IPC_exercice_10.c](codes/code_questions_01_02_03_04_fiche_IPC_exercice_10.c) | `bin/ex10 equitable` |
| 11 | 1 à 4 | [code_questions_01_02_03_04_fiche_IPC_exercice_11.c](codes/code_questions_01_02_03_04_fiche_IPC_exercice_11.c) | `bin/ex11 1` |
| 12 | 1 à 4 | [code_questions_01_02_03_04_fiche_IPC_exercice_12.c](codes/code_questions_01_02_03_04_fiche_IPC_exercice_12.c) | `bin/ex12` |
| 13 | 1 à 4 | [code_questions_01_02_03_04_fiche_IPC_exercice_13.c](codes/code_questions_01_02_03_04_fiche_IPC_exercice_13.c) | `bin/ex13 robuste` |
| 14 | 1 à 4 | [code_questions_01_02_03_04_fiche_IPC_exercice_14.c](codes/code_questions_01_02_03_04_fiche_IPC_exercice_14.c) | `bin/ex14 100000000` |
| 15 | 1 à 4 | [code_questions_01_02_03_04_fiche_IPC_exercice_15.c](codes/code_questions_01_02_03_04_fiche_IPC_exercice_15.c) | `bin/ex15 unix 4 4096 500 resultats/nouvel_essai normal` |

La note de conception de deux pages est dans `document/note_conception.pdf`, avec sa source LaTeX commentée. Les graphiques de débit, médiane et p99 sont calculés depuis le CSV par `outils/graphiques.py` (dépendance Python : reportlab). Les PDF vectoriels fournis suffisent pour recompiler le rapport.

## Gestion des processus sous Linux

Le second TP, realise sous Parrot OS, dispose de son [dossier et compte rendu](gestion-processus/README.md), de scripts commentes, de journaux de tests et de captures du terminal.

