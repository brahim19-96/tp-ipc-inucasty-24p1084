CC = gcc
CFLAGS = -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror -pthread
CPPFLAGS = -Icodes/commun
LDLIBS = -pthread -lrt
PROGRAMS = ex01 ex02 ex03 ex04 ex05 ex06 ex07 ex08 ex09 ex10 ex11 ex12 ex13 ex14 ex15 ex04_06_08
all: $(addprefix bin/,$(PROGRAMS))
bin/ex01: codes/code_questions_01_02_03_04_fiche_IPC_exercice_01.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex02: codes/code_questions_01_02_03_fiche_IPC_exercice_02.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex03: codes/code_questions_01_02_03_fiche_IPC_exercice_03.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex04: codes/code_questions_01_02_03_fiche_IPC_exercice_04.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex05: codes/code_questions_01_02_03_04_fiche_IPC_exercice_05.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex06: codes/code_questions_01_02_03_fiche_IPC_exercice_06.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex07: codes/code_questions_01_02_03_04_fiche_IPC_exercice_07.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex08: codes/code_questions_01_02_03_fiche_IPC_exercice_08.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex09: codes/code_questions_01_02_03_fiche_IPC_exercice_09.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex10: codes/code_questions_01_02_03_04_fiche_IPC_exercice_10.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex11: codes/code_questions_01_02_03_04_fiche_IPC_exercice_11.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex12: codes/code_questions_01_02_03_04_fiche_IPC_exercice_12.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex13: codes/code_questions_01_02_03_04_fiche_IPC_exercice_13.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex14: codes/code_questions_01_02_03_04_fiche_IPC_exercice_14.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex15: codes/code_questions_01_02_03_04_fiche_IPC_exercice_15.c codes/commun/common.h
	@mkdir -p bin
	$(CC) $(CPPFLAGS) $(CFLAGS) $< -o $@ $(LDLIBS)
bin/ex04_06_08: bin/ex04
	cp bin/ex04 $@
.PHONY: all
