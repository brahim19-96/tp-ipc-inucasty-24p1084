/* FICHE : TP_IPC_INUCASTY_GI3 - Exercice 14, questions 1 à 4.
 * Adama Abanda Brahim Arthur - Matricule 24p1084.
 * Les questions théoriques sont traitées dans document/rapport.tex.
 * Le tableau de correspondance du README donne les commandes par question.
 * Ce fichier conserve les commentaires français de l'implémentation testée.
 */
#include "common.h"
#include <sched.h>
#include <stdalign.h>
#include <stdatomic.h>
enum { CAP = 1024 };
typedef struct {
  alignas(64) _Atomic uint64_t head;
  alignas(64) _Atomic uint64_t tail;
  alignas(64) uint64_t data[CAP];
} queue;
int main(int argc, char **argv) {
  uint64_t total = argc > 1 ? strtoull(argv[1], NULL, 10) : 100000000ULL;
  if (!total)
    return 2;
  queue *q = shared(sizeof *q);
  atomic_init(&q->head, 0);
  atomic_init(&q->tail, 0);
  /* Les atomiques partagées doivent être réellement lock-free sur la cible. */
  if (!atomic_is_lock_free(&q->head) || !atomic_is_lock_free(&q->tail)) {
    fprintf(stderr, "atomiques 64 bits non lock-free\n");
    return 77;
  }
  double t = now();
  pid_t p = fork();
  SYS(p);
  if (!p) {
    uint64_t tail = 0;
    for (uint64_t expected = 0; expected < total; expected++) {
      while (tail == atomic_load_explicit(&q->head, memory_order_acquire))
        sched_yield();
      uint64_t v = q->data[tail % CAP];
      if (v != expected) {
        fprintf(stderr, "integrite : attendu=%" PRIu64 " recu=%" PRIu64 "\n",
                expected, v);
        _exit(1);
      }
      atomic_store_explicit(&q->tail, ++tail, memory_order_release);
    }
    _exit(0);
  }
  uint64_t head = 0;
  for (uint64_t i = 0; i < total; i++) {
    while (head - atomic_load_explicit(&q->tail, memory_order_acquire) == CAP)
      sched_yield();
    q->data[head % CAP] = i;
    atomic_store_explicit(&q->head, ++head, memory_order_release);
  }
  reap(p);
  double dt = now() - t;
  printf("SPSC elements=%" PRIu64 " integrite=OK secondes=%.6f debit=%.2f\n",
         total, dt, total / dt);
  SYS(munmap(q, sizeof *q));
  return 0;
}
