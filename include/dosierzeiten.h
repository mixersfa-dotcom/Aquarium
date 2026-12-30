// Dosierzeiten aller Kanäle und Zeitversatz, gemeinsam für Pumpe und Displays.
//
// Zeitversatz v (Minuten, 0 = aus): Fällt eine Gabe eines Kanals auf dieselbe
// Minute wie die eines Kanals davor, rückt der ganze Kanal um v (oder 2v, 3v ...)
// nach hinten, bis nichts mehr zusammenfällt. Kanäle "vor Licht-an" bleiben
// immer, wo sie sind. Mengen ändern sich dadurch nicht.

#pragma once

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>

namespace dosierzeiten {

static const int KANAELE = 4, GABEN_MAX = 12, VERSATZ_MAX = 30;
static const int SPAETESTENS = 1425;   // 23:45, damit das Nachholfenster (10 min) vor Mitternacht endet

// Soll-Zeit (Minute des Tages) der Gabe i von n.
inline int gabe_minute(int erste, int letzte, int n, int i) {
  if (n <= 1) return erste;
  if (letzte < erste) letzte = erste;
  return erste + (int) lroundf((float) (letzte - erste) * (float) i / (float) (n - 1));
}

struct Kanal {
  bool an = false, licht = false;            // eingeschaltet, Gabe vor Licht-an
  int erste = 0, letzte = 0, n = 0;          // Zeitfenster, Gaben pro Tag (0 = unbekannt)
  int erledigt = 0, versatz = 0;
  int minute(int i) const { return gabe_minute(erste, letzte, n, i) + versatz; }
  bool dosiert() const { return an && n > 0; }
};

inline bool gleichzeitig(const Kanal &a, const Kanal &b) {
  if (!a.dosiert() || !b.dosiert()) return false;
  for (int i = 0; i < a.n; i++)
    for (int j = 0; j < b.n; j++)
      if (a.minute(i) == b.minute(j)) return true;
  return false;
}

inline int versatz_ok(float v) {
  return std::isnan(v) ? 0 : std::max(0, std::min(VERSATZ_MAX, (int) lroundf(v)));
}

inline void verteilen(Kanal (&k)[KANAELE], int v) {
  for (auto &c : k) c.versatz = 0;
  if (v <= 0) return;
  for (int a = 0; a < KANAELE; a++) {
    if (!k[a].dosiert() || k[a].licht) continue;
    bool frei = false;
    for (int s = 0; s <= 2 * KANAELE && !frei; s++) {
      k[a].versatz = s * v;
      if (s > 0 && k[a].minute(k[a].n - 1) > SPAETESTENS) break;
      frei = true;
      for (int b = 0; b < KANAELE; b++)
        if (b != a && (b < a || k[b].licht) && gleichzeitig(k[a], k[b])) frei = false;
    }
    if (!frei) k[a].versatz = 0;   // kein Platz bis Mitternacht: Zeiten bleiben
  }
}

// ---------------------------------------------------- Übertragung und Anzeige
inline float packen(int n, int erledigt) { return (float) (n * 100 + std::min(erledigt, 99)); }

inline Kanal plan[KANAELE];       // laut Pumpe, gefüllt von dosierzeiten_lesen
inline int versatz_w = 0;         // auf der Seite eingestellter Versatz

inline Kanal lesen(float gepackt, bool an, float vorlauf, float erste, float letzte) {
  Kanal k;
  k.an = an;
  k.licht = !std::isnan(vorlauf) && vorlauf >= 0.0f;
  if (std::isnan(gepackt) || std::isnan(erste) || std::isnan(letzte)) return k;
  const int p = (int) lroundf(gepackt);
  k.n = std::max(0, std::min(GABEN_MAX, p / 100));
  k.erledigt = p % 100;
  k.erste = (int) erste;
  k.letzte = (int) letzte;
  return k;
}

inline void versatz_aendern(int r) { versatz_w = versatz_ok((float) (versatz_w + r)); }
inline void versatz_text(char *t, size_t n, int v) {
  if (v <= 0) snprintf(t, n, "aus");
  else snprintf(t, n, "%d min", v);
}

// "gleichzeitig mit Kanal 2" oder "zeitversetzt, 26 min nach Kanal 1".
// kurz = schmales Display ("26 min nach K1"). Rückgabe: true = gleichzeitig.
inline bool lage_text(char *t, size_t n, const Kanal (&k)[KANAELE], int a, bool kurz = false) {
  if (!k[a].an) { snprintf(t, n, "ausgeschaltet"); return false; }
  if (k[a].n < 1) { snprintf(t, n, k[a].licht ? "Licht-an unbekannt" : "keine Daten"); return false; }
  int best = 0, maske = 0;   // kleinster Abstand (+ = nach dem anderen Kanal)
  for (int b = 0; b < KANAELE; b++) {
    if (b == a || !k[b].dosiert()) continue;
    int d = 1440;
    for (int i = 0; i < k[a].n; i++)
      for (int j = 0; j < k[b].n; j++) {
        const int x = k[a].minute(i) - k[b].minute(j);
        if (std::abs(x) < std::abs(d)) d = x;
      }
    if (maske == 0 || std::abs(d) < std::abs(best)) { best = d; maske = 1 << b; }
    else if (d == best) maske |= 1 << b;
  }
  if (maske == 0) { snprintf(t, n, kurz ? "allein" : "kein anderer Kanal aktiv"); return false; }
  char l[24] = "";
  for (int b = 0; b < KANAELE; b++)
    if (maske & (1 << b)) {
      const size_t p = strlen(l);
      snprintf(l + p, sizeof(l) - p, "%s%d", p ? ", " : "", b + 1);
    }
  const char *kn = kurz ? "K" : "Kanal ";
  if (best == 0) snprintf(t, n, "gleichzeitig mit %s%s", kn, l);
  else snprintf(t, n, "%s%d min %s %s%s", kurz ? "" : "zeitversetzt, ", std::abs(best), best > 0 ? "nach" : "vor", kn, l);
  return best == 0;
}

// Passen die Uhrzeiten einzeln unter eine Zeitleiste (Breite b, Schrift breit w)?
inline bool passt(const Kanal &k, int b, int w) {
  return k.n < 2 || (k.minute(1) - k.minute(0)) * b / 1440 >= w;
}
inline void eng_text(char *t, size_t n, const Kanal &k) {
  const int a = k.minute(0), b = k.minute(k.n - 1);
  snprintf(t, n, "%02d:%02d bis %02d:%02d, %d Gaben", a / 60, a % 60, b / 60, b % 60, k.n);
}

}  // namespace dosierzeiten
