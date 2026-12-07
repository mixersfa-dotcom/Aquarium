// Kalendertage als fortlaufende Zahl (Tage seit 1970-01-01, Ortszeit).
//
// Gebraucht für Werte, die per ESP-NOW als Zahl übertragen werden (z. B. das
// Anbruchdatum einer Flasche) und für Programme, die in ganzen Tagen zählen
// (Eingewöhnung des Lichts). Eine Tageszahl passt genau in einen float,
// eine Unix-Zeit nicht.
//
// Eingebunden von Dosierpumpe, Lichtsteuerung und beiden Displays.

#pragma once

#include <cstdint>
#include <cstdio>

namespace datum {

// Jahr, Monat (1..12), Tag (1..31) -> Tage seit 1970-01-01 (H. Hinnant).
inline int32_t tag_nummer(int j, int m, int d) {
  j -= m <= 2;
  const int32_t era = (j >= 0 ? j : j - 399) / 400;
  const uint32_t yoe = (uint32_t) (j - era * 400);
  const uint32_t doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1;
  const uint32_t doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
  return era * 146097 + (int32_t) doe - 719468;
}

// Umkehrung: Tage seit 1970-01-01 -> Jahr, Monat, Tag.
inline void aus_nummer(int32_t z, int &j, int &m, int &d) {
  z += 719468;
  const int32_t era = (z >= 0 ? z : z - 146096) / 146097;
  const uint32_t doe = (uint32_t) (z - era * 146097);
  const uint32_t yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
  const uint32_t doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
  const uint32_t mp = (5 * doy + 2) / 153;
  d = (int) (doy - (153 * mp + 2) / 5 + 1);
  m = (int) (mp < 10 ? mp + 3 : mp - 9);
  j = (int) yoe + era * 400 + (m <= 2);
}

// "07.12.2026" (deutsches Datum). Bei z <= 0 "unbekannt".
inline void text(int32_t z, char *aus, size_t n) {
  if (z <= 0) { snprintf(aus, n, "unbekannt"); return; }
  int j, m, d;
  aus_nummer(z, j, m, d);
  snprintf(aus, n, "%02d.%02d.%04d", d, m, j);
}

}  // namespace datum
