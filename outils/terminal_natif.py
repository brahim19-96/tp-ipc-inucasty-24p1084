"""Pilote un vrai Bash interactif : son invite Parrot reste inchangée.

pexpect ne fabrique ni invite ni résultat : il transmet les commandes au shell
et recopie sa sortie brute dans Konsole, dont la fenêtre est capturée.
"""
from pathlib import Path
import os
import shlex
import sys
import time
import pexpect

root=Path(__file__).resolve().parents[1]
os.chdir(root)
index=sys.argv[1]
commands={
 '00':['make -B -j2 > resultats/compilation_capture.txt 2>&1; echo "Compilation : $?"; tail -n 8 resultats/compilation_capture.txt'],
 '01':['bin/ex01','bin/ex01 zombie'],
 '02':["printf 'Bonjour IPC\\n' | bin/ex02","printf 'test\\n' | timeout 2 bin/ex02 sans-fermeture; echo \"Code timeout : $?\""],
 '03':['python3 outils/essais_visuels.py signaux','bin/ex03'],
 '04':['for i in $(seq 1 10); do bin/ex04 processus course; done'],
 '05':['python3 outils/essais_visuels.py fifo'],
 '06':['bin/ex06 processus protege 1','bin/ex06 processus protege 1000'],
 '07':['python3 outils/essais_visuels.py shm'],
 '08':['bin/ex08 threads course','bin/ex08 threads protege 1','bin/ex08 threads protege 1000'],
 '09':['bin/ex09 threads','bin/ex09 processus'],
 '10':['bin/ex10 famine','bin/ex10 lecteurs','bin/ex10 equitable'],
 '11':['timeout 2 bin/ex11 0; echo "Code timeout : $?"','bin/ex11 1','bin/ex11 2'],
 '12':['bin/ex12','bin/ex12 native'],
 '13':['bin/ex13 ordinaire','bin/ex13 robuste'],
 '14':['bin/ex14 100000000'],
 '15':['python3 outils/essais_visuels.py journal'],
 '16':["sed -n '1,28p' codes/code_questions_01_02_03_04_fiche_IPC_exercice_13.c"],
}
size=os.get_terminal_size()
shell=pexpect.spawn('/bin/bash',['-i'],encoding='utf-8',dimensions=(size.lines,size.columns),timeout=180)
shell.logfile_read=sys.stdout
# L'invite provient de ~/.bashrc : aucun PS1 de remplacement n'est envoyé.
prompt=r'╼ [^\r\n]*\$'
shell.expect(prompt)
shell.sendline('clear');shell.expect(prompt)
shell.sendline("printf 'Adama Abanda Brahim Arthur | 24p1084\\n'; grep PRETTY_NAME /etc/os-release")
shell.expect(prompt)
for command in commands[index]:
    shell.sendline(command)
    shell.expect(prompt)
sys.stdout.flush()
(root/f'captures/.pret_{index}').touch()
# Lire encore l'éventuelle séquence de couleur qui termine l'invite, puis
# conserver le shell vivant pour photographier la fenêtre réelle.
try:shell.read_nonblocking(256,timeout=.2)
except pexpect.TIMEOUT:pass
while shell.isalive():time.sleep(1)
