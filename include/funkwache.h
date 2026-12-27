// Funkwache (Pumpe und Lichtsteuerung) und Befehlsbestätigung (Displays).
//
// Anlass (2026-12-27): War kurz ein zweites Display gleichen Namens mit höherem
// Rolling Code am Strom, verwirft packet_transport danach jedes Paket des
// richtigen Displays, bis das Gerät neu startet. "verbunden" blieb dabei stehen.

#pragma once

#include <cmath>
#include <cstdint>

namespace funkwache {

static const uint32_t STILLE_MS = 15000;           // so lange gilt das Display als "zu hören"
static const uint32_t GRENZE_MS = 120000;          // gehört, aber nichts angenommen
static const uint32_t PAUSE_MS = 6 * 3600 * 1000;  // half der Neustart nicht: frühestens dann der nächste
static const uint32_t BEWAEHRT_MS = 3600 * 1000;   // läuft so lange gut: der nächste Neustart ist wieder frei

enum Aktion { NICHTS, NEUSTART, MELDEN };

struct Wache {
  bool gestoert = false;   // Display zu hören, seit "seit" nichts angenommen
  bool gemeldet = false;
  uint32_t seit = 0, gehoert_ms = 0;

  void gehoert(uint32_t jetzt) {
    if (!gestoert) seit = jetzt;
    gestoert = true;
    gehoert_ms = jetzt;
  }
  void angenommen() { gestoert = gemeldet = false; }

  // schon_neu liegt im Flash: Der letzte Neustart war wegen dieser Störung.
  Aktion pruefen(uint32_t jetzt, bool frei, bool &schon_neu) {
    if (gestoert && jetzt - gehoert_ms > STILLE_MS) gestoert = false;  // Display ist aus
    if (!gestoert) {
      if (jetzt > BEWAEHRT_MS) schon_neu = false;
      return NICHTS;
    }
    const uint32_t dauer = jetzt - seit;
    if (dauer < GRENZE_MS) return NICHTS;
    if (schon_neu && dauer < PAUSE_MS) {
      if (gemeldet) return NICHTS;
      gemeldet = true;
      return MELDEN;
    }
    if (!frei) return NICHTS;
    schon_neu = true;
    return NEUSTART;
  }
};

inline Wache wache;

// Display: Ein Befehl ist ein Zähler. Bestätigt ist er, wenn die Pumpe genau
// diesen Zählerstand als gesehen zurückmeldet.
struct Befehl {
  float soll = NAN;
  uint32_t seit = 0;
  void gesendet(float zaehler, uint32_t jetzt) { soll = zaehler; seit = jetzt; }
  bool fehlt(float gemeldet, uint32_t jetzt) {
    if (std::isnan(soll)) return false;
    if (gemeldet == soll) { soll = NAN; return false; }
    return jetzt - seit > 10000;
  }
};

inline Befehl b_einrichten, b_notaus, b_freigabe, b_urlaub;
inline bool befehl_fehlt = false;   // für Anzeige und App
inline bool notaus_fehlt = false;

}  // namespace funkwache
