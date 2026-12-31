#pragma once
// Schlauchwechsel, gemeinsam für beide Displays (Art 18 = gewechselt, Art 19 =
// Einstellungen). Die Pumpe merkt sich das Datum je Kanal und meldet die Tage
// seit dem Wechsel (schlauch_s_k1..4, -1 = Datum unbekannt).
#include <algorithm>
#include <cmath>
#include <cstdio>

namespace schlauch {

inline int tage_ok(float v) { return std::isnan(v) ? 90 : std::max(6, std::min(73, (int) lroundf(v / 5.0f))) * 5; }
inline int vorwarn_ok(float v) { return std::isnan(v) ? 14 : std::max(10, std::min(20, (int) lroundf(v))); }

// Beide Einstellungen in einer Zahl: Tage * 100 + Vorwarnung
inline float packen(int tage, int vorwarn) { return (float) (tage * 100 + vorwarn); }
inline bool lesen(float v, int &tage, int &vorwarn) {
  if (std::isnan(v) || v < 3010.0f || v > 36520.0f) return false;
  tage = (int) v / 100;
  vorwarn = (int) v % 100;
  return tage >= 30 && tage <= 365 && vorwarn >= 10 && vorwarn <= 20;
}

// Zustand für Seite und Hinweis, aus den Meldungen der Pumpe
struct Stand {
  bool bekannt = false;              // Verbindung und Einstellungen da
  int tage = 90, vorwarn = 14;
  int seit[4] = {-1, -1, -1, -1};    // Tage seit dem Wechsel, -1 = unbekannt
  int rest(int k) const { return tage - seit[k]; }
  bool faellig(int k) const { return bekannt && seit[k] >= 0 && rest(k) <= vorwarn; }
  bool hinweis() const { return faellig(0) || faellig(1) || faellig(2) || faellig(3); }
};
inline Stand stand;
inline void setzen(bool verbunden, float einst, const float (&seit)[4]) {
  stand.bekannt = verbunden && lesen(einst, stand.tage, stand.vorwarn);
  for (int k = 0; k < 4; k++) stand.seit[k] = std::isnan(seit[k]) ? -1 : (int) seit[k];
}

inline const char *tage_wort(int n) { return n == 1 ? "Tag" : "Tage"; }
inline void rest_text(char *t, size_t n, int k) {
  const int r = stand.rest(k);
  if (r > 0) snprintf(t, n, "noch %d %s", r, tage_wort(r));
  else if (r == 0) snprintf(t, n, "heute fällig");
  else snprintf(t, n, "%d %s überfällig", -r, tage_wort(-r));
}
// Zeile je Kanal auf der Seite: "vor 76 Tagen, noch 14 Tage"
inline void zeile(char *t, size_t n, int k) {
  if (!stand.bekannt) { snprintf(t, n, "nicht verbunden"); return; }
  if (stand.seit[k] < 0) { snprintf(t, n, "Datum unbekannt"); return; }
  char r[40];
  rest_text(r, sizeof(r), k);
  if (stand.seit[k] == 0) snprintf(t, n, "heute, %s", r);
  else snprintf(t, n, "vor %d %s, %s", stand.seit[k], stand.seit[k] == 1 ? "Tag" : "Tagen", r);
}
// Eine Zeile für alle fälligen Kanäle: "Kanal 1, 3: noch 12 Tage" (der dringendste zählt)
inline void hinweis_kurz(char *t, size_t n) {
  int p = snprintf(t, n, "Kanal"), dringend = -1;
  for (int k = 0; k < 4; k++) {
    if (!stand.faellig(k)) continue;
    p += snprintf(t + p, n - p, "%s %d", dringend < 0 ? "" : ",", k + 1);
    if (dringend < 0 || stand.rest(k) < stand.rest(dringend)) dringend = k;
  }
  char r[40] = "";
  if (dringend >= 0) rest_text(r, sizeof(r), dringend);
  snprintf(t + p, n - p, ": %s", r);
}

// Hinweisfenster auf der Startseite: nach "Später" erst am nächsten Tag wieder.
inline int weg_tag = -1;             // Tag, an dem es geschlossen wurde
inline bool offen(int heute) { return stand.hinweis() && heute != weg_tag; }

// Auf der Seite gewählte Werte, noch nicht übernommen
inline int tage_w = 90, vorwarn_w = 14;
inline void start() { tage_w = tage_ok(stand.tage); vorwarn_w = vorwarn_ok(stand.vorwarn); }
inline bool geaendert() { return stand.bekannt && (tage_w != tage_ok(stand.tage) || vorwarn_w != stand.vorwarn); }

}  // namespace schlauch
