"""Sources LaTeX commentées ; les preuves chiffrées viennent des essais Linux."""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'document'
REPO='https://github.com/brahim19-96/tp-ipc-inucasty-24p1084/tree/main/gestion-processus'

def escape(s):
    table={'&':r'\&','%':r'\%','_':r'\_\allowbreak{}','#':r'\#','$':r'\$','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','\\':r'\textbackslash{}'}
    return ''.join(table.get(c,c) for c in s)

PRE=r'''% Document LaTeX du TP Gestion des processus sous Linux.
% Les commentaires % expliquent la fabrication du compte rendu.
\documentclass[11pt,a4paper]{article}
\usepackage{fontspec}
\setmainfont{lmroman10-regular.otf}[BoldFont=lmroman10-bold.otf,
 ItalicFont=lmroman10-italic.otf,BoldItalicFont=lmroman10-bolditalic.otf]
\usepackage[french]{babel}
\usepackage[margin=22mm]{geometry}
\usepackage{graphicx,xcolor,booktabs,longtable,listings,fancyhdr}
\usepackage[hidelinks]{hyperref}
\setlength{\parindent}{0pt}\setlength{\parskip}{6pt}
\emergencystretch=3em\sloppy
\definecolor{accent}{RGB}{0,95,100}
\pagestyle{fancy}\fancyhf{}
\lhead{\small GI3 -- Gestion des processus Linux}
\rhead{\small Adama Abanda Brahim Arthur}
\cfoot{\thepage}\setlength{\headheight}{14pt}
\lstset{language=bash,basicstyle=\ttfamily\scriptsize,breaklines=true,
 frame=single,commentstyle=\color{accent},showstringspaces=false,columns=fullflexible}
\newcommand{\capture}[2]{%
 % Image de la VM : bureau, Konsole et invite Bash d'origine conservés.
 \begin{center}\includegraphics[width=\linewidth]{../captures/parrot_#1.png}
 \par\small\textit{#2}\end{center}}
\begin{document}
'''

