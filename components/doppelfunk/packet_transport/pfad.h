// Wahl des Übertragungswegs zwischen den Geräten: ESP-NOW (Direktfunk) bei gutem
// Empfang, sonst zusätzlich UDP über das Heimnetz. Über beide Wege gehen dieselben
// verschlüsselten Pakete, der Empfänger nimmt jedes nur einmal an.
// Ohne ESP-Abhängigkeiten, damit test/logik_test.cpp die Umschaltung prüfen kann.

#pragma once

#include <cstdint>
#include <map>
#include <string>

namespace doppelfunk {

static const float GUT_DBM = -75.0f;            // wie Stufe "gut" in include/empfang.h
static const uint32_t FUNK_STILLE_MS = 15000;   // so lange ohne Direktfunk-Paket: Funk ist weg
static const uint32_t ZURUECK_MS = 60000;       // so lange muss der Funk gut sein, bevor das WLAN wegfällt
static const uint32_t ADRESSE_MS = 60000;       // so lange gilt die gelernte Netzwerkadresse

struct Pfad {
  bool wlan = true;           // Pakete an diesen Partner gehen (auch) über das WLAN
  float dbm = 0;              // geglätteter Funkpegel, gültig wenn funk_da
  bool funk_da = false;
  uint32_t funk_ms = 0;       // letztes Paket per Direktfunk
  bool gut = false;
  uint32_t gut_ms = 0;        // Funk ist gut seit
  uint32_t adresse = 0;       // IPv4 des Partners, 0 = unbekannt (dann Broadcast)
  uint32_t adresse_ms = 0;
  uint32_t wlan_gehoert = 0;  // Anzahl Pakete über das WLAN, auch verworfene (Funkwache)

  void funk(float rssi, uint32_t jetzt) {
    if (!funk_da || jetzt - funk_ms > FUNK_STILLE_MS) dbm = rssi;
    else dbm += 0.2f * (rssi - dbm);
    funk_da = true;
    funk_ms = jetzt;
  }

  bool pruefen(uint32_t jetzt) {
    if (funk_da && jetzt - funk_ms > FUNK_STILLE_MS) funk_da = false;
    if (adresse != 0 && jetzt - adresse_ms > ADRESSE_MS) adresse = 0;
    const bool g = funk_da && dbm >= GUT_DBM;
    if (g && !gut) gut_ms = jetzt;
    gut = g;
    if (!gut) wlan = true;
    else if (jetzt - gut_ms >= ZURUECK_MS) wlan = false;
    return wlan;
  }
};

inline Pfad &partner(const std::string &name) {
  static std::map<std::string, Pfad> alle;
  return alle[name];
}

// Dasselbe Paket kommt über beide Wege: nur das erste zählt. Der Rolling Code
// macht jedes Datenpaket einmalig, deshalb reicht der Vergleich der Rohdaten.
struct Doppelte {
  uint32_t ring[32] = {};
  uint8_t n = 0;
  bool schon_da(const uint8_t *d, size_t len) {
    uint32_t h = 2166136261u;
    for (size_t i = 0; i < len; i++) h = (h ^ d[i]) * 16777619u;
    for (uint32_t r : ring)
      if (r == h) return true;
    ring[n++ % 32] = h;
    return false;
  }
};

// Not-Aus und Freigabe: 2 s lang sofort über beide Wege, egal wie gut der Funk ist.
inline bool eilig = false;
inline uint32_t eilig_ms = 0;
inline void beide_wege(uint32_t jetzt) { eilig = true; eilig_ms = jetzt; }
inline bool ist_eilig(uint32_t jetzt) {
  if (eilig && jetzt - eilig_ms > 2000) eilig = false;
  return eilig;
}

}  // namespace doppelfunk
