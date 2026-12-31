// Einschleichen: Stand je Kanal, neu starten, Dauer und Schwelle, wie am Display.

import 'package:flutter/material.dart';

import '../stil.dart';
import '../verbindung.dart';
import 'dosierung.dart';
import 'hilfen.dart';

class EinschleichenSeite extends StatefulWidget {
  const EinschleichenSeite({super.key, required this.v});
  final Verbindung v;

  @override
  State<EinschleichenSeite> createState() => _EinschleichenSeiteState();
}

class _EinschleichenSeiteState extends State<EinschleichenSeite> {
  late double _tage = (zahl(widget.v.pumpe['rampe_tage']) ?? 7).clamp(0, 30).toDouble();
  late double _schwelle = (zahl(widget.v.pumpe['rampe_schwelle']) ?? 20).clamp(5, 100).toDouble();

  Future<void> _senden() => ausfuehren(context, () async {
    await widget.v.zahlSetzen('App Einschleichen Tage', _tage.round());
    await widget.v.zahlSetzen('App Einschleichen Schwelle', _schwelle.round());
    await widget.v.taste('App Einschleichen senden');
  }, erfolg: 'Einschleichen an die Pumpe gesendet');

  Future<void> _neuStarten(int kanal, double menge, double tage) async {
    if (!await rueckfrage(
      context,
      'Einschleichen von Kanal $kanal neu starten?',
      'Heute ist Tag 1 mit höchstens ${zt(menge / tage, 2)} ml. Bis Tag ${tage.round()} steigt die Menge '
          'wieder auf ${zt(menge, 2)} ml. Heute schon Gedosiertes zählt mit.',
      'Neu starten',
    )) {
      return;
    }
    if (!mounted) return;
    await ausfuehren(context, () async {
      await widget.v.zahlSetzen('App Kanal', kanal);
      await widget.v.taste('App Einschleichen neu starten');
    }, erfolg: 'Neustart an die Pumpe gesendet');
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: widget.v,
    builder: (context, _) {
      final v = widget.v;
      final verbunden = v.verbunden && v.pumpe['verbunden'] == true;
      final tage = zahl(v.pumpe['rampe_tage']);
      final schwelle = zahl(v.pumpe['rampe_schwelle']);
      final neu = tage != null && schwelle != null && (_tage.round() != tage.round() || _schwelle.round() != schwelle.round());
      return Unterseite(
        titel: 'Einschleichen',
        kinder: [
          for (var i = 0; i < 4; i++) _kanal(i, kanalDaten(v, i + 1), verbunden, tage ?? 0),
          Karte(
            titel: 'Dauer',
            rechts: Text(_tage.round() == 0 ? 'aus' : '${_tage.round()} ${_tage.round() == 1 ? 'Tag' : 'Tage'}',
                style: const TextStyle(fontSize: 22)),
            kinder: [
              Slider(value: _tage, max: 30, divisions: 30, activeColor: akzent, onChanged: (x) => setState(() => _tage = x)),
              Text(
                _tage.round() == 0
                    ? 'Aus: Überall gilt sofort die volle Menge.'
                    : 'Größere Erhöhungen steigen über diese Dauer an, Senkungen gelten sofort. '
                          'Gilt auch für laufendes Einschleichen.',
                style: klein,
              ),
            ],
          ),
          Karte(
            titel: 'Erst ab Erhöhung um',
            rechts: Text('${_schwelle.round()} %', style: const TextStyle(fontSize: 22)),
            kinder: [
              Slider(
                value: _schwelle,
                min: 5,
                max: 100,
                divisions: 19,
                activeColor: akzent,
                onChanged: (x) => setState(() => _schwelle = x),
              ),
            ],
          ),
        ],
        unten: Row(
          spacing: 12,
          children: [
            Expanded(child: OutlinedButton(onPressed: () => Navigator.pop(context), child: const Text('Zurück'))),
            Expanded(
              child: FilledButton(onPressed: verbunden && neu ? _senden : null, child: const Text('Übernehmen')),
            ),
          ],
        ),
      );
    },
  );

  Widget _kanal(int i, Map<String, dynamic> k, bool verbunden, double tage) {
    final menge = zahl(k['menge']) ?? 0;
    final tag = (zahl(k['rampe']) ?? 0).round();
    return Karte(
      kinder: [
        Text('Kanal ${i + 1} · ${kanalName(k, i)}', style: TextStyle(fontSize: 18, color: lesbar(kanalFarben[i], karte))),
        const SizedBox(height: 4),
        Text(
          !verbunden
              ? 'nicht verbunden'
              : menge <= 0
              ? 'keine Tagesmenge'
              : tag >= 1
              ? 'Tag $tag von ${tage.round()}: ${ml(k['wirk'])} von ${ml(menge)} ml'
              : 'fertig, volle Menge ${ml(menge)} ml',
          style: normal,
        ),
        if (verbunden && menge > 0 && tage >= 1) ...[
          const SizedBox(height: 8),
          OutlinedButton(onPressed: () => _neuStarten(i + 1, menge, tage), child: const Text('Neu starten')),
        ],
      ],
    );
  }
}
