// Drehrichtung je Kanal, gemeinsam für beide Displays. Die Pumpe meldet alle
// vier Kanäle als Bitmaske (richtung_s, Bit 0 = Kanal 1, 1 = umgekehrt).
#pragma once
#include <cmath>

namespace drehrichtung {

// k = 0..3. -1 = unbekannt (Pumpe nicht verbunden oder mit alter Firmware, die Art 17 nicht kennt)
inline int lesen(bool verbunden, float maske, int k) {
  if (!verbunden || std::isnan(maske)) return -1;
  return ((int) maske >> k) & 1;
}
inline const char *text(int r) {
  return r < 0 ? "Drehrichtung: unbekannt" : r ? "Drehrichtung: umgekehrt" : "Drehrichtung: normal";
}

inline int ziel = 0;   // Rückfrage: neue Richtung, 0 = normal, 1 = umgekehrt

}  // namespace drehrichtung
