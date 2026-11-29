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
static const Color FARBE_TASTE_ABBRUCH(110, 40, 40);

// ------------------------------------------------------------ Allgemein

static const Color FARBE_NOTAUS(200, 0, 0);
static const Color FARBE_NOTAUS_AKTIV(255, 200, 0);
static const Color FARBE_NOTAUS_GESENDET(255, 120, 0);

// Kopfzeile mit Seitentitel und Uhrzeit. Bei aktivem Not-Aus rot.
inline void kopfzeile(Display &it, BaseFont *schrift, const char *titel, ESPTime zeit, bool not_aus = false) {
  it.filled_rectangle(0, 0, BREITE, KOPF_H, not_aus ? FARBE_NOTAUS : FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, titel);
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
                         bool wartet = false) {
  const int mx = NOTAUS_X + NOTAUS_B / 2;
  if (!aktiv && wartet) {
    it.filled_rectangle(NOTAUS_X, NOTAUS_Y, NOTAUS_B, NOTAUS_H, FARBE_NOTAUS_GESENDET);
    it.print(mx, NOTAUS_Y + 32, gross, Color::BLACK, TextAlign::CENTER, "NOT-AUS");
    it.print(mx, NOTAUS_Y + 72, gross, Color::BLACK, TextAlign::CENTER, "GESENDET");
    it.print(mx, NOTAUS_Y + 108, klein, Color::BLACK, TextAlign::CENTER,
             verbunden ? "wartet auf Pumpe" : "Pumpe nicht verbunden");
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

// ------------------------------------------------------------ Optionsseite

static const int OPT_ORT_Y = 46;     // Zeile Wetterort: y 46 – 97
static const int OPT_ORT_H = 52;
static const int OPT_ZEILE_Y0 = 104; // erste Plus/Minus-Zeile
static const int OPT_ZEILE_H = 40;   // 3 Zeilen bis y = 224
static const int OPT_ZEILEN = 3;
static const int PM_MINUS_X = 280;
static const int PM_PLUS_X = 420;
static const int PM_B = 50;

// Zeile mit Beschriftung links und [-] Wert [+] rechts.
inline void plusminus(Display &it, BaseFont *schrift, int zeile, const char *beschriftung, const char *wert) {
  const int y = OPT_ZEILE_Y0 + zeile * OPT_ZEILE_H;
  const int my = y + OPT_ZEILE_H / 2;
  it.print(RAND, my, schrift, Color::WHITE, TextAlign::CENTER_LEFT, beschriftung);
  it.filled_rectangle(PM_MINUS_X, y + 4, PM_B, OPT_ZEILE_H - 8, FARBE_TASTE);
  it.filled_rectangle(PM_PLUS_X, y + 4, PM_B, OPT_ZEILE_H - 8, FARBE_TASTE);
  it.print(PM_MINUS_X + PM_B / 2, my, schrift, Color::WHITE, TextAlign::CENTER, "-");
  it.print(PM_PLUS_X + PM_B / 2, my, schrift, Color::WHITE, TextAlign::CENTER, "+");
  it.print((PM_MINUS_X + PM_B + PM_PLUS_X) / 2, my, schrift, Color::WHITE, TextAlign::CENTER, wert);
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

// Taste "Geräte und Funk" unten auf der Optionsseite.
static const int GERAETE_Y = 230;
static const int GERAETE_H = 36;

inline void geraete_taste(Display &it, BaseFont *schrift) {
  it.filled_rectangle(RAND, GERAETE_Y, BREITE - 2 * RAND, GERAETE_H, FARBE_TASTE);
  it.print(BREITE / 2, GERAETE_Y + GERAETE_H / 2, schrift, Color::WHITE, TextAlign::CENTER, "Geräte und Funk");
}

inline bool geraete_treffer(int y) { return y >= GERAETE_Y - 2 && y < GERAETE_Y + GERAETE_H + 2; }

// Seite "Geräte und Funk": eigene MAC und gekoppelte Partner. Für den Nachbau
// und die Fehlersuche; koppeln geschieht automatisch.
inline void geraete_seite(Display &it, BaseFont *schrift, const std::string &eigene_mac,
                          const std::string &pumpe_mac, bool pumpe_verbunden) {
  int y = 50;
  auto zeile = [&](const char *titel, const char *wert, Color farbe, const char *status, Color status_farbe) {
    it.print(RAND, y, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, titel);
    if (status != nullptr) it.print(BREITE - RAND, y, schrift, status_farbe, TextAlign::TOP_RIGHT, status);
    it.print(RAND + 16, y + 24, schrift, farbe, TextAlign::TOP_LEFT, wert);
    y += 56;
  };
  zeile("Dieses Display", eigene_mac.c_str(), Color::WHITE, nullptr, Color::WHITE);
  if (pumpe_mac.empty()) {
    zeile("Dosierpumpe", "noch nicht gefunden", FARBE_WARNUNG, nullptr, Color::WHITE);
  } else {
    zeile("Dosierpumpe", pumpe_mac.c_str(), Color::WHITE, pumpe_verbunden ? "verbunden" : "getrennt",
          pumpe_verbunden ? FARBE_OK : FARBE_WARNUNG);
  }
  zeile("Lichtsteuerung", "noch nicht vorhanden", FARBE_GRAU, nullptr, Color::WHITE);
  it.print(RAND, y + 2, schrift, FARBE_GRAU, TextAlign::TOP_LEFT, "Geräte koppeln sich automatisch.");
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

// ------------------------------------------------------------ Tastatur

// Ziel der Eingabe: 0 = Wetterort, 1 bis 4 = Lösung von Kanal 1 bis 4.
static const int ZIEL_ORT = 0;

enum TastenArt : uint8_t { T_ZEICHEN, T_UMSCHALT, T_LOESCHEN, T_LEER, T_OK, T_ABBRUCH };
enum TastaturErgebnis : uint8_t { E_NICHTS, E_GEAENDERT, E_OK, E_ABBRUCH };

struct Taste {
  int x, y, b, h;
  const char *klein;
  const char *gross;
  TastenArt art;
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

// Tastenbelegung (QWERTZ mit Umlauten). Wird beim ersten Aufruf aufgebaut.
inline const std::vector<Taste> &tasten() {
  static std::vector<Taste> liste;
  if (!liste.empty()) return liste;

  static const char *const R0[11] = {"1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "ß"};
  static const char *const R1K[11] = {"q", "w", "e", "r", "t", "z", "u", "i", "o", "p", "ü"};
  static const char *const R1G[11] = {"Q", "W", "E", "R", "T", "Z", "U", "I", "O", "P", "Ü"};
  static const char *const R2K[11] = {"a", "s", "d", "f", "g", "h", "j", "k", "l", "ö", "ä"};
  static const char *const R2G[11] = {"A", "S", "D", "F", "G", "H", "J", "K", "L", "Ö", "Ä"};
  static const char *const R3K[8] = {"y", "x", "c", "v", "b", "n", "m", "-"};
  static const char *const R3G[8] = {"Y", "X", "C", "V", "B", "N", "M", "-"};

  auto reihe = [](int r, const char *const *klein, const char *const *gross, int n, int x0) {
    for (int i = 0; i < n; i++)
      liste.push_back({x0 + i * TAST_B, TAST_Y + r * TAST_H, TAST_B, TAST_H, klein[i], gross[i], T_ZEICHEN});
  };

  reihe(0, R0, R0, 11, TAST_X0);
  reihe(1, R1K, R1G, 11, TAST_X0);
  reihe(2, R2K, R2G, 11, TAST_X0);

  const int y3 = TAST_Y + 3 * TAST_H;
  liste.push_back({TAST_X0, y3, 65, TAST_H, "", "", T_UMSCHALT});
  reihe(3, R3K, R3G, 8, TAST_X0 + 65);
  liste.push_back({TAST_X0 + 65 + 8 * TAST_B, y3, 65, TAST_H, "", "", T_LOESCHEN});

  const int y4 = TAST_Y + 4 * TAST_H;
  int x = TAST_X0;
  liste.push_back({x, y4, 100, TAST_H, "Abbr.", "Abbr.", T_ABBRUCH});
  x += 100;
  liste.push_back({x, y4, TAST_B, TAST_H, ",", ",", T_ZEICHEN});
  x += TAST_B;
  liste.push_back({x, y4, TAST_B, TAST_H, ".", ".", T_ZEICHEN});
  x += TAST_B;
  liste.push_back({x, y4, 188, TAST_H, "Leerzeichen", "Leerzeichen", T_LEER});
  x += 188;
  liste.push_back({x, y4, 100, TAST_H, "OK", "OK", T_OK});
  return liste;
}

// Tastatur mit vorhandenem Text öffnen. max = höchstens so viele Zeichen.
inline void tastatur_oeffnen(int ziel, const std::string &text, size_t max) {
  t_ziel = ziel;
  t_puffer = text;
  t_max = max;
  while (utf8_laenge(t_puffer) > t_max) utf8_loeschen(t_puffer);
  t_gross = t_puffer.empty();  // erster Buchstabe groß
}

// Ergebnis ohne Leerzeichen am Anfang und Ende.
inline std::string tastatur_ergebnis() {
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
        t_puffer += t_gross ? t.gross : t.klein;
        t_gross = false;
        return E_GEAENDERT;
      case T_LEER:
        if (utf8_laenge(t_puffer) >= t_max || t_puffer.empty() || t_puffer.back() == ' ') return E_NICHTS;
        t_puffer += ' ';
        return E_GEAENDERT;
      case T_UMSCHALT:
        t_gross = !t_gross;
        return E_GEAENDERT;
      case T_LOESCHEN:
        utf8_loeschen(t_puffer);
        if (t_puffer.empty()) t_gross = true;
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

  char titel[48];
  if (t_ziel == ZIEL_ORT) {
    snprintf(titel, sizeof(titel), "Wetterort eingeben");
  } else {
    snprintf(titel, sizeof(titel), "Kanal %d: Lösung eingeben", t_ziel);
  }
  it.filled_rectangle(0, 0, BREITE, KOPF_H, FARBE_KOPF);
  it.print(RAND, KOPF_H / 2, schrift, Color::WHITE, TextAlign::CENTER_LEFT, titel);
  char zaehler[16];
  snprintf(zaehler, sizeof(zaehler), "%u/%u", (unsigned) utf8_laenge(t_puffer), (unsigned) t_max);
  it.print(BREITE - RAND, KOPF_H / 2, schrift, FARBE_GRAU, TextAlign::CENTER_RIGHT, zaehler);

  // Eingabezeile mit Schreibmarke
  it.rectangle(6, 46, BREITE - 12, 40, FARBE_RAHMEN);
  int marke_x = 14;
  if (!t_puffer.empty()) {
    int x1, y1, w, h;
    it.get_text_bounds(14, 66, t_puffer.c_str(), schrift, TextAlign::CENTER_LEFT, &x1, &y1, &w, &h);
    it.print(14, 66, schrift, Color::WHITE, TextAlign::CENTER_LEFT, t_puffer.c_str());
    marke_x = x1 + w + 2;
  }
  it.filled_rectangle(marke_x, 54, 2, 24, FARBE_AKTIV);

  // Tasten
  for (const auto &t : tasten()) {
    Color hg = FARBE_TASTE;
    if (t.art == T_OK) hg = FARBE_TASTE_OK;
    else if (t.art == T_ABBRUCH) hg = FARBE_TASTE_ABBRUCH;
    else if (t.art == T_UMSCHALT && t_gross) hg = FARBE_AKTIV;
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
      it.print(mx, my, schrift, Color::WHITE, TextAlign::CENTER, t_gross ? t.gross : t.klein);
    }
  }
}

}  // namespace aquarium_ui
