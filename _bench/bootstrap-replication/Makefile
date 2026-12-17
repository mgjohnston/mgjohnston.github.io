CC      ?= gcc
CFLAGS  ?= -O3 -march=native -Wall -Wextra -fopenmp
LDLIBS   = -lm

all: sim hl validate

sim: sim.c tests.c tests.h common.h
	$(CC) $(CFLAGS) -o $@ sim.c tests.c $(LDLIBS)

hl: hl.c tests.c tests.h common.h
	$(CC) $(CFLAGS) -o $@ hl.c tests.c $(LDLIBS)

validate: validate.c tests.c tests.h common.h
	$(CC) $(CFLAGS) -o $@ validate.c tests.c $(LDLIBS)

clean:
	rm -f sim hl validate dists.txt results*.csv cases.txt cases_c.txt

.PHONY: all clean
