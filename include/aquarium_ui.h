// Gemeinsame Zeichen- und Touch-Funktionen für die Bedienoberfläche des
// Touch-Displays. Bildschirm im Querformat: 480 x 320 Pixel.
//
// Aufteilung der normalen Seiten:
//   y   0 –  39  Kopfzeile (Seitentitel links, Uhrzeit rechts)
//   y  40 – 269  Inhalt der Seite
//   y 270 – 319  Navigationsleiste mit vier Tasten
//                (Start, Dosierung, Licht, Optionen), je 120 Pixel breit
//
// Die Bildschirmtastatur hat keine Navigationsleiste. Sie wird mit
// "OK" (übernehmen) oder "Abbr." (verwerfen) verlassen.
//
// Hier steht nur Zeichnen und Trefferprüfung. Was ein Treffer bewirkt
// (Seite wechseln, Wert speichern), steht im on_touch von touch-display.yaml.

#pragma once

#include "esphome.h"
#include "datum.h"
#include "empfang.h"
#include "lichtgruppen.h"
#include "standschutz.h"
#include "dosierzeiten.h"
#include "drehrichtung.h"
#include "schlauchwechsel.h"
#include "einschleichen.h"
#include <string>
#include <vector>

namespace aquarium_ui {

using esphome::Color;
using esphome::ESPTime;
using esphome::display::BaseFont;
using esphome::display::Display;
using esphome::display::TextAlign;

static const int BREITE = 480;
static const int HOEHE = 320;
static const int KOPF_H = 40;
static const int NAV_Y = 270;
static const int NAV_TASTEN = 4;
static const int RAND = 12;

static const Color FARBE_KOPF(20, 45, 70);
static const Color FARBE_TASTE(45, 45, 50);
static const Color FARBE_AKTIV(0, 120, 180);
static const Color FARBE_RAHMEN(90, 90, 100);
static const Color FARBE_GRAU(160, 160, 160);
static const Color FARBE_WARNUNG(255, 160, 0);
static const Color FARBE_OK(60, 200, 90);
static const Color FARBE_TASTE_OK(0, 130, 60);
// Abbrechen ist eine sichere Handlung und nutzt die normale Taste (FARBE_TASTE).
// Rot bleibt dem Not-Aus vorbehalten.

// Feste Farbe je Dosierkanal (bewusst verschieden von den Statusfarben
// Rot/Orange/Grün): Kanal 1 Hellblau, 2 Violett, 3 Türkis, 4 Pink.
static const Color FARBE_KANAL[4] = {Color(60, 160, 255), Color(170, 90, 255), Color(0, 200, 170),
                                     Color(255, 90, 150)};
inline Color kanal_farbe(int kanal) { return FARBE_KANAL[(kanal - 1) & 3]; }
// Deaktivierte Kanäle in Grau: deutlich gedämpft, aber lesbar (8 : 1 auf Schwarz).
inline Color kanal_farbe_aus(int kanal) {
  (void) kanal;
  return FARBE_GRAU;
}

// ------------------------------------------------------------ Allgemein

static const Color FARBE_NOTAUS(200, 0, 0);
static const Color FARBE_NOTAUS_AKTIV(255, 200, 0);
static const Color FARBE_NOTAUS_GESENDET(255, 120, 0);

// Kopfzeile mit Seitentitel und Uhrzeit. Bei aktivem Not-Aus rot.
// mit_uhr = false auf der Startseite, dort steht die Uhrzeit schon groß.
inline void kopfzeile(Display &it, BaseFont *schrift, const char *titel, ESPTime zeit, bool not_aus = false,
                      bool mit_uhr = true) {
  it.filled_rectangle(0, 0, BREITE, KOPF_H, not_aus ? FARBE_NOTAUS : FARBE_KOPF);
  // Ein unbestätigter Befehl ersetzt auf jeder Seite den Titel
  if (funkwache::befehl_fehlt)
    it.print(RAND, KOPF_H / 2, schrift, FARBE_WARNUNG, TextAlign::CENTER_LEFT, "Befehl nicht angekommen");
  else
    it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, titel);
  if (!mit_uhr) return;
  if (zeit.is_valid()) {
    it.strftime(BREITE - RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_RIGHT, "%H:%M", zeit);
  } else {
    it.print(BREITE - RAND, KOPF_H / 2, schrift, FARBE_GRAU, TextAlign::CENTER_RIGHT, "--:--");
  }
}

// Navigationsleiste. aktiv: 0 = Start, 1 = Dosierung, 2 = Licht, 3 = Optionen.
inline void navigation(Display &it, BaseFont *schrift, int aktiv) {
  static const char *const NAMEN[NAV_TASTEN] = {"Start", "Dosierung", "Licht", "Optionen"};
  const int tb = BREITE / NAV_TASTEN;
  const int th = HOEHE - NAV_Y;
  for (int i = 0; i < NAV_TASTEN; i++) {
    const int x = i * tb;
    it.filled_rectangle(x + 3, NAV_Y + 4, tb - 6, th - 8, i == aktiv ? FARBE_AKTIV : FARBE_TASTE);
    it.print(x + tb / 2, NAV_Y + th / 2, schrift, Color::WHITE, TextAlign::CENTER, NAMEN[i]);
  }
}

// Welche Navigationstaste wurde getroffen? -1 = keine.
inline int navigation_treffer(int x, int y) {
  if (y < NAV_Y) return -1;
  int i = x / (BREITE / NAV_TASTEN);
  if (i < 0) i = 0;
  if (i >= NAV_TASTEN) i = NAV_TASTEN - 1;
  return i;
}

// Kachel mit Überschrift und einem Statuswert.
inline void statuskachel(Display &it, BaseFont *schrift, int x, int y, int b, int h, const char *titel,
                         const char *wert, Color wert_farbe) {
  it.rectangle(x, y, b, h, FARBE_RAHMEN);
  it.print(x + b / 2, y + h / 3, schrift, FARBE_GRAU, TextAlign::CENTER, titel);
  it.print(x + b / 2, y + (2 * h) / 3, schrift, wert_farbe, TextAlign::CENTER, wert);
}

// Drei Signalbalken, 18 x 14 Pixel (Stufen und Farben: include/empfang.h).
inline void balken(Display &it, int x, int y, float dbm) {
  const int s = empfang::stufe(dbm);
  for (int i = 0; i < 3; i++) {
    const int h = 6 + 4 * i;
    if (i < s) it.filled_rectangle(x + 7 * i, y + 14 - h, 4, h, Color(empfang::farbe(dbm)));
    else it.rectangle(x + 7 * i, y + 14 - h, 4, h, FARBE_RAHMEN);
  }
}

// Kleine Tageskurve des Lichts: geplanter Verlauf blass, echter Verlauf
// (je 5 Minuten, -1 = kein Wert) türkis bis jetzt, gelber Punkt = echter Wert jetzt.
// plan(minute) liefert den geplanten Wert 0..1 oder NAN.
template<typename PLAN>
inline void lichtkurve(Display &it, int x, int y, int b, int h, const int8_t *verlauf, int n, float jetzt,
                       float wert, PLAN plan) {
  auto py = [&](float w) { return y + h - 3 - (int) (std::min(std::max(w, 0.0f), 1.0f) * (h - 6)); };
  const Color blass(70, 95, 110), tuerkis(34, 195, 176), gelb(242, 201, 76);
  int lx = 0, ly = 0;
  bool offen = false;
  for (int i = 0; i <= 48; i++) {
    const float w = plan(1440.0f * i / 48);
    if (std::isnan(w)) { offen = false; continue; }
    const int xx = x + b * i / 48, yy = py(w);
    if (offen) it.line(lx, ly, xx, yy, blass);
    lx = xx; ly = yy; offen = true;
  }
  offen = false;
  for (int i = 0; i < n; i++) {
    const float m = i * 5.0f + 2.5f;
    if (m > jetzt) break;
    if (verlauf[i] < 0) { offen = false; continue; }
    const int xx = x + (int) (b * m / 1440.0f), yy = py(verlauf[i] / 100.0f);
    if (offen) { it.line(lx, ly, xx, yy, tuerkis); it.line(lx, ly - 1, xx, yy - 1, tuerkis); }
    lx = xx; ly = yy; offen = true;
  }
  if (std::isnan(wert)) return;
  const int px = x + (int) (b * jetzt / 1440.0f), pyy = py(wert / 100.0f);
  if (offen) { it.line(lx, ly, px, pyy, tuerkis); it.line(lx, ly - 1, px, pyy - 1, tuerkis); }
  it.filled_circle(px, pyy, 3, gelb);
}

// Balken mit Rahmen. anteil von 0.0 bis 1.0, NAN = kein Wert (nur Rahmen).
inline void balken(Display &it, int x, int y, int b, int h, float anteil, Color farbe) {
  it.rectangle(x, y, b, h, FARBE_RAHMEN);
  if (std::isnan(anteil)) return;
  if (anteil < 0.0f) anteil = 0.0f;
  if (anteil > 1.0f) anteil = 1.0f;
  const int fuellung = (int) ((b - 4) * anteil);
  if (fuellung > 0) it.filled_rectangle(x + 2, y + 2, fuellung, h - 4, farbe);
}

// Deutscher Wochentag. ESPTime::day_of_week: 1 = Sonntag ... 7 = Samstag.
inline const char *wochentag(const ESPTime &zeit) {
  static const char *const TAGE[7] = {"Sonntag", "Montag", "Dienstag", "Mittwoch",
                                      "Donnerstag", "Freitag", "Samstag"};
  if (zeit.day_of_week < 1 || zeit.day_of_week > 7) return "";
  return TAGE[zeit.day_of_week - 1];
}

// ------------------------------------------------------------ Not-Aus

// Statuskacheln der Startseite (Lage wie in touch-display.yaml, seite_start):
// 0 = Dosierpumpe, 1 = Licht, 2 = WLAN, -1 = keine.
static const int START_KACHEL_Y = 185;
static const int START_KACHEL_H = 76;
inline int start_kachel_treffer(int x, int y) {
  const int kb = (BREITE - 4 * 8) / 3;
  if (y < START_KACHEL_Y || y >= START_KACHEL_Y + START_KACHEL_H) return -1;
  for (int i = 0; i < 3; i++)
    if (x >= 8 + i * (kb + 8) && x < 8 + i * (kb + 8) + kb) return i;
  return -1;
}

// Großer Not-Aus-Knopf auf der Startseite, rechte Hälfte.
static const int NOTAUS_X = 250;
static const int NOTAUS_Y = 48;
static const int NOTAUS_B = BREITE - NOTAUS_X - 8;
static const int NOTAUS_H = 128;  // bis y = 176

inline bool notaus_treffer(int x, int y) {
  // etwas großzügiger als der gezeichnete Knopf
  return x >= NOTAUS_X - 6 && x < NOTAUS_X + NOTAUS_B + 8 && y >= NOTAUS_Y - 6 && y < NOTAUS_Y + NOTAUS_H + 6;
}

// Nicht ausgelöst: rot, "NOT-AUS". Ausgelöst (von der Pumpe gemeldet): gelb,
// "NOT-AUS AKTIV". Ohne Verbindung zur Pumpe bleibt er rot und auslösbar,
// mit Hinweis; der Befehl wird gesendet, sobald die Verbindung steht.
// wartet = auf dem Display gedrückt, von der Pumpe noch nicht bestätigt:
// orange "NOT-AUS GESENDET", damit sofort sichtbar ist, dass der Tipp ankam.
inline void notaus_knopf(Display &it, BaseFont *gross, BaseFont *klein, bool aktiv, bool verbunden,
                         bool wartet = false, bool fehlt = false) {
  const int mx = NOTAUS_X + NOTAUS_B / 2;
  if (!aktiv && wartet) {
    it.filled_rectangle(NOTAUS_X, NOTAUS_Y, NOTAUS_B, NOTAUS_H, FARBE_NOTAUS_GESENDET);
    it.print(mx, NOTAUS_Y + 32, gross, Color::BLACK, TextAlign::CENTER, "NOT-AUS");
    it.print(mx, NOTAUS_Y + 72, gross, Color::BLACK, TextAlign::CENTER, "GESENDET");
    it.print(mx, NOTAUS_Y + 108, klein, Color::BLACK, TextAlign::CENTER,
             fehlt ? "Taster an Pumpe!" : (verbunden ? "wartet auf Pumpe" : "Pumpe nicht verbunden"));
  } else if (!aktiv) {
    it.filled_rectangle(NOTAUS_X, NOTAUS_Y, NOTAUS_B, NOTAUS_H, FARBE_NOTAUS);
    it.rectangle(NOTAUS_X, NOTAUS_Y, NOTAUS_B, NOTAUS_H, Color::WHITE);
    it.print(mx, NOTAUS_Y + 50, gross, Color::WHITE, TextAlign::CENTER, "NOT-AUS");
    it.print(mx, NOTAUS_Y + 96, klein, verbunden ? Color::WHITE : FARBE_NOTAUS_AKTIV, TextAlign::CENTER,
             verbunden ? "alle Pumpen stoppen" : "Pumpe nicht verbunden");
  } else {
    it.filled_rectangle(NOTAUS_X, NOTAUS_Y, NOTAUS_B, NOTAUS_H, FARBE_NOTAUS_AKTIV);
    it.print(mx, NOTAUS_Y + 32, gross, Color::BLACK, TextAlign::CENTER, "NOT-AUS");
    it.print(mx, NOTAUS_Y + 72, gross, Color::BLACK, TextAlign::CENTER, "AKTIV");
    it.print(mx, NOTAUS_Y + 108, klein, Color::BLACK, TextAlign::CENTER, "antippen zum Freigeben");
  }
}

// Rückfrage-Seite "Not-Aus aufheben?": zwei Tasten unten.
// "Freigeben" liegt bewusst NICHT dort, wo der Not-Aus-Knopf war,
// damit ein doppeltes Antippen nicht versehentlich freigibt.
static const int FRAGE_Y = 196;
static const int FRAGE_H = 66;
static const int FRAGE_B = (BREITE - 3 * RAND) / 2;
static const int FRAGE_ABBRUCH_X = RAND;
static const int FRAGE_FREIGABE_X = 2 * RAND + FRAGE_B;

// 0 = daneben, 1 = Abbrechen, 2 = Freigeben
inline int frage_treffer(int x, int y) {
  if (y < FRAGE_Y || y >= FRAGE_Y + FRAGE_H) return 0;
  if (x >= FRAGE_ABBRUCH_X && x < FRAGE_ABBRUCH_X + FRAGE_B) return 1;
  if (x >= FRAGE_FREIGABE_X && x < FRAGE_FREIGABE_X + FRAGE_B) return 2;
  return 0;
}

inline void notaus_frage(Display &it, BaseFont *schrift) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_NOTAUS);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, "Not-Aus aufheben?");
  it.print(BREITE / 2, 80, schrift, Color::WHITE, TextAlign::CENTER, "Danach darf die Dosierpumpe wieder");
  it.print(BREITE / 2, 110, schrift, Color::WHITE, TextAlign::CENTER, "nach Zeitplan dosieren.");
  it.print(BREITE / 2, 150, schrift, FARBE_GRAU, TextAlign::CENTER, "Ist die Ursache behoben?");
  it.filled_rectangle(FRAGE_ABBRUCH_X, FRAGE_Y, FRAGE_B, FRAGE_H, FARBE_TASTE);
  it.print(FRAGE_ABBRUCH_X + FRAGE_B / 2, FRAGE_Y + FRAGE_H / 2, schrift, Color::WHITE, TextAlign::CENTER,
           "Abbrechen");
  it.filled_rectangle(FRAGE_FREIGABE_X, FRAGE_Y, FRAGE_B, FRAGE_H, FARBE_TASTE_OK);
  it.print(FRAGE_FREIGABE_X + FRAGE_B / 2, FRAGE_Y + FRAGE_H / 2, schrift, Color::WHITE, TextAlign::CENTER,
           "Freigeben");
}

// ------------------------------------------------------------ Dosierseite

static const int DOS_Y0 = 48;  // Oberkante der ersten Kanalzeile
static const int DOS_H = 55;   // Höhe einer Kanalzeile
static const int DOS_KANAELE = 4;

// Welche Kanalzeile wurde getroffen? -1 = keine. 0 = Kanal 1 ...
inline int dosierung_treffer(int y) {
  if (y < DOS_Y0 - 4 || y >= DOS_Y0 - 4 + DOS_KANAELE * DOS_H) return -1;
  return (y - (DOS_Y0 - 4)) / DOS_H;
}

