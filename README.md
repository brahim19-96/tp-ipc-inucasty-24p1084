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

Les captures PNG proviennent directement de l'affichage réel de la VM Parrot OS, avec les commandes exécutées dans Konsole et le nom complet visible. `outils/demo_terminal.sh` et `outils/essais_visuels.py` reproduisent les démonstrations. Le compte Linux est `adamaabanda` ; l'horloge de la VM figure telle quelle dans les captures.

`resultats/essais.txt` conserve les essais de référence et `resultats/mesures.csv` leurs mesures. Les temps sont propres à la VM ; les essais de blocage utilisent volontairement `timeout` (retour 124 attendu). Aucun binaire n'est requis dans le dépôt.

Dépôt : https://github.com/brahim19-96/tp-ipc-inucasty-24p1084
