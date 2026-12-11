"""Essais reproductibles. Aucun résultat n'est prérempli : tout vient de Linux."""
import csv
import os
from pathlib import Path
import signal
import stat
import subprocess as sp
import time

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
OUT = ROOT / 'resultats'
OUT.mkdir(exist_ok=True)
log = (OUT / 'essais.txt').open('w', buffering=1)

def run(args, data=None, timeout=30, expected=0):
    args = [str(x) for x in args]
    print('$', ' '.join(args), file=log)
    p = sp.run(args, input=data, text=True, capture_output=True, timeout=timeout)
    print(p.stdout, p.stderr, 'code=', p.returncode, file=log)
    if p.returncode != expected:
        raise RuntimeError(f'{args}: code {p.returncode}, attendu {expected}')
    return p.stdout

run(['make', '-j2'])
run(['bin/ex01'])
run(['bin/ex01', 'trois'])
run(['bin/ex01', 'arbre'])
run(['bin/ex01', 'zombie'])
assert 'BONJOUR IPC' in run(['bin/ex02'], 'Bonjour IPC\n')
assert run(['bin/ex02'], '') == ''
# timeout tue tout le groupe du programme bloquant, enfants compris.
run(['timeout', '2', 'bin/ex02', 'sans-fermeture'], 'test\n', expected=124)
p = sp.Popen(['bin/ex03', 'int', '2'], stdout=sp.PIPE, text=True)
assert 'Ctrl' in p.stdout.readline()
p.send_signal(signal.SIGINT)
assert 'intercepte' in p.stdout.readline()
assert p.poll() is None  # Le premier Ctrl+C n'a pas terminé le programme.
p.send_signal(signal.SIGINT)
text, _ = p.communicate(timeout=5)
assert p.returncode == 0 and 'intercepte' in text
print('SIGINT :', text, file=log)
assert '5' in run(['bin/ex03'], timeout=15)
for kind in ['processus', 'threads']:
    for _ in range(10):
        run(['bin/ex04_06_08', kind, 'course'])
    for block in [1, 1000]:
        for _ in range(3):
            assert 'compteur=400000' in run(['bin/ex04_06_08', kind, 'protege', block])

fifo = OUT / 'essai.fifo'
run(['bin/ex05', 'creer', fifo])
run(['bin/ex05', 'nonblock', fifo])
run(['timeout', '1', 'bin/ex05', 'emetteur', fifo], 'test\n', expected=124)
r = sp.Popen(['bin/ex05', 'recepteur', str(fifo)], stdout=sp.PIPE, text=True)
run(['bin/ex05', 'emetteur', fifo], 'Bonjour\nDeuxieme ligne\n')
text, _ = r.communicate(timeout=5)
assert text == 'Bonjour\nDeuxieme ligne\n' and r.returncode == 0
print('FIFO reception :', text, file=log)
fifo.unlink()
# Deux canaux indépendants, une commande quit ferme les deux pairs.
a, b = OUT / 'a.fifo', OUT / 'b.fifo'
os.mkfifo(a); os.mkfifo(b)
p1 = sp.Popen(['bin/ex05', 'duplex', str(a), str(b)], stdin=sp.PIPE, stdout=sp.PIPE, text=True)
p2 = sp.Popen(['bin/ex05', 'duplex', str(b), str(a)], stdin=sp.PIPE, stdout=sp.PIPE, text=True)
p1.stdin.write('aller\n'); p1.stdin.flush()
assert p2.stdout.readline() == 'aller\n'
p2.stdin.write('retour\n'); p2.stdin.flush()
assert p1.stdout.readline() == 'retour\n'
p1.stdin.write('quit\n'); p1.stdin.flush()
assert p2.stdout.readline() == 'quit\n'
p1.wait(timeout=5); p2.wait(timeout=5)
assert p1.returncode == p2.returncode == 0
a.unlink(); b.unlink()
print('FIFO duplex : aller/retour/quit OK', file=log)
for mode in ['actif', 'sem']:
    name = f'/ipc_24p1084_test_{os.getpid()}_{mode}'
    p = sp.Popen(['bin/ex07', 'serveur', mode, name], stdin=sp.PIPE, stdout=sp.PIPE, text=True)
    assert p.stdout.readline().strip() == 'PRET'
    time.sleep(1)  # Délai de mesure CPU, pas une synchronisation d'accès.
    run(['top', '-b', '-n', '2', '-d', '0.2', '-p', p.pid])
    run(['bin/ex07', 'client', mode, name, 'Message IPC'])
    text, _ = p.communicate('\n', timeout=5)
    assert p.returncode == 0 and 'Message IPC' in text
    print('SHM', mode, text, file=log)
for mode in ['threads', 'processus']:
    assert 'integrite=OK' in run(['bin/ex09', mode])
for mode in ['famine', 'lecteurs', 'equitable']:
    run(['bin/ex10', mode])
run(['timeout', '2', 'bin/ex11', '0'], expected=124)
run(['bin/ex11', '1']); run(['bin/ex11', '2'])
run(['bin/ex12']); run(['bin/ex12', 'native'])
run(['bin/ex13', 'ordinaire']); run(['bin/ex13', 'robuste'])
run(['bin/ex14', '100000000'], timeout=300)

header = ['transport', 'clients', 'taille_octets', 'test', 'messages_recus', 'secondes', 'messages_par_seconde', 'mediane_us', 'p99_us', 'erreurs']
with (OUT / 'mesures.csv').open('w', newline='') as f:
    w = csv.writer(f); w.writerow(header)
    for mode in ['fifo', 'unix', 'mq', 'shm']:
        for clients in [1, 4, 16]:
            for size in [64, 4096]:
                path = OUT / f'log_{mode}_{clients}_{size}'
                line = run(['bin/ex15', mode, clients, size, 500, path, 'normal'], timeout=120)
                row = next(csv.reader([line.strip()]))
                assert int(row[4]) == clients * 500 and row[-1] == '0'
                w.writerow(row); f.flush()
        for test in ['crash', 'term']:
            line = run(['bin/ex15', mode, 4, 4096, 500, OUT / f'log_{mode}_{test}', test], timeout=120)
            w.writerow(next(csv.reader([line.strip()]))); f.flush()

print('Ressources après essais :', file=log)
assert not run(['sh', '-c', 'ls /dev/shm | grep ipc_24p1084 || true']).strip()
assert not run(['sh', '-c', 'ls /dev/mqueue | grep ipc_24p1084 || true']).strip()
assert not any(stat.S_ISFIFO(path.stat().st_mode) for path in OUT.rglob('*'))
run(['bin/ex14', '0'], expected=2)
run(['bin/ex15', 'fifo', '0', '64', '500', 'invalide', 'normal'], expected=2)
print('TOUS LES ESSAIS SONT PASSES', file=log)
print('TOUS LES ESSAIS SONT PASSES')
log.close()
