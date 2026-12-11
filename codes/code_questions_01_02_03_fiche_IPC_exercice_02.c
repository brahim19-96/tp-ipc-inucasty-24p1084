/* FICHE : TP_IPC_INUCASTY_GI3 - Exercice 02, questions 1 à 3.
 * Adama Abanda Brahim Arthur - Matricule 24p1084.
 * Les questions théoriques sont traitées dans document/rapport.tex.
 * Le tableau de correspondance du README donne les commandes par question.
 * Ce fichier conserve les commentaires français de l'implémentation testée.
 */
#include "common.h"
#include <ctype.h>
int main(int argc, char **argv) {
  int a[2], b[2];
  SYS(pipe(a));
  SYS(pipe(b));
  pid_t p = fork();
  SYS(p);
  if (!p) {
    SYS(close(a[1]));
    SYS(close(b[0]));
    char buf[256];
    ssize_t n;
    /* EOF est reçu quand TOUS les écrivains ont fermé le premier tube. */
    while ((n = read(a[0], buf, sizeof buf)) != 0) {
      if (n < 0) {
        if (errno == EINTR)
          continue;
        perror("read");
        _exit(1);
      }
      for (ssize_t i = 0; i < n; i++)
        buf[i] = (char)toupper((unsigned char)buf[i]);
      sendall(b[1], buf, (size_t)n);
    }
    SYS(close(a[0]));
    SYS(close(b[1]));
    _exit(0);
  }
  SYS(close(a[0]));
  SYS(close(b[1]));
  char buf[256];
  if (!fgets(buf, sizeof buf, stdin)) {
    if (ferror(stdin)) {
      perror("fgets");
      return 1;
    }
    buf[0] = 0;
  }
  sendall(a[1], buf, strlen(buf));
  if (argc > 1 && !strcmp(argv[1], "sans-fermeture")) {
    /* Démonstration : le fils attend EOF et le père attend la réponse/EOF. */
    fprintf(stderr,
            "Tube garde ouvert : blocage volontaire, utiliser timeout.\n");
  } else
    SYS(close(a[1]));
  ssize_t n;
  while ((n = read(b[0], buf, sizeof buf)) != 0) {
    if (n < 0) {
      if (errno == EINTR)
        continue;
      perror("read");
      return 1;
    }
    sendall(STDOUT_FILENO, buf, (size_t)n);
  }
  SYS(close(b[0]));
  reap(p);
  return 0;
}
