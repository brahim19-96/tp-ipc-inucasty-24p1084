#!/usr/bin/env bash
# Exercice 8 - trap INT/TERM, vérification d'identité et wait ciblé.
# Adama Abanda Brahim Arthur - 24p1084.
set -u
base=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
enfant=''; debut=''; arret=''
nettoyer() {
    local signal=$1 code=$2
    # Rendre le nettoyage non réentrant, sans interrompre le lancement.
    trap '' INT TERM
    echo "NETTOYAGE signal=$signal enfant=${enfant:-absent}"
    if [[ -n $enfant && -n $debut ]]; then
        # CONT permet au TERM d'être délivré même si l'enfant est arrêté.
        python3 "$base/identite_processus.py" signal "$enfant" "$$" "$debut" CONT 2>/dev/null || :
        python3 "$base/identite_processus.py" signal "$enfant" "$$" "$debut" TERM 2>/dev/null || :
    fi
    if [[ -n $enfant ]]; then wait "$enfant" 2>/dev/null || :; fi
    echo "NETTOYAGE_TERMINE code=$code"
    exit "$code"
}
# Les traps mémorisent d'abord la demande : un signal durant le lancement ne
# doit pas quitter avant que $! et son identité aient été enregistrés.
trap 'arret=INT' INT
trap 'arret=TERM' TERM
sleep "${TP_SLEEP_SECONDS:-300}" &
enfant=$!
debut=$(python3 "$base/identite_processus.py" snapshot "$enfant" "$$") || debut=''
printf 'superviseur=%s enfant=%s debut=%s\n' "$$" "$enfant" "${debut:-termine}"
[[ $arret == INT ]] && nettoyer INT 130
[[ $arret == TERM ]] && nettoyer TERM 143
wait "$enfant"
code=$?
[[ $arret == INT ]] && nettoyer INT 130
[[ $arret == TERM ]] && nettoyer TERM 143
echo "FIN_NORMALE enfant=$enfant code=$code"
exit "$code"