# Les réponses suivent les dix blocs d'exercices de la fiche.
CHAPTERS=[('Découvrir les processus',
  'Identifier les processus, leur filiation et leur état avec ps, pstree et top.',
  'J’ai commencé par ps pour retrouver les processus de mon terminal. J’ai ensuite ajouté PID, PPID, '
  'utilisateur, état et consommation avec ps -eo, puis observé les liens avec ps --forest et pstree -p. '
  'J’ai lancé un sleep de test et comparé son PID à celui du Bash qui l’avait créé. J’ai aussi ouvert '
  'top et quitté son affichage avec q. Pour le compte rendu, j’ai conservé des extraits courts et une '
  'sortie en mode batch.',
  'Le PID désigne le processus, alors que le PPID désigne son parent. Dans mon essai, le PPID de sleep '
  'correspond bien au Bash de lancement. J’ai relevé les états courants : R pour un processus prêt ou '
  'en cours, S pour une attente interruptible, T pour un arrêt et Z pour un zombie. Le suffixe + '
  'concerne le groupe de premier plan, et s un chef de session. Ces PID ne sont valables que pendant '
  'l’exécution observée.'),
 ('Avant-plan, arrière-plan et jobs du shell',
  'Contrôler des travaux avec Ctrl+C, Ctrl+Z, jobs, bg et fg.',
  'J’ai lancé sleep 120 au premier plan puis utilisé Ctrl+C pour l’interrompre. Avec sleep 300 &, j’ai '
  'récupéré la main immédiatement et noté le numéro de job et le PID affichés. J’ai ensuite lancé sleep '
  '400, utilisé Ctrl+Z, vérifié l’arrêt avec jobs -l, puis repris le travail avec bg %+. Enfin, fg %+ '
  'l’a ramené au premier plan, où je l’ai interrompu avec Ctrl+C. J’ai également arrêté et attendu le '
  'sleep resté en arrière-plan.',
  'J’ai constaté qu’un numéro de job comme %1 ou %+ appartient à la table du shell courant ; ce n’est '
  'pas un PID. Un job peut d’ailleurs contenir plusieurs processus, par exemple dans un pipeline. '
  'Ctrl+C envoie SIGINT au groupe de premier plan, tandis que Ctrl+Z envoie SIGTSTP. Suspendre un '
  'travail le laisse présent en mémoire : il faudra le reprendre ou le terminer pour libérer ses '
  'ressources.'),
 ('Signaux et terminaison contrôlée',
  'Observer SIGTERM, SIGSTOP et SIGCONT et vérifier chaque changement.',
  'J’ai créé un sleep 600 et vérifié son PID avant de lui envoyer SIGTERM. Après wait, ps ne le '
  'retrouve plus et renvoie 1. J’ai répété l’essai avec un nouveau sleep : SIGSTOP le place en état T, '
  'puis SIGCONT lui permet de reprendre son attente. Je l’ai enfin terminé par SIGTERM et j’ai récupéré '
  'son statut. Le code 143 observé correspond à 128 + 15.',
  'Je retiens qu’il vaut mieux commencer par SIGTERM, car le programme peut traiter cette demande et '
  'effectuer son nettoyage. SIGKILL impose l’arrêt sans exécuter de gestionnaire dans le programme. '
  'SIGSTOP et SIGKILL ne peuvent être ni interceptés, ni ignorés. SIGCONT reprend un processus arrêté '
  'et peut aussi être traité par un gestionnaire. J’ai regroupé ces différences dans le tableau des '
  'signaux après les exercices.'),
 ('Recherche et filtrage',
  'Rechercher un processus et limiter précisément la portée d’un arrêt.',
  'J’ai utilisé pgrep -a pour rechercher les noms ssh, bash et sleep, puis ps -u pour afficher les '
  'processus de mon compte. Pour un sleep que je venais de lancer, j’ai relevé PID, PPID, groupe, état, '
  'durée et consommation avec ps -o. J’ai vérifié que le groupe de ce job ne contenait que mon sleep '
  'avant d’utiliser pkill -TERM -g PID -x sleep. ps confirme ensuite sa disparition.',
  'En comparant pgrep -a sleep à ps aux | grep sleep, j’ai remarqué que grep pouvait apparaître dans '
  'son propre résultat. Un motif trop général peut aussi sélectionner un autre travail encore utile. '
  'C’est pour cela que j’ai limité pkill au groupe du sleep de test. Dans les scripts de supervision, '
  'j’ai préféré conserver l’identité de l’enfant plutôt que rechercher une cible par son nom.'),
 ('Priorités et consommation CPU',
  'Comparer NI et PRI, puis observer une charge de calcul bornée.',
  'J’ai démarré un sleep avec nice -n 10 : ps affiche NI=10. Après renice 15 -p PID, j’ai vérifié '
  'NI=15. J’ai lancé un second sleep avec NI=5 pour comparer les valeurs. Ces commandes attendent '
  'surtout leur échéance ; leur faible consommation ne permet donc pas de mesurer un véritable partage '
  'CPU. J’ai complété l’observation par un calcul limité à une seconde, suivi avec top.',
  'J’ai compris qu’une valeur nice plus élevée diminue généralement le poids CPU d’une tâche ordinaire. '
  'Elle ne fixe pas un temps d’exécution garanti. Le nombre de cœurs, la charge, les entrées-sorties, '
  'la politique d’ordonnancement et les groupes de contrôle interviennent aussi. Je n’ai utilisé aucune '
  'valeur négative et je n’ai pas eu besoin de sudo pour les essais demandés.'),
 ('Relation parent-enfant et zombies',
  'Exécuter parent.sh, observer son enfant et comprendre wait.',
  'J’ai écrit parent.sh avec un sleep lancé en arrière-plan, l’affichage de $$ et de $!, puis un wait '
  'sur l’enfant. Après chmod +x, j’ai lancé le script et observé la hiérarchie avec pstree et ps '
  '--ppid. Pour garder une capture courte, j’ai utilisé TP_SLEEP_SECONDS=2 au lieu du délai normal de '
  '60 secondes. Le sleep a bien le script pour parent et wait récupère son code de sortie.',
  'wait permet au parent d’attendre et de récupérer le statut de son enfant. J’ai retenu qu’un zombie '
  'est déjà terminé, mais que son entrée reste présente tant que son statut n’a pas été récolté. Lui '
  'envoyer SIGKILL ne règle donc pas ce problème. Si le parent disparaît avant un enfant encore actif, '
  'celui-ci est normalement adopté par init ou par un sous-récolteur. Je n’ai pas provoqué '
  'volontairement de zombie dans ce TP.'),
 ('Surveillance et diagnostic des ressources',
  'Repérer les consommateurs et relier ps, top et /proc à un diagnostic.',
  'J’ai classé les processus par %CPU puis par %MEM et limité l’affichage pour repérer les premiers '
  'consommateurs. J’ai ensuite pris un sleep de laboratoire comme cible de top -p et de '
  '/proc/PID/status. J’y ai relevé Name, State, PPid, Threads et VmRSS. Cette cible me permettait de '
  'vérifier les commandes sans intervenir sur une application utilisée pour un autre travail.',
  'Le sleep est en état S, ce qui correspond à son attente normale. Je ne peux pas conclure qu’un '
  'processus est défaillant à partir d’un seul classement. J’ai aussi fait attention à la période de '
  'mesure : %CPU de ps est une moyenne sur la vie du processus, alors que top peut suivre des '
  'intervalles. Avant d’agir, je dois connaître le rôle du processus, vérifier son identité et observer '
  'son comportement dans le temps.'),
 ('Supervision avec trap',
  'Intercepter INT/TERM, terminer son enfant et empêcher les orphelins.',
  'J’ai écrit superviseur.sh pour lancer sleep, conserver son PID et attendre sa fin. J’ai installé les '
  'traps INT et TERM avant le lancement. Le script enregistre aussi la date de création de l’enfant : '
  'le nettoyage vérifie cette identité avant de lui envoyer un signal. Une demande reçue pendant le '
  'démarrage est mémorisée jusqu’à ce que l’enfant soit enregistré. Le nettoyage reprend si nécessaire '
  'l’enfant avec CONT, lui envoie TERM, puis appelle wait.',
  'Pour la démonstration, j’ai lancé le script dans Konsole et envoyé SIGTERM depuis la seconde session '
  'SSH. Le message de nettoyage apparaît, puis ps ne retrouve plus le superviseur ni son enfant. J’ai '
  'également testé SIGINT, une fin naturelle très rapide et le refus d’une identité incorrecte. Les '
  'codes attendus sont 130 après INT et 143 après TERM. Le script place les variables entre guillemets '
  'et empêche un second nettoyage de commencer pendant le premier.'),
 ('Étude de /proc et traçage système',
  'Comparer les informations du noyau et identifier création, exécution et attente.',
  'J’ai comparé ps et /proc/PID/status sur le même sleep. Le PPid et l’état correspondent, à des '
  'instants voisins. J’ai utilisé tr pour afficher les arguments de cmdline, séparés par des octets '
  'nuls, puis lu stat. J’ai enfin lancé strace -f sur sh -c "sleep 1" et conservé les lignes concernant '
  'la création, l’exécution, l’attente et la terminaison dans trace.log.',
  'La trace m’a aidé à distinguer les étapes : fork ou clone crée une tâche ; execve charge un '
  'programme ; wait4 ou waitid permet de récupérer une terminaison ; exit_group termine le processus. '
  'Les noms observés peuvent varier avec le shell et l’architecture. Dans stat, j’ai pris en compte les '
  'parenthèses du nom avant de lire le champ 22, starttime. Les permissions, la disparition rapide d’un '
  'processus et le coût du traçage limitent ces observations.'),
 ('Mini-projet : superviseur de processus',
  'Surveiller une commande connue, journaliser et borner les redémarrages.',
  'Pour le mini-projet, j’ai écrit surveillance.sh autour d’un enfant connu, sleep. Le script vérifie '
  'périodiquement son état et écrit la date, le PID, l’action et le nombre de relances dans un nouveau '
  'journal. Une fin de code 0 arrête normalement la supervision. Après une fin anormale, le script '
  'attend le délai prévu puis relance l’enfant, dans la limite de --max-restarts. Avec la valeur 2, '
  'cela représente au maximum trois lancements.',
  'J’ai testé une fin normale, un arrêt externe suivi d’une relance, une commande inexistante, les '
  'signaux INT et TERM sur le superviseur et l’épuisement du budget. Les tests vérifient aussi le '
  'nettoyage des enfants. J’ai borné les intervalles et délais à cinq secondes pour limiter l’attente '
  'avant traitement d’un trap. Le code 75 indique que le nombre de relances est atteint. Je détaille '
  'mes choix et les limites de ce script dans la note d’architecture jointe.')]

