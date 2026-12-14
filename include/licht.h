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
// Die Aufzeichnung enthält Werte für den ganzen Tag (auch Vorhersage), deshalb
// darf sie länger gelten als ein einzelner aktueller Wert.
static const uint32_t WETTER_GUELTIG_MS = 6UL * 60UL * 60UL * 1000UL;  // 6 Stunden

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

// Mondsymbol (Material Design Icons, UTF-8) passend zur Phase, für die Startseite.
inline const char *mond_symbol(double alter) {
  if (alter < 0 || std::isnan(alter)) return "\U000F0F64";
  static const char *const SYM[8] = {
      "\U000F0F64",  // moon-new
      "\U000F0F67",  // moon-waxing-crescent
      "\U000F0F61",  // moon-first-quarter
      "\U000F0F68",  // moon-waxing-gibbous
      "\U000F0F62",  // moon-full
      "\U000F0F66",  // moon-waning-gibbous
      "\U000F0F63",  // moon-last-quarter
      "\U000F0F65"}; // moon-waning-crescent
  return SYM[((int) (alter / MOND_ZYKLUS * 8.0 + 0.5)) % 8];
}

// ------------------------------------------------------------ Wetterort, zeitversetzt
//
// Der Tag am Wetterort wird auf die Uhr hier gelegt ("gleiche Uhrzeit"): Um
// 10:00 hier gilt das Wetter von 10:00 Ortszeit dort. Dafür wird alle 15
// Minuten die Bewölkung im Viertelstundenraster geholt (Open-Meteo,
// minutely_15, in Ortszeit des Wetterorts) und für das Datum von hier
// gespeichert. Liegt der Ort westlich (z. B. Recife, 4 h zurück), sind das
// Vorhersagewerte, liegt er östlich, schon gemessene Werte.
static const int VIERTEL = 96;                  // Viertelstunden pro Tag
inline float wolken15[VIERTEL];                 // Bewölkung (%) je Viertelstunde, NAN = fehlt
inline int8_t code15[VIERTEL];                  // Wettercode je Viertelstunde, -1 = fehlt
inline char tag15[11] = "";                     // Datum (JJJJ-MM-TT), für das die Werte gelten
inline int versatz_min = 0;                     // Zeitunterschied Wetterort minus hier (Minuten)

inline void datum_text(const esphome::ESPTime &t, char *aus) {
  snprintf(aus, 11, "%04d-%02d-%02d", t.year, t.month, t.day_of_month);
}

inline void aufzeichnung_leeren() {
  for (int i = 0; i < VIERTEL; i++) { wolken15[i] = NAN; code15[i] = -1; }
  tag15[0] = 0;
}

// Gilt die Aufzeichnung für heute (Datum von hier)?
inline bool aufzeichnung_heute(const esphome::ESPTime &t) {
  char d[11];
  datum_text(t, d);
  return tag15[0] != 0 && strcmp(d, tag15) == 0;
}

// Bewölkung zur gleichen Uhrzeit am Wetterort, weich zwischen den Viertelstunden.
inline float wolken_zeitversetzt(const esphome::ESPTime &t) {
  if (!aufzeichnung_heute(t)) return NAN;
  const float m = t.hour * 60.0f + t.minute + t.second / 60.0f;
  int i = (int) (m / 15.0f);
  if (i < 0) i = 0;
  if (i >= VIERTEL) i = VIERTEL - 1;
  const float a = wolken15[i];
  if (std::isnan(a)) return NAN;
  float b = (i + 1 < VIERTEL) ? wolken15[i + 1] : a;
  if (std::isnan(b)) b = a;
  const float f = (m - i * 15.0f) / 15.0f;
  return a + (b - a) * f;
}

inline int code_zeitversetzt(const esphome::ESPTime &t) {
  if (!aufzeichnung_heute(t)) return -1;
  int i = (t.hour * 60 + t.minute) / 15;
  return (i >= 0 && i < VIERTEL) ? code15[i] : -1;
}

// "2026-12-05T10:15" -> Datum gleich? und Viertelstunde 41. -1 bei Fehler.
inline int iso_viertel(const char *s, const char *datum) {
  if (s == nullptr || strlen(s) < 16 || strncmp(s, datum, 10) != 0 || s[10] != 'T') return -1;
  const int h = atoi(s + 11), mi = atoi(s + 14);
  if (h < 0 || h > 23 || mi < 0 || mi > 59) return -1;
  return (h * 60 + mi) / 15;
}

