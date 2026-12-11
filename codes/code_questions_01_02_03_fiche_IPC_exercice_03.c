/* FICHE : TP_IPC_INUCASTY_GI3 - Exercice 03, questions 1 à 3.
 * Adama Abanda Brahim Arthur - Matricule 24p1084.
 * Les questions théoriques sont traitées dans document/rapport.tex.
 * Le tableau de correspondance du README donne les commandes par question.
 * Ce fichier conserve les commentaires français de l'implémentation testée.
 */
#include "common.h"
static volatile sig_atomic_t interrupted = 0;
static void onint(int sig) {
  (void)sig;
  interrupted = 1; /* Pas de printf dans un gestionnaire. */
}
int main(int argc, char **argv) {
  if (argc > 1 && !strcmp(argv[1], "int")) {
    sigset_t blocked, previous;
    SYS(sigemptyset(&blocked));
    SYS(sigaddset(&blocked, SIGINT));
    PT(pthread_sigmask(SIG_BLOCK, &blocked, &previous));
    struct sigaction sa = {0};
    sa.sa_handler = onint;
    SYS(sigemptyset(&sa.sa_mask));
    SYS(sigaction(SIGINT, &sa, NULL));
    puts("Envoyer Ctrl+C ou kill -INT au processus.");
    fflush(stdout);
    /* sigsuspend débloque et attend atomiquement : pas de signal perdu
       entre le test de interrupted et l'endormissement. */
    int limit = argc > 2 ? atoi(argv[2]) : 0;
    int count = 0;
    for (;;) {
      while (!interrupted) {
        if (sigsuspend(&previous) == -1 && errno != EINTR) {
          perror("sigsuspend");
          return 1;
        }
      }
      interrupted = 0;
      puts("Ctrl+C intercepte");
      fflush(stdout);
      /* Par défaut, continuer après Ctrl+C. Une limite optionnelle permet
         aux essais automatiques de terminer proprement après deux signaux. */
      if (limit > 0 && ++count == limit)
        break;
    }
    PT(pthread_sigmask(SIG_SETMASK, &previous, NULL));
    return 0;
  }
  /* Bloquer avant fork supprime la course : aucun SIGUSR1 ne sera perdu
     entre la naissance du fils et son premier sigwait. */
  sigset_t set;
  SYS(sigemptyset(&set));
  SYS(sigaddset(&set, SIGUSR1));
  PT(pthread_sigmask(SIG_BLOCK, &set, NULL));
  pid_t p = fork();
  SYS(p);
  if (!p) {
    for (int n = 1; n <= 5; n++) {
      int sig;
      PT(sigwait(&set, &sig));
      printf("SIGUSR1 recu : %d\n", n);
      fflush(stdout);
    }
    _exit(0);
  }
  for (int n = 0; n < 5; n++) {
    sleep(2);
    SYS(kill(p, SIGUSR1));
  }
  reap(p);
  return 0;
}
