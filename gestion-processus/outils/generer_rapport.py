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
CHAPTERS=[
('Découvrir les processus',
 'Identifier les processus, leur filiation et leur état avec ps, pstree et top.',
 'ps sans option montre les processus sélectionnés pour le terminal courant. La commande ps -eo pid,ppid,user,stat,%cpu,%mem,comm ajoute la filiation, le propriétaire, l’état et les indicateurs de ressources. La capture en montre un extrait limité avec head pour conserver une image lisible. ps -ef --forest et pstree -p rendent la hiérarchie visible. top a également été ouvert en mode interactif puis quitté avec q ; son mode batch fournit une transcription figée.',
 'Le PID identifie une instance de processus ; le PPID désigne son parent. Pour le sleep de test, le PPID correspond au Bash qui l’a lancé. STAT commence notamment par R (prêt/en cours), S (attente interruptible), D (attente non interruptible), T (arrêté) ou Z (terminé, statut non récolté). Des suffixes complètent l’état : + indique le groupe de premier plan, s un chef de session. Les valeurs de PID sont propres à la séance et ne doivent pas être recopiées aveuglément lors d’une nouvelle exécution.'),
('Avant-plan, arrière-plan et jobs du shell',
 'Contrôler des travaux avec Ctrl+C, Ctrl+Z, jobs, bg et fg.',
 'sleep 120 est lancé au premier plan, puis Ctrl+C provoque son interruption. sleep 300 & rend immédiatement la main et le shell affiche un numéro de travail et un PID. Un second sleep 400 est suspendu par Ctrl+Z ; jobs -l confirme l’état arrêté. bg %+ reprend le travail courant en arrière-plan ; fg %+ le ramène au premier plan, où Ctrl+C l’interrompt. Le sleep resté en arrière-plan est ensuite terminé explicitement et attendu.',
 'Un numéro de job, tel que %1 ou %+, appartient à la table de travaux d’un Bash donné. Un job peut regrouper plusieurs processus d’un pipeline. Un PID est un identifiant du noyau, utilisable depuis une autre session selon les permissions. Les touches du terminal agissent sur le groupe de processus au premier plan : Ctrl+C envoie SIGINT, tandis que Ctrl+Z envoie SIGTSTP. Suspendre un job ne libère pas ses ressources et ne le termine pas.'),
('Signaux et terminaison contrôlée',
 'Observer SIGTERM, SIGSTOP et SIGCONT et vérifier chaque changement.',
 'Un sleep 600 est identifié par son PID avant kill -TERM. wait récupère son statut ; ps -p ne trouve ensuite plus ce processus et renvoie 1. Un nouveau sleep est arrêté avec SIGSTOP : ps montre T. Après SIGCONT, il reprend son attente et l’état observé revient normalement à S. Il est finalement arrêté avec SIGTERM puis récolté avec wait. Le code Bash 143 correspond ici à 128 + 15, donc à une terminaison par SIGTERM.',
 'SIGTERM laisse au programme la possibilité d’intercepter la demande et d’effectuer son nettoyage. SIGKILL ne permet aucun gestionnaire : il empêche les fermetures et sauvegardes réalisées par le programme lui-même. Il ne constitue donc pas le premier choix. SIGSTOP et SIGKILL ne peuvent être ni interceptés ni ignorés. SIGCONT reprend un processus arrêté ; il peut également être traité par un gestionnaire.'),
('Recherche et filtrage',
 'Rechercher un processus et limiter précisément la portée d’un arrêt.',
 'pgrep -a recherche une expression sur le nom de processus et affiche sa ligne de commande ; pgrep -f porterait la recherche sur toute la ligne de commande. Les motifs ssh, bash et sleep sont consultés, puis ps -u sélectionne le compte courant. ps -o pid,ppid,pgid,stat,etime,%cpu,%mem,cmd -p examine le sleep créé pour l’essai. Le groupe de ce job interactif ne contient que ce sleep : pgrep -g PID -x sleep vérifie ce périmètre avant pkill -TERM -g PID -x sleep.',
 'ps aux | grep sleep peut aussi afficher grep sleep lui-même, car les arguments de grep contiennent le motif recherché. Un motif tel que sleep, sans autre restriction, pourrait sélectionner d’autres travaux de l’utilisateur. Le TP n’utilise donc pas pkill sleep de manière globale. Pour les scripts de supervision, l’identité conservée et un pidfd remplacent entièrement les recherches par nom. Un résultat pgrep est une observation momentanée, pas une autorisation durable de signaler ce PID.'),
('Priorités et consommation CPU',
 'Comparer NI et PRI, puis observer une charge de calcul bornée.',
 'nice -n 10 sleep 300 démarre un processus avec NI=10. renice 15 -p PID porte cette valeur à 15 ; ps permet de vérifier la modification. Un second sleep démarre avec NI=5 pour comparer directement les valeurs. Ces processus passent surtout leur temps endormis : cet essai vérifie les paramètres de priorité, sans prétendre mesurer un partage CPU significatif entre eux. Une boucle de calcul distincte est limitée à une seconde et observée avec top.',
 'Augmenter la valeur nice réduit généralement le poids d’ordonnancement CPU d’une tâche ordinaire. Ce n’est pas une priorité absolue et PRI est une représentation fournie par ps. La politique d’ordonnancement, le nombre de cœurs, les groupes de contrôle, les entrées-sorties et la contention influencent le résultat. Sur plusieurs cœurs disponibles, deux tâches peuvent progresser simultanément. Aucune valeur nice négative et aucun privilège administrateur ne sont nécessaires ici.'),
('Relation parent-enfant et zombies',
 'Exécuter parent.sh, observer son enfant et comprendre wait.',
 'Le script code_exercice_06_parent.sh lance sleep, conserve $!, affiche $$ et le PID enfant puis appelle wait sur cet enfant. chmod +x permet de l’exécuter directement. Pour une capture brève, TP_SLEEP_SECONDS=2 remplace le délai normal de 60 secondes ; la relation parent-enfant et l’appel wait sont inchangés. pstree et ps --ppid montrent le sleep rattaché au Bash du script. La sortie finale indique le statut récupéré par wait.',
 'wait attend un enfant dont le shell connaît le statut et le récolte. Sans récolte, un enfant terminé peut rester zombie : son espace d’exécution est libéré mais le noyau conserve son PID et son statut de sortie pour le parent. Un zombie ne s’élimine pas en lui envoyant SIGKILL : le parent doit récupérer son statut. Si le parent disparaît avant un enfant encore actif, celui-ci est normalement adopté par un sous-récolteur ou par le processus init de son espace de PID. Aucun zombie n’est créé volontairement dans ce TP.'),
('Surveillance et diagnostic des ressources',
 'Repérer les consommateurs et relier ps, top et /proc à un diagnostic.',
 'Les classements ps --sort=-%cpu et ps --sort=-%mem donnent des candidats à examiner ; head limite l’affichage. Les pourcentages sont des indicateurs dépendant de l’outil et de sa fenêtre de mesure : %CPU de ps est notamment une moyenne sur la vie du processus, tandis que top peut suivre des intervalles. Le sleep de laboratoire sert de cible maîtrisée pour top -p et /proc/PID/status. Name, State, PPid, Threads et VmRSS sont relevés sur ce seul processus.',
 'Un sleep en état S et consommant peu de CPU attend normalement une échéance : cette observation ne justifie pas de le considérer défaillant. Un processus coûteux repéré dans un classement doit être identifié, replacé dans son contexte et observé dans le temps avant toute action. Le TP ne signale aucun processus système ou appartenant à un autre travail. La procédure reproductible de diagnostic et ses limites figurent après les exercices.'),
('Supervision avec trap',
 'Intercepter INT/TERM, terminer son enfant et empêcher les orphelins.',
 'Le script code_exercice_08_superviseur.sh installe les traps avant le lancement, mémorise le PID de sleep et sa date de création, puis l’attend. Un signal reçu pendant le démarrage est mémorisé jusqu’à l’enregistrement de l’enfant. Le nettoyage devient non réentrant, vérifie UID, PPID et starttime, reprend si nécessaire l’enfant par CONT, envoie TERM par pidfd, puis appelle wait. Si l’enfant a déjà disparu, aucune autre cible n’est choisie.',
 'Le test visuel exécute le script dans Konsole ; SIGTERM est envoyé depuis la seconde session SSH après identification du superviseur et de son enfant. ps confirme ensuite leur disparition. La suite automatique vérifie également SIGINT, la fin naturelle d’un enfant de durée nulle et le refus d’un PPID ou d’un starttime incorrect. Les sorties prévues sont 130 après INT, 143 après TERM et le statut de l’enfant lors d’une fin naturelle. Tous les chemins, variables et PID sont placés entre guillemets.'),
('Étude de /proc et traçage système',
 'Comparer les informations du noyau et identifier création, exécution et attente.',
 'Un sleep de test est examiné par ps et par /proc/PID/status : le PPid et l’état décrivent la même instance, à des instants voisins. /proc/PID/cmdline contient des arguments séparés par des octets nuls ; tr les rend lisibles. /proc/PID/stat est une ligne de champs ordonnés : PID, comm, état et PPID au début, starttime au champ 22. La présence d’espaces dans comm interdit de découper naïvement toute cette ligne sur les espaces.',
 'strace -f -o resultats/trace.log sh -c "sleep 1" trace le shell et sa descendance. execve charge un nouveau programme dans un processus ; clone ou fork crée une nouvelle tâche ; wait4/waitid récupère un statut de terminaison ; exit_group termine le processus. Le shell peut optimiser l’exécution et les noms exacts dépendent de l’architecture : il faut commenter la trace réellement observée. Les permissions et les paramètres du noyau limitent l’observation, et le traçage ajoute un coût. Une entrée /proc peut disparaître entre deux lectures.'),
('Mini-projet : superviseur de processus',
 'Surveiller une commande connue, journaliser et borner les redémarrages.',
 'Le script code_exercice_10_superviseur_projet.sh supervise un sleep connu. Il journalise date, PID, état, action, compteur de redémarrages et code de retour dans un nouveau fichier. Une fin naturelle de code 0 termine la supervision ; une fin anormale consomme une tentative de redémarrage après le délai prévu. MAX_RESTARTS compte les redémarrages supplémentaires : la valeur 2 autorise donc au maximum trois lancements. L’épuisement du budget termine le superviseur avec le code 75.',
 'Les scénarios exécutés couvrent le fonctionnement normal, l’arrêt externe de l’enfant suivi d’un redémarrage, la commande inexistante, SIGINT/SIGTERM reçus par le superviseur et la limite de tentatives. La vérification d’identité refuse un PID devenu étranger au processus attendu. Les intervalles et délais sont bornés à cinq secondes pour limiter le report du trap durant une attente Bash. Le rapport d’architecture séparé détaille le protocole, les codes de sortie et les limites de cette solution Linux.'),
]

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
\vfill Scripts commentés, essais et captures authentiques\\
Compte Linux : \texttt{adamaabanda}\\
Préparation du rendu : 11 décembre 2026
\end{titlepage}\tableofcontents\clearpage\pagenumbering{arabic}
% L'environnement est établi par les commandes de la VM, pas par Windows.
\section*{Environnement et méthode}\addcontentsline{toc}{section}{Environnement et méthode}
Les manipulations ont été réalisées dans la VM Parrot Security 7.4 (echo),
avec le noyau Linux 7.1.13+parrot7-amd64 et le compte utilisateur
\texttt{adamaabanda}. Le travail est enregistré dans \path{~/tp-processus}.
La fiche est suivie dans l'ordre de ses dix blocs d'exercices.

