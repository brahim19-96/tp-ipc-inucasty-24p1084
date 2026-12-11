#!/usr/bin/env bash
# Exercice 10 - mini-projet de supervision à redémarrages bornés.
# Adama Abanda Brahim Arthur - matricule 24p1084.
# Les seules commandes filles sont connues ; aucun motif pkill n'est utilisé.
set -u
set -o pipefail
base=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
max=2; interval=1; delai=1; duree=300; mode=normal
log="$base/../resultats/superviseur.log"
usage() { echo 'usage: superviseur [--max-restarts N] [--interval S] [--delay S] [--duration S] [--mode normal|echec|invalide] [--log CHEMIN]' >&2; exit 2; }
while (($#)); do
    (($#>=2)) || usage
    case $1 in
        --max-restarts) max=$2;; --interval) interval=$2;; --delay) delai=$2;;
        --duration) duree=$2;; --mode) mode=$2;; --log) log=$2;; *) usage;;
    esac
    shift 2
done
[[ $max =~ ^[0-9]+$ ]] || usage
for n in "$interval" "$delai" "$duree"; do [[ $n =~ ^[0-9]+([.][0-9]+)?$ ]] || usage; done
[[ $mode == normal || $mode == echec || $mode == invalide ]] || usage
python3 -c 'import sys; assert all(0<float(x)<=5 for x in sys.argv[1:])' "$interval" "$delai" 2>/dev/null || usage
mkdir -p -- "$(dirname -- "$log")" || exit 1
# Chaque exécution possède son journal ; ne pas mélanger deux campagnes.
(set -o noclobber; : > "$log") 2>/dev/null || { echo 'Journal existant : choisir un nouveau --log' >&2; exit 2; }
enfant=''; debut=''; restarts=0; arret=''
journal() {
    local action=$1 etat=$2 code=${3:--}
    printf '%s superviseur=%s pid=%s state=%s action=%s restart=%s code=%s\n' \
        "$(date --iso-8601=seconds)" "$$" "${enfant:--}" "$etat" "$action" "$restarts" "$code" | tee -a "$log"
}
nettoyer() {
    local signal=$1 code=$2
    trap '' INT TERM
    journal ARRET_SIGNAL "$signal" "$code"
    if [[ -n $enfant && -n $debut ]]; then
        python3 "$base/verifier_processus.py" signal "$enfant" "$$" "$debut" CONT 2>/dev/null || :
        python3 "$base/verifier_processus.py" signal "$enfant" "$$" "$debut" TERM 2>/dev/null || :
    fi
    [[ -z $enfant ]] || wait "$enfant" 2>/dev/null || :
    journal NETTOYAGE termine "$code"
    exit "$code"
}
trap 'arret=INT' INT
trap 'arret=TERM' TERM
verifier_arret() {
    [[ $arret != INT ]] || nettoyer INT 130
    [[ $arret != TERM ]] || nettoyer TERM 143
}
while :; do
    verifier_arret
    case $mode in
        normal) /bin/sleep "$duree" &;;
        echec) /bin/sh -c 'exit 7' &;;
        invalide) /commande_inexistante_tp_24p1084 &;;
    esac
    enfant=$!
    debut=$(python3 "$base/verifier_processus.py" snapshot "$enfant" "$$" 2>/dev/null) || debut=''
    # Un enfant très bref peut disparaître avant la lecture de /proc.
    # Écrire explicitement cet état indisponible, plutôt qu'un champ vide.
    etat=${debut:+identifie}
    journal LANCEMENT "${etat:-indisponible}"; verifier_arret
    # /proc distingue l'état réel ; kill -0 seul confond vivant et zombie.
    while [[ -n $debut ]]; do
        verifier_arret
        etat=$(python3 "$base/verifier_processus.py" state "$enfant" "$$" "$debut" 2>/dev/null)
        garde=$?
        [[ $garde != 4 ]] || { journal IDENTITE_REFUSEE inconnu 4; exit 4; }
        [[ $garde == 0 && $etat != Z ]] || break
        journal OBSERVATION "$etat"
        # Attente au premier plan : Bash traite trap après son retour. Sa durée
        # est bornée à 5 s ; aucun PID de minuterie n'est conservé ni signalé.
        sleep "$interval"
    done
    verifier_arret
    wait "$enfant" 2>/dev/null; code=$?
    journal TERMINAISON absent "$code"
    enfant=''; debut=''
    [[ $code != 0 ]] || { journal FIN_NORMALE termine 0; exit 0; }
    if ((restarts>=max)); then journal LIMITE termine 75; exit 75; fi
    restarts=$((restarts+1)); journal REDEMARRAGE attente "$code"
    sleep "$delai"
done