// "2026-12-05T10:15" -> Minute relativ zu 0:00 des Tages "heute" (gestern
// negativ, morgen ab 1440). INT32_MIN bei Fehler oder anderem Tag.
inline int iso_minute_rel(const char *s, const char *gestern, const char *heute, const char *morgen) {
  if (s == nullptr || strlen(s) < 16 || s[10] != 'T') return INT32_MIN;
  int tag;
  if (strncmp(s, heute, 10) == 0) tag = 0;
  else if (strncmp(s, gestern, 10) == 0) tag = -1;
  else if (strncmp(s, morgen, 10) == 0) tag = 1;
  else return INT32_MIN;
  const int h = atoi(s + 11), mi = atoi(s + 14);
  if (h < 0 || h > 23 || mi < 0 || mi > 59) return INT32_MIN;
  return tag * 1440 + h * 60 + mi;
}

// Minute auf 0..1439 bringen.
inline int minute_wrap(int m) { return ((m % 1440) + 1440) % 1440; }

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

// WMO-Code 95..99 = Gewitter
inline bool ist_gewitter(int code) { return code >= 95 && code <= 99; }

// ------------------------------------------------------------ Gewitter
//
// Läuft nur, wenn es am Wetterort gewittert (Wettercode der Viertelstunde,
// Zeitverschiebung eingerechnet), und nur am vollen Tag (nicht nachts, nicht
// während Auf- und Untergang). Die Abdunklung läuft über den Wetterfaktor
// (weich), die Blitze über einen eigenen schnellen Ablauf: Ein Blitz besteht
// aus 1 bis 3 kurzen Pulsen (50..150 ms), danach geht das Licht sofort auf den
// alten Wert zurück. Die normale Lichtberechnung bleibt unverändert.
namespace gewitter {

inline bool blitz_an = false;          // gerade leuchtet ein Puls
inline bool kanal[KANAELE] = {};       // dieser Ausgang blitzt mit (Kopplung aufgelöst)
inline float pegel[KANAELE] = {};      // Helligkeit während des Pulses (0..1)
inline uint32_t naechster_ms = 0;      // nächster Puls (millis), 0 = neu planen
inline uint32_t puls_ende_ms = 0;
inline int pulse_rest = 0;             // restliche Pulse des laufenden Blitzes
inline int blitze_stunde = 0;          // Blitze in der laufenden Stunde
inline uint32_t stunde_ms = 0;

inline uint32_t zufall(uint32_t a, uint32_t b) { return b <= a ? a : a + esp_random() % (b - a + 1); }
inline bool erreicht(uint32_t jetzt, uint32_t ziel) { return (int32_t) (jetzt - ziel) >= 0; }

// Nächsten Blitz planen: mittlerer Abstand aus "Blitze pro Stunde", gestreut
// auf 40..160 %. Bei der Vorführung alle 3..13 s.
inline void planen(uint32_t jetzt, float pro_h, bool vorfuehrung) {
  uint32_t abstand;
  if (vorfuehrung) {
    abstand = zufall(3000, 13000);
  } else {
    const float p = (std::isnan(pro_h) || pro_h < 1.0f) ? 1.0f : pro_h;
    const uint32_t mittel = (uint32_t) (3600000.0f / p);
    abstand = std::max<uint32_t>(10000, zufall(mittel * 4 / 10, mittel * 16 / 10));
  }
  naechster_ms = jetzt + abstand;
  if (naechster_ms == 0) naechster_ms = 1;
}

// Ein Schritt (etwa alle 20 ms). Liefert true, wenn ein Puls beginnt oder
// endet (dann die Ausgänge der Blitz-Kanäle neu setzen).
inline bool schritt(uint32_t jetzt, bool erlaubt, float pro_h, bool vorfuehrung) {
  if (jetzt - stunde_ms >= 3600000UL) { stunde_ms = jetzt; blitze_stunde = 0; }
  if (!erlaubt) {
    naechster_ms = 0;
    pulse_rest = 0;
    if (blitz_an) { blitz_an = false; return true; }
    return false;
  }
  if (blitz_an) {
    if (!erreicht(jetzt, puls_ende_ms)) return false;
    blitz_an = false;
    if (--pulse_rest > 0) {
      naechster_ms = jetzt + zufall(60, 200);  // Pause zwischen den Pulsen
    } else {
      blitze_stunde++;
      planen(jetzt, pro_h, vorfuehrung);
    }
    return true;
  }
  if (naechster_ms == 0) { planen(jetzt, pro_h, vorfuehrung); return false; }
  if (!erreicht(jetzt, naechster_ms)) return false;
  if (pulse_rest <= 0) {
    // Neuer Blitz. Obergrenze pro Stunde (nicht bei der Vorführung).
    const int grenze = (std::isnan(pro_h) || pro_h < 1.0f) ? 1 : (int) pro_h;
    if (!vorfuehrung && blitze_stunde >= grenze) { planen(jetzt, pro_h, false); return false; }
    pulse_rest = (int) zufall(1, 3);
  }
  blitz_an = true;
  puls_ende_ms = jetzt + zufall(50, 150);
  return true;
}

}  // namespace gewitter

