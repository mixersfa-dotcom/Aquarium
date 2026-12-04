// Automatisches Koppeln der Geräte über ESP-NOW.
//
// ESP-NOW nimmt nur Pakete von bekannten Geräten (Peers) an. Damit beim
// Nachbau keine MAC-Adressen eingetragen werden müssen, lernt jedes Gerät
// seine Partner selbst: Kommt ein Paket von einem unbekannten Gerät, wird der
// Absendername aus dem (unverschlüsselten) Kopf des packet_transport-Pakets
// gelesen. Ist es ein erwarteter Partner (z. B. "aquarium-dosierpumpe"),
// wird seine MAC als Peer eingetragen.
//
// Sicherheit: Der Name im Kopf ist nicht geschützt. Ein fremdes Gerät könnte
// sich also als Partner eintragen lassen. Es kann trotzdem nichts bewirken,
// weil die Daten verschlüsselt sind (espnow_schluessel) und Rolling Code und
// Ping-Pong wiederholte oder gefälschte Pakete verwerfen. Fremde Geräte mit
// anderem Namen werden gar nicht eingetragen und füllen die Peer-Liste nicht.

#pragma once

#include "esphome.h"
#include <string>

namespace kopplung {

static const uint16_t MAGIC_DATEN = 0x4553;  // packet_transport, Datenpaket
static const uint16_t MAGIC_PING = 0x5048;   // packet_transport, Ping-Anfrage

// Gelernte MAC-Adresse des Partners (0 = noch nicht gefunden). Nur zur Anzeige.
inline uint64_t partner_mac = 0;

// Absendername aus dem Paketkopf lesen: 2 Byte Magic, 1 Byte Länge, Name.
inline bool absender(const uint8_t *daten, uint16_t laenge, std::string &name) {
  if (daten == nullptr || laenge < 4) return false;
  const uint16_t magic = daten[0] | (daten[1] << 8);
  if (magic != MAGIC_DATEN && magic != MAGIC_PING) return false;
  const uint8_t n = daten[2];
  if (n == 0 || 3 + n > laenge) return false;
  name.assign(reinterpret_cast<const char *>(daten + 3), n);
  return true;
}

inline uint64_t mac_zahl(const uint8_t *mac) {
  uint64_t v = 0;
  for (int i = 0; i < 6; i++) v = (v << 8) | mac[i];
  return v;
}

inline std::string mac_text(uint64_t v) {
  if (v == 0) return "";
  char t[18];
  snprintf(t, sizeof(t), "%02X:%02X:%02X:%02X:%02X:%02X", (unsigned) (v >> 40) & 0xFF, (unsigned) (v >> 32) & 0xFF,
           (unsigned) (v >> 24) & 0xFF, (unsigned) (v >> 16) & 0xFF, (unsigned) (v >> 8) & 0xFF, (unsigned) v & 0xFF);
  return t;
}

// Zweiter Partner des Displays: die Lichtsteuerung. Nur zur Anzeige.
inline uint64_t licht_mac = 0;

// Zweiter Partner der Lichtsteuerung: die Dosierpumpe (holt sich dort die
// Licht-an-Zeit). Nur zur Anzeige.
inline uint64_t pumpe_mac = 0;

// Unbekanntes Gerät: eintragen, wenn es der erwartete Partner ist.
// "ziel" nimmt die MAC zur Anzeige auf. Hat ein Gerät mehrere Partner
// (das Display), wird die Funktion einmal pro Partner aufgerufen.
inline void unbekannt(esphome::espnow::ESPNowComponent *funk, const uint8_t *mac, const uint8_t *daten,
                      uint16_t laenge, const char *erwartet, uint64_t &ziel) {
  std::string name;
  if (!absender(daten, laenge, name) || name != erwartet) return;
  if (funk->add_peer(mac) == ESP_OK) {
    ziel = mac_zahl(mac);
    ESP_LOGI("funk", "Partner '%s' gefunden und gekoppelt: %s", erwartet, mac_text(ziel).c_str());
  }
}

inline void unbekannt(esphome::espnow::ESPNowComponent *funk, const uint8_t *mac, const uint8_t *daten,
                      uint16_t laenge, const char *erwartet) {
  unbekannt(funk, mac, daten, laenge, erwartet, partner_mac);
}

}  // namespace kopplung
