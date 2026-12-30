// Dosierzeiten aller Kanäle von heute und Zeitversatz, wie am Display.
// Zeiten und Lage rechnet das Display aus (include/dosierzeiten.h).

import 'package:flutter/material.dart';

import '../stil.dart';
import '../verbindung.dart';
import 'dosierung.dart';
import 'hilfen.dart';

class DosierzeitenSeite extends StatefulWidget {
  const DosierzeitenSeite({super.key, required this.v});
  final Verbindung v;

  @override
  State<DosierzeitenSeite> createState() => _DosierzeitenSeiteState();
}

class _DosierzeitenSeiteState extends State<DosierzeitenSeite> {
  late double _versatz = (zahl(widget.v.pumpe['versatz']) ?? 0).clamp(0, 30).toDouble();

  Future<void> _senden() => ausfuehren(context, () async {
    await widget.v.zahlSetzen('App Zeitversatz', _versatz.round());
    await widget.v.taste('App Zeitversatz senden');
  }, erfolg: 'Zeitversatz an die Pumpe gesendet');

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: widget.v,
    builder: (context, _) {
      final v = widget.v;
      final aktuell = zahl(v.pumpe['versatz'])?.round();
      final neu = _versatz.round();
      return Unterseite(
        titel: 'Dosierzeiten heute',
        kinder: [
          for (var i = 0; i < 4; i++) _kanal(i, kanalDaten(v, i + 1)),
          Karte(
            titel: 'Zeitversatz',
            rechts: Text(neu == 0 ? 'aus' : '$neu min', style: const TextStyle(fontSize: 22)),
            kinder: [
              Slider(
                value: _versatz,
                max: 30,
                divisions: 30,
                activeColor: akzent,
                onChanged: (x) => setState(() => _versatz = x),
              ),
              const Text(
                'Fallen Gaben zusammen, rückt der hintere Kanal um so viele Minuten nach hinten. '
                'Die Mengen bleiben gleich.',
                style: klein,
              ),
            ],
          ),
        ],
        unten: Row(
          spacing: 12,
          children: [
            Expanded(child: OutlinedButton(onPressed: () => Navigator.pop(context), child: const Text('Zurück'))),
            Expanded(
              child: FilledButton(
                onPressed: v.verbunden && v.pumpe['verbunden'] == true && aktuell != null && neu != aktuell ? _senden : null,
                child: const Text('Übernehmen'),
              ),
            ),
          ],
        ),
      );
    },
  );

  Widget _kanal(int i, Map<String, dynamic> k) {
    final zeiten = ((k['zeiten'] as List?) ?? const []).map((m) => (m as num).round()).toList();
    final erledigt = (zahl(k['erledigt']) ?? 0).round();
    final aktiv = k['aktiv'] == true;
    final gleich = k['gleichzeitig'] == true;
    final farbe = aktiv ? lesbar(kanalFarben[i], karte) : grau;
    return Karte(
      kinder: [
        Text(
          'Kanal ${i + 1} · ${kanalName(k, i)}${aktiv && k['kal_fehlt'] == true ? ' (nicht kalibriert)' : ''}',
          style: TextStyle(fontSize: 18, color: farbe),
        ),
        const SizedBox(height: 4),
        Text(
          '${gleich ? '⚠ ' : ''}${k['lage'] ?? 'keine Daten'}',
          style: TextStyle(fontSize: 18, color: gleich ? warnung : grau),
        ),
        if (aktiv && zeiten.isNotEmpty) ...[
          const SizedBox(height: 8),
          Wrap(
            spacing: 14,
            runSpacing: 6,
            children: [
              for (final (g, m) in zeiten.indexed)
                Semantics(
                  label: '${uhr(m)}, ${g < erledigt ? 'vorbei' : 'kommt noch'}',
                  excludeSemantics: true,
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    spacing: 5,
                    children: [
                      Icon(g < erledigt ? Icons.circle : Icons.circle_outlined, size: 14, color: farbe),
                      Text(uhr(m), style: g < erledigt ? klein : normal),
                    ],
                  ),
                ),
            ],
          ),
        ],
      ],
    );
  }
}
