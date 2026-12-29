"""packet_transport über ESP-NOW und bei schlechtem Empfang zusätzlich über UDP."""

import esphome.codegen as cg
from esphome.components import socket
from esphome.components.espnow import ESPNowComponent
from esphome.components.packet_transport import (
    PacketTransport,
    new_packet_transport,
    transport_schema,
)
import esphome.config_validation as cv
from esphome.const import CONF_PORT
from esphome.cpp_types import PollingComponent

AUTO_LOAD = ["socket"]
DEPENDENCIES = ["espnow", "wifi"]

CONF_ESPNOW_ID = "espnow_id"

DoppelfunkTransport = cg.esphome_ns.namespace("doppelweg").class_(
    "DoppelfunkTransport", PacketTransport, PollingComponent
)

CONFIG_SCHEMA = cv.All(
    transport_schema(DoppelfunkTransport).extend(
        {
            cv.GenerateID(CONF_ESPNOW_ID): cv.use_id(ESPNowComponent),
            cv.Optional(CONF_PORT, default=18612): cv.port,
        }
    ),
    cv.only_on_esp32,
    socket.consume_sockets(1, "doppelfunk", socket.SocketType.UDP),
)


async def to_code(config):
    var, _ = await new_packet_transport(config)
    await cg.register_parented(var, config[CONF_ESPNOW_ID])
    cg.add(var.set_port(config[CONF_PORT]))
