/* FICHE : TP_IPC_INUCASTY_GI3 - Exercice 05, questions 1 à 4.
 * Adama Abanda Brahim Arthur - Matricule 24p1084.
 * Les questions théoriques sont traitées dans document/rapport.tex.
 * Le tableau de correspondance du README donne les commandes par question.
 * Ce fichier conserve les commentaires français de l'implémentation testée.
 */
#include "common.h"
#include <poll.h>
/* Deux exécutables peuvent partager cette source : le rôle est un argument.
   Les chemins sont fournis par le lanceur, pour ne jamais supprimer le FIFO
   d'un autre étudiant. Le lanceur assure leur suppression en sortie. */
static int openfifo(const char *path, int flags) {
  int fd;
  do {
    fd = open(path, flags);
  } while (fd < 0 && errno == EINTR);
  if (fd < 0) {
    perror("open FIFO");
    exit(1);
  }
  return fd;
}
int main(int argc, char **argv) {
  if (argc < 3) {
    fprintf(
        stderr,
        "usage: %s creer|emetteur|recepteur|nonblock|duplex chemin [sortie]\n",
        argv[0]);
    return 2;
  }
  if (!strcmp(argv[1], "creer")) {
    SYS(mkfifo(argv[2], 0600));
    return 0;
  }
  if (!strcmp(argv[1], "nonblock")) {
    int fd = open(argv[2], O_WRONLY | O_NONBLOCK);
    if (fd < 0 && errno == ENXIO) {
      puts("ENXIO : aucun lecteur, pas de blocage.");
      return 0;
    }
    SYS(fd);
    SYS(close(fd));
    return 1;
  }
  char line[1024];
  if (!strcmp(argv[1], "emetteur")) {
    int fd = openfifo(argv[2], O_WRONLY);
    while (fgets(line, sizeof line, stdin))
      sendall(fd, line, strlen(line));
    if (ferror(stdin)) {
      perror("stdin");
      return 1;
    }
    SYS(close(fd));
    return 0;
  }
  if (!strcmp(argv[1], "recepteur")) {
    int fd = openfifo(argv[2], O_RDONLY);
    ssize_t n;
    while ((n = read(fd, line, sizeof line)) != 0) {
      if (n < 0 && errno == EINTR)
        continue;
      SYS(n);
      sendall(1, line, (size_t)n);
    }
    SYS(close(fd));
    return 0;
  }
  if (strcmp(argv[1], "duplex") || argc != 4)
    return 2;
  /* Chaque pair ouvre sa lecture non bloquante AVANT son écriture ; open
     écrivain attend que l'autre pair soit lancé. poll multiplexe le clavier
     et le FIFO, sans créer de thread qui survivrait à quit. */
  int in = openfifo(argv[2], O_RDONLY | O_NONBLOCK),
      out = openfifo(argv[3], O_WRONLY);
  struct pollfd fds[2] = {{STDIN_FILENO, POLLIN, 0}, {in, POLLIN, 0}};
  for (;;) {
    int rc;
    do {
      rc = poll(fds, 2, -1);
    } while (rc < 0 && errno == EINTR);
    SYS(rc);
    if (fds[0].revents & (POLLIN | POLLHUP)) {
      if (!fgets(line, sizeof line, stdin)) {
        sendall(out, "quit\n", 5);
        break;
      }
      sendall(out, line, strlen(line));
      if (!strcmp(line, "quit\n"))
        break;
    }
    if (fds[1].revents & POLLIN) {
      ssize_t n = read(in, line, sizeof line - 1);
      if (n < 0 && errno == EAGAIN)
        continue;
      SYS(n);
      if (n > 0) {
        line[n] = 0;
        sendall(1, line, (size_t)n);
        if (strstr(line, "quit\n"))
          break;
      }
    }
  }
  SYS(close(in));
  SYS(close(out));
  return 0;
}
