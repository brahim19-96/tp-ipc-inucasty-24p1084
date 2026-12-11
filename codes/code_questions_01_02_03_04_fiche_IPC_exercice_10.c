/* FICHE : TP_IPC_INUCASTY_GI3 - Exercice 10, questions 1 à 4.
 * Adama Abanda Brahim Arthur - Matricule 24p1084.
 * Les questions théoriques sont traitées dans document/rapport.tex.
 * Le tableau de correspondance du README donne les commandes par question.
 * Ce fichier conserve les commentaires français de l'implémentation testée.
 */
#include "common.h"
#include <stdatomic.h>
static sem_t room, turn;
static pthread_mutex_t readers_lock = PTHREAD_MUTEX_INITIALIZER;
static int readers, fair;
static uint64_t value;
static atomic_int writer_waiting, writer_done, active_readers;
static void read_enter(void) {
  if (fair)
    swait(&turn);
  PT(pthread_mutex_lock(&readers_lock));
  if (++readers == 1)
    swait(&room);
  PT(pthread_mutex_unlock(&readers_lock));
  if (fair)
    SYS(sem_post(&turn));
}
static void read_leave(void) {
  PT(pthread_mutex_lock(&readers_lock));
  if (--readers == 0)
    SYS(sem_post(&room));
  PT(pthread_mutex_unlock(&readers_lock));
}
static void write_enter(void) {
  if (fair)
    swait(&turn);
  swait(&room);
}
static void write_leave(void) {
  SYS(sem_post(&room));
  if (fair)
    SYS(sem_post(&turn));
}
static void *load(void *arg) {
  int writer = (intptr_t)arg == 9;
  for (int i = 0; i < 10000; i++) {
    if (writer) {
      write_enter();
      value++;
      write_leave();
    } else {
      read_enter();
      volatile uint64_t v = value;
      (void)v;
      read_leave();
    }
  }
  return NULL;
}
static void *waiting_writer(void *arg) {
  (void)arg;
  atomic_store(&writer_waiting, 1);
  write_enter();
  atomic_store(&writer_done, 1);
  write_leave();
  return NULL;
}
static void *one_reader(void *arg) {
  (void)arg;
  read_enter();
  atomic_fetch_add(&active_readers, 1);
  read_leave();
  return NULL;
}
int main(int argc, char **argv) {
  fair = argc > 1 && !strcmp(argv[1], "equitable");
  SYS(sem_init(&room, 0, 1));
  SYS(sem_init(&turn, 0, 1));
  if (argc > 1 && !strcmp(argv[1], "famine")) {
    /* Un lecteur reste actif pendant que 100 nouveaux lecteurs passent.
       Ce préfixe reproductible peut être prolongé indéfiniment. */
    read_enter();
    pthread_t w;
    PT(pthread_create(&w, NULL, waiting_writer, NULL));
    while (!atomic_load(&writer_waiting))
      sched_yield();
    for (int i = 0; i < 100; i++) {
      pthread_t r;
      PT(pthread_create(&r, NULL, one_reader, NULL));
      PT(pthread_join(r, NULL));
    }
    printf("lecteurs passes devant redacteur=%d redacteur termine=%d\n",
           atomic_load(&active_readers), atomic_load(&writer_done));
    if (atomic_load(&writer_done))
      return 1;
    read_leave();
    PT(pthread_join(w, NULL));
    puts("Redacteur libere apres depart du dernier lecteur.");
  } else {
    pthread_t ids[10];
    double t = now();
    for (int i = 0; i < 10; i++)
      PT(pthread_create(&ids[i], NULL, load, (void *)(intptr_t)i));
    for (int i = 0; i < 10; i++)
      PT(pthread_join(ids[i], NULL));
    double dt = now() - t;
    printf("politique=%s lectures=90000 ecritures=%" PRIu64
           " secondes=%.6f debit=%.2f\n",
           fair ? "tourniquet" : "priorite_lecteurs", value, dt, 100000 / dt);
    if (value != 10000)
      return 1;
  }
  SYS(sem_destroy(&room));
  SYS(sem_destroy(&turn));
  PT(pthread_mutex_destroy(&readers_lock));
  return 0;
}
