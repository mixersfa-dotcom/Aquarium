// Dosierlogik der Aquarium-Dosierpumpe.
//
// Regeln (siehe CLAUDE.md):
//  - Pro Kanal eine Tagesmenge X, verteilt auf N Gaben zwischen "Erste Gabe"
//    und "Letzte Gabe" (gleichmäßige Abstände).
//  - Reguläre Gabe = X / N. Die letzte Gabe = X minus heute gedosiert.
//    Damit landen Rundungsreste und verpasste Gaben in der letzten Gabe.
//  - Eine Gabe gilt als verpasst, wenn sie nicht innerhalb von
//    NACHHOL_FENSTER_MIN Minuten nach ihrer Zeit starten kann (Stromausfall,
//    keine gültige Uhrzeit, Not-Aus). Ist die letzte Gabe verpasst, verfällt
//    der Rest des Tages.
//  - Jede Gabe ist begrenzt auf "X minus heute" und "Obergrenze minus heute".
//  - Vor jeder Gabe wird die geplante Menge VORAB auf "heute gedosiert"
//    gebucht und erst nach einer Wartezeit gepumpt, damit der Zähler sicher im
//    Flash steht. Ein Stromausfall mitten in der Gabe führt so höchstens zu
//    weniger, nie zu mehr als der Tagesmenge.
//  - Immer nur ein Kanal gleichzeitig.
//  - Restmenge je Kanal (Flasche): jede geförderte Menge wird abgezogen
//    (Gaben, Füllen, Ansaugen, Kalibrierlauf). Sie ist eine Schätzung und
//    sperrt das Dosieren nicht. "Flasche gewechselt" setzt sie auf die Füllmenge.
//  - Ansaugen nach dem Flaschenwechsel: läuft schnell, bis "Stopp" kommt,
//    höchstens die eingestellte Zeit. Zählt nicht zur Tagesmenge.
//  - Entleeren: wie Ansaugen, aber rückwärts, der Schlauchinhalt geht zurück in
//    die Flasche. Restmenge und Tagesmenge bleiben. Der Kanal wird dabei
//    ausgeschaltet, sonst würden Gaben gezählt, die nur Luft fördern.
//  - Kalibrierung je Geschwindigkeit: Jede Stufe (langsam, mittel, schnell)
//    hat ihren eigenen Wert "Schritte pro ml". Ein Wechsel zu einer Stufe, die
//    schon kalibriert ist, braucht keine neue Kalibrierung. Ohne Wert für die
//    gewählte Stufe werden keine Gaben dosiert (Füllen und Kalibrierlauf gehen
//    mit einem Startwert), bis der Kanal in dieser Stufe kalibriert ist.
//  - Dosierzeit "vor Licht-an": genau EINE Gabe pro Tag (die ganze Tagesmenge),
//    eine einstellbare Zahl Minuten vor dem Beginn des Sonnenaufgangs. Sie wird
//    nie erst nach Licht-an gestartet. Ist die Licht-an-Zeit unbekannt, wird
//    nicht dosiert. Ist die Gabe des Tages gelaufen, gibt es keine zweite, auch
//    wenn sich Licht-an verschiebt.
//  - Standschutz (je Kanal, ab Werk aus): Steht ein Kanal lange still, fahren
//    die Rollen langsam STAND_SCHRITTE zurück und genau so viele wieder vor.
//    Erst zurück, damit nie etwas ins Aquarium gefördert wird. Zählt weder zur
//    Tagesmenge noch zur Restmenge. Nach einem Abbruch oder Stromausfall wird
//    der fehlende Vorwärtsweg NICHT nachgeholt: Die nächste Gabe kann dadurch
//    höchstens um diesen Weg (etwa 0,3 ml) zu klein sein, nie zu groß.

#pragma once

#include "esphome.h"
#include "dosierzeiten.h"
#include <algorithm>
#include <cmath>