def main():
    proof=(ROOT/'resultats/tests.txt').read_text(encoding='utf-8')
    assert 'TOUS LES TESTS SONT PASSES' in proof
    parts=[PRE,r'''\pagenumbering{roman}
\begin{titlepage}\centering\vspace*{18mm}
{\Large Travaux pratiques -- GI3\par}
\vspace{22mm}{\Huge\bfseries Gestion des processus\par}
\vspace{6mm}{\LARGE sous Linux -- Parrot OS\par}
\vspace{25mm}{\Large\bfseries Adama Abanda Brahim Arthur\par}
\vspace{5mm}{\large Matricule : 24p1084\par}
\vfill Compte rendu de travaux pratiques\\
Compte Linux : \texttt{adamaabanda}\\
11 décembre 2026
\end{titlepage}\tableofcontents\clearpage\pagenumbering{arabic}
% L'environnement est établi par les commandes de la VM, pas par Windows.
\section*{Introduction}\addcontentsline{toc}{section}{Introduction}
J’ai réalisé les dix exercices de cette fiche sous Parrot Security 7.4,
avec le noyau Linux 7.1.13+parrot7-amd64 et mon compte
\texttt{adamaabanda}. J’ai utilisé le dossier \path{~/tp-processus}
pour conserver les scripts, les résultats et les journaux.

J’ai d’abord observé les processus et manipulé les jobs du shell.
J’ai ensuite essayé les signaux, les priorités et les liens parent-enfant,
avant d’écrire les scripts de supervision. Les captures montrent les
commandes exécutées dans Konsole et l’invite \texttt{adamaabanda@parrot}.
J’ai gardé mon nom et la distribution visibles pour identifier ma séance.

Pour les signaux, j’ai ciblé uniquement les processus créés pour le TP.
Je n’ai utilisé ni sudo ni valeur nice négative. J’ai limité l’essai CPU
à une seconde et vérifié les scripts avec \texttt{python3 test.py}.
J’ai choisi les noms \texttt{parent.sh}, \texttt{superviseur.sh} et
\texttt{surveillance.sh} pour retrouver facilement chaque programme.

Mes sources et mes résultats sont disponibles ici :
\par\url{'''+REPO+r'''}.
L’horloge de la VM était réglée au 9 décembre pendant la séance ; les
dates des captures sont conservées telles qu’elles ont été affichées.
J’ai raccourci les noms de mes scripts après ces essais. Les captures
conservent les noms de la première version ; le rapport et le dépôt
utilisent désormais parent.sh, superviseur.sh et surveillance.sh.
\capture{00}{Distribution, noyau, utilisateur et outils réellement présents dans Parrot.}
''']
    for i,(title,obj,a,b) in enumerate(CHAPTERS,1):
        parts += [f'\n% Exercice {i:02d} : objectif, démarche, résultats et interprétation.\n',
                  r'\clearpage\section{'+escape(title)+'}\n',r'\textbf{Objectif.} '+escape(obj)+'\n\n',
                  r'\textbf{Mon travail et mes observations.} '+escape(a)+'\n\n',r'\textbf{Ce que j’en retiens.} '+escape(b)+'\n',
                  r'\capture{'+f'{i:02d}'+r'}{Exercice '+str(i)+r' : exécution réelle dans Parrot OS.}'+'\n']
    parts += [r'''\clearpage\section{Comparaison des signaux}
% Les propriétés sont séparées des observations ponctuelles de la séance.
\begin{longtable}{p{22mm}p{48mm}p{29mm}p{48mm}}\toprule
Signal & Effet habituel & Interception & Usage\\\midrule\endhead
SIGTERM (15) & Demande de terminaison & Oui & Arrêt coopératif avec nettoyage.\\
SIGKILL (9) & Terminaison imposée par le noyau & Non & Dernier recours, après vérification de la cible.\\
SIGSTOP & Suspension imposée & Non & Arrêter l'exécution sans terminer.\\
SIGCONT & Reprise d'un processus arrêté & Oui & Reprendre une tâche suspendue.\\\bottomrule
\end{longtable}
Les signaux STOP et CONT conservent le processus et ses ressources.
SIGKILL ne donne pas au programme la possibilité d'exécuter son nettoyage.
Un état D peut retarder sa terminaison effective jusqu'au retour de l'attente
non interruptible. Les numéros de signaux ne sont pas tous portables entre
architectures : les noms symboliques sont préférés dans les commandes.

\section{Mini-rapport de diagnostic}
Le classement CPU et le classement mémoire sont des points de départ.
La capture ne prouve ni fuite mémoire ni activité anormale : il faut répéter
les mesures et connaître le travail attendu. Pour la cible maîtrisée
\texttt{sleep}, l'état S correspond à une attente normale et le faible nombre
de threads est cohérent avec une commande simple.
\begin{enumerate}
\item Observer avec \texttt{ps} et \texttt{top}, en notant l'heure et la durée.
\item Identifier PID, PPID, propriétaire, commande et date de création.
\item Vérifier l'impact réel : progression, CPU, RSS, entrées-sorties et charge.
\item Pour une cible autorisée, demander un arrêt coopératif par SIGTERM.
\item Contrôler ensuite l'absence du processus et récupérer son statut si
c'est un enfant ; vérifier les journaux et les ressources restantes.
\end{enumerate}
Dans un système partagé, une escalade vers SIGKILL exige une justification
et une nouvelle vérification de la cible. Elle n'a pas été nécessaire ici.

\clearpage\section{Questions de synthèse}
% Réponses aux huit questions finales de la fiche.
\begin{enumerate}
\item \textbf{Programme, processus, thread.} Un programme est du code conservé
sur un support. Un processus est une instance en exécution avec son espace
mémoire et ses ressources. Un thread est un flot d'exécution appartenant à
un processus ; les threads de celui-ci partagent notamment son espace mémoire.
\item \textbf{Un PID n'est pas une identité permanente.} Il peut être réutilisé
après disparition d'un processus. Une observation ancienne ne suffit donc
pas pour envoyer un signal ; PPID et starttime renforcent l'identification,
et un pidfd conserve une référence de noyau pendant l'opération.
\item \textbf{État D.} Une attente non interruptible peut apparaître pendant
certaines entrées-sorties ou attentes de noyau. Un SIGKILL peut rester en
attente jusqu'à ce que le noyau puisse terminer le processus ; le signal ne
répare pas un périphérique ou un système de fichiers bloqué.
\item \textbf{Processus et job.} Un job est une entité du shell, éventuellement
un groupe de processus. Le suspendre n'est pas le terminer. Les références
\texttt{\%1} ou \texttt{\%+} sont propres au shell courant ; \texttt{kill PID}
vise un identifiant du noyau selon ses règles de ciblage.
\item \textbf{Nice.} La valeur influence un poids de partage CPU pour les
tâches ordinaires ; elle ne fixe ni quota absolu ni temps d'exécution garanti.
Le matériel, la charge, les politiques et les groupes de contrôle comptent.
\item \textbf{Rôle du parent.} Il récupère le statut de terminaison via wait
ou un appel apparenté. Cela permet au noyau de libérer l'entrée conservée
pour l'enfant terminé et évite la persistance d'un zombie.
\item \textbf{Motif pkill trop large.} Il peut sélectionner plusieurs travaux,
dont des tâches utiles indépendantes du TP. Il faut prévisualiser la sélection
et restreindre nom exact, utilisateur ou groupe ; un PID vérifié est préférable.
\item \textbf{Supervision fiable.} Commande connue, identité vérifiée, variables
citées, traps installés tôt, wait ciblé, nettoyage non réentrant, budget et
délai bornés, journaux distincts et tests des erreurs et signaux.
\end{enumerate}

\clearpage\section{Validation des scripts}
% Ce bloc reproduit la sortie authentique de la dernière suite de tests.
J’ai exécuté les tests sur les scripts terminés. J’ai vérifié les fins
normales, les signaux, les erreurs de lancement et les relances. Pour chaque
arrêt contrôlé, j’ai aussi vérifié que l’enfant ne restait pas actif.
Voici la sortie de ma dernière campagne :
\begin{lstlisting}[language={}]
''',proof,r'''\end{lstlisting}
Les journaux détaillés se trouvent dans \path{resultats/tests/}. Un journal
existant est refusé pour empêcher le mélange de campagnes. Les codes 130,
143 et 75 sont attendus dans les scénarios de signal ou d'épuisement ; ils
ne constituent pas un échec de la suite lorsque le scénario les exige.

\section{Difficultés et bonnes pratiques retenues}
\textbf{Trois difficultés rencontrées.} J’ai dû tenir compte du fait qu’un
PID peut être réutilisé : j’ai donc ajouté une vérification de l’identité
et un envoi par pidfd. J’ai aussi dû prévoir les signaux reçus pendant le
lancement ou pendant une attente Bash. Enfin, la mise en veille de la VM
et le décalage de son horloge m’ont demandé de vérifier les captures avant
de les joindre au compte rendu.

\textbf{Trois bonnes pratiques retenues.} Je vérifie la cible avant d’envoyer
un signal et je commence par SIGTERM. Je garde le PID et l’identité de mon
enfant au lieu d’utiliser un motif global. Je teste enfin les erreurs et
les limites, puis je relis les journaux avant de conclure.

\textbf{Bilan.} Ce TP m’a permis de passer de l’observation d’un processus
à sa supervision. J’ai compris qu’un arrêt demandé n’est pas toujours
immédiat et qu’un script doit prévoir aussi bien le fonctionnement normal
que les cas où son enfant disparaît.
''']
    for key,title in [('01b','Arborescence et observation avec top'),('04b','Comparaison de pgrep et grep'),('05b','Calcul CPU limité à une seconde'),('07b','Champs de /proc et observation ciblée'),('09b','Extrait de trace système')]:
        parts += [r'\clearpage\section*{Preuve complémentaire : '+title+'}\n',
                  r'\capture{'+key+r'}{Commandes et résultats de la séance dans la VM Parrot.}'+'\n']
    parts += [r'''\clearpage\section*{Références et sources}
L'énoncé fourni est conservé dans \path{document/enonce.pdf}. Les commandes
ont été vérifiées dans la distribution utilisée. Pour les notions de signaux,
d'identité et de fichiers procfs, les références primaires sont :
\begin{itemize}
\item Projet Linux man-pages, \textit{signal(7)} :
\url{https://man7.org/linux/man-pages/man7/signal.7.html}.
\item Projet Linux man-pages, \textit{pidfd\_open(2)} :
\url{https://man7.org/linux/man-pages/man2/pidfd_open.2.html}.
\item Projet Linux man-pages, \textit{proc\_pid\_stat(5)} :
\url{https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html}.
\item Aides locales de Bash : \texttt{help jobs}, \texttt{help bg},
\texttt{help fg}, \texttt{help wait} et \texttt{help trap}.
\end{itemize}
\end{document}
''']
    (DOC/'rapport_processus.tex').write_text(''.join(parts),encoding='utf-8')
    note=PRE.replace('11pt,a4paper','10pt,a4paper')+r'''
% Note d'architecture du mini-projet : deux pages explicites.
\section*{Superviseur de processus -- Architecture (1/2)}
Adama Abanda Brahim Arthur -- 24p1084 -- GI3 -- Parrot OS.
\subsection*{Objectif et composants}
Pour ce mini-projet, j’ai écrit surveillance.sh. Il lance un enfant connu et observe périodiquement
son état, journalise ses décisions et relance une tâche terminée anormalement
dans un budget défini. Le cas normal utilise \texttt{/bin/sleep}. Les modes
\texttt{echec} et \texttt{invalide} servent uniquement à reproduire un code 7
et une erreur de lancement 127. Le garde Python utilise seulement la
bibliothèque standard et les interfaces Linux pidfd disponibles dans la VM.

Je conserve le PID de l’enfant, son PPID attendu et le champ
starttime de procfs. Le garde ouvre d'abord un pidfd, puis vérifie le propriétaire,
le PPID et la date de création. Un signal est transmis avec
\texttt{signal.pidfd\_send\_signal} pendant que le descripteur reste ouvert.
La cible attachée à ce descripteur ne devient pas un futur processus portant
le même numéro. Il n'existe aucun repli automatique vers un kill ambigu par nom.

\subsection*{Cycle de vie et journalisation}
Après chaque lancement, j’enregistre l’identité de l’enfant. Une commande très
brève peut déjà être terminée : Bash conserve son statut pour wait, et l'absence
du processus n'autorise aucun signal vers un autre PID. L'observation distingue
les états exposés par procfs, notamment Z. Une fin naturelle de code 0 arrête
le superviseur ; une fin anormale produit un événement TERMINAISON puis,
si le budget le permet, REDEMARRAGE avant un nouveau LANCEMENT.

J’ai défini le budget comme le nombre de relances supplémentaires. Avec deux redémarrages,
trois lancements au maximum sont possibles. La limite atteinte produit
le code 75. Les paramètres incorrects ou un journal déjà existant produisent
le code 2. Une identité incohérente est refusée, plutôt que de risquer un arrêt
d'une tâche étrangère. Chaque ligne du journal contient date ISO, superviseur,
PID enfant, état, action, nombre de redémarrages et code de retour.

\subsection*{Signaux et fermeture}
J’ai installé les traps INT et TERM dès le début du script. Les traps mémorisent la demande ;
le flot normal termine l'enregistrement d'un lancement avant le nettoyage.
Les signaux sont ensuite ignorés pendant ce nettoyage pour éviter la réentrance.
L'enfant identifié reçoit CONT puis TERM, et wait récupère sa fin. Le code
final est 130 pour INT ou 143 pour TERM. Les délais sont au premier plan et
bornés à cinq secondes ; le trap peut donc être différé de cette durée,
augmentée du temps d'observation et des commandes de journalisation.

\newpage
\section*{Superviseur de processus -- Choix et limites (2/2)}
\subsection*{Choix de sécurité et compromis}
J’ai placé les variables et les chemins entre guillemets. La commande fille est
choisie dans une liste interne et n'est jamais construite avec eval. Les
paramètres numériques sont validés ; les intervalles nuls ou supérieurs à
cinq secondes sont refusés. Le fichier de journal est créé avec noclobber
pour ne pas fusionner deux exécutions. Les signaux ne nécessitent pas sudo.

J’ai utilisé \texttt{verifier\_processus.py} pour l’envoi par pidfd. Ce choix ajoute Python et rend mon script spécifique
à Linux moderne. Ce choix évite la course entre une dernière vérification
textuelle du PID et un kill par numéro. La lecture de procfs reste une
observation momentanée ; une sortie entre deux lectures est un cas normal.
Le coût de démarrer le garde à chaque inspection est acceptable pour ce
petit TP, mais serait à amortir dans un service à grande échelle.

\subsection*{Scénarios vérifiés}
J’ai testé une fin normale, une mort externe de l’enfant suivie d’une
relance, une commande inexistante, les signaux INT et TERM sur le superviseur
et la limite de redémarrages. Elle exige le nombre exact de lancements et de
relances dans les cas d'erreur. Les PID des enfants arrêtés ne doivent plus
exister après nettoyage. Elle vérifie aussi qu'un PPID ou un starttime erroné
empêche l'envoi d'un signal et laisse intact le processus de test correspondant.

Les journaux de \path{resultats/tests/} et la sortie globale
\path{resultats/tests.txt} permettent de reproduire et d'auditer ces scénarios.
Le démarrage normal utilise des durées courtes pour les tests ; la durée de
surveillance réelle reste configurable et vaut 300 secondes par défaut.

\subsection*{Limites explicites}
Mon script supervise un enfant direct connu ; je n’ai pas prévu un arbre arbitraire de
descendants. Il ne couvre pas un programme se démonisant ou changeant
d'identité après lancement. SIGKILL reçu par le superviseur ne déclenche
aucun trap ; il ne promet donc pas de nettoyer dans ce cas. Un enfant bloqué
en état D ou ignorant TERM peut prolonger wait : aucune escalade automatique
vers KILL n'est mise en place. Pour aller plus loin, j’utiliserais des groupes de contrôle et un gestionnaire de services.

La journalisation passe par tee et n'est pas un journal transactionnel durable :
une panne de stockage ou de machine exige une gestion d'erreur et de reprise
supplémentaire. Une supervision exigeante garderait les pidfd ouverts dans
un processus unique, surveillerait les événements du noyau et emploierait
une politique d'arrêt et de persistance explicitement définie.
\end{document}
'''
    (DOC/'architecture_superviseur.tex').write_text(note,encoding='utf-8')

if __name__=='__main__':main()
