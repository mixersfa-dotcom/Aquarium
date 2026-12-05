import 'package:flutter/material.dart';

import '../verbindung.dart';
import 'hilfen.dart';

class UebersichtSeite extends StatelessWidget {
  const UebersichtSeite({super.key, required this.v});
  final Verbindung v;

  @override
  Widget build(BuildContext context) {
    final p = v.pumpe;
    final l = v.licht;
    final notaus = p['notaus'] == true;
    final kanaele = (p['k'] as List?) ?? const [];
    return ListView(padding: const EdgeInsets.all(8), children: [
      // ---------------------------------------------------------- Not-Aus
      Card(
        color: notaus ? const Color(0xFF4A1C1C) : null,
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            Row(children: [
              Icon(notaus ? Icons.report : Icons.verified_user,
                  color: notaus ? const Color(0xFFFC8181) : const Color(0xFF68D391)),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  notaus ? 'Not-Aus aktiv: alle Pumpen stehen' : 'Pumpen freigegeben',
                  style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
                ),
              ),
            ]),
            const SizedBox(height: 12),
            SizedBox(
              height: 56,
              child: FilledButton.icon(
                style: FilledButton.styleFrom(backgroundColor: const Color(0xFFC53030)),
                icon: const Icon(Icons.dangerous),
                label: const Text('NOT-AUS', style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
                onPressed: () => ausfuehren(context, () => v.taste('App Not-Aus'),
                    erfolg: 'Not-Aus an die Pumpe gesendet'),
              ),
            ),
            if (notaus) ...[
              const SizedBox(height: 8),
              OutlinedButton(
                onPressed: () async {
                  if (await rueckfrage(context, 'Not-Aus aufheben?',
                      'Die Pumpe dosiert danach wieder nach Zeitplan.', 'Aufheben')) {
                    if (context.mounted) {
                      await ausfuehren(context, () => v.taste('App Not-Aus aufheben'),
                          erfolg: 'Freigabe gesendet');
                    }
                  }
                },
                child: const Text('Not-Aus aufheben'),
              ),
            ],
            const SizedBox(height: 4),
            const Text('Ersetzt nicht den Not-Aus-Taster an der Pumpe.',
                style: TextStyle(color: Colors.white60)),
          ]),
        ),
      ),

      // ---------------------------------------------------------- Geräte
      Karte(titel: 'Geräte', kinder: [
        Zustand(text: v.verbunden ? 'Display verbunden' : 'Display nicht erreichbar', ok: v.verbunden),
        Zustand(
            text: p['verbunden'] == true ? 'Dosierpumpe verbunden' : 'Dosierpumpe nicht erreichbar',
            ok: p['verbunden'] as bool?),
        Zustand(
            text: l['verbunden'] == true ? 'Lichtsteuerung verbunden' : 'Lichtsteuerung nicht erreichbar',
            ok: l['verbunden'] as bool?),
        if (p['treiber_fehler'] == true) const Zustand(text: 'Motortreiber meldet einen Fehler', ok: false),
        if (p['zeit_ok'] == false) const Zustand(text: 'Pumpe hat keine gültige Uhrzeit: keine Gaben', ok: false),
        if (l['wetter_ok'] == false) const Zustand(text: 'Keine Wetterdaten, Standard-Tagesverlauf', ok: false),
      ]),

      // ---------------------------------------------------------- Kanäle
      Karte(titel: 'Dosierung heute', kinder: [
        if (kanaele.isEmpty) const Text('Noch keine Werte von der Pumpe.'),
        for (var i = 0; i < kanaele.length; i++) _kanal(i, kanaele[i] as Map<String, dynamic>),
      ]),

      // ---------------------------------------------------------- Licht
      Karte(titel: 'Licht', kinder: [
        Text('Tageslicht ${zt(l['tageslicht'], 0)} %   ·   Bewölkung ${zt(l['wolken'], 0)} %',
            style: const TextStyle(fontSize: 16)),
        if (v.text('Wetterort').isNotEmpty)
          Padding(
            padding: const EdgeInsets.only(top: 4),
            child: Text('Wetterort: ${v.text('Wetterort')}', style: const TextStyle(color: Colors.white70)),
          ),
      ]),
    ]);
  }

  Widget _kanal(int i, Map<String, dynamic> k) {
    final aktiv = k['aktiv'] != false;
    final heute = zahl(k['heute']) ?? 0;
    final menge = zahl(k['menge']) ?? 0;
    final rest = zahl(k['rest']);
    final tage = (rest != null && menge > 0) ? rest / menge : null;
    final name = (k['name'] as String?)?.isNotEmpty == true ? k['name'] as String : 'Kanal ${i + 1}';
    final farbe = kanalFarben[i % 4].withValues(alpha: aktiv ? 1 : 0.45);
    final hinweise = <String>[
      if (!aktiv) 'deaktiviert',
      if (k['kal_fehlt'] == true) 'Kalibrierung fehlt',
      if (k['ueber_max'] == true) '⚠ über Grenze',
      if (tage != null && tage < 10) '⚠ Flasche reicht ${tage.floor()} Tage',
    ];
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Expanded(
            child: Text('${i + 1} · $name',
                style: TextStyle(fontSize: 16, color: farbe, fontWeight: FontWeight.w600)),
          ),
          Text('${zt(heute, 2)} / ${zt(menge, 2)} ml', style: const TextStyle(fontSize: 16)),
        ]),
        const SizedBox(height: 4),
        LinearProgressIndicator(
          value: menge > 0 ? (heute / menge).clamp(0, 1) : 0,
          color: farbe,
          backgroundColor: Colors.white12,
        ),
        Padding(
          padding: const EdgeInsets.only(top: 2),
          child: Text(
            ['Rest ${zt(rest, 0)} ml', ...hinweise].join('  ·  '),
            style: const TextStyle(color: Colors.white70),
          ),
        ),
      ]),
    );
  }
}
