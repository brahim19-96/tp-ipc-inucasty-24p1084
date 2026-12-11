CC = gcc
CFLAGS = -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror -pthread
CPPFLAGS = -Icodes/commun
LDLIBS = -pthread -lrt
PROGRAMS = ex01 ex02 ex03 ex04 ex05 ex06 ex07 ex08 ex09 ex10 ex11 ex12 ex13 ex14 ex15 ex04_06_08
all: $(addprefix bin/,$(PROGRAMS))
bin/ex01: codes/exercice_01.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex02: codes/exercice_02.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex03: codes/exercice_03.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex04: codes/exercice_04.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex05: codes/exercice_05.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex06: codes/exercice_06.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex07: codes/exercice_07.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex08: codes/exercice_08.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex09: codes/exercice_09.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex10: codes/exercice_10.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex11: codes/exercice_11.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex12: codes/exercice_12.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex13: codes/exercice_13.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex14: codes/exercice_14.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex15: codes/exercice_15.c codes/commun/fonctions.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex04_06_08: bin/ex04
	cp bin/ex04 $@
.PHONY: all
