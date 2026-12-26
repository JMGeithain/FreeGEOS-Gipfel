/* Laesst die Computergegner aus Gipfelglueck/gpregel.goh auf dem PC
 * gegeneinander spielen und zaehlt nach, ob dabei alles stimmt.
 *      gcc -O2 -w -o pruefe tools/pruefe_regel.c && ./pruefe 300
 * Copyright 2026 Johannes Moeller, Syhra - Apache License 2.0 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char byte; typedef unsigned short word; typedef short sword;
typedef unsigned int dword; typedef word Boolean;
#define TRUE 1
#define FALSE 0
#include "../Gipfelglueck/gpregel.goh"

static void fail(const char *s) { printf("FEHLER: %s\n", s); exit(1); }
static void check(void) {                   /* jede Karte genau einmal, Gruppen richtig */
    byte seen[NUM_CARDS] = {0}; int i, k, n = 0;
#define S(c) do { if (seen[c]++) fail("Karte doppelt"); n++; } while (0)
    for (i = 0; i < sGame.pileN; i++) S(sGame.pile[i]);
    for (i = 0; i < sGame.discN; i++) S(sGame.disc[i]);
    for (k = 0; k < sGame.num; k++) for (i = 0; i < sGame.handN[k]; i++) S(sGame.hand[k][i]);
    for (k = 0; k < NUM_MELDS; k++) { Meld *m = &sGame.meld[k]; int nat = 0;
        for (i = 0; i < m->n; i++) { byte c = m->card[i]; S(c); if (IS_SUN(c)) continue; nat++;
            if (IS_RAIN(c)) fail("Wolke in Gruppe");
            if (m->kind == G_SET && NUM(c) != m->key) fail("Zahl");
            if (m->kind == G_COL && COL(c) != m->key) fail("Farbe");
            if (m->kind == G_RUN && NUM(c) != m->lo + i) fail("Folge"); }
        if (m->n && !nat) fail("nur Sonnen");
        if (m->kind == G_RUN && (m->hi != m->lo + m->n - 1 || m->hi > 12 || m->lo < 1)) fail("Grenzen"); }
    if (n != NUM_CARDS) fail("Kartenzahl");
}
static long tries[10], done[10], turnsAll, roundsAll, maxT;
static int game(int np, const int *lv, int seed) {
    int p, t, i; memset(&sGame, 0, sizeof sGame); sGame.num = np; sSeed = seed; sGame.cur = Rnd(np);
    for (;;) {
        int start = sGame.round++ % np; DealCards(); roundsAll++; sGame.cur = start; check();
        for (p = 0; p < np; p++) tries[sGame.stage[p]]++;
        for (t = 0; ; t++) { p = sGame.cur; if (t > 4000) fail("Runde endet nicht");
            if (sGame.rain[p]) { sGame.rain[p] = 0; goto next; }
            if (WantsOpen(p, lv[p])) sGame.hand[p][sGame.handN[p]++] = sGame.disc[--sGame.discN];
            else if (RefillPile()) sGame.hand[p][sGame.handN[p]++] = sGame.pile[--sGame.pileN];
            if (CanLay(p) && !LayStage(p)) fail("Auslegen");
            if (sGame.laid[p]) for (i = 0; i < sGame.handN[p]; ) { word m = FindFit(sGame.hand[p][i]);
                if (m != NO_CARD) { AddToMeld(p, i, m, Rnd(2)); i = 0; } else i++; }
            check();
            if (sGame.handN[p]) { i = WorstCard(p, lv[p]); byte c = TakeOut(p, i); sGame.disc[sGame.discN++] = c;
                if (IS_RAIN(c)) { word r = RainTarget(p); if (r != NO_CARD) sGame.rain[r] = 1; } }
            check();
            if (!sGame.handN[p]) break;
        next: sGame.cur = (p + 1) % np; }
        turnsAll += t; if (t > maxT) maxT = t;
        for (p = 0; p < np; p++) done[sGame.stage[p]] += sGame.laid[p];
        ScoreRound(); for (p = 0; p < np; p++) if (sGame.stage[p] >= 10) { for (i = 0; i < np; i++) if (PlaceOf(i) == 1) return i; }
    }
}
int main(int argc, char **argv) {
    int games = argc > 1 ? atoi(argv[1]) : 200, np, l, g, i;
    for (np = 2; np <= 4; np++) for (l = 0; l < 3; l++) { int lv[4] = {l,l,l,l};
        turnsAll = roundsAll = maxT = 0; memset(tries, 0, sizeof tries); memset(done, 0, sizeof done);
        for (g = 0; g < games; g++) game(np, lv, g * 7919 + 1);
        printf("%d Spieler, Staerke %d: %.1f Runden je Spiel, %.1f Zuege je Runde und Spieler (laengste %ld)\n   geschafft in %%:", np, l,
               (double)roundsAll/games, (double)turnsAll/roundsAll/np, maxT);
        for (i = 0; i < 10; i++) printf(" %ld", done[i]*100/(tries[i]+!tries[i])); puts(""); }
    for (l = 1; l < 3; l++) { int win = 0; for (g = 0; g < games; g++) { int lv[4]; lv[g&1] = l; lv[!(g&1)] = l-1; win += game(2, lv, g*31337+5) == (g&1); }
        printf("Staerke %d schlaegt %d in %d von %d\n", l, l-1, win, games); }
    puts("Alles in Ordnung."); return 0;
}
