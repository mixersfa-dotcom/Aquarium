#include "doppelfunk_transport.h"

#ifdef USE_ESP32

#include <lwip/sockets.h>

#include <span>

#include "esphome/components/network/util.h"
#include "esphome/core/hal.h"
#include "esphome/core/log.h"

namespace esphome::doppelweg {

static const char *const TAG = "doppelfunk";
static const uint8_t ALLE[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};
static const uint8_t MAGIC_DATEN[2] = {0x53, 0x45};  // packet_transport, Datenpaket (keine Ping-Anfrage)
static const uint32_t FUNK_SPAETER_MS = 300;

void DoppelfunkTransport::setup() {
  PacketTransport::setup();
  this->parent_->register_receive_handler(this);
  this->parent_->register_broadcast_handler(this);

  this->fd_ = lwip_socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
  sockaddr_in hier{};
  hier.sin_family = AF_INET;
  hier.sin_port = htons(this->port_);
  const int an = 1;
  if (this->fd_ >= 0 && lwip_setsockopt(this->fd_, SOL_SOCKET, SO_BROADCAST, &an, sizeof(an)) == 0 &&
      lwip_bind(this->fd_, reinterpret_cast<sockaddr *>(&hier), sizeof(hier)) == 0 &&
      lwip_fcntl(this->fd_, F_SETFL, O_NONBLOCK) == 0)
    return;
  // Der Direktfunk läuft auch ohne den zweiten Weg weiter.
  ESP_LOGE(TAG, "Weg über das WLAN nicht verfügbar: errno %d", errno);
  this->status_set_error(LOG_STR("Kein UDP"));
  if (this->fd_ >= 0) lwip_close(this->fd_);
  this->fd_ = -1;
}

void DoppelfunkTransport::sende_funk_(const std::vector<uint8_t> &buf) const {
  this->parent_->send(ALLE, buf.data(), buf.size(), [](esp_err_t err) {
    if (err != ESP_OK) ESP_LOGW(TAG, "Senden per Direktfunk fehlgeschlagen: %d", err);
  });
}

bool DoppelfunkTransport::sende_wlan_(const std::vector<uint8_t> &buf, uint32_t adresse) const {
  sockaddr_in ziel{};
  ziel.sin_family = AF_INET;
  ziel.sin_port = htons(this->port_);
  ziel.sin_addr.s_addr = adresse != 0 ? adresse : htonl(INADDR_BROADCAST);
  return lwip_sendto(this->fd_, buf.data(), buf.size(), 0, reinterpret_cast<sockaddr *>(&ziel), sizeof(ziel)) ==
         (ssize_t) buf.size();
}

void DoppelfunkTransport::send_packet(const std::vector<uint8_t> &buf) const {
  if (buf.empty() || buf.size() > ESP_NOW_MAX_DATA_LEN) return;
  const uint32_t jetzt = millis();
  const bool eilig = ::doppelfunk::ist_eilig(jetzt);
  bool gesendet = false;
  if (this->fd_ >= 0 && network::is_connected()) {
    bool an_alle = false;
    for (const auto &p : this->providers_) {
      auto &pfad = ::doppelfunk::partner(p.first);
      if (!pfad.pruefen(jetzt) && !eilig) continue;
      // Direkt adressiert bestätigt der Router jedes Paket, ein Broadcast geht leichter verloren.
      if (pfad.adresse != 0) gesendet |= this->sende_wlan_(buf, pfad.adresse);
      else an_alle = true;
    }
    if (an_alle) gesendet |= this->sende_wlan_(buf, 0);
  }
  if (!gesendet || eilig) {
    this->sende_funk_(buf);
    return;
  }
  // Läuft das WLAN, folgt der Direktfunk etwas später: Kämen seine Pakete früher und
  // lückenhaft an, würde der Rolling Code die fehlenden aus dem WLAN als alt verwerfen.
  if (this->wartend_.size() < 40) this->wartend_.push_back({jetzt, buf});
}

void DoppelfunkTransport::loop() {
  PacketTransport::loop();
  const uint32_t jetzt = millis();
  while (!this->wartend_.empty() && jetzt - this->wartend_.front().seit >= FUNK_SPAETER_MS) {
    this->sende_funk_(this->wartend_.front().daten);
    this->wartend_.pop_front();
  }
  if (this->fd_ < 0) return;
  uint8_t daten[ESP_NOW_MAX_DATA_LEN];
  for (int i = 0; i < 8; i++) {
    sockaddr_in von{};
    socklen_t laenge = sizeof(von);
    const int n = lwip_recvfrom(this->fd_, daten, sizeof(daten), 0, reinterpret_cast<sockaddr *>(&von), &laenge);
    if (n <= 0) break;
    this->empfangen_(daten, n, 0, von.sin_addr.s_addr);
  }
}

void DoppelfunkTransport::empfangen_(const uint8_t *data, size_t size, int rssi, uint32_t adresse) {
  // Kopf: 2 Byte Magic, 1 Byte Länge, Absendername (wie include/funk.h)
  if (data == nullptr || size < 4 || size < 3u + data[2]) return;
  auto it = this->providers_.find(std::string(reinterpret_cast<const char *>(data + 3), data[2]));
  if (it == this->providers_.end()) return;
  const uint32_t jetzt = millis();
  auto &pfad = ::doppelfunk::partner(it->first);
  if (adresse != 0) pfad.wlan_gehoert++;
  else pfad.funk(rssi, jetzt);
  if (data[0] == MAGIC_DATEN[0] && data[1] == MAGIC_DATEN[1] && this->doppelte_.schon_da(data, size)) return;

  const uint32_t vorher[2] = {it->second.last_code[0], it->second.last_code[1]};
  this->process_(std::span<const uint8_t>(data, size));
  // Nur ein angenommenes (entschlüsseltes, neues) Paket darf die Adresse setzen.
  if (adresse != 0 && (vorher[0] != it->second.last_code[0] || vorher[1] != it->second.last_code[1])) {
    pfad.adresse = adresse;
    pfad.adresse_ms = jetzt;
  }
}

bool DoppelfunkTransport::on_receive(const espnow::ESPNowRecvInfo &info, const uint8_t *data, uint16_t size) {
  this->empfangen_(data, size, info.rx_ctrl->rssi, 0);
  return false;
}

bool DoppelfunkTransport::on_broadcast(const espnow::ESPNowRecvInfo &info, const uint8_t *data, uint16_t size) {
  this->empfangen_(data, size, info.rx_ctrl->rssi, 0);
  return false;
}

}  // namespace esphome::doppelweg

#endif
