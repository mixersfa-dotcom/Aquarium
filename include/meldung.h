// Push-Meldungen über ntfy: Warteschlange.
//
// Jedes Gerät sendet seine Alarme selbst (packages/alarme.yaml). Meldungen
// kommen hier in eine kleine Warteschlange und werden verschickt, sobald WLAN
// da ist und das Gerät gerade "frei" ist (Pumpe: kein Motor läuft). So geht
// eine Meldung bei kurzem WLAN-Ausfall nicht verloren, und der Versand (der
// die Hauptschleife einige Sekunden aufhält) stört nie einen Pumpenlauf.
//
// Keine sensiblen Inhalte in Meldungen: keine Adressen, Namen oder Schlüssel.

#pragma once

#include "esphome.h"
#include <ctime>
#include <deque>
#include <string>

namespace meldung {

// Priorität wie bei ntfy: 5 dringend, 4 hoch, 3 normal, 2 niedrig, 1 minimal.
static const int DRINGEND = 5;
static const int HOCH = 4;
static const int NORMAL = 3;
static const int NIEDRIG = 2;

static const size_t MAX_WARTEND = 10;  // ältere Meldungen fallen heraus
static const int MAX_VERSUCHE = 3;     // danach wird eine Meldung verworfen

struct Meldung {
  std::string titel;
  std::string text;
  std::string tags;  // ntfy-Tags (Emoji-Kürzel), durch Komma getrennt
  int prio = NORMAL;
  int versuche = 0;
};

inline std::deque<Meldung> warteschlange;
inline std::string geraet;  // Anzeigename des Geräts, z. B. "Dosierpumpe"

// Uhrzeit "HH:MM" anhängen, wenn sie gültig ist (TZ setzt die sntp-Komponente).
inline std::string mit_uhrzeit(const std::string &text) {
  const time_t jetzt = ::time(nullptr);
  struct tm t;
  localtime_r(&jetzt, &t);
  if (t.tm_year + 1900 < 2026) return text;
  char z[12];
  snprintf(z, sizeof(z), " (%02d:%02d)", t.tm_hour, t.tm_min);
  return text + z;
}

// Meldung einreihen. titel ohne Gerätenamen, der kommt automatisch davor.
inline void melden(const std::string &titel, const std::string &text, int prio = NORMAL,
                   const std::string &tags = "") {
  if (warteschlange.size() >= MAX_WARTEND) warteschlange.pop_front();
  Meldung m;
  m.titel = geraet.empty() ? titel : geraet + ": " + titel;
  m.text = mit_uhrzeit(text);
  m.tags = tags;
  m.prio = prio;
  warteschlange.push_back(m);
  ESP_LOGW("meldung", "%s - %s", m.titel.c_str(), m.text.c_str());
}

// Ergebnis des Versands der vordersten Meldung.
inline void gesendet(bool ok, int status) {
  if (warteschlange.empty()) return;
  if (ok) {
    ESP_LOGI("meldung", "Push gesendet (HTTP %d)", status);
    warteschlange.pop_front();
    return;
  }
  Meldung &m = warteschlange.front();
  m.versuche++;
  ESP_LOGW("meldung", "Push fehlgeschlagen (HTTP %d), Versuch %d", status, m.versuche);
  if (m.versuche >= MAX_VERSUCHE) warteschlange.pop_front();
}

}  // namespace meldung
