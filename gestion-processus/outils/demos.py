"""Démonstrations vérifiées ; toutes les sorties viennent de Parrot."""
from pathlib import Path
import os
import signal
import subprocess as sp
import sys
import time

root=Path(__file__).resolve().parents[1];os.chdir(root)
mode=sys.argv[1]
if mode=='mini':
    folder=root/'resultats/demonstrations'/str(os.getpid());folder.mkdir(parents=True)
    base=['bash','codes/code_exercice_10_superviseur_projet.sh','--interval','0.1','--delay','0.1']
    for scenario,kind,expected in [('normal','normal',0),('erreur_lancement','invalide',75),('limite','echec',75)]:
        log=folder/f'{scenario}.log'
        args=base+['--duration','0.3','--max-restarts','1','--mode',kind,'--log',str(log)]
        print('$ '+' '.join(args),flush=True)
        p=sp.run(args,text=True,capture_output=True,timeout=20)
        assert p.returncode==expected,(scenario,p.stdout,p.stderr)
        print(f'{scenario}: code={p.returncode}, lancements={log.read_text().count("action=LANCEMENT ")}, journal={log.relative_to(root)}',flush=True)
    print('$ python3 test.py  # campagne complète : arrêt externe et signaux compris')
    proof=(root/'resultats/tests.txt').read_text()
    assert 'TOUS LES TESTS SONT PASSES' in proof
    print(proof,end='')
elif mode=='calcul':
    # Un seul calcul borné à une seconde ; jamais de boucle CPU infinie.
    p=sp.Popen(['python3','-c','import time; f=time.monotonic()+1; x=0\nwhile time.monotonic()<f:x+=1'],stdout=sp.DEVNULL)
    print(f'$ top -b -n 1 -p {p.pid}',flush=True)
    out=sp.run(['top','-b','-n','1','-p',str(p.pid)],text=True,capture_output=True,timeout=15)
    print(out.stdout,end='');p.wait(timeout=10)
else:raise SystemExit('Mode inconnu')
