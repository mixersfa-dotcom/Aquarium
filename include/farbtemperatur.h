// Farbtemperatur-Regler für die 11 Lichtkanäle (beide Displays, App).
//
// Aus Farbtemperatur (4000 bis 10000 K) und Gesamthelligkeit (%) werden die
// Maxima der Kanäle berechnet. Grundlage ist die am Display eingestellte
// Kanalfarbe (bei "automatisch" am Namen erkannt). Jede Farbe auf der Achse
// warm - kalt - blau hat eine typische Farbtemperatur; ein Kanal leuchtet
// umso stärker, je näher sie an der gewählten liegt (gerechnet in Mired, also
// 1 000 000 / Kelvin, wie das Auge Farbunterschiede sieht). Danach wird so
// skaliert, dass der stärkste Kanal genau die Gesamthelligkeit hat.
//
// Kanäle ohne Platz auf dieser Achse (Grün, Rot, Pink, unbekannte Farbe)
// bleiben unverändert. Die Einzelkanäle bleiben danach frei einstellbar.
//
// Die Farbnummern entsprechen LICHT_FARBE_NAME in bedienung.h bzw.
// aquarium_ui.h: 1 Weiß, 2 Warmweiß, 3 Blau, 4 Royalblau, 5 Cyan, 6 Grün,
// 7 Rot, 8 Amber, 9 Violett/UV, 10 Pink.

#pragma once

#include <algorithm>
#include <cmath>

namespace farbtemp {

static const int KANAELE = 11;
static const float K_MIN = 4000.0f, K_MAX = 10000.0f;
static const float BREITE_MIRED = 250.0f;   // wie weit eine Farbe in die Nachbarn hineinreicht

// Typische Farbtemperatur je Farbe (K), 0 = nicht auf der Achse.
inline float kelvin_der_farbe(int farbe) {
  switch (farbe) {
    case 1: return 6500.0f;    // Weiß (kaltweiß)
    case 2: return 3000.0f;    // Warmweiß
    case 3: return 15000.0f;   // Blau
    case 4: return 20000.0f;   // Royalblau
    case 5: return 10000.0f;   // Cyan
    case 8: return 2200.0f;    // Amber
    case 9: return 25000.0f;   // Violett/UV
    default: return 0.0f;
  }
}

// Gewicht eines Kanals (0..1) bei "kelvin", -1 = Kanal bleibt unverändert.
inline float gewicht(int farbe, float kelvin) {
  const float kf = kelvin_der_farbe(farbe);
  if (kf <= 0.0f) return -1.0f;
  const float mt = 1.0e6f / std::max(K_MIN, std::min(K_MAX, kelvin));
  return std::max(0.0f, 1.0f - fabsf(mt - 1.0e6f / kf) / BREITE_MIRED);
}

// Maxima (%) aller Kanäle; -1 = unverändert. Liefert false, wenn kein Kanal
// eine passende Farbe hat (dann ist nichts zu tun).
inline bool maxima(const int farbe[KANAELE], float kelvin, float helligkeit, float aus[KANAELE]) {
  float g[KANAELE], gmax = 0.0f;
  for (int k = 0; k < KANAELE; k++) {
    g[k] = gewicht(farbe[k], kelvin);
    gmax = std::max(gmax, g[k]);
  }
  const float h = std::max(0.0f, std::min(100.0f, helligkeit));
  bool etwas = false;
  for (int k = 0; k < KANAELE; k++) {
    if (g[k] < 0.0f) { aus[k] = -1.0f; continue; }
    aus[k] = gmax > 0.0f ? roundf(h * g[k] / gmax) : 0.0f;
    etwas = true;
  }
  return etwas;
}

}  // namespace farbtemp
