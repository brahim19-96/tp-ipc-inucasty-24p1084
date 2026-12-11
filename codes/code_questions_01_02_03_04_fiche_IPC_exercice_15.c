/* FICHE : TP_IPC_INUCASTY_GI3 - Exercice 15, questions 1 à 4.
 * Adama Abanda Brahim Arthur - Matricule 24p1084.
 * Les questions théoriques sont traitées dans document/rapport.tex.
 * Le tableau de correspondance du README donne les commandes par question.
 * Ce fichier conserve les commentaires français de l'implémentation testée.
 */
#include "common.h"
#include <mqueue.h>
#include <poll.h>
#include <stdatomic.h>
#include <sys/socket.h>
enum { MAXCLIENT = 16, SLOTS = 32, MAXPAYLOAD = 4096 };
typedef struct {
  uint32_t client, seq, length;
  uint64_t sent_ns;
  unsigned char text[MAXPAYLOAD];
} record;
typedef struct {
  pthread_mutex_t mutex;
  sem_t notify;
  uint64_t head, tail;
  record q[SLOTS];
  _Atomic int stop;
  _Atomic uint64_t sent[MAXCLIENT];
} channel;
static channel *ch;
static volatile sig_atomic_t terminating;
static void onterm(int sig) {
  (void)sig;
  terminating = 1;
}
static uint64_t ns(void) {
  struct timespec t;
  SYS(clock_gettime(CLOCK_MONOTONIC, &t));
  return (uint64_t)t.tv_sec * 1000000000ULL + (uint64_t)t.tv_nsec;
}
static void nap(void) {
  struct timespec t = {0, 100000};
  while (nanosleep(&t, &t) && errno == EINTR) {
  }
}
static void lock_channel(void) {
  int e = pthread_mutex_lock(&ch->mutex);
  if (e == EOWNERDEAD) { /* head est publié seulement après la copie entière ;
une écriture abandonnée dans la case non publiée sera écrasée au prochain
enqueue. */
    PT(pthread_mutex_consistent(&ch->mutex));
  } else
    PT(e);
}
static void enqueue(record *m) {
  for (;;) {
    lock_channel();
    if (ch->head - ch->tail < SLOTS) {
      ch->q[ch->head % SLOTS] = *m;
      ch->head++;
      PT(pthread_mutex_unlock(&ch->mutex));
      SYS(sem_post(&ch->notify));
      return;
    }
    PT(pthread_mutex_unlock(&ch->mutex));
    nap();
  }
}
static int dequeue(record *m) {
  lock_channel();
  int have = ch->head != ch->tail;
  if (have) {
    *m = ch->q[ch->tail % SLOTS];
    ch->tail++;
  }
  PT(pthread_mutex_unlock(&ch->mutex));
  return have;
}
static int compare(const void *a, const void *b) {
  double x = *(const double *)a, y = *(const double *)b;
  return (x > y) - (x < y);
}
int main(int argc, char **argv) {
  if (argc < 7) {
    fprintf(stderr, "usage: ex15 fifo|unix|mq|shm clients taille messages "
                    "dossier normal|crash|term\n");
    return 2;
  }
  const char *mode = argv[1], *dir = argv[5], *test = argv[6];
  int clients = atoi(argv[2]), size = atoi(argv[3]), messages = atoi(argv[4]);
  if (clients < 1 || clients > MAXCLIENT || (size != 64 && size != 4096) ||
      messages < 2 || messages > 100000)
    return 2;
  int fifo = !strcmp(mode, "fifo"), unixmode = !strcmp(mode, "unix"),
      mqmode = !strcmp(mode, "mq"), shmmode = !strcmp(mode, "shm");
  if (!(fifo || unixmode || mqmode || shmmode))
    return 2;
  SYS(mkdir(dir,
            0700)); /* Un dossier neuf évite d'écraser un ancien journal. */
  char logname[512];
  snprintf(logname, sizeof logname, "%s/journal.log", dir);
  FILE *log = fopen(logname, "wx");
  if (!log) {
    perror("journal");
    return 1;
  }
  struct sigaction sa = {0};
  sa.sa_handler = onterm;
  SYS(sigemptyset(&sa.sa_mask));
  SYS(sigaction(SIGTERM, &sa, NULL));
  SYS(signal(SIGPIPE, SIG_IGN) == SIG_ERR ? -1 : 0);
  ch = shared(sizeof *ch);
  memset(ch, 0, sizeof *ch);
  atomic_init(&ch->stop, 0);
  if (!atomic_is_lock_free(&ch->stop))
    return 77;
  for (int i = 0; i < MAXCLIENT; i++)
    atomic_init(&ch->sent[i], 0);
  pthread_mutexattr_t attr;
  PT(pthread_mutexattr_init(&attr));
  PT(pthread_mutexattr_setpshared(&attr, PTHREAD_PROCESS_SHARED));
  PT(pthread_mutexattr_setrobust(&attr, PTHREAD_MUTEX_ROBUST));
  PT(pthread_mutex_init(&ch->mutex, &attr));
  PT(pthread_mutexattr_destroy(&attr));
  SYS(sem_init(&ch->notify, 1, 0));
  int rd[MAXCLIENT], wr[MAXCLIENT];
  char paths[MAXCLIENT][512];
  size_t frame = offsetof(record, text) + (size_t)size;
  for (int i = 0; i < clients; i++) {
    rd[i] = wr[i] = -1;
    if (fifo) {
      snprintf(paths[i], sizeof paths[i], "%s/client_%d.fifo", dir, i);
      SYS(mkfifo(paths[i], 0600)); /* Lecteur d'abord : open écrivain ne bloque
                                      pas au démarrage. */
      rd[i] = open(paths[i], O_RDONLY | O_NONBLOCK);
      SYS(rd[i]);
      wr[i] = open(paths[i], O_WRONLY);
      SYS(wr[i]);
    }
    if (unixmode) {
      int f[2];
      SYS(socketpair(AF_UNIX, SOCK_STREAM, 0, f));
      rd[i] = f[0];
      wr[i] = f[1];
      SYS(fcntl(rd[i], F_SETFL, O_NONBLOCK));
    }
  }
  char mqname[80];
  snprintf(mqname, sizeof mqname, "/ipc_24p1084_log_%ld", (long)getpid());
  mqd_t mq = (mqd_t)-1;
  if (mqmode) {
    struct mq_attr a = {.mq_maxmsg = 10, .mq_msgsize = sizeof(record)};
    mq = mq_open(mqname, O_CREAT | O_EXCL | O_RDWR | O_NONBLOCK, 0600, &a);
    if (mq == (mqd_t)-1) {
      perror("mq_open");
      return 1;
    } /* Nom supprimé immédiatement, descripteurs hérités après fork. */
    SYS(mq_unlink(mqname));
  }
  pid_t children[MAXCLIENT];
  int alive[MAXCLIENT];
  double start = now();
  for (int id = 0; id < clients; id++) {
    children[id] = fork();
    SYS(children[id]);
    if (!children[id]) {
      for (int j = 0; j < clients; j++) {
        if (rd[j] >= 0)
          SYS(close(rd[j]));
        if (j != id && wr[j] >= 0)
          SYS(close(wr[j]));
      }
      for (int seq = 0; seq < messages && !atomic_load(&ch->stop); seq++) {
        /* Le test tue le client entre deux messages validement transmis.
           Un flux tronqué accidentel est aussi détecté par le collecteur. */
        if (!strcmp(test, "crash") && id == 0 && seq == messages / 2) {
          if (shmmode) {
            lock_channel();
            /* Ne jamais toucher une case encore publiée quand la file est
               pleine. La mort verrou pris reste testée dans les deux cas. */
            if (ch->head - ch->tail < SLOTS)
              ch->q[ch->head % SLOTS].length = 123;
          }
          if (fifo || unixmode) {
            record fragment = {0};
            sendall(
                wr[id], &fragment,
                7); /* Trame volontairement tronquée, isolée dans ce canal. */
          }
          SYS(kill(getpid(), SIGKILL));
        }
        record m = {0};
        m.client = (uint32_t)id;
        m.seq = (uint32_t)seq;
        m.length = (uint32_t)size;
        memset(m.text, 'A' + id, (size_t)size);
        m.sent_ns = ns();
        if (fifo || unixmode)
          sendall(wr[id], &m, frame);
        if (mqmode) {
          while (mq_send(mq, (char *)&m, frame, 0)) {
            if (errno == EAGAIN || errno == EINTR) {
              nap();
              continue;
            }
            perror("mq_send");
            _exit(1);
          }
        }
        if (shmmode)
          enqueue(&m);
        atomic_fetch_add(&ch->sent[id], 1);
      }
      if (wr[id] >= 0)
        SYS(close(wr[id]));
      if (mqmode)
        SYS(mq_close(mq));
      _exit(0);
    }
    alive[id] = 1;
  }
  for (int i = 0; i < clients; i++)
    if (wr[i] >= 0)
      SYS(close(wr[i]));
  size_t capacity = (size_t)clients * (size_t)messages, total = 0;
  unsigned char *seen = calloc(capacity, 1);
  double *lat = malloc(capacity * sizeof *lat);
  if (!seen || !lat) {
    perror("allocation");
    return 1;
  }
  unsigned char partial[MAXCLIENT][sizeof(record)];
  size_t used[MAXCLIENT] = {0};
  int remaining = clients, empty = 0, signalled = 0, errors = 0, crashes = 0;
  for (;;) {
    /* SIGTERM signifie : arrêter la production, garder tous les transports
       ouverts et vider les messages déjà acceptés avant de fermer. */
    if (!strcmp(test, "term") && !signalled && total >= (size_t)clients * 2) {
      SYS(kill(getpid(), SIGTERM));
      signalled = 1;
    }
    if (terminating)
      atomic_store(&ch->stop, 1);
    for (int i = 0; i < clients; i++)
      if (alive[i]) {
        int st;
        pid_t p = waitpid(children[i], &st, WNOHANG);
        SYS(p);
        if (p) {
          alive[i] = 0;
          remaining--;
          if (WIFSIGNALED(st) && WTERMSIG(st) == SIGKILL && i == 0 &&
              !strcmp(test, "crash"))
            crashes++;
          else if (!WIFEXITED(st) || WEXITSTATUS(st))
            errors++;
        }
      }
    int got = 0;
    record m;
    if (shmmode)
      got = dequeue(&m);
    else if (mqmode) {
      ssize_t n = mq_receive(mq, (char *)&m, sizeof m, NULL);
      if (n >= 0) {
        got = 1;
        if ((size_t)n != frame)
          errors++;
      } else if (errno != EAGAIN && errno != EINTR) {
        perror("mq_receive");
        errors++;
        break;
      }
    } else
      for (int i = 0; i < clients; i++) {
        ssize_t n = read(rd[i], partial[i] + used[i], frame - used[i]);
        if (n < 0 && errno != EAGAIN && errno != EINTR) {
          perror("read transport");
          errors++;
        }
        if (n > 0)
          used[i] += (size_t)n;
        if (used[i] == frame) {
          memset(&m, 0, sizeof m);
          memcpy(&m, partial[i], frame);
          used[i] = 0;
          got = 1;
          break;
        }
      }
    if (got) {
      empty = 0;
      uint64_t received = ns();
      if (m.client >= (uint32_t)clients || m.seq >= (uint32_t)messages ||
          m.length != (uint32_t)size || total >= capacity) {
        errors++;
        continue;
      }
      size_t key = (size_t)m.client * (size_t)messages + m.seq;
      if (seen[key]++)
        errors++;
      for (int k = 0; k < size; k++)
        if (m.text[k] != (unsigned char)('A' + m.client)) {
          errors++;
          break;
        }
      lat[total++] = (double)(received - m.sent_ns) / 1000.;
      struct timespec rt;
      SYS(clock_gettime(CLOCK_REALTIME, &rt));
      if (fprintf(log, "%lld.%09ld client=%u seq=%u ", (long long)rt.tv_sec,
                  rt.tv_nsec, m.client, m.seq) < 0 ||
          fwrite(m.text, 1, (size_t)size, log) != (size_t)size ||
          fputc('\n', log) == EOF) {
        perror("journal write");
        errors++;
        break;
      }
    } else {
      /* Après waitpid de TOUS les clients, aucun futur enqueue n'est
         possible. Deux tours vides suffisent à constater le drainage. */
      if (!remaining && ++empty == 2)
        break;
      if (shmmode) {
        struct timespec limit;
        SYS(clock_gettime(CLOCK_REALTIME, &limit));
        limit.tv_nsec += 1000000;
        if (limit.tv_nsec >= 1000000000) {
          limit.tv_sec++;
          limit.tv_nsec -= 1000000000;
        }
        if (sem_timedwait(&ch->notify, &limit) && errno != ETIMEDOUT &&
            errno != EINTR) {
          perror("sem_timedwait");
          errors++;
          break;
        }
      } else
        nap();
    }
  }
  double elapsed = now() - start;
  /* Les numéros de chaque client doivent être un préfixe contigu : même en
     arrêt anticipé, une lacune révèle une perte ou un réordonnancement. */
  uint64_t sent_total = 0;
  for (int i = 0; i < clients; i++) {
    int gap = 0;
    for (int j = 0; j < messages; j++) {
      if (!seen[(size_t)i * messages + j])
        gap = 1;
      else if (gap)
        errors++;
    }
    if (used[i]) {
      fprintf(stderr, "flux client %d tronque : %zu octets rejetes\n", i,
              used[i]);
      if (strcmp(test, "crash") || i != 0)
        errors++;
    }
    sent_total += atomic_load(&ch->sent[i]);
  }
  if (total != sent_total) {
    fprintf(stderr, "perte : emis=%" PRIu64 " recus=%zu\n", sent_total, total);
    errors++;
  }
  size_t expected = capacity;
  if (!strcmp(test, "crash"))
    expected -= (size_t)(messages - messages / 2);
  if (strcmp(test, "term") && total != expected)
    errors++;
  if (!strcmp(test, "crash") && crashes != 1)
    errors++;
  qsort(lat, total, sizeof *lat, compare);
  double median = total ? lat[(total - 1) / 2] : 0,
         p99 = total ? lat[((total - 1) * 99) / 100] : 0;
  if (fflush(log) || fsync(fileno(log)) || fclose(log)) {
    perror("flush journal");
    errors++;
  }
  if (mqmode)
    SYS(mq_close(mq));
  for (int i = 0; i < clients; i++) {
    if (rd[i] >= 0)
      SYS(close(rd[i]));
    if (fifo)
      SYS(unlink(paths[i]));
  }
  SYS(sem_destroy(&ch->notify));
  PT(pthread_mutex_destroy(&ch->mutex));
  SYS(munmap(ch, sizeof *ch));
  free(seen);
  free(lat);
  printf("%s,%d,%d,%s,%zu,%.6f,%.2f,%.3f,%.3f,%d\n", mode, clients, size, test,
         total, elapsed, total / elapsed, median, p99, errors);
  return errors ? 1 : 0;
}