// ------------------------------------------------------------ Eingewöhnung
//
// Das Licht startet mit einer niedrigeren Helligkeit und wird jeden Tag
// gleichmäßig heller, bis nach "Dauer" Tagen 100 % erreicht sind. Optional ist
// die Beleuchtungsdauer am Anfang kürzer und wird täglich länger. Gezählt wird
// in Kalendertagen (Starttag = Tag 0).
namespace eingewoehnung {

// Anteil der Helligkeit (0..1) am Programmtag. Außerhalb des Programms 1.
inline float helligkeit(int tag, int tage, float start_pct) {
  if (tag < 0 || tage <= 0 || tag >= tage || std::isnan(start_pct)) return 1.0f;
  const float s = std::min(std::max(start_pct, 0.0f), 100.0f);
  return (s + (100.0f - s) * (float) tag / (float) tage) / 100.0f;
}

// Beleuchtungsdauer (Minuten) am Programmtag. start_h <= 0: unverändert.
inline float dauer(int tag, int tage, float start_h, float normal_min) {
  if (tag < 0 || tage <= 0 || tag >= tage || std::isnan(start_h) || start_h <= 0.0f) return normal_min;
  const float s = start_h * 60.0f;
  if (s >= normal_min) return normal_min;
  return s + (normal_min - s) * (float) tag / (float) tage;
}

}  // namespace eingewoehnung

// ------------------------------------------------------------ Strommessung
//
// Je Kanal ein INA226 im +12-V-Zweig des Streifens. Der Strom ist bei PWM
// proportional zum Tastgrad (Ausgangspegel nach der Gamma-Korrektur). Die
// Lichtsteuerung lernt je Kanal den Strom bei 100 % ("Nennstrom", Flash) und
// meldet:
//   - defekt:   Pegel >= 20 %, Strom < 50 % des Erwarteten (Streifen getrennt,
//               Sicherung, Lötstelle), 3 Messungen hintereinander
//   - nicht aus: Pegel < 1 %, Strom > 0,1 A und > 10 % des Nennstroms
//               (MOSFET durchlegiert), 3 Messungen hintereinander
// Gelernt wird nur bei Pegel >= 30 % und nur nach oben (ein langsam
// schwächer werdender Streifen soll nicht "normal" werden). Nach einem
// Streifenwechsel "Ströme neu einlernen".
namespace strom {

static const int ZAEHLER = 3;
inline int zu_wenig[KANAELE] = {0};
inline int zu_viel[KANAELE] = {0};

enum Ergebnis : int { OK = 0, DEFEKT = 1, NICHT_AUS = 2 };

// Eine Messung auswerten. nenn (A bei 100 %) wird nachgelernt.
// Liefert den Zustand nach dieser Messung (mit Zählern gegen Ausreißer).
inline int pruefen(int k, float pegel, float ampere, float &nenn, int zustand_alt) {
  if (std::isnan(ampere) || std::isnan(pegel)) return zustand_alt;
  if (pegel >= 0.3f && zustand_alt != DEFEKT) {
    const float r = ampere / pegel;
    if (r > nenn) nenn = r;
  }
  const float erwartet = nenn * pegel;
  if (nenn > 0.05f && pegel >= 0.2f && ampere < 0.5f * erwartet) {
    zu_viel[k] = 0;
    if (++zu_wenig[k] >= ZAEHLER) return DEFEKT;
    return zustand_alt;
  }
  if (pegel < 0.01f && ampere > 0.1f && ampere > 0.1f * nenn) {
    zu_wenig[k] = 0;
    if (++zu_viel[k] >= ZAEHLER) return NICHT_AUS;
    return zustand_alt;
  }
  zu_wenig[k] = 0;
  zu_viel[k] = 0;
  // Wieder in Ordnung erst bei mindestens 80 % des Erwarteten bzw. aus.
  if (zustand_alt == DEFEKT && pegel >= 0.2f && ampere < 0.8f * erwartet) return DEFEKT;
  if (zustand_alt == DEFEKT && pegel < 0.2f) return DEFEKT;   // erst bei mehr Licht neu bewerten
  return OK;
}

}  // namespace strom

}  // namespace licht
