// Logik der Lichtsteuerung: Tageskurve, Wetterdimmung und Hilfsfunktionen.
//
// Wird von lichtsteuerung.yaml eingebunden. Das Touch-Display bindet die Datei
// ebenfalls ein (Wettertexte, URL-Kodierung für die Ortssuche).
//
// Grundsatz: Das Wetter dimmt alle Kanäle mit DEMSELBEN Faktor. Das
// Verhältnis der Kanäle zueinander (z. B. Weiß zu Blau) bleibt dadurch erhalten.

#pragma once

#include "esphome.h"
#include <cmath>
#include <string>

namespace licht {

static const int KANAELE = 11;
static const int MIN_JAHR = 2026;  // Uhrzeit davor gilt als ungültig (wie bei der Pumpe)

// Wetterdaten gelten so lange als aktuell. Danach Standard-Tagesverlauf.
static const uint32_t WETTER_GUELTIG_MS = 2UL * 60UL * 60UL * 1000UL;  // 2 Stunden

inline bool zeit_gueltig(const esphome::ESPTime &t) { return t.is_valid() && t.year >= MIN_JAHR; }

// Kopplung ("Brücke"): Welchem Kanal folgt Kanal k? folgt(i) liefert den
// Kanal, dem i folgt (-1 = eigenständig). Ketten werden aufgelöst
// (K9 → K8 → K7 ergibt K7). Bei einem Ring bleibt der Kanal eigenständig.
template<typename F> inline int quelle(int k, F folgt) {
  int q = k;
  for (int n = 0; n < KANAELE; n++) {
    const int z = folgt(q);
    if (z < 0 || z >= KANAELE || z == q) return q;
    q = z;
  }
  return k;  // Ring, z. B. K1 → K2 → K1
}

// ------------------------------------------------------------ Mond
//
// Die Mondphase ist auf der ganzen Erde gleich. Sie wird hier aus dem Datum
// berechnet (ohne Internet). Bezug: Neumond am 2000-01-06 18:14 UTC.
// Genauigkeit etwa ein halber Tag, für Mondlicht im Aquarium mehr als genug.

static const double MOND_ZYKLUS = 29.530588853;     // Tage von Neumond zu Neumond
static const double MOND_BEZUG_UNIX = 947182440.0;  // 2000-01-06 18:14 UTC

// Alter des Mondes in Tagen seit dem letzten Neumond (0 .. 29,5).
inline double mond_alter(double unix_zeit) {
  double a = fmod((unix_zeit - MOND_BEZUG_UNIX) / 86400.0, MOND_ZYKLUS);
  if (a < 0) a += MOND_ZYKLUS;
  return a;
}

// Beleuchteter Anteil der Mondscheibe (0 = Neumond, 1 = Vollmond).
inline float mond_beleuchtung(double alter) {
  return (float) ((1.0 - cos(2.0 * M_PI * alter / MOND_ZYKLUS)) / 2.0);
}

inline const char *mond_name(double alter) {
  if (alter < 0 || std::isnan(alter)) return "unbekannt";
  const double teil = alter / MOND_ZYKLUS * 8.0;
  static const char *const NAMEN[8] = {"Neumond", "zunehmende Sichel", "erstes Viertel", "zunehmender Mond",
                                       "Vollmond", "abnehmender Mond", "letztes Viertel", "abnehmende Sichel"};
  return NAMEN[((int) (teil + 0.5)) % 8];
}

// Kurzform für enge Stellen (Startseite).
inline const char *mond_kurz(double alter) {
  if (alter < 0 || std::isnan(alter)) return "unbekannt";
  static const char *const NAMEN[8] = {"Neumond", "zunehmend", "Halbmond", "zunehmend",
                                       "Vollmond", "abnehmend", "Halbmond", "abnehmend"};
  return NAMEN[((int) (alter / MOND_ZYKLUS * 8.0 + 0.5)) % 8];
}

// Weicher Übergang 0..1 (Kosinus), damit Auf- und Untergang nicht ruckeln.
inline float weich(float x) {
  if (x <= 0.0f) return 0.0f;
  if (x >= 1.0f) return 1.0f;
  return 0.5f - 0.5f * cosf((float) M_PI * x);
}

// Helligkeit des Tagesverlaufs, 0 = Nacht, 1 = voller Tag.
//   jetzt  Minuten seit Mitternacht (mit Sekundenanteil)
//   an     Beginn des Sonnenaufgangs (Minute)
//   aus    Ende des Sonnenuntergangs (Minute); darf nach Mitternacht liegen
//   rampe  Dauer von Auf- und Untergang (Minuten)
inline float tageskurve(float jetzt, int an, int aus, float rampe) {
  const float dauer = fmodf((float) (aus - an) + 1440.0f, 1440.0f);
  if (dauer < 1.0f) return 0.0f;
  const float t = fmodf(jetzt - (float) an + 1440.0f, 1440.0f);
  if (t >= dauer) return 0.0f;
  const float r = std::min(std::max(rampe, 0.0f), dauer / 2.0f);
  if (r <= 0.0f) return 1.0f;
  if (t < r) return weich(t / r);
  if (t > dauer - r) return weich((dauer - t) / r);
  return 1.0f;
}

// Wetterfaktor 0..1 aus der Bewölkung (%).
//   dimmung  um so viel Prozent wird bei 100 % Bewölkung gedimmt
// Ohne Wetterdaten (NAN) ist der Faktor 1, also Standard-Tagesverlauf.
inline float wetterfaktor(float wolken, float dimmung) {
  if (std::isnan(wolken) || std::isnan(dimmung)) return 1.0f;
  wolken = std::min(std::max(wolken, 0.0f), 100.0f);
  dimmung = std::min(std::max(dimmung, 0.0f), 90.0f);
  return 1.0f - (dimmung / 100.0f) * (wolken / 100.0f);
}

// "2026-12-01T05:12" -> 312 (Minute des Tages), -1 bei Fehler.
inline int iso_minute(const char *s) {
  if (s == nullptr) return -1;
  const char *t = strchr(s, 'T');
  if (t == nullptr || strlen(t) < 6) return -1;
  const int h = atoi(t + 1);
  const int m = atoi(t + 4);
  if (h < 0 || h > 23 || m < 0 || m > 59) return -1;
  return h * 60 + m;
}

// Text für eine URL kodieren (Leerzeichen, Umlaute, Sonderzeichen).
inline std::string url_kodieren(const std::string &text) {
  static const char *const HEX = "0123456789ABCDEF";
  std::string aus;
  for (unsigned char c : text) {
    if (isalnum(c) || c == '-' || c == '_' || c == '.' || c == '~') {
      aus += (char) c;
    } else {
      aus += '%';
      aus += HEX[c >> 4];
      aus += HEX[c & 0x0F];
    }
  }
  return aus;
}

// Kurzer deutscher Text zum WMO-Wettercode von Open-Meteo.
inline const char *wetter_text(int code) {
  if (code < 0) return "unbekannt";
  if (code == 0) return "klar";
  if (code == 1) return "fast klar";
  if (code == 2) return "teils bewölkt";
  if (code == 3) return "bedeckt";
  if (code == 45 || code == 48) return "Nebel";
  if (code >= 51 && code <= 57) return "Niesel";
  if (code >= 61 && code <= 67) return "Regen";
  if (code >= 71 && code <= 77) return "Schnee";
  if (code >= 80 && code <= 82) return "Schauer";
  if (code >= 85 && code <= 86) return "Schneeschauer";
  if (code >= 95) return "Gewitter";
  return "unbekannt";
}

}  // namespace licht
