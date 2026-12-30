// Minimaler Ersatz für ESPHome, damit include/dosierung.h auf dem PC baut (nur für test/).
#pragma once
#define NOMINMAX
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#define ESP_LOGI(...)
#define ESP_LOGW(...)
#define ESP_LOGE(...)
#define ESP_LOGD(...)
namespace esphome {
inline uint32_t zeit_ms = 1;
inline uint32_t millis() { return zeit_ms; }
inline void delay(uint32_t) {}
struct ESPTime { int year = 0; bool is_valid() const { return true; } };
namespace stepper { struct Stepper { int32_t current_position = 0, target_position = 0; void set_target(int32_t z) { target_position = z; } }; }
namespace switch_ { struct Switch { bool state = false; void turn_off() { state = false; } }; }
namespace number { struct Number { float state = 0; }; }
namespace datetime { struct TimeEntity { int hour = 0, minute = 0; }; }
namespace select { struct Select { std::optional<size_t> active_index() const { return 2; } }; }
namespace uart { struct UARTComponent { int available() { return 0; } bool read_byte(uint8_t *) { return false; } void write_array(const uint8_t *, size_t) {} void flush() {} }; }
}  // namespace esphome
