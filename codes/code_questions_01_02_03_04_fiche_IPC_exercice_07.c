/* FICHE : TP_IPC_INUCASTY_GI3 - Exercice 07, questions 1 à 4.
 * Adama Abanda Brahim Arthur - Matricule 24p1084.
 * Les questions théoriques sont traitées dans document/rapport.tex.
 * Le tableau de correspondance du README donne les commandes par question.
 * Ce fichier conserve les commentaires français de l'implémentation testée.
 */
#include "common.h"
typedef struct {
  volatile int nouveau;
  char texte[256];
  sem_t pret, lu;
} message_t;
int main(int argc, char **argv) {
  if (argc < 4) {
    fprintf(stderr, "usage: ex07 serveur|client actif|sem /nom [texte]\n");
    return 2;
  }
  int server = !strcmp(argv[1], "serveur"), active = !strcmp(argv[2], "actif");
  int fd =
      shm_open(argv[3], server ? (O_CREAT | O_EXCL | O_RDWR) : O_RDWR, 0600);
  SYS(fd);
  if (server)
    SYS(ftruncate(fd, sizeof(message_t)));
  message_t *m =
      mmap(NULL, sizeof *m, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
  if (m == MAP_FAILED) {
    perror("mmap");
    return 1;
  }
  SYS(close(fd));
  if (server) {
    m->nouveau = 0;
    SYS(sem_init(&m->pret, 1, 0));
    SYS(sem_init(&m->lu, 1, 0));
    puts("PRET");
    fflush(stdout);
    double wall = now();
    clock_t cpu = clock();
    /* Version active volontairement incorrecte comme synchronisation C :
       volatile évite seulement la suppression de la boucle par gcc. */
    if (active)
      while (!m->nouveau) {
      }
    else
      swait(&m->pret);
    printf("message=%s temps=%.6f cpu=%.6f\n", m->texte, now() - wall,
           (double)(clock() - cpu) / CLOCKS_PER_SEC);
    SYS(sem_post(&m->lu));
    /* Le client a terminé son sem_wait avant de détruire les sémaphores :
       le lanceur attend le client, puis autorise ce nettoyage par stdin. */
    if (getchar() == EOF && ferror(stdin)) {
      perror("getchar");
      return 1;
    }
    SYS(sem_destroy(&m->pret));
    SYS(sem_destroy(&m->lu));
    SYS(shm_unlink(argv[3]));
  } else {
    snprintf(m->texte, sizeof m->texte, "%s", argc > 4 ? argv[4] : "Bonjour");
    if (active)
      m->nouveau = 1;
    else
      SYS(sem_post(&m->pret));
    swait(&m->lu);
  }
  SYS(munmap(m, sizeof *m));
  return 0;
}
