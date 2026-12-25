// Display im Heimnetz finden: über den Namen aquarium-display, einmal als
// .local (mDNS) und einmal als .fritz.box (Namensdienst der FritzBox).

import 'dart:io';

import 'package:multicast_dns/multicast_dns.dart';

const displayName = 'aquarium-display.local';
const _routerName = 'aquarium-display.fritz.box';

/// Alle Adressen unter den bekannten Namen, an denen ein Web-Server antwortet.
/// Nach einem Gerätetausch kennt der Router oft auch noch die alte Adresse.
Future<List<String>> displaySuchen() async {
  final gefunden = (await Future.wait([_namen(displayName), _namen(_routerName), _mdns()])).expand((a) => a).toSet();
  final antwortet = await Future.wait(gefunden.map(_antwortet));
  return [
    for (final (i, a) in gefunden.indexed)
      if (antwortet[i]) a,
  ];
}

Future<List<String>> _namen(String name) async {
  try {
    final r = await InternetAddress.lookup(name, type: InternetAddressType.IPv4).timeout(const Duration(seconds: 3));
    return [for (final a in r) a.address];
  } catch (_) {
    return const [];
  }
}

/// Selbst per mDNS fragen, nicht jedes Android löst .local auf.
Future<List<String>> _mdns() async {
  final erg = <String>[];
  final client = MDnsClient();
  try {
    await client.start();
    await for (final IPAddressResourceRecord rec
        in client
            .lookup<IPAddressResourceRecord>(ResourceRecordQuery.addressIPv4(displayName))
            .timeout(const Duration(seconds: 3), onTimeout: (s) => s.close())) {
      erg.add(rec.address.address);
    }
  } catch (_) {
  } finally {
    client.stop();
  }
  return erg;
}

Future<bool> _antwortet(String ip) async {
  try {
    (await Socket.connect(ip, 80, timeout: const Duration(seconds: 2))).destroy();
    return true;
  } catch (_) {
    return false;
  }
}
