// Bedienlogik und Listenbausteine für das Touch-Display Waveshare 4.3B (LVGL).
//
// Aufteilung:
//   - Farben und Texthilfen
//   - Lichtfarben (Auswahl und Erkennung am Namen)
//   - Einrichtungs-Assistent der Dosierung (nur Logik, ohne Zeichnen)
//   - Dosier-Karten und Licht-Zeilen (werden einmal beim Start erzeugt,
//     danach nur noch mit neuen Werten versorgt)
//
// Das Aussehen der festen Seiten steht in packages/display43b/oberflaeche.yaml.
// Was ein Tipp bewirkt (Seite wechseln, senden), steht ebenfalls dort.

#pragma once

#include "esphome.h"
#include "licht.h"
#include "datum.h"
#include "drehrichtung.h"
#include "schlauchwechsel.h"
#include "ersteinrichtung.h"
#include "dosierzeiten.h"
#include "einschleichen.h"
#include <cmath>
#include <functional>
#include <string>
#include <vector>

namespace bedienung {

// ------------------------------------------------------------ Farben
// Dunkler, ruhiger Stil. Türkis ist die einzige Akzentfarbe, Gelb und Rot
// erscheinen nur bei Warnungen und beim Not-Aus.
static const uint32_t HINTERGRUND = 0x0A141C;
static const uint32_t KARTE = 0x122130;
static const uint32_t KARTE2 = 0x17293A;
static const uint32_t LINIE = 0x223A4F;
static const uint32_t TEXT = 0xE8F0F4;
static const uint32_t GRAU = 0x8BA1B0;
static const uint32_t AKZENT = 0x22C3B0;
static const uint32_t GUT = 0x4CC38A;
static const uint32_t WARNUNG = 0xF2A93B;
static const uint32_t ROT = 0xE5484D;
// Not-Aus-Knopf: etwas dunkler als ROT, damit weiße Schrift 4,75 : 1 erreicht.
static const uint32_t NOTAUS_ROT = 0xD23A40;
// Symbole (Material Design Icons) in der Schrift f18
#define SYMBOL_HAKEN "\U000F012C"
#define SYMBOL_WARNUNG "\U000F0026"

inline lv_color_t farbe(uint32_t hex) { return lv_color_hex(hex); }

// Feste Farbe je Dosierkanal (wie beim bisherigen Display): 1 Hellblau, 2 Violett,
// 3 Türkis, 4 Pink. Deaktivierte Kanäle abgeschwächt.
static const uint32_t KANAL_FARBE[4] = {0x3CA0FF, 0xAA5AFF, 0x00C8AA, 0xFF5A96};
inline uint32_t kanal_farbe(int kanal) { return KANAL_FARBE[(kanal - 1) & 3]; }
// Deaktivierte Kanäle in Grau: deutlich gedämpft, aber lesbar (5,5 : 1).
inline uint32_t kanal_farbe_aus(int kanal) {
  (void) kanal;
  return GRAU;
}

// Kontrast nach WCAG zwischen zwei Farben (1 bis 21).
inline float helligkeit(uint32_t c) {
  float k[3];
  for (int i = 0; i < 3; i++) {
    const float v = ((c >> (16 - 8 * i)) & 0xFF) / 255.0f;
    k[i] = v <= 0.03928f ? v / 12.92f : powf((v + 0.055f) / 1.055f, 2.4f);
  }
  return 0.2126f * k[0] + 0.7152f * k[1] + 0.0722f * k[2];
}
inline float kontrast(uint32_t a, uint32_t b) {
  const float la = helligkeit(a), lb = helligkeit(b);
  return (std::max(la, lb) + 0.05f) / (std::min(la, lb) + 0.05f);
}

// Farbe als Schrift auf hg lesbar machen: so weit mit Weiß mischen, bis
// mindestens 4,5 : 1 erreicht sind. Kräftige Farben bleiben für Ringe und Balken.
inline uint32_t lesbar(uint32_t c, uint32_t hg = KARTE2) {
  uint32_t r = c;
  for (int anteil = 1; anteil <= 10 && kontrast(r, hg) < 4.5f; anteil++) {
    uint32_t neu = 0;
    for (int i = 0; i < 3; i++) {
      const int s = 16 - 8 * i;
      const int v = (c >> s) & 0xFF;
      neu |= (uint32_t) (v + (255 - v) * anteil / 10) << s;
    }
    r = neu;
  }
  return r;
}

// Text nur setzen, wenn er sich ändert (spart Neuzeichnen).
inline void setze_text(lv_obj_t *obj, const char *text) {
  if (obj == nullptr) return;
  const char *alt = lv_label_get_text(obj);
  if (alt != nullptr && strcmp(alt, text) == 0) return;
  lv_label_set_text(obj, text);
}

inline void setze_textfarbe(lv_obj_t *obj, uint32_t hex) {
  if (obj != nullptr) lv_obj_set_style_text_color(obj, farbe(hex), 0);
}

// Alle Seiten (im on_boot gefüllt). seite_jetzt() liefert die Seite, die gerade
// angezeigt wird, auch während des Wechsels (on_load kommt beim START des
// Wechsels, lv_screen_active() ist dann noch die alte Seite).
inline std::vector<esphome::lvgl::LvPageType *> seiten;
inline lv_obj_t *seite_jetzt() {
  for (auto *p : seiten)
    if (p->is_showing()) return p->obj;
  return lv_screen_active();
}

inline void sichtbar(lv_obj_t *obj, bool an) {
  if (obj == nullptr) return;
  if (an) lv_obj_remove_flag(obj, LV_OBJ_FLAG_HIDDEN);
  else lv_obj_add_flag(obj, LV_OBJ_FLAG_HIDDEN);
}

// ------------------------------------------------------------ UTF-8 und Zahlen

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

// Zahl mit deutschem Komma, ohne überflüssige Nullen. 0 und NAN = "".
inline std::string zahl_text(float v, int nachkomma) {
  if (v <= 0.0f || std::isnan(v)) return "";
  char t[16];
  snprintf(t, sizeof(t), "%.*f", nachkomma, v);
  std::string s(t);
  if (s.find('.') != std::string::npos) {
    while (!s.empty() && s.back() == '0') s.pop_back();
    if (!s.empty() && s.back() == '.') s.pop_back();
  }
  for (auto &c : s)
    if (c == '.') c = ',';
  return s;
}

inline float zahl_wert(const std::string &s) {
  if (s.empty()) return NAN;
  std::string t = s;
  for (auto &c : t)
    if (c == ',') c = '.';
  char *ende = nullptr;
  const float v = strtof(t.c_str(), &ende);
  return (ende == t.c_str()) ? NAN : v;
}

// ------------------------------------------------------------ Lichtfarben
//
// Jeder Lichtkanal hat eine Farbe (Auswahl auf dem Display). Name und Balken
// erscheinen in dieser Farbe. "automatisch" erkennt die Farbe am Namen.
// Die Reihenfolge muss zu den Optionen der Auswahl passen (einstellungen.yaml).

static const int LICHT_FARBEN = 11;
static const char *const LICHT_FARBE_NAME[LICHT_FARBEN] = {
    "automatisch", "Weiß", "Warmweiß", "Blau", "Royalblau", "Cyan", "Grün", "Rot", "Amber", "Violett/UV", "Pink"};
static const uint32_t LICHT_FARBE_HEX[LICHT_FARBEN] = {0xE8F0F4, 0xFFFFFF, 0xFFC878, 0x4682FF, 0x5A5AFF, 0x00DCE6,
                                                       0x3CDC50, 0xFF463C, 0xFFB400, 0xB464FF, 0xFF6EBE};

// Kleinbuchstaben, auch für Ä, Ö, Ü (UTF-8).
inline std::string klein(const std::string &s) {
  std::string t;
  for (size_t i = 0; i < s.size(); i++) {
    const unsigned char c = s[i];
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
inline int farbe_aus_name(const std::string &name) {
  const std::string n = klein(name);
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

// Wirksame Farbe: gewählte Farbe, bei "automatisch" die aus dem Namen. 0 = keine.
inline int licht_farbe(int wahl, const std::string &name) {
  if (wahl >= 1 && wahl < LICHT_FARBEN) return wahl;
  return farbe_aus_name(name);
}

// ------------------------------------------------------------ Einrichtungs-Assistent
//
// Gleiche Logik wie beim bisherigen Display (include/aquarium_ui.h), ohne Zeichnen.
// Modus 0 = Süßwasser: 1 Wassermenge, 2 Empfehlung (pro 1 l / eigene Menge / 100 l),
//                      3 Gaben pro Tag, 4 Zeitfenster, 5 Zusammenfassung
// Modus 1 = nur Obergrenze ändern (ein Schritt, danach Rückfrage)
// Modus 2 = Seewasser: 1 Tagesmenge direkt, 2 Gaben, 3 Zeitfenster, 4 Zusammenfassung
//           (Obergrenze zieht automatisch auf die Tagesmenge mit)
// An die Pumpe geht die Bezugsmenge immer in LITERN (1, eigene Menge, 100).

inline int e_modus = 0;
inline float e_menge = 0.0f;         // Tagesmenge direkt (Seewasser)
inline int b_aktion = 1;             // "Ja" auf der Rückfrage: 1 = senden, 2 = Kanal aktivieren, 3 = Standschutz, 4 = Entleeren, 5 = Einschleichen, 6 = Drehrichtung, 7 = Schlauch gewechselt
inline int e_kanal = 1;              // 1..4
inline int e_schritt = 1;
inline float e_max_alt = NAN;        // Obergrenze laut Pumpe (NAN = unbekannt)
inline float e_max_neu = -1.0f;      // neue Obergrenze (-1 = unverändert)
inline float e_wasser = 0.0f;
inline float e_empf = 0.0f;
inline int e_bezug = 2;              // 0 = 1 l, 1 = eigene Menge, 2 = 100 l
inline float e_bezug_eigen = 10.0f;  // eigene Bezugsmenge in Litern
inline bool e_bezug_eingabe = false; // Eingabefeld bearbeitet gerade die eigene Bezugsmenge
inline int e_erste = 480;            // Zeitfenster: erste Gabe (Minute des Tages)
inline int e_letzte = 1200;          // Zeitfenster: letzte Gabe
inline int e_anzahl = 1;
// Einzelgabe relativ zu Licht-an (nur bei 1 Gabe pro Tag).
inline bool e_licht = false;       // true = vor Licht-an, false = feste Uhrzeit
inline int e_vorlauf = 10;         // Minuten vor Licht-an
inline bool e_licht_aktiv() { return e_licht && e_anzahl <= 1; }
inline void vorlauf_aendern(int r) { e_vorlauf = std::max(5, std::min(240, e_vorlauf + r * 5)); }
inline std::string e_fehler;
inline std::string b_titel, b_zeile1, b_zeile2, b_zeile3, b_ja;
// Dünger-Vorschlag aus include/duenger.h (Süßwasser-Assistent, Schritt 1)
inline int e_duenger = -1;         // gewählter Eintrag, -1 = keiner

static const int ZEIT_SCHRITT = 30;  // Minuten

inline float bezug_l() { return e_bezug == 0 ? 1.0f : (e_bezug == 1 ? e_bezug_eigen : 100.0f); }
inline std::string bezug_text(int i) {
  char t[16];
  if (i == 0) return "1 l";
  if (i == 2) return "100 l";
  snprintf(t, sizeof(t), "%.0f l", e_bezug_eigen);
  return t;
}
inline std::string uhrzeit(int minute) {
  char t[8];
  snprintf(t, sizeof(t), "%02d:%02d", (minute / 60) % 24, minute % 60);
  return t;
}
inline float e_tagesmenge() { return e_wasser * e_empf / bezug_l(); }
inline float obergrenze_vorschlag(float menge) { return ceilf(menge - 0.001f); }

inline int schritt_anzahl() { return e_modus == 2 ? 2 : 3; }
inline int schritt_zeit() { return e_modus == 2 ? 3 : 4; }
inline int schritt_letzter() { return e_modus == 2 ? 4 : (e_modus == 1 ? 1 : 5); }
inline bool e_letzter_schritt() { return e_schritt == schritt_letzter(); }

inline void einrichten_start(int kanal, float max_alt) {
  e_modus = 0; e_kanal = kanal; e_schritt = 1; e_max_alt = max_alt; e_max_neu = -1.0f;
  e_bezug_eingabe = false; e_fehler.clear(); e_duenger = -1;
}
inline void obergrenze_start(int kanal, float max_alt) {
  e_modus = 1; e_kanal = kanal; e_schritt = 1; e_max_alt = max_alt; e_max_neu = -1.0f; e_fehler.clear();
}
inline void seewasser_start(int kanal, float menge_alt) {
  e_modus = 2; e_kanal = kanal; e_schritt = 1; e_max_neu = -1.0f; e_fehler.clear();
  e_menge = std::isnan(menge_alt) ? 0.0f : menge_alt;
}
// Rückfrage vor dem Aktivieren eines Kanals (Deaktivieren geht ohne).
// Standschutz einschalten (b_aktion 3)
inline void rueckfrage_standschutz(int kanal) {
  char t[64];
  e_kanal = kanal;
  b_aktion = 3;
  snprintf(t, sizeof(t), "Standschutz für Kanal %d einschalten?", kanal);
  b_titel = t;
  b_zeile1 = "Das Schlauchende muss über dem Wasser hängen. Im Wasser würde";
  b_zeile2 = "beim Zurückdrehen Aquarienwasser angesaugt.";
  b_zeile3 = "Hängt das Schlauchende frei über dem Wasser?";
  b_ja = "Ja, einschalten";
}

// Schlauch entleeren (b_aktion 4)
inline void rueckfrage_entleeren(int kanal) {
  char t[64];
  e_kanal = kanal;
  b_aktion = 4;
  snprintf(t, sizeof(t), "Schlauch von Kanal %d entleeren?", kanal);
  b_titel = t;
  b_zeile1 = "Der Dünger läuft zurück in die Flasche. Der Kanal wird dabei";
  b_zeile2 = "ausgeschaltet: nach dem Ansaugen wieder aktivieren.";
  b_zeile3 = "Hängt das Schlauchende frei über dem Wasser?";
  b_ja = "Ja, entleeren";
}

// Einschleichen neu starten (b_aktion 5)
inline void rueckfrage_einschleichen(int kanal, float menge, float tage) {
  char t[96];
  e_kanal = kanal;
  b_aktion = 5;
  snprintf(t, sizeof(t), "Einschleichen von Kanal %d neu starten?", kanal);
  b_titel = t;
  snprintf(t, sizeof(t), "Heute ist Tag 1 mit höchstens %s ml. Bis Tag %d steigt die", zahl_text(menge / tage, 2).c_str(), (int) tage);
  b_zeile1 = t;
  snprintf(t, sizeof(t), "Menge wieder auf %s ml. Heute schon Gedosiertes zählt mit.", zahl_text(menge, 2).c_str());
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
  b_zeile1 = "Falsch herum saugt die Pumpe Aquarienwasser in die Flasche.";
  b_zeile2 = "Gilt für Gaben, Füllen, Ansaugen, Kalibrieren und Entleeren.";
  b_zeile3 = "Danach kurz ansaugen und die Richtung prüfen.";
  b_ja = neu ? "Ja, umkehren" : "Ja, normal";
}

// Schlauch gewechselt (b_aktion 7)
inline void rueckfrage_schlauch(int kanal) {
  char t[64];
  e_kanal = kanal;
  b_aktion = 7;
  snprintf(t, sizeof(t), "Schlauch von Kanal %d gewechselt?", kanal);
  b_titel = t;
  b_zeile1 = "Die Zeit bis zum nächsten Wechsel beginnt heute neu.";
  b_zeile2 = "Mit neuem Schlauch am besten neu kalibrieren.";
  b_zeile3 = "Ist der neue Schlauch eingebaut?";
  b_ja = "Ja, gewechselt";
}

inline void rueckfrage_aktivieren(int kanal) {
  char t[64];
  e_kanal = kanal;
  b_aktion = 2;
  snprintf(t, sizeof(t), "Kanal %d aktivieren?", kanal);
  b_titel = t;
  b_zeile1 = "Die Pumpe dosiert diesen Kanal dann wieder nach Zeitplan.";
  b_zeile2 = "";
  b_zeile3 = "Sind Tagesmenge und Schlauch in Ordnung?";
  b_ja = "Ja, aktivieren";
}

// Inhalt des Eingabefelds für den aktuellen Schritt.
inline std::string e_vorgabe() {
  if (e_modus == 1) return zahl_text(e_max_alt, 1);
  if (e_modus == 2) return e_schritt == 1 ? zahl_text(e_menge, 2) : "";
  if (e_schritt == 1) return zahl_text(e_wasser, 0);
  if (e_schritt == 2) return e_bezug_eingabe ? zahl_text(e_bezug_eigen, 0) : zahl_text(e_empf, 2);
  return "";
}
inline bool e_mit_zahlenfeld() {
  return e_modus == 1 || (e_modus == 2 && e_schritt == 1) || (e_modus == 0 && e_schritt <= 2);
}
inline bool e_ist_anzahl() { return e_modus != 1 && e_schritt == schritt_anzahl(); }
inline bool e_ist_zeit() { return e_modus != 1 && e_schritt == schritt_zeit(); }
inline bool e_ist_bezug() { return e_modus == 0 && e_schritt == 2; }

inline std::string e_titel(const std::string &loesung) {
  char t[80];
  if (e_modus == 1)
    snprintf(t, sizeof(t), "Kanal %d%s%s: Obergrenze", e_kanal, loesung.empty() ? "" : " · ", loesung.c_str());
  else
    snprintf(t, sizeof(t), "Kanal %d%s%s  ·  Schritt %d von %d%s", e_kanal, loesung.empty() ? "" : " · ",
             loesung.c_str(), e_schritt, schritt_letzter(), e_modus == 2 ? "  (Seewasser)" : "");
  return t;
}
inline std::string e_frage() {
  if (e_modus == 1) return "Höchstens pro Tag";
  if (e_modus == 2 && e_schritt == 1) return "Tagesmenge (Seewasser)";
  if (e_modus == 0 && e_schritt == 1) return "Netto-Wassermenge, gilt für alle Kanäle";
  if (e_ist_bezug()) {
    if (e_bezug_eingabe) return "Bezugsmenge laut Flasche (z. B. 33), dann Weiter";
    return "Empfehlung pro " + bezug_text(e_bezug) + " und Tag (steht auf der Flasche)";
  }
  if (e_ist_anzahl()) return "Wie oft pro Tag dosieren?";
  if (e_ist_zeit()) {
    if (e_licht_aktiv()) return "Minuten vor Licht-an (Beginn Sonnenaufgang)";
    return e_anzahl <= 1 ? "Uhrzeit der Gabe" : "Zeitfenster: erste und letzte Gabe";
  }
  return "Ist die Menge richtig?";
}
inline const char *e_einheit() {
  if (e_modus == 1 || (e_modus == 2 && e_schritt == 1)) return "ml";
  if (e_modus == 0 && e_schritt == 1) return "l";
  if (e_ist_bezug()) return e_bezug_eingabe ? "l" : "ml";
  return "";
}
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
// Hinweis unter der Eingabe bzw. Zusammenfassung.
inline std::string e_info() {
  char t[240];
  if (e_modus == 1) {
    snprintf(t, sizeof(t), "Bisher: %s ml", std::isnan(e_max_alt) ? "unbekannt" : zahl_text(e_max_alt, 1).c_str());
    return t;
  }
  const float x = e_modus == 2 ? e_menge : e_tagesmenge();
  if (e_modus == 0 && e_schritt == 1 && e_duenger >= 0) {
    const auto &d = duenger::LISTE[e_duenger];
    snprintf(t, sizeof(t), "Vorschlag: %s%s%s\n%s (laut Hersteller)", d.name, d.variante[0] ? ", " : "",
             d.variante, duenger::empfehlung_text(d).c_str());
    return t;
  }
  if (e_ist_anzahl()) {
    snprintf(t, sizeof(t), "Je Gabe ca. %s ml", zahl_text(x / e_anzahl, 2).c_str());
    return t;
  }
  if (e_ist_zeit()) return zeitfenster_text();
  if (e_schritt == schritt_letzter()) {
    if (e_modus == 2) {
      snprintf(t, sizeof(t), "Tagesmenge: %s ml\n%d Gaben zu je ca. %s ml\n%s\nObergrenze wird auf %s ml gesetzt.",
               zahl_text(e_menge, 2).c_str(), e_anzahl, zahl_text(e_menge / e_anzahl, 2).c_str(),
               zeitfenster_text().c_str(), zahl_text(e_menge, 2).c_str());
      return t;
    }
    const bool ueber = !std::isnan(e_max_alt) && roundf(x * 100.0f) / 100.0f > e_max_alt;
    snprintf(t, sizeof(t), "%s l, %s ml pro %s\nTagesmenge: %s ml\n%d Gaben zu je ca. %s ml\n%s\n%s %s ml",
             zahl_text(e_wasser, 0).c_str(), zahl_text(e_empf, 2).c_str(), bezug_text(e_bezug).c_str(),
             zahl_text(x, 2).c_str(), e_anzahl, zahl_text(x / e_anzahl, 2).c_str(), zeitfenster_text().c_str(),
             ueber ? "Über der Obergrenze:" : "Obergrenze:",
             std::isnan(e_max_alt) ? "unbekannt" : zahl_text(e_max_alt, 1).c_str());
    return t;
  }
  return "";
}

// Bezugstaste gewählt. "eingabe" = aktueller Inhalt des Eingabefelds.
// Gibt den neuen Inhalt des Eingabefelds zurück.
inline std::string bezug_waehlen(int i, const std::string &eingabe) {
  if (!e_bezug_eingabe) {
    const float e = zahl_wert(eingabe);
    if (!std::isnan(e)) e_empf = roundf(e * 100.0f) / 100.0f;
  }
  e_bezug = i;
  e_bezug_eingabe = (i == 1);
  e_fehler.clear();
  return e_vorgabe();
}

// ------------------------------------------------------------ Dünger aus Liste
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
// Text einer Zeile in der Auswahlliste
inline std::string duenger_zeile(int i) {
  const auto &d = duenger::LISTE[i];
  std::string t = d.name;
  if (d.variante[0]) t += std::string(" · ") + d.variante;
  return t + "\n" + duenger::empfehlung_text(d);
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
  if (bereit) return "Menge im Messbecher ablesen, eingeben, übernehmen";
  if (kal_fehlt) return "Nicht kalibriert: Messbecher drunter, Lauf starten";
  return "Kalibriert. Zum Nachkalibrieren Lauf starten";
}

// ------------------------------------------------------------ Flasche und Ansaugen
// Nach dem Flaschenwechsel: Füllmenge der neuen Flasche einstellen, "Flasche
// gewechselt" tippen (Restmenge = Füllmenge), dann ansaugen, bis der Dünger am
// Auslauf ankommt, und "Stopp" tippen. Die Pumpe hält spätestens nach der
// eingestellten Zeit selbst an. Jede geförderte Menge wird von der Restmenge abgezogen.
inline float f_menge = 1000.0f;    // Füllmenge der neuen Flasche (ml)
inline void flasche_aendern(float d) { f_menge = std::max(10.0f, std::min(5000.0f, f_menge + d)); }
// "Restmenge 640 ml, reicht noch 21 Tage"; warn = weniger als 10 Tage
inline std::string rest_text(float rest, float tagesmenge, bool &warn) {
  warn = false;
  char t[80];
  if (std::isnan(rest) || rest < 0) return "Restmenge unbekannt (noch keine Flasche eingetragen)";
  if (std::isnan(tagesmenge) || tagesmenge <= 0.0f) {
    snprintf(t, sizeof(t), "Restmenge %.0f ml", rest);
    return t;
  }
  const int tage = (int) floorf(rest / tagesmenge);
  warn = tage < 10;
  snprintf(t, sizeof(t), "Restmenge %.0f ml, reicht noch %d %s", rest, tage, tage == 1 ? "Tag" : "Tage");
  return t;
}
inline const char *ansaug_status(bool verbunden, bool laeuft, bool leeren) {
  if (!verbunden) return "Pumpe nicht verbunden";
  if (laeuft && leeren) return "Entleert ... Stopp tippen, sobald der Schlauch leer ist";
  if (laeuft) return "Saugt an ... Stopp tippen, sobald Dünger am Auslauf ist";
  return "Läuft jeweils bis Stopp, höchstens bis zur Zeitgrenze";
}

// Zeitfenster in 30-Minuten-Schritten.
inline void zeit_erste(int r) {
  if (e_licht_aktiv()) {
    vorlauf_aendern(r);
    return;
  }
  e_erste = std::max(0, std::min(1410, e_erste + r * ZEIT_SCHRITT));
  if (e_anzahl <= 1) e_letzte = e_erste;
  else if (e_letzte < e_erste) e_letzte = e_erste;
}
inline void zeit_letzte(int r) {
  if (e_anzahl > 1) e_letzte = std::max(e_erste, std::min(1410, e_letzte + r * ZEIT_SCHRITT));
}

enum WeiterErgebnis : uint8_t { W_FEHLER, W_SCHRITT, W_RUECKFRAGE, W_SENDEN };

static void rueckfrage_obergrenze(float menge) {
  char t[80];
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

// "Weiter" bzw. "Übernehmen": prüft die Eingabe des Schritts.
inline WeiterErgebnis einrichten_weiter(const std::string &eingabe) {
  e_fehler.clear();
  char t[80];
  b_aktion = 1;
  if (e_modus == 2) {
    if (e_schritt == 1) {
      const float m = zahl_wert(eingabe);
      if (std::isnan(m) || m < 0.1f || m > 1000.0f) { e_fehler = "Bitte 0,1 bis 1000 ml eingeben"; return W_FEHLER; }
      e_menge = roundf(m * 100.0f) / 100.0f;
    } else if (e_schritt == schritt_letzter()) {
      e_max_neu = e_menge;   // Obergrenze zieht automatisch mit (Entscheidung des Nutzers)
      return W_SENDEN;
    }
    if (e_schritt == schritt_anzahl() && e_anzahl <= 1) e_letzte = e_erste;
    e_schritt++;
    return W_SCHRITT;
  }
  if (e_modus == 1) {
    const float m = zahl_wert(eingabe);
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
    const float w = zahl_wert(eingabe);
    if (std::isnan(w) || w < 1.0f || w > 5000.0f) { e_fehler = "Bitte 1 bis 5000 l eingeben"; return W_FEHLER; }
    e_wasser = roundf(w);
  } else if (e_schritt == 2 && e_bezug_eingabe) {
    const float b = zahl_wert(eingabe);
    if (std::isnan(b) || b < 1.0f || b > 1000.0f) { e_fehler = "Bitte 1 bis 1000 l eingeben"; return W_FEHLER; }
    e_bezug_eigen = roundf(b);
    e_bezug = 1;
    e_bezug_eingabe = false;
    return W_SCHRITT;   // bleibt in Schritt 2, jetzt die Empfehlung
  } else if (e_schritt == 2) {
    const float e = zahl_wert(eingabe);
    if (std::isnan(e) || e <= 0.0f || e > 100.0f) { e_fehler = "Bitte mehr als 0 bis 100 ml eingeben"; return W_FEHLER; }
    e_empf = roundf(e * 100.0f) / 100.0f;
  } else if (e_schritt == schritt_anzahl()) {
    if (e_anzahl <= 1) e_letzte = e_erste;
  } else if (e_schritt == schritt_letzter()) {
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

// "Zurück" im Assistenten. false = schon am Anfang (zurück ins Kanal-Menü).
inline bool einrichten_zurueck() {
  e_fehler.clear();
  if (e_modus == 1) return false;
  if (e_modus == 0 && e_schritt == 2 && e_bezug_eingabe) { e_bezug_eingabe = false; return true; }
  if (e_schritt <= 1) return false;
  e_schritt--;
  return true;
}

// ------------------------------------------------------------ Gemeinsame Bausteine

// Karte: abgerundete Fläche im Kartenstil.
inline lv_obj_t *karte(lv_obj_t *eltern, uint32_t hex = KARTE) {
  lv_obj_t *k = lv_obj_create(eltern);
  lv_obj_set_style_bg_color(k, farbe(hex), 0);
  lv_obj_set_style_bg_opa(k, LV_OPA_COVER, 0);
  lv_obj_set_style_radius(k, 16, 0);
  lv_obj_set_style_border_width(k, 0, 0);
  lv_obj_set_style_pad_all(k, 12, 0);
  lv_obj_remove_flag(k, LV_OBJ_FLAG_SCROLLABLE);
  return k;
}

inline lv_obj_t *label(lv_obj_t *eltern, const lv_font_t *schrift, uint32_t hex, const char *text = "") {
  lv_obj_t *l = lv_label_create(eltern);
  lv_obj_set_style_text_font(l, schrift, 0);
  lv_obj_set_style_text_color(l, farbe(hex), 0);
  lv_label_set_text(l, text);
  return l;
}

// ------------------------------------------------------------ Dosierzeiten
// Vier Zeitleisten (0 bis 24 Uhr): voller Punkt = vorbei, leerer = kommt noch,
// heller Strich = jetzt.
static const int DZ_X = 12, DZ_B = 744, DZ_H = 72;
struct ZeitZeile { lv_obj_t *name, *lage, *jetzt, *eng, *punkt[dosierzeiten::GABEN_MAX], *zeit[dosierzeiten::GABEN_MAX]; };
inline ZeitZeile zeit_zeilen[dosierzeiten::KANAELE];

inline lv_obj_t *flaeche(lv_obj_t *eltern, int b, int h, uint32_t hex, int radius) {
  lv_obj_t *o = karte(eltern, hex);
  lv_obj_set_size(o, b, h);
  lv_obj_set_style_radius(o, radius, 0);
  lv_obj_set_style_pad_all(o, 0, 0);
  return o;
}

inline void zeit_zeilen_bauen(lv_obj_t *eltern, const lv_font_t *schrift) {
  for (int k = 0; k < dosierzeiten::KANAELE; k++) {
    ZeitZeile &z = zeit_zeilen[k];
    const uint32_t f = kanal_farbe(k + 1);
    lv_obj_t *r = flaeche(eltern, 768, DZ_H, KARTE2, 12);
    lv_obj_set_pos(r, 0, k * (DZ_H + 5));
    z.name = label(r, schrift, lesbar(f));
    lv_obj_set_pos(z.name, DZ_X, 5);
    lv_obj_set_size(z.name, 430, 22);
    lv_label_set_long_mode(z.name, LV_LABEL_LONG_DOT);
    z.lage = label(r, schrift, GRAU);
    lv_obj_align(z.lage, LV_ALIGN_TOP_RIGHT, -DZ_X, 5);
    lv_obj_set_pos(flaeche(r, DZ_B, 3, 0x3A5268, 0), DZ_X, 36);
    z.jetzt = flaeche(r, 2, 19, TEXT, 0);
    z.eng = label(r, schrift, TEXT);
    lv_obj_align(z.eng, LV_ALIGN_TOP_MID, 0, 47);
    for (int i = 0; i < dosierzeiten::GABEN_MAX; i++) {
      z.punkt[i] = flaeche(r, 14, 14, KARTE2, 7);
      lv_obj_set_style_border_width(z.punkt[i], 2, 0);
      lv_obj_set_style_border_color(z.punkt[i], farbe(lesbar(f)), 0);
      z.zeit[i] = label(r, schrift, TEXT);
      lv_obj_set_size(z.zeit[i], 56, 22);
      lv_obj_set_style_text_align(z.zeit[i], LV_TEXT_ALIGN_CENTER, 0);
    }
  }
}

// jetzt = Minute des Tages, -1 = keine Uhrzeit
inline void zeit_zeile_setzen(int k, const std::string &name, bool kal_fehlt, bool verbunden, int jetzt) {
  ZeitZeile &z = zeit_zeilen[k];
  const dosierzeiten::Kanal &p = dosierzeiten::plan[k];
  char t[96];
  snprintf(t, sizeof(t), "Kanal %d%s%s%s", k + 1, name.empty() ? "" : " · ", name.c_str(),
           verbunden && p.an && kal_fehlt ? " (nicht kalibriert)" : "");
  setze_text(z.name, t);
  const bool zeigen = verbunden && p.dosiert();
  setze_textfarbe(z.name, lesbar(zeigen ? kanal_farbe(k + 1) : kanal_farbe_aus(k + 1)));
  const bool gleich = verbunden && dosierzeiten::lage_text(t, sizeof(t), dosierzeiten::plan, k);
  const std::string l = !verbunden ? "nicht verbunden" : gleich ? std::string(SYMBOL_WARNUNG " ") + t : t;
  setze_text(z.lage, l.c_str());
  setze_textfarbe(z.lage, gleich ? WARNUNG : GRAU);
  sichtbar(z.jetzt, jetzt >= 0);
  lv_obj_set_pos(z.jetzt, DZ_X + jetzt * DZ_B / 1440, 28);
  const bool einzeln = zeigen && dosierzeiten::passt(p, DZ_B, 56);
  sichtbar(z.eng, zeigen && !einzeln);
  if (zeigen && !einzeln) { dosierzeiten::eng_text(t, sizeof(t), p); setze_text(z.eng, t); }
  for (int i = 0; i < dosierzeiten::GABEN_MAX; i++) {
    const bool da = zeigen && i < p.n;
    sichtbar(z.punkt[i], da);
    sichtbar(z.zeit[i], da && einzeln);
    if (!da) continue;
    const int m = p.minute(i), x = DZ_X + m * DZ_B / 1440;
    lv_obj_set_pos(z.punkt[i], std::min(x - 7, 768 - 16), 30);
    lv_obj_set_style_bg_color(z.punkt[i], farbe(i < p.erledigt ? lesbar(kanal_farbe(k + 1)) : KARTE2), 0);
    lv_obj_set_pos(z.zeit[i], std::max(2, std::min(x - 28, 768 - 58)), 47);
    setze_text(z.zeit[i], uhrzeit(m).c_str());
  }
}

// ------------------------------------------------------------ Einschleichen
struct EinZeile { lv_obj_t *name, *stand, *taste; };
inline EinZeile ein_zeilen[4];
inline std::function<void(int)> bei_ein_klick;   // Kanal 1..4
inline void ein_klick_cb(lv_event_t *e) {
  if (bei_ein_klick) bei_ein_klick((int) (intptr_t) lv_event_get_user_data(e));
}

inline void ein_zeilen_bauen(lv_obj_t *eltern, const lv_font_t *schrift, EinZeile (&zeilen)[4] = ein_zeilen,
                             lv_event_cb_t klick = ein_klick_cb, const char *taste = "Neu starten") {
  for (int k = 0; k < 4; k++) {
    EinZeile &z = zeilen[k];
    lv_obj_t *r = flaeche(eltern, 768, 54, KARTE2, 12);
    lv_obj_set_pos(r, 0, k * 58);
    z.name = label(r, schrift, lesbar(kanal_farbe(k + 1)));
    lv_obj_set_pos(z.name, 12, 5);
    lv_obj_set_size(z.name, 560, 22);
    lv_label_set_long_mode(z.name, LV_LABEL_LONG_DOT);
    z.stand = label(r, schrift, TEXT);
    lv_obj_set_pos(z.stand, 12, 28);
    z.taste = lv_button_create(r);
    lv_obj_set_size(z.taste, 160, 46);
    lv_obj_set_pos(z.taste, 604, 4);
    lv_obj_set_style_shadow_width(z.taste, 0, 0);
    lv_obj_center(label(z.taste, schrift, TEXT, taste));
    lv_obj_add_event_cb(z.taste, klick, LV_EVENT_CLICKED, (void *) (intptr_t) (k + 1));
  }
}

inline void ein_zeile_setzen(int k, const std::string &name, bool verbunden, float menge, float wirk, float tag, float tage) {
  EinZeile &z = ein_zeilen[k];
  char t[96];
  snprintf(t, sizeof(t), "Kanal %d%s%s", k + 1, name.empty() ? "" : " · ", name.c_str());
  setze_text(z.name, t);
  einschleichen::zeile(t, sizeof(t), verbunden, menge, wirk, tag, tage);
  setze_text(z.stand, t);
  sichtbar(z.taste, einschleichen::neustart_moeglich(verbunden, menge, tage));
}

// ------------------------------------------------------------ Schlauchwechsel (Zeilen wie Einschleichen)
inline EinZeile schlauch_zeilen[4];
inline std::function<void(int)> bei_schlauch_klick;   // Kanal 1..4
inline void schlauch_klick_cb(lv_event_t *e) {
  if (bei_schlauch_klick) bei_schlauch_klick((int) (intptr_t) lv_event_get_user_data(e));
}
inline void schlauch_zeile_setzen(int k, const std::string &name) {
  EinZeile &z = schlauch_zeilen[k];
  char t[96];
  snprintf(t, sizeof(t), "Kanal %d%s%s", k + 1, name.empty() ? "" : " · ", name.c_str());
  setze_text(z.name, t);
  schlauch::zeile(t, sizeof(t), k);
  setze_text(z.stand, t);
  setze_textfarbe(z.stand, schlauch::stand.faellig(k) ? WARNUNG : TEXT);
  sichtbar(z.taste, schlauch::stand.bekannt);
}

// ------------------------------------------------------------ Dosier-Karten

static const int DOS_KANAELE = 4;

struct DosierKarte {
  lv_obj_t *karte, *kopf, *ring, *prozent, *name, *werte, *zustand;
};
inline DosierKarte dosier_karten[DOS_KANAELE];
// Wird beim Antippen einer Karte aufgerufen (Kanal 1..4). Wird in der YAML gesetzt.
inline std::function<void(int)> bei_dosier_klick;

inline void dosier_klick_cb(lv_event_t *e) {
  const int k = (int) (intptr_t) lv_event_get_user_data(e);
  if (bei_dosier_klick) bei_dosier_klick(k);
}

// Vier Karten nebeneinander in "eltern" (ein Flex-Container in Zeilenrichtung).
inline void dosier_karten_bauen(lv_obj_t *eltern, const lv_font_t *gross, const lv_font_t *mittel,
                                const lv_font_t *klein) {
  for (int k = 0; k < DOS_KANAELE; k++) {
    DosierKarte &d = dosier_karten[k];
    d.karte = karte(eltern, KARTE2);
    lv_obj_set_size(d.karte, 176, 300);
    lv_obj_set_flex_flow(d.karte, LV_FLEX_FLOW_COLUMN);
    lv_obj_set_flex_align(d.karte, LV_FLEX_ALIGN_START, LV_FLEX_ALIGN_CENTER, LV_FLEX_ALIGN_CENTER);
    lv_obj_set_style_pad_row(d.karte, 6, 0);
    lv_obj_add_flag(d.karte, LV_OBJ_FLAG_CLICKABLE);
    lv_obj_set_style_bg_color(d.karte, farbe(LINIE), LV_STATE_PRESSED);
    lv_obj_add_event_cb(d.karte, dosier_klick_cb, LV_EVENT_CLICKED, (void *) (intptr_t) (k + 1));

    char t[16];
    snprintf(t, sizeof(t), "Kanal %d", k + 1);
    d.kopf = label(d.karte, klein, lesbar(kanal_farbe(k + 1)), t);
    // Farbstreifen oben in der Kanalfarbe
    lv_obj_set_style_border_side(d.karte, LV_BORDER_SIDE_TOP, 0);
    lv_obj_set_style_border_width(d.karte, 4, 0);
    lv_obj_set_style_border_color(d.karte, farbe(kanal_farbe(k + 1)), 0);

    d.ring = lv_arc_create(d.karte);
    lv_obj_set_size(d.ring, 130, 130);
    lv_arc_set_bg_angles(d.ring, 0, 360);
    lv_arc_set_rotation(d.ring, 270);
    lv_arc_set_range(d.ring, 0, 1000);
    lv_arc_set_value(d.ring, 0);
    lv_obj_remove_style(d.ring, nullptr, LV_PART_KNOB);
    lv_obj_remove_flag(d.ring, LV_OBJ_FLAG_CLICKABLE);
    lv_obj_set_style_arc_width(d.ring, 12, LV_PART_MAIN);
    lv_obj_set_style_arc_width(d.ring, 12, LV_PART_INDICATOR);
    lv_obj_set_style_arc_color(d.ring, farbe(LINIE), LV_PART_MAIN);
    lv_obj_set_style_arc_color(d.ring, farbe(kanal_farbe(k + 1)), LV_PART_INDICATOR);
    lv_obj_set_style_arc_rounded(d.ring, true, LV_PART_INDICATOR);

    d.prozent = label(d.ring, mittel, TEXT, "--");
    lv_obj_center(d.prozent);

    d.name = label(d.karte, mittel, TEXT, "");
    lv_label_set_long_mode(d.name, LV_LABEL_LONG_DOT);
    lv_obj_set_size(d.name, 156, 28);
    lv_obj_set_style_text_align(d.name, LV_TEXT_ALIGN_CENTER, 0);
    d.werte = label(d.karte, klein, GRAU, "-- / -- ml");
    lv_label_set_long_mode(d.werte, LV_LABEL_LONG_DOT);
    lv_obj_set_size(d.werte, 156, 22);
    lv_obj_set_style_text_align(d.werte, LV_TEXT_ALIGN_CENTER, 0);
    d.zustand = label(d.karte, klein, GRAU, "");
    lv_label_set_long_mode(d.zustand, LV_LABEL_LONG_WRAP);
    lv_obj_set_width(d.zustand, 156);
    lv_obj_set_style_text_align(d.zustand, LV_TEXT_ALIGN_CENTER, 0);
    (void) gross;
  }
}

// Eine Karte mit neuen Werten versorgen.
// hinweis: z. B. "Einschleichen 3/7" oder "Urlaub 50 %" (nur ohne wichtigeren Zustand).
inline void dosier_karte_setzen(int k, const std::string &loesung, float heute, float menge, bool aktiv, bool laeuft,
                                bool ueber_max, bool verbunden, const char *hinweis = "") {
  if (k < 0 || k >= DOS_KANAELE || dosier_karten[k].karte == nullptr) return;
  DosierKarte &d = dosier_karten[k];
  setze_text(d.name, loesung.empty() ? "nicht eingerichtet" : loesung.c_str());
  setze_textfarbe(d.name, loesung.empty() ? GRAU : TEXT);

  // Kanalfarbe, deaktivierte Kanäle abgeschwächt
  const uint32_t kf = (!verbunden || aktiv) ? kanal_farbe(k + 1) : kanal_farbe_aus(k + 1);
  setze_textfarbe(d.kopf, lesbar(kf));
  lv_obj_set_style_border_color(d.karte, farbe((!verbunden || aktiv) ? kf : LINIE), 0);
  char t[40];
  float anteil = 0.0f;
  uint32_t ringfarbe = kf;
  if (!verbunden || std::isnan(heute) || std::isnan(menge)) {
    setze_text(d.prozent, "--");
    setze_text(d.werte, "-- / -- ml");
    setze_text(d.zustand, verbunden ? "" : "nicht verbunden");
    setze_textfarbe(d.zustand, GRAU);
  } else if (!aktiv) {
    setze_text(d.prozent, "aus");
    snprintf(t, sizeof(t), "Tagesmenge %s ml", zahl_text(menge, 2).empty() ? "0" : zahl_text(menge, 2).c_str());
    setze_text(d.werte, t);
    setze_text(d.zustand, "Kanal aus");
    setze_textfarbe(d.zustand, GRAU);
  } else {
    anteil = menge > 0.0f ? heute / menge : 0.0f;
    snprintf(t, sizeof(t), "%.0f %%", std::min(anteil, 1.0f) * 100.0f);
    setze_text(d.prozent, t);
    snprintf(t, sizeof(t), "%.1f / %.1f ml", heute, menge);
    for (char *p = t; *p; p++)
      if (*p == '.') *p = ',';
    setze_text(d.werte, t);
    if (ueber_max) {
      setze_text(d.zustand, "über Obergrenze!");
      setze_textfarbe(d.zustand, WARNUNG);
      ringfarbe = WARNUNG;
    } else if (laeuft) {
      setze_text(d.zustand, "dosiert gerade");
      setze_textfarbe(d.zustand, AKZENT);
    } else if (anteil >= 0.999f) {
      setze_text(d.zustand, "Tagesmenge erreicht");
      setze_textfarbe(d.zustand, GUT);
      ringfarbe = GUT;
    } else {
      setze_text(d.zustand, hinweis);
      setze_textfarbe(d.zustand, GRAU);
    }
  }
  lv_arc_set_value(d.ring, (int32_t) (std::min(std::max(anteil, 0.0f), 1.0f) * 1000.0f));
  lv_obj_set_style_arc_color(d.ring, farbe(ringfarbe), LV_PART_INDICATOR);
}

// ------------------------------------------------------------ Startseite: kleine Ringe

struct MiniRing {
  lv_obj_t *ring, *prozent, *name, *werte;
};
inline MiniRing mini_ringe[DOS_KANAELE];

// Vier kleine Ringe nebeneinander (Dosierung auf der Startseite).
inline void mini_ringe_bauen(lv_obj_t *eltern, const lv_font_t *mittel, const lv_font_t *klein) {
  for (int k = 0; k < DOS_KANAELE; k++) {
    MiniRing &m = mini_ringe[k];
    lv_obj_t *spalte = karte(eltern, KARTE2);
    lv_obj_set_size(spalte, 106, 144);
    lv_obj_set_style_pad_all(spalte, 4, 0);
    lv_obj_set_flex_flow(spalte, LV_FLEX_FLOW_COLUMN);
    lv_obj_set_flex_align(spalte, LV_FLEX_ALIGN_START, LV_FLEX_ALIGN_CENTER, LV_FLEX_ALIGN_CENTER);
    lv_obj_set_style_pad_row(spalte, 2, 0);
    // Antippen öffnet direkt das Kanal-Menü (wie die Karten auf der Seite Dosierung)
    lv_obj_add_flag(spalte, LV_OBJ_FLAG_CLICKABLE);
    lv_obj_set_style_bg_color(spalte, farbe(LINIE), LV_STATE_PRESSED);
    lv_obj_add_event_cb(spalte, dosier_klick_cb, LV_EVENT_CLICKED, (void *) (intptr_t) (k + 1));

    m.ring = lv_arc_create(spalte);
    lv_obj_set_size(m.ring, 80, 80);
    lv_arc_set_bg_angles(m.ring, 0, 360);
    lv_arc_set_rotation(m.ring, 270);
    lv_arc_set_range(m.ring, 0, 1000);
    lv_arc_set_value(m.ring, 0);
    lv_obj_remove_style(m.ring, nullptr, LV_PART_KNOB);
    lv_obj_remove_flag(m.ring, LV_OBJ_FLAG_CLICKABLE);
    lv_obj_set_style_arc_width(m.ring, 7, LV_PART_MAIN);
    lv_obj_set_style_arc_width(m.ring, 7, LV_PART_INDICATOR);
    lv_obj_set_style_arc_color(m.ring, farbe(LINIE), LV_PART_MAIN);
    lv_obj_set_style_arc_color(m.ring, farbe(kanal_farbe(k + 1)), LV_PART_INDICATOR);
    lv_obj_set_style_arc_rounded(m.ring, true, LV_PART_INDICATOR);
    m.prozent = label(m.ring, klein, TEXT, "--");
    lv_obj_center(m.prozent);

    m.name = label(spalte, mittel, TEXT, "");
    lv_label_set_long_mode(m.name, LV_LABEL_LONG_DOT);
    lv_obj_set_size(m.name, 98, 22);
    lv_obj_set_style_text_align(m.name, LV_TEXT_ALIGN_CENTER, 0);
    m.werte = label(spalte, klein, GRAU, "");
    lv_label_set_long_mode(m.werte, LV_LABEL_LONG_DOT);
    lv_obj_set_size(m.werte, 98, 22);
    lv_obj_set_style_text_align(m.werte, LV_TEXT_ALIGN_CENTER, 0);
  }
}

inline void mini_ring_setzen(int k, const std::string &loesung, float heute, float menge, bool aktiv,
                             bool ueber_max, bool verbunden) {
  if (k < 0 || k >= DOS_KANAELE || mini_ringe[k].ring == nullptr) return;
  MiniRing &m = mini_ringe[k];
  char t[32];
  snprintf(t, sizeof(t), "K%d", k + 1);
  setze_text(m.name, loesung.empty() ? t : loesung.c_str());
  const uint32_t kf = (!verbunden || aktiv) ? kanal_farbe(k + 1) : kanal_farbe_aus(k + 1);
  setze_textfarbe(m.name, lesbar(kf));
  float anteil = 0.0f;
  uint32_t ringfarbe = kf;
  setze_textfarbe(m.prozent, TEXT);
  setze_textfarbe(m.werte, GRAU);
  if (!verbunden || std::isnan(heute) || std::isnan(menge)) {
    setze_text(m.prozent, "--");
    setze_text(m.werte, "");
  } else if (!aktiv) {
    setze_text(m.prozent, "aus");
    setze_text(m.werte, "");
  } else {
    anteil = menge > 0.0f ? heute / menge : 0.0f;
    snprintf(t, sizeof(t), "%.0f%%", std::min(anteil, 1.0f) * 100.0f);
    setze_text(m.prozent, t);
    snprintf(t, sizeof(t), "%.1f/%.1f ml", heute, menge);
    for (char *p = t; *p; p++)
      if (*p == '.') *p = ',';
    setze_text(m.werte, t);
    // Zustand nie nur über die Farbe: Warnsymbol und Text bzw. Haken
    if (ueber_max) {
      ringfarbe = WARNUNG;
      setze_text(m.prozent, SYMBOL_WARNUNG);
      setze_textfarbe(m.prozent, WARNUNG);
      setze_text(m.werte, "über Grenze");
      setze_textfarbe(m.werte, WARNUNG);
    } else if (anteil >= 0.999f) {
      ringfarbe = GUT;
      setze_text(m.prozent, SYMBOL_HAKEN "100%");
      setze_textfarbe(m.prozent, GUT);
    }
  }
  lv_arc_set_value(m.ring, (int32_t) (std::min(std::max(anteil, 0.0f), 1.0f) * 1000.0f));
  lv_obj_set_style_arc_color(m.ring, farbe(ringfarbe), LV_PART_INDICATOR);
}

// ------------------------------------------------------------ Tastaturen
//
// Deutsche Tastatur (QWERTZ mit Umlauten und ß) für die eingebaute
// LVGL-Tastatur. Steuertasten behalten die LVGL-Symbole, damit die Tastatur
// sie erkennt (Löschen, Umschalten, Abbrechen, GUT).

static const lv_buttonmatrix_ctrl_t T_ZEICHEN = (lv_buttonmatrix_ctrl_t) 4;
static const lv_buttonmatrix_ctrl_t T_STEUER =
    (lv_buttonmatrix_ctrl_t) (6 | LV_BUTTONMATRIX_CTRL_CHECKED | LV_BUTTONMATRIX_CTRL_NO_REPEAT);
// Breite höchstens 15: 16 ist in LVGL 9 das Bit "versteckt" (die Leertaste fehlte dadurch).
static const lv_buttonmatrix_ctrl_t T_LEER = (lv_buttonmatrix_ctrl_t) 15;

static const char *const TASTEN_KLEIN[] = {
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "ß", LV_SYMBOL_BACKSPACE, "\n",
    "q", "w", "e", "r", "t", "z", "u", "i", "o", "p", "ü", "\n",
    "a", "s", "d", "f", "g", "h", "j", "k", "l", "ö", "ä", "\n",
    "ABC", "y", "x", "c", "v", "b", "n", "m", ",", ".", "-", "\n",
    LV_SYMBOL_CLOSE, LV_SYMBOL_LEFT, " ", LV_SYMBOL_RIGHT, LV_SYMBOL_OK, ""};
static const char *const TASTEN_GROSS[] = {
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "ß", LV_SYMBOL_BACKSPACE, "\n",
    "Q", "W", "E", "R", "T", "Z", "U", "I", "O", "P", "Ü", "\n",
    "A", "S", "D", "F", "G", "H", "J", "K", "L", "Ö", "Ä", "\n",
    "abc", "Y", "X", "C", "V", "B", "N", "M", ",", ".", "-", "\n",
    LV_SYMBOL_CLOSE, LV_SYMBOL_LEFT, " ", LV_SYMBOL_RIGHT, LV_SYMBOL_OK, ""};
static const lv_buttonmatrix_ctrl_t TASTEN_CTRL[] = {
    T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN,
    T_ZEICHEN, T_STEUER,
    T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN,
    T_ZEICHEN,
    T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN,
    T_ZEICHEN,
    T_STEUER, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_ZEICHEN,
    T_ZEICHEN,
    T_STEUER, T_STEUER, T_LEER, T_STEUER, T_STEUER};

// Zahlenfeld mit Komma für den Einrichtungs-Assistenten.
static const char *const TASTEN_ZAHL[] = {
    "1", "2", "3", LV_SYMBOL_BACKSPACE, "\n",
    "4", "5", "6", LV_SYMBOL_LEFT, "\n",
    "7", "8", "9", LV_SYMBOL_RIGHT, "\n",
    ",", "0", LV_SYMBOL_OK, ""};
static const lv_buttonmatrix_ctrl_t TASTEN_ZAHL_CTRL[] = {
    T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_STEUER,
    T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_STEUER,
    T_ZEICHEN, T_ZEICHEN, T_ZEICHEN, T_STEUER,
    T_ZEICHEN, T_ZEICHEN, (lv_buttonmatrix_ctrl_t) (10 | LV_BUTTONMATRIX_CTRL_CHECKED)};

inline void tastatur_deutsch(lv_obj_t *kb) {
  lv_keyboard_set_map(kb, LV_KEYBOARD_MODE_TEXT_LOWER, TASTEN_KLEIN, TASTEN_CTRL);
  lv_keyboard_set_map(kb, LV_KEYBOARD_MODE_TEXT_UPPER, TASTEN_GROSS, TASTEN_CTRL);
  lv_keyboard_set_mode(kb, LV_KEYBOARD_MODE_TEXT_UPPER);
}

// WLAN-Passwort: zusätzlich die Ebene "1#" mit allen Sonderzeichen (ASCII).
static const char *const TASTEN_PW_KLEIN[] = {
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "ß", LV_SYMBOL_BACKSPACE, "\n",
    "q", "w", "e", "r", "t", "z", "u", "i", "o", "p", "ü", "\n",
    "a", "s", "d", "f", "g", "h", "j", "k", "l", "ö", "ä", "\n",
    "ABC", "y", "x", "c", "v", "b", "n", "m", ",", ".", "-", "\n",
    LV_SYMBOL_CLOSE, "1#", " ", LV_SYMBOL_LEFT, LV_SYMBOL_OK, ""};
static const char *const TASTEN_PW_GROSS[] = {
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "ß", LV_SYMBOL_BACKSPACE, "\n",
    "Q", "W", "E", "R", "T", "Z", "U", "I", "O", "P", "Ü", "\n",
    "A", "S", "D", "F", "G", "H", "J", "K", "L", "Ö", "Ä", "\n",
    "abc", "Y", "X", "C", "V", "B", "N", "M", ",", ".", "-", "\n",
    LV_SYMBOL_CLOSE, "1#", " ", LV_SYMBOL_LEFT, LV_SYMBOL_OK, ""};
static const char *const TASTEN_PW_ZEICHEN[] = {
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", LV_SYMBOL_BACKSPACE, "\n",
    "!", "\"", "#", "$", "%", "&", "/", "(", ")", "=", "?", "\n",
    "+", "*", "-", "_", ".", ",", ":", ";", "'", "~", "^", "\n",
    "abc", "<", ">", "|", "[", "]", "{", "}", "\\", "`", "@", "\n",
    LV_SYMBOL_CLOSE, "ABC", " ", LV_SYMBOL_LEFT, LV_SYMBOL_OK, ""};
inline void tastatur_passwort(lv_obj_t *kb, bool an) {
  lv_keyboard_set_map(kb, LV_KEYBOARD_MODE_TEXT_LOWER, an ? TASTEN_PW_KLEIN : TASTEN_KLEIN, TASTEN_CTRL);
  lv_keyboard_set_map(kb, LV_KEYBOARD_MODE_TEXT_UPPER, an ? TASTEN_PW_GROSS : TASTEN_GROSS, TASTEN_CTRL);
  if (an) lv_keyboard_set_map(kb, LV_KEYBOARD_MODE_SPECIAL, TASTEN_PW_ZEICHEN, TASTEN_CTRL);
}

inline void tastatur_zahlen(lv_obj_t *kb) {
  lv_keyboard_set_map(kb, LV_KEYBOARD_MODE_NUMBER, TASTEN_ZAHL, TASTEN_ZAHL_CTRL);
  lv_keyboard_set_mode(kb, LV_KEYBOARD_MODE_NUMBER);
}

// Eigene Schriften bekommen die LVGL-Schrift als Rückfall, damit die
// Symbole der Tastatur (Löschen, GUT, Pfeile) angezeigt werden.
inline void symbol_rueckfall(const lv_font_t *schrift, const lv_font_t *symbole) {
  const_cast<lv_font_t *>(schrift)->fallback = symbole;
}

// ------------------------------------------------------------ Licht-Zeilen

static const int LICHT_KANAELE = 11;

struct LichtZeile {
  lv_obj_t *zeile, *name, *balken, *wert;
};
inline LichtZeile licht_zeilen[LICHT_KANAELE];
inline std::function<void(int)> bei_licht_klick;  // Kanal 1..11

inline void licht_klick_cb(lv_event_t *e) {
  const int k = (int) (intptr_t) lv_event_get_user_data(e);
  if (bei_licht_klick) bei_licht_klick(k);
}

// Elf Zeilen untereinander in "eltern" (scrollbarer Flex-Container, Spalte).
inline void licht_zeilen_bauen(lv_obj_t *eltern, const lv_font_t *mittel, const lv_font_t *klein) {
  for (int k = 0; k < LICHT_KANAELE; k++) {
    LichtZeile &z = licht_zeilen[k];
    z.zeile = karte(eltern, KARTE);
    lv_obj_set_size(z.zeile, lv_pct(100), 52);
    lv_obj_set_style_pad_ver(z.zeile, 6, 0);
    lv_obj_set_style_pad_hor(z.zeile, 16, 0);
    lv_obj_add_flag(z.zeile, LV_OBJ_FLAG_CLICKABLE);
    lv_obj_set_style_bg_color(z.zeile, farbe(LINIE), LV_STATE_PRESSED);
    lv_obj_add_event_cb(z.zeile, licht_klick_cb, LV_EVENT_CLICKED, (void *) (intptr_t) (k + 1));

    z.name = label(z.zeile, mittel, TEXT, "");
    lv_label_set_long_mode(z.name, LV_LABEL_LONG_DOT);
    lv_obj_set_size(z.name, 190, 22);
    lv_obj_align(z.name, LV_ALIGN_LEFT_MID, 0, 0);

    z.balken = lv_bar_create(z.zeile);
    lv_obj_set_size(z.balken, 380, 14);
    lv_obj_align(z.balken, LV_ALIGN_LEFT_MID, 200, 0);
    lv_bar_set_range(z.balken, 0, 1000);
    lv_obj_set_style_bg_color(z.balken, farbe(LINIE), LV_PART_MAIN);
    lv_obj_set_style_bg_opa(z.balken, LV_OPA_COVER, LV_PART_MAIN);
    lv_obj_set_style_radius(z.balken, 7, LV_PART_MAIN);
    lv_obj_set_style_radius(z.balken, 7, LV_PART_INDICATOR);
    lv_obj_remove_flag(z.balken, LV_OBJ_FLAG_CLICKABLE);

    z.wert = label(z.zeile, klein, GRAU, "-- %");
    lv_obj_align(z.wert, LV_ALIGN_RIGHT_MID, 0, 0);
  }
}

inline std::string licht_name(int kanal, const std::string &name) {
  if (!name.empty()) return name;
  char t[12];
  snprintf(t, sizeof(t), "Kanal %d", kanal);
  return t;
}

// Eine Zeile mit neuen Werten versorgen. gekoppelt: 0 = eigenständig, sonst Kanal.
inline void licht_zeile_setzen(int k, const std::string &name, float stufe, float maximum, int gekoppelt,
                               int farbwahl, bool verbunden, bool mond = false) {
  if (k < 0 || k >= LICHT_KANAELE || licht_zeilen[k].zeile == nullptr) return;
  LichtZeile &z = licht_zeilen[k];
  const int f = licht_farbe(farbwahl, name);
  setze_text(z.name, licht_name(k + 1, name).c_str());
  setze_textfarbe(z.name, f > 0 ? lesbar(LICHT_FARBE_HEX[f], KARTE) : TEXT);
  lv_obj_set_style_bg_color(z.balken, farbe(f > 0 ? LICHT_FARBE_HEX[f] : AKZENT), LV_PART_INDICATOR);

  char t[32];
  const bool werte = verbunden && !std::isnan(stufe) && !std::isnan(maximum);
  if (werte && mond) snprintf(t, sizeof(t), "%.0f %%  · Mond", stufe);
  else if (werte && gekoppelt > 0) snprintf(t, sizeof(t), "%.0f %%  = K%d", stufe, gekoppelt);
  else if (werte) snprintf(t, sizeof(t), "%.0f / %.0f %%", stufe, maximum);
  else snprintf(t, sizeof(t), "-- %%");
  setze_text(z.wert, t);
  setze_textfarbe(z.wert, werte ? TEXT : GRAU);
  lv_bar_set_value(z.balken, werte ? (int32_t) (std::min(std::max(stufe, 0.0f), 100.0f) * 10.0f) : 0, LV_ANIM_OFF);
}

// ------------------------------------------------------------ Tageskurve Licht
//
// Linie für die Startseite: Verlauf über den Tag (0..1440 min) als Punkte.
static const int KURVE_PUNKTE = 49;
inline lv_point_precise_t kurve_punkte[KURVE_PUNKTE];

// Punkte berechnen. b/h = Größe der Fläche in Pixeln.
inline void kurve_berechnen(int an, int aus, float rampe, int b, int h) {
  for (int i = 0; i < KURVE_PUNKTE; i++) {
    const float minute = 1440.0f * i / (KURVE_PUNKTE - 1);
    const float wert = licht::tageskurve(minute, an, aus, rampe);
    kurve_punkte[i].x = (lv_value_precise_t) (b * i / (KURVE_PUNKTE - 1));
    kurve_punkte[i].y = (lv_value_precise_t) (h - 4 - wert * (h - 12));
  }
}

// Echter Verlauf heute (Aufzeichnung "app_verlauf": je 5 Minuten ein Wert in %,
// -1 = kein Wert) bis jetzt, dazu der aktuelle Wert als letzter Punkt.
// Lücken werden überbrückt (eine LVGL-Linie lässt sich nicht unterbrechen).
static const int ECHT_MAX = 290;
inline lv_point_precise_t echt_punkte[ECHT_MAX];

// Liefert die Anzahl der Punkte. jetzt in Minuten, wert in % (NAN = keiner).
inline int echt_berechnen(const int8_t *verlauf, int n, float jetzt, float wert, int b, int h) {
  int z = 0;
  for (int i = 0; i < n && z < ECHT_MAX - 1; i++) {
    const float m = i * 5.0f + 2.5f;
    if (m > jetzt) break;
    if (verlauf[i] < 0) continue;
    echt_punkte[z].x = (lv_value_precise_t) (b * m / 1440.0f);
    echt_punkte[z].y = (lv_value_precise_t) (h - 4 - verlauf[i] / 100.0f * (h - 12));
    z++;
  }
  if (!std::isnan(wert) && z > 0) {
    const float w = std::min(std::max(wert, 0.0f), 100.0f) / 100.0f;
    echt_punkte[z].x = (lv_value_precise_t) (b * jetzt / 1440.0f);
    echt_punkte[z].y = (lv_value_precise_t) (h - 4 - w * (h - 12));
    z++;
  }
  return z;
}

// LED-Störungen aus der Strommessung (Bitmaske von der Lichtsteuerung:
// Bit k = Kanal k+1 defekt, Bit 11+k = geht nicht aus). Leer = keine.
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

// Verlauf der letzten 24 Stunden (packages/verlauf24.yaml): werte[0] ist der
// älteste, werte[n-1] der neueste Platz, NAN = kein Wert. Lücken werden
// überbrückt. b/h = Größe der Fläche, oben = Wert am oberen Rand.
static const int V24_MAX = 290;
inline lv_point_precise_t v24_punkte[V24_MAX];
inline int v24_berechnen(const float *werte, int n, float oben, int b, int h) {
  int z = 0;
  if (oben <= 0.0f) oben = 1.0f;
  for (int i = 0; i < n && z < V24_MAX; i++) {
    if (std::isnan(werte[i])) continue;
    const float w = std::min(std::max(werte[i] / oben, 0.0f), 1.0f);
    v24_punkte[z].x = (lv_value_precise_t) ((b - 1) * i / (n - 1));
    v24_punkte[z].y = (lv_value_precise_t) (h - 2 - w * (h - 6));
    z++;
  }
  return z;
}

// Text "Jetzt: ..." für die Seite Tageslicht (beide Displays gleich).
inline void tageslicht_jetzt(char *t, size_t n, bool verbunden, float verlauf, float sonne, float an, float aus) {
  if (!verbunden) { snprintf(t, n, "Lichtsteuerung nicht verbunden: Werte unbekannt"); return; }
  const bool zeiten = !std::isnan(an) && !std::isnan(aus) && an >= 0 && aus >= 0;
  const int a = zeiten ? (int) an : 0, e = zeiten ? (int) aus % 1440 : 0;
  if (sonne > 0.5f && zeiten)
    snprintf(t, n, "Jetzt: Sonne am Wetterort, %02d:%02d bis %02d:%02d", a / 60, a % 60, e / 60, e % 60);
  else if (verlauf > 0.5f)
    snprintf(t, n, "Jetzt: feste Zeiten (noch keine Sonnenzeiten vom Wetterort)");
  else if (zeiten)
    snprintf(t, n, "Jetzt: feste Zeiten, %02d:%02d bis %02d:%02d", a / 60, a % 60, e / 60, e % 60);
  else
    snprintf(t, n, "Jetzt: feste Zeiten");
}

// Seite Tageslicht: Bei "Wie am Wetterort" gelten die festen Zeiten nur ohne
// Wetterdaten, bei "Feste Zeiten" gilt die Zeitverschiebung nicht. Was gerade
// nicht gilt, ist grau (Titel, Wert, Regler), bleibt aber einstellbar.
inline void tl_zeile_stil(bool blass, lv_obj_t *titel, lv_obj_t *wert, lv_obj_t *regler) {
  const lv_color_t tf = lv_color_hex(blass ? 0x8BA1B0 : 0xE8F0F4);
  lv_obj_set_style_text_color(titel, tf, 0);
  lv_obj_set_style_text_color(wert, tf, 0);
  lv_obj_set_style_bg_color(regler, lv_color_hex(blass ? 0x46606E : 0x22C3B0), LV_PART_INDICATOR);
}
inline void tl_stil(bool wetterort, lv_obj_t *titel_vs, lv_obj_t *titel_an, lv_obj_t *titel_aus, lv_obj_t *wert_vs,
                    lv_obj_t *wert_an, lv_obj_t *wert_aus, lv_obj_t *regler_vs, lv_obj_t *regler_an,
                    lv_obj_t *regler_aus) {
  setze_text(titel_an, wetterort ? "Licht-an (ohne Wetter)" : "Licht-an (fest)");
  setze_text(titel_aus, wetterort ? "Licht-aus (ohne Wetter)" : "Licht-aus (fest)");
  tl_zeile_stil(!wetterort, titel_vs, wert_vs, regler_vs);
  tl_zeile_stil(wetterort, titel_an, wert_an, regler_an);
  tl_zeile_stil(wetterort, titel_aus, wert_aus, regler_aus);
}

// ------------------------------------------------------------ Kanäle kopieren, Gruppen
//
// Elf Kacheln mit Kanalname und "alt > neu". Gewählt = gefüllt mit hellem
// Rahmen. Zustand in include/lichtgruppen.h, beide Seiten nutzen dieselben Kacheln.
struct GruppenKachel { lv_obj_t *kachel, *name, *wert; };
struct GruppenKacheln { GruppenKachel k[LICHT_KANAELE]; };
inline std::function<void(int)> bei_gruppen_klick;   // Kanal 0..10

inline void gruppen_klick_cb(lv_event_t *e) {
  if (bei_gruppen_klick) bei_gruppen_klick((int) (intptr_t) lv_event_get_user_data(e));
}
inline void gruppen_kacheln_bauen(GruppenKacheln &g, lv_obj_t *eltern, const lv_font_t *schrift) {
  for (int k = 0; k < LICHT_KANAELE; k++) {
    GruppenKachel &z = g.k[k];
    z.kachel = karte(eltern, KARTE);
    lv_obj_set_size(z.kachel, 121, 66);
    lv_obj_set_style_pad_all(z.kachel, 6, 0);
    lv_obj_add_flag(z.kachel, LV_OBJ_FLAG_CLICKABLE);
    lv_obj_add_event_cb(z.kachel, gruppen_klick_cb, LV_EVENT_CLICKED, (void *) (intptr_t) k);
    z.name = label(z.kachel, schrift, TEXT, "");
    lv_label_set_long_mode(z.name, LV_LABEL_LONG_DOT);
    lv_obj_set_size(z.name, lv_pct(100), 22);
    z.wert = label(z.kachel, schrift, GRAU, "");
    lv_obj_align(z.wert, LV_ALIGN_BOTTOM_LEFT, 0, 0);
  }
}
inline void gruppen_kacheln_setzen(GruppenKacheln &g) {
  for (int k = 0; k < LICHT_KANAELE; k++) {
    GruppenKachel &z = g.k[k];
    const bool an = lichtgruppe::maske & (1 << k);
    const bool frei = an || lichtgruppe::gesperrt(k).empty();
    const uint32_t hg = an ? 0x13706A : KARTE;
    const int f = lichtgruppe::farbe[k];
    lv_obj_set_style_bg_color(z.kachel, farbe(hg), 0);
    lv_obj_set_style_border_width(z.kachel, 2, 0);
    lv_obj_set_style_border_color(z.kachel, farbe(an ? AKZENT : LINIE), 0);
    setze_text(z.name, lichtgruppe::name[k].c_str());
    setze_textfarbe(z.name, an ? TEXT : (!frei ? GRAU : (f > 0 ? lesbar(LICHT_FARBE_HEX[f], KARTE) : TEXT)));
    setze_text(z.wert, lichtgruppe::kachel_text(k).c_str());
    setze_textfarbe(z.wert, an ? TEXT : GRAU);
  }
}
inline GruppenKacheln kopier_kacheln, gruppen_kacheln;

// ------------------------------------------------------------ Gewitter
//
// Blitz-Kanäle als 11 Tasten (1 bis 11) in einer Reihe. Gewählt = gefüllt
// (Haupttaste, weiße Schrift), nicht gewählt = nur Rahmen, graue Schrift.
inline lv_obj_t *blitz_tasten[LICHT_KANAELE];

inline void blitz_taste_stil(lv_obj_t *b) {
  const bool an = lv_obj_has_state(b, LV_STATE_CHECKED);
  lv_obj_set_style_bg_opa(b, an ? LV_OPA_COVER : LV_OPA_TRANSP, 0);
  lv_obj_set_style_bg_color(b, farbe(0x13706A), 0);
  lv_obj_set_style_border_width(b, 2, 0);
  lv_obj_set_style_border_color(b, farbe(an ? 0x13706A : LINIE), 0);
  lv_obj_t *l = lv_obj_get_child(b, 0);
  if (l != nullptr) setze_textfarbe(l, an ? TEXT : GRAU);
}
inline void blitz_klick_cb(lv_event_t *e) { blitz_taste_stil((lv_obj_t *) lv_event_get_target(e)); }

inline void blitz_tasten_bauen(lv_obj_t *eltern, const lv_font_t *schrift) {
  for (int k = 0; k < LICHT_KANAELE; k++) {
    lv_obj_t *b = lv_button_create(eltern);
    lv_obj_set_size(b, 44, 44);
    lv_obj_add_flag(b, LV_OBJ_FLAG_CHECKABLE);
    lv_obj_set_style_shadow_width(b, 0, 0);
    lv_obj_set_style_radius(b, 8, 0);
    lv_obj_set_style_pad_all(b, 0, 0);
    char t[4];
    snprintf(t, sizeof(t), "%d", k + 1);
    lv_obj_t *l = label(b, schrift, TEXT, t);
    lv_obj_center(l);
    lv_obj_add_event_cb(b, blitz_klick_cb, LV_EVENT_VALUE_CHANGED, nullptr);
    blitz_tasten[k] = b;
    blitz_taste_stil(b);
  }
}
inline void blitz_tasten_setzen(int maske) {
  for (int k = 0; k < LICHT_KANAELE; k++) {
    if (blitz_tasten[k] == nullptr) continue;
    if (maske & (1 << k)) lv_obj_add_state(blitz_tasten[k], LV_STATE_CHECKED);
    else lv_obj_remove_state(blitz_tasten[k], LV_STATE_CHECKED);
    blitz_taste_stil(blitz_tasten[k]);
  }
}
inline int blitz_maske() {
  int m = 0;
  for (int k = 0; k < LICHT_KANAELE; k++)
    if (blitz_tasten[k] != nullptr && lv_obj_has_state(blitz_tasten[k], LV_STATE_CHECKED)) m |= 1 << k;
  return m;
}

// ------------------------------------------------------------ Ersteinrichtung
// Zwölf Tasten, je Schritt neu angeordnet (1 bis 3 Spalten, höchstens 4 Zeilen).
inline lv_obj_t *erst_tasten[erst::TASTEN_MAX];
inline std::function<void(int)> bei_erst_klick;
inline void erst_klick_cb(lv_event_t *e) {
  if (bei_erst_klick) bei_erst_klick((int) (intptr_t) lv_event_get_user_data(e));
}
inline void erst_tasten_bauen(lv_obj_t *eltern, const lv_font_t *schrift) {
  for (int i = 0; i < erst::TASTEN_MAX; i++) {
    lv_obj_t *b = lv_button_create(eltern);
    lv_obj_set_style_shadow_width(b, 0, 0);
    lv_obj_set_style_radius(b, 12, 0);
    lv_obj_set_style_border_side(b, LV_BORDER_SIDE_LEFT, 0);
    lv_obj_set_style_bg_color(b, farbe(LINIE), LV_STATE_PRESSED);
    lv_obj_t *l = label(b, schrift, TEXT, "");
    lv_label_set_long_mode(l, LV_LABEL_LONG_DOT);
    lv_obj_align(l, LV_ALIGN_LEFT_MID, 0, 0);
    lv_obj_add_event_cb(b, erst_klick_cb, LV_EVENT_CLICKED, (void *) (intptr_t) i);
    sichtbar(b, false);
    erst_tasten[i] = b;
  }
}
inline void erst_tasten_setzen(int breite) {
  const auto &l = erst::blatt.tasten;
  const int n = std::min((int) l.size(), erst::TASTEN_MAX);
  const int sp = erst::spalten(n);
  const int b = (breite - (sp - 1) * 8) / sp;
  for (int i = 0; i < erst::TASTEN_MAX; i++) {
    lv_obj_t *t = erst_tasten[i];
    if (t == nullptr) continue;
    sichtbar(t, i < n);
    if (i >= n) continue;
    lv_obj_set_pos(t, (i % sp) * (b + 8), (i / sp) * 55);
    lv_obj_set_size(t, b, 48);
    const auto a = l[i].art;
    lv_obj_set_style_bg_color(t, farbe(KARTE2), 0);
    lv_obj_set_style_border_width(t, a == erst::NORMAL ? 0 : 6, 0);
    lv_obj_set_style_border_color(t, farbe(a == erst::WARNUNG ? WARNUNG : (a == erst::GUT ? GUT : AKZENT)), 0);
    lv_obj_t *lb = lv_obj_get_child(t, 0);
    lv_obj_set_size(lb, b - 44, 22);
    setze_text(lb, l[i].text.c_str());
  }
}

// Statuszeile der Gewitter-Seite (beide Displays gleich).
inline void gewitter_jetzt(char *t, size_t n, bool verbunden, float jetzt, float code) {
  if (!verbunden) { snprintf(t, n, "Lichtsteuerung nicht verbunden: Werte unbekannt"); return; }
  if (jetzt > 1.5f) snprintf(t, n, "Jetzt: Vorführung läuft (60 s)");
  else if (jetzt > 0.5f) snprintf(t, n, "Jetzt: Gewitter am Wetterort, Licht dunkler, Blitze am vollen Tag");
  else if (!std::isnan(code) && licht::ist_gewitter((int) code)) snprintf(t, n, "Jetzt: Gewitter am Wetterort (Simulation aus)");
  else snprintf(t, n, "Jetzt: kein Gewitter am Wetterort");
}

// Hinweis zur heute wirksamen Tagesmenge einer Dosierkarte: Einschleich-Rampe
// (Tag von Tage) und Urlaubsmodus. Leer, wenn nichts davon läuft.
inline void dosier_hinweis(char *t, size_t n, float rampe_tag, float rampe_tage, bool urlaub, float urlaub_pct) {
  t[0] = 0;
  if (!std::isnan(rampe_tag) && rampe_tag >= 1.0f && !std::isnan(rampe_tage))
    snprintf(t, n, "Einschleichen %d/%d", (int) rampe_tag, (int) rampe_tage);
  else if (urlaub && !std::isnan(urlaub_pct))
    snprintf(t, n, "Urlaub %.0f %%", urlaub_pct);
}

// Statuszeile der Eingewöhnungs-Seite. Liefert true, wenn das Programm läuft.
inline bool eingewoehnung_jetzt(char *t, size_t n, bool verbunden, float tag, float tage, float prozent) {
  if (!verbunden) { snprintf(t, n, "Lichtsteuerung nicht verbunden: Werte unbekannt"); return false; }
  if (std::isnan(tag) || tag < 0.0f) { snprintf(t, n, "Jetzt: nicht aktiv"); return false; }
  snprintf(t, n, "Läuft: Tag %d von %d, heute %.0f %% Helligkeit", (int) tag + 1, std::isnan(tage) ? 0 : (int) tage,
           std::isnan(prozent) ? 100.0f : prozent);
  return true;
}

// Anbruchdatum der Flasche (Tage seit 1970 von der Pumpe, 0 = unbekannt).
inline void anbruch_text(char *t, size_t n, bool verbunden, float tag) {
  if (!verbunden || std::isnan(tag) || tag <= 0.0f) { snprintf(t, n, "Angebrochen: unbekannt"); return; }
  char d[16];
  datum::text((int32_t) lroundf(tag), d, sizeof(d));
  snprintf(t, n, "Angebrochen am %s", d);
}

}  // namespace bedienung
