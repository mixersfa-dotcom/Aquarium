// Prüfsumme über Werte, die per ESP-NOW an ein anderes Gerät gehen.
//
// Ein Befehl besteht aus mehreren Werten und einem Zähler, der 1 s später
// steigt. Die Werte können in einem anderen Funkpaket stecken als der Zähler.
// Geht das Paket mit den Werten verloren, würde der Empfänger den Befehl mit
// den ALTEN Werten ausführen. Deshalb sendet das Display eine Prüfsumme über
// alle Werte und den Zähler. Passt sie nicht, wartet der Empfänger: Das
// Display wiederholt alles alle 5 s, bis alles vollständig angekommen ist.
//
// Eingebunden von allen vier Geräten.

#pragma once

#include <cmath>
#include <cstdint>
#include <cstring>
#include <initializer_list>

namespace pruefsumme {

// FNV-1a über die Bitmuster, auf 23 Bit gekürzt (passt genau in einen float).
// NAN (noch nie gesetzt) zählt als fester Wert.
inline float aus(const float *w, int n) {
  uint32_t h = 2166136261u;
  for (int i = 0; i < n; i++) {
    uint32_t b = 0x7FC00000u;
    if (!std::isnan(w[i])) std::memcpy(&b, &w[i], 4);
    for (int j = 0; j < 4; j++) { h ^= (b >> (8 * j)) & 0xFFu; h *= 16777619u; }
  }
  return (float) ((h ^ (h >> 23)) & 0x7FFFFFu);
}
inline float aus(std::initializer_list<float> w) { return aus(w.begin(), (int) w.size()); }

}  // namespace pruefsumme
