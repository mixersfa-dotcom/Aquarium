// Lichtkanäle kopieren und in Gruppen gemeinsam verstellen (beide Displays).
//
// Alle Kanäle folgen demselben Tagesverlauf, nur das Maximum ist je Kanal
// verschieden. "Kopieren" heißt deshalb: Maximum der Quelle × Faktor. Die
// Zeiten und damit Licht-an ändern sich dadurch nie.
//
// Gruppen: höchstens 4, ein Kanal in höchstens einer. Das Grundverhältnis der
// Kanäle ("basis") wird gespeichert, damit es auch nahe 0 % erhalten bleibt
// (die Maxima sind ganze Prozent). Der hellste Kanal erreicht höchstens 100 %.

#pragma once

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <string>

namespace lichtgruppe {

static const int KANAELE = 11;
static const int GRUPPEN = 4;
static const int FAKTOR_MIN = 5, FAKTOR_MAX = 200;

inline int grenze(float v) { return std::max(0, std::min(100, (int) lroundf(v))); }

// Neue Maxima beim Kopieren, -1 = Kanal unverändert.
inline void kopie(const float *jetzt, int quelle, int maske, int faktor, float *neu) {
  for (int k = 0; k < KANAELE; k++) {
    const bool ziel = k != quelle && (maske & (1 << k)) && !std::isnan(jetzt[quelle]);
    neu[k] = ziel ? (float) grenze(jetzt[quelle] * faktor / 100.0f) : -1.0f;
  }
}
inline bool gekappt(float quelle, int faktor) { return quelle * faktor / 100.0f > 100.5f; }

// Hellster Kanal der Gruppe = Helligkeit der Gruppe (0..100).
inline int helligkeit(const float *w, int maske) {
  float h = 0.0f;
  for (int k = 0; k < KANAELE; k++)
    if ((maske & (1 << k)) && !std::isnan(w[k])) h = std::max(h, w[k]);
  return grenze(h);
}

// Neue Maxima der Gruppe bei Helligkeit "hell", -1 = Kanal unverändert.
// Sind alle Grundwerte 0, gibt es kein Verhältnis: alle bekommen "hell".
inline void werte(const float *basis, int maske, int hell, float *neu) {
  float groesster = 0.0f;
  for (int k = 0; k < KANAELE; k++)
    if (maske & (1 << k)) groesster = std::max(groesster, basis[k]);
  for (int k = 0; k < KANAELE; k++) {
    if (!(maske & (1 << k))) neu[k] = -1.0f;
    else neu[k] = (float) grenze(groesster > 0.0f ? basis[k] * hell / groesster : (float) hell);
  }
}

// Grundverhältnis bestimmen: das gespeicherte, solange es zu den aktuellen
// Maxima passt. Wurde ein Kanal einzeln, per Profil oder Farbtemperatur
// verstellt (oder ist er neu in der Gruppe), gelten die aktuellen Maxima.
inline void basis_waehlen(const float *jetzt, const float *gespeichert, int maske, float *basis) {
  bool passt = true;
  float soll[KANAELE];
  werte(gespeichert, maske, helligkeit(jetzt, maske), soll);
  for (int k = 0; k < KANAELE; k++)
    if ((maske & (1 << k)) && (gespeichert[k] < 0.0f || std::isnan(jetzt[k]) || fabsf(soll[k] - jetzt[k]) > 0.6f)) passt = false;
  for (int k = 0; k < KANAELE; k++) {
    if (!(maske & (1 << k))) basis[k] = -1.0f;
    else basis[k] = passt ? gespeichert[k] : (std::isnan(jetzt[k]) ? 0.0f : jetzt[k]);
  }
}

// ---------------------------------------------------- Zustand der Seiten
// Gefüllt vom Skript lichtwerte_lesen (packages/lichtgruppen.yaml).
inline std::string name[KANAELE];          // Anzeigename
inline int farbe[KANAELE] = {0};           // Index in LICHT_FARBE_NAME
inline float jetzt[KANAELE];               // Maximum laut Lichtsteuerung, NAN = unbekannt
inline int koppel[KANAELE] = {0};          // 0 = eigenständig, sonst Kanal 1..11
inline bool verbunden = false;
inline std::string gname[GRUPPEN];

inline bool kopieren = true;               // Seite: true = Kopieren, false = Gruppen
inline int quelle = 0;                     // Kopieren: Quellkanal 0..10
inline int faktor = 100;
inline int gruppe = 0;                     // Gruppen: 0..3
inline int hell = 0;
inline int maske = 0;                      // gewählte Kanäle
inline int fremd[KANAELE] = {0};           // gehört zu einer anderen Gruppe: deren Nummer 1..4
inline float basis[KANAELE];
inline float neu[KANAELE];                 // Vorschau

inline void rechnen() {
  if (kopieren) kopie(jetzt, quelle, maske, faktor, neu);
  else werte(basis, maske, hell, neu);
}
inline void kopieren_start(int q) {
  kopieren = true;
  quelle = q;
  faktor = 100;
  maske = 0;
  rechnen();
}
inline void gruppe_start(int g, const int *masken, const float *gespeichert) {
  kopieren = false;
  gruppe = g;
  maske = masken[g];
  for (int k = 0; k < KANAELE; k++) {
    fremd[k] = 0;
    for (int i = 0; i < GRUPPEN; i++)
      if (i != g && (masken[i] & (1 << k))) fremd[k] = i + 1;
  }
  basis_waehlen(jetzt, gespeichert, maske, basis);
  hell = helligkeit(jetzt, maske);
  rechnen();
}
// Warum ein Kanal nicht wählbar ist, leer = wählbar.
inline std::string gesperrt(int k) {
  if (kopieren && k == quelle) return "Quelle";
  if (koppel[k] > 0) return "folgt K" + std::to_string(koppel[k]);
  if (!kopieren && fremd[k] > 0) return "Gruppe " + std::to_string(fremd[k]);
  return "";
}
inline void umschalten(int k, const float *gespeichert) {
  if (k < 0 || k >= KANAELE || (!gesperrt(k).empty() && !(maske & (1 << k)))) return;
  maske ^= 1 << k;
  if (!kopieren) {
    basis_waehlen(jetzt, gespeichert, maske, basis);
    hell = helligkeit(jetzt, maske);
  }
  rechnen();
}
inline void regler(int v) {
  if (kopieren) faktor = std::max(FAKTOR_MIN, std::min(FAKTOR_MAX, v));
  else hell = std::max(0, std::min(100, v));
  rechnen();
}
inline std::string gruppen_name(int g) {
  return gname[g].empty() ? "Gruppe " + std::to_string(g + 1) : gname[g];
}
// Zweite Zeile einer Kanalkachel: "80 > 48 %", "80 %", "folgt K3"
inline std::string kachel_text(int k) {
  const std::string g = gesperrt(k);
  if (!g.empty() && !(kopieren && k == quelle)) return g;
  char t[24];
  if (std::isnan(jetzt[k])) snprintf(t, sizeof(t), "-- %%");
  else if ((maske & (1 << k)) && neu[k] >= 0.0f) snprintf(t, sizeof(t), "%.0f > %.0f %%", jetzt[k], neu[k]);
  else snprintf(t, sizeof(t), "%.0f %%", jetzt[k]);
  return t;
}
inline std::string titel() {
  if (kopieren) return "K" + std::to_string(quelle + 1) + " " + name[quelle] + " kopieren auf:";
  return gruppen_name(gruppe) + ": Kanäle wählen";
}
// Fehlt ein nötiges Maximum (kurz nach dem Start), darf nichts gesendet werden:
// Der Kanal würde sonst auf 0 % gesetzt.
inline bool unbekannt() {
  if (kopieren) return std::isnan(jetzt[quelle]);
  for (int k = 0; k < KANAELE; k++)
    if ((maske & (1 << k)) && std::isnan(jetzt[k])) return true;
  return false;
}
// Hinweis unter dem Regler. warn = orange darstellen.
inline std::string hinweis(bool &warn) {
  warn = true;
  if (!verbunden) return "Lichtsteuerung nicht verbunden";
  if (unbekannt()) return "Maximum eines Kanals noch unbekannt";
  if (kopieren && gekappt(jetzt[quelle], faktor)) return "Über 100 %: auf 100 % begrenzt";
  warn = false;
  if (maske == 0) return kopieren ? "Zielkanäle antippen" : "Leere Gruppe wird gelöscht";
  return kopieren ? "Licht-an und Zeiten bleiben gleich" : "Das Verhältnis der Kanäle bleibt";
}
inline bool bereit() {
  if (!verbunden || (kopieren && maske == 0)) return false;
  return !unbekannt();
}

}  // namespace lichtgruppe
