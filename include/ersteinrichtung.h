// Ersteinrichtung: Inhalt der Schritte, gemeinsam für beide Touch-Displays.
//
// Hier steht, WAS ein Schritt zeigt (Titel, Text, Tasten). Gefüllt wird das
// Blatt in packages/ersteinrichtung.yaml, gezeichnet in der jeweiligen
// Oberfläche. Geändert wird nichts Neues: Die Tasten öffnen die vorhandenen
// Seiten (Tastatur, Wassermenge, Tageslicht, Kalibrieren) mit ihren
// Rückfragen und Grenzen.

#pragma once

#include <string>
#include <vector>

namespace erst {

enum Schritt : int { START, WLAN, ORT, AQUARIUM, DOSIERKANAELE, LICHTKANAELE, TAGESLICHT, KALIBRIEREN, FERTIG };
static const int LETZTER = FERTIG;
static const int TASTEN_MAX = 12;

// Aussehen einer Taste. Der Zustand steht immer auch im Text, nie nur in der Farbe.
enum Art : uint8_t { NORMAL, GEWAEHLT, GUT, WARNUNG };

struct Taste {
  std::string text;
  Art art = NORMAL;
  bool operator==(const Taste &o) const { return text == o.text && art == o.art; }
};
struct Blatt {
  int schritt = START;
  std::string titel, text, weiter;
  std::vector<Taste> tasten;
  bool operator==(const Blatt &o) const {
    return schritt == o.schritt && titel == o.titel && text == o.text && weiter == o.weiter && tasten == o.tasten;
  }
};
inline Blatt blatt;

inline int begrenzt(int s) { return s < START ? START : (s > LETZTER ? LETZTER : s); }

inline std::string titel(int s) {
  static const char *const NAME[] = {"Willkommen", "WLAN", "Wetterort", "Aquarium", "Dosierkanäle",
                                     "Lichtkanäle", "Licht-an", "Kalibrieren", "Fertig"};
  s = begrenzt(s);
  if (s == START || s == FERTIG) return NAME[s];
  return "Schritt " + std::to_string(s) + " von " + std::to_string(LETZTER - 1) + ": " + NAME[s];
}

// Spalten für n Tasten: bis 4 untereinander, bis 8 zweispaltig, sonst dreispaltig.
inline int spalten(int n) { return n <= 4 ? 1 : (n <= 8 ? 2 : 3); }

// Ist das Gerät schon eingerichtet (Aktualisierung einer bestehenden Anlage)?
// Dann startet die Einrichtung nicht von selbst.
inline bool schon_eingerichtet(int schritt, bool ort, bool dosiernamen, bool lichtnamen) {
  return schritt == START && (ort || dosiernamen || lichtnamen);
}

}  // namespace erst
