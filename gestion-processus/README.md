# Gestion des processus sous Linux - Parrot OS

Adama Abanda Brahim Arthur - matricule **24p1084** - GI3.

Ce dossier correspond à la nouvelle fiche `Fiche_TP_Gestion_Processus_Linux.pdf`.
Les dix exercices sont exécutés dans Parrot Security 7.4, sans sudo. Le rapport
est rédigé en LaTeX et les captures montrent le bureau Linux, Konsole et
l'invite habituelle `adamaabanda@parrot`.

## Fichiers à remettre

- `document/rapport_processus.pdf` et sa source commentée `.tex` : compte rendu.
- `document/architecture_superviseur.pdf` et `.tex` : note de deux pages.
- `codes/` : scripts Bash et garde d'identité Python commentés.
- `resultats/tests.txt`, `resultats/tests/`, `resultats/trace.log` et
  `resultats/terminal_*.log` : tests, journaux et transcriptions réels.
- `captures/parrot_*.png` : images brutes de la VM, sans capture VS Code.

## Correspondance avec les exercices

| Exercice | Réponse et source | Preuve |
|---|---|---|
| 1 - observation | Commandes `ps`, `pstree`, `pgrep`, `top`, analyse du rapport | `parrot_01.png`, `parrot_01b.png` |
| 2 - jobs | `sleep`, Ctrl+C, Ctrl+Z, `jobs -l`, `bg`, `fg` dans le vrai Bash | `parrot_02.png` |
| 3 - signaux | `kill`, `wait`, `ps`, tableau comparatif dans le rapport | `parrot_03.png` |
| 4 - filtrage | `pgrep`, `ps -u`, `pkill` limité au groupe du sleep de test | `parrot_04.png`, `parrot_04b.png` |
| 5 - priorités | `nice`, `renice`, `ps`; calcul borné dans `outils/demos.py` | `parrot_05.png`, `parrot_05b.png` |
| 6 - parent/enfant | `codes/code_exercice_06_parent.sh` | `parrot_06.png` |
| 7 - diagnostic | Commandes et procédure du rapport | `parrot_07.png`, `parrot_07b.png` |
| 8 - trap | `codes/code_exercice_08_superviseur.sh` | `parrot_08.png`, `resultats/second_terminal.txt` |
| 9 - procfs/trace | Commandes du rapport et `resultats/trace.log` | `parrot_09.png`, `parrot_09b.png` |
| 10 - mini-projet | `codes/code_exercice_10_superviseur_projet.sh`, garde `codes/identite_processus.py` | `parrot_10.png`, `resultats/tests/` |

Les captures sont pilotées par `outils/capturer.py` (dépendance : pexpect).
Il ouvre un Bash interactif et lui transmet les commandes : l'invite et les
sorties ne sont pas redessinées. Le signal de la démonstration 8 est envoyé
depuis une seconde session SSH, après identification du superviseur.
Les transcriptions brutes conservent les séquences ANSI du terminal ; le
mémo `codes/commandes_exercices.txt` fournit aussi les commandes en texte lisible.

## Exécution sous Linux

Prérequis : Bash, Python 3 avec `os.pidfd_open` et `signal.pidfd_send_signal`,
procps, psmisc, strace, coreutils et util-linux. Ces outils sont présents dans
la VM utilisée. Le garde ne remplace pas pidfd par un `kill` non vérifié si
l'interface est indisponible.

```sh
chmod +x codes/*.sh
python3 test.py
codes/code_exercice_06_parent.sh
codes/code_exercice_08_superviseur.sh
bash codes/code_exercice_10_superviseur_projet.sh \
  --max-restarts 2 --interval 1 --delay 1 --duration 300 \
  --log resultats/ma_nouvelle_session.log
```

Un fichier de log existant est refusé : utiliser un nouveau nom par session.
`--mode echec` et `--mode invalide` reproduisent les erreurs demandées par la
fiche ; le mode normal reste `sleep`. Le budget compte les redémarrages après
le lancement initial. Les codes 130 (INT), 143 (TERM), 75 (limite) et 2
(paramètres/journal) sont documentés et vérifiés selon le scénario.

Les scripts supervisent un enfant direct connu, pas un service se démonisant.
Un enfant en attente non interruptible ou ignorant TERM peut retarder `wait`.
SIGKILL reçu par le superviseur ne peut pas déclencher son trap. Le rapport
d'architecture précise ces limites et celles de la journalisation.

## Recompiler les documents

Les PDF fournis sont compilés à partir de sources LaTeX commentées.

```sh
python3 outils/generer_rapport.py
cd document
tectonic rapport_processus.tex
tectonic architecture_superviseur.tex
```

Le générateur exige la sortie de tests réellement obtenue. La date de rendu
est le 11 décembre 2026 ; l'horloge de la VM affichée dans les captures indique
le 9 décembre et reste reproduite telle quelle.
