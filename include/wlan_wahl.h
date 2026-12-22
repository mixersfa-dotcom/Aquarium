// WLAN am Display wählen (Ersteinrichtung), für beide Touch-Displays.
//
// Ablauf: suchen() -> liste() -> verbinden(Netz, Passwort) -> tick() jede Sekunde.
// Das neue WLAN wird im Flash gespeichert (gleicher Platz wie beim Notfall-
// Zugangspunkt von ESPHome). Klappt es nicht, kommt das bisherige WLAN zurück.
// Es gilt nur für dieses Display. Nach dem Aufspielen einer geänderten Firmware
// gelten wieder die Zugangsdaten aus secrets.yaml.
//
// Das Passwort wird nie ins Log geschrieben.

#pragma once

#include "esphome.h"
#include <algorithm>
#include <string>
#include <vector>

namespace wlan_wahl {

struct Netz {
  std::string name;
  int staerke;   // dBm
  bool offen;    // ohne Passwort
};

enum Zustand : uint8_t { RUHE, SUCHT, VERBINDET, GEKLAPPT, FEHLGESCHLAGEN };
inline Zustand zustand = RUHE;
inline uint32_t seit = 0;
inline std::string gewaehlt;          // angetipptes Netz
inline bool gewaehlt_offen = false;
inline std::vector<Netz> netze;       // Ergebnis der letzten Suche, stärkstes zuerst
static const size_t NETZE_MAX = 7;
static const uint32_t SUCHE_MS = 15000;
static const uint32_t VERBINDEN_MS = 30000;

// Netz merken: gleiche Namen (mehrere Zugangspunkte) nur einmal, mit dem besten Signal.
inline void merken(std::vector<Netz> &l, const std::string &name, int staerke, bool offen) {
  if (name.empty()) return;
  for (auto &n : l)
    if (n.name == name) {
      n.staerke = std::max(n.staerke, staerke);
      return;
    }
  l.push_back({name, staerke, offen});
}
inline void ordnen(std::vector<Netz> &l) {
  std::sort(l.begin(), l.end(), [](const Netz &a, const Netz &b) { return a.staerke > b.staerke; });
  if (l.size() > NETZE_MAX) l.resize(NETZE_MAX);
}

// Passwort prüfen (WPA: 8 bis 63 Zeichen; offenes Netz: keins).
inline bool passwort_ok(const std::string &pw, bool offen) {
  return (offen && pw.empty()) || (pw.size() >= 8 && pw.size() <= 63);
}

#ifdef USE_WIFI

inline esphome::wifi::WiFiAP alt;

inline bool verbunden() { return esphome::wifi::global_wifi_component->is_connected(); }
inline std::string name() {
  if (!verbunden()) return "";
  char t[esphome::wifi::SSID_BUFFER_SIZE];
  return esphome::wifi::global_wifi_component->wifi_ssid_to(t);
}

inline void suchen() {
  auto *w = esphome::wifi::global_wifi_component;
  netze.clear();
  zustand = SUCHT;
  seit = millis();
  // Sonst behält ESPHome nur die Netze, die es schon kennt.
  w->set_keep_scan_results(true);
  // Ohne Verbindung sucht ESPHome schon von selbst immer wieder.
  if (w->is_connected()) w->start_scanning();
}

inline void verbinden(const std::string &ssid, const std::string &pw) {
  auto *w = esphome::wifi::global_wifi_component;
  alt = w->get_sta();
  ESP_LOGW("wlan", "Neues WLAN wird probiert: '%s'", ssid.c_str());
  w->disable();
  w->save_wifi_sta(ssid, pw);
  w->enable();
  gewaehlt = ssid;
  zustand = VERBINDET;
  seit = millis();
}

// Jede Sekunde aufrufen, solange die Einrichtung offen ist.
inline void tick() {
  auto *w = esphome::wifi::global_wifi_component;
  if (zustand == SUCHT) {
    std::vector<Netz> l;
    for (const auto &r : w->get_scan_result())
      if (!r.get_is_hidden()) merken(l, r.get_ssid().str(), r.get_rssi(), !r.get_with_auth());
    ordnen(l);
    // Direkt nach dem Start stehen hier noch die alten Ergebnisse: 3 s warten
    if (millis() - seit > 3000 && !l.empty()) {
      netze = l;
      zustand = RUHE;
    } else if (millis() - seit > SUCHE_MS) {
      zustand = RUHE;
    }
  } else if (zustand == VERBINDET) {
    if (verbunden() && name() == gewaehlt) {
      ESP_LOGW("wlan", "Mit '%s' verbunden, gespeichert", gewaehlt.c_str());
      zustand = GEKLAPPT;
      seit = millis();
    } else if (millis() - seit > VERBINDEN_MS) {
      ESP_LOGW("wlan", "'%s' nicht erreicht oder Passwort falsch", gewaehlt.c_str());
      // Bisheriges WLAN zurückholen (nur wenn es eins gab)
      if (!alt.get_ssid().empty()) {
        w->disable();
        w->save_wifi_sta(alt.get_ssid().str(), alt.get_password().str());
        w->enable();
      }
      zustand = FEHLGESCHLAGEN;
      seit = millis();
    }
  }
}

#else  // Vorschau auf dem PC (kein WLAN): Beispielnetze

inline bool vorschau_verbunden = false;
inline bool verbunden() { return vorschau_verbunden; }
inline std::string name() { return vorschau_verbunden ? "Zuhause" : ""; }
inline void suchen() { zustand = SUCHT; seit = millis(); }
inline void verbinden(const std::string &ssid, const std::string &pw) { gewaehlt = ssid; zustand = VERBINDET; seit = millis(); }
inline void tick() {
  if (zustand == SUCHT) {
    netze.clear();
    merken(netze, "Zuhause", -52, false);
    merken(netze, "Zuhause", -70, false);
    merken(netze, "Nachbar 2,4 GHz", -74, false);
    merken(netze, "Gastzugang mit langem Namen", -61, true);
    ordnen(netze);
    zustand = RUHE;
  }
}

#endif

}  // namespace wlan_wahl
