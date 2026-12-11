"""Captures du vrai Bash interactif dans Konsole, invite Parrot inchangée."""
from pathlib import Path
import json
import os
import signal
import subprocess as sp
import sys
import time

root=Path(__file__).resolve().parents[1];os.chdir(root)
index=sys.argv[-1]
ready=root/f'captures/.pret_{index}'
if '--terminal' not in sys.argv:
    (root/'captures').mkdir(exist_ok=True);(root/'resultats').mkdir(exist_ok=True)
    pidfile=root/'captures/.terminal.pid'
    if pidfile.exists():
        try:
            pid=int(pidfile.read_text());cmd=Path(f'/proc/{pid}/cmdline').read_bytes()
            if b'konsole' in cmd and b'capturer.py' in cmd:os.kill(pid,signal.SIGTERM)
        except (FileNotFoundError,ProcessLookupError):pass
    ready.unlink(missing_ok=True)
    if index=='08':(root/'captures/.superviseur08').unlink(missing_ok=True)
    env=os.environ.copy();env.update(DISPLAY=':0',WAYLAND_DISPLAY='wayland-0',XDG_RUNTIME_DIR='/run/user/1000',DBUS_SESSION_BUS_ADDRESS='unix:path=/run/user/1000/bus')
    log=(root/'resultats/session_capture.log').open('a')
    p=sp.Popen(['konsole','--separate','--nofork','--qwindowgeometry','1240x710+20+45','--show-menubar','--hide-tabbar','--builtin-profile','-p','Font=Monospace,11','--workdir',str(root),'-e','python3',str(Path(__file__).resolve()),'--terminal',index],env=env,stdout=log,stderr=log)
    pidfile.write_text(str(p.pid))
    for _ in range(900):
        if ready.exists():print('CAPTURE_PRETE='+index,flush=True);break
        if p.poll() is not None:raise RuntimeError('Voir resultats/session_capture.log')
        time.sleep(.2)
    else:raise TimeoutError('Capture non terminée')
    raise SystemExit(0)

import pexpect
# Konsole peut appliquer sa géométrie après le démarrage du programme.
# Attendre sa stabilisation et propager SIGWINCH au vrai pseudo-terminal Bash.
time.sleep(.8)
size=os.get_terminal_size()
shell=pexpect.spawn('/bin/bash',['-i'],encoding='utf-8',dimensions=(size.lines,size.columns),timeout=180)
def resize(*args):
    size=os.get_terminal_size();shell.setwinsize(size.lines,size.columns)
signal.signal(signal.SIGWINCH,resize)
raw=(root/f'resultats/terminal_{index}.log').open('w',encoding='utf-8')
class Output:
    def write(self,s):sys.stdout.write(s);raw.write(s)
    def flush(self):sys.stdout.flush();raw.flush()
