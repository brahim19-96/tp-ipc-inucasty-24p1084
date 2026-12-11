/* FICHE : TP_IPC_INUCASTY_GI3 - Exercice 11, questions 1 à 4.
 * Adama Abanda Brahim Arthur - Matricule 24p1084.
 * Les questions théoriques sont traitées dans document/rapport.tex.
 * Le tableau de correspondance du README donne les commandes par question.
 * Ce fichier conserve les commentaires français de l'implémentation testée.
 */
#include "common.h"
static pthread_mutex_t forks[5];
static pthread_barrier_t ready;
static sem_t seats;
static int mode;
static int meals[5];
static double worst[5];
static void *philosopher(void *arg) {
  int i = (int)(intptr_t)arg, left = i, right = (i + 1) % 5;
  for (int k = 0; k < 1000; k++) {
    double t = now();
    int a = left, b = right;
    if (mode == 1 && a > b) {
      int tmp = a;
      a = b;
      b = tmp; /* Un ordre global casse l'attente circulaire. */
    }
    if (mode == 2)
      swait(&seats); /* Au plus quatre prises gauches simultanées. */
    PT(pthread_mutex_lock(&forks[a]));
    if (mode == 0) {
      int r = pthread_barrier_wait(&ready);
      if (r != 0 && r != PTHREAD_BARRIER_SERIAL_THREAD)
        PT(r);
    }
    PT(pthread_mutex_lock(&forks[b]));
    double dt = now() - t;
    if (dt > worst[i])
      worst[i] = dt;
    meals[i]++;
    PT(pthread_mutex_unlock(&forks[b]));
    PT(pthread_mutex_unlock(&forks[a]));
    if (mode == 2)
      SYS(sem_post(&seats));
  }
  return NULL;
}
int main(int argc, char **argv) {
  mode = argc > 1 ? atoi(argv[1]) : 1;
  if (mode < 0 || mode > 2)
    return 2;
  setbuf(stdout, NULL);
  if (!mode)
    puts(
        "Interblocage volontaire : chacun tient sa gauche ; utiliser timeout.");
  for (int i = 0; i < 5; i++)
    PT(pthread_mutex_init(&forks[i], NULL));
  PT(pthread_barrier_init(&ready, NULL, 5));
  SYS(sem_init(&seats, 0, 4));
  pthread_t ids[5];
  for (int i = 0; i < 5; i++)
    PT(pthread_create(&ids[i], NULL, philosopher, (void *)(intptr_t)i));
  for (int i = 0; i < 5; i++)
    PT(pthread_join(ids[i], NULL));
  for (int i = 0; i < 5; i++) {
    printf("mode=%d philosophe=%d repas=%d attente_max_ms=%.3f\n", mode, i,
           meals[i], worst[i] * 1000);
    if (meals[i] != 1000)
      return 1;
    PT(pthread_mutex_destroy(&forks[i]));
  }
  PT(pthread_barrier_destroy(&ready));
  SYS(sem_destroy(&seats));
  return 0;
}
