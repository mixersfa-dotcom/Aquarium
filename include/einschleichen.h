#pragma once
// Einschleichen (Dosierung), gemeinsam für Pumpe und beide Displays.
// Die Rechnung steht in include/dosierung.h (rampe_*), hier nur die beiden
// Einstellungen, ihre Übertragung (Art 16) und der Text je Kanal.
#include <algorithm>
#include <cmath>
#include <cstdio>

namespace einschleichen {

// Dauer in Tagen, 0 = aus
inline int tage_ok(float v) { return std::isnan(v) ? 7 : std::max(0, std::min(30, (int) lroundf(v))); }
// Schwelle in %, 5er-Schritte
inline int schwelle_ok(float v) { return std::isnan(v) ? 20 : std::max(1, std::min(20, (int) lroundf(v / 5.0f))) * 5; }

// Beide Werte in einer Zahl (es_menge): Tage * 1000 + Schwelle
inline float packen(int tage, int schwelle) { return (float) (tage * 1000 + schwelle); }
inline bool lesen(float v, int &tage, int &schwelle) {
  if (std::isnan(v) || v < 0.0f || v > 30100.0f) return false;
  tage = (int) v / 1000;
  schwelle = (int) v % 1000;
  return tage <= 30 && schwelle >= 5 && schwelle <= 100;
}

// Auf der Seite gewählte Werte, noch nicht übernommen
inline int tage_w = 7, schwelle_w = 20;
inline void start(float tage, float schwelle) { tage_w = tage_ok(tage); schwelle_w = schwelle_ok(schwelle); }
inline bool geaendert(float tage, float schwelle) { return tage_w != tage_ok(tage) || schwelle_w != schwelle_ok(schwelle); }

// Neustart nur mit Verbindung, Tagesmenge und eingeschaltetem Einschleichen
inline bool neustart_moeglich(bool verbunden, float menge, float tage) {
  return verbunden && !std::isnan(menge) && menge > 0.0f && !std::isnan(tage) && tage >= 1.0f;
}

inline void tage_text(char *t, size_t n, int tage) {
  if (tage == 0) snprintf(t, n, "aus");
  else snprintf(t, n, "%d %s", tage, tage == 1 ? "Tag" : "Tage");
}

// Stand eines Kanals. tag = Tag der Rampe (0 = keine), wirk = heute geltende Menge
inline void zeile(char *t, size_t n, bool verbunden, float menge, float wirk, float tag, float tage) {
  if (!verbunden || std::isnan(menge)) { snprintf(t, n, "nicht verbunden"); return; }
  if (menge <= 0.0f) { snprintf(t, n, "keine Tagesmenge"); return; }
  if (!std::isnan(tag) && tag >= 1.0f && !std::isnan(wirk) && !std::isnan(tage))
    snprintf(t, n, "Tag %d von %d: %.1f von %.1f ml", (int) tag, (int) tage, wirk, menge);
  else
    snprintf(t, n, "fertig, volle Menge %.1f ml", menge);
  for (char *p = t; *p; p++) if (*p == '.') *p = ',';
}

}  // namespace einschleichen
