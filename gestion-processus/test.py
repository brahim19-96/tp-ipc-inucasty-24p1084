"""Tests réels des scripts de supervision, exécutés exclusivement sous Linux."""
from pathlib import Path
import json
import os
import re
import signal
import subprocess as sp
import time

ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
OUT=ROOT/'resultats/tests';OUT.mkdir(parents=True,exist_ok=True)
PARENT='codes/code_exercice_06_parent.sh'
TRAP='codes/code_exercice_08_superviseur.sh'
MINI='codes/code_exercice_10_superviseur_projet.sh'
GUARD='codes/identite_processus.py'

def wait_event(path,action,timeout=15,count=1):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        rows=path.read_text().splitlines() if path.exists() else []
        matches=[x for x in rows if f'action={action} ' in x]
        if len(matches)>=count:return matches[-1]
        time.sleep(.03)
    raise AssertionError(f'Événement absent : {action}, journal={rows}')

def value(line,key):
    return next(x.split('=',1)[1] for x in line.split() if x.startswith(key+'='))

def gone(pid):
    assert not Path(f'/proc/{pid}').exists(),f'Processus enfant encore présent : {pid}'

def main():
    # Le premier test échoue explicitement si les scripts ne sont pas livrés.
    required=[PARENT,TRAP,MINI,GUARD]
    assert all(Path(x).is_file() for x in required),'Scripts de supervision manquants'
    print('LIVRAISON : scripts présents',flush=True)
    for path in [PARENT,TRAP,MINI]:sp.run(['bash','-n',path],check=True)
    env=os.environ.copy();env['TP_SLEEP_SECONDS']='0.1'
    p=sp.run(['bash',PARENT],env=env,text=True,capture_output=True,timeout=10)
    assert p.returncode==0 and 'enfant PID=' in p.stdout
    print('PARENT : wait et sortie normale OK',flush=True)

    child=sp.Popen(['sleep','30'])
    try:
        token=sp.check_output(['python3',GUARD,'snapshot',str(child.pid),str(os.getpid())],text=True).strip()
        refused=sp.run(['python3',GUARD,'signal',str(child.pid),str(os.getpid()),str(int(token)+1),'TERM'],capture_output=True)
        assert refused.returncode==4 and child.poll() is None
        refused=sp.run(['python3',GUARD,'signal',str(child.pid),str(os.getpid()+1),token,'TERM'],capture_output=True)
        assert refused.returncode==4 and child.poll() is None
        sp.run(['python3',GUARD,'signal',str(child.pid),str(os.getpid()),token,'TERM'],check=True)
        assert child.wait(timeout=5)==-signal.SIGTERM
        print('IDENTITÉ : mauvais début/PPID refusés ; signal pidfd correct OK',flush=True)
    finally:
        if child.poll() is None:child.terminate();child.wait(timeout=5)

    for sig in [signal.SIGTERM,signal.SIGINT]:
        p=sp.Popen(['bash',TRAP],text=True,stdout=sp.PIPE,stderr=sp.STDOUT,start_new_session=True)
        line=p.stdout.readline();pid=int(value(line,'enfant'))
        p.send_signal(sig);out,_=p.communicate(timeout=15)
        assert p.returncode==128+sig and 'NETTOYAGE' in out,(p.returncode,out)
        gone(pid);print(f'TRAP : {signal.Signals(sig).name}, aucun enfant orphelin OK',flush=True)
    env=os.environ.copy();env['TP_SLEEP_SECONDS']='0'
    p=sp.run(['bash',TRAP],env=env,text=True,capture_output=True,timeout=15)
    assert p.returncode==0 and 'FIN_NORMALE' in p.stdout
    print('TRAP : enfant déjà terminé OK',flush=True)

    # Un nouveau dossier de journaux à chaque lancement évite les faux positifs.
    tag=str(os.getpid())
    base=['bash',MINI,'--interval','0.1','--delay','0.05']
    for mode,expected in [('normal',0),('echec',75),('invalide',75)]:
        log=OUT/f'{tag}_{mode}.log'
        p=sp.run(base+['--mode',mode,'--duration','0.2','--max-restarts','2','--log',str(log)],text=True,capture_output=True,timeout=20)
        assert p.returncode==expected,(mode,p.returncode,p.stdout,p.stderr)
        rows=log.read_text()
        assert all(re.search(r'\bstate=\S+',line) for line in rows.splitlines()),'État manquant dans le journal'
        if mode!='normal':assert rows.count('action=LANCEMENT ')==3 and rows.count('action=REDEMARRAGE ')==2 and 'action=LIMITE ' in rows
        else:assert 'action=FIN_NORMALE ' in rows
        print(f'PROJET : {mode}, code {expected}, budget vérifié OK',flush=True)
    for sig in [signal.SIGTERM,signal.SIGINT]:
        log=OUT/f'{tag}_signal_{sig}.log'
        p=sp.Popen(base+['--duration','30','--max-restarts','2','--log',str(log)],text=True,stdout=sp.PIPE,stderr=sp.STDOUT,start_new_session=True)
        row=wait_event(log,'LANCEMENT');pid=int(value(row,'pid'))
        p.send_signal(sig);out,_=p.communicate(timeout=15)
        assert p.returncode==128+sig,(p.returncode,out)
        gone(pid);assert 'action=ARRET_SIGNAL ' in log.read_text()
        print(f'PROJET : arrêt superviseur {signal.Signals(sig).name}, nettoyage OK',flush=True)
    log=OUT/f'{tag}_arret_externe.log'
    p=sp.Popen(base+['--duration','30','--max-restarts','1','--log',str(log)],text=True,stdout=sp.PIPE,stderr=sp.STDOUT,start_new_session=True)
    row=wait_event(log,'LANCEMENT');pid=int(value(row,'pid'))
    token=sp.check_output(['python3',GUARD,'snapshot',str(pid),str(p.pid)],text=True).strip()
    sp.run(['python3',GUARD,'signal',str(pid),str(p.pid),token,'TERM'],check=True)
    new=wait_event(log,'LANCEMENT',count=2);newpid=int(value(new,'pid'))
    assert newpid!=pid
    p.terminate();out,_=p.communicate(timeout=15)
    assert p.returncode==143
    gone(pid);gone(newpid)
    print('PROJET : mort externe, redémarrage unique et nettoyage OK',flush=True)
    p=sp.run(base+['--max-restarts','-1'],capture_output=True,timeout=10)
    assert p.returncode==2
    p=sp.run(base+['--interval','0'],capture_output=True,timeout=10)
    assert p.returncode==2
    print('PARAMÈTRES : valeur négative refusée OK',flush=True)
    print('TOUS LES TESTS SONT PASSES',flush=True)

if __name__=='__main__':main()
