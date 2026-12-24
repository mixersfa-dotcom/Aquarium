// Standschutz: Zustand eines Kanals als eine Zahl für ESP-NOW (Pumpe -> Display).
//   Einer 0..1: eingeschaltet, 2er: letzter Ablauf abgebrochen, ab 4: Tage.

#pragma once

#include <algorithm>
#include <cmath>
#include <cstdio>
#include "datum.h"

namespace standschutz {

static const int TAGE_MIN = 1, TAGE_MAX = 60, TAGE_START = 7;

struct Zustand { bool bekannt = false, an = false, abbruch = false; int tage = TAGE_START; };

inline int tage_ok(float t) {
  return std::isnan(t) ? TAGE_START : std::max(TAGE_MIN, std::min(TAGE_MAX, (int) lroundf(t)));
}
inline float packen(bool an, bool abbruch, int tage) { return (float) (tage * 4 + (abbruch ? 2 : 0) + (an ? 1 : 0)); }
inline Zustand lesen(float v) {
  Zustand z;
  if (std::isnan(v) || v < 4.0f) return z;
  const int i = (int) lroundf(v);
  z.bekannt = true;
  z.an = i & 1;
  z.abbruch = i & 2;
  z.tage = tage_ok((float) (i / 4));
  return z;
}

// ---------------------------------------------------- Seite auf dem Display
inline int kanal = 1;            // 1..4
inline int tage_w = TAGE_START;  // eingestellte Standzeit
inline Zustand zustand;          // laut Pumpe, gefüllt von standschutz_lesen
inline float bewegt_tag = NAN;   // Tage seit 1970
inline void start(int k, const Zustand &z) { kanal = k; tage_w = z.tage; }
inline void tage_aendern(int r) { tage_w = std::max(TAGE_MIN, std::min(TAGE_MAX, tage_w + r)); }

inline void zustand_text(char *t, size_t n, bool verbunden, const Zustand &z) {
  if (!verbunden) snprintf(t, n, "Dosierpumpe nicht verbunden");
  else if (!z.bekannt) snprintf(t, n, "Zustand unbekannt");
  else if (z.an) snprintf(t, n, "Eingeschaltet, nach %d %s Stillstand", z.tage, z.tage == 1 ? "Tag" : "Tagen");
  else snprintf(t, n, "Ausgeschaltet");
}
inline void bewegt_text(char *t, size_t n, float tag) {
  char d[16];
  datum::text(std::isnan(tag) ? 0 : (int32_t) tag, d, sizeof(d));
  snprintf(t, n, "Letzte Bewegung: %s", d);
}

}  // namespace standschutz
