// Schlauchwechsel: Vorwarnung, Texte, Hinweisfenster (Aufruf wie logik_test.cpp)
#include <cassert>
#include <cstring>
#include "schlauchwechsel.h"
using namespace schlauch;
int main() {
  int t, v;
  assert(lesen(packen(365, 20), t, v) && t == 365 && v == 20);
  assert(!lesen(packen(90, 9), t, v) && !lesen(NAN, t, v) && !lesen(0, t, v));
  const float seit[4] = {75, 76, 95, -1};
  setzen(true, packen(90, 14), seit);
  assert(!stand.faellig(0) && stand.faellig(1) && stand.faellig(2) && !stand.faellig(3));   // 15, 14, -5 Tage, unbekannt
  char s[96];
  zeile(s, sizeof(s), 1); assert(!strcmp(s, "vor 76 Tagen, noch 14 Tage"));
  zeile(s, sizeof(s), 2); assert(!strcmp(s, "vor 95 Tagen, 5 Tage überfällig"));
  zeile(s, sizeof(s), 3); assert(!strcmp(s, "Datum unbekannt"));
  hinweis_kurz(s, sizeof(s)); assert(!strcmp(s, "Kanal 2, 3: 5 Tage überfällig"));
  assert(offen(100)); weg_tag = 100; assert(!offen(100) && offen(101));
  start(); assert(!geaendert()); tage_w = 95; assert(geaendert());
  setzen(false, packen(90, 14), seit); assert(!stand.hinweis() && !geaendert());   // ohne Pumpe kein Fenster
  const float neu[4] = {0, 0, 0, 0};
  setzen(true, packen(30, 20), neu); assert(!stand.hinweis());
  puts("Schlauchwechsel: alles richtig");
}
