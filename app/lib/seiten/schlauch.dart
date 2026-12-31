// Schlauchwechsel: Tage je Kanal, "Gewechselt", Abstand und Vorwarnung, wie am Display.

import 'package:flutter/material.dart';

import '../stil.dart';
import '../verbindung.dart';
import 'dosierung.dart';
import 'hilfen.dart';

/// Tage bis zum Wechsel (negativ = überfällig), null = Datum unbekannt oder keine Werte.
int? schlauchRest(Verbindung v, int kanal) {
  final seit = zahl(kanalDaten(v, kanal)['schlauch']);
  final tage = zahl(v.pumpe['schlauch_tage']);
  return seit == null || seit < 0 || tage == null ? null : (tage - seit).round();
}

String _tage(int n) => '$n ${n == 1 ? 'Tag' : 'Tage'}';

String schlauchRestText(int rest) => rest > 0
    ? 'noch ${_tage(rest)}'
    : rest == 0
    ? 'heute fällig'
    : '${_tage(-rest)} überfällig';

/// Kanäle (1..4), deren Schlauch innerhalb der Vorwarnzeit gewechselt werden muss.
List<int> schlauchFaellig(Verbindung v) {
  final vorwarn = zahl(v.pumpe['schlauch_vorwarn']);
  if (vorwarn == null || v.pumpe['verbunden'] != true) return const [];
  return [
    for (var k = 1; k <= 4; k++)
      if ((schlauchRest(v, k) ?? 999) <= vorwarn) k,
  ];
}

/// Hinweis auf der Startseite, leer solange nichts ansteht.
class SchlauchHinweis extends StatelessWidget {
  const SchlauchHinweis({super.key, required this.v});
  final Verbindung v;

  @override
  Widget build(BuildContext context) {
    final faellig = schlauchFaellig(v);
    if (faellig.isEmpty) return const SizedBox.shrink();
    return Karte(
      kinder: [
        const Zustand(text: 'Schlauchwechsel steht an', ok: false),
        for (final k in faellig)
          Text('Kanal $k · ${kanalName(kanalDaten(v, k), k - 1)}: ${schlauchRestText(schlauchRest(v, k)!)}', style: normal),
        const SizedBox(height: 8),
        OutlinedButton(
          onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => SchlauchSeite(v: v))),
          child: const Text('Anzeigen'),
        ),
      ],
    );
  }
}

class SchlauchSeite extends StatefulWidget {
  const SchlauchSeite({super.key, required this.v});
  final Verbindung v;

  @override
  State<SchlauchSeite> createState() => _SchlauchSeiteState();
}

class _SchlauchSeiteState extends State<SchlauchSeite> {
  late double _nach = (zahl(widget.v.pumpe['schlauch_tage']) ?? 90).clamp(30, 365).toDouble();
  late double _vorher = (zahl(widget.v.pumpe['schlauch_vorwarn']) ?? 14).clamp(10, 20).toDouble();

  Future<void> _senden() => ausfuehren(context, () async {
    await widget.v.zahlSetzen('App Schlauch Tage', _nach.round());
    await widget.v.zahlSetzen('App Schlauch Vorwarnung', _vorher.round());
    await widget.v.taste('App Schlauch senden');
  }, erfolg: 'Schlauchwechsel an die Pumpe gesendet');

  Future<void> _gewechselt(int kanal) async {
    if (!await rueckfrage(
      context,
      'Schlauch von Kanal $kanal gewechselt?',
      'Die Zeit bis zum nächsten Wechsel beginnt heute neu. Mit neuem Schlauch am besten neu kalibrieren.',
      'Gewechselt',
    )) {
      return;
    }
    if (!mounted) return;
    await ausfuehren(context, () async {
      await widget.v.zahlSetzen('App Kanal', kanal);
      await widget.v.taste('App Schlauch gewechselt');
    }, erfolg: 'Schlauchwechsel an die Pumpe gesendet');
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: widget.v,
    builder: (context, _) {
      final v = widget.v;
      final nach = zahl(v.pumpe['schlauch_tage']);
      final vorher = zahl(v.pumpe['schlauch_vorwarn']);
      final bekannt = v.verbunden && v.pumpe['verbunden'] == true && nach != null && vorher != null;
      final neu = bekannt && (_nach.round() != nach.round() || _vorher.round() != vorher.round());
      return Unterseite(
        titel: 'Schlauchwechsel',
        kinder: [
          for (var i = 0; i < 4; i++) _kanal(i, kanalDaten(v, i + 1), bekannt, vorher ?? 0),
          Karte(
            titel: 'Wechseln nach',
            rechts: Text('${_nach.round()} Tagen', style: const TextStyle(fontSize: 22)),
            kinder: [
              Slider(
                value: _nach,
                min: 30,
                max: 365,
                divisions: 67,
                activeColor: akzent,
                onChanged: (x) => setState(() => _nach = x),
              ),
            ],
          ),
          Karte(
            titel: 'Vorher hinweisen',
            rechts: Text('${_vorher.round()} Tage', style: const TextStyle(fontSize: 22)),
            kinder: [
              Slider(
                value: _vorher,
                min: 10,
                max: 20,
                divisions: 10,
                activeColor: akzent,
                onChanged: (x) => setState(() => _vorher = x),
              ),
              const Text('Gilt für alle Kanäle. Hinweis am Display, in der App und per Push.', style: klein),
            ],
          ),
        ],
        unten: Row(
          spacing: 12,
          children: [
            Expanded(child: OutlinedButton(onPressed: () => Navigator.pop(context), child: const Text('Zurück'))),
            Expanded(child: FilledButton(onPressed: neu ? _senden : null, child: const Text('Übernehmen'))),
          ],
        ),
      );
    },
  );

  Widget _kanal(int i, Map<String, dynamic> k, bool bekannt, double vorher) {
    final rest = schlauchRest(widget.v, i + 1);
    final seit = (zahl(k['schlauch']) ?? 0).round();
    return Karte(
      kinder: [
        Text('Kanal ${i + 1} · ${kanalName(k, i)}', style: TextStyle(fontSize: 18, color: lesbar(kanalFarben[i], karte))),
        const SizedBox(height: 4),
        Text(
          !bekannt
              ? 'nicht verbunden'
              : rest == null
              ? 'Datum unbekannt'
              : '${seit == 0 ? 'heute' : 'vor $seit ${seit == 1 ? 'Tag' : 'Tagen'}'}, ${schlauchRestText(rest)}',
          style: rest != null && rest <= vorher ? normal.copyWith(color: warnung) : normal,
        ),
        if (bekannt) ...[
          const SizedBox(height: 8),
          OutlinedButton(onPressed: () => _gewechselt(i + 1), child: const Text('Gewechselt')),
        ],
      ],
    );
  }
}
