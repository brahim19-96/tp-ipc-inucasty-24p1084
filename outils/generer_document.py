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
Compte rendu réalisé sous Parrot OS\\
Version de remise : décembre 2026
\end{titlepage}
\tableofcontents
\clearpage
% Méthodologie : distinguer les résultats observés des garanties du programme.
\section*{Introduction}\addcontentsline{toc}{section}{Introduction}
J’ai réalisé ce TP sous Parrot Security 7.4, dans le terminal Konsole,
avec mon compte \texttt{adamaabanda}. Mon objectif était de comprendre
comment les processus et les threads échangent des données, puis comment
éviter les courses et les blocages lors de ces échanges.

J’ai organisé mes programmes par exercice, avec des noms simples :
\texttt{exercice\_01.c} à \texttt{exercice\_15.c}. Les fonctions communes
sont dans \path{codes/commun/fonctions.h}. Pour les exercices 4, 6 et 8,
j’ai repris le même exemple de compteur afin de comparer les méthodes.

J’ai compilé avec \texttt{make -B -j2}, puis exécuté les essais avec
\texttt{python3 test.py}. Les options de compilation activent C11 et
les avertissements stricts. J’ai conservé les résultats dans
\path{resultats/essais.txt} et les mesures dans \path{resultats/mesures.csv}.
Les captures présentent mes commandes et leurs résultats dans Parrot.
Le code 124 de timeout est attendu dans les essais volontairement bloquants.

J’ai déposé les sources commentées à l’adresse suivante :
\par\url{'''+REPO+r'''}.
Les dates visibles dans le terminal suivent l’horloge de la VM ; elles
peuvent donc différer de la date de rédaction de ce compte rendu.
J’ai simplifié les noms des fichiers après les essais. Certaines captures
gardent donc les anciens noms ; les chemins indiqués dans ce rapport et
dans le dépôt correspondent à la version remise.
\preuve{00}{Compilation réelle des programmes dans Parrot OS.}
''']
    for i,(title,a,b) in enumerate(analyses,1):
        title=title.split('. ',1)[-1]
        entry=manifest[str(i)]
        parts += [f'\n% Exercice {i:02d} : analyse, correspondance et preuve authentique.\n',
                  r'\clearpage\section{'+tex(title)+'}\n',
                  r'\textbf{Réponse aux questions 1 à '+str(entry['questions'])+r'.} '+tex(a).replace(r'\_',r'\_\allowbreak{}')+'\n\n',
                  r'\textbf{Ce que j’en retiens.} '+tex(b).replace(r'\_',r'\_\allowbreak{}')+'\n\n',
                  r'\textbf{Code commenté :} \path{'+entry['source']+'}.\n',
                  r'\preuve{'+f'{i:02d}'+r'}{Exercice '+str(i)+r' : commandes et sorties observées dans le terminal réel.}'+'\n']
    parts += [r'''\clearpage
% Le tableau reprend les valeurs mesurées, sans les remplacer par des estimations.
\section{Synthèse des mesures du journal IPC}
J’ai regroupé ci-dessous les mesures de ma campagne d’essais.
Pour chaque configuration, chaque client envoie 500 messages. J’ai fait
varier le nombre de clients (1, 4 ou 16) et la charge utile (64 ou 4096 octets).
Je présente le débit, la latence médiane et le p99 pour chaque transport.

Ces résultats correspondent à ma VM et à sa charge au moment de l’essai.
Je ne les interprète donc pas comme un classement universel. La latence est
mesurée à la réception, avant l’écriture du message dans le journal ; elle
ne représente pas un acquittement après fsync.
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
\textbf{Mon observation des pannes.} Dans le test où le client 0 s’arrête
à mi-parcours, j’attends 1750 messages complets pour quatre clients de
500 messages. Les trames incomplètes sont écartées pour FIFO et socket.
Pour la mémoire partagée, j’ai utilisé le mutex robuste et publié l’indice
après l’écriture de la case. Je garde cependant une limite : le compteur
des messages envoyés n’est pas un acquittement durable. Une interruption
entre le transfert et sa mise à jour peut encore créer une ambiguïté.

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
J’ai commenté les parties où l’ordre des opérations compte : accès au
compteur, attente d’une donnée, réveil et réparation après abandon de verrou.
Ces commentaires m’aident à relier le programme aux explications du rapport.

\section*{Conclusion}\addcontentsline{toc}{section}{Conclusion}
Ce TP m’a montré qu’un échange correct ne dépend pas seulement de l’envoi
des données. Il faut aussi prévoir les fermetures, les attentes et la fin
des participants. Les essais sans protection m’ont aidé à comprendre les
erreurs ; les versions synchronisées m’ont permis de vérifier les corrections.
Pour le mini-projet, j’ai également appris à distinguer les performances
observées des garanties de fiabilité que mon programme peut réellement donner.
''']
    parts.append(r'\end{document}'+'\n')
    (DOC/'rapport.tex').write_text(''.join(parts),encoding='utf-8')

if __name__=='__main__':
    main()