namespace dosierung {

static const int KANAELE = 4;
static const int NACHHOL_FENSTER_MIN = 10;   // Minuten nach der Soll-Zeit
static const float KALIBRIER_ML = 10.0f;     // Menge des Kalibrierlaufs
static const float MIN_GABE_ML = 0.01f;      // kleinere Gaben werden ausgelassen
static const int MIN_JAHR = 2026;            // ältere Uhrzeit gilt als ungültig
static const uint32_t FLASH_WARTEZEIT_MS = 3000;  // > flash_write_interval
static const float KAL_START = 1000.0f;      // Startwert für Füllen/Kalibrierlauf ohne Kalibrierung

// Standschutz: Der Pumpenkopf C90A hat 6 Rollen, die Druckstellen liegen 60°
// auseinander. 30° (1/12 Umdrehung) stellen jede Rolle genau dazwischen.
// Fester Weg, absichtlich nicht einstellbar.
static const int32_t STAND_SCHRITTE = 267;
static const uint32_t STAND_NACH_START_MS = 600000;   // nicht in den ersten 10 min nach dem Start
static const uint32_t STAND_SPERRE_MS = 3600000;      // nach einem Fehlstart erst in 1 h wieder
static const int STAND_ABSTAND_MIN = 5;               // so viele Minuten vor einer Gabe nicht mehr

enum Art : int { ART_DOSIS = 0, ART_FUELLEN = 1, ART_KALIBRIEREN = 2, ART_ANSAUGEN = 3, ART_STANDSCHUTZ = 4, ART_ENTLEEREN = 5 };
static const char *const ART_NAME[6] = {"Dosis", "Füllen", "Kalibrierlauf", "Ansaugen", "Standschutz", "Entleeren"};
enum Phase : int { PHASE_LEER = 0, PHASE_WARTEN = 1, PHASE_LAEUFT = 2 };

// Verweise auf die ESPHome-Objekte eines Kanals (in on_boot gesetzt).
struct Kanal {
  esphome::stepper::Stepper *motor = nullptr;
  float *heute = nullptr;          // heute gedosiert (ml)
  int *erledigt = nullptr;         // heute abgearbeitete Gaben
  float *tagesmenge = nullptr;     // X (ml)
  float *maximum = nullptr;        // harte Obergrenze (ml)
  float *kal[3] = {nullptr, nullptr, nullptr};  // Schritte pro ml je Geschwindigkeit, 0 = nicht kalibriert
  esphome::switch_::Switch *aktiv = nullptr;
  esphome::switch_::Switch *richtung = nullptr;
  esphome::number::Number *anzahl = nullptr;
  esphome::datetime::TimeEntity *erste = nullptr;
  esphome::datetime::TimeEntity *letzte = nullptr;
  esphome::select::Select *zeitart = nullptr;     // 0 = Uhrzeit, 1 = vor Licht-an
  esphome::number::Number *vorlauf = nullptr;     // Minuten vor Licht-an
  esphome::select::Select *tempo = nullptr;       // 0 = langsam, 1 = mittel, 2 = schnell
  float *rest = nullptr;                          // Restmenge in der Flasche (ml), < 0 = unbekannt
  // Einschleich-Rampe (Flash): Menge vor der Erhöhung, zuletzt gesehene
  // Tagesmenge (-1 = noch keine) und Starttag (Tage seit 1970, 0 = keine Rampe).
  float *r_von = nullptr;
  float *r_ziel = nullptr;
  int *r_start = nullptr;
  // Standschutz (Flash): ein/aus, Standzeit in Tagen, letzte Bewegung (Unix-Zeit, 0 = unbekannt)
  bool *stand_an = nullptr;
  int *stand_tage = nullptr;
  uint32_t *bewegt = nullptr;
  int versatz = 0;      // Zeitversatz zu den anderen Kanälen (min), siehe dosierzeiten.h
  float wirk = -1.0f;   // heute wirksame Tagesmenge (Rampe, Urlaub), -1 = noch nicht berechnet
};

// Dosiergeschwindigkeit in Mikroschritten pro Sekunde (16 Mikroschritte,
// 3200 Schritte pro Umdrehung): langsam 7,5, mittel 18,75, schnell 37,5 U/min.
// Der Pumpenkopf C90A ist bis 50 U/min angegeben.
static const float TEMPO_SCHRITTE[3] = {400.0f, 1000.0f, 2000.0f};
static const char *const TEMPO_NAME[3] = {"langsam", "mittel", "schnell"};

inline int tempo_stufe(const Kanal &k) {
  if (k.tempo == nullptr) return 2;
  auto i = k.tempo->active_index();
  return (i.has_value() && *i <= 2) ? (int) *i : 2;
}

// Kalibrierwert einer Stufe, 0 = nicht kalibriert.
inline float kal_wert(const Kanal &k, int stufe) {
  if (stufe < 0 || stufe > 2 || k.kal[stufe] == nullptr) return 0.0f;
  const float v = *k.kal[stufe];
  return (std::isnan(v) || v <= 0.0f) ? 0.0f : v;
}
inline bool kalibriert(const Kanal &k) { return kal_wert(k, tempo_stufe(k)) > 0.0f; }
inline Kanal kanal[KANAELE];
inline bool verbunden = false;
inline int *licht_an = nullptr;   // zuletzt bekannte Licht-an-Zeit (Minute), -1 = unbekannt

inline bool vor_licht(const Kanal &k) {
  if (k.zeitart == nullptr) return false;
  auto i = k.zeitart->active_index();
  return i.has_value() && *i == 1;
}

inline int vorlauf_min(const Kanal &k) {
  const float v = k.vorlauf->state;
  return std::isnan(v) ? 10 : (int) v;
}

// Soll-Zeit "vor Licht-an" (Minute des Tages). -1 = Licht-an unbekannt.
inline int licht_gabe_minute(int an, int vorlauf) {
  if (an < 0 || an >= 1440) return -1;
  return an > vorlauf ? an - vorlauf : 0;
}

// Wie lange nach der Soll-Zeit darf die Gabe vor Licht-an noch starten?
// Höchstens das Nachholfenster und nie bis nach Licht-an.
inline int licht_fenster(int an, int soll) {
  return std::max(1, std::min(NACHHOL_FENSTER_MIN, an - soll));
}

// Der eine laufende Vorgang.
struct Lauf {
  int kanal = -1;
  int art = ART_DOSIS;
  int phase = PHASE_LEER;
  int32_t start = 0;      // Motorposition beim Start
  int32_t schritte = 0;   // geplante Schritte
  float ml = 0.0f;        // geplante Menge
  uint32_t t0 = 0;        // Zeitpunkt (millis) des Phasenbeginns
  float geschw = 2000.0f; // Geschwindigkeit dieses Laufs (Schritte/s)
  int stufe = 2;          // Geschwindigkeitsstufe dieses Laufs
  float kal = KAL_START;  // Schritte pro ml dieses Laufs
  uint32_t limit_ms = 0;  // Ansaugen, Entleeren: höchstens so lange (ms)
  bool vor = false;       // Standschutz: false = fährt zurück, true = fährt wieder vor
  uint32_t bewegt_alt = 0;  // Standschutz: Zeitpunkt vor diesem Lauf
};
inline Lauf lauf;

inline uint32_t unix_jetzt = 0;            // gültige Uhrzeit (Unix), 0 = keine
inline int *stand_laeuft = nullptr;        // Flash: Kanal 1..4 mit laufendem Standschutz, 0 = keiner
inline int *stand_abbruch = nullptr;       // Flash: Kanäle mit abgebrochenem Standschutz (Bit k)
inline uint32_t stand_sperre[KANAELE] = {0, 0, 0, 0};  // millis() des letzten Fehlstarts, 0 = keine Sperre

// Der Kanal hat sich bewegt (Gabe, Füllen, Ansaugen, Entleeren, Kalibrierlauf):
// Standzeit beginnt neu, ein gemeldeter Abbruch des Standschutzes ist erledigt.
inline void bewegt_merken(int k) {
  if (unix_jetzt != 0) *kanal[k].bewegt = unix_jetzt;
  *stand_abbruch &= ~(1 << k);
}

// Letzter Kalibrierlauf je Kanal: mit welcher Stufe und welchem Wert er lief.
// "Kalibrierung übernehmen" rechnet damit und speichert in genau diese Stufe.
inline int kal_lauf_stufe[KANAELE] = {-1, -1, -1, -1};
inline float kal_lauf_wert[KANAELE] = {0.0f, 0.0f, 0.0f, 0.0f};

inline bool zeit_gueltig(const esphome::ESPTime &t) { return t.is_valid() && t.year >= MIN_JAHR; }

inline int zeit_minute(esphome::datetime::TimeEntity *t) { return t->hour * 60 + t->minute; }

inline int anzahl_gaben(const Kanal &k) {
  if (vor_licht(k)) return 1;     // Einzelgabe
  const float a = k.anzahl->state;
  if (std::isnan(a) || a < 1.0f) return 1;
  return (int) a;
}

using dosierzeiten::gabe_minute;   // Soll-Zeit der Gabe i von n, ohne Versatz

// Zeitversatz neu berechnen. Rückt ein Kanal dadurch nach vorn (Versatz kleiner,
// anderer Kanal ausgeschaltet), bleibt der alte Versatz bis nach der offenen
// Gabe, die sonst als verpasst gelten würde.
inline void versatz_aktualisieren(int v, int jetzt) {
  dosierzeiten::Kanal p[KANAELE];
  for (int k = 0; k < KANAELE; k++) {
    const Kanal &c = kanal[k];
    p[k].an = c.aktiv->state;
    p[k].licht = vor_licht(c);
    p[k].n = anzahl_gaben(c);
    p[k].erste = p[k].licht ? licht_gabe_minute(*licht_an, vorlauf_min(c)) : zeit_minute(c.erste);
    p[k].letzte = p[k].licht ? p[k].erste : zeit_minute(c.letzte);
    if (p[k].erste < 0) p[k].n = 0;   // Licht-an unbekannt
  }
  dosierzeiten::verteilen(p, v);
  for (int k = 0; k < KANAELE; k++) {
    Kanal &c = kanal[k];
    if (p[k].dosiert() && *c.erledigt < p[k].n && p[k].versatz < c.versatz) {
      const int neu = p[k].minute(*c.erledigt), alt = neu - p[k].versatz + c.versatz;
      if (jetzt >= neu + NACHHOL_FENSTER_MIN && jetzt < alt + NACHHOL_FENSTER_MIN) continue;
    }
    c.versatz = p[k].versatz;
  }
}

// ---------------------------------------------------------------- Einschleich-Rampe
// Wird die Tagesmenge um mehr als "schwelle" % über die heute wirksame Menge
// erhöht, steigt die Menge über "tage" Tage in gleichen Schritten: Tag 1 von 7
// = alte Menge + 1/7 der Erhöhung, Tag 7 = neue Menge. Eine Senkung oder eine
// kleine Erhöhung gilt sofort und beendet eine laufende Rampe. Die Rampe
// dosiert nie mehr als die Tagesmenge; die Obergrenze gilt unverändert.

// Wirksame Menge am Tag "heute" bei laufender Rampe (start > 0).
inline float rampe_wert(float ziel, float von, int start, int heute, int tage) {
  if (start <= 0 || tage <= 0) return ziel;
  const int d = std::max(0, heute - start);
  if (d >= tage) return ziel;
  return von + (ziel - von) * (float) (d + 1) / (float) tage;
}

// Rampe nachführen und die heute wirksame Menge liefern.
inline float rampe_menge(float x, float &von, float &ziel, int &start, int heute, int tage, float schwelle) {
  if (std::isnan(x) || x < 0.0f) x = 0.0f;
  if (ziel < 0.0f) { ziel = x; start = 0; }   // erster Lauf nach dem Flashen: ohne Rampe übernehmen
  if (fabsf(x - ziel) > 0.0005f) {
    const float jetzt = rampe_wert(ziel, von, start, heute, tage);
    if (tage > 0 && x > jetzt * (1.0f + schwelle / 100.0f) + 0.0005f) {
      von = jetzt;
      start = heute;
    } else {
      start = 0;
    }
    ziel = x;
  }
  if (start > 0 && (tage <= 0 || heute - start >= tage)) start = 0;   // Rampe fertig
  return rampe_wert(ziel, von, start, heute, tage);
}

// Rampe von vorne beginnen: von 0 auf die Tagesmenge, heute ist Tag 1. Die
// Menge kann dadurch nur sinken. "Heute gedosiert" bleibt stehen.
inline bool rampe_neu(Kanal &c, int heute, int tage) {
  if (tage <= 0 || heute <= 0 || !(*c.tagesmenge > 0.0f)) return false;
  *c.r_von = 0.0f;
  *c.r_ziel = *c.tagesmenge;
  *c.r_start = heute;
  return true;
}

// Programmtag der Rampe (1 = erster Tag), 0 = keine Rampe.
inline int rampe_tag(const Kanal &k, int heute) {
  if (k.r_start == nullptr || *k.r_start <= 0) return 0;
  return std::max(0, heute - *k.r_start) + 1;
}

// Urlaubsmodus der Pumpe: bis einschließlich Tag "urlaub_bis" (Tage seit
// 1970, 0 = aus) wird nur "urlaub_pct" % der Tagesmenge dosiert.
inline int *urlaub_bis = nullptr;
inline float *urlaub_pct = nullptr;
inline bool urlaub_aktiv(int heute) { return urlaub_bis != nullptr && *urlaub_bis > 0 && heute <= *urlaub_bis; }

// Heute wirksame Tagesmenge (vor dem ersten Durchlauf: die Tagesmenge).
inline float menge_heute(const Kanal &k) { return k.wirk >= 0.0f ? k.wirk : *k.tagesmenge; }

// Menge der Gabe i von n, mit allen Begrenzungen. 0 = nichts zu dosieren.
inline float gabe_menge(const Kanal &k, int i, int n) {
  const float x = menge_heute(k);
  const float rest_tag = x - *k.heute;
  const float rest_max = *k.maximum - *k.heute;
  float m = (i >= n - 1) ? rest_tag : x / (float) n;
  m = std::min(m, rest_tag);
  m = std::min(m, rest_max);
  if (std::isnan(m) || m < MIN_GABE_ML) return 0.0f;
  return m;
}

// Steht in den nächsten "minuten" Minuten (oder schon jetzt) eine Gabe an?
// Kurz vor Mitternacht immer ja, dann beginnt der neue Tag.
inline bool gabe_bald(int jetzt, int minuten) {
  if (jetzt + minuten >= 1440) return true;
  for (auto &c : kanal) {
    if (!c.aktiv->state) continue;
    const int n = anzahl_gaben(c), i = *c.erledigt;
    if (i >= n) continue;
    const int soll = vor_licht(c) ? licht_gabe_minute(*licht_an, vorlauf_min(c))
                                  : gabe_minute(zeit_minute(c.erste), zeit_minute(c.letzte), n, i) + c.versatz;
    if (soll >= 0 && soll <= jetzt + minuten) return true;
  }
  return false;
}

// Standschutz starten, falls ein Kanal lange genug stillstand. "einheit" =
// Sekunden pro Tag (nur zum Testen kleiner). Aufruf nur bei gültiger Uhrzeit,
// ohne Not-Aus und NACH dem Zeitplan, damit eine fällige Gabe Vorrang hat.
inline void standschutz_pruefen(int jetzt_min, uint32_t einheit) {
  if (lauf.kanal >= 0 || unix_jetzt == 0) return;
  for (int k = 0; k < KANAELE; k++) {
    Kanal &c = kanal[k];
    // Zeitpunkt unbekannt oder in der Zukunft: ab jetzt zählen
    if (*c.bewegt == 0 || *c.bewegt > unix_jetzt) *c.bewegt = unix_jetzt;
  }
  if (esphome::millis() < STAND_NACH_START_MS || gabe_bald(jetzt_min, STAND_ABSTAND_MIN)) return;
  for (int k = 0; k < KANAELE; k++) {
    Kanal &c = kanal[k];
    if (!*c.stand_an || unix_jetzt - *c.bewegt < (uint32_t) *c.stand_tage * einheit) continue;
    if (stand_sperre[k] != 0 && esphome::millis() - stand_sperre[k] < STAND_SPERRE_MS) continue;
    lauf = Lauf();
    lauf.kanal = k;
    lauf.art = ART_STANDSCHUTZ;
    lauf.schritte = STAND_SCHRITTE;
    lauf.stufe = 0;   // immer langsam
    lauf.phase = PHASE_WARTEN;
    lauf.t0 = esphome::millis();
    // Vorab in den Flash: Ein Stromausfall wird so erkannt und nicht wiederholt.
    lauf.bewegt_alt = *c.bewegt;
    *c.bewegt = unix_jetzt;
    *stand_laeuft = k + 1;
    ESP_LOGI("dosierung", "Kanal %d: Standschutz vorbereitet (%d Schritte zurück und vor)", k + 1, (int) STAND_SCHRITTE);
    return;
  }
}

// Nach dem Start: War ein Standschutz beim Ausschalten noch nicht fertig?
inline void standschutz_nach_start() {
  if (*stand_laeuft < 1 || *stand_laeuft > KANAELE) return;
  ESP_LOGW("dosierung", "Kanal %d: Standschutz durch Neustart unterbrochen, wird nicht nachgeholt", *stand_laeuft);
  *stand_abbruch |= 1 << (*stand_laeuft - 1);
  *stand_laeuft = 0;
}

// Vorgang vorbereiten. Bei einer Dosis wird die Menge sofort gebucht.
// Der Motor startet erst nach FLASH_WARTEZEIT_MS (siehe lauf_ueberwachen).
inline bool lauf_vorbereiten(int k, int art, float ml) {
  if (k < 0 || k >= KANAELE || lauf.kanal >= 0) return false;
  Kanal &c = kanal[k];
  const int stufe = tempo_stufe(c);
  float kal = kal_wert(c, stufe);
  if (std::isnan(ml) || ml <= 0.0f) return false;
  if (kal <= 0.0f) {
    if (art == ART_DOSIS) {
      ESP_LOGW("dosierung", "Kanal %d: Geschwindigkeit %s ist nicht kalibriert, Gabe nicht dosiert", k + 1,
               TEMPO_NAME[stufe]);
      return false;
    }
    // Füllen und Kalibrierlauf gehen auch ohne Kalibrierung: Wert einer anderen,
    // schon kalibrierten Stufe nehmen (fördert fast gleich), sonst den Startwert.
    kal = KAL_START;
    for (int s : {2, 1, 0})
      if (kal_wert(c, s) > 0.0f) { kal = kal_wert(c, s); break; }
  }
  if (art == ART_KALIBRIEREN) {
    kal_lauf_stufe[k] = stufe;
    kal_lauf_wert[k] = kal;
  }
  if (art == ART_DOSIS) *c.heute += ml;
  lauf = Lauf();
  lauf.kanal = k;
  lauf.art = art;
  lauf.ml = ml;
  lauf.schritte = (int32_t) lroundf(ml * kal);
  lauf.stufe = stufe;
  lauf.kal = kal;
  lauf.phase = PHASE_WARTEN;
  lauf.t0 = esphome::millis();
  ESP_LOGI("dosierung", "Kanal %d: %s %.2f ml (%ld Schritte) vorbereitet", k + 1, ART_NAME[art], ml,
           (long) lauf.schritte);
  return true;
}

// Restmenge um die geförderte Menge verringern (nur wenn sie bekannt ist).
inline void rest_abziehen(int k, float ml) {
  if (lauf.art == ART_ENTLEEREN) return;   // läuft zurück in die Flasche
  if (k < 0 || k >= KANAELE || kanal[k].rest == nullptr || std::isnan(ml) || ml <= 0.0f) return;
  float &r = *kanal[k].rest;
  if (std::isnan(r) || r < 0.0f) return;
  r = std::max(0.0f, r - ml);
}

// Ansaugen oder Entleeren vorbereiten: schnell, höchstens "sekunden". Die Menge ist erst am
// Ende bekannt (geförderte Schritte geteilt durch die Kalibrierung).
inline bool ansaugen_vorbereiten(int k, float sekunden, int art = ART_ANSAUGEN) {
  if (k < 0 || k >= KANAELE || lauf.kanal >= 0) return false;
  Kanal &c = kanal[k];
  if (std::isnan(sekunden) || sekunden < 1.0f) return false;
  float kal = kal_wert(c, 2);
  if (kal <= 0.0f) {
    kal = KAL_START;
    for (int s : {1, 0})
      if (kal_wert(c, s) > 0.0f) { kal = kal_wert(c, s); break; }
  }
  lauf = Lauf();
  lauf.kanal = k;
  lauf.art = art;
  lauf.stufe = 2;
  lauf.kal = kal;
  lauf.limit_ms = (uint32_t) (sekunden * 1000.0f);
  lauf.schritte = (int32_t) (TEMPO_SCHRITTE[2] * (sekunden + 2.0f));   // Ziel liegt hinter der Zeitgrenze
  lauf.ml = (float) lauf.schritte / kal;
  lauf.phase = PHASE_WARTEN;
  lauf.t0 = esphome::millis();
  ESP_LOGI("dosierung", "Kanal %d: %s vorbereitet, höchstens %.0f s", k + 1, ART_NAME[art], sekunden);
  if (art == ART_ENTLEEREN && c.aktiv->state) {   // vor dem Start, damit es auch einen Stromausfall überlebt
    c.aktiv->turn_off();
    ESP_LOGW("dosierung", "Kanal %d ausgeschaltet, nach dem Ansaugen wieder aktivieren", k + 1);
  }
  return true;
}

// Ansaugen oder Entleeren anhalten (Taste "Stopp"). Vor dem Start wird nur abgebrochen.
inline void ansaugen_stoppen(int k) {
  if (lauf.kanal != k || (lauf.art != ART_ANSAUGEN && lauf.art != ART_ENTLEEREN)) return;
  if (lauf.phase == PHASE_WARTEN) {
    ESP_LOGI("dosierung", "Kanal %d: %s vor dem Start abgebrochen", k + 1, ART_NAME[lauf.art]);
    lauf = Lauf();
    return;
  }
  Kanal &c = kanal[k];
  c.motor->set_target(c.motor->current_position);   // bremst ab, Ende im Überwachungsintervall
  ESP_LOGI("dosierung", "Kanal %d: %s gestoppt", k + 1, ART_NAME[lauf.art]);
}

// Gemessene Menge des letzten Kalibrierlaufs übernehmen. Gerechnet wird mit
// dem Wert, mit dem der Lauf lief, gespeichert in genau dessen Stufe.
// Gibt den neuen Wert zurück, 0 = abgelehnt.
inline float kalibrierung_uebernehmen(int k, float gemessen) {
  if (k < 0 || k >= KANAELE) return 0.0f;
  // Untergrenze 0,5 ml: Der allererste Lauf mit dem Startwert fördert oft
  // deutlich weniger als 10 ml. Dann einfach ein zweites Mal kalibrieren.
  if (std::isnan(gemessen) || gemessen < 0.5f || gemessen > 50.0f) {
    ESP_LOGW("sicherheit", "Kanal %d: gemessene Menge %.1f ml unplausibel (erlaubt 0,5 bis 50 ml)", k + 1, gemessen);
    return 0.0f;
  }
  const int s = kal_lauf_stufe[k];
  if (s < 0 || s > 2) {
    ESP_LOGW("sicherheit", "Kanal %d: erst einen Kalibrierlauf machen, dann die gemessene Menge übernehmen", k + 1);
    return 0.0f;
  }
  if (lauf.kanal == k) {
    ESP_LOGW("sicherheit", "Kanal %d: Kalibrierlauf läuft noch, erst danach übernehmen", k + 1);
    return 0.0f;
  }
  const float alt = kal_lauf_wert[k];
  const float neu = roundf(alt * KALIBRIER_ML / gemessen);
  *kanal[k].kal[s] = neu;
  kal_lauf_stufe[k] = -1;
  ESP_LOGW("sicherheit", "Kanal %d: Kalibrierung (%s) %.0f -> %.0f Schritte/ml (gemessen %.1f statt 10 ml)", k + 1,
           TEMPO_NAME[s], alt, neu, gemessen);
  return neu;
}

// Kanäle mit abgeschlossenem Kalibrierlauf, der noch übernommen werden kann (Bit k).
inline int kal_bereit_maske() {
  int m = 0;
  for (int k = 0; k < KANAELE; k++)
    if (kal_lauf_stufe[k] >= 0 && lauf.kanal != k) m |= 1 << k;
  return m;
}

// Bisher geförderte Menge des laufenden Vorgangs.
inline float lauf_gefoerdert() {
  if (lauf.kanal < 0 || lauf.phase != PHASE_LAEUFT) return 0.0f;
  const Kanal &c = kanal[lauf.kanal];
  return (float) std::abs(c.motor->current_position - lauf.start) / lauf.kal;
}

// Vorgang abbrechen (Not-Aus, Zeitüberschreitung). Bei einer Dosis wird die
// Buchung auf die tatsächlich geförderte Menge korrigiert.
// Letzter Abbruch, sichert packages/pumpe_spuren.yaml im Flash.
inline std::string letzter_fehler;

inline void lauf_abbrechen(const char *grund) {
  for (auto &c : kanal)
    if (c.motor != nullptr) c.motor->set_target(c.motor->current_position);
  if (lauf.kanal < 0) return;
  Kanal &c = kanal[lauf.kanal];
  letzter_fehler = "Kanal " + std::to_string(lauf.kanal + 1) + ": " + grund;
  if (lauf.art == ART_STANDSCHUTZ) {
    if (lauf.phase == PHASE_LAEUFT) {
      *stand_abbruch |= 1 << lauf.kanal;
    } else {   // noch nicht bewegt: später neu versuchen
      *c.bewegt = lauf.bewegt_alt;
      stand_sperre[lauf.kanal] = std::max<uint32_t>(1, esphome::millis());
    }
    *stand_laeuft = 0;
    ESP_LOGW("dosierung", "Kanal %d: Standschutz abgebrochen (%s), wird nicht nachgeholt", lauf.kanal + 1, grund);
    lauf = Lauf();
    return;
  }
  const float gefoerdert = lauf_gefoerdert();
  if (lauf.phase == PHASE_LAEUFT) bewegt_merken(lauf.kanal);
  if (lauf.art == ART_DOSIS) {
    const float nicht_gefoerdert = lauf.ml - gefoerdert;
    if (nicht_gefoerdert > 0.0f) *c.heute -= nicht_gefoerdert;
    if (*c.heute < 0.0f) *c.heute = 0.0f;
  }
  rest_abziehen(lauf.kanal, gefoerdert);
  ESP_LOGW("dosierung", "Kanal %d: Vorgang abgebrochen (%s), gefördert %.2f von %.2f ml", lauf.kanal + 1, grund,
           gefoerdert, lauf.ml);
  lauf = Lauf();
}

// ======================================================================
// TMC2209 per UART (BIGTREETECH TMC2209 V1.3, Messwiderstand 0,11 Ohm)
//
// Alle vier Treiber hängen an einer Eindrahtleitung (TX über 1 kOhm, RX
// direkt). Deshalb kommt jedes gesendete Byte als Echo zurück.
// Adressen 0 bis 3 über MS1/MS2 = Kanal 1 bis 4.
//
// Warum vor JEDEM Lauf konfiguriert und zurückgelesen wird:
// Ohne gültige UART-Einstellung bestimmen MS1/MS2 die Mikroschritte. Für
// Kanal 1 wären das 8 statt 16, die Pumpe würde also die DOPPELTE Menge
// fördern. Darum wird vor jedem Lauf geschrieben und zurückgelesen. Stimmt
// etwas nicht, wird nicht gepumpt.
// ======================================================================

static const float TMC_RSENSE = 0.11f;     // Ohm (BTT TMC2209 V1.3)
static const int TMC_MIKROSCHRITTE = 16;   // MRES = 4
static const uint8_t TMC_GCONF = 0x00;
static const uint8_t TMC_IHOLD_IRUN = 0x10;
static const uint8_t TMC_CHOPCONF = 0x6C;

// GCONF: pdn_disable (UART statt Standby-Pin), mstep_reg_select (Mikroschritte
// aus Register statt MS1/MS2), multistep_filt. StealthChop bleibt aktiv.
static const uint32_t TMC_GCONF_WERT = (1u << 6) | (1u << 7) | (1u << 8);
// CHOPCONF: toff=3, hstrt=5, vsense=1 (Strom höchstens ca. 0,98 A),
// MRES=4 (16 Mikroschritte), intpol=1 (intern auf 256 interpoliert).
static const uint32_t TMC_CHOPCONF_WERT = 0x00000053u | (1u << 17) | (4u << 24) | (1u << 28);

inline uint8_t tmc_crc(const uint8_t *daten, size_t laenge) {
  uint8_t crc = 0;
  for (size_t i = 0; i < laenge; i++) {
    uint8_t b = daten[i];
    for (int j = 0; j < 8; j++) {
      if ((crc >> 7) ^ (b & 0x01)) crc = (uint8_t) ((crc << 1) ^ 0x07);
      else crc = (uint8_t) (crc << 1);
      b >>= 1;
    }
  }
  return crc;
}

// Empfangspuffer leeren.
inline void tmc_leeren(esphome::uart::UARTComponent *u) {
  uint8_t b;
  while (u->available() > 0) u->read_byte(&b);
}

// n Bytes lesen, höchstens warte_ms warten.
inline bool tmc_empfangen(esphome::uart::UARTComponent *u, uint8_t *ziel, size_t n, uint32_t warte_ms) {
  const uint32_t start = esphome::millis();
  size_t i = 0;
  while (i < n) {
    if (u->available() > 0) {
      u->read_byte(&ziel[i++]);
    } else if (esphome::millis() - start > warte_ms) {
      return false;
    } else {
      esphome::delay(1);
    }
  }
  return true;
}

inline void tmc_schreiben(esphome::uart::UARTComponent *u, uint8_t adresse, uint8_t reg, uint32_t wert) {
  uint8_t d[8] = {0x05, adresse, (uint8_t) (reg | 0x80), (uint8_t) (wert >> 24), (uint8_t) (wert >> 16),
                  (uint8_t) (wert >> 8), (uint8_t) wert, 0};
  d[7] = tmc_crc(d, 7);
  tmc_leeren(u);
  u->write_array(d, 8);
  u->flush();
  uint8_t echo[8];
  tmc_empfangen(u, echo, 8, 10);  // eigenes Echo verwerfen
}

inline bool tmc_lesen(esphome::uart::UARTComponent *u, uint8_t adresse, uint8_t reg, uint32_t *wert) {
  uint8_t anfrage[4] = {0x05, adresse, reg, 0};
  anfrage[3] = tmc_crc(anfrage, 3);
  tmc_leeren(u);
  u->write_array(anfrage, 4);
  u->flush();
  uint8_t antwort[12];  // 4 Bytes Echo + 8 Bytes Antwort
  if (!tmc_empfangen(u, antwort, 12, 20)) return false;
  const uint8_t *a = antwort + 4;
  if (a[0] != 0x05 || a[1] != 0xFF || a[2] != reg || tmc_crc(a, 7) != a[7]) return false;
  *wert = ((uint32_t) a[3] << 24) | ((uint32_t) a[4] << 16) | ((uint32_t) a[5] << 8) | a[6];
  return true;
}

// Stromwert CS (0..31) für den gewünschten Effektivstrom bei vsense=1.
inline uint8_t tmc_cs(float ampere) {
  const float i_max = 0.180f / (TMC_RSENSE + 0.02f) / 1.41421f;  // ca. 0,98 A
  int cs = (int) lroundf(ampere / i_max * 32.0f) - 1;
  if (cs < 0) cs = 0;
  if (cs > 31) cs = 31;
  return (uint8_t) cs;
}

inline float tmc_ampere(uint8_t cs) { return (cs + 1) / 32.0f * 0.180f / (TMC_RSENSE + 0.02f) / 1.41421f; }

// Treiber konfigurieren und zurücklesen. true = Einstellung bestätigt.
inline bool tmc_konfigurieren(esphome::uart::UARTComponent *u, uint8_t adresse, float ampere) {
  const uint8_t irun = tmc_cs(ampere);
  const uint8_t ihold = irun / 4;
  const uint32_t ihold_irun = ihold | ((uint32_t) irun << 8) | (4u << 16);
  tmc_schreiben(u, adresse, TMC_GCONF, TMC_GCONF_WERT);
  tmc_schreiben(u, adresse, TMC_CHOPCONF, TMC_CHOPCONF_WERT);
  tmc_schreiben(u, adresse, TMC_IHOLD_IRUN, ihold_irun);
  uint32_t gconf = 0, chopconf = 0;
  if (!tmc_lesen(u, adresse, TMC_GCONF, &gconf) || !tmc_lesen(u, adresse, TMC_CHOPCONF, &chopconf)) {
    ESP_LOGE("tmc", "Treiber %u antwortet nicht (12 V an? UART-Leitung? Adresse?)", adresse);
    return false;
  }
  const uint32_t g_maske = (1u << 6) | (1u << 7);
  const uint32_t c_maske = (0xFu << 24) | (1u << 17) | 0x0Fu;  // MRES, vsense, toff
  if ((gconf & g_maske) != (TMC_GCONF_WERT & g_maske) || (chopconf & c_maske) != (TMC_CHOPCONF_WERT & c_maske)) {
    ESP_LOGE("tmc", "Treiber %u: Einstellung nicht übernommen (GCONF=0x%08X CHOPCONF=0x%08X)", adresse,
             (unsigned) gconf, (unsigned) chopconf);
    return false;
  }
  ESP_LOGD("tmc", "Treiber %u bestätigt: %d Mikroschritte, %.2f A", adresse, TMC_MIKROSCHRITTE, tmc_ampere(irun));
  return true;
}

// ----------------------------------------------------------------------
// Blockade-Erkennung mit StallGuard4 (TMC2209)
//
// SG_RESULT (0..510) ist ein Maß für die Restreserve des Motors: je kleiner,
// desto höher die Last. Ein abgeknickter oder verstopfter Schlauch oder ein
// blockierter Pumpenkopf lässt den Wert stark fallen. Liegt er während eines
// Laufs mehrmals hintereinander auf oder unter der Schwelle, wird der Kanal
// gestoppt und abgeschaltet (Meldung "Kanal x blockiert").
//
// Ab Werk AUS (Schwelle 0): Die passende Schwelle hängt von Motor, Strom,
// Geschwindigkeit und Schlauch ab und muss an der aufgebauten Pumpe ermittelt
// werden (Sensor "Last (StallGuard)" beim normalen Lauf ablesen, Schwelle
// deutlich darunter setzen). Bei der langsamen Stufe (7,5 U/min) liefert
// StallGuard im StealthChop-Betrieb oft keine brauchbaren Werte; dann gilt
// die Erkennung nur für mittel und schnell.
// ----------------------------------------------------------------------

static const uint8_t TMC_TCOOLTHRS = 0x14;
static const uint8_t TMC_SG_RESULT = 0x41;
static const uint32_t SG_ANLAUF_MS = 1500;   // erst nach dem Beschleunigen prüfen
static const int SG_TREFFER = 4;             // so viele Messungen hintereinander (je 250 ms)

inline int sg_treffer = 0;
inline uint32_t sg_letzte_ms = 0;
inline float sg_wert = NAN;                  // zuletzt gelesener SG_RESULT (für die Anzeige)

// StallGuard für alle Geschwindigkeiten freigeben (TSTEP <= TCOOLTHRS).
inline void sg_freigeben(esphome::uart::UARTComponent *u, uint8_t adresse) {
  tmc_schreiben(u, adresse, TMC_TCOOLTHRS, 0xFFFFF);
}

// Während eines Laufs alle 250 ms aufrufen. true = Blockade erkannt.
inline bool sg_pruefen(esphome::uart::UARTComponent *u, float schwelle, uint32_t jetzt) {
  if (lauf.kanal < 0 || lauf.phase != PHASE_LAEUFT) { sg_treffer = 0; return false; }
  if (jetzt - lauf.t0 < SG_ANLAUF_MS || jetzt - sg_letzte_ms < 250) return false;
  sg_letzte_ms = jetzt;
  uint32_t v = 0;
  if (!tmc_lesen(u, (uint8_t) lauf.kanal, TMC_SG_RESULT, &v)) return false;
  sg_wert = (float) (v & 0x3FF);
  if (std::isnan(schwelle) || schwelle <= 0.0f || lauf.stufe == 0) { sg_treffer = 0; return false; }
  if (sg_wert <= schwelle) sg_treffer++;
  else sg_treffer = 0;
  return sg_treffer >= SG_TREFFER;
}

}  // namespace dosierung
