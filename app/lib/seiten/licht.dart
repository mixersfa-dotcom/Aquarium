// Licht: Wetterort und Maximum je Kanal.

import 'package:flutter/material.dart';

import '../verbindung.dart';
import 'hilfen.dart';

class LichtSeite extends StatefulWidget {
  const LichtSeite({super.key, required this.v});
  final Verbindung v;

  @override
  State<LichtSeite> createState() => _LichtSeiteState();
}

class _LichtSeiteState extends State<LichtSeite> {
  final _ort = TextEditingController();
  Verbindung get v => widget.v;

  @override
  void initState() {
    super.initState();
    _ort.text = v.text('Wetterort');
  }

  Future<void> _ortSuchen() async {
    final ort = _ort.text.trim();
    if (ort.isEmpty) return;
    await ausfuehren(context, () async {
      await v.textSetzen('Wetterort', ort);
      await v.taste('App Wetterort suchen');
    }, erfolg: 'Display sucht „$ort“');
  }

  Future<void> _kanal(int i, String name, double max) async {
    var wert = max.clamp(0, 100).toDouble();
    final ok = await showDialog<bool>(
      context: context,
      builder: (c) => StatefulBuilder(
        builder: (c, setze) => AlertDialog(
          title: Text('$name: Maximum'),
          content: Column(mainAxisSize: MainAxisSize.min, children: [
            Text('${wert.round()} %', style: const TextStyle(fontSize: 28)),
            Slider(value: wert, min: 0, max: 100, divisions: 100, onChanged: (w) => setze(() => wert = w)),
            const Text('Höchste Helligkeit des Kanals im Tagesverlauf.', style: TextStyle(color: Colors.white70)),
          ]),
          actionsAlignment: MainAxisAlignment.spaceBetween,
          actions: [
            OutlinedButton(onPressed: () => Navigator.pop(c, false), child: const Text('Abbrechen')),
            FilledButton(onPressed: () => Navigator.pop(c, true), child: const Text('Übernehmen')),
          ],
        ),
      ),
    );
    if (ok != true || !mounted) return;
    await ausfuehren(context, () async {
      await v.zahlSetzen('App Lichtkanal', i + 1);
      await v.zahlSetzen('App Lichtmaximum', wert.round());
      await v.taste('App Lichtkanal senden');
    }, erfolg: '$name: Maximum ${wert.round()} % gesendet');
  }

  @override
  Widget build(BuildContext context) {
    final l = v.licht;
    final kanaele = (l['k'] as List?) ?? const [];
    final gefunden = v.text('Wetterort gefunden');
    return ListView(padding: const EdgeInsets.all(8), children: [
      Karte(titel: 'Wetter', kinder: [
        Row(children: [
          Expanded(
            child: TextField(
              controller: _ort,
              decoration: const InputDecoration(labelText: 'Wetterort', border: OutlineInputBorder()),
              onSubmitted: (_) => _ortSuchen(),
            ),
          ),
          const SizedBox(width: 8),
          FilledButton(onPressed: v.verbunden ? _ortSuchen : null, child: const Text('Suchen')),
        ]),
        if (gefunden.isNotEmpty)
          Padding(padding: const EdgeInsets.only(top: 8), child: Text(gefunden)),
        const SizedBox(height: 8),
        Zustand(
          text: l['wetter_ok'] == true
              ? 'Bewölkung ${zt(l['wolken'], 0)} %, Tageslicht ${zt(l['tageslicht'], 0)} %'
              : 'Keine Wetterdaten (Standard-Tagesverlauf)',
          ok: l['wetter_ok'] as bool?,
        ),
        if (zahl(l['mond_alter']) != null && zahl(l['mond_alter'])! >= 0)
          Text('Mond: ${zt(l['mond'], 0)} % beleuchtet, ${zt(l['mond_alter'], 0)} Tage seit Neumond',
              style: const TextStyle(color: Colors.white70)),
      ]),
      Karte(titel: 'Kanäle', kinder: [
        if (kanaele.isEmpty) const Text('Noch keine Werte von der Lichtsteuerung.'),
        for (var i = 0; i < kanaele.length; i++) _zeile(i, kanaele[i] as Map<String, dynamic>),
      ]),
    ]);
  }

  Widget _zeile(int i, Map<String, dynamic> k) {
    final eigen = v.text('Licht Kanal ${i + 1} Name');
    final name = eigen.isNotEmpty ? eigen : 'Kanal ${i + 1}';
    final jetzt = zahl(k['jetzt']) ?? 0;
    final max = zahl(k['max']) ?? 100;
    final koppel = zahl(k['koppel']) ?? 0;
    final gekoppelt = koppel >= 1;
    return ListTile(
      contentPadding: EdgeInsets.zero,
      title: Text(name, style: const TextStyle(fontSize: 16)),
      subtitle: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        const SizedBox(height: 4),
        LinearProgressIndicator(value: (jetzt / 100).clamp(0, 1), backgroundColor: Colors.white12),
        const SizedBox(height: 2),
        Text(gekoppelt
            ? 'jetzt ${zt(jetzt, 0)} %  ·  läuft wie Kanal ${koppel.round()}'
            : 'jetzt ${zt(jetzt, 0)} %  ·  Maximum ${zt(max, 0)} %'),
      ]),
      trailing: gekoppelt ? null : const Icon(Icons.chevron_right),
      onTap: gekoppelt || !v.verbunden ? null : () => _kanal(i, name, max),
    );
  }
}
