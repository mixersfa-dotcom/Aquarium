// Netto-Wassermenge (gilt für alle Kanäle): Wirkung einer Änderung, für die
// Rückfrage auf beiden Displays. Die Pumpe meldet je Kanal "ml pro Liter"
// (mpl), wenn der Kanal nach Wassermenge eingerichtet ist (sonst -1), dazu
// Tagesmenge und Obergrenze. Gerechnet wird wie in der Pumpe:
// Tagesmenge = Wassermenge × mpl, auf 0,01 ml gerundet; über der Obergrenze
// bleibt die alte Tagesmenge.
#pragma once
#include <cmath>
#include <cstdio>
#include <string>

namespace wasser {

inline std::string komma(float v, int stellen) {
  char t[24];
  snprintf(t, sizeof(t), "%.*f", stellen, v);
  for (char *p = t; *p; p++)
    if (*p == '.') *p = ',';
  return t;
}

// Eine Zeile je Kanal, z. B. "K1 Eisen: 2,00 auf 2,40 ml".
// kurz = ohne Lösungsname (kleines Display).
inline std::string wirkung(int kanal, const std::string &name, float mpl, float menge, float max, float neu_l,
                           bool kurz) {
  std::string kopf = "K" + std::to_string(kanal);
  if (!kurz && !name.empty()) kopf += " " + name;
  kopf += ": ";
  if (std::isnan(mpl)) return kopf + "unbekannt (Pumpe nicht verbunden)";
  if (mpl < 0.0f) return kopf + "nicht betroffen";
  const float x = roundf(neu_l * mpl * 100.0f) / 100.0f;
  if (!std::isnan(max) && x > max)
    return kopf + komma(x, 2) + " ml über Grenze, bleibt " + komma(std::isnan(menge) ? 0.0f : menge, 2) + " ml";
  if (std::isnan(menge)) return kopf + "neu " + komma(x, 2) + " ml";
  if (fabsf(x - menge) < 0.005f) return kopf + komma(x, 2) + " ml (gleich)";
  return kopf + komma(menge, 2) + " auf " + komma(x, 2) + " ml";
}

}  // namespace wasser
