// Push-Meldungen über ntfy und Telegram: je Dienst eine Warteschlange, damit
// der Ausfall des einen den anderen nicht aufhält.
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

struct Dienst {
  const char *name;
  std::deque<Meldung> q;
  uint32_t seit = 0;  // laufende Sendung, 0 = keine

  // Nächste Sendung beginnen. Solange eine läuft (höchstens 30 s), keine zweite:
  // sonst käme die Meldung doppelt an und die folgende ginge verloren.
  bool beginnen() {
    const uint32_t jetzt = esphome::millis();
    if (seit != 0 && jetzt - seit < 30000) return false;
    seit = jetzt == 0 ? 1 : jetzt;
    return true;
  }
};

inline Dienst ntfy{"ntfy"};
inline Dienst telegram{"Telegram"};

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

// Meldung einreihen. titel ohne Gerätenamen, den setzt der Versand davor
// (packages/alarme.yaml, Substitution alarm_name).
inline void melden(const std::string &titel, const std::string &text, int prio = NORMAL,
                   const std::string &tags = "") {
  Meldung m;
  m.titel = titel;
  m.text = mit_uhrzeit(text);
  m.tags = tags;
  m.prio = prio;
  for (auto *d : {&ntfy, &telegram}) {
    if (d->q.size() >= MAX_WARTEND) d->q.pop_front();
    d->q.push_back(m);
  }
  ESP_LOGW("meldung", "%s - %s", m.titel.c_str(), m.text.c_str());
}

// Ergebnis des Versands der vordersten Meldung.
inline void gesendet(Dienst &d, bool ok, int status) {
  d.seit = 0;
  if (d.q.empty()) return;
  if (ok) {
    ESP_LOGI("meldung", "Push über %s gesendet (HTTP %d)", d.name, status);
    d.q.pop_front();
    return;
  }
  Meldung &m = d.q.front();
  m.versuche++;
  ESP_LOGW("meldung", "Push über %s fehlgeschlagen (HTTP %d), Versuch %d", d.name, status, m.versuche);
  if (m.versuche >= MAX_VERSUCHE) d.q.pop_front();
}

}  // namespace meldung
