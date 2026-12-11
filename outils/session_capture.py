"""Ouvre un terminal visible et séparé, sans modifier le profil habituel."""
from pathlib import Path
import os
import subprocess as sp
import sys
import time

root=Path(__file__).resolve().parents[1]
index=sys.argv[1]
pidfile=root/'captures/.terminal.pid'
if pidfile.exists():
    # Le PID provient exclusivement de la session de démonstration précédente.
    pid=int(pidfile.read_text())
    try:
        cmd=Path(f'/proc/{pid}/cmdline').read_bytes()
        if b'konsole' in cmd and b'--separate' in cmd:
            os.kill(pid,15)
    except ProcessLookupError:
        pass
    except FileNotFoundError:
        pass
env=os.environ.copy()
env.update(DISPLAY=':0',WAYLAND_DISPLAY='wayland-0',XDG_RUNTIME_DIR='/run/user/1000',DBUS_SESSION_BUS_ADDRESS='unix:path=/run/user/1000/bus')
ready=root/f'captures/.pret_{index}'
if ready.exists(): ready.unlink()
log=(root/'resultats/captures/session.log').open('a')
p=sp.Popen(['konsole','--separate','--nofork','--fullscreen','--hide-menubar','--hide-tabbar','--builtin-profile','-p','Font=Monospace,12','--workdir',str(root),'-e','bash',str(root/'outils/demo_terminal.sh'),index],env=env,stdout=log,stderr=log,start_new_session=True)
pidfile.write_text(str(p.pid))
for _ in range(600):
    if ready.exists():
        print(f'CAPTURE_PRETE={index} PID={p.pid}',flush=True)
        break
    if p.poll() is not None:
        raise RuntimeError(f'Konsole termine : {p.returncode}, voir session.log')
    time.sleep(.2)
else:
    raise TimeoutError('La demonstration ne termine pas en 120 secondes')
