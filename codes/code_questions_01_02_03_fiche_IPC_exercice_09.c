/* FICHE : TP_IPC_INUCASTY_GI3 - Exercice 09, questions 1 à 3.
 * Adama Abanda Brahim Arthur - Matricule 24p1084.
 * Les questions théoriques sont traitées dans document/rapport.tex.
 * Le tableau de correspondance du README donne les commandes par question.
 * Ce fichier conserve les commentaires français de l'implémentation testée.
 */
#include "common.h"
#include <stdatomic.h>
enum { N = 5, P = 3, C = 2, TOTAL = 10000 };
typedef struct {
  int q[N], in, out, next, seen[TOTAL], count;
  uint64_t sum;
  sem_t vide, plein, mutex;
} state;
static state *s;
static void put(int v) {
  swait(&s->vide);
  swait(&s->mutex);
  s->q[s->in] = v;
  s->in = (s->in + 1) % N;
  SYS(sem_post(&s->mutex));
  SYS(sem_post(&s->plein));
}
static void *producer(void *arg) {
  /* Partition déterministe : chaque identifiant est produit une seule fois. */
  int id = (int)(intptr_t)arg;
  for (int i = id; i < TOTAL; i += P)
    put(i);
  return NULL;
}
static void *consumer(void *unused) {
  (void)unused;
  for (;;) {
    swait(&s->plein);
    swait(&s->mutex);
    int v = s->q[s->out];
    s->out = (s->out + 1) % N;
    if (v >= 0) {
      if (v >= TOTAL || s->seen[v]++) {
        fprintf(stderr, "doublon ou identifiant invalide\n");
        exit(1);
      }
      s->count++;
      s->sum += (uint64_t)v;
    }
    SYS(sem_post(&s->mutex));
    SYS(sem_post(&s->vide));
    if (v < 0)
      break;
  }
  return NULL;
}
int main(int argc, char **argv) {
  int processes = argc > 1 && !strcmp(argv[1], "processus");
  s = shared(sizeof *s);
  memset(s, 0, sizeof *s);
  SYS(sem_init(&s->vide, processes, N));
  SYS(sem_init(&s->plein, processes, 0));
  SYS(sem_init(&s->mutex, processes, 1));
  double t = now();
  if (processes) {
    pid_t ps[P], cs[C];
    for (int i = 0; i < C; i++) {
      cs[i] = fork();
      SYS(cs[i]);
      if (!cs[i]) {
        consumer(NULL);
        _exit(0);
      }
    }
    for (int i = 0; i < P; i++) {
      ps[i] = fork();
      SYS(ps[i]);
      if (!ps[i]) {
        producer((void *)(intptr_t)i);
        _exit(0);
      }
    }
    for (int i = 0; i < P; i++)
      reap(ps[i]);
    for (int i = 0; i < C; i++)
      put(-1);
    for (int i = 0; i < C; i++)
      reap(cs[i]);
  } else {
    pthread_t ps[P], cs[C];
    for (int i = 0; i < C; i++)
      PT(pthread_create(&cs[i], NULL, consumer, NULL));
    for (int i = 0; i < P; i++)
      PT(pthread_create(&ps[i], NULL, producer, (void *)(intptr_t)i));
    for (int i = 0; i < P; i++)
      PT(pthread_join(ps[i], NULL));
    for (int i = 0; i < C; i++)
      put(-1);
    for (int i = 0; i < C; i++)
      PT(pthread_join(cs[i], NULL));
  }
  int ok = s->count == TOTAL && s->sum == (uint64_t)TOTAL * (TOTAL - 1) / 2;
  for (int i = 0; i < TOTAL; i++)
    ok &= s->seen[i] == 1;
  printf("%s P=3 C=2 N=5 elements=%d somme=%" PRIu64
         " integrite=%s secondes=%.6f\n",
         processes ? "processus" : "threads", s->count, s->sum,
         ok ? "OK" : "ECHEC", now() - t);
  SYS(sem_destroy(&s->vide));
  SYS(sem_destroy(&s->plein));
  SYS(sem_destroy(&s->mutex));
  SYS(munmap(s, sizeof *s));
  return !ok;
}
