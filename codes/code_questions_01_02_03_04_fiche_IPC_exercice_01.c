/* FICHE : TP_IPC_INUCASTY_GI3 - Exercice 01, questions 1 à 4.
 * Adama Abanda Brahim Arthur - Matricule 24p1084.
 * Les questions théoriques sont traitées dans document/rapport.tex.
 * Le tableau de correspondance du README donne les commandes par question.
 * Ce fichier conserve les commentaires français de l'implémentation testée.
 */
#include "common.h"
int main(int argc, char **argv) {
  setbuf(stdout, NULL);
  const char *mode = argc > 1 ? argv[1] : "simple";
  if (!strcmp(mode, "arbre")) {
    /* Sans exit : chaque enfant poursuit la boucle et crée ses enfants. */
    for (int i = 0; i < 3; i++) {
      pid_t p = fork();
      SYS(p);
      printf("tour=%d pid=%ld ppid=%ld fils_cree=%ld\n", i, (long)getpid(),
             (long)getppid(), (long)p);
    }
    while (wait(NULL) > 0) {
    }
    if (errno != ECHILD) {
      perror("wait");
      return 1;
    }
    return 0;
  }
  int count = !strcmp(mode, "trois") ? 3 : 1;
  for (int i = 0; i < count; i++) {
    pid_t p = fork();
    SYS(p);
    if (!p) {
      printf("Je suis le fils, PID = %ld, PPID = %ld\n", (long)getpid(),
             (long)getppid());
      _exit(42);
    }
    printf("Je suis le pere, PID = %ld, fils=%ld\n", (long)getpid(), (long)p);
    if (!strcmp(mode, "zombie")) {
      /* Le fils termine, le père garde son statut non récolté pendant 3 s. */
      sleep(1);
      char cmd[160];
      snprintf(cmd, sizeof cmd, "ps -o pid,ppid,stat,comm -p %ld", (long)p);
      if (system(cmd) != 0)
        return 1;
      sleep(2);
    }
    int s;
    SYS(waitpid(p, &s, 0));
    if (WIFEXITED(s))
      printf("code du fils = %d\n", WEXITSTATUS(s));
    else
      return 1;
  }
  return 0;
}
