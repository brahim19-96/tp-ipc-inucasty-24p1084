#!/usr/bin/env bash
# Captures authentiques : les commandes ci-dessous sont exécutées dans Konsole.
# L'identité complète apparaît dans le bandeau et dans chaque invite affichée.
# Le compte Linux n'est pas renommé : whoami permet de le vérifier.
set -u
cd "$(dirname "$0")/.." || exit 1
export LC_ALL=C.UTF-8
export PS1='Adama Abanda Brahim Arthur | 24p1084 $ '
name='Adama Abanda Brahim Arthur'
case_id=${1:?numero de capture requis}
mkdir -p resultats/captures
clear
printf '\033[1;36m%s | Matricule : 24p1084\033[0m\n' "$name"
printf 'INUCASTY - GI3 | Fiche IPC | Session reelle Parrot OS\n'
printf 'Compte Linux : %s | Date : %s\n' "$(whoami)" "$(date '+%d/%m/%Y %H:%M:%S')"
printf '%s\n' '---------------------------------------------------------------------'
run() {
  printf '\n\033[1;32m%s $\033[0m ' "$name"
  printf '%q ' "$@"; printf '\n'
  "$@"
  local code=$?
  printf '[code retour : %d]\n' "$code"
  return 0
}
case "$case_id" in
00) run bash -c 'make -B -j2 2>&1 | tail -n 18; test ${PIPESTATUS[0]} -eq 0' ;;
01) run bin/ex01; run bin/ex01 zombie ;;
02) run bash -c "printf 'Bonjour IPC\n' | bin/ex02"; run bash -c "printf 'test\n' | timeout 2 bin/ex02 sans-fermeture" ;;
03) run python3 outils/essais_visuels.py signaux; run bin/ex03 ;;
04) run bash -c 'for i in $(seq 1 10); do bin/ex04 processus course; done' ;;
05) run python3 outils/essais_visuels.py fifo ;;
06) run bin/ex06 processus protege 1; run bin/ex06 processus protege 1000 ;;
07) run python3 outils/essais_visuels.py shm ;;
08) run bin/ex08 threads course; run bin/ex08 threads protege 1; run bin/ex08 threads protege 1000 ;;
09) run bin/ex09 threads; run bin/ex09 processus ;;
10) run bin/ex10 famine; run bin/ex10 lecteurs; run bin/ex10 equitable ;;
11) run timeout 2 bin/ex11 0; run bin/ex11 1; run bin/ex11 2 ;;
12) run bin/ex12; run bin/ex12 native ;;
13) run bin/ex13 ordinaire; run bin/ex13 robuste ;;
14) run bin/ex14 100000000 ;;
15) run python3 outils/essais_visuels.py journal ;;
16) run bash -c "sed -n '1,28p' codes/code_questions_01_02_03_04_fiche_IPC_exercice_13.c" ;;
17) run bash -c 'git log -1 --format="%h %s"; git ls-files codes | head -17; git status --short' ;;
*) printf 'Capture inconnue\n'; exit 2 ;;
esac
printf '\nFin de la demonstration %s. Les sorties ci-dessus proviennent des programmes.\n' "$case_id"
touch "captures/.pret_${case_id}"
# Le terminal reste visible pour la capture VirtualBox ; Entrée termine la session.
read -r -p 'Appuyer sur Entree pour fermer ce terminal de demonstration. ' _
