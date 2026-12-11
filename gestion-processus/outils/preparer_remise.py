"""Assemble la remise à partir des seules preuves finales sélectionnées.

Usage : python outils/preparer_remise.py --depot CHEMIN --archive CHEMIN.zip
L'énoncé fourni reste dans l'archive personnelle ; il n'est pas republié.
"""
from pathlib import Path
import argparse
import ast
import shutil
import zipfile

root=Path(__file__).resolve().parents[1]
args=argparse.ArgumentParser()
args.add_argument('--depot',type=Path,required=True)
args.add_argument('--archive',type=Path,required=True)
options=args.parse_args()
assert 'TOUS LES TESTS SONT PASSES' in (root/'resultats/tests.txt').read_text(encoding='utf-8')
captures=sorted((root/'captures').glob('parrot_*.png'));assert len(captures)==16

# Rendre les commandes copiables sans exécuter le programme de capture.
tree=ast.parse((root/'outils/capturer.py').read_text(encoding='utf-8'))
node=next(n for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='cases' for t in n.targets))
cases=ast.literal_eval(node.value)
lines=['COMMANDES REELLEMENT UTILISEES - Adama Abanda Brahim Arthur - 24p1084',
       'Lire chaque exercice séparément dans un Bash interactif du dossier du TP.',
       'Ne pas exécuter ce mémento globalement comme un script.','']
for key,commands in cases.items():
    lines += ['EXERCICE / CAPTURE '+key]+commands+['']
lines += ['EXERCICE 02 : contrôle réel du terminal','sleep 120 ; puis Ctrl+C',
          'sleep 300 & a=$!; jobs -l','sleep 400 ; puis Ctrl+Z',
          'jobs -l','bg %+','jobs -l','fg %+ ; puis Ctrl+C',
          'kill -TERM "$a"; wait "$a"; jobs -l','',
          'EXERCICE 08 : premier terminal','bash codes/superviseur.sh',
          'Dans le second terminal : ps -o pid,ppid,stat,args -p PID_SUPERVISEUR',
          'Après vérification : kill -TERM PID_SUPERVISEUR',
          'Puis vérifier les PID du superviseur et de son enfant avec ps.']
(root/'codes/commandes_exercices.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')

files=[root/n for n in ['README.md','.gitattributes','.gitignore','PLAN.txt','test.py']]
files+=list((root/'codes').glob('*'))+list((root/'outils').glob('*.py'))+captures
files+=[root/'document'/n for n in ['rapport_processus.tex','rapport_processus.pdf','architecture_superviseur.tex','architecture_superviseur.pdf']]
files+=[root/'resultats'/n for n in ['tests.txt','environnement.txt','second_terminal.txt','trace.log']]
files+=sorted((root/'resultats').glob('terminal_*.log'))
# Les anciennes campagnes restent sur la machine, mais ne brouillent pas la
# remise : conserver les six journaux de la campagne verte la plus récente.
logs=list((root/'resultats/tests').glob('*.log'))
tag=max(logs,key=lambda p:p.stat().st_mtime_ns).name.split('_',1)[0]
selected=[p for p in logs if p.name.startswith(tag+'_')]
assert len(selected)==6
files+=selected
demos=list((root/'resultats/demonstrations').iterdir())
latest=max(demos,key=lambda p:p.stat().st_mtime_ns)
files+=list(latest.glob('*.log'))

destination=options.depot/'gestion-processus'
for source in files:
    target=destination/source.relative_to(root)
    if source.resolve()!=target.resolve():
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
options.archive.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(options.archive,'w',zipfile.ZIP_DEFLATED) as z:
    for source in files:
        z.write(source,Path('TP_Gestion_Processus_24p1084')/source.relative_to(root))
    z.write(root/'document/enonce.pdf','TP_Gestion_Processus_24p1084/document/enonce.pdf')
assert zipfile.ZipFile(options.archive).testzip() is None
print(f'Remise : {len(files)} fichiers publics ; 16 captures ; campagne {tag}')
print(options.archive)
