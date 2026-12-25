// Signalstärke: WLAN (zum Router) und Funk (ESP-NOW direkt zwischen den Geräten).
// Gleiche Stufen und Farben auf beiden Displays, in der App: app/lib/stil.dart.

#pragma once

#include <cmath>
#include <cstdint>
#include <cstdio>

namespace empfang {

// Geglätteter Empfangspegel eines Partners. Nach 60 s ohne Paket unbekannt.
struct Pegel {
  float mittel = NAN;
  uint32_t zeit = 0;
  float dbm(uint32_t jetzt) const { return jetzt - zeit < 60000 ? mittel : NAN; }
  void neu(int rssi, uint32_t jetzt) {
    mittel = std::isnan(dbm(jetzt)) ? rssi : mittel + 0.2f * (rssi - mittel);
    zeit = jetzt;
  }
};

inline Pegel pumpe, licht;

// 3 = sehr gut, 2 = gut, 1 = schwach, 0 = keine Daten (NAN, 0 oder -127 = nicht verbunden)
inline int stufe(float dbm) {
  if (std::isnan(dbm) || dbm > -1.0f || dbm < -120.0f) return 0;
  const long r = std::lround(dbm);
  return r >= -60 ? 3 : (r >= -75 ? 2 : 1);
}

// Grün, Gelb, Orange, Grau. Kein Rot, das bleibt dem Not-Aus vorbehalten.
inline uint32_t farbe(float dbm) {
  static const uint32_t F[4] = {0x8BA1B0, 0xF5853F, 0xF2D14C, 0x4CC38A};
  return F[stufe(dbm)];
}

inline void text(char *t, size_t n, float dbm) {
  static const char *const WORT[4] = {"", "schwach", "gut", "sehr gut"};
  const int s = stufe(dbm);
  if (s == 0) snprintf(t, n, "keine Daten");
  else snprintf(t, n, "%.0f dBm, %s", dbm, WORT[s]);
}

// Symbole für das 4.3B (Material Design Icons)
inline const char *wlan_symbol(float dbm) {
  static const char *const S[4] = {"\U000F092E", "\U000F091F", "\U000F0922", "\U000F0928"};
  return S[stufe(dbm)];
}
inline const char *funk_symbol(float dbm) {
  static const char *const S[4] = {"\U000F0783", "\U000F08BC", "\U000F08BD", "\U000F08BE"};
  return S[stufe(dbm)];
}

}  // namespace empfang
