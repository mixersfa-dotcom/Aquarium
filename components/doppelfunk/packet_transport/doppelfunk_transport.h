#pragma once

#include "pfad.h"

#ifdef USE_ESP32

#include <deque>
#include <vector>

#include "esphome/components/espnow/espnow_component.h"
#include "esphome/components/packet_transport/packet_transport.h"
#include "esphome/core/component.h"

// Eigener Name, damit "doppelfunk::" in den Lambdas eindeutig bleibt.
namespace esphome::doppelweg {

class DoppelfunkTransport final : public packet_transport::PacketTransport,
                                  public Parented<espnow::ESPNowComponent>,
                                  public espnow::ESPNowReceivedPacketHandler,
                                  public espnow::ESPNowBroadcastHandler {
 public:
  void setup() override;
  void loop() override;
  float get_setup_priority() const override { return setup_priority::AFTER_WIFI; }
  void set_port(uint16_t port) { this->port_ = port; }

  bool on_receive(const espnow::ESPNowRecvInfo &info, const uint8_t *data, uint16_t size) override;
  bool on_broadcast(const espnow::ESPNowRecvInfo &info, const uint8_t *data, uint16_t size) override;

 protected:
  void send_packet(const std::vector<uint8_t> &buf) const override;
  size_t get_max_packet_size() override { return ESP_NOW_MAX_DATA_LEN; }
  bool should_send() override { return !this->parent_->is_failed(); }

  void sende_funk_(const std::vector<uint8_t> &buf) const;
  bool sende_wlan_(const std::vector<uint8_t> &buf, uint32_t adresse) const;
  // Paket prüfen und verarbeiten. adresse 0 = kam per Direktfunk.
  void empfangen_(const uint8_t *data, size_t size, int rssi, uint32_t adresse);

  struct Wartend {
    uint32_t seit;
    std::vector<uint8_t> daten;
  };
  mutable std::deque<Wartend> wartend_;
  ::doppelfunk::Doppelte doppelte_;
  int fd_{-1};
  uint16_t port_{};
};

}  // namespace esphome::doppelweg

#endif
