// Urlaubsmodus: Texte und Restmengen-Prüfung für beide Displays.
//
// Vor dem Start prüft das Display, ob die Restmengen der Flaschen bis zum
// Ende reichen: Bedarf = Tagesmenge × Urlaub-Prozent × Tage. Die Prüfung
// warnt nur, sie verhindert den Urlaub nicht (die Restmenge ist eine Schätzung).

#pragma once

#include <cmath>
#include <cstdio>
#include <string>
#include "datum.h"

namespace urlaub {

// Restmengen prüfen. Liefert einen Text ("Alle Flaschen reichen." oder
// "Reicht nicht: K2 (12 Tage)") und true, wenn alles reicht.
inline bool restmengen(const float rest[4], const float menge[4], const bool aktiv[4], float pct, int tage,
                       char *t, size_t n) {
  std::string knapp;
  bool unbekannt = false;
  for (int k = 0; k < 4; k++) {
    if (!aktiv[k] || std::isnan(menge[k]) || menge[k] <= 0.0f || pct <= 0.0f) continue;
    if (std::isnan(rest[k]) || rest[k] < 0.0f) { unbekannt = true; continue; }
    const float pro_tag = menge[k] * pct / 100.0f;
    if (rest[k] < pro_tag * (float) tage) {
      char b[32];
      snprintf(b, sizeof(b), "%sK%d (%d Tage)", knapp.empty() ? "" : ", ", k + 1, (int) floorf(rest[k] / pro_tag));
      knapp += b;
    }
  }
  if (!knapp.empty()) {
    snprintf(t, n, "Flasche reicht nicht bis zum Ende: %s", knapp.c_str());
    return false;
  }
  snprintf(t, n, unbekannt ? "Flaschen reichen (Restmenge nicht bei allen Kanälen bekannt)." : "Alle Flaschen reichen bis zum Ende.");
  return true;
}

// Statuszeile: "Urlaub bis 28.12.2026: Dosierung 50 %, Licht 70 %" bzw.
// "Urlaub: aus". bis_p/bis_l = letzter Tag laut Pumpe bzw. Licht (0 = aus).
inline bool status(char *t, size_t n, bool pv, bool lv, float bis_p, float pct_p, float bis_l, float pct_l) {
  const bool an_p = pv && !std::isnan(bis_p) && bis_p > 0.0f;
  const bool an_l = lv && !std::isnan(bis_l) && bis_l > 0.0f;
  if (!an_p && !an_l) {
    snprintf(t, n, "Urlaub: aus%s", (!pv || !lv) ? (!pv && !lv ? " (Pumpe und Licht nicht verbunden)"
                                                                 : (!pv ? " (Pumpe nicht verbunden)" : " (Licht nicht verbunden)"))
                                                 : "");
    return false;
  }
  char d[16];
  datum::text((int32_t) (an_p ? bis_p : bis_l), d, sizeof(d));
  char a[24] = "", b[24] = "";
  if (an_p) snprintf(a, sizeof(a), "Dosierung %.0f %%", pct_p);
  if (an_l) snprintf(b, sizeof(b), "Licht %.0f %%", pct_l);
  snprintf(t, n, "Urlaub bis %s: %s%s%s", d, a, (an_p && an_l) ? ", " : "", b);
  return true;
}

}  // namespace urlaub