// ------------------------------------------------------------ Dosierzeiten
// Taste "Zeiten" in der Kopfzeile der Dosierseite
static const int DZ_TASTE_X = 300, DZ_TASTE_B = 100;
inline void dosierzeiten_taste(Display &it, BaseFont *schrift) {
  it.filled_rectangle(DZ_TASTE_X, 3, DZ_TASTE_B, KOPF_H - 6, FARBE_TASTE);
  it.print(DZ_TASTE_X + DZ_TASTE_B / 2, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Zeiten");
}
inline bool dosierzeiten_taste_treffer(int x, int y) {
  return y < KOPF_H && x >= DZ_TASTE_X - 8 && x < DZ_TASTE_X + DZ_TASTE_B + 8;
}

// ------------------------------------------------------------ Optionsseite

static const int OPT_ORT_Y = 46;     // Zeile Wetterort: y 46 – 97
static const int OPT_ORT_H = 52;
static const int OPT_ZEILE_Y0 = 104; // erste Plus/Minus-Zeile
static const int OPT_ZEILE_H = 40;   // 3 Zeilen bis y = 224
static const int OPT_ZEILEN = 3;
static const int PM_MINUS_X = 280;
static const int PM_PLUS_X = 420;
static const int PM_B = 50;

// Zeile mit Beschriftung links und [-] Wert [+] rechts, an beliebiger Stelle.
// blass = Wert gilt gerade nicht (graue Schrift), bleibt aber einstellbar.
inline void plusminus_bei(Display &it, BaseFont *schrift, int y, int h, const char *beschriftung,
                          const char *wert, bool blass = false) {
  const int my = y + h / 2;
  const Color tf = blass ? FARBE_GRAU : Color::WHITE;
  it.print(RAND, my, schrift, tf, TextAlign::CENTER_LEFT, beschriftung);
  it.filled_rectangle(PM_MINUS_X, y + 4, PM_B, h - 8, FARBE_TASTE);
  it.filled_rectangle(PM_PLUS_X, y + 4, PM_B, h - 8, FARBE_TASTE);
  it.print(PM_MINUS_X + PM_B / 2, my, schrift, Color::WHITE, TextAlign::CENTER, "-");
  it.print(PM_PLUS_X + PM_B / 2, my, schrift, Color::WHITE, TextAlign::CENTER, "+");
  it.print((PM_MINUS_X + PM_B + PM_PLUS_X) / 2, my, schrift, tf, TextAlign::CENTER, wert);
}

// Plus/Minus-Zeile im Raster der Optionsseite.
inline void plusminus(Display &it, BaseFont *schrift, int zeile, const char *beschriftung, const char *wert) {
  plusminus_bei(it, schrift, OPT_ZEILE_Y0 + zeile * OPT_ZEILE_H, OPT_ZEILE_H, beschriftung, wert);
}

// Welche Plus/Minus-Zeile wurde getroffen? -1 = keine.
inline int plusminus_zeile(int y) {
  if (y < OPT_ZEILE_Y0 || y >= OPT_ZEILE_Y0 + OPT_ZEILEN * OPT_ZEILE_H) return -1;
  return (y - OPT_ZEILE_Y0) / OPT_ZEILE_H;
}

// -1 = Minus, +1 = Plus, 0 = daneben. Etwas großzügiger als die Tasten.
inline int plusminus_richtung(int x) {
  if (x >= PM_MINUS_X - 10 && x < PM_MINUS_X + PM_B + 8) return -1;
  if (x >= PM_PLUS_X - 8 && x < PM_PLUS_X + PM_B + 10) return 1;
  return 0;
}

inline bool ort_treffer(int y) { return y >= OPT_ORT_Y && y < OPT_ORT_Y + OPT_ORT_H; }

// Drei Tasten unten auf der Optionsseite: "Aquarium", "Geräte und Funk", "Hilfe".
static const int GERAETE_Y = 230;
static const int GERAETE_H = 36;
static const int UNTEN_B = (BREITE - 2 * RAND - 8) / 2;

inline void geraete_taste(Display &it, BaseFont *schrift) {
  const int b = (BREITE - 2 * RAND - 2 * 8) / 3;
  static const char *const TEXT[3] = {"Aquarium", "Geräte und Funk", "Hilfe"};
  for (int i = 0; i < 3; i++) {
    const int x = RAND + i * (b + 8);
    it.filled_rectangle(x, GERAETE_Y, b, GERAETE_H, i == 2 ? FARBE_AKTIV : FARBE_TASTE);
    it.print(x + b / 2, GERAETE_Y + GERAETE_H / 2, schrift, Color::WHITE, TextAlign::CENTER, TEXT[i]);
  }
}
// 0 = daneben, 1 = Aquarium, 2 = Geräte und Funk, 3 = Hilfe
inline int geraete_treffer(int x, int y) {
  if (y < GERAETE_Y - 2 || y >= GERAETE_Y + GERAETE_H + 2) return 0;
  const int b = (BREITE - 2 * RAND - 2 * 8) / 3;
  return std::max(1, std::min(3, (x - RAND + 4) / (b + 8) + 1));
}

// Seite "Aquarium": Wassertyp. 0 = Süßwasser, 1 = Seewasser.
static const int WT_Y = 90;
static const int WT_H = 56;
static const int WT_B = (BREITE - 2 * RAND - 8) / 2;

// Netto-Wassermenge auf der Aquarium-Seite (nur Süßwasser): gilt für alle
// Kanäle. Mit -10/-1/+1/+10 einstellen, "Übernehmen" führt zur Rückfrage.
inline int wa_wert = 0;          // eingestellter Wert (l)
inline int wa_pumpe = 0;         // Wert der Pumpe (l), 0 = unbekannt
static const int WA_Y = 196;     // Zeile mit -10 -1 Wert +1 +10
static const int WA_H = 36;
static const int WA_B = 52;
static const int WA_X[4] = {RAND, RAND + WA_B + 6, BREITE - RAND - 2 * WA_B - 6, BREITE - RAND - WA_B};
static const int WA_SCHRITT[4] = {-10, -1, 1, 10};
static const int WA_OK_Y = 236;  // Taste Übernehmen bis y = 268
static const int WA_OK_H = 32;

inline void wasser_start(float pumpe) {
  wa_pumpe = (std::isnan(pumpe) || pumpe < 1.0f) ? 0 : (int) lroundf(pumpe);
  wa_wert = wa_pumpe > 0 ? wa_pumpe : 100;
}

inline void aquarium_seite(Display &it, BaseFont *schrift, int wassertyp) {
  it.print(RAND, 48, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Wassertyp");
  static const char *const TEXTE[2] = {"Süßwasser", "Seewasser"};
  for (int i = 0; i < 2; i++) {
    const int x = RAND + i * (WT_B + 8);
    it.filled_rectangle(x, WT_Y, WT_B, WT_H, i == wassertyp ? FARBE_AKTIV : FARBE_TASTE);
    it.print(x + WT_B / 2, WT_Y + WT_H / 2, schrift, Color::WHITE, TextAlign::CENTER, TEXTE[i]);
  }
  if (wassertyp == 0) {
    it.print(RAND, 160, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Netto-Wassermenge, gilt für alle Kanäle");
    static const char *const T[4] = {"-10", "-1", "+1", "+10"};
    for (int i = 0; i < 4; i++) {
      it.filled_rectangle(WA_X[i], WA_Y, WA_B, WA_H, FARBE_TASTE);
      it.print(WA_X[i] + WA_B / 2, WA_Y + WA_H / 2, schrift, Color::WHITE, TextAlign::CENTER, T[i]);
    }
    char t[24];
    snprintf(t, sizeof(t), "%d l", wa_wert);
    it.print(BREITE / 2, WA_Y + WA_H / 2, schrift, Color::WHITE, TextAlign::CENTER, t);
    if (wa_wert != wa_pumpe) {
      it.filled_rectangle(BREITE / 2, WA_OK_Y, BREITE / 2 - RAND, WA_OK_H, FARBE_TASTE_OK);
      it.print(BREITE * 3 / 4 - RAND / 2, WA_OK_Y + WA_OK_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Übernehmen");
      snprintf(t, sizeof(t), "bisher %d l", wa_pumpe);
      if (wa_pumpe > 0) it.print(RAND, WA_OK_Y + WA_OK_H / 2, schrift, FARBE_GRAU, TextAlign::CENTER_LEFT, t);
    }
  } else {
    it.print(RAND, 168, schrift, Color::WHITE, TextAlign::TOP_LEFT, "Einrichten: Tagesmenge direkt und Gaben.");
    it.print(RAND, 194, schrift, Color::WHITE, TextAlign::TOP_LEFT, "Obergrenze wird auf die Tagesmenge gesetzt.");
  }
}

// -1 = daneben, sonst gewählter Wassertyp
inline int aquarium_treffer(int x, int y) {
  if (y < WT_Y || y >= WT_Y + WT_H) return -1;
  return x < BREITE / 2 ? 0 : 1;
}

// Wassermenge: true = Wert geändert; *uebernehmen = Taste Übernehmen getroffen
inline bool wasser_treffer(int x, int y, bool *uebernehmen) {
  *uebernehmen = false;
  if (y >= WA_Y && y < WA_Y + WA_H) {
    for (int i = 0; i < 4; i++)
      if (x >= WA_X[i] && x < WA_X[i] + WA_B) {
        wa_wert = std::max(1, std::min(5000, wa_wert + WA_SCHRITT[i]));
        return true;
      }
  }
  if (wa_wert != wa_pumpe && y >= WA_OK_Y && y < WA_OK_Y + WA_OK_H + 2 && x >= BREITE / 2) *uebernehmen = true;
  return false;
}

// Rückfrage "Wassermenge ändern?" mit der Wirkung je Kanal (4 Zeilen).
inline void wasser_frage(Display &it, BaseFont *schrift, const std::string *zeilen) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  char t[48];
  snprintf(t, sizeof(t), "Wassermenge %d auf %d l?", wa_pumpe, wa_wert);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, t);
  for (int i = 0; i < 4; i++)
    it.print(RAND, 50 + i * 26, schrift, Color::WHITE, TextAlign::TOP_LEFT, zeilen[i].c_str());
  it.print(RAND, 162, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Obergrenzen bleiben. Ist die Menge richtig?");
  it.filled_rectangle(FRAGE_ABBRUCH_X, FRAGE_Y, FRAGE_B, FRAGE_H, FARBE_TASTE);
  it.print(FRAGE_ABBRUCH_X + FRAGE_B / 2, FRAGE_Y + FRAGE_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Abbrechen");
  it.filled_rectangle(FRAGE_FREIGABE_X, FRAGE_Y, FRAGE_B, FRAGE_H, FARBE_TASTE_OK);
  it.print(FRAGE_FREIGABE_X + FRAGE_B / 2, FRAGE_Y + FRAGE_H / 2, schrift, Color::WHITE, TextAlign::CENTER,
           "Ja, ändern");
}

// Seite "Geräte und Funk": drei Infozeilen (je 46 Pixel ab y = 46),
// darunter die Zeile "LED-Helligkeit" und die Taste "RGB-LED testen".
static const int GER_Y0 = 46;
static const int GER_ZEILE_H = 46;
static const int LEDHELL_Y = 184;
static const int LEDHELL_H = 40;
static const int LEDTEST_Y = 228;
static const int LEDTEST_H = 38;
inline bool ledhell_treffer(int y) { return y >= LEDHELL_Y && y < LEDHELL_Y + LEDHELL_H; }
inline bool ledtest_treffer(int y) { return y >= LEDTEST_Y && y < LEDTEST_Y + LEDTEST_H + 2; }

// Seite "Geräte und Funk": eigene MAC und gekoppelte Partner. Für den Nachbau
// und die Fehlersuche; koppeln geschieht automatisch.
// In Klammern der Weg, den die Daten nehmen (components/doppelfunk).
// Rechts die Signalstärke: oben WLAN (Router), unten Funk (direkt zum Display).
inline void geraete_seite(Display &it, BaseFont *schrift, const std::string &eigene_mac, float eigenes_wlan,
                          const std::string &pumpe_mac, bool pumpe_verbunden, bool pumpe_ueber_wlan, float pumpe_wlan, float pumpe_funk,
                          const std::string &licht_mac, bool licht_verbunden, bool licht_ueber_wlan, float licht_wlan, float licht_funk,
                          float pumpe_licht, const char *led_wert) {
  int y = GER_Y0;
  auto signal = [&](int zy, const char *art, float dbm, bool wort) {
    char w[32], t[48];
    if (wort || empfang::stufe(dbm) == 0) empfang::text(w, sizeof(w), dbm);
    else snprintf(w, sizeof(w), "%.0f dBm", dbm);
    snprintf(t, sizeof(t), "%s %s", art, w);
    it.print(BREITE - RAND - 24, zy, schrift, Color(empfang::farbe(dbm)), TextAlign::TOP_RIGHT, t);
    balken(it, BREITE - RAND - 18, zy + 5, dbm);
  };
  auto partner = [&](const char *titel, const std::string &mac, bool verbunden, bool ueber_wlan, float wlan, float funk) {
    it.print(RAND, y, schrift, FARBE_GRAU, TextAlign::TOP_LEFT,
             (std::string(titel) + (!verbunden ? "" : ueber_wlan ? " (WLAN)" : " (Funk)")).c_str());
    it.print(RAND + 16, y + 21, schrift, mac.empty() ? FARBE_WARNUNG : Color::WHITE, TextAlign::TOP_LEFT,
             mac.empty() ? "noch nicht gefunden" : mac.c_str());
    if (verbunden) {
      signal(y, "WLAN", wlan, true);
      signal(y + 21, "Funk", funk, true);
    } else if (!mac.empty()) {
      it.print(BREITE - RAND, y, schrift, FARBE_WARNUNG, TextAlign::TOP_RIGHT, "getrennt");
    }
    y += GER_ZEILE_H;
  };
  it.print(RAND, y, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Dieses Display");
  it.print(RAND + 16, y + 21, schrift, Color::WHITE, TextAlign::TOP_LEFT, eigene_mac.c_str());
  signal(y, "WLAN", eigenes_wlan, true);
  signal(y + 21, "Pumpe-Licht", pumpe_licht, false);
  y += GER_ZEILE_H;
  partner("Dosierpumpe", pumpe_mac, pumpe_verbunden, pumpe_ueber_wlan, pumpe_wlan, pumpe_funk);
  partner("Lichtsteuerung", licht_mac, licht_verbunden, licht_ueber_wlan, licht_wlan, licht_funk);
  plusminus_bei(it, schrift, LEDHELL_Y, LEDHELL_H, "LED-Helligkeit", led_wert);
  // Taste für den Test der eingebauten RGB-LED
  it.filled_rectangle(RAND, LEDTEST_Y, BREITE - 2 * RAND, LEDTEST_H, FARBE_TASTE);
  it.print(BREITE / 2, LEDTEST_Y + LEDTEST_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "RGB-LED testen");
}

// ------------------------------------------------------------ Kanal-Menü

// Auswahl nach Antippen einer Kanalzeile auf der Dosierseite.
static const int MENUE_N = 7;
static const int MENUE_Y[MENUE_N] = {44, 82, 120, 158, 196, 234, 272};
static const int MENUE_H = 38;
static const int MENUE_LINKS_B = 150;
static const int MENUE_HALB_B = (BREITE - 2 * RAND - 8) / 2;

// Kopfzeile in Kanalfarbe mit Kanalnummer und Lösungsname.
inline void kanal_kopf(Display &it, BaseFont *schrift, int kanal, const std::string &loesung, const char *zusatz) {
  it.filled_rectangle(0, 0, BREITE, KOPF_H, kanal_farbe(kanal));
  char titel[64];
  snprintf(titel, sizeof(titel), "Kanal %d%s%s%s", kanal, loesung.empty() ? "" : ": ", loesung.c_str(), zusatz);
  it.print(RAND, KOPF_H / 2, schrift, Color::BLACK, TextAlign::CENTER_LEFT, titel);
}

// Dosiergeschwindigkeit: 0 langsam, 1 mittel, 2 schnell (NAN = unbekannt)
inline const char *tempo_text(float stufe) {
  if (std::isnan(stufe) || stufe < 0 || stufe > 2) return "unbekannt";
  static const char *const T[3] = {"langsam", "mittel", "schnell"};
  return T[(int) stufe];
}

inline void kanal_menue(Display &it, BaseFont *schrift, int kanal, const std::string &loesung, bool aktiv,
                        bool verbunden, float tempo = NAN, bool kal_fehlt = false, const char *stand = "Standschutz") {
  it.fill(Color::BLACK);
  kanal_kopf(it, schrift, kanal, loesung, "");
  const char *schalter = !verbunden ? "Kanal ein/aus (nicht verbunden)" : (aktiv ? "Kanal deaktivieren" : "Kanal aktivieren");
  char tempo_t[48];
  snprintf(tempo_t, sizeof(tempo_t), "Tempo %s, kalibrieren%s", verbunden ? tempo_text(tempo) : "?",
           verbunden && kal_fehlt ? " (fehlt)" : "");
  const char *const TEXTE[MENUE_N] = {"Dosierung einrichten", "Obergrenze ändern", schalter, tempo_t,
                                      "Flasche wechseln, ansaugen", "Lösung umbenennen", "Zurück"};
  for (int i = 0; i < MENUE_N; i++) {
    Color f = FARBE_TASTE;
    if (i == 0) f = FARBE_AKTIV;
    if (i == 2 && verbunden && !aktiv) f = FARBE_TASTE_OK;
    if (i == 3 && verbunden && kal_fehlt) f = FARBE_WARNUNG;
    // Geteilte Zeilen: "Obergrenze" | "Schlauchwechsel", "Umbenennen" | "Einschleichen", "Zurück" | "Standschutz"
    const int b = i == MENUE_N - 1 ? MENUE_LINKS_B : i == 1 || i == MENUE_N - 2 ? MENUE_HALB_B : BREITE - 2 * RAND;
    it.filled_rectangle(RAND, MENUE_Y[i], b, MENUE_H - 4, f);
    it.print(RAND + b / 2, MENUE_Y[i] + (MENUE_H - 4) / 2, schrift, Color::WHITE, TextAlign::CENTER, TEXTE[i]);
  }
  const int hx = RAND + MENUE_HALB_B + 8, hy = MENUE_Y[MENUE_N - 2];
  it.filled_rectangle(hx, MENUE_Y[1], MENUE_HALB_B, MENUE_H - 4, schlauch::stand.faellig(kanal - 1) ? FARBE_WARNUNG : FARBE_TASTE);
  it.print(hx + MENUE_HALB_B / 2, MENUE_Y[1] + (MENUE_H - 4) / 2, schrift, Color::WHITE, TextAlign::CENTER, "Schlauchwechsel");
  it.filled_rectangle(hx, hy, MENUE_HALB_B, MENUE_H - 4, FARBE_TASTE);
  it.print(hx + MENUE_HALB_B / 2, hy + (MENUE_H - 4) / 2, schrift, Color::WHITE, TextAlign::CENTER, "Einschleichen");
  const int x = RAND + MENUE_LINKS_B + 8, b = BREITE - RAND - x, y = MENUE_Y[MENUE_N - 1];
  it.filled_rectangle(x, y, b, MENUE_H - 4, FARBE_TASTE);
  it.print(x + b / 2, y + (MENUE_H - 4) / 2, schrift, Color::WHITE, TextAlign::CENTER, stand);
}

// 0 = daneben, 1 = einrichten, 2 = Obergrenze, 3 = ein/aus, 4 = Geschwindigkeit und Kalibrieren,
// 5 = Flasche und Ansaugen, 6 = umbenennen, 7 = zurück, 8 = Standschutz, 9 = Einschleichen, 10 = Schlauchwechsel
inline int kanal_menue_treffer(int x, int y) {
  for (int i = 0; i < MENUE_N; i++)
    if (y >= MENUE_Y[i] && y < MENUE_Y[i] + MENUE_H) {
      if (i == MENUE_N - 1 && x >= RAND + MENUE_LINKS_B + 4) return 8;
      if (i == 1 && x >= BREITE / 2) return 10;
      return i == MENUE_N - 2 && x >= BREITE / 2 ? 9 : i + 1;
    }
  return 0;
}


// ------------------------------------------------------------ Kalibrieren
// Ablauf: Kalibrierlauf starten (die Pumpe fördert laut aktueller Kalibrierung
// 10 ml in einen Messbecher), Menge ablesen, eingeben, übernehmen. Jede
// Geschwindigkeit hat ihre eigene Kalibrierung.
inline float k_gemessen = 10.0f;   // eingegebene gemessene Menge (ml)
inline void kal_wert_aendern(float d) {
  k_gemessen = std::max(0.5f, std::min(50.0f, roundf((k_gemessen + d) * 10.0f) / 10.0f));
}
inline const char *kal_status(bool verbunden, bool laeuft, bool bereit, bool kal_fehlt) {
  if (!verbunden) return "Pumpe nicht verbunden";
  if (laeuft) return "Kalibrierlauf läuft ...";
  if (bereit) return "Menge ablesen, eingeben, übernehmen";
  if (kal_fehlt) return "Nicht kalibriert: Messbecher drunter, Lauf starten";
  return "Kalibriert. Zum Nachkalibrieren Lauf starten";
}


inline std::string zahl_text(float v, int nachkomma);   // weiter unten definiert

// ------------------------------------------------------------ Flasche und Ansaugen
// Nach dem Flaschenwechsel: Füllmenge der neuen Flasche einstellen, "Flasche
// gewechselt" tippen (Restmenge = Füllmenge), dann ansaugen, bis der Dünger am
// Auslauf ankommt, und "Stopp" tippen. Die Pumpe hält spätestens nach der
// eingestellten Zeit selbst an. Jede geförderte Menge wird von der Restmenge abgezogen.
inline float f_menge = 1000.0f;    // Füllmenge der neuen Flasche (ml)
inline void flasche_aendern(float d) { f_menge = std::max(10.0f, std::min(5000.0f, f_menge + d)); }
// "Restmenge 640 ml, reicht noch 21 Tage"; warn = weniger als 10 Tage
// Kurz, weil rechts daneben das Anbruchdatum steht: "Rest 640 ml, 21 Tage"
inline std::string rest_text(float rest, float tagesmenge, bool &warn) {
  warn = false;
  char t[80];
  if (std::isnan(rest) || rest < 0) return "Restmenge unbekannt";
  if (std::isnan(tagesmenge) || tagesmenge <= 0.0f) {
    snprintf(t, sizeof(t), "Rest %.0f ml", rest);
    return t;
  }
  const int tage = (int) floorf(rest / tagesmenge);
  warn = tage < 10;
  snprintf(t, sizeof(t), "Rest %.0f ml, %d %s", rest, tage, tage == 1 ? "Tag" : "Tage");
  return t;
}
// Anbruchdatum (Tage seit 1970 von der Pumpe, 0 = unbekannt): "seit 07.12.2026"
inline void anbruch_kurz(char *t, size_t n, bool verbunden, float tag) {
  if (!verbunden || std::isnan(tag) || tag <= 0.0f) { snprintf(t, n, "Anbruch unbekannt"); return; }
  char d[16];
  datum::text((int32_t) lroundf(tag), d, sizeof(d));
  snprintf(t, n, "Anbruch %s", d);
}

static const int KAL_TEMPO_Y = 46;
static const int KAL_RICHTUNG_Y = 90;
static const int KAL_STATUS_Y = 134;
static const int KAL_LAUF_Y = 160;
static const int KAL_WERT_Y = 206;
static const int KAL_UNTEN_Y = 256;
static const int KAL_ZEILE_H = 44;
static const int KAL_WERT_B = 70;
static const int KAL_UNTEN_H = 56;
inline int kal_wert_x(int i) {
  static const int X[4] = {RAND, RAND + KAL_WERT_B + 6, BREITE - RAND - 2 * KAL_WERT_B - 6, BREITE - RAND - KAL_WERT_B};
  return X[i];
}

static const int FL_REST_Y = 50;
static const int FL_MENGE_Y = 78;
static const int FL_WECHSEL_Y = 128;
static const int FL_STATUS_Y = 174;
static const int FL_ANSAUG_Y = 200;
static const int FL_UNTEN_Y = 258;
static const int FL_LAUF_B = (BREITE - 4 * RAND) / 3;   // Ansaugen, Entleeren, Stopp

inline void flasche_seite(Display &it, BaseFont *schrift, int kanal, const std::string &loesung, bool verbunden,
                          float rest, float tagesmenge, bool laeuft, bool leeren, float anbruch = NAN) {
  it.fill(Color::BLACK);
  kanal_kopf(it, schrift, kanal, loesung, " - Flasche");
  bool warn = false;
  const std::string r = rest_text(rest, tagesmenge, warn);
  it.print(RAND, FL_REST_Y, schrift, warn ? FARBE_WARNUNG : Color::WHITE, TextAlign::TOP_LEFT, r.c_str());
  char ab[32];
  anbruch_kurz(ab, sizeof(ab), verbunden, anbruch);
  it.print(BREITE - RAND, FL_REST_Y, schrift, FARBE_GRAU, TextAlign::TOP_RIGHT, ab);
  static const char *const TX[4] = {"-100", "-10", "+10", "+100"};
  for (int i = 0; i < 4; i++) {
    it.filled_rectangle(kal_wert_x(i), FL_MENGE_Y, KAL_WERT_B, KAL_ZEILE_H, FARBE_TASTE);
    it.print(kal_wert_x(i) + KAL_WERT_B / 2, FL_MENGE_Y + KAL_ZEILE_H / 2, schrift, Color::WHITE, TextAlign::CENTER, TX[i]);
  }
  char t[64];
  snprintf(t, sizeof(t), "%.0f ml", f_menge);
  it.print(BREITE / 2, FL_MENGE_Y + KAL_ZEILE_H / 2, schrift, Color::WHITE, TextAlign::CENTER, t);
  snprintf(t, sizeof(t), "Neue Flasche eingesetzt (%.0f ml)", f_menge);
  it.filled_rectangle(RAND, FL_WECHSEL_Y, BREITE - 2 * RAND, KAL_ZEILE_H - 4, FARBE_AKTIV);
  it.print(BREITE / 2, FL_WECHSEL_Y + (KAL_ZEILE_H - 4) / 2, schrift, Color::WHITE, TextAlign::CENTER, t);
  it.print(RAND, FL_STATUS_Y, schrift, laeuft ? FARBE_OK : FARBE_GRAU, TextAlign::TOP_LEFT,
           !laeuft ? "Läuft jeweils bis Stopp (mit Zeitgrenze)"
                   : leeren ? "Entleert ... Stopp, sobald Schlauch leer" : "Saugt an ... Stopp, sobald Dünger kommt");
  static const char *const LAUF[3] = {"Ansaugen", "Entleeren", "Stopp"};
  for (int i = 0; i < 3; i++) {
    const int x = RAND + i * (FL_LAUF_B + RAND);
    it.filled_rectangle(x, FL_ANSAUG_Y, FL_LAUF_B, 50,
                        i == 2 ? (laeuft ? FARBE_AKTIV : FARBE_TASTE) : (i == 0 && !laeuft ? FARBE_TASTE_OK : FARBE_TASTE));
    it.print(x + FL_LAUF_B / 2, FL_ANSAUG_Y + 25, schrift, Color::WHITE, TextAlign::CENTER, LAUF[i]);
  }
  const int b = (BREITE - 3 * RAND) / 2;
  // Zurück unten links, wie auf allen Unterseiten
  it.filled_rectangle(RAND, FL_UNTEN_Y, b, 50, FARBE_TASTE);
  it.print(RAND + b / 2, FL_UNTEN_Y + 25, schrift, Color::WHITE, TextAlign::CENTER, "Zurück");
}

// 0 = daneben, 1..4 = -100/-10/+10/+100, 5 = Flasche gewechselt, 6 = Ansaugen, 7 = Stopp, 8 = Zurück, 9 = Entleeren
inline int flasche_treffer(int x, int y) {
  if (y >= FL_MENGE_Y && y < FL_MENGE_Y + KAL_ZEILE_H)
    for (int i = 0; i < 4; i++)
      if (x >= kal_wert_x(i) && x < kal_wert_x(i) + KAL_WERT_B) return 1 + i;
  if (y >= FL_WECHSEL_Y && y < FL_WECHSEL_Y + KAL_ZEILE_H) return 5;
  if (y >= FL_ANSAUG_Y && y < FL_ANSAUG_Y + 50) return x < BREITE / 3 ? 6 : (x < 2 * BREITE / 3 ? 9 : 7);
  if (y >= FL_UNTEN_Y && y < FL_UNTEN_Y + 50 && x < BREITE / 2) return 8;
  return 0;
}


inline void kal_seite(Display &it, BaseFont *schrift, int kanal, const std::string &loesung, bool verbunden,
                      float tempo, bool kal_fehlt, bool laeuft, bool bereit, int richtung) {
  it.fill(Color::BLACK);
  kanal_kopf(it, schrift, kanal, loesung, " - Kalibrieren");
  char t[64];
  snprintf(t, sizeof(t), "Geschwindigkeit: %s%s", verbunden ? tempo_text(tempo) : "nicht verbunden",
           verbunden && kal_fehlt ? " (nicht kalibriert)" : "");
  it.filled_rectangle(RAND, KAL_TEMPO_Y, BREITE - 2 * RAND, KAL_ZEILE_H - 4,
                      verbunden && kal_fehlt ? FARBE_WARNUNG : FARBE_TASTE);
  it.print(BREITE / 2, KAL_TEMPO_Y + (KAL_ZEILE_H - 4) / 2, schrift, Color::WHITE, TextAlign::CENTER, t);
  it.filled_rectangle(RAND, KAL_RICHTUNG_Y, BREITE - 2 * RAND, KAL_ZEILE_H - 4, FARBE_TASTE);
  it.print(BREITE / 2, KAL_RICHTUNG_Y + (KAL_ZEILE_H - 4) / 2, schrift, Color::WHITE, TextAlign::CENTER, drehrichtung::text(richtung));
  it.print(RAND, KAL_STATUS_Y, schrift, bereit ? FARBE_OK : FARBE_GRAU, TextAlign::TOP_LEFT,
           kal_status(verbunden, laeuft, bereit, kal_fehlt));
  it.filled_rectangle(RAND, KAL_LAUF_Y, BREITE - 2 * RAND, KAL_ZEILE_H - 4, laeuft ? FARBE_TASTE : FARBE_AKTIV);
  it.print(BREITE / 2, KAL_LAUF_Y + (KAL_ZEILE_H - 4) / 2, schrift, Color::WHITE, TextAlign::CENTER,
           laeuft ? "Läuft ..." : "Kalibrierlauf starten (10 ml)");
  static const char *const TX[4] = {"-1", "-0,1", "+0,1", "+1"};
  for (int i = 0; i < 4; i++) {
    it.filled_rectangle(kal_wert_x(i), KAL_WERT_Y, KAL_WERT_B, KAL_ZEILE_H, FARBE_TASTE);
    it.print(kal_wert_x(i) + KAL_WERT_B / 2, KAL_WERT_Y + KAL_ZEILE_H / 2, schrift, Color::WHITE, TextAlign::CENTER, TX[i]);
  }
  snprintf(t, sizeof(t), "%s ml", zahl_text(k_gemessen, 1).c_str());
  it.print(BREITE / 2, KAL_WERT_Y + KAL_ZEILE_H / 2, schrift, Color::WHITE, TextAlign::CENTER, t);
  const int b = (BREITE - 3 * RAND) / 2;
  it.filled_rectangle(RAND, KAL_UNTEN_Y, b, KAL_UNTEN_H, FARBE_TASTE);
  it.print(RAND + b / 2, KAL_UNTEN_Y + KAL_UNTEN_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Zurück");
  it.filled_rectangle(2 * RAND + b, KAL_UNTEN_Y, b, KAL_UNTEN_H, bereit ? FARBE_TASTE_OK : FARBE_TASTE);
  it.print(2 * RAND + b + b / 2, KAL_UNTEN_Y + KAL_UNTEN_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Übernehmen");
}

// 0 = daneben, 1 = Geschwindigkeit, 2 = Lauf starten, 3..6 = -1/-0,1/+0,1/+1, 7 = Zurück, 8 = Übernehmen, 9 = Drehrichtung
inline int kal_treffer(int x, int y) {
  if (y >= KAL_RICHTUNG_Y && y < KAL_RICHTUNG_Y + KAL_ZEILE_H) return 9;
  if (y >= KAL_TEMPO_Y && y < KAL_TEMPO_Y + KAL_ZEILE_H) return 1;
  if (y >= KAL_LAUF_Y && y < KAL_LAUF_Y + KAL_ZEILE_H) return 2;
  if (y >= KAL_WERT_Y && y < KAL_WERT_Y + KAL_ZEILE_H)
    for (int i = 0; i < 4; i++)
      if (x >= kal_wert_x(i) && x < kal_wert_x(i) + KAL_WERT_B) return 3 + i;
  if (y >= KAL_UNTEN_Y && y < KAL_UNTEN_Y + KAL_UNTEN_H) return x < BREITE / 2 ? 7 : 8;
  return 0;
}

// ------------------------------------------------------------ Einrichtungs-Assistent
//
// Schritt 1: Netto-Wassermenge (l)        -> Zahlenfeld
// Schritt 2: Empfehlung (ml pro 1/10/100 l) -> Zahlenfeld + Bezugstasten
// Schritt 3: Dosierungen pro Tag          -> Plus/Minus
// Schritt 4: Zusammenfassung              -> Übernehmen
//
// Unten immer: [Abbrechen] [Zurück] [Weiter / Übernehmen]

// 0 = Süßwasser-Assistent (Wasser, Empfehlung, Gaben)
// 1 = nur Obergrenze ändern
// 2 = Seewasser-Assistent (Tagesmenge direkt, Gaben; Obergrenze zieht mit)
inline int e_modus = 0;
inline float e_menge = 0.0f;       // Tagesmenge direkt (Seewasser)
// Was "Ja" auf der Rückfrage-Seite auslöst: 1 = Einstellung senden, 2 = Kanal aktivieren
inline int b_aktion = 1;
inline int e_kanal = 1;            // 1..4
inline int e_schritt = 1;          // 1..4
inline float e_max_alt = NAN;      // Obergrenze laut Pumpe (NAN = unbekannt)
inline float e_max_neu = -1.0f;    // neue Obergrenze nach Rückfrage (-1 = unverändert)
// Rückfrage-Seite: Text und was bei "Ja" passiert
inline std::string b_titel, b_zeile1, b_zeile2, b_zeile3, b_ja;
inline std::string e_zahl;         // Eingabe im Zahlenfeld
inline float e_wasser = 0.0f;
inline float e_empf = 0.0f;
inline int e_bezug = 2;            // 0 = 1 l, 1 = eigene Menge (z. B. 33 l), 2 = 100 l
inline float e_bezug_eigen = 10.0f;  // eigene Bezugsmenge in Litern
inline bool e_bezug_eingabe = false; // Zahlenfeld bearbeitet gerade die eigene Bezugsmenge
inline int e_erste = 480;          // Zeitfenster: erste Gabe (Minute des Tages)
inline int e_letzte = 1200;        // Zeitfenster: letzte Gabe
inline int e_anzahl = 1;
// Einzelgabe relativ zu Licht-an (nur bei 1 Gabe pro Tag).
inline bool e_licht = false;       // true = vor Licht-an, false = feste Uhrzeit
inline int e_vorlauf = 10;         // Minuten vor Licht-an
inline bool e_licht_aktiv() { return e_licht && e_anzahl <= 1; }
inline void vorlauf_aendern(int r) { e_vorlauf = std::max(5, std::min(240, e_vorlauf + r * 5)); }
inline std::string e_fehler;       // Hinweis bei ungültiger Eingabe
// Dünger-Vorschlag aus include/duenger.h (Süßwasser-Assistent, Schritt 1)
inline int e_duenger = -1;         // gewählter Eintrag, -1 = keiner
inline bool e_liste = false;       // Auswahlliste wird gerade gezeigt

// Bezugsmenge in Litern für die aktuelle Auswahl
inline float bezug_l() { return e_bezug == 0 ? 1.0f : (e_bezug == 1 ? e_bezug_eigen : 100.0f); }
inline std::string bezug_text(int i) {
  char t[16];
  if (i == 0) return "1 l";
  if (i == 2) return "100 l";
  snprintf(t, sizeof(t), "%.0f l", e_bezug_eigen);
  return t;
}

// Zeitfenster: Schrittweite und Anzeige
static const int ZEIT_SCHRITT = 30;  // Minuten
inline std::string uhrzeit(int minute) {
  char t[8];
  snprintf(t, sizeof(t), "%02d:%02d", (minute / 60) % 24, minute % 60);
  return t;
}
// Zeilen des Zeitfenster-Schritts (y, Höhe)
static const int ZEIT_Y1 = 76;
static const int ZEIT_Y2 = 146;
static const int ZEIT_H = 56;

// Zahlenfeld rechts: 3 Spalten x 4 Reihen
static const int ZF_X = 252;
static const int ZF_Y = 46;
static const int ZF_B = 72;
static const int ZF_H = 46;
static const char *const ZF_TASTEN[12] = {"1", "2", "3", "4", "5", "6", "7", "8", "9", ",", "0", "<"};

// Tasten unten
static const int EU_Y = 250;
static const int EU_H = 62;
static const int EU_B = (BREITE - 4 * 8) / 3;

// Bezugstasten (Schritt 2), links unter dem Feld
static const int BZ_Y = 178;
static const int BZ_H = 46;
static const int BZ_B = 74;

inline std::string zahl_text(float v, int nachkomma) {
  if (v <= 0.0f || std::isnan(v)) return "";
  char t[16];
  snprintf(t, sizeof(t), "%.*f", nachkomma, v);
  std::string s(t);
  if (s.find('.') != std::string::npos) {
    while (!s.empty() && s.back() == '0') s.pop_back();
    if (!s.empty() && s.back() == '.') s.pop_back();
  }
  for (auto &c : s) if (c == '.') c = ',';
  return s;
}

inline float zahl_wert(const std::string &s) {
  if (s.empty()) return NAN;
  std::string t = s;
  for (auto &c : t) if (c == ',') c = '.';
  return strtof(t.c_str(), nullptr);
}

inline void einrichten_start(int kanal, float max_alt) {
  e_modus = 0;
  e_kanal = kanal;
  e_schritt = 1;
  e_duenger = -1;
  e_liste = false;
  e_max_alt = max_alt;
  e_max_neu = -1.0f;
  e_fehler.clear();
  e_zahl = zahl_text(e_wasser, 0);
}

inline void obergrenze_start(int kanal, float max_alt) {
  e_modus = 1;
  e_kanal = kanal;
  e_schritt = 1;
  e_max_alt = max_alt;
  e_max_neu = -1.0f;
  e_fehler.clear();
  e_zahl = zahl_text(max_alt, 1);
}

inline void seewasser_start(int kanal, float menge_alt) {
  e_modus = 2;
  e_kanal = kanal;
  e_schritt = 1;
  e_max_neu = -1.0f;
  e_fehler.clear();
  e_menge = std::isnan(menge_alt) ? 0.0f : menge_alt;
  e_zahl = zahl_text(e_menge, 2);
}

// Rückfrage vor dem Aktivieren eines Kanals (Deaktivieren geht ohne).
// Standschutz einschalten (b_aktion 3)
inline void rueckfrage_standschutz(int kanal) {
  char t[64];
  e_kanal = kanal;
  b_aktion = 3;
  snprintf(t, sizeof(t), "Standschutz Kanal %d einschalten?", kanal);
  b_titel = t;
  b_zeile1 = "Im Wasser würde beim Zurückdrehen";
  b_zeile2 = "Aquarienwasser angesaugt.";
  b_zeile3 = "Hängt das Schlauchende über dem Wasser?";
  b_ja = "Ja, einschalten";
}

// Schlauch entleeren (b_aktion 4)
inline void rueckfrage_entleeren(int kanal) {
  char t[64];
  e_kanal = kanal;
  b_aktion = 4;
  snprintf(t, sizeof(t), "Schlauch Kanal %d entleeren?", kanal);
  b_titel = t;
  b_zeile1 = "Dünger läuft zurück. Kanal geht aus,";
  b_zeile2 = "nach dem Ansaugen wieder aktivieren.";
  b_zeile3 = "Hängt das Schlauchende über dem Wasser?";
  b_ja = "Ja, entleeren";
}

// Einschleichen neu starten (b_aktion 5)
inline void rueckfrage_einschleichen(int kanal, float menge, float tage) {
  char t[64];
  e_kanal = kanal;
  b_aktion = 5;
  snprintf(t, sizeof(t), "Einschleichen Kanal %d neu starten?", kanal);
  b_titel = t;
  snprintf(t, sizeof(t), "Heute Tag 1 mit höchstens %s ml,", zahl_text(menge / tage, 2).c_str());
  b_zeile1 = t;
  snprintf(t, sizeof(t), "an Tag %d wieder %s ml.", (int) tage, zahl_text(menge, 2).c_str());
  b_zeile2 = t;
  b_zeile3 = "Wieder von vorne beginnen?";
  b_ja = "Ja, neu starten";
}

// Drehrichtung ändern (b_aktion 6)
inline void rueckfrage_drehrichtung(int kanal, int neu) {
  char t[64];
  e_kanal = kanal;
  b_aktion = 6;
  drehrichtung::ziel = neu;
  snprintf(t, sizeof(t), neu ? "Drehrichtung von Kanal %d umkehren?" : "Drehrichtung von Kanal %d auf normal?", kanal);
  b_titel = t;
  b_zeile1 = "Falsch herum saugt die Pumpe";
  b_zeile2 = "Aquarienwasser in die Flasche.";
  b_zeile3 = "Danach kurz ansaugen und prüfen.";
  b_ja = neu ? "Ja, umkehren" : "Ja, normal";
}

// Schlauch gewechselt (b_aktion 7)
inline void rueckfrage_schlauch(int kanal) {
  char t[64];
  e_kanal = kanal;
  b_aktion = 7;
  snprintf(t, sizeof(t), "Schlauch Kanal %d gewechselt?", kanal);
  b_titel = t;
  b_zeile1 = "Die Zeit bis zum nächsten Wechsel";
  b_zeile2 = "beginnt heute neu. Neu kalibrieren!";
  b_zeile3 = "Ist der neue Schlauch eingebaut?";
  b_ja = "Ja, gewechselt";
}

inline void rueckfrage_aktivieren(int kanal) {
  char t[64];
  e_kanal = kanal;
  b_aktion = 2;
  snprintf(t, sizeof(t), "Kanal %d aktivieren?", kanal);
  b_titel = t;
  b_zeile1 = "Die Pumpe dosiert diesen Kanal dann";
  b_zeile2 = "wieder nach Zeitplan.";
  b_zeile3 = "Sind Tagesmenge und Schlauch in Ordnung?";
  b_ja = "Ja, aktivieren";
}

// Neue Obergrenze vorschlagen: Tagesmenge auf ganze ml aufrunden.
inline float obergrenze_vorschlag(float menge) { return ceilf(menge - 0.001f); }

// Zahlenfeld: true, wenn eine Taste getroffen wurde.
inline bool zahlenfeld_taste(int x, int y) {
  if (x < ZF_X || x >= ZF_X + 3 * ZF_B || y < ZF_Y || y >= ZF_Y + 4 * ZF_H) return false;
  const int i = ((y - ZF_Y) / ZF_H) * 3 + (x - ZF_X) / ZF_B;
  const char *t = ZF_TASTEN[i];
  e_fehler.clear();
  if (t[0] == '<') {
    if (!e_zahl.empty()) e_zahl.pop_back();
  } else if (t[0] == ',') {
    const bool komma_erlaubt =
        e_modus == 1 || (e_modus == 2 && e_schritt == 1) || (e_modus == 0 && e_schritt == 2 && !e_bezug_eingabe);
    if (komma_erlaubt && e_zahl.find(',') == std::string::npos) e_zahl += e_zahl.empty() ? "0," : ",";
  } else if (e_zahl.size() < 7) {
    if (e_zahl == "0") e_zahl.clear();
    e_zahl += t;
  }
  return true;
}

// 0 = daneben, 1 = Abbrechen, 2 = Zurück, 3 = Weiter/Übernehmen
inline int einrichten_unten(int x, int y) {
  if (y < EU_Y || y >= EU_Y + EU_H) return 0;
  for (int i = 0; i < 3; i++) {
    const int bx = 8 + i * (EU_B + 8);
    if (x >= bx && x < bx + EU_B) return i + 1;
  }
  return 0;
}

// Bezugstasten: die mittlere öffnet die Eingabe der eigenen Bezugsmenge.
inline bool bezug_taste(int x, int y) {
  if (e_modus != 0 || e_schritt != 2 || y < BZ_Y || y >= BZ_Y + BZ_H) return false;
  for (int i = 0; i < 3; i++) {
    const int bx = RAND + i * (BZ_B + 4);
    if (x >= bx && x < bx + BZ_B) {
      if (!e_bezug_eingabe) {
        // Empfehlung merken, bevor das Feld umschaltet
        const float e = zahl_wert(e_zahl);
        if (!std::isnan(e)) e_empf = roundf(e * 100.0f) / 100.0f;
      }
      e_bezug = i;
      e_bezug_eingabe = (i == 1);
      e_zahl = (i == 1) ? zahl_text(e_bezug_eigen, 0) : zahl_text(e_empf, 2);
      e_fehler.clear();
      return true;
    }
  }
  return false;
}

inline float e_tagesmenge() { return e_wasser * e_empf / bezug_l(); }

// ------------------------------------------------------------ Dünger aus Liste
// Taste in Schritt 1 links unter dem Feld, Liste als eigene Ansicht.
static const int DL_TASTE_Y = BZ_Y;
static const int DL_TASTE_B = 230;
static const int DL_Y0 = 46;
static const int DL_H = 32;

// Vorschlag übernehmen: Empfehlung, Bezug, ggf. Einzelgabe vor Licht-an.
// Alle Werte bestätigt der Nutzer danach im Assistenten.
inline void duenger_waehlen(int i) {
  if (i < 0 || i >= duenger::ANZAHL) return;
  const auto &d = duenger::LISTE[i];
  e_duenger = i;
  e_empf = d.ml;
  e_bezug = duenger::bezug_index(d);
  if (e_bezug == 1) e_bezug_eigen = d.liter;
  e_bezug_eingabe = false;
  if (d.vorlauf > 0) {
    e_anzahl = 1;
    e_licht = true;
    e_vorlauf = d.vorlauf;
  } else {
    e_licht = false;
  }
  e_fehler.clear();
}

inline void duenger_liste_zeichnen(Display &it, BaseFont *schrift) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, "Dünger wählen (Süßwasser)");
  for (int i = 0; i < duenger::ANZAHL; i++) {
    const auto &d = duenger::LISTE[i];
    const int y = DL_Y0 + i * (DL_H + 4);
    it.filled_rectangle(RAND, y, BREITE - 2 * RAND, DL_H, i == e_duenger ? FARBE_AKTIV : FARBE_TASTE);
    char t[72];
    snprintf(t, sizeof(t), "%s%s%s", d.loesung, d.variante[0] ? ", " : "", d.variante);
    it.print(RAND + 8, y + DL_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, t);
  }
  it.print(RAND, 240, schrift, FARBE_GRAU, TextAlign::CENTER_LEFT, "Werte laut Hersteller, mit Etikett vergleichen");
  // Zurück unten links, wie auf allen Unterseiten
  it.filled_rectangle(8, EU_Y, EU_B, EU_H, FARBE_TASTE);
  it.print(8 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Zurück");
}

// Liste offen: -2 = Zurück, -1 = daneben, sonst gewählter Eintrag.
inline int duenger_liste_treffer(int x, int y) {
  if (y >= EU_Y && y < EU_Y + EU_H && x >= 8 && x < 8 + EU_B) return -2;
  if (y < DL_Y0 || x < RAND || x >= BREITE - RAND) return -1;
  const int i = (y - DL_Y0) / (DL_H + 4);
  if (i >= duenger::ANZAHL || (y - DL_Y0) % (DL_H + 4) >= DL_H) return -1;
  return i;
}

// Taste "Dünger aus Liste" in Schritt 1 des Süßwasser-Assistenten
inline bool duenger_taste(int x, int y) {
  if (e_modus != 0 || e_schritt != 1) return false;
  if (x < RAND || x >= RAND + DL_TASTE_B || y < DL_TASTE_Y || y >= DL_TASTE_Y + BZ_H) return false;
  e_liste = true;
  return true;
}

// Zeitfenster-Schritt: Plus/Minus in 30-Minuten-Schritten.
inline bool zeit_taste(int x, int y) {
  // Umschalter "feste Uhrzeit / vor Licht-an" (zweite Zeile, nur bei 1 Gabe)
  if (e_anzahl <= 1 && y >= ZEIT_Y2 && y < ZEIT_Y2 + ZEIT_H) {
    e_licht = !e_licht;
    return true;
  }
  const int r = plusminus_richtung(x);
  if (r == 0) return false;
  if (y >= ZEIT_Y1 && y < ZEIT_Y1 + ZEIT_H) {
    if (e_licht_aktiv()) {
      vorlauf_aendern(r);
      return true;
    }
    e_erste = std::max(0, std::min(1410, e_erste + r * ZEIT_SCHRITT));
    if (e_anzahl <= 1) e_letzte = e_erste;
    else if (e_letzte < e_erste) e_letzte = e_erste;
    return true;
  }
  if (e_anzahl > 1 && y >= ZEIT_Y2 && y < ZEIT_Y2 + ZEIT_H) {
    e_letzte = std::max(e_erste, std::min(1410, e_letzte + r * ZEIT_SCHRITT));
    return true;
  }
  return false;
}

// Ergebnis von "Weiter"
enum WeiterErgebnis : uint8_t { W_FEHLER, W_SCHRITT, W_RUECKFRAGE, W_SENDEN };

static void rueckfrage_obergrenze(float menge) {
  char t[64];
  b_titel = "Obergrenze anheben?";
  snprintf(t, sizeof(t), "Tagesmenge Kanal %d: %s ml", e_kanal, zahl_text(menge, 2).c_str());
  b_zeile1 = t;
  snprintf(t, sizeof(t), "Das ist mehr als die Obergrenze (%s ml).", zahl_text(e_max_alt, 1).c_str());
  b_zeile2 = t;
  snprintf(t, sizeof(t), "Ist die Menge richtig? Neue Grenze: %s ml", zahl_text(e_max_neu, 1).c_str());
  b_zeile3 = t;
  b_ja = "Ja, anheben";
  b_aktion = 1;
}

// Schritt mit der Plus/Minus-Eingabe der Gaben pro Tag
inline int schritt_anzahl() { return e_modus == 2 ? 2 : 3; }
// Schritt mit dem Zeitfenster
inline int schritt_zeit() { return e_modus == 2 ? 3 : 4; }
// Letzter Schritt (Zusammenfassung)
inline int schritt_letzter() { return e_modus == 2 ? 4 : (e_modus == 1 ? 1 : 5); }

// "Weiter" prüft die Eingabe des Schritts.
inline WeiterErgebnis einrichten_weiter() {
  e_fehler.clear();
  char t[64];
  b_aktion = 1;
  if (e_modus == 2) {
    if (e_schritt == 1) {
      const float m = zahl_wert(e_zahl);
      if (std::isnan(m) || m < 0.1f || m > 1000.0f) { e_fehler = "Bitte 0,1 bis 1000 ml eingeben"; return W_FEHLER; }
      e_menge = roundf(m * 100.0f) / 100.0f;
    } else if (e_schritt == schritt_letzter()) {
      // Obergrenze zieht automatisch auf die Tagesmenge mit (Entscheidung des Nutzers)
      e_max_neu = e_menge;
      return W_SENDEN;
    }
    if (e_schritt == schritt_anzahl() && e_anzahl <= 1) e_letzte = e_erste;
    e_schritt++;
    return W_SCHRITT;
  }
  if (e_modus == 1) {
    const float m = zahl_wert(e_zahl);
    if (std::isnan(m) || m < 0.5f || m > 1000.0f) { e_fehler = "Bitte 0,5 bis 1000 ml eingeben"; return W_FEHLER; }
    e_max_neu = roundf(m * 10.0f) / 10.0f;
    const bool hoeher = std::isnan(e_max_alt) || e_max_neu > e_max_alt;
    b_titel = hoeher ? "Obergrenze anheben?" : "Obergrenze senken?";
    snprintf(t, sizeof(t), "Kanal %d: von %s auf %s ml pro Tag", e_kanal,
             std::isnan(e_max_alt) ? "?" : zahl_text(e_max_alt, 1).c_str(), zahl_text(e_max_neu, 1).c_str());
    b_zeile1 = t;
    b_zeile2 = hoeher ? "Die Pumpe darf dann mehr pro Tag dosieren." : "Eine höhere Tagesmenge wird gesenkt.";
    b_zeile3 = "Ist das richtig?";
    b_ja = hoeher ? "Ja, anheben" : "Ja, senken";
    return W_RUECKFRAGE;
  }
  if (e_schritt == 1) {
    const float w = zahl_wert(e_zahl);
    if (std::isnan(w) || w < 1.0f || w > 5000.0f) { e_fehler = "Bitte 1 bis 5000 l eingeben"; return W_FEHLER; }
    e_wasser = roundf(w);
    e_zahl = zahl_text(e_empf, 2);
  } else if (e_schritt == 2 && e_bezug_eingabe) {
    // Eigene Bezugsmenge übernehmen, dann zurück zur Empfehlung
    const float b = zahl_wert(e_zahl);
    if (std::isnan(b) || b < 1.0f || b > 1000.0f) { e_fehler = "Bitte 1 bis 1000 l eingeben"; return W_FEHLER; }
    e_bezug_eigen = roundf(b);
    e_bezug = 1;
    e_bezug_eingabe = false;
    e_zahl = zahl_text(e_empf, 2);
    return W_SCHRITT;
  } else if (e_schritt == 2) {
    const float e = zahl_wert(e_zahl);
    if (std::isnan(e) || e <= 0.0f || e > 100.0f) { e_fehler = "Bitte mehr als 0 bis 100 ml eingeben"; return W_FEHLER; }
    e_empf = roundf(e * 100.0f) / 100.0f;
  } else if (e_schritt == schritt_anzahl()) {
    if (e_anzahl <= 1) e_letzte = e_erste;
  } else if (e_schritt == schritt_letzter()) {
    // Übernehmen: über der Obergrenze erst nachfragen
    const float menge = roundf(e_tagesmenge() * 100.0f) / 100.0f;
    if (!std::isnan(e_max_alt) && menge > e_max_alt) {
      e_max_neu = obergrenze_vorschlag(menge);
      rueckfrage_obergrenze(menge);
      return W_RUECKFRAGE;
    }
    e_max_neu = -1.0f;
    return W_SENDEN;
  }
  if (e_schritt < schritt_letzter()) e_schritt++;
  return W_SCHRITT;
}

// Rückfrage-Seite: [Abbrechen] links, [Ja ...] rechts (Lage wie beim Not-Aus).
inline void rueckfrage_zeichnen(Display &it, BaseFont *schrift) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_WARNUNG);
  it.print(RAND, KOPF_H / 2, schrift, Color::BLACK, TextAlign::CENTER_LEFT, b_titel.c_str());
  it.print(BREITE / 2, 76, schrift, Color::WHITE, TextAlign::CENTER, b_zeile1.c_str());
  it.print(BREITE / 2, 112, schrift, Color::WHITE, TextAlign::CENTER, b_zeile2.c_str());
  it.print(BREITE / 2, 150, schrift, FARBE_WARNUNG, TextAlign::CENTER, b_zeile3.c_str());
  it.filled_rectangle(FRAGE_ABBRUCH_X, FRAGE_Y, FRAGE_B, FRAGE_H, FARBE_TASTE);
  it.print(FRAGE_ABBRUCH_X + FRAGE_B / 2, FRAGE_Y + FRAGE_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Abbrechen");
  it.filled_rectangle(FRAGE_FREIGABE_X, FRAGE_Y, FRAGE_B, FRAGE_H, FARBE_TASTE_OK);
  it.print(FRAGE_FREIGABE_X + FRAGE_B / 2, FRAGE_Y + FRAGE_H / 2, schrift, Color::WHITE, TextAlign::CENTER,
           b_ja.c_str());
}

inline void einrichten_zurueck() {
  e_fehler.clear();
  if (e_modus == 1) return;
  if (e_modus == 2) {
    if (e_schritt == 2) e_zahl = zahl_text(e_menge, 2);
    if (e_schritt > 1) e_schritt--;
    return;
  }
  if (e_schritt == 2 && e_bezug_eingabe) {
    // Eingabe der eigenen Bezugsmenge abbrechen
    e_bezug_eingabe = false;
    e_zahl = zahl_text(e_empf, 2);
    return;
  }
  if (e_schritt == 2) e_zahl = zahl_text(e_wasser, 0);
  if (e_schritt == 3) e_zahl = zahl_text(e_empf, 2);
  if (e_schritt > 1) e_schritt--;
}

// "Gaben um 08:00, 12:00, 16:00, 20:00" bzw. "von 08:00 bis 20:00" bei vielen Gaben
inline std::string zeitfenster_text() {
  if (e_licht_aktiv()) {
    char v[48];
    snprintf(v, sizeof(v), "Gabe %d Minuten vor Licht-an", e_vorlauf);
    return v;
  }
  if (e_anzahl <= 1) return "Gabe um " + uhrzeit(e_erste);
  if (e_anzahl <= 4) {
    std::string t = "Gaben um ";
    for (int i = 0; i < e_anzahl; i++) {
      const int m = e_erste + (int) lroundf((float) (e_letzte - e_erste) * i / (e_anzahl - 1));
      if (i) t += ", ";
      t += uhrzeit(m);
    }
    return t;
  }
  return "Gaben von " + uhrzeit(e_erste) + " bis " + uhrzeit(e_letzte);
}

inline void zeitfenster_zeichnen(Display &it, BaseFont *schrift) {
  it.print(RAND, 48, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Wann soll dosiert werden?");
  if (e_anzahl <= 1) {
    if (e_licht) {
      char v[16];
      snprintf(v, sizeof(v), "%d min", e_vorlauf);
      plusminus_bei(it, schrift, ZEIT_Y1, ZEIT_H, "Vor Licht-an", v);
    } else {
      plusminus_bei(it, schrift, ZEIT_Y1, ZEIT_H, "Uhrzeit", uhrzeit(e_erste).c_str());
    }
    it.filled_rectangle(RAND, ZEIT_Y2, BREITE - 2 * RAND, ZEIT_H, e_licht ? FARBE_AKTIV : FARBE_TASTE);
    it.print(BREITE / 2, ZEIT_Y2 + ZEIT_H / 2, schrift, Color::WHITE, TextAlign::CENTER,
             e_licht ? "vor Licht-an (antippen: Uhrzeit)" : "feste Uhrzeit (antippen: Licht)");
  } else {
    plusminus_bei(it, schrift, ZEIT_Y1, ZEIT_H, "Erste Gabe", uhrzeit(e_erste).c_str());
    plusminus_bei(it, schrift, ZEIT_Y2, ZEIT_H, "Letzte Gabe", uhrzeit(e_letzte).c_str());
  }
  it.print(RAND, 210, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, zeitfenster_text().c_str());
}

inline void einrichten_zeichnen(Display &it, BaseFont *schrift, const std::string &loesung) {
  if (e_liste) {
    duenger_liste_zeichnen(it, schrift);
    return;
  }
  it.fill(Color::BLACK);
  char zusatz[24];
  if (e_modus == 1) snprintf(zusatz, sizeof(zusatz), " - Obergrenze");
  else snprintf(zusatz, sizeof(zusatz), "  (%d/%d)", e_schritt, schritt_letzter());
  kanal_kopf(it, schrift, e_kanal, loesung, zusatz);

  auto feld = [&](const char *frage, const char *einheit) {
    it.print(RAND, 52, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, frage);
    it.rectangle(RAND, 86, 230, 48, FARBE_RAHMEN);
    it.print(RAND + 10, 110, schrift, Color::WHITE, TextAlign::CENTER_LEFT, e_zahl.c_str());
    it.print(RAND + 220, 110, schrift, FARBE_GRAU, TextAlign::CENTER_RIGHT, einheit);
    // Zahlenfeld
    for (int i = 0; i < 12; i++) {
      const int x = ZF_X + (i % 3) * ZF_B;
      const int y = ZF_Y + (i / 3) * ZF_H;
      it.filled_rectangle(x + 2, y + 2, ZF_B - 4, ZF_H - 4, FARBE_TASTE);
      const int mx = x + ZF_B / 2, my = y + ZF_H / 2;
      if (ZF_TASTEN[i][0] == '<') {
        it.filled_triangle(mx - 15, my, mx - 4, my - 10, mx - 4, my + 10, Color::WHITE);
        it.filled_rectangle(mx - 4, my - 5, 17, 10, Color::WHITE);
      } else {
        it.print(mx, my, schrift, Color::WHITE, TextAlign::CENTER, ZF_TASTEN[i]);
      }
    }
  };

  char text[64];
  if (e_modus == 2) {
    // Seewasser: Tagesmenge direkt
    if (e_schritt == 1) {
      feld("Tagesmenge (Seewasser)", "ml");
    } else if (e_schritt == 2) {
      it.print(RAND, 60, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Wie oft pro Tag dosieren?");
      snprintf(text, sizeof(text), "%d", e_anzahl);
      plusminus_bei(it, schrift, 110, 56, "Dosierungen", text);
      snprintf(text, sizeof(text), "je Gabe ca. %s ml", zahl_text(e_menge / e_anzahl, 2).c_str());
      it.print(RAND, 190, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, text);
    } else if (e_schritt == schritt_zeit()) {
      zeitfenster_zeichnen(it, schrift);
    } else {
      it.print(RAND, 54, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Ist die Menge richtig?");
      snprintf(text, sizeof(text), "Tagesmenge: %s ml", zahl_text(e_menge, 2).c_str());
      it.print(RAND, 86, schrift, FARBE_OK, TextAlign::TOP_LEFT, text);
      snprintf(text, sizeof(text), "%d Gaben zu je ca. %s ml", e_anzahl, zahl_text(e_menge / e_anzahl, 2).c_str());
      it.print(RAND, 114, schrift, Color::WHITE, TextAlign::TOP_LEFT, text);
      it.print(RAND, 142, schrift, Color::WHITE, TextAlign::TOP_LEFT, zeitfenster_text().c_str());
      snprintf(text, sizeof(text), "Obergrenze wird auf %s ml gesetzt.", zahl_text(e_menge, 2).c_str());
      it.print(RAND, 180, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, text);
    }
  } else if (e_modus == 1) {
    feld("Höchstens pro Tag", "ml");
    snprintf(text, sizeof(text), "bisher: %s ml", std::isnan(e_max_alt) ? "unbekannt" : zahl_text(e_max_alt, 1).c_str());
    it.print(RAND, 146, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, text);
  } else if (e_schritt == 1) {
    feld("Wassermenge, alle Kanäle", "l");
    if (e_duenger >= 0) {
      std::string v = std::string("Vorschlag: ") + duenger::LISTE[e_duenger].loesung;
      it.print(RAND, 146, schrift, FARBE_OK, TextAlign::TOP_LEFT, v.c_str());
    }
    it.filled_rectangle(RAND, DL_TASTE_Y, DL_TASTE_B, BZ_H, FARBE_TASTE);
    it.print(RAND + DL_TASTE_B / 2, DL_TASTE_Y + BZ_H / 2, schrift, Color::WHITE, TextAlign::CENTER,
             "Dünger aus Liste");
  } else if (e_schritt == 2) {
    if (e_bezug_eingabe) {
      feld("Bezugsmenge laut Flasche", "l");
      it.print(RAND, 146, schrift, FARBE_WARNUNG, TextAlign::TOP_LEFT, "z. B. 33, dann Weiter");
    } else {
      snprintf(text, sizeof(text), "Empfehlung pro %s / Tag", bezug_text(e_bezug).c_str());
      feld(text, "ml");
      it.print(RAND, 146, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "bezogen auf (Mitte: frei)");
    }
    for (int i = 0; i < 3; i++) {
      const int bx = RAND + i * (BZ_B + 4);
      it.filled_rectangle(bx, BZ_Y, BZ_B, BZ_H, i == e_bezug ? FARBE_AKTIV : FARBE_TASTE);
      if (i == 1) it.rectangle(bx + 2, BZ_Y + 2, BZ_B - 4, BZ_H - 4, Color::WHITE);  // frei wählbar
      it.print(bx + BZ_B / 2, BZ_Y + BZ_H / 2, schrift, Color::WHITE, TextAlign::CENTER, bezug_text(i).c_str());
    }
  } else if (e_schritt == schritt_zeit()) {
    zeitfenster_zeichnen(it, schrift);
  } else if (e_schritt == 3) {
    it.print(RAND, 60, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Wie oft pro Tag dosieren?");
    snprintf(text, sizeof(text), "%d", e_anzahl);
    plusminus_bei(it, schrift, 110, 56, "Dosierungen", text);
    const float x = e_tagesmenge();
    snprintf(text, sizeof(text), "je Gabe ca. %s ml", zahl_text(x / e_anzahl, 2).c_str());
    it.print(RAND, 190, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, text);
  } else {
    const float x = e_tagesmenge();
    it.print(RAND, 54, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Ist die Menge richtig?");
    snprintf(text, sizeof(text), "%s l, %s ml pro %s", zahl_text(e_wasser, 0).c_str(), zahl_text(e_empf, 2).c_str(),
             bezug_text(e_bezug).c_str());
    it.print(RAND, 80, schrift, Color::WHITE, TextAlign::TOP_LEFT, text);
    snprintf(text, sizeof(text), "Tagesmenge: %s ml", zahl_text(x, 2).c_str());
    it.print(RAND, 108, schrift, FARBE_OK, TextAlign::TOP_LEFT, text);
    snprintf(text, sizeof(text), "%d Gaben zu je ca. %s ml", e_anzahl, zahl_text(x / e_anzahl, 2).c_str());
    it.print(RAND, 136, schrift, Color::WHITE, TextAlign::TOP_LEFT, text);
    it.print(RAND, 164, schrift, Color::WHITE, TextAlign::TOP_LEFT, zeitfenster_text().c_str());
    if (!std::isnan(e_max_alt) && roundf(x * 100.0f) / 100.0f > e_max_alt) {
      snprintf(text, sizeof(text), "Über der Obergrenze (%s ml)!", zahl_text(e_max_alt, 1).c_str());
      it.print(RAND, 198, schrift, FARBE_WARNUNG, TextAlign::TOP_LEFT, text);
    } else {
      snprintf(text, sizeof(text), "Obergrenze: %s ml", std::isnan(e_max_alt) ? "unbekannt" : zahl_text(e_max_alt, 1).c_str());
      it.print(RAND, 198, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, text);
    }
  }

  if (!e_fehler.empty()) it.print(RAND, 232, schrift, FARBE_WARNUNG, TextAlign::CENTER_LEFT, e_fehler.c_str());

  static const char *const UNTEN[3] = {"Abbrechen", "Schritt zurück", "Weiter"};
  for (int i = 0; i < 3; i++) {
    const int bx = 8 + i * (EU_B + 8);
    Color f = FARBE_TASTE;
    const char *t = UNTEN[i];
    const bool letzter = e_schritt == schritt_letzter();
    if (i == 2) { f = letzter ? FARBE_TASTE_OK : FARBE_AKTIV; if (letzter) t = "Übernehmen"; }
    it.filled_rectangle(bx, EU_Y, EU_B, EU_H, f);
    it.print(bx + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, t);
  }
}

// ------------------------------------------------------------ UTF-8

// Anzahl Zeichen (nicht Bytes). Umlaute sind in UTF-8 zwei Bytes lang.
inline size_t utf8_laenge(const std::string &s) {
  size_t n = 0;
  for (char c : s)
    if ((c & 0xC0) != 0x80) n++;
  return n;
}

// Letztes Zeichen löschen, auch wenn es ein Umlaut ist.
inline void utf8_loeschen(std::string &s) {
  if (s.empty()) return;
  size_t i = s.size() - 1;
  while (i > 0 && (static_cast<unsigned char>(s[i]) & 0xC0) == 0x80) i--;
  s.erase(i);
}

// ------------------------------------------------------------ Lichtseite
//
// Elf Kanäle auf zwei Blättern (Reiter "K1–6" und "K7–11"), damit die Zeilen
// groß genug zum Antippen bleiben. Eine Zeile antippen öffnet die Kanal-Seite: Maximum
// mit Plus/Minus einstellen, Kanal umbenennen. Gesendet wird erst mit
// "Übernehmen" (Zähler an die Lichtsteuerung, wie bei der Pumpe).

static const int LICHT_KANAELE = 11;
static const int LICHT_PRO_BLATT = 6;
static const int LICHT_REITER_Y = 44;  // Reiter y 44 – 75
static const int LICHT_REITER_H = 32;
static const int LICHT_Y0 = 78;   // Oberkante der ersten Zeile
static const int LICHT_H = 32;    // 6 Zeilen bis y = 270

inline int licht_blatt = 0;       // 0 = Kanal 1–6, 1 = Kanal 7–11

inline int licht_erster() { return licht_blatt * LICHT_PRO_BLATT; }
inline int licht_letzter() { return std::min(LICHT_KANAELE, licht_erster() + LICHT_PRO_BLATT); }

// Reiter oben auf der Lichtseite: zwei Blätter mit Kanälen, "Sonne" (Tageslicht),
// "Mond" und "Mehr" (Gewitter, Eingewöhnung).
static const int LICHT_REITER_N = 5;
static const int LICHT_REITER_B = (BREITE - (LICHT_REITER_N + 1) * 8) / LICHT_REITER_N;
inline void licht_reiter(Display &it, BaseFont *schrift) {
  static const char *const TEXT[LICHT_REITER_N] = {"K1 - 6", "K7 - 11", "Sonne", "Mond", "Mehr"};
  const int b = LICHT_REITER_B;
  for (int i = 0; i < LICHT_REITER_N; i++) {
    const int x = 8 + i * (b + 8);
    it.filled_rectangle(x, LICHT_REITER_Y, b, LICHT_REITER_H - 4, i == licht_blatt ? FARBE_AKTIV : FARBE_TASTE);
    it.print(x + b / 2, LICHT_REITER_Y + (LICHT_REITER_H - 4) / 2, schrift, Color::WHITE, TextAlign::CENTER, TEXT[i]);
  }
}

// Reiter getroffen? -1 = nein, 0/1 = Blatt gewechselt, 2 = Tageslicht öffnen, 3 = Mondlicht öffnen,
// 4 = Mehr (Gewitter, Eingewöhnung).
inline int licht_reiter_treffer(int x, int y) {
  if (y < LICHT_REITER_Y || y >= LICHT_REITER_Y + LICHT_REITER_H) return -1;
  const int i = std::min(LICHT_REITER_N - 1, std::max(0, (x - 4) / (LICHT_REITER_B + 8)));
  if (i < 2) licht_blatt = i;
  return i;
}
static const int LICHT_BALKEN_X = 132;
static const int LICHT_BALKEN_B = 228;

// Welche Kanalzeile wurde getroffen? -1 = keine. 0 = Kanal 1 ...
inline int licht_treffer(int y) {
  if (y < LICHT_Y0) return -1;
  const int k = licht_erster() + (y - LICHT_Y0) / LICHT_H;
  return k < licht_letzter() ? k : -1;
}

// ------------------------------------------------------------ Lichtfarben
//
// Jeder Lichtkanal hat eine Farbe (Auswahl auf dem Display). Name und Balken
// werden in dieser Farbe gezeichnet. "auto" erkennt die Farbe am Namen:
// Heißt der Kanal "Blau" oder "Blau links", wird er blau.
// Die Reihenfolge muss zu den Optionen der Auswahl in touch-display.yaml passen.

static const int LICHT_FARBEN = 11;
static const char *const LICHT_FARBE_NAME[LICHT_FARBEN] = {
    "auto", "Weiß", "Warmweiß", "Blau", "Royalblau", "Cyan", "Grün", "Rot", "Amber", "Violett", "Pink"};
static const Color LICHT_FARBE_RGB[LICHT_FARBEN] = {
    Color(255, 255, 255), Color(255, 255, 255), Color(255, 200, 120), Color(70, 130, 255), Color(90, 90, 255),
    Color(0, 220, 230),   Color(60, 220, 80),   Color(255, 70, 60),   Color(255, 180, 0),  Color(180, 100, 255),
    Color(255, 110, 190)};

// Kleinbuchstaben, auch für Ä, Ö, Ü (UTF-8).
inline std::string licht_klein(const std::string &s) {
  std::string t;
  for (size_t i = 0; i < s.size(); i++) {
    unsigned char c = s[i];
    if (c == 0xC3 && i + 1 < s.size()) {
      unsigned char d = s[i + 1];
      if (d == 0x84 || d == 0x96 || d == 0x9C) d += 0x20;  // Ä Ö Ü -> ä ö ü
      t += (char) c;
      t += (char) d;
      i++;
    } else {
      t += (char) tolower(c);
    }
  }
  return t;
}

// Farbe aus dem Namen erkennen. 0 = keine erkannt.
inline int licht_farbe_aus_name(const std::string &name) {
  const std::string n = licht_klein(name);
  auto hat = [&](const char *w) { return n.find(w) != std::string::npos; };
  if (hat("uv") || hat("violett") || hat("lila")) return 9;
  if (hat("royal")) return 4;
  if (hat("cyan") || hat("türkis") || hat("tuerkis")) return 5;
  if (hat("blau") || hat("blue")) return 3;
  if (hat("grün") || hat("gruen") || hat("green")) return 6;
  if (hat("pink") || hat("rosa") || hat("magenta")) return 10;
  if (hat("amber") || hat("gelb") || hat("orange")) return 8;
  if (hat("warm")) return 2;
  if (hat("rot") || hat("red")) return 7;
  if (hat("weiß") || hat("weiss") || hat("white") || hat("kalt")) return 1;
  return 0;
}

// Wirksame Farbe: gewählte Farbe, bei "auto" die aus dem Namen. 0 = keine.
inline int licht_farbe(int wahl, const std::string &name) {
  if (wahl >= 1 && wahl < LICHT_FARBEN) return wahl;
  return licht_farbe_aus_name(name);
}

// Name eines Lichtkanals, sonst "Kanal k".
inline std::string licht_name(int kanal, const std::string &name) {
  if (!name.empty()) return name;
  char t[12];
  snprintf(t, sizeof(t), "Kanal %d", kanal);
  return t;
}

// Eine Zeile: Name, Balken mit aktueller Helligkeit und Strich beim Maximum,
// rechts "aktuell / Maximum". Ein gekoppelter Kanal zeigt "= K7" statt des Maximums.
inline void licht_zeile(Display &it, BaseFont *schrift, int k, const std::string &name, float aktuell, float maximum,
                        bool verbunden, int gekoppelt = 0, int farbwahl = 0, bool mond = false) {
  const int f = licht_farbe(farbwahl, name);
  const Color name_farbe = f > 0 ? LICHT_FARBE_RGB[f] : Color::WHITE;
  const Color balken_farbe = f > 0 ? LICHT_FARBE_RGB[f] : Color(230, 200, 60);
  const int y = LICHT_Y0 + (k - licht_erster()) * LICHT_H;
  const int my = y + LICHT_H / 2;
  // Name höchstens 10 Zeichen, damit er nicht in den Balken läuft.
  std::string n = licht_name(k + 1, name);
  while (utf8_laenge(n) > 10) utf8_loeschen(n);
  it.print(RAND, my, schrift, name_farbe, TextAlign::CENTER_LEFT, n.c_str());
  const bool werte = verbunden && !std::isnan(aktuell) && !std::isnan(maximum);
  balken(it, LICHT_BALKEN_X, y + 6, LICHT_BALKEN_B, LICHT_H - 12, werte ? aktuell / 100.0f : NAN,
         balken_farbe);
  if (werte && maximum > 0.0f) {
    const int mx = LICHT_BALKEN_X + 2 + (int) ((LICHT_BALKEN_B - 4) * std::min(maximum, 100.0f) / 100.0f);
    it.vertical_line(mx, y + 3, LICHT_H - 6, Color::WHITE);
  }
  char t[20];
  if (werte && mond) snprintf(t, sizeof(t), "%.0f %% Mond", aktuell);
  else if (werte && gekoppelt > 0) snprintf(t, sizeof(t), "%.0f %% =K%d", aktuell, gekoppelt);
  else if (werte) snprintf(t, sizeof(t), "%.0f/%.0f %%", aktuell, maximum);
  else snprintf(t, sizeof(t), "-- %%");
  it.print(BREITE - RAND, my, schrift, werte ? Color::WHITE : FARBE_GRAU, TextAlign::CENTER_RIGHT, t);
}

// Kanal-Seite: Zustand der Bearbeitung
inline int lk_kanal = 1;        // 1..11
inline int lk_wert = 50;        // neues Maximum (%)
inline float lk_alt = NAN;      // Maximum laut Lichtsteuerung
inline int lk_farbe = 0;        // Farbwahl (Index in LICHT_FARBE_NAME)

inline void licht_kanal_start(int kanal, float maximum, int farbe = 0) {
  lk_kanal = kanal;
  lk_farbe = (farbe >= 0 && farbe < LICHT_FARBEN) ? farbe : 0;
  lk_alt = maximum;
  lk_wert = std::isnan(maximum) ? 50 : (int) lroundf(maximum);
}

// Plus/Minus in 5-%-Schritten, 0 bis 100.
inline void licht_kanal_schritt(int richtung) {
  int v = lk_wert + richtung * 5;
  if (richtung > 0) v = (v / 5) * 5;
  else if (lk_wert % 5 != 0) v = (lk_wert / 5) * 5;
  lk_wert = std::max(0, std::min(100, v));
}

static const int LK_PM_Y = 86;    // Zeile "Maximum"
static const int LK_PM_H = 50;
static const int LK_FB_Y = 140;   // Zeile "Farbe"
static const int LK_FB_H = 50;
static const int LK_KOPIE_X = 300;  // Taste "Kopieren auf"
static const int LK_KOPIE_Y = 198;
static const int LK_KOPIE_H = 44;
inline bool licht_kanal_kopie_treffer(int x, int y) {
  return x >= LK_KOPIE_X && y >= LK_KOPIE_Y && y < LK_KOPIE_Y + LK_KOPIE_H;
}
inline bool licht_kanal_pm_treffer(int y) { return y >= LK_PM_Y && y < LK_PM_Y + LK_PM_H; }
inline bool licht_kanal_fb_treffer(int y) { return y >= LK_FB_Y && y < LK_FB_Y + LK_FB_H; }

// Farbe weiterschalten (rundum).
inline void licht_farbe_schritt(int richtung) {
  lk_farbe = (lk_farbe + richtung + LICHT_FARBEN) % LICHT_FARBEN;
}

inline void licht_kanal_zeichnen(Display &it, BaseFont *schrift, const std::string &name, float aktuell,
                                 bool verbunden, int gekoppelt = 0) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  char t[64];
  snprintf(t, sizeof(t), "Licht Kanal %d%s%s", lk_kanal, name.empty() ? "" : ": ", name.c_str());
  const int f = licht_farbe(lk_farbe, name);
  it.print(RAND, KOPF_H / 2, schrift, f > 0 ? LICHT_FARBE_RGB[f] : Color::WHITE, TextAlign::CENTER_LEFT, t);

  // Zustand: jetzt und bisheriges Maximum in einer Zeile
  char jetzt[16], bisher[16];
  if (std::isnan(aktuell)) snprintf(jetzt, sizeof(jetzt), "--");
  else snprintf(jetzt, sizeof(jetzt), "%.0f %%", aktuell);
  if (std::isnan(lk_alt)) snprintf(bisher, sizeof(bisher), "?");
  else snprintf(bisher, sizeof(bisher), "%.0f %%", lk_alt);
  if (!verbunden) snprintf(t, sizeof(t), "Lichtsteuerung nicht verbunden");
  else snprintf(t, sizeof(t), "Jetzt: %s   Maximum bisher: %s", jetzt, bisher);
  it.print(RAND, 52, schrift, verbunden ? FARBE_GRAU : FARBE_WARNUNG, TextAlign::TOP_LEFT, t);

  snprintf(t, sizeof(t), "%d %%", lk_wert);
  plusminus_bei(it, schrift, LK_PM_Y, LK_PM_H, "Maximum", t);

  // Farbe: Feld mit der wirksamen Farbe, daneben der Name der Auswahl
  plusminus_bei(it, schrift, LK_FB_Y, LK_FB_H, "Farbe", "");
  const Color c = f > 0 ? LICHT_FARBE_RGB[f] : FARBE_GRAU;
  it.filled_rectangle(110, LK_FB_Y + 12, 50, LK_FB_H - 24, c);
  it.rectangle(110, LK_FB_Y + 12, 50, LK_FB_H - 24, FARBE_RAHMEN);
  if (lk_farbe == 0 && f > 0) snprintf(t, sizeof(t), "auto");
  else snprintf(t, sizeof(t), "%s", LICHT_FARBE_NAME[lk_farbe]);
  it.print((PM_MINUS_X + PM_B + PM_PLUS_X) / 2, LK_FB_Y + LK_FB_H / 2, schrift, lk_farbe == 0 ? Color::WHITE : c,
           TextAlign::CENTER, t);

  if (gekoppelt > 0) {
    snprintf(t, sizeof(t), "Folgt Kanal %d", gekoppelt);
    it.print(RAND, 208, schrift, FARBE_WARNUNG, TextAlign::TOP_LEFT, t);
  } else {
    it.print(RAND, 208, schrift, FARBE_GRAU, TextAlign::TOP_LEFT,
             lk_farbe != 0 ? "Maximum: bei vollem Tag" : (f > 0 ? "Farbe aus dem Namen" : "auto: Farbe aus dem Namen"));
  }
  it.filled_rectangle(LK_KOPIE_X, LK_KOPIE_Y, BREITE - RAND - LK_KOPIE_X, LK_KOPIE_H, FARBE_TASTE);
  it.print((LK_KOPIE_X + BREITE - RAND) / 2, LK_KOPIE_Y + LK_KOPIE_H / 2, schrift, Color::WHITE, TextAlign::CENTER,
           "Kopieren auf");

  static const char *const UNTEN[3] = {"Abbrechen", "Umbenennen", "Übernehmen"};
  static const Color FARBEN[3] = {FARBE_TASTE, FARBE_TASTE, FARBE_TASTE_OK};
  for (int i = 0; i < 3; i++) {
    const int bx = 8 + i * (EU_B + 8);
    it.filled_rectangle(bx, EU_Y, EU_B, EU_H, FARBEN[i]);
    it.print(bx + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, UNTEN[i]);
  }
}

// ------------------------------------------------------------ Mondlicht
//
// Fünf Zeilen mit Plus/Minus, unten [Abbrechen] und [Übernehmen].
// Gesendet wird erst mit "Übernehmen" (Zähler an die Lichtsteuerung).

inline int mo_kanal = 0;        // 0 = keiner, 1..11
inline int mo_modus = 1;        // 0 = aus, 1 = nach Mondphase, 2 = feste Stärke
inline int mo_max_halb = 10;    // Stärke bei Vollmond in halben Prozent (0..60)
inline int mo_fest_halb = 6;    // feste Stärke in halben Prozent (0..60)
inline bool mo_tags = true;     // Mondkanal auch im Tagesverlauf

static const int MOND_Y0 = 76;
static const int MOND_H = 34;
static const int MOND_ZEILEN = 5;

inline void mond_start(float kanal, float modus, float maximum, float fest, float tags) {
  mo_kanal = std::isnan(kanal) ? 0 : std::max(0, std::min(11, (int) lroundf(kanal)));
  mo_modus = std::isnan(modus) ? 1 : std::max(0, std::min(2, (int) lroundf(modus)));
  mo_max_halb = std::isnan(maximum) ? 10 : std::max(0, std::min(60, (int) lroundf(maximum * 2.0f)));
  mo_fest_halb = std::isnan(fest) ? 6 : std::max(0, std::min(60, (int) lroundf(fest * 2.0f)));
  mo_tags = std::isnan(tags) ? true : tags > 0.5f;
}

// Welche Zeile? -1 = keine
inline int mond_zeile(int y) {
  if (y < MOND_Y0 || y >= MOND_Y0 + MOND_ZEILEN * MOND_H) return -1;
  return (y - MOND_Y0) / MOND_H;
}

inline void mond_schritt(int zeile, int r) {
  if (zeile == 0) mo_kanal = (mo_kanal + r + 12) % 12;
  else if (zeile == 1) mo_modus = (mo_modus + r + 3) % 3;
  else if (zeile == 2) mo_max_halb = std::max(0, std::min(60, mo_max_halb + r));
  else if (zeile == 3) mo_fest_halb = std::max(0, std::min(60, mo_fest_halb + r));
  else if (zeile == 4) mo_tags = !mo_tags;
}

inline std::string halbe_prozent(int h) {
  char t[12];
  snprintf(t, sizeof(t), "%d,%d %%", h / 2, (h % 2) * 5);
  return t;
}

inline void mond_zeichnen(Display &it, BaseFont *schrift, const char *phase, const std::string *namen) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, "Mondlicht");
  it.print(RAND, 48, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, phase);
  static const char *const MODUS[3] = {"aus", "Mondphase", "fest"};
  char k[24];
  if (mo_kanal == 0) snprintf(k, sizeof(k), "keiner");
  else if (namen != nullptr && !namen[mo_kanal - 1].empty()) snprintf(k, sizeof(k), "K%d %s", mo_kanal, namen[mo_kanal - 1].c_str());
  else snprintf(k, sizeof(k), "Kanal %d", mo_kanal);
  std::string kt = k;
  while (utf8_laenge(kt) > 9) utf8_loeschen(kt);
  plusminus_bei(it, schrift, MOND_Y0, MOND_H, "Mondkanal", kt.c_str());
  plusminus_bei(it, schrift, MOND_Y0 + MOND_H, MOND_H, "Mondlicht", MODUS[mo_modus]);
  plusminus_bei(it, schrift, MOND_Y0 + 2 * MOND_H, MOND_H, "Bei Vollmond", halbe_prozent(mo_max_halb).c_str());
  plusminus_bei(it, schrift, MOND_Y0 + 3 * MOND_H, MOND_H, "Feste Stärke", halbe_prozent(mo_fest_halb).c_str());
  plusminus_bei(it, schrift, MOND_Y0 + 4 * MOND_H, MOND_H, "Auch tagsüber", mo_tags ? "an" : "aus");
  const int b1 = 8, b3 = 8 + 2 * (EU_B + 8);
  it.filled_rectangle(b1, EU_Y, EU_B, EU_H, FARBE_TASTE);
  it.print(b1 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Abbrechen");
  it.filled_rectangle(b3, EU_Y, EU_B, EU_H, FARBE_TASTE_OK);
  it.print(b3 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Übernehmen");
}

// ------------------------------------------------------------ Tageslicht
//
// Sechs Zeilen mit Plus/Minus, unten [Abbrechen] und [Übernehmen]: Tagesverlauf,
// Zeitverschiebung, feste Zeiten Licht-an/-aus, Dauer Auf-/Untergang,
// Wolkendimmung. Was gerade nicht gilt, ist grau (bleibt einstellbar).
// Der Zustand ("Sonne 08:42-21:00") steht in der Kopfzeile.

inline int tl_verlauf_w = 1;    // 0 = feste Zeiten, 1 = wie am Wetterort
inline int tl_versatz_q = 12;   // Zeitverschiebung in Viertelstunden (-48..48)
inline int tl_an_halb = 22;     // Licht-an fest in halben Stunden (0..47)
inline int tl_aus_halb = 40;    // Licht-aus fest in halben Stunden (0..47)
inline int tl_rampe_5 = 12;     // Dauer Auf-/Untergang in 5 min (0..48)
inline int tl_dimm_5 = 12;      // Wolken dimmen um bis zu, in 5 % (0..18)

static const int TL_Y0 = 44;
static const int TL_H = 34;     // 6 Zeilen bis y = 248
static const int TL_ZEILEN = 6;

inline void tageslicht_start(float verlauf, float versatz, float an, float aus, float rampe, float dimm) {
  tl_verlauf_w = std::isnan(verlauf) ? 1 : (verlauf > 0.5f ? 1 : 0);
  tl_versatz_q = std::isnan(versatz) ? 12 : std::max(-48, std::min(48, (int) lroundf(versatz / 15.0f)));
  tl_an_halb = std::isnan(an) ? 22 : std::max(0, std::min(47, (int) lroundf(an / 30.0f)));
  tl_aus_halb = std::isnan(aus) ? 40 : std::max(0, std::min(47, (int) lroundf(aus / 30.0f)));
  tl_rampe_5 = std::isnan(rampe) ? 12 : std::max(0, std::min(48, (int) lroundf(rampe / 5.0f)));
  tl_dimm_5 = std::isnan(dimm) ? 12 : std::max(0, std::min(18, (int) lroundf(dimm / 5.0f)));
}

inline int tl_zeile(int y) {
  if (y < TL_Y0 || y >= TL_Y0 + TL_ZEILEN * TL_H) return -1;
  return (y - TL_Y0) / TL_H;
}

inline void tageslicht_schritt(int zeile, int r) {
  if (zeile == 0) tl_verlauf_w = 1 - tl_verlauf_w;
  else if (zeile == 1) tl_versatz_q = std::max(-48, std::min(48, tl_versatz_q + r));
  else if (zeile == 2) tl_an_halb = (tl_an_halb + r + 48) % 48;
  else if (zeile == 3) tl_aus_halb = (tl_aus_halb + r + 48) % 48;
  else if (zeile == 4) tl_rampe_5 = std::max(0, std::min(48, tl_rampe_5 + r));
  else if (zeile == 5) tl_dimm_5 = std::max(0, std::min(18, tl_dimm_5 + r));
}

// Kopfzeile "Tageslicht: ..." (kurz für 480 Pixel Breite)
inline void tageslicht_jetzt(char *t, size_t n, bool verbunden, float verlauf, float sonne, float an, float aus) {
  if (!verbunden) { snprintf(t, n, "Tageslicht (nicht verbunden)"); return; }
  const bool zeiten = !std::isnan(an) && !std::isnan(aus) && an >= 0 && aus >= 0;
  const int a = zeiten ? (int) an : 0, e = zeiten ? (int) aus % 1440 : 0;
  if (sonne > 0.5f && zeiten) snprintf(t, n, "Tageslicht: Sonne %02d:%02d - %02d:%02d", a / 60, a % 60, e / 60, e % 60);
  else if (verlauf > 0.5f) snprintf(t, n, "Tageslicht: fest (keine Sonnenzeiten)");
  else if (zeiten) snprintf(t, n, "Tageslicht: fest %02d:%02d - %02d:%02d", a / 60, a % 60, e / 60, e % 60);
  else snprintf(t, n, "Tageslicht: feste Zeiten");
}

inline void tageslicht_zeichnen(Display &it, BaseFont *schrift, const char *kopf) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, kopf);
  const bool wetter = tl_verlauf_w == 1;
  char t[16];
  plusminus_bei(it, schrift, TL_Y0, TL_H, "Tagesverlauf", wetter ? "Wetterort" : "fest");
  const int m = tl_versatz_q * 15;
  snprintf(t, sizeof(t), "%s%d:%02d h", m < 0 ? "-" : "+", abs(m) / 60, abs(m) % 60);
  plusminus_bei(it, schrift, TL_Y0 + TL_H, TL_H, "Verschiebung", t, !wetter);
  snprintf(t, sizeof(t), "%02d:%02d", tl_an_halb / 2, (tl_an_halb % 2) * 30);
  plusminus_bei(it, schrift, TL_Y0 + 2 * TL_H, TL_H, wetter ? "an, o. Wetter" : "Licht-an fest", t, wetter);
  snprintf(t, sizeof(t), "%02d:%02d", tl_aus_halb / 2, (tl_aus_halb % 2) * 30);
  plusminus_bei(it, schrift, TL_Y0 + 3 * TL_H, TL_H, wetter ? "aus, o. Wetter" : "Licht-aus fest", t, wetter);
  snprintf(t, sizeof(t), "%d min", tl_rampe_5 * 5);
  plusminus_bei(it, schrift, TL_Y0 + 4 * TL_H, TL_H, "Auf-/Unterg.", t);
  snprintf(t, sizeof(t), "%d %%", tl_dimm_5 * 5);
  plusminus_bei(it, schrift, TL_Y0 + 5 * TL_H, TL_H, "Wolken dimmen", t);
  const int b1 = 8, b3 = 8 + 2 * (EU_B + 8);
  it.filled_rectangle(b1, EU_Y, EU_B, EU_H, FARBE_TASTE);
  it.print(b1 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Abbrechen");
  it.filled_rectangle(b3, EU_Y, EU_B, EU_H, FARBE_TASTE_OK);
  it.print(b3 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Übernehmen");
}

// ------------------------------------------------------------ Licht: Mehr
// Weitere Lichtprogramme, darunter [Zurück].
// Sieben Kacheln (2 Spalten, 4 Zeilen): Titel und eine Zustandszeile.
static const int MEHR_Y0 = 48;
static const int MEHR_H = 44;
static const int MEHR_B = (BREITE - 2 * RAND - 8) / 2;
static const int MEHR_ANZAHL = 7;
inline void licht_mehr_zeichnen(Display &it, BaseFont *schrift, const char *const text[MEHR_ANZAHL]) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, "Licht: weitere Programme");
  static const char *const TITEL[MEHR_ANZAHL] = {"Gewitter", "Eingewöhnung", "Lichtprofil", "Farbtemperatur",
                                                 "Verlauf 24 h", "Urlaub", "Gruppen"};
  for (int i = 0; i < MEHR_ANZAHL; i++) {
    const int x = RAND + (i % 2) * (MEHR_B + 8), y = MEHR_Y0 + (i / 2) * (MEHR_H + 6);
    it.filled_rectangle(x, y, MEHR_B, MEHR_H, FARBE_TASTE);
    it.print(x + 10, y + 12, schrift, Color::WHITE, TextAlign::CENTER_LEFT, TITEL[i]);
    it.print(x + 10, y + 32, schrift, FARBE_GRAU, TextAlign::CENTER_LEFT, text[i]);
  }
  const int b1 = 8;
  it.filled_rectangle(b1, EU_Y, EU_B, EU_H, FARBE_TASTE);
  it.print(b1 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Zurück");
}
// 1 = Gewitter, 2 = Eingewöhnung, 3 = Zurück, 4 = Profil, 5 = Farbtemperatur,
// 6 = Verlauf, 7 = Urlaub, 8 = Gruppen, 0 = nichts
inline int licht_mehr_treffer(int x, int y) {
  if (y >= EU_Y) return (x < 8 + EU_B) ? 3 : 0;
  static const int WAHL[MEHR_ANZAHL] = {1, 2, 4, 5, 6, 7, 8};
  for (int i = 0; i < MEHR_ANZAHL; i++) {
    const int x0 = RAND + (i % 2) * (MEHR_B + 8), y0 = MEHR_Y0 + (i / 2) * (MEHR_H + 6);
    if (x >= x0 && x < x0 + MEHR_B && y >= y0 && y < y0 + MEHR_H) return WAHL[i];
  }
  return 0;
}

// ------------------------------------------------------------ Lichtprofile
// Drei große Tasten, das aktive Profil hervorgehoben, unten [Zurück].
static const int PR_Y = 56;
static const int PR_H = 90;
inline void profile_zeichnen(Display &it, BaseFont *schrift, const char *kopf, int aktiv) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, kopf);
  for (int i = 0; i < 3; i++) {
    const int x = 8 + i * (EU_B + 8);
    it.filled_rectangle(x, PR_Y, EU_B, PR_H, i == aktiv ? FARBE_AKTIV : FARBE_TASTE);
    char t[16];
    snprintf(t, sizeof(t), "Profil %d", i + 1);
    it.print(x + EU_B / 2, PR_Y + 30, schrift, Color::WHITE, TextAlign::CENTER, t);
    it.print(x + EU_B / 2, PR_Y + 62, schrift, i == aktiv ? Color::WHITE : FARBE_GRAU, TextAlign::CENTER,
             i == aktiv ? "aktiv" : "laden");
  }
  it.print(RAND, 160, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Jedes Profil speichert die Maxima aller");
  it.print(RAND, 182, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "11 Kanäle. Änderungen landen im aktiven");
  it.print(RAND, 204, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Profil. Antippen lädt ein anderes.");
  it.filled_rectangle(8, EU_Y, EU_B, EU_H, FARBE_TASTE);
  it.print(8 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Zurück");
}
// 0..2 = Profil, 3 = Zurück, -1 = nichts
inline int profile_treffer(int x, int y) {
  if (y >= EU_Y) return (x < 8 + EU_B) ? 3 : -1;
  if (y < PR_Y || y >= PR_Y + PR_H) return -1;
  for (int i = 0; i < 3; i++) {
    const int bx = 8 + i * (EU_B + 8);
    if (x >= bx && x < bx + EU_B) return i;
  }
  return -1;
}

// ------------------------------------------------------------ Farbtemperatur
// Zwei Zeilen mit Plus/Minus, darunter die neuen Maxima, unten
// [Abbrechen] [Übernehmen] (include/farbtemperatur.h).
inline int ft_k_250 = 26;     // Farbtemperatur in 250 K (16..40 = 4000..10000 K)
inline int ft_h_5 = 16;       // Helligkeit in 5 % (2..20)
static const int FT_Y0 = 44;
static const int FT_H = 40;
inline void farbtemp_start(int kelvin, int hell) {
  ft_k_250 = std::max(16, std::min(40, kelvin / 250));
  ft_h_5 = std::max(2, std::min(20, hell / 5));
}
inline int ft_zeile(int y) {
  if (y < FT_Y0 || y >= FT_Y0 + 2 * FT_H) return -1;
  return (y - FT_Y0) / FT_H;
}
inline void farbtemp_schritt(int zeile, int r) {
  if (zeile == 0) ft_k_250 = std::max(16, std::min(40, ft_k_250 + r));
  else if (zeile == 1) ft_h_5 = std::max(2, std::min(20, ft_h_5 + r));
}
// vorschau: bis zu 4 Zeilen, durch '\n' getrennt
inline void farbtemp_zeichnen(Display &it, BaseFont *schrift, const std::string &vorschau) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, "Licht: Farbtemperatur");
  char t[16];
  snprintf(t, sizeof(t), "%d K", ft_k_250 * 250);
  plusminus_bei(it, schrift, FT_Y0, FT_H, "Farbtemperatur", t);
  snprintf(t, sizeof(t), "%d %%", ft_h_5 * 5);
  plusminus_bei(it, schrift, FT_Y0 + FT_H, FT_H, "Helligkeit", t);
  int y = 134;
  size_t a = 0;
  while (a <= vorschau.size() && y < EU_Y - 20) {
    size_t e = vorschau.find('\n', a);
    if (e == std::string::npos) e = vorschau.size();
    it.print(RAND, y, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, vorschau.substr(a, e - a).c_str());
    y += 22;
    a = e + 1;
  }
  const int b1 = 8, b3 = 8 + 2 * (EU_B + 8);
  it.filled_rectangle(b1, EU_Y, EU_B, EU_H, FARBE_TASTE);
  it.print(b1 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Abbrechen");
  it.filled_rectangle(b3, EU_Y, EU_B, EU_H, FARBE_TASTE_OK);
  it.print(b3 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Übernehmen");
}

// ------------------------------------------------------------ Verlauf 24 h
// Kurve der letzten 24 Stunden, unten [Zurück] [Tageslicht] [Leistung].
static const int V24_X = 52, V24_Y = 70, V24_B = 416, V24_H = 140;
inline void verlauf_zeichnen(Display &it, BaseFont *schrift, const char *kopf, const float *w, int n, float oben,
                             bool watt) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, kopf);
  it.rectangle(V24_X, V24_Y, V24_B, V24_H, FARBE_RAHMEN);
  char t[16];
  snprintf(t, sizeof(t), watt ? "%.0f W" : "%.0f %%", oben);
  it.print(V24_X - 4, V24_Y, schrift, FARBE_GRAU, TextAlign::TOP_RIGHT, t);
  it.print(V24_X - 4, V24_Y + V24_H, schrift, FARBE_GRAU, TextAlign::BOTTOM_RIGHT, "0");
  it.print(V24_X, V24_Y + V24_H + 4, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "vor 24 h");
  it.print(V24_X + V24_B / 2, V24_Y + V24_H + 4, schrift, FARBE_GRAU, TextAlign::TOP_CENTER, "12 h");
  it.print(V24_X + V24_B, V24_Y + V24_H + 4, schrift, FARBE_GRAU, TextAlign::TOP_RIGHT, "jetzt");
  if (oben <= 0.0f) oben = 1.0f;
  int px = -1, py = -1;
  for (int i = 0; i < n; i++) {
    if (std::isnan(w[i])) continue;
    const float v = std::min(std::max(w[i] / oben, 0.0f), 1.0f);
    const int x = V24_X + 1 + (V24_B - 3) * i / (n - 1);
    const int y = V24_Y + V24_H - 2 - (int) (v * (V24_H - 4));
    if (px >= 0) {
      it.line(px, py, x, y, Color(34, 195, 176));
      it.line(px, py + 1, x, y + 1, Color(34, 195, 176));
    }
    px = x;
    py = y;
  }
  const int b1 = 8, b2 = 8 + EU_B + 8, b3 = 8 + 2 * (EU_B + 8);
  it.filled_rectangle(b1, EU_Y, EU_B, EU_H, FARBE_TASTE);
  it.print(b1 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Zurück");
  it.filled_rectangle(b2, EU_Y, EU_B, EU_H, watt ? FARBE_TASTE : FARBE_AKTIV);
  it.print(b2 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Tageslicht");
  it.filled_rectangle(b3, EU_Y, EU_B, EU_H, watt ? FARBE_AKTIV : FARBE_TASTE);
  it.print(b3 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Leistung");
}

// ------------------------------------------------------------ Urlaub
// Drei Zeilen mit Plus/Minus, darunter die Restmengen-Prüfung, unten
// [Abbrechen] [Beenden] (nur wenn er läuft) [Starten] bzw. [Übernehmen].
inline int ur_tage_w = 14;     // 1..60
inline int ur_dosis_5 = 10;    // Dosierung in 5 % (0..20)
inline int ur_licht_5 = 14;    // Licht in 5 % (2..20)
static const int UR_Y0 = 44;
static const int UR_H = 38;
inline void urlaub_start(int tage, int dosis, int licht_p) {
  ur_tage_w = std::max(1, std::min(60, tage));
  ur_dosis_5 = std::max(0, std::min(20, dosis / 5));
  ur_licht_5 = std::max(2, std::min(20, licht_p / 5));
}
inline int ur_zeile(int y) {
  if (y < UR_Y0 || y >= UR_Y0 + 3 * UR_H) return -1;
  return (y - UR_Y0) / UR_H;
}
inline void urlaub_schritt(int zeile, int r) {
  if (zeile == 0) ur_tage_w = std::max(1, std::min(60, ur_tage_w + r));
  else if (zeile == 1) ur_dosis_5 = std::max(0, std::min(20, ur_dosis_5 + r));
  else if (zeile == 2) ur_licht_5 = std::max(2, std::min(20, ur_licht_5 + r));
}
inline void urlaub_zeichnen(Display &it, BaseFont *schrift, const char *kopf, const char *rest, bool rest_ok,
                            const char *bis, bool laeuft) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, kopf);
  char t[24];
  snprintf(t, sizeof(t), "%d %s", ur_tage_w, ur_tage_w == 1 ? "Tag" : "Tage");
  plusminus_bei(it, schrift, UR_Y0, UR_H, "Dauer", t);
  snprintf(t, sizeof(t), "%d %%", ur_dosis_5 * 5);
  plusminus_bei(it, schrift, UR_Y0 + UR_H, UR_H, "Dosierung", t);
  snprintf(t, sizeof(t), "%d %%", ur_licht_5 * 5);
  plusminus_bei(it, schrift, UR_Y0 + 2 * UR_H, UR_H, "Licht", t);
  it.print(RAND, 164, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, bis);
  it.print(RAND, 188, schrift, rest_ok ? FARBE_GRAU : FARBE_WARNUNG, TextAlign::TOP_LEFT, rest);
  it.print(RAND, 212, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Licht nur dunkler. Danach von selbst zurück.");
  const int b1 = 8, b2 = 8 + EU_B + 8, b3 = 8 + 2 * (EU_B + 8);
  it.filled_rectangle(b1, EU_Y, EU_B, EU_H, FARBE_TASTE);
  it.print(b1 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Abbrechen");
  if (laeuft) {
    it.filled_rectangle(b2, EU_Y, EU_B, EU_H, FARBE_TASTE);
    it.print(b2 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Beenden");
  }
  it.filled_rectangle(b3, EU_Y, EU_B, EU_H, FARBE_TASTE_OK);
  it.print(b3 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, laeuft ? "Übernehmen" : "Starten");
}

// ------------------------------------------------------------ Gewitter
//
// Gewittert es am Wetterort, wird das Licht dunkler und am vollen Tag blitzen
// die gewählten Kanäle. Vier Zeilen mit Plus/Minus, darunter die Blitz-Kanäle
// (11 Felder, gewählt = gefüllt), unten [Abbrechen] [Vorführen] [Übernehmen].
inline bool gw_an_w = false;
inline int gw_dunkel_5 = 4;       // zusätzlich dunkler in 5 % (0..10)
inline int gw_staerke_10 = 6;     // Blitzstärke in 10 % (1..10)
inline int gw_pro_h_w = 20;       // höchstens Blitze pro Stunde (1..60)
inline int gw_kanaele_w = 2047;   // Bitmaske, Bit 0 = Kanal 1

static const int GW_Y0 = 44;
static const int GW_H = 36;       // 4 Zeilen bis y = 188
static const int GW_ZEILEN = 4;
static const int GW_KANAL_Y = 200;
static const int GW_KANAL_H = 40;
static const int GW_KANAL_B = (BREITE - 2 * RAND - 10 * 4) / 11;

inline void gewitter_start(float an, float dunkel, float staerke, float pro_h, float kanaele) {
  gw_an_w = !std::isnan(an) && an > 0.5f;
  gw_dunkel_5 = std::isnan(dunkel) ? 4 : std::max(0, std::min(10, (int) lroundf(dunkel / 5.0f)));
  gw_staerke_10 = std::isnan(staerke) ? 6 : std::max(1, std::min(10, (int) lroundf(staerke / 10.0f)));
  gw_pro_h_w = std::isnan(pro_h) ? 20 : std::max(1, std::min(60, (int) lroundf(pro_h)));
  gw_kanaele_w = std::isnan(kanaele) ? 2047 : std::max(0, std::min(2047, (int) lroundf(kanaele)));
}
inline int gw_zeile(int y) {
  if (y < GW_Y0 || y >= GW_Y0 + GW_ZEILEN * GW_H) return -1;
  return (y - GW_Y0) / GW_H;
}
inline void gewitter_schritt(int zeile, int r) {
  if (zeile == 0) gw_an_w = !gw_an_w;
  else if (zeile == 1) gw_dunkel_5 = std::max(0, std::min(10, gw_dunkel_5 + r));
  else if (zeile == 2) gw_staerke_10 = std::max(1, std::min(10, gw_staerke_10 + r));
  else if (zeile == 3) gw_pro_h_w = std::max(1, std::min(60, gw_pro_h_w + r));
}
// Blitz-Kanal antippen: an/aus. true = getroffen.
inline bool gw_kanal_treffer(int x, int y) {
  if (y < GW_KANAL_Y - 4 || y >= GW_KANAL_Y + GW_KANAL_H + 4) return false;
  const int k = (x - RAND) / (GW_KANAL_B + 4);
  if (k < 0 || k >= 11) return false;
  gw_kanaele_w ^= 1 << k;
  return true;
}
// Kopfzeile "Gewitter: ..." (kurz für 480 Pixel Breite)
inline void gewitter_kopf(char *t, size_t n, bool verbunden, float jetzt, float code) {
  if (!verbunden) { snprintf(t, n, "Gewitter (nicht verbunden)"); return; }
  if (jetzt > 1.5f) snprintf(t, n, "Gewitter: Vorführung läuft");
  else if (jetzt > 0.5f) snprintf(t, n, "Gewitter: jetzt am Wetterort");
  else if (!std::isnan(code) && code >= 95.0f) snprintf(t, n, "Gewitter am Wetterort (aus)");
  else snprintf(t, n, "Gewitter: keines am Wetterort");
}
inline void gewitter_zeichnen(Display &it, BaseFont *schrift, const char *kopf) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, kopf);
  char t[16];
  plusminus_bei(it, schrift, GW_Y0, GW_H, "Simulation", gw_an_w ? "an" : "aus");
  snprintf(t, sizeof(t), "%d %%", gw_dunkel_5 * 5);
  plusminus_bei(it, schrift, GW_Y0 + GW_H, GW_H, "Dunkler", t, !gw_an_w);
  snprintf(t, sizeof(t), "%d %%", gw_staerke_10 * 10);
  plusminus_bei(it, schrift, GW_Y0 + 2 * GW_H, GW_H, "Blitzstärke", t);
  snprintf(t, sizeof(t), "%d", gw_pro_h_w);
  plusminus_bei(it, schrift, GW_Y0 + 3 * GW_H, GW_H, "Blitze/Std. max", t, !gw_an_w);
  for (int k = 0; k < 11; k++) {
    const int x = RAND + k * (GW_KANAL_B + 4);
    const bool an = gw_kanaele_w & (1 << k);
    if (an) it.filled_rectangle(x, GW_KANAL_Y, GW_KANAL_B, GW_KANAL_H, FARBE_TASTE_OK);
    else it.rectangle(x, GW_KANAL_Y, GW_KANAL_B, GW_KANAL_H, FARBE_GRAU);
    snprintf(t, sizeof(t), "%d", k + 1);
    it.print(x + GW_KANAL_B / 2, GW_KANAL_Y + GW_KANAL_H / 2, schrift, an ? Color::WHITE : FARBE_GRAU, TextAlign::CENTER, t);
  }
  static const char *const UNTEN[3] = {"Abbrechen", "Vorführen", "Übernehmen"};
  static const Color FARBEN[3] = {FARBE_TASTE, FARBE_TASTE, FARBE_TASTE_OK};
  for (int i = 0; i < 3; i++) {
    const int bx = 8 + i * (EU_B + 8);
    it.filled_rectangle(bx, EU_Y, EU_B, EU_H, FARBEN[i]);
    it.print(bx + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, UNTEN[i]);
  }
}

// LED-Störungen aus der Strommessung, wie bedienung::led_fehler_text.
inline void led_fehler_text(char *t, size_t n, float maske) {
  t[0] = 0;
  if (std::isnan(maske) || maske < 1.0f) return;
  const int m = (int) maske;
  std::string d, a;
  for (int k = 0; k < 11; k++) {
    if (m & (1 << k)) d += (d.empty() ? "" : ", ") + std::to_string(k + 1);
    if (m & (1 << (11 + k))) a += (a.empty() ? "" : ", ") + std::to_string(k + 1);
  }
  snprintf(t, n, "%s%s%s%s%s", d.empty() ? "" : "LED-Kanal ", d.c_str(), d.empty() ? "" : " defekt",
           (!d.empty() && !a.empty()) ? ", " : "", a.empty() ? "" : ("Kanal " + a + " geht nicht aus").c_str());
}

// Hinweis zur heute wirksamen Tagesmenge (Einschleich-Rampe, Urlaub), wie bei
// bedienung::dosier_hinweis. Leer, wenn nichts davon läuft.
inline void dosier_hinweis(char *t, size_t n, float rampe_tag, float rampe_tage, bool urlaub, float urlaub_pct) {
  t[0] = 0;
  if (!std::isnan(rampe_tag) && rampe_tag >= 1.0f && !std::isnan(rampe_tage))
    snprintf(t, n, "Einschl. %d/%d", (int) rampe_tag, (int) rampe_tage);
  else if (urlaub && !std::isnan(urlaub_pct))
    snprintf(t, n, "Urlaub %.0f %%", urlaub_pct);
}

// ------------------------------------------------------------ Eingewöhnung
//
// Licht startet schwächer (optional kürzer) und wird jeden Tag heller. Drei
// Zeilen mit Plus/Minus, darunter eine Erklärung, unten [Abbrechen]
// [Beenden] (nur wenn es läuft) [Starten] bzw. [Übernehmen].
inline int ew_start_5 = 10;       // Starthelligkeit in 5 % (2..18)
inline int ew_tage_w = 28;        // Dauer in Tagen (7..90)
inline int ew_dauer_halb = 0;     // Beleuchtung anfangs in halben Stunden (0 = normal, ..24)

static const int EW_Y0 = 44;
static const int EW_H = 38;
static const int EW_ZEILEN = 3;

inline void eingewoehnung_start(float start, float tage, float dauer) {
  ew_start_5 = std::isnan(start) ? 10 : std::max(2, std::min(18, (int) lroundf(start / 5.0f)));
  ew_tage_w = std::isnan(tage) ? 28 : std::max(7, std::min(90, (int) lroundf(tage)));
  ew_dauer_halb = std::isnan(dauer) ? 0 : std::max(0, std::min(24, (int) lroundf(dauer * 2.0f)));
}
inline int ew_zeile(int y) {
  if (y < EW_Y0 || y >= EW_Y0 + EW_ZEILEN * EW_H) return -1;
  return (y - EW_Y0) / EW_H;
}
inline void eingewoehnung_schritt(int zeile, int r) {
  if (zeile == 0) ew_start_5 = std::max(2, std::min(18, ew_start_5 + r));
  else if (zeile == 1) ew_tage_w = std::max(7, std::min(90, ew_tage_w + r));
  else if (zeile == 2) ew_dauer_halb = std::max(0, std::min(24, ew_dauer_halb + r));
}
// Kopfzeile. Liefert true, wenn das Programm läuft.
inline bool eingewoehnung_kopf(char *t, size_t n, bool verbunden, float tag, float tage, float prozent) {
  if (!verbunden) { snprintf(t, n, "Eingewöhnung (nicht verbunden)"); return false; }
  if (std::isnan(tag) || tag < 0.0f) { snprintf(t, n, "Eingewöhnung: nicht aktiv"); return false; }
  snprintf(t, n, "Eingewöhnung: Tag %d/%d, %.0f %%", (int) tag + 1, std::isnan(tage) ? 0 : (int) tage,
           std::isnan(prozent) ? 100.0f : prozent);
  return true;
}
inline void eingewoehnung_zeichnen(Display &it, BaseFont *schrift, const char *kopf, bool laeuft) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, kopf);
  char t[16];
  snprintf(t, sizeof(t), "%d %%", ew_start_5 * 5);
  plusminus_bei(it, schrift, EW_Y0, EW_H, "Starthelligkeit", t);
  snprintf(t, sizeof(t), "%d Tage", ew_tage_w);
  plusminus_bei(it, schrift, EW_Y0 + EW_H, EW_H, "Dauer", t);
  if (ew_dauer_halb == 0) snprintf(t, sizeof(t), "normal");
  else snprintf(t, sizeof(t), "%d,%d h", ew_dauer_halb / 2, (ew_dauer_halb % 2) * 5);
  plusminus_bei(it, schrift, EW_Y0 + 2 * EW_H, EW_H, "Licht anfangs", t);
  it.print(RAND, 168, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Wird jeden Tag heller, nach der Dauer");
  it.print(RAND, 190, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "100 %, dann endet es von selbst.");
  it.print(RAND, 212, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Anfangs kürzer: wird täglich länger.");
  const int b1 = 8, b2 = 8 + EU_B + 8, b3 = 8 + 2 * (EU_B + 8);
  it.filled_rectangle(b1, EU_Y, EU_B, EU_H, FARBE_TASTE);
  it.print(b1 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Abbrechen");
  if (laeuft) {
    it.filled_rectangle(b2, EU_Y, EU_B, EU_H, FARBE_TASTE);
    it.print(b2 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Beenden");
  }
  it.filled_rectangle(b3, EU_Y, EU_B, EU_H, FARBE_TASTE_OK);
  it.print(b3 + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, laeuft ? "Übernehmen" : "Starten");
}

// ------------------------------------------------------------ Hilfe
// QR-Code zur Anleitung (wird in der YAML gezeichnet) und Kurzanleitung.
static const int HILFE_ZURUECK_Y = 268;
inline void hilfe_text(Display &it, BaseFont *schrift) {
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, "Hilfe");
  static const char *const ZEILEN[] = {
      "Anleitung: QR-Code mit", "dem Handy scannen.", "",
      "Not-Aus: antippen = Stopp.", "Gelb antippen = Freigabe.", "",
      "Dosierung/Licht: Zeile", "antippen zum Einstellen.", "",
      "Erste Berührung weckt nur,", "außer auf dem Not-Aus."};
  int y = 50;
  for (const char *z : ZEILEN) {
    it.print(200, y, schrift, z[0] ? Color::WHITE : FARBE_GRAU, TextAlign::TOP_LEFT, z);
    y += z[0] ? 20 : 8;
  }
  // Zurück unten links, wie auf allen Unterseiten (Treffer weiter über die ganze Breite)
  const int zb = (BREITE - 3 * RAND) / 2;
  it.filled_rectangle(RAND, HILFE_ZURUECK_Y, zb, 44, FARBE_TASTE);
  it.print(RAND + zb / 2, HILFE_ZURUECK_Y + 22, schrift, Color::WHITE, TextAlign::CENTER, "Zurück");
  it.filled_rectangle(2 * RAND + zb, HILFE_ZURUECK_Y, zb, 44, FARBE_TASTE);
  it.print(2 * RAND + zb + zb / 2, HILFE_ZURUECK_Y + 22, schrift, Color::WHITE, TextAlign::CENTER, "Ersteinrichtung");
}
// 0 = daneben, 1 = Zurück, 2 = Ersteinrichtung
inline int hilfe_unten(int x, int y) {
  if (y < HILFE_ZURUECK_Y - 4) return 0;
  return x < BREITE / 2 ? 1 : 2;
}

// ------------------------------------------------------------ Ersteinrichtung
// Inhalt aus include/ersteinrichtung.h. Tasten in 1 bis 3 Spalten, höchstens
// 4 Zeilen, unten [Später] [Schritt zurück] [Weiter].
static const int ERST_Y0 = 120;
static const int ERST_H = 32;

// Text an Wortgrenzen umbrechen ("\n" = neue Zeile). Liefert die nächste y-Position.
inline int text_umbruch(Display &it, BaseFont *schrift, int x, int y, int breite, Color farbe, const std::string &text,
                         int y_max = HOEHE) {
  std::string zeile;
  auto passt = [&](const std::string &s) {
    int x1, y1, w, h;
    it.get_text_bounds(0, 0, s.c_str(), schrift, TextAlign::TOP_LEFT, &x1, &y1, &w, &h);
    return w <= breite;
  };
  auto ausgeben = [&]() {
    if (!zeile.empty() && y + 24 <= y_max) it.print(x, y, schrift, farbe, TextAlign::TOP_LEFT, zeile.c_str());
    y += zeile.empty() ? 12 : 24;
    zeile.clear();
  };
  size_t i = 0;
  while (i <= text.size()) {
    size_t e = text.find_first_of(" \n", i);
    if (e == std::string::npos) e = text.size();
    const std::string wort = text.substr(i, e - i);
    if (!wort.empty()) {
      const std::string neu = zeile.empty() ? wort : zeile + " " + wort;
      if (!zeile.empty() && !passt(neu)) {
        ausgeben();
        zeile = wort;
      } else {
        zeile = neu;
      }
    }
    if (e >= text.size()) break;
    if (text[e] == '\n') ausgeben();
    i = e + 1;
  }
  if (!zeile.empty()) ausgeben();
  return y;
}

// Text kürzen, bis er in die Breite passt.
inline std::string text_kuerzen(Display &it, BaseFont *schrift, const std::string &text, int breite) {
  std::string s = text;
  int x1, y1, w, h;
  it.get_text_bounds(0, 0, s.c_str(), schrift, TextAlign::TOP_LEFT, &x1, &y1, &w, &h);
  while (w > breite && !s.empty()) {
    utf8_loeschen(s);
    it.get_text_bounds(0, 0, (s + "..").c_str(), schrift, TextAlign::TOP_LEFT, &x1, &y1, &w, &h);
  }
  return s.size() == text.size() ? s : s + "..";
}

inline void erst_taste_lage(int i, int n, int &x, int &y, int &b) {
  const int sp = erst::spalten(n);
  b = (BREITE - 2 * 8 - (sp - 1) * 6) / sp;
  x = 8 + (i % sp) * (b + 6);
  y = ERST_Y0 + (i / sp) * ERST_H;
}

inline void erst_zeichnen(Display &it, BaseFont *schrift) {
  const auto &bl = erst::blatt;
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, bl.titel.c_str());
  text_umbruch(it, schrift, RAND, 46, BREITE - 2 * RAND, Color::WHITE, bl.text,
               bl.tasten.empty() ? EU_Y : ERST_Y0);
  const int n = std::min((int) bl.tasten.size(), erst::TASTEN_MAX);
  for (int i = 0; i < n; i++) {
    int x, y, b;
    erst_taste_lage(i, n, x, y, b);
    it.filled_rectangle(x, y, b, ERST_H - 4, FARBE_TASTE);
    const auto a = bl.tasten[i].art;
    if (a != erst::NORMAL)
      it.filled_rectangle(x, y, 5, ERST_H - 4, a == erst::WARNUNG ? FARBE_WARNUNG : (a == erst::GUT ? FARBE_OK : FARBE_AKTIV));
    it.print(x + 11, y + (ERST_H - 4) / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT,
             text_kuerzen(it, schrift, bl.tasten[i].text, b - 16).c_str());
  }
  const char *const unten[3] = {"Später", "Schritt zurück", bl.weiter.c_str()};
  for (int i = 0; i < 3; i++) {
    if (i == 1 && bl.schritt <= erst::START) continue;
    const int x = 8 + i * (EU_B + 8);
    it.filled_rectangle(x, EU_Y, EU_B, EU_H, i == 2 ? FARBE_TASTE_OK : FARBE_TASTE);
    it.print(x + EU_B / 2, EU_Y + EU_H / 2, schrift, Color::WHITE, TextAlign::CENTER, unten[i]);
  }
}
// -1 = keine Taste
inline int erst_treffer(int px, int py) {
  const int n = std::min((int) erst::blatt.tasten.size(), erst::TASTEN_MAX);
  for (int i = 0; i < n; i++) {
    int x, y, b;
    erst_taste_lage(i, n, x, y, b);
    if (px >= x && px < x + b && py >= y - 2 && py < y + ERST_H - 2) return i;
  }
  return -1;
}

// ------------------------------------------------------------ Tastatur

// Ziel der Eingabe: 0 = Wetterort, 1 bis 4 = Lösung von Kanal 1 bis 4,
// 11 bis 21 = Name von Lichtkanal 1 bis 11.
static const int ZIEL_ORT = 0;
static const int ZIEL_LICHT = 10;
static const int ZIEL_GRUPPE = 40; // 41 bis 44 = Name der Lichtgruppe 1 bis 4
static const int ZIEL_WLAN = 30;   // WLAN-Passwort: alle Sonderzeichen, nichts wird gekürzt

enum TastenArt : uint8_t { T_ZEICHEN, T_UMSCHALT, T_LOESCHEN, T_LEER, T_OK, T_ABBRUCH, T_SONDER };
enum TastaturErgebnis : uint8_t { E_NICHTS, E_GEAENDERT, E_OK, E_ABBRUCH };

struct Taste {
  int x, y, b, h;
  const char *klein;
  const char *gross;
  TastenArt art;
  const char *sonder;   // Zeichen auf der Ebene "#+=" (nur WLAN-Passwort)
};

static const int TAST_Y = 92;   // Oberkante der ersten Tastenreihe
static const int TAST_H = 45;   // Höhe einer Reihe, 5 Reihen bis y = 317
static const int TAST_B = 43;   // Breite einer Zeichentaste
static const int TAST_X0 = 3;   // linker Rand

// Aktueller Zustand der Tastatur.
inline std::string t_puffer;
inline int t_ziel = ZIEL_ORT;
inline size_t t_max = 28;
inline bool t_gross = false;
inline bool t_sonder = false;
inline bool t_passwort() { return t_ziel == ZIEL_WLAN; }

// Tastenbelegung (QWERTZ mit Umlauten). Wird beim ersten Aufruf aufgebaut.
inline const std::vector<Taste> &tasten() {
  static std::vector<Taste> listen[2];
  std::vector<Taste> &liste = listen[t_passwort() ? 1 : 0];
  if (!liste.empty()) return liste;

  static const char *const R0[11] = {"1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "ß"};
  static const char *const R0S[11] = {"1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "`"};
  static const char *const R1S[11] = {"!", "\"", "#", "$", "%", "&", "/", "(", ")", "=", "?"};
  static const char *const R2S[11] = {"+", "*", "-", "_", ".", ",", ":", ";", "'", "~", "^"};
  static const char *const R3S[8] = {"<", ">", "|", "[", "]", "{", "}", "\\"};
  static const char *const R1K[11] = {"q", "w", "e", "r", "t", "z", "u", "i", "o", "p", "ü"};
  static const char *const R1G[11] = {"Q", "W", "E", "R", "T", "Z", "U", "I", "O", "P", "Ü"};
  static const char *const R2K[11] = {"a", "s", "d", "f", "g", "h", "j", "k", "l", "ö", "ä"};
  static const char *const R2G[11] = {"A", "S", "D", "F", "G", "H", "J", "K", "L", "Ö", "Ä"};
  static const char *const R3K[8] = {"y", "x", "c", "v", "b", "n", "m", "-"};
  static const char *const R3G[8] = {"Y", "X", "C", "V", "B", "N", "M", "-"};

  auto reihe = [&liste](int r, const char *const *klein, const char *const *gross, const char *const *sonder, int n, int x0) {
    for (int i = 0; i < n; i++)
      liste.push_back({x0 + i * TAST_B, TAST_Y + r * TAST_H, TAST_B, TAST_H, klein[i], gross[i], T_ZEICHEN, sonder[i]});
  };

  reihe(0, R0, R0, R0S, 11, TAST_X0);
  reihe(1, R1K, R1G, R1S, 11, TAST_X0);
  reihe(2, R2K, R2G, R2S, 11, TAST_X0);

  const int y3 = TAST_Y + 3 * TAST_H;
  liste.push_back({TAST_X0, y3, 65, TAST_H, "", "", T_UMSCHALT, ""});
  reihe(3, R3K, R3G, R3S, 8, TAST_X0 + 65);
  liste.push_back({TAST_X0 + 65 + 8 * TAST_B, y3, 65, TAST_H, "", "", T_LOESCHEN, ""});

  const int y4 = TAST_Y + 4 * TAST_H;
  int x = TAST_X0;
  liste.push_back({x, y4, 100, TAST_H, "Abbr.", "Abbr.", T_ABBRUCH, "Abbr."});
  x += 100;
  liste.push_back({x, y4, TAST_B, TAST_H, ",", ",", T_ZEICHEN, "@"});
  x += TAST_B;
  liste.push_back({x, y4, TAST_B, TAST_H, ".", ".", T_ZEICHEN, "."});
  x += TAST_B;
  if (t_passwort()) {
    liste.push_back({x, y4, 68, TAST_H, "#+=", "#+=", T_SONDER, "abc"});
    liste.push_back({x + 68, y4, 120, TAST_H, "Leerz.", "Leerz.", T_LEER, "Leerz."});
  } else {
    liste.push_back({x, y4, 188, TAST_H, "Leerzeichen", "Leerzeichen", T_LEER, "Leerzeichen"});
  }
  x += 188;
  liste.push_back({x, y4, 100, TAST_H, "OK", "OK", T_OK, "OK"});
  return liste;
}

// Tastatur mit vorhandenem Text öffnen. max = höchstens so viele Zeichen.
inline void tastatur_oeffnen(int ziel, const std::string &text, size_t max) {
  t_ziel = ziel;
  t_puffer = text;
  t_max = max;
  while (utf8_laenge(t_puffer) > t_max) utf8_loeschen(t_puffer);
  t_gross = t_puffer.empty() && !t_passwort();  // erster Buchstabe groß
  t_sonder = false;
}

// Ergebnis ohne Leerzeichen am Anfang und Ende.
inline std::string tastatur_ergebnis() {
  if (t_passwort()) return t_puffer;   // Leerzeichen gehören zum Passwort
  const size_t a = t_puffer.find_first_not_of(' ');
  if (a == std::string::npos) return "";
  const size_t e = t_puffer.find_last_not_of(' ');
  return t_puffer.substr(a, e - a + 1);
}

// Berührung auf der Tastatur auswerten.
inline TastaturErgebnis tastatur_taste(int x, int y) {
  for (const auto &t : tasten()) {
    if (x < t.x || x >= t.x + t.b || y < t.y || y >= t.y + t.h) continue;
    switch (t.art) {
      case T_ZEICHEN:
        if (utf8_laenge(t_puffer) >= t_max) return E_NICHTS;
        t_puffer += t_sonder ? t.sonder : (t_gross ? t.gross : t.klein);
        t_gross = false;
        return E_GEAENDERT;
      case T_LEER:
        if (utf8_laenge(t_puffer) >= t_max) return E_NICHTS;
        if (!t_passwort() && (t_puffer.empty() || t_puffer.back() == ' ')) return E_NICHTS;
        t_puffer += ' ';
        return E_GEAENDERT;
      case T_SONDER:
        t_sonder = !t_sonder;
        return E_GEAENDERT;
      case T_UMSCHALT:
        t_sonder = false;
        t_gross = !t_gross;
        return E_GEAENDERT;
      case T_LOESCHEN:
        utf8_loeschen(t_puffer);
        if (t_puffer.empty() && !t_passwort()) t_gross = true;
        return E_GEAENDERT;
      case T_OK:
        return E_OK;
      case T_ABBRUCH:
        return E_ABBRUCH;
    }
  }
  return E_NICHTS;
}

// Tastaturseite zeichnen.
inline void tastatur_zeichnen(Display &it, BaseFont *schrift) {
  it.fill(Color::BLACK);

  char titel[64];
  if (t_passwort()) {
    snprintf(titel, sizeof(titel), "Passwort: %.32s", wlan_wahl::gewaehlt.c_str());
  } else if (t_ziel == ZIEL_ORT) {
    snprintf(titel, sizeof(titel), "Wetterort eingeben");
  } else if (t_ziel > ZIEL_LICHT) {
    snprintf(titel, sizeof(titel), "Licht Kanal %d: Name eingeben", t_ziel - ZIEL_LICHT);
  } else {
    snprintf(titel, sizeof(titel), "Kanal %d: Lösung eingeben", t_ziel);
  }
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, titel);
  char zaehler[16];
  snprintf(zaehler, sizeof(zaehler), "%u/%u", (unsigned) utf8_laenge(t_puffer), (unsigned) t_max);
  it.print(BREITE - RAND, KOPF_H / 2, schrift, FARBE_GRAU, TextAlign::CENTER_RIGHT, zaehler);

  // Eingabezeile mit Schreibmarke. Zu lange Texte (Passwort): nur das Ende zeigen.
  std::string sicht = t_puffer;
  {
    int x1, y1, w = 0, h;
    if (!sicht.empty()) it.get_text_bounds(0, 0, sicht.c_str(), schrift, TextAlign::TOP_LEFT, &x1, &y1, &w, &h);
    while (w > BREITE - 36 && !sicht.empty()) {
      size_t n = 1;
      while (n < sicht.size() && (static_cast<unsigned char>(sicht[n]) & 0xC0) == 0x80) n++;
      sicht.erase(0, n);
      it.get_text_bounds(0, 0, sicht.c_str(), schrift, TextAlign::TOP_LEFT, &x1, &y1, &w, &h);
    }
  }
  it.rectangle(6, 46, BREITE - 12, 40, FARBE_RAHMEN);
  int marke_x = 14;
  if (!t_puffer.empty()) {
    int x1, y1, w, h;
    it.get_text_bounds(14, 66, sicht.c_str(), schrift, TextAlign::CENTER_LEFT, &x1, &y1, &w, &h);
    it.print(14, 66, schrift, Color::WHITE, TextAlign::CENTER_LEFT, sicht.c_str());
    marke_x = x1 + w + 2;
  }
  it.filled_rectangle(marke_x, 54, 2, 24, FARBE_AKTIV);

  // Tasten
  for (const auto &t : tasten()) {
    Color hg = FARBE_TASTE;
    if (t.art == T_OK) hg = FARBE_TASTE_OK;
    else if ((t.art == T_UMSCHALT && t_gross) || (t.art == T_SONDER && t_sonder)) hg = FARBE_AKTIV;
    it.filled_rectangle(t.x + 2, t.y + 2, t.b - 4, t.h - 4, hg);

    const int mx = t.x + t.b / 2;
    const int my = t.y + t.h / 2;
    if (t.art == T_UMSCHALT) {
      // Pfeil nach oben
      it.filled_triangle(mx, my - 11, mx - 11, my + 1, mx + 11, my + 1, Color::WHITE);
      it.filled_rectangle(mx - 5, my + 1, 10, 9, Color::WHITE);
    } else if (t.art == T_LOESCHEN) {
      // Pfeil nach links
      it.filled_triangle(mx - 15, my, mx - 4, my - 10, mx - 4, my + 10, Color::WHITE);
      it.filled_rectangle(mx - 4, my - 5, 17, 10, Color::WHITE);
    } else {
      it.print(mx, my, schrift, Color::WHITE, TextAlign::CENTER, t_sonder ? t.sonder : (t_gross ? t.gross : t.klein));
    }
  }
}

// Drei Tasten unten, leerer Text = keine Taste.
inline void tasten_unten(Display &it, BaseFont *schrift, const char *a, const char *b, const char *c, bool ok = true) {
  const char *const T[3] = {a, b, c};
  for (int i = 0; i < 3; i++) {
    if (T[i][0] == 0) continue;
    const int bx = 8 + i * (EU_B + 8);
    it.filled_rectangle(bx, EU_Y, EU_B, EU_H, i == 2 && ok ? FARBE_TASTE_OK : FARBE_TASTE);
    it.print(bx + EU_B / 2, EU_Y + EU_H / 2, schrift, i == 2 && !ok ? FARBE_GRAU : Color::WHITE, TextAlign::CENTER, T[i]);
  }
}

// ------------------------------------------------------------ Kanäle kopieren, Gruppen
// 4 × 3 Kacheln: 11 Kanäle mit "alt > neu", die zwölfte schaltet auf der
// Seite Gruppen zur nächsten Gruppe. Gewählt = gefüllt mit weißem Rahmen.
// Zustand in include/lichtgruppen.h.
static const int LG_Y0 = 44, LG_H = 46, LG_B = (BREITE - 5 * 8) / 4;
static const int LG_PM_Y = 188, LG_PM_H = 36;

inline void lichtgruppe_zeichnen(Display &it, BaseFont *schrift) {
  namespace lg = lichtgruppe;
  it.fill(Color::BLACK);
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT,
           text_kuerzen(it, schrift, lg::titel(), BREITE - 2 * RAND).c_str());
  for (int i = 0; i < 12; i++) {
    const int x = 8 + (i % 4) * (LG_B + 8), y = LG_Y0 + (i / 4) * (LG_H + 2);
    if (i == 11) {
      if (lg::kopieren) break;
      it.filled_rectangle(x, y, LG_B, LG_H, FARBE_AKTIV);
      char t[16];
      snprintf(t, sizeof(t), "Gruppe %d/%d", lg::gruppe + 1, lg::GRUPPEN);
      it.print(x + 4, y + 12, schrift, Color::WHITE, TextAlign::CENTER_LEFT, t);
      it.print(x + 4, y + 33, schrift, Color::WHITE, TextAlign::CENTER_LEFT, "nächste >");
      break;
    }
    const bool an = lg::maske & (1 << i);
    const bool frei = an || lg::gesperrt(i).empty();
    const int f = lg::farbe[i];
    if (an) it.filled_rectangle(x, y, LG_B, LG_H, FARBE_TASTE_OK);
    it.rectangle(x, y, LG_B, LG_H, an ? Color::WHITE : FARBE_RAHMEN);
    it.print(x + 4, y + 12, schrift, an ? Color::WHITE : (!frei ? FARBE_GRAU : (f > 0 ? LICHT_FARBE_RGB[f] : Color::WHITE)),
             TextAlign::CENTER_LEFT, text_kuerzen(it, schrift, lg::name[i], LG_B - 8).c_str());
    it.print(x + 4, y + 33, schrift, an ? Color::WHITE : FARBE_GRAU, TextAlign::CENTER_LEFT, lg::kachel_text(i).c_str());
  }
  char t[16];
  snprintf(t, sizeof(t), "%d %%", lg::kopieren ? lg::faktor : lg::hell);
  plusminus_bei(it, schrift, LG_PM_Y, LG_PM_H, lg::kopieren ? "Faktor" : "Helligkeit", t);
  bool warn;
  const std::string h = lg::hinweis(warn);
  it.print(RAND, 226, schrift, warn ? FARBE_WARNUNG : FARBE_GRAU, TextAlign::TOP_LEFT, h.c_str());
  tasten_unten(it, schrift, "Abbrechen", lg::kopieren ? "" : "Umbenennen", "Übernehmen", lg::bereit());
}
// 0..10 = Kanal, 11 = nächste Gruppe, -1 = nichts
inline int lichtgruppe_treffer(int x, int y) {
  if (x < 8 || y < LG_Y0 || y >= LG_Y0 + 3 * (LG_H + 2)) return -1;
  return std::min(3, (x - 8) / (LG_B + 8)) + 4 * ((y - LG_Y0) / (LG_H + 2));
}
inline bool lichtgruppe_pm_treffer(int y) { return y >= LG_PM_Y && y < LG_PM_Y + LG_PM_H; }

// ------------------------------------------------------------ Standschutz
static const int SS_PM_Y = 100, SS_PM_H = 44;
inline void standschutz_zeichnen(Display &it, BaseFont *schrift, const std::string &loesung, bool verbunden) {
  namespace ss = standschutz;
  it.fill(Color::BLACK);
  kanal_kopf(it, schrift, ss::kanal, loesung, ", Standschutz");
  char t[80];
  ss::zustand_text(t, sizeof(t), verbunden, ss::zustand);
  it.print(RAND, 48, schrift, verbunden ? Color::WHITE : FARBE_WARNUNG, TextAlign::TOP_LEFT, t);
  ss::bewegt_text(t, sizeof(t), ss::bewegt_tag);
  it.print(RAND, 72, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, t);
  snprintf(t, sizeof(t), "%d %s", ss::tage_w, ss::tage_w == 1 ? "Tag" : "Tage");
  plusminus_bei(it, schrift, SS_PM_Y, SS_PM_H, "Standzeit", t);
  if (ss::zustand.abbruch)
    text_umbruch(it, schrift, RAND, 152, BREITE - 2 * RAND, FARBE_WARNUNG,
                 "Letzter Lauf unterbrochen. Die nächste Gabe kann etwa 0,3 ml zu klein sein.", EU_Y);
  else
    text_umbruch(it, schrift, RAND, 152, BREITE - 2 * RAND, FARBE_GRAU,
                 "Nach so langem Stillstand drehen die Rollen kurz zurück und wieder vor. Es wird nichts dosiert.", EU_Y);
  tasten_unten(it, schrift, "Zurück", ss::zustand.an ? "Ausschalten" : "", ss::zustand.an ? "Übernehmen" : "Einschalten", verbunden);
}

// ------------------------------------------------------------ Seite Einschleichen
// Je Kanal der Stand und "Neu starten", darunter Dauer und Schwelle.
static const int EIN_H = 45, EIN_TASTE_X = 340, EIN_PM_Y = 182, EIN_PM_H = 34;
inline void einschleichen_zeichnen(Display &it, BaseFont *schrift, const std::string (&namen)[4], bool verbunden,
                                   const float (&menge)[4], const float (&wirk)[4], const float (&tag)[4], float tage, bool neu) {
  namespace ein = einschleichen;
  it.fill(Color::BLACK);
  char t[80];
  for (int k = 0; k < 4; k++) {
    const int y = k * EIN_H, tb = BREITE - RAND - EIN_TASTE_X;
    snprintf(t, sizeof(t), "K%d %s", k + 1, namen[k].c_str());
    it.print(RAND, y, schrift, kanal_farbe(k + 1), TextAlign::TOP_LEFT, t);
    ein::zeile(t, sizeof(t), verbunden, menge[k], wirk[k], tag[k], tage);
    it.print(RAND, y + 21, schrift, Color::WHITE, TextAlign::TOP_LEFT, t);
    if (!ein::neustart_moeglich(verbunden, menge[k], tage)) continue;
    it.filled_rectangle(EIN_TASTE_X, y + 3, tb, EIN_H - 6, FARBE_TASTE);
    it.print(EIN_TASTE_X + tb / 2, y + EIN_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Neu starten");
  }
  ein::tage_text(t, sizeof(t), ein::tage_w);
  plusminus_bei(it, schrift, EIN_PM_Y, EIN_PM_H, neu ? "Dauer (neu)" : "Dauer", t);
  snprintf(t, sizeof(t), "%d %%", ein::schwelle_w);
  plusminus_bei(it, schrift, EIN_PM_Y + EIN_PM_H, EIN_PM_H, "Ab Erhöhung um", t);
  tasten_unten(it, schrift, "Zurück", "", "Übernehmen", verbunden && neu);
}
// Kanal 1..4 der Taste "Neu starten", 0 = daneben
inline int einschleichen_treffer(int x, int y) {
  return x >= EIN_TASTE_X && y >= 0 && y < 4 * EIN_H ? y / EIN_H + 1 : 0;
}

// ------------------------------------------------------------ Seite Schlauchwechsel (aufgebaut wie Einschleichen)
inline void schlauch_zeichnen(Display &it, BaseFont *schrift, const std::string (&namen)[4]) {
  it.fill(Color::BLACK);
  char t[80];
  for (int k = 0; k < 4; k++) {
    const int y = k * EIN_H, tb = BREITE - RAND - EIN_TASTE_X;
    snprintf(t, sizeof(t), "K%d %s", k + 1, namen[k].c_str());
    it.print(RAND, y, schrift, kanal_farbe(k + 1), TextAlign::TOP_LEFT, t);
    schlauch::zeile(t, sizeof(t), k);
    it.print(RAND, y + 21, schrift, schlauch::stand.faellig(k) ? FARBE_WARNUNG : Color::WHITE, TextAlign::TOP_LEFT, t);
    if (!schlauch::stand.bekannt) continue;
    it.filled_rectangle(EIN_TASTE_X, y + 3, tb, EIN_H - 6, FARBE_TASTE);
    it.print(EIN_TASTE_X + tb / 2, y + EIN_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Gewechselt");
  }
  snprintf(t, sizeof(t), "%d", schlauch::tage_w);
  plusminus_bei(it, schrift, EIN_PM_Y, EIN_PM_H, "Wechseln nach (Tage)", t);
  snprintf(t, sizeof(t), "%d", schlauch::vorwarn_w);
  plusminus_bei(it, schrift, EIN_PM_Y + EIN_PM_H, EIN_PM_H, "Vorher hinweisen (Tage)", t);
  tasten_unten(it, schrift, "Zurück", "", "Übernehmen", schlauch::geaendert());
}

// Hinweisfenster auf der Startseite, unter dem Not-Aus-Knopf (der bleibt frei)
static const int SW_Y = NOTAUS_Y + NOTAUS_H + 8, SW_TASTE_Y = SW_Y + 72, SW_TASTE_H = 54;
inline void schlauch_fenster(Display &it, BaseFont *schrift) {
  it.filled_rectangle(0, SW_Y, BREITE, HOEHE - SW_Y, Color::BLACK);
  it.rectangle(2, SW_Y, BREITE - 4, HOEHE - SW_Y - 2, FARBE_WARNUNG);
  it.print(BREITE / 2, SW_Y + 20, schrift, FARBE_WARNUNG, TextAlign::CENTER, "Schlauchwechsel steht an");
  char t[80];
  schlauch::hinweis_kurz(t, sizeof(t));
  it.print(BREITE / 2, SW_Y + 48, schrift, Color::WHITE, TextAlign::CENTER, t);
  it.filled_rectangle(FRAGE_ABBRUCH_X, SW_TASTE_Y, FRAGE_B, SW_TASTE_H, FARBE_TASTE);
  it.print(FRAGE_ABBRUCH_X + FRAGE_B / 2, SW_TASTE_Y + SW_TASTE_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Später");
  it.filled_rectangle(FRAGE_FREIGABE_X, SW_TASTE_Y, FRAGE_B, SW_TASTE_H, FARBE_TASTE_OK);
  it.print(FRAGE_FREIGABE_X + FRAGE_B / 2, SW_TASTE_Y + SW_TASTE_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Anzeigen");
}
// -1 = außerhalb, 0 = im Fenster daneben, 1 = Später, 2 = Anzeigen
inline int schlauch_fenster_treffer(int x, int y) {
  if (y < SW_Y) return -1;
  return y < SW_TASTE_Y ? 0 : (x < BREITE / 2 ? 1 : 2);
}

// ------------------------------------------------------------ Seite Dosierzeiten
// Vier Zeitleisten (0 bis 24 Uhr): voller Punkt = vorbei, leerer = kommt noch.
static const int DZ_H = 51, DZ_PM_Y = 206, DZ_PM_H = 42;
inline void dosierzeiten_zeichnen(Display &it, BaseFont *schrift, const std::string (&namen)[4], const bool (&kal_fehlt)[4],
                                  bool verbunden, int jetzt, bool neu) {
  namespace dz = dosierzeiten;
  const int b = BREITE - 2 * RAND;
  it.fill(Color::BLACK);
  char t[80];
  for (int k = 0; k < dz::KANAELE; k++) {
    const dz::Kanal &p = dz::plan[k];
    const int y = k * DZ_H, ly = y + 27;
    const bool zeigen = verbunden && p.dosiert();
    const Color f = zeigen ? kanal_farbe(k + 1) : kanal_farbe_aus(k + 1);
    snprintf(t, sizeof(t), "K%d %s%s", k + 1, namen[k].c_str(), zeigen && kal_fehlt[k] ? ", unkalibriert" : "");
    it.print(RAND, y, schrift, f, TextAlign::TOP_LEFT, t);
    const bool gleich = verbunden && dz::lage_text(t, sizeof(t), dz::plan, k, true);
    if (!verbunden) snprintf(t, sizeof(t), "nicht verbunden");
    // Lange Namen verschwinden hinter der Lage
    int x1, y1, w, h;
    it.get_text_bounds(BREITE - RAND, y, t, schrift, TextAlign::TOP_RIGHT, &x1, &y1, &w, &h);
    it.filled_rectangle(x1 - 8, y, BREITE - x1 + 8, 23, Color::BLACK);
    it.print(BREITE - RAND, y, schrift, gleich ? FARBE_WARNUNG : FARBE_GRAU, TextAlign::TOP_RIGHT, t);
    it.filled_rectangle(RAND, ly - 1, b, 2, FARBE_RAHMEN);
    if (jetzt >= 0) it.filled_rectangle(RAND + jetzt * b / 1440, ly - 4, 2, 9, Color::WHITE);
    if (!zeigen) continue;
    const bool einzeln = dz::passt(p, b, 54);
    if (!einzeln) {
      dz::eng_text(t, sizeof(t), p);
      it.print(BREITE / 2, ly + 3, schrift, Color::WHITE, TextAlign::TOP_CENTER, t);
    }
    for (int i = 0; i < p.n; i++) {
      const int m = p.minute(i), x = RAND + m * b / 1440;
      it.filled_circle(x, ly, 4, f);
      if (i >= p.erledigt) it.filled_circle(x, ly, 2, Color::BLACK);
      if (einzeln)
        it.print(std::max(28, std::min(x, BREITE - 28)), ly + 3, schrift, Color::WHITE, TextAlign::TOP_CENTER, uhrzeit(m).c_str());
    }
  }
  dz::versatz_text(t, sizeof(t), dz::versatz_w);
  plusminus_bei(it, schrift, DZ_PM_Y, DZ_PM_H, neu ? "Zeitversatz (Vorschau)" : "Zeitversatz", t);
  tasten_unten(it, schrift, "Zurück", "", "Übernehmen", verbunden && neu);
}

}  // namespace aquarium_ui
