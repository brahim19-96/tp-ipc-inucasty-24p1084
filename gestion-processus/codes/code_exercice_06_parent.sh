#!/usr/bin/env bash
# Exercice 6 - relation parent-enfant et récupération du statut avec wait.
# Adama Abanda Brahim Arthur - 24p1084.
# TP_SLEEP_SECONDS accélère uniquement les essais ; la valeur normale est 60.
set -u
sleep "${TP_SLEEP_SECONDS:-60}" &
enfant=$!
echo "Parent PID=$$ ; enfant PID=$enfant"
# Le parent reste vivant et récolte le statut de son propre enfant.
wait "$enfant"
code=$?
echo "wait : enfant=$enfant code=$code"
exit "$code"
