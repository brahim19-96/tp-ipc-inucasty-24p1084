"""Construit les sources LaTeX à partir des analyses et résultats vérifiés."""
from pathlib import Path
import json
import csv

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / 'document'
REPO = 'https://github.com/brahim19-96/tp-ipc-inucasty-24p1084'

def tex(s):
    # Échapper uniquement le texte courant ; les chemins utilisent \path.
    return ''.join({'&':r'\&','%':r'\%','_':r'\_','#':r'\#','$':r'\$','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','\\':r'\textbackslash{}'}.get(c,c) for c in s)

PRE = r'''% Rapport réellement compilé avec LaTeX : conserver ce fichier avec le PDF.
% Les commentaires précédés de % documentent les choix de présentation.
\documentclass[11pt,a4paper]{article}
\usepackage{fontspec}
\setmainfont{lmroman10-regular.otf}[BoldFont=lmroman10-bold.otf,
  ItalicFont=lmroman10-italic.otf,BoldItalicFont=lmroman10-bolditalic.otf]
\usepackage[french]{babel}
\usepackage[margin=22mm]{geometry}
\usepackage{graphicx,xcolor,booktabs,longtable,listings,fancyhdr}
\usepackage[hidelinks]{hyperref}
\setlength{\parindent}{0pt}
\setlength{\parskip}{6pt}
\emergencystretch=3em
\sloppy
\definecolor{accent}{RGB}{0,95,100}
\pagestyle{fancy}
\fancyhf{}
\lhead{\small INUCASTY -- GI3 -- IPC}
\rhead{\small Adama Abanda Brahim Arthur}
\cfoot{\thepage}
\setlength{\headheight}{14pt}
\lstset{language=C,basicstyle=\ttfamily\scriptsize,breaklines=true,
  commentstyle=\color{accent},numbers=left,numberstyle=\tiny,
  frame=single,showstringspaces=false,columns=fullflexible}
\newcommand{\preuve}[2]{%
  % Image brute de l'affichage VirtualBox : aucun terminal n'est redessiné.
  \begin{center}\includegraphics[width=\linewidth]{../captures/exercice_#1.png}
  \par\small\textit{#2}\end{center}}
\begin{document}
'''

