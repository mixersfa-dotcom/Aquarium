// Display im Heimnetz finden: zuerst über den Namen aquarium-display.local
// (mDNS), sonst gibt der Nutzer die Adresse von Hand ein.

import 'dart:io';

import 'package:multicast_dns/multicast_dns.dart';

const displayName = 'aquarium-display.local';

/// Liefert die IP-Adresse des Displays oder null.
Future<String?> displaySuchen() async {
  // 1. Viele Android-Versionen lösen .local selbst auf.
  try {
    final r = await InternetAddress.lookup(displayName).timeout(const Duration(seconds: 3));
    final v4 = r.where((a) => a.type == InternetAddressType.IPv4);
    if (v4.isNotEmpty) return v4.first.address;
  } catch (_) {}

  // 2. Selbst per mDNS fragen.
  final client = MDnsClient();
  try {
    await client.start();
    await for (final IPAddressResourceRecord rec
        in client
            .lookup<IPAddressResourceRecord>(ResourceRecordQuery.addressIPv4(displayName))
            .timeout(const Duration(seconds: 5), onTimeout: (s) => s.close())) {
      return rec.address.address;
    }
  } catch (_) {
  } finally {
    client.stop();
  }
  return null;
}
