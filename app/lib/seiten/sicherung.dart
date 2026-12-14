// Sicherung und Wiederherstellung der Einstellungen als Text (JSON) über die
// Zwischenablage. Ohne Kalibrierwerte (die gehören zur Pumpe und ihrem Schlauch).
//
// Zurückgeschrieben werden nur Dinge ohne Sicherheitsbezug, über die normalen
// Wege der App: Licht-Maxima, Kanalnamen und -farben, Tageslicht, Gewitter,
// Lösungsnamen und Wetterort. Die Dosiermengen stehen nur zum Nachlesen in der
// Sicherung und werden bewusst NICHT geschrieben: Eine alte Tagesmenge könnte
// sonst unbemerkt die Obergrenze anheben. Sie werden im Assistenten neu eingegeben.

import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../stil.dart';
import '../verbindung.dart';
import 'hilfen.dart';

Map<String, dynamic> sicherungErstellen(Verbindung v) {
  final l = v.licht, p = v.pumpe;
  final lk = (l['k'] as List?) ?? const [];
  final pk = (p['k'] as List?) ?? const [];
  return {
    'art': 'aquarium-sicherung',
    'version': 1,
    'erstellt': DateTime.now().toIso8601String(),
    'wetterort': v.text('Wetterort'),
    'licht': [
      for (var i = 0; i < 11; i++)
        {
          'name': v.text('Licht Kanal ${i + 1} Name'),
          'farbe': v.text('Licht Kanal ${i + 1} Farbe'),
          'max': i < lk.length ? zahl((lk[i] as Map)['max']) : null,
        },
    ],
    'tageslicht': {for (final n in ['verlauf', 'fest_an', 'fest_aus', 'rampe', 'dimm', 'versatz']) n: zahl(l[n])},
    'gewitter': {for (final n in ['gw_an', 'gw_dunkel', 'gw_staerke', 'gw_pro_h', 'gw_kanaele']) n: zahl(l[n])},
    // Nur zum Nachlesen, wird nicht zurückgeschrieben (siehe oben)
    'dosierung': [
      for (var i = 0; i < pk.length && i < 4; i++)
        {
          'loesung': v.text('Kanal ${i + 1} Lösung'),
          for (final n in ['menge', 'max', 'erste', 'letzte', 'vorlauf', 'tempo']) n: zahl((pk[i] as Map)[n]),
        },
    ],
  };
}

Future<void> sicherungWiederherstellen(Verbindung v, Map<String, dynamic> s) async {
  if (s['art'] != 'aquarium-sicherung') throw const FormatException('Keine Sicherung dieser App');
  final ort = s['wetterort'];
  if (ort is String && ort.isNotEmpty && ort != v.text('Wetterort')) {
    await v.textSetzen('Wetterort', ort);
    await v.taste('App Wetterort suchen');
  }
  final licht = (s['licht'] as List?) ?? const [];
  for (var i = 0; i < licht.length && i < 11; i++) {
    final k = licht[i] as Map<String, dynamic>;
    if (k['name'] is String) await v.textSetzen('Licht Kanal ${i + 1} Name', k['name'] as String);
    if (k['farbe'] is String && (k['farbe'] as String).isNotEmpty) {
      await v.auswahl('Licht Kanal ${i + 1} Farbe', k['farbe'] as String);
    }
    final m = zahl(k['max']);
    if (m != null) {
      await v.zahlSetzen('App Lichtkanal', i + 1);
      await v.zahlSetzen('App Lichtmaximum', m.round().clamp(0, 100));
      await v.taste('App Lichtkanal senden');
    }
  }
  final t = s['tageslicht'] as Map<String, dynamic>?;
  if (t != null && t.values.every((x) => x is num)) {
    await v.zahlSetzen('App Tagesverlauf', zahl(t['verlauf'])!.round());
    await v.zahlSetzen('App Licht-an', zahl(t['fest_an'])!.round());
    await v.zahlSetzen('App Licht-aus', zahl(t['fest_aus'])!.round());
    await v.zahlSetzen('App Dauer Auf- und Untergang', zahl(t['rampe'])!.round());
    await v.zahlSetzen('App Wolken dimmen', zahl(t['dimm'])!.round());
    await v.zahlSetzen('App Zeitverschiebung', zahl(t['versatz'])!.round());
    await v.taste('App Tageslicht senden');
  }
  final g = s['gewitter'] as Map<String, dynamic>?;
  if (g != null && g.values.every((x) => x is num)) {
    await v.zahlSetzen('App Gewitter an', zahl(g['gw_an'])!.round());
    await v.zahlSetzen('App Gewitter dunkler', zahl(g['gw_dunkel'])!.round());
    await v.zahlSetzen('App Blitzstaerke', zahl(g['gw_staerke'])!.round());
    await v.zahlSetzen('App Blitze pro Stunde', zahl(g['gw_pro_h'])!.round());
    await v.zahlSetzen('App Blitz-Kanaele', zahl(g['gw_kanaele'])!.round());
    await v.taste('App Gewitter senden');
  }
  final d = (s['dosierung'] as List?) ?? const [];
  for (var i = 0; i < d.length && i < 4; i++) {
    final n = (d[i] as Map)['loesung'];
    if (n is String && n.isNotEmpty) await v.textSetzen('Kanal ${i + 1} Lösung', n);
  }
}

