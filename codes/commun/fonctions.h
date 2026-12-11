#ifndef COMMON_H
#define COMMON_H
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <pthread.h>
#include <sched.h>
#include <semaphore.h>
#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
/* Les fonctions pthread renvoient un code, contrairement aux appels POSIX. */
#define SYS(x)                                                                 \
  do {                                                                         \
    if ((x) == -1) {                                                           \
      perror(#x);                                                              \
      exit(EXIT_FAILURE);                                                      \
    }                                                                          \
  } while (0)
#define PT(x)                                                                  \
  do {                                                                         \
    int err_ = (x);                                                            \
    if (err_) {                                                                \
      errno = err_;                                                            \
      perror(#x);                                                              \
      exit(EXIT_FAILURE);                                                      \
    }                                                                          \
  } while (0)
static inline double now(void) {
  struct timespec t;
  SYS(clock_gettime(CLOCK_MONOTONIC, &t));
  return t.tv_sec + t.tv_nsec / 1e9;
}
static inline void swait(sem_t *s) {
  while (sem_wait(s)) {
    if (errno != EINTR) {
      perror("sem_wait");
      exit(1);
    }
  }
}
/* read/write peuvent être interrompus et ne transfèrent pas forcément tout. */
static inline void sendall(int fd, const void *p, size_t n) {
  const char *s = p;
  while (n) {
    ssize_t r = write(fd, s, n);
    if (r < 0 && errno == EINTR)
      continue;
    if (r <= 0) {
      perror("write");
      exit(1);
    }
    s += r;
    n -= (size_t)r;
  }
}
static inline size_t receive(int fd, void *p, size_t n) {
  char *s = p;
  size_t done = 0;
  while (done < n) {
    ssize_t r = read(fd, s + done, n - done);
    if (r < 0 && errno == EINTR)
      continue;
    if (r < 0) {
      perror("read");
      exit(1);
    }
    if (!r)
      break;
    done += (size_t)r;
  }
  return done;
}
static inline void reap(pid_t p) {
  int s;
  pid_t r;
  do {
    r = waitpid(p, &s, 0);
  } while (r < 0 && errno == EINTR);
  SYS(r);
  if (!WIFEXITED(s) || WEXITSTATUS(s)) {
    fprintf(stderr, "enfant en echec\n");
    exit(1);
  }
}
static inline void *shared(size_t n) {
  void *p =
      mmap(NULL, n, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
  if (p == MAP_FAILED) {
    perror("mmap");
    exit(1);
  }
  return p;
}
#endif
