#!/usr/bin/env python3
"""Vérification Linux des enfants du TP, puis signal attaché à un pidfd.

Adama Abanda Brahim Arthur - 24p1084.
Les nombres PID, PPID et starttime sont lus dans /proc/PID/stat. La coupure
après la dernière parenthèse supporte les espaces/parenthèses du champ comm.
Le pidfd est ouvert AVANT la vérification et reste ouvert jusqu'au signal :
le noyau ne redirige donc jamais ce signal vers un futur réutilisateur du PID.
"""
import os
from pathlib import Path
import signal
import sys

def inspect(pid):
    proc=Path(f'/proc/{pid}')
    if proc.stat().st_uid!=os.getuid():raise PermissionError('UID différent')
    raw=(proc/'stat').read_text()
    fields=raw[raw.rfind(')')+2:].split()
    return fields[0],int(fields[1]),int(fields[19])

def main():
    try:
        action=sys.argv[1];pid=int(sys.argv[2]);parent=int(sys.argv[3])
        if pid<=1 or parent<=1:raise ValueError('PID interdit')
        # Aucun repli vers kill(PID) : si pidfd n'est pas disponible, refus.
        fd=os.pidfd_open(pid)
        try:
            state,ppid,start=inspect(pid)
            if ppid!=parent:raise PermissionError('PPID différent')
            if action=='snapshot':print(start);return 0
            expected=int(sys.argv[4])
            if start!=expected:raise PermissionError('Date de création différente')
            if action=='state':print(state);return 0
            if action!='signal':raise ValueError('Action inconnue')
            requested=sys.argv[5]
            if requested not in ['TERM','CONT','INT']:raise ValueError('Signal non autorisé')
            signal.pidfd_send_signal(fd,getattr(signal,'SIG'+requested))
            return 0
        finally:os.close(fd)
    except (FileNotFoundError,ProcessLookupError):return 3
    except PermissionError as e:print('IDENTITE_REFUSEE :',e,file=sys.stderr);return 4
    except (IndexError,ValueError,AttributeError,OSError) as e:
        print('ERREUR_GARDE :',e,file=sys.stderr);return 2

if __name__=='__main__':sys.exit(main())