/// Text der Dosiermengen aus der Sicherung, zum Neu-Eingeben im Assistenten.
String dosierText(Map<String, dynamic> s) {
  final d = (s['dosierung'] as List?) ?? const [];
  return [
    for (var i = 0; i < d.length; i++)
      'Kanal ${i + 1} ${(d[i] as Map)['loesung'] ?? ''}: ${zt((d[i] as Map)['menge'], 2)} ml/Tag, '
          'Obergrenze ${zt((d[i] as Map)['max'], 1)} ml',
  ].join('\n');
}

class SicherungKarte extends StatelessWidget {
  const SicherungKarte({super.key, required this.v});
  final Verbindung v;

  Future<void> _kopieren(BuildContext context) async {
    final text = const JsonEncoder.withIndent(' ').convert(sicherungErstellen(v));
    await Clipboard.setData(ClipboardData(text: text));
    if (context.mounted) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
        content: Text('Sicherung in die Zwischenablage kopiert. In eine Notiz oder Mail einfügen und aufheben.'),
      ));
    }
  }

  Future<void> _einlesen(BuildContext context) async {
    final feld = TextEditingController(text: (await Clipboard.getData('text/plain'))?.text ?? '');
    if (!context.mounted) return;
    final ok = await showDialog<bool>(
      context: context,
      builder: (c) => AlertDialog(
        title: const Text('Sicherung einspielen'),
        content: SizedBox(
          width: 400,
          child: TextField(
            controller: feld,
            maxLines: 8,
            style: const TextStyle(fontSize: 14),
            decoration: const InputDecoration(labelText: 'Text der Sicherung'),
          ),
        ),
        actionsAlignment: MainAxisAlignment.spaceBetween,
        actions: [
          OutlinedButton(onPressed: () => Navigator.pop(c, false), child: const Text('Abbrechen')),
          FilledButton(onPressed: () => Navigator.pop(c, true), child: const Text('Einspielen')),
        ],
      ),
    );
    if (ok != true || !context.mounted) return;
    Map<String, dynamic> s;
    try {
      s = jsonDecode(feld.text) as Map<String, dynamic>;
      if (s['art'] != 'aquarium-sicherung') throw const FormatException();
    } catch (_) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Das ist keine Sicherung dieser App.')));
      return;
    }
    final fertig = await ausfuehren(context, () => sicherungWiederherstellen(v, s), erfolg: 'Einstellungen eingespielt');
    if (!fertig || !context.mounted) return;
    final dosis = dosierText(s);
    if (dosis.isEmpty) return;
    await showDialog<void>(
      context: context,
      builder: (c) => AlertDialog(
        title: const Text('Dosierung bitte selbst prüfen'),
        content: Text('Die Dosiermengen werden aus Sicherheitsgründen nicht zurückgeschrieben. '
            'Stand in der Sicherung:\n\n$dosis', style: klein),
        actions: [FilledButton(onPressed: () => Navigator.pop(c), child: const Text('Verstanden'))],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Karte(
      titel: 'Sicherung',
      kinder: [
        const Text('Licht, Tageslicht, Gewitter, Namen und Wetterort als Text sichern. '
            'Ohne Kalibrierwerte. Dosiermengen nur zum Nachlesen.', style: klein),
        const SizedBox(height: 8),
        Row(
          children: [
            Expanded(child: OutlinedButton(onPressed: () => _kopieren(context), child: const Text('Kopieren'))),
            const SizedBox(width: 8),
            Expanded(
              child: OutlinedButton(
                onPressed: v.verbunden ? () => _einlesen(context) : null,
                child: const Text('Einspielen'),
              ),
            ),
          ],
        ),
      ],
    );
  }
}
