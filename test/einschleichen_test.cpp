// Prüft Einschleichen: Rampe, Neustart, Übertragung (ohne Hardware).
// Visual Studio: cl /std:c++20 /EHsc /utf-8 /I include /I test\stub test\einschleichen_test.cpp && einschleichen_test.exe
#undef NDEBUG
#include <cassert>
#include <cstdio>
#include <cstring>
#include "dosierung.h"
#include "einschleichen.h"
using namespace dosierung;
namespace ein = einschleichen;

int main() {
  float menge = 15.0f, von = 0.0f, ziel = -1.0f; int start = 0;
  Kanal c{}; c.tagesmenge = &menge; c.r_von = &von; c.r_ziel = &ziel; c.r_start = &start;
  const int h = 20800;
  auto m = [&](int tag, int tage = 7) { return rampe_menge(menge, von, ziel, start, tag, tage, 20.0f); };

  assert(m(h) == 15.0f && start == 0);                    // erster Lauf: ohne Rampe
  assert(!rampe_neu(c, h, 0) && !rampe_neu(c, 0, 7));     // aus bzw. keine Uhrzeit
  assert(m(h) == 15.0f);
  assert(rampe_neu(c, h, 7));
  float alt = 0.0f;
  for (int d = 0; d < 7; d++) {
    const float x = m(h + d);
    assert(fabsf(x - 15.0f * (d + 1) / 7.0f) < 0.001f && x > alt && x <= 15.0f);
    assert(rampe_tag(c, h + d) == d + 1);
    alt = x;
  }
  assert(m(h + 7) == 15.0f && start == 0);                // fertig
  assert(rampe_neu(c, h + 10, 7)); m(h + 12);
  assert(rampe_neu(c, h + 12, 7) && fabsf(m(h + 12) - 15.0f / 7.0f) < 0.001f);   // mitten drin von vorne
  assert(m(h + 12, 0) == 15.0f && start == 0);            // Dauer 0 = aus: sofort voll
  menge = 0.0f; assert(!rampe_neu(c, h, 7));

  int t, s;
  for (int a = 0; a <= 30; a++) for (int b = 5; b <= 100; b += 5) assert(ein::lesen(ein::packen(a, b), t, s) && t == a && s == b);
  assert(!ein::lesen(NAN, t, s) && !ein::lesen(7000, t, s) && !ein::lesen(31020, t, s) && !ein::lesen(-1, t, s));
  assert(ein::tage_ok(-1) == 0 && ein::tage_ok(31) == 30 && ein::schwelle_ok(0) == 5 && ein::schwelle_ok(105) == 100);
  char z[64];
  ein::zeile(z, sizeof(z), true, 15, 6.43f, 3, 7); assert(!strcmp(z, "Tag 3 von 7: 6,4 von 15,0 ml"));
  ein::zeile(z, sizeof(z), true, NAN, NAN, NAN, NAN); assert(!strcmp(z, "nicht verbunden"));
  puts("Einschleichen: alles richtig");
}
