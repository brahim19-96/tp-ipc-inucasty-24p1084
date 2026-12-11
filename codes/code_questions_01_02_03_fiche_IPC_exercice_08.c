/* FICHE : TP_IPC_INUCASTY_GI3 - Exercice 08, questions 1 à 3.
 * Adama Abanda Brahim Arthur - Matricule 24p1084.
 * Les questions théoriques sont traitées dans document/rapport.tex.
 * Le tableau de correspondance du README donne les commandes par question.
 * Ce fichier conserve les commentaires français de l'implémentation testée.
 */
#include "common.h"
#include <sched.h>
/* volatile empêche l'optimiseur de remplacer toute la boucle par une addition.
   Cela ne rend PAS l'incrément atomique ni la course de threads définie en C.
 */
static volatile int global_count;
static volatile int *counter;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static sem_t *sem;
static int protected_mode, block = 1, threads;
static void *worker(void *unused) {
  (void)unused;
  for (int i = 0; i < 100000; i += block) {
    if (protected_mode) {
      if (threads)
        PT(pthread_mutex_lock(&lock));
      else
        swait(sem);
    }
    for (int j = 0; j < block; j++) {
      int v = *counter;
      if (!protected_mode && j % 64 == 0)
        sched_yield();
      *counter = v + 1;
    }
    if (protected_mode) {
      if (threads)
        PT(pthread_mutex_unlock(&lock));
      else
        SYS(sem_post(sem));
    }
  }
  return NULL;
}
int main(int argc, char **argv) {
  threads = argc > 1 && !strcmp(argv[1], "threads");
  protected_mode = argc > 2 && !strcmp(argv[2], "protege");
  block = argc > 3 ? atoi(argv[3]) : 1;
  if (block != 1 && block != 1000) {
    fprintf(stderr, "bloc doit etre 1 ou 1000\n");
    return 2;
  }
  char name[80];
  snprintf(name, sizeof name, "/ipc_24p1084_mutex_%ld", (long)getpid());
  counter = threads ? &global_count : shared(sizeof *counter);
  *counter = 0;
  if (!threads && protected_mode) {
    sem = sem_open(name, O_CREAT | O_EXCL, 0600, 1);
    if (sem == SEM_FAILED) {
      perror("sem_open");
      return 1;
    }
  }
  double t = now();
  if (threads) {
    pthread_t ids[4];
    for (int i = 0; i < 4; i++)
      PT(pthread_create(&ids[i], NULL, worker, NULL));
    for (int i = 0; i < 4; i++)
      PT(pthread_join(ids[i], NULL));
  } else {
    pid_t ids[4];
    for (int i = 0; i < 4; i++) {
      ids[i] = fork();
      SYS(ids[i]);
      if (!ids[i]) {
        worker(NULL);
        if (protected_mode)
          SYS(sem_close(sem));
        _exit(0);
      }
    }
    for (int i = 0; i < 4; i++)
      reap(ids[i]);
  }
  int result = *counter;
  printf("%s %s bloc=%d compteur=%d attendu=400000 secondes=%.6f\n",
         threads ? "threads" : "processus",
         protected_mode ? "protege" : "course", block, result, now() - t);
  if (!threads) {
    SYS(munmap((void *)counter, sizeof *counter));
    if (protected_mode) {
      SYS(sem_close(sem));
      SYS(sem_unlink(name));
    }
  } else
    PT(pthread_mutex_destroy(&lock));
  return protected_mode && result != 400000;
}
