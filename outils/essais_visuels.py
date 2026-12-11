"""Lance les scénarios multi-processus et affiche leurs commandes réelles."""
from pathlib import Path
import os
import signal
import subprocess as sp
import sys
import time

def run(args, data=None):
    print('$ '+' '.join(str(x) for x in args), flush=True)
    p = sp.run(list(map(str,args)),input=data,text=True,capture_output=True,timeout=30)
    print(p.stdout,end=''); print(p.stderr,end='')
    if p.returncode:
        raise RuntimeError(f'Code retour {p.returncode}')

mode=sys.argv[1]
if mode=='signaux':
    print('$ bin/ex03 int 2 &   # deux SIGINT, maintien apres le premier',flush=True)
    p=sp.Popen(['bin/ex03','int','2'],stdout=sp.PIPE,text=True)
    print(p.stdout.readline(),end='')
    print(f'$ kill -INT {p.pid}',flush=True);p.send_signal(signal.SIGINT)
    print(p.stdout.readline(),end='');assert p.poll() is None
    print('Le programme continue apres le premier Ctrl+C.',flush=True)
    print(f'$ kill -INT {p.pid}',flush=True);p.send_signal(signal.SIGINT)
    out,_=p.communicate(timeout=5);print(out,end='');assert p.returncode==0
elif mode=='fifo':
    path=Path(f'/tmp/ipc_24p1084_capture_{os.getpid()}.fifo')
    run(['bin/ex05','creer',path]);run(['bin/ex05','nonblock',path])
    print(f'$ bin/ex05 recepteur {path} &',flush=True)
    r=sp.Popen(['bin/ex05','recepteur',str(path)],stdout=sp.PIPE,text=True)
    run(['bin/ex05','emetteur',path],'Bonjour depuis Adama\nDeuxieme message\n')
    out,_=r.communicate(timeout=5);print('Reception reelle :\n'+out,end='');assert r.returncode==0
    path.unlink();print('FIFO de cet essai supprime apres fermeture.')
elif mode=='shm':
    for strategy in ['actif','sem']:
        name=f'/ipc_24p1084_capture_{os.getpid()}_{strategy}'
        print(f'$ bin/ex07 serveur {strategy} {name} &',flush=True)
        p=sp.Popen(['bin/ex07','serveur',strategy,name],stdin=sp.PIPE,stdout=sp.PIPE,text=True)
        assert p.stdout.readline().strip()=='PRET'
        time.sleep(1) # Fenêtre de mesure, pas une synchronisation d'accès.
        run(['bin/ex07','client',strategy,name,'Message IPC de Adama'])
        out,_=p.communicate('\n',timeout=5);print(out,end='');assert p.returncode==0
elif mode=='journal':
    print('transport,clients,octets,test,recus,secondes,msg_s,mediane_us,p99_us,erreurs',flush=True)
    for strategy in ['fifo','unix','mq','shm']:
        folder=f'resultats/captures/log_{strategy}_{os.getpid()}'
        run(['bin/ex15',strategy,4,4096,500,folder,'crash'])
    print('Chaque transport : 1750 messages attendus, aucun perdu parmi les envois termines.')