Les captures montrent le bureau Linux et un vrai Bash interactif dans Konsole.
L'invite habituelle \texttt{adamaabanda@parrot} est conservée. Chaque image
affiche le nom complet et le résultat de la lecture de \path{/etc/os-release}.
Les commandes et sorties sont également enregistrées dans les transcriptions.
L'horloge de la VM indique le 9 décembre pendant cette séance ; elle est
reproduite telle quelle et ne constitue pas la date de remise.

Les processus de test sont créés par la séance. Les commandes ne nécessitent
ni sudo ni nice négatif. Les tâches longues sont arrêtées puis attendues.
Un calcul optionnel est limité à une seconde. Les scripts de supervision
utilisent Bash et une aide Python standard pour les pidfd Linux.

\textbf{Dépôt :} \url{'''+REPO+r'''}.
\textbf{Validation :} \texttt{python3 test.py} dans le dossier du TP.
\capture{00}{Distribution, noyau, utilisateur et outils réellement présents dans Parrot.}
''']
    for i,(title,obj,a,b) in enumerate(CHAPTERS,1):
        parts += [f'\n% Exercice {i:02d} : objectif, démarche, résultats et interprétation.\n',
                  r'\clearpage\section{'+escape(title)+'}\n',r'\textbf{Objectif.} '+escape(obj)+'\n\n',
                  r'\textbf{Commandes et résultat observé.} '+escape(a)+'\n\n',r'\textbf{Interprétation et commentaire.} '+escape(b)+'\n',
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
Les tests ont d'abord signalé l'absence des scripts, puis ont été exécutés
sur leur implémentation finale. Les scénarios du mini-projet couvrent les
cinq cas demandés et vérifient l'absence des enfants après nettoyage.
\begin{lstlisting}[language={}]
''',proof,r'''\end{lstlisting}
Les journaux détaillés se trouvent dans \path{resultats/tests/}. Un journal
existant est refusé pour empêcher le mélange de campagnes. Les codes 130,
143 et 75 sont attendus dans les scénarios de signal ou d'épuisement ; ils
ne constituent pas un échec de la suite lorsque le scénario les exige.

\section{Difficultés et bonnes pratiques retenues}
\textbf{Trois difficultés rencontrées.} Le PID seul peut devenir ambigu ;
l'aide pidfd et la vérification PPID/starttime évitent de signaler une nouvelle
cible. Les attentes Bash peuvent être interrompues ou différer le traitement
des traps ; le lancement et le nettoyage sont donc protégés, et les délais
de surveillance sont bornés. Enfin, la VM peut mettre son affichage en veille
et son horloge diffère de celle du poste : les captures sont vérifiées après
réactivation et les mesures sont interprétées dans ce contexte.

\textbf{Trois bonnes pratiques.} Identifier avant d'agir et commencer par
SIGTERM ; conserver les PID des enfants avec leur identité plutôt qu'un motif
global ; tester les erreurs, les signaux et les limites, puis relire les
journaux et les preuves avant de conclure.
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
Le script Bash de l'exercice 10 lance un enfant connu, observe périodiquement
son état, journalise ses décisions et relance une tâche terminée anormalement
dans un budget défini. Le cas normal utilise \texttt{/bin/sleep}. Les modes
\texttt{echec} et \texttt{invalide} servent uniquement à reproduire un code 7
et une erreur de lancement 127. Le garde Python utilise seulement la
bibliothèque standard et les interfaces Linux pidfd disponibles dans la VM.

Le superviseur possède le PID de l'enfant, son PPID attendu et le champ
starttime de procfs. Le garde ouvre d'abord un pidfd, puis vérifie le propriétaire,
le PPID et la date de création. Un signal est transmis avec
\texttt{signal.pidfd\_send\_signal} pendant que le descripteur reste ouvert.
La cible attachée à ce descripteur ne devient pas un futur processus portant
le même numéro. Il n'existe aucun repli automatique vers un kill ambigu par nom.

\subsection*{Cycle de vie et journalisation}
Le lancement est suivi de l'enregistrement de l'identité. Une commande très
brève peut déjà être terminée : Bash conserve son statut pour wait, et l'absence
du processus n'autorise aucun signal vers un autre PID. L'observation distingue
les états exposés par procfs, notamment Z. Une fin naturelle de code 0 arrête
le superviseur ; une fin anormale produit un événement TERMINAISON puis,
si le budget le permet, REDEMARRAGE avant un nouveau LANCEMENT.

Le budget compte les relances supplémentaires. Avec deux redémarrages,
trois lancements au maximum sont possibles. La limite atteinte produit
le code 75. Les paramètres incorrects ou un journal déjà existant produisent
le code 2. Une identité incohérente est refusée, plutôt que de risquer un arrêt
d'une tâche étrangère. Chaque ligne du journal contient date ISO, superviseur,
PID enfant, état, action, nombre de redémarrages et code de retour.

\subsection*{Signaux et fermeture}
INT et TERM sont interceptés dès le début. Les traps mémorisent la demande ;
le flot normal termine l'enregistrement d'un lancement avant le nettoyage.
Les signaux sont ensuite ignorés pendant ce nettoyage pour éviter la réentrance.
L'enfant identifié reçoit CONT puis TERM, et wait récupère sa fin. Le code
final est 130 pour INT ou 143 pour TERM. Les délais sont au premier plan et
bornés à cinq secondes ; le trap peut donc être différé de cette durée,
augmentée du temps d'observation et des commandes de journalisation.

\newpage
\section*{Superviseur de processus -- Choix et limites (2/2)}
\subsection*{Choix de sécurité et compromis}
Les variables et chemins sont placés entre guillemets. La commande fille est
choisie dans une liste interne et n'est jamais construite avec eval. Les
paramètres numériques sont validés ; les intervalles nuls ou supérieurs à
cinq secondes sont refusés. Le fichier de journal est créé avec noclobber
pour ne pas fusionner deux exécutions. Les signaux ne nécessitent pas sudo.

Le garde pidfd ajoute un interpréteur Python et rend la solution spécifique
à Linux moderne. Ce choix évite la course entre une dernière vérification
textuelle du PID et un kill par numéro. La lecture de procfs reste une
observation momentanée ; une sortie entre deux lectures est un cas normal.
Le coût de démarrer le garde à chaque inspection est acceptable pour ce
petit TP, mais serait à amortir dans un service à grande échelle.

\subsection*{Scénarios vérifiés}
La suite vérifie une fin normale, une mort externe de l'enfant suivie d'une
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
Le prototype supervise un enfant direct connu, pas un arbre arbitraire de
descendants. Il ne couvre pas un programme se démonisant ou changeant
d'identité après lancement. SIGKILL reçu par le superviseur ne déclenche
aucun trap ; il ne promet donc pas de nettoyer dans ce cas. Un enfant bloqué
en état D ou ignorant TERM peut prolonger wait : aucune escalade automatique
vers KILL n'est mise en place. Pour ces cas, une supervision par groupes de
contrôle et un gestionnaire de services constituerait une autre architecture.

La journalisation passe par tee et n'est pas un journal transactionnel durable :
une panne de stockage ou de machine exige une gestion d'erreur et de reprise
supplémentaire. Une supervision exigeante garderait les pidfd ouverts dans
un processus unique, surveillerait les événements du noyau et emploierait
une politique d'arrêt et de persistance explicitement définie.
\end{document}
'''
    (DOC/'architecture_superviseur.tex').write_text(note,encoding='utf-8')

if __name__=='__main__':main()
