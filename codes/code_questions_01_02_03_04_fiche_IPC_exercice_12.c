/* FICHE : TP_IPC_INUCASTY_GI3 - Exercice 12, questions 1 à 4.
 * Adama Abanda Brahim Arthur - Matricule 24p1084.
 * Les questions théoriques sont traitées dans document/rapport.tex.
 * Le tableau de correspondance du README donne les commandes par question.
 * Ce fichier conserve les commentaires français de l'implémentation testée.
 */
#include "common.h"
enum { N = 4, ROUNDS = 1000 };
typedef struct {
  pthread_mutex_t mutex;
  pthread_cond_t cond;
  unsigned arrived, generation, total;
} barrier;
static barrier b;
static pthread_barrier_t native;
static int use_native;
static unsigned done[N];
static void barrier_init(barrier *p, unsigned n) {
  p->arrived = p->generation = 0;
  p->total = n;
  PT(pthread_mutex_init(&p->mutex, NULL));
  PT(pthread_cond_init(&p->cond, NULL));
}
static void barrier_wait(barrier *p) {
  PT(pthread_mutex_lock(&p->mutex));
  unsigned g = p->generation;
  if (++p->arrived == p->total) {
    p->arrived = 0;
    p->generation++;
    PT(pthread_cond_broadcast(&p->cond));
  } else
    while (g == p->generation)
      PT(pthread_cond_wait(&p->cond,
                           &p->mutex)); /* while : réveils parasites. */
  PT(pthread_mutex_unlock(&p->mutex));
}
static void sync_all(void) {
  if (use_native) {
    int r = pthread_barrier_wait(&native);
    if (r && r != PTHREAD_BARRIER_SERIAL_THREAD)
      PT(r);
  } else
    barrier_wait(&b);
}
static void *worker(void *arg) {
  int id = (int)(intptr_t)arg;
  for (unsigned k = 1; k <= ROUNDS; k++) {
    done[id] = k;
    sync_all();
    for (int i = 0; i < N; i++)
      if (done[i] < k) {
        fprintf(stderr, "barriere franchie trop tot\n");
        exit(1);
      } /* Deuxième rendez-vous : empêche d'écrire done pendant sa lecture. */
    sync_all();
  }
  return NULL;
}
int main(int argc, char **argv) {
  use_native = argc > 1 && !strcmp(argv[1], "native");
  barrier_init(&b, N);
  PT(pthread_barrier_init(&native, NULL, N));
  pthread_t ids[N];
  double t = now();
  for (int i = 0; i < N; i++)
    PT(pthread_create(&ids[i], NULL, worker, (void *)(intptr_t)i));
  for (int i = 0; i < N; i++)
    PT(pthread_join(ids[i], NULL));
  printf("barriere=%s threads=%d tours=%d controle=OK secondes=%.6f\n",
         use_native ? "native" : "generation", N, ROUNDS, now() - t);
  PT(pthread_mutex_destroy(&b.mutex));
  PT(pthread_cond_destroy(&b.cond));
  PT(pthread_barrier_destroy(&native));
  return 0;
}