def main():
    analyses = json.loads((DOC/'analyses.json').read_text(encoding='utf-8'))
    manifest = json.loads((DOC/'correspondance.json').read_text(encoding='utf-8'))
    parts=[PRE,r'''\begin{titlepage}
\centering
\vspace*{18mm}
{\Large INUCASTY\par} {\large Génie informatique -- GI3\par}
\vspace{22mm}
{\Huge\bfseries Travaux pratiques\par}
\vspace{5mm}{\LARGE Communication interprocessus\par}
\vspace{8mm}{\large Processus, synchronisation et mémoire partagée\par}
\vspace{25mm}
{\Large\bfseries Adama Abanda Brahim Arthur\par}
\vspace{4mm}{\large Matricule : 24p1084\par}
\vfill
Rapport, code C commenté et preuves d'exécution sous Parrot OS\\
Version de remise : décembre 2026
\end{titlepage}
\tableofcontents
\clearpage
% Méthodologie : distinguer les résultats observés des garanties du programme.
\section*{Méthode et reproduction}
\addcontentsline{toc}{section}{Méthode et reproduction}
Les quinze exercices de la fiche sont implémentés en C. Le dépôt contient un
fichier nommé par exercice et par questions, les sources communes, un Makefile
et les essais. Les exercices 4, 6 et 8 partagent le même moteur expérimental :
chaque fichier est identifié séparément pour faciliter la correction.

Les captures sont des images de l'affichage réel de la machine virtuelle
Parrot OS. Les commandes ont été exécutées dans un vrai Bash interactif ouvert
dans Konsole, avec l'invite habituelle \texttt{adamaabanda@parrot} inchangée.
Le nom complet est affiché par une commande ; la lecture de
\path{/etc/os-release} identifie \texttt{Parrot Security 7.4} dans chaque capture.
La fenêtre du terminal et le bureau Linux restent visibles. Le lanceur transmet
les commandes au shell et laisse celui-ci afficher son invite et ses résultats.
Les codes 124 des essais de blocage sont attendus.
La date visible dans les captures est celle de l'horloge de la VM ; elle ne
constitue pas une mesure du délai de remise.

\textbf{Compilation :} \texttt{make -B -j2}. Les options activent C11,
les avertissements stricts et \texttt{-Werror}. \textbf{Validation :}
\texttt{python3 test.py}. Les résultats détaillés figurent dans
\path{resultats/essais.txt} et \path{resultats/mesures.csv}.

\textbf{Dépôt de code :} \url{'''+REPO+r'''}.
Les chemins indiqués dans chaque exercice identifient les réponses codées.
Les commentaires techniques du rapport sont visibles ; les commentaires
de fabrication du document sont conservés dans la source \texttt{rapport.tex}.
\preuve{00}{Compilation réelle des programmes dans Parrot OS.}
''']
    for i,(title,a,b) in enumerate(analyses,1):
        title=title.split('. ',1)[-1]
        entry=manifest[str(i)]
        parts += [f'\n% Exercice {i:02d} : analyse, correspondance et preuve authentique.\n',
                  r'\clearpage\section{'+tex(title)+'}\n',
                  r'\textbf{Réponse aux questions 1 à '+str(entry['questions'])+r'.} '+tex(a).replace(r'\_',r'\_\allowbreak{}')+'\n\n',
                  r'\textbf{Commentaire technique.} '+tex(b).replace(r'\_',r'\_\allowbreak{}')+'\n\n',
                  r'\textbf{Code commenté :} \path{'+entry['source']+'}.\n',
                  r'\preuve{'+f'{i:02d}'+r'}{Exercice '+str(i)+r' : commandes et sorties observées dans le terminal réel.}'+'\n']
    parts += [r'''\clearpage
% Le tableau reprend les valeurs mesurées, sans les remplacer par des estimations.
\section{Synthèse des mesures du journal IPC}
Le fichier CSV conserve les exécutions de référence. Chaque configuration
normale envoie 500 messages par client, avec 1, 4 ou 16 clients et des charges
de 64 ou 4096 octets. Les performances dépendent de l'ordonnancement et de
la charge de la VM : elles décrivent cette exécution et ne sont pas des
constantes universelles. Les latences sont mesurées à la réception avant
la persistance du journal ; elles ne mesurent pas un acquittement après fsync.
\begin{longtable}{lrrrrr}
\toprule
Transport & Clients & Octets & msg/s & Médiane ($\mu$s) & p99 ($\mu$s)\\
\midrule\endhead
''']
    with (ROOT/'resultats/mesures.csv').open(encoding='utf-8',newline='') as f:
        for row in csv.DictReader(f):
            if row['test']=='normal':
                vals=[row[k] for k in ('transport','clients','taille_octets','messages_par_seconde','mediane_us','p99_us')]
                parts.append(' & '.join(tex(x) for x in vals)+r'\\'+'\n')
    parts += [r'''\bottomrule\end{longtable}
\textbf{Commentaire sur les pannes.} La disparition du client 0 à mi-parcours
laisse 1750 messages complets pour quatre clients de 500 messages. Les trames
partielles FIFO/socket sont écartées. En mémoire partagée, le mutex robuste
permet de récupérer un verrou abandonné et la publication de l'index suit
l'écriture de la donnée. Le compteur « envoyé » n'est pas un acquittement
durable : un arrêt entre transfert et mise à jour peut le rendre ambigu.

\clearpage
% Les trois graphiques vectoriels sont dérivés du même CSV que le tableau.
\subsection*{Comparaison graphique des transports}
\includegraphics[width=\linewidth]{graphiques/messages_par_seconde.pdf}
\includegraphics[width=\linewidth]{graphiques/mediane_us.pdf}
\includegraphics[width=\linewidth]{graphiques/p99_us.pdf}
\par\small Mesures d'une seule campagne dans la VM ; les ordonnées de chaque
graphique sont communes aux deux tailles de charge utile.\normalsize
\clearpage\section{Commentaires du code et traçabilité}
% Cette preuve complète les commentaires présents dans les quinze sources C.
\preuve{16}{Extrait réel du fichier C : commentaires de l'exercice 13.}
Les commentaires expliquent les invariants, les sections critiques, les
conditions de réveil et la récupération après abandon de verrou. Ils sont
conservés dans le dépôt et dans l'archive des sources.
''']
    parts.append(r'\end{document}'+'\n')
    (DOC/'rapport.tex').write_text(''.join(parts),encoding='utf-8')
    (ROOT/'README.md').write_text(f'''# TP IPC — INUCASTY GI3

Adama Abanda Brahim Arthur — matricule 24p1084.

## Compiler et vérifier sous Linux

```sh
make -B -j2
python3 test.py
```

Chaque fichier `codes/code_questions_..._fiche_IPC_exercice_NN.c` correspond aux questions de l'exercice NN. Le fichier `document/correspondance.json` donne la correspondance exacte. Les exercices 4, 6 et 8 reprennent le même moteur avec des modes distincts. Les commentaires expliquent les choix de synchronisation.

## Rapport LaTeX

Le rapport se trouve dans `document/rapport.pdf` et sa source commentée dans `document/rapport.tex`.

```sh
cd document
tectonic rapport.tex
```

Les captures PNG proviennent directement de l'affichage réel de la VM Parrot OS : bureau, fenêtre Konsole et invite Bash habituelle `adamaabanda@parrot` sont visibles. Chaque capture affiche le nom complet et la sortie de `/etc/os-release` identifiant Parrot Security 7.4. `outils/terminal_natif.py` transmet les commandes à un vrai Bash interactif, sans remplacer son invite ; `outils/session_capture_native.py` ouvre la fenêtre Konsole (dépendance Python : pexpect). `outils/essais_visuels.py` reproduit les scénarios multi-processus. L'horloge de la VM figure telle quelle dans les captures.

`resultats/essais.txt` conserve les essais de référence et `resultats/mesures.csv` leurs mesures. Les temps sont propres à la VM ; les essais de blocage utilisent volontairement `timeout` (retour 124 attendu). Aucun binaire n'est requis dans le dépôt.

Dépôt : {REPO}
''',encoding='utf-8')

if __name__=='__main__':
    main()
