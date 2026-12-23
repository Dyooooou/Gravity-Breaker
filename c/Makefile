CC = gcc
CFLAGS = -std=c99 -Wall -Wextra -O2
LIBS = -lraylib -lopengl32 -lgdi32 -lwinmm
HEADERS = game.h content.h numeric.h
all: GravityBreaker.exe

GravityBreaker.exe: main.c art.h ui.h $(HEADERS)
	$(CC) $(CFLAGS) main.c -o $@ -mwindows $(LIBS)

test: test_numeric.exe test_game.exe
	./test_numeric.exe
	./test_game.exe

test_numeric.exe: test_numeric.c numeric.h
	$(CC) $(CFLAGS) $< -o $@ -lm

test_game.exe: test_game.c $(HEADERS)
	$(CC) $(CFLAGS) $< -o $@ -lm

run: all
	./GravityBreaker.exe

.PHONY: all test run
