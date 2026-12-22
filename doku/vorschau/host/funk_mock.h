#pragma once
#include "esphome.h"
#include <string>
#include <cstdlib>
// Zufallszahl des ESP32 (Gewitter), auf dem PC nachgebildet
inline uint32_t esp_random() { return ((uint32_t) rand() << 16) ^ (uint32_t) rand(); }
namespace kopplung {
inline uint64_t partner_mac = 0x246F28A1B2C3ULL;
inline uint64_t licht_mac = 0x246F28D4E5F6ULL;
inline std::string mac_text(uint64_t m) {
  if (m == 0) return "unbekannt";
  char t[20];
  snprintf(t, sizeof(t), "%02X:%02X:%02X:%02X:%02X:%02X", (unsigned) (m >> 40) & 255, (unsigned) (m >> 32) & 255,
           (unsigned) (m >> 24) & 255, (unsigned) (m >> 16) & 255, (unsigned) (m >> 8) & 255, (unsigned) m & 255);
  return t;
}
}  // namespace kopplung