shell.logfile_read=Output()
prompt=r'╼ [^\r\n]*\$'
shell.expect(prompt)
def command(text):resize();shell.sendline(text);shell.expect(prompt)
command('clear')
command("printf 'Adama Abanda Brahim Arthur | 24p1084\\n'; grep PRETTY_NAME /etc/os-release")
cases={
 '00':['whoami; uname -sr; ps --version','command -v pstree pgrep pkill nice renice top strace','pwd'],
 '01':['ps','ps -eo pid,ppid,user,stat,%cpu,%mem,comm | head -n 12',"sleep 300 & enfant=$!; ps -o pid,ppid,user,stat,etime,cmd -p $$,$enfant",'pstree -p $$','kill -TERM "$enfant"; wait "$enfant"; echo "Statut wait : $?"'],
 '01b':['ps -ef --forest | head -n 12','top -b -n 1 -u "$(whoami)" | head -n 10'],
 '03':['sleep 600 & cible=$!; ps -o pid,ppid,stat,cmd -p "$cible"','kill -TERM "$cible"; wait "$cible"; ps -p "$cible"; echo "ps après TERM : $?"','sleep 600 & cible=$!; kill -STOP "$cible"; ps -o pid,stat,cmd -p "$cible"','kill -CONT "$cible"; ps -o pid,stat,cmd -p "$cible"; kill -TERM "$cible"; wait "$cible"'],
 '04':["pgrep -a 'ssh|bash|sleep' | head -n 4",'ps -u "$(whoami)" -o pid,stat,comm | head -n 4','sleep 300 & cible=$!; ps -o pid,ppid,pgid,stat,etime,%cpu,%mem,cmd -p "$cible"','pgrep -a -g "$cible" -x sleep','pkill -TERM -g "$cible" -x sleep; wait "$cible"; ps -p "$cible"'],
 '04b':['sleep 300 & cible=$!; pgrep -a sleep | head -n 5','ps aux | grep sleep | head -n 5','kill -TERM "$cible"; wait "$cible"'],
 '05':['nice -n 10 sleep 300 & a=$!; ps -o pid,ni,pri,cmd -p "$a"','renice 15 -p "$a"; ps -o pid,ni,pri,cmd -p "$a"','nice -n 5 sleep 300 & b=$!; ps -o pid,ni,pri,cmd -p "$a","$b"','kill -TERM "$a" "$b"; wait "$a"; wait "$b"'],
 '05b':['python3 outils/demos.py calcul'],
 '06':['chmod +x codes/code_exercice_06_parent.sh','TP_SLEEP_SECONDS=2 codes/code_exercice_06_parent.sh & parent=$!; sleep 0.2; pstree -p "$parent"','ps -o pid,ppid,stat,cmd --ppid "$parent"; wait "$parent"'],
 '07':['ps -eo pid,ppid,stat,%cpu,%mem,comm --sort=-%cpu | head -n 8','ps -eo pid,ppid,stat,%cpu,%mem,comm --sort=-%mem | head -n 8'],
 '07b':['sleep 300 & cible=$!; grep -E "^(Name|State|PPid|Threads|VmRSS):" /proc/$cible/status','top -b -n 1 -p "$cible" | head -n 10','kill -TERM "$cible"; wait "$cible"'],
 '09':['sleep 300 & cible=$!; ps -o pid,ppid,stat,cmd -p "$cible"','grep -E "^(Name|State|PPid|Threads):" /proc/$cible/status; tr "\\0" " " < /proc/$cible/cmdline; echo','cat /proc/$cible/stat; kill -TERM "$cible"; wait "$cible"'],
 '09b':["strace -f -o resultats/trace.log sh -c 'sleep 1'", "grep -E 'clone|execve|wait4|exit_group' resultats/trace.log | head -n 8"],
 '10':['python3 outils/demos.py mini'],
}
if index=='02':
    shell.sendline('sleep 120');time.sleep(.3);shell.sendcontrol('c');shell.expect(prompt)
    command('sleep 300 & a=$!; jobs -l')
    shell.sendline('sleep 400');time.sleep(.3);shell.sendcontrol('z');shell.expect(prompt)
    command('jobs -l');command('bg %+');command('jobs -l')
    shell.sendline('fg %+');time.sleep(.3);shell.sendcontrol('c');shell.expect(prompt)
    command('kill -TERM "$a"; wait "$a"; jobs -l')
elif index=='08':
    shell.sendline('bash codes/code_exercice_08_superviseur.sh')
    shell.expect(r'superviseur=(\d+) enfant=(\d+) debut=')
    sup=int(shell.match.group(1));child=int(shell.match.group(2))
    (root/'captures/.superviseur08').write_text(json.dumps({'superviseur':sup,'enfant':child}))
    shell.expect(prompt)
    command(f'ps -o pid,ppid,stat,cmd -p {sup},{child}; echo "Verification après SIGTERM envoyé depuis la seconde session SSH"')
elif index in cases:
    for text in cases[index]:command(text)
    if index=='01b':
        shell.sendline('top');shell.expect('PID');shell.send('q');shell.expect(prompt)
        command('clear')
        command("printf 'Adama Abanda Brahim Arthur | 24p1084\\n'; grep PRETTY_NAME /etc/os-release")
        for text in cases[index]:command(text)
else:raise ValueError(index)
sys.stdout.flush();raw.flush()
# Laisser le compositeur afficher les sorties avant que VirtualBox les capture.
time.sleep(.8)
ready.touch()
while shell.isalive():
    try:shell.read_nonblocking(1024,timeout=1)
    except pexpect.TIMEOUT:pass
