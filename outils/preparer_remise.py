"""Prépare une archive de remise avec une liste explicite de fichiers publics."""
from pathlib import Path
import json
import shutil
import zipfile

root=Path(__file__).resolve().parents[1]
repo=root
manifest=json.loads((root/'document/correspondance.json').read_text(encoding='utf-8'))
readme=root/'README.md'
text=readme.read_text(encoding='utf-8')
if '## Correspondance des questions' not in text:
    text+='\n## Correspondance des questions\n\n| Exercice | Questions | Source | Commande de départ |\n|---|---|---|---|\n'
    commands={4:'bin/ex04 processus course',5:'bin/ex05 creer /tmp/fifo_tp',6:'bin/ex06 processus protege 1',7:'bin/ex07 serveur sem /ipc_tp',8:'bin/ex08 threads protege 1',9:'bin/ex09 threads',10:'bin/ex10 equitable',11:'bin/ex11 1',13:'bin/ex13 robuste',14:'bin/ex14 100000000',15:'bin/ex15 unix 4 4096 500 resultats/nouvel_essai normal'}
    for i in range(1,16):
        item=manifest[str(i)]
        text+=f"| {i} | 1 à {item['questions']} | [{Path(item['source']).name}]({item['source']}) | `{commands.get(i,f'bin/ex{i:02d}')}` |\n"
    text+='\nLa note de conception de deux pages est dans `document/note_conception.pdf`, avec sa source LaTeX commentée. Les graphiques de débit, médiane et p99 sont calculés depuis le CSV par `outils/graphiques.py` (dépendance Python : reportlab). Les PDF vectoriels fournis suffisent pour recompiler le rapport.\n'
    readme.write_text(text,encoding='utf-8')

files=[root/n for n in ['README.md','Makefile','test.py','.gitignore','.gitattributes']]
files+=list((root/'codes').rglob('*.c'))+list((root/'codes').rglob('*.h'))
files+=list((root/'captures').glob('exercice_*.png'))
files+=[p for p in (root/'document').rglob('*') if p.is_file() and p.suffix in ['.tex','.pdf','.json']]
files+=[p for p in (root/'outils').glob('*') if p.is_file() and p.suffix in ['.py','.sh'] and p.name not in ['demo_terminal.sh','session_capture.py','ouvrir_code_capture.py']]
files+=[root/'resultats'/n for n in ['essais.txt','mesures.csv','environnement.txt','verification_version_latex.txt']]
assert 'TOUS LES ESSAIS SONT PASSES' in (root/'resultats/essais.txt').read_text()
assert len(list((root/'captures').glob('exercice_*.png')))==17
assert len(list((root/'codes').glob('*.c')))==15
for src in files:
    dst=repo/src.relative_to(root)
    if src.resolve()!=dst.resolve():
        dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
archive=Path.home()/'Downloads/TP_IPC_Adama_24p1084.zip'
archive.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for src in files:z.write(src,Path('TP_IPC_24p1084')/src.relative_to(root))
print(f'{len(files)} fichiers de remise ; archive : {archive}')
