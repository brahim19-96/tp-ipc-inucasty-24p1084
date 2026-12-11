/* FICHE : TP_IPC_INUCASTY_GI3 - Exercice 13, questions 1 à 4.
 * Adama Abanda Brahim Arthur - Matricule 24p1084.
 * Les questions théoriques sont traitées dans document/rapport.tex.
 * Le tableau de correspondance du README donne les commandes par question.
 * Ce fichier conserve les commentaires français de l'implémentation testée.
 */
#include "common.h"
typedef struct {
  pthread_mutex_t mutex;
  int balance, backup, in_progress;
} segment;
int main(int argc, char **argv) {
  int robust = !(argc > 1 && !strcmp(argv[1], "ordinaire"));
  char name[80];
  snprintf(name, sizeof name, "/ipc_24p1084_robust_%ld", (long)getpid());
  int fd = shm_open(name, O_CREAT | O_EXCL | O_RDWR, 0600);
  SYS(fd);
  SYS(ftruncate(fd, sizeof(segment)));
  segment *s = mmap(NULL, sizeof *s, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
  if (s == MAP_FAILED) {
    perror("mmap");
    return 1;
  }
  SYS(close(fd));
  /* Le nom n'est plus nécessaire après mmap/fork : unlink immédiat garantit
     l'absence de segment persistant, même lors d'un incident ultérieur. */
  SYS(shm_unlink(name));
  memset(s, 0, sizeof *s);
  s->balance = s->backup = 100;
  pthread_mutexattr_t a;
  PT(pthread_mutexattr_init(&a));
  PT(pthread_mutexattr_setpshared(&a, PTHREAD_PROCESS_SHARED));
  if (robust)
    PT(pthread_mutexattr_setrobust(&a, PTHREAD_MUTEX_ROBUST));
  PT(pthread_mutex_init(&s->mutex, &a));
  PT(pthread_mutexattr_destroy(&a));
  int pipefd[2];
  SYS(pipe(pipefd));
  pid_t p = fork();
  SYS(p);
  if (!p) {
    SYS(close(pipefd[0]));
    PT(pthread_mutex_lock(&s->mutex));
    s->backup = s->balance;
    s->in_progress = 1;
    s->balance = -999;
    sendall(pipefd[1], "L", 1);
    for (;;)
      pause();
  }
  SYS(close(pipefd[1]));
  char c;
  if (receive(pipefd[0], &c, 1) != 1)
    return 1;
  SYS(close(pipefd[0]));
  SYS(kill(p, SIGKILL));
  int status;
  SYS(waitpid(p, &status, 0));
  if (!WIFSIGNALED(status) || WTERMSIG(status) != SIGKILL)
    return 1;
  struct timespec deadline;
  SYS(clock_gettime(CLOCK_REALTIME, &deadline));
  deadline.tv_sec++;
  int rc = pthread_mutex_timedlock(&s->mutex, &deadline);
  if (!robust) {
    printf("mutex ordinaire : %s (verrou reste pris)\n",
           rc == ETIMEDOUT ? "ETIMEDOUT" : "inattendu");
    SYS(munmap(s, sizeof *s));
    return rc != ETIMEDOUT;
  }
  if (rc != EOWNERDEAD) {
    errno = rc;
    perror("EOWNERDEAD attendu");
    return 1;
  }
  /* Journal de secours : revenir au dernier état validé avant consistent. */
  if (s->in_progress) {
    s->balance = s->backup;
    s->in_progress = 0;
  }
  if (s->balance != 100)
    return 1;
  PT(pthread_mutex_consistent(&s->mutex));
  PT(pthread_mutex_unlock(&s->mutex));
  puts("EOWNERDEAD : restauration balance=100, consistent puis unlock : OK");
  PT(pthread_mutex_destroy(&s->mutex));
  SYS(munmap(s, sizeof *s));
  return 0;
}
