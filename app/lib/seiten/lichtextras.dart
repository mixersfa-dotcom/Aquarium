// Lichtprofile, Farbtemperatur, Verlauf 24 h und Urlaub wie am Display.
//
// Profil: drei gespeicherte Sätze Kanal-Maxima in der Lichtsteuerung, Antippen lädt.
// Farbtemperatur: setzt die Maxima der weißen und blauen Kanäle so, dass die
// gewünschte Farbtemperatur entsteht (die Kanalfarbe am Display entscheidet).
// Urlaub: Dosierung und Licht für eine Anzahl Tage schwächer, dann von selbst zurück.

import 'package:flutter/material.dart';

import '../stil.dart';
import '../verbindung.dart';
import 'dosierung.dart' show Unterseite;
import 'hilfen.dart';

/// Datum aus Tagen seit 1970 (wie include/datum.h).
String tagText(double tag) {
  final d = DateTime.utc(1970).add(Duration(days: tag.round()));
  return '${d.day}.${d.month}.${d.year}';
}

int heuteNummer() {
  final j = DateTime.now();
  return DateTime.utc(j.year, j.month, j.day).difference(DateTime.utc(1970)).inDays;
}

/// Störungen aus der Bitmaske der Strommessung, null = keine.
String? ledFehler(Map<String, dynamic> l) {
  final m = (zahl(l['led_fehler']) ?? 0).round();
  if (l['verbunden'] != true || m == 0) return null;
  final defekt = [for (var k = 0; k < 11; k++) if (m & (1 << k) != 0) '${k + 1}'];
  final an = [for (var k = 0; k < 11; k++) if (m & (1 << (11 + k)) != 0) '${k + 1}'];
  return [
    if (defekt.isNotEmpty) 'LED-Kanal ${defekt.join(', ')} defekt',
    if (an.isNotEmpty) 'Kanal ${an.join(', ')} geht nicht aus',
  ].join(', ');
}

/// Urlaub: Text und ob er läuft. Die Pumpe ist führend, sonst die Lichtsteuerung.
(String, bool) urlaubJetzt(Verbindung v) {
  final p = v.pumpe, l = v.licht;
  final bisP = p['verbunden'] == true ? zahl(p['ur_bis']) : null;
  final bisL = l['verbunden'] == true ? zahl(l['ur_bis']) : null;
  final bis = (bisP ?? 0) > 0 ? bisP! : (bisL ?? 0);
  if (bis <= 0) return ('Nicht aktiv', false);
  final teile = [
    if ((bisP ?? 0) > 0) 'Dosierung ${zt(p['ur_pct'], 0)} %',
    if ((bisL ?? 0) > 0) 'Licht ${zt(l['ur_pct'], 0)} %',
  ];
  return ('Bis ${tagText(bis)}: ${teile.join(', ')}', true);
}

// ------------------------------------------------------------------ Karten

class ProfilKarte extends StatelessWidget {
  const ProfilKarte({super.key, required this.v});
  final Verbindung v;

  @override
  Widget build(BuildContext context) {
    final l = v.licht;
    final aktiv = zahl(l['profil'])?.round();
    final geht = l['verbunden'] == true;
    Future<void> laden(int nr) async {
      await ausfuehren(context, () async {
        await v.zahlSetzen('App Lichtprofil', nr + 1);
        await v.taste('App Lichtprofil laden');
      }, erfolg: 'Profil ${nr + 1} wird geladen');
    }

    return Karte(
      titel: 'Lichtprofil',
      kinder: [
        Row(
          children: [
            for (var i = 0; i < 3; i++) ...[
              if (i > 0) const SizedBox(width: 8),
              Expanded(
                child: i == aktiv
                    ? FilledButton(onPressed: null, child: Text('Profil ${i + 1}'))
                    : OutlinedButton(onPressed: geht ? () => laden(i) : null, child: Text('Profil ${i + 1}')),
              ),
            ],
          ],
        ),
        const SizedBox(height: 6),
        const Text('Jedes Profil speichert die Maxima aller Kanäle. Änderungen landen im aktiven Profil.',
            style: klein),
      ],
    );
  }
}

class FarbtempKarte extends StatelessWidget {
  const FarbtempKarte({super.key, required this.v});
  final Verbindung v;

  @override
  Widget build(BuildContext context) {
    final l = v.licht;
    return Karte(
      titel: 'Farbtemperatur',
      rechts: const Icon(Icons.chevron_right, color: grau),
      onTap: l['verbunden'] == true
          ? () => Navigator.push(context, MaterialPageRoute<void>(builder: (_) => FarbtempSeite(v: v)))
          : null,
      kinder: [Text('Zuletzt ${zt(l['ft_kelvin'], 0)} K, ${zt(l['ft_hell'], 0)} %', style: normal)],
    );
  }
}

class VerlaufKarte extends StatelessWidget {
  const VerlaufKarte({super.key, required this.v});
  final Verbindung v;

  @override
  Widget build(BuildContext context) {
    final w = zahl(v.licht['leistung']);
    return Karte(
      titel: 'Verlauf 24 h',
      rechts: const Icon(Icons.chevron_right, color: grau),
      onTap: () => Navigator.push(context, MaterialPageRoute<void>(builder: (_) => VerlaufSeite(v: v))),
      kinder: [Text(w == null ? 'Tageslicht und Leistung' : 'Jetzt ${zt(w, 0)} W', style: normal)],
    );
  }
}

class UrlaubKarte extends StatelessWidget {
  const UrlaubKarte({super.key, required this.v});
  final Verbindung v;

  @override
  Widget build(BuildContext context) {
    final (text, _) = urlaubJetzt(v);
    return Karte(
      titel: 'Urlaub',
      rechts: const Icon(Icons.chevron_right, color: grau),
      onTap: v.verbunden ? () => Navigator.push(context, MaterialPageRoute<void>(builder: (_) => UrlaubSeite(v: v))) : null,
      kinder: [Text(text, style: normal)],
    );
  }
}

Widget _regler(String titel, String wert, double w, double min, double max, int teile, ValueChanged<double> neu,
    {String? hinweis}) {
  return Karte(
    titel: titel,
    rechts: Text(wert, style: const TextStyle(fontSize: 22, color: textFarbe)),
    kinder: [
      Slider(value: w, min: min, max: max, divisions: teile, onChanged: neu),
      if (hinweis != null) Text(hinweis, style: klein),
    ],
  );
}

// ------------------------------------------------------------------ Farbtemperatur

class FarbtempSeite extends StatefulWidget {
  const FarbtempSeite({super.key, required this.v});
  final Verbindung v;

  @override
  State<FarbtempSeite> createState() => _FarbtempSeiteState();
}

class _FarbtempSeiteState extends State<FarbtempSeite> {
  late double kelvin, hell;

  @override
  void initState() {
    super.initState();
    final l = widget.v.licht;
    kelvin = ((zahl(l['ft_kelvin']) ?? 6500) / 250).round().clamp(16, 40) * 250.0;
    hell = ((zahl(l['ft_hell']) ?? 80) / 5).round().clamp(2, 20) * 5.0;
  }

  Future<void> _senden() async {
    final v = widget.v;
    final ok = await ausfuehren(context, () async {
      await v.zahlSetzen('App Farbtemperatur', kelvin.round());
      await v.zahlSetzen('App Farbtemperatur Helligkeit', hell.round());
      await v.taste('App Farbtemperatur senden');
    }, erfolg: 'Farbtemperatur an die Lichtsteuerung gesendet');
    if (ok && mounted) Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    return Unterseite(
      titel: 'Farbtemperatur',
      kinder: [
        _regler('Farbtemperatur', '${kelvin.round()} K', kelvin, 4000, 10000, 24, (x) => setState(() => kelvin = x),
            hinweis: 'Kleiner = wärmer (mehr Warmweiß), größer = kühler (mehr Blau).'),
        _regler('Helligkeit', '${hell.round()} %', hell, 10, 100, 18, (x) => setState(() => hell = x)),
        const Karte(
          kinder: [
            Text('Setzt die Maxima der Kanäle mit Farbe Warmweiß, Weiß, Cyan, Blau, Royalblau, Violett und Amber '
                '(Farbe unter Licht > Kanal am Display). Rot, Grün und Pink bleiben unverändert. '
                'Die Werte landen im aktiven Lichtprofil.', style: klein),
          ],
        ),
      ],
      unten: Row(
        children: [
          Expanded(child: OutlinedButton(onPressed: () => Navigator.pop(context), child: const Text('Abbrechen'))),
          const SizedBox(width: 12),
          Expanded(child: FilledButton(onPressed: _senden, child: const Text('Übernehmen'))),
        ],
      ),
    );
  }
}

// ------------------------------------------------------------------ Verlauf 24 h

class VerlaufSeite extends StatefulWidget {
  const VerlaufSeite({super.key, required this.v});
  final Verbindung v;

  @override
  State<VerlaufSeite> createState() => _VerlaufSeiteState();
}

class _VerlaufSeiteState extends State<VerlaufSeite> {
  bool watt = false;

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: widget.v,
      builder: (context, _) {
        final roh = widget.v.text('App Verlauf 24h');
        final teile = roh.split(';');
        List<double?> lesen(String s) => s.isEmpty ? const [] : s.split(',').map(double.tryParse).toList();
        final werte = lesen(teile.length == 2 ? teile[watt ? 1 : 0] : '');
        final da = werte.whereType<double>().toList();
        final maxw = da.isEmpty ? 0.0 : da.reduce((a, b) => a > b ? a : b);
        final oben = watt ? ((maxw / 50).ceil() * 50).clamp(50, 100000).toDouble() : 100.0;
        final summe = da.fold(0.0, (a, b) => a + b);
        final kopf = da.isEmpty
            ? (watt ? 'Noch keine Messwerte (Strommessung eingebaut?)' : 'Noch keine Werte aufgezeichnet')
            : watt
                ? 'Höchstens ${zt(maxw, 0)} W, Verbrauch etwa ${zt(summe * 5 / 60 / 1000, 2)} kWh in 24 h'
                : 'Tageslicht (Tagesverlauf × Wetter), höchstens ${zt(maxw, 0)} %';
        final fehler = ledFehler(widget.v.licht);
        return Unterseite(
          titel: 'Verlauf 24 h',
          kinder: [
            if (fehler != null)
              Padding(
                padding: const EdgeInsets.fromLTRB(20, 0, 20, 6),
                child: Text('⚠ $fehler', style: const TextStyle(fontSize: 16, color: warnung)),
              ),
            Karte(
              titel: watt ? 'Lichtleistung' : 'Tageslicht',
              rechts: Text(watt ? '${zt(oben, 0)} W' : '100 %', style: klein),
              kinder: [
                Text(kopf, style: klein),
                const SizedBox(height: 8),
                SizedBox(height: 180, width: double.infinity, child: CustomPaint(painter: _Maler(werte, oben))),
                const Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [Text('vor 24 h', style: klein), Text('12 h', style: klein), Text('jetzt', style: klein)],
                ),
              ],
            ),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 12),
              child: SegmentedButton<bool>(
                segments: const [
                  ButtonSegment(value: false, label: Text('Tageslicht')),
                  ButtonSegment(value: true, label: Text('Lichtleistung')),
                ],
                selected: {watt},
                onSelectionChanged: (s) => setState(() => watt = s.first),
              ),
            ),
            const Padding(
              padding: EdgeInsets.fromLTRB(20, 12, 20, 0),
              child: Text('Wassertemperatur folgt, sobald ein Temperatursensor eingebaut ist.', style: klein),
            ),
          ],
        );
      },
    );
  }
}

class _Maler extends CustomPainter {
  _Maler(this.werte, this.oben);
  final List<double?> werte;
  final double oben;

  @override
  void paint(Canvas canvas, Size size) {
    canvas.drawRect(Offset.zero & size, Paint()..color = linie.withValues(alpha: 0.3)..style = PaintingStyle.stroke);
    final n = werte.length;
    if (n < 2) return;
    final p = Path();
    var offen = false;
    for (var i = 0; i < n; i++) {
      final w = werte[i];
      if (w == null) continue; // Lücken überbrücken wie am Display
      final x = size.width * i / (n - 1);
      final y = size.height - 2 - (w / oben).clamp(0.0, 1.0) * (size.height - 6);
      offen ? p.lineTo(x, y) : p.moveTo(x, y);
      offen = true;
    }
    canvas.drawPath(
      p,
      Paint()
        ..color = akzent
        ..style = PaintingStyle.stroke
        ..strokeWidth = 3
        ..strokeJoin = StrokeJoin.round,
    );
  }

  @override
  bool shouldRepaint(_Maler alt) => !identical(alt.werte, werte) || alt.oben != oben;
}

// ------------------------------------------------------------------ Urlaub

class UrlaubSeite extends StatefulWidget {
  const UrlaubSeite({super.key, required this.v});
  final Verbindung v;

  @override
  State<UrlaubSeite> createState() => _UrlaubSeiteState();
}

class _UrlaubSeiteState extends State<UrlaubSeite> {
  double tage = 14, dosis = 50, licht = 70;

  Future<void> _senden(int t, int d, int l, String erfolg) async {
    final v = widget.v;
    final ok = await ausfuehren(context, () async {
      await v.zahlSetzen('App Urlaub Tage', t);
      await v.zahlSetzen('App Urlaub Dosierung', d);
      await v.zahlSetzen('App Urlaub Licht', l);
      await v.taste('App Urlaub senden');
    }, erfolg: erfolg);
    if (ok && mounted) Navigator.pop(context);
  }

  /// Reichen die Flaschen? Nur aktive Kanäle mit bekannter Restmenge.
  String _rest() {
    final p = widget.v.pumpe;
    if (p['verbunden'] != true) return 'Restmengen unbekannt (Pumpe nicht verbunden)';
    final knapp = <String>[];
    final k = (p['k'] as List?) ?? const [];
    for (var i = 0; i < k.length; i++) {
      final c = k[i] as Map<String, dynamic>;
      final rest = zahl(c['rest']), menge = zahl(c['menge']);
      if (c['aktiv'] != true || rest == null || menge == null || menge <= 0) continue;
      if (rest < menge * dosis / 100 * tage) knapp.add('${i + 1}');
    }
    return knapp.isEmpty ? 'Alle Flaschen reichen bis zum Ende.' : 'Reicht nicht: Kanal ${knapp.join(', ')}';
  }

  @override
  Widget build(BuildContext context) {
    final (jetzt, laeuft) = urlaubJetzt(widget.v);
    final rest = _rest();
    return Unterseite(
      titel: 'Urlaub',
      kinder: [
        Padding(padding: const EdgeInsets.fromLTRB(20, 0, 20, 6), child: Text('Jetzt: $jetzt', style: klein)),
        _regler('Dauer', '${tage.round()} ${tage.round() == 1 ? 'Tag' : 'Tage'}', tage, 1, 60, 59,
            (x) => setState(() => tage = x),
            hinweis: 'Letzter Urlaubstag: ${tagText(heuteNummer() + tage.round() - 1.0)}'),
        _regler('Dosierung', '${dosis.round()} %', dosis, 0, 100, 20, (x) => setState(() => dosis = x),
            hinweis: 'Anteil der Tagesmenge. Die Obergrenze bleibt, wie sie ist.'),
        _regler('Licht', '${licht.round()} %', licht, 10, 100, 18, (x) => setState(() => licht = x),
            hinweis: 'Nur dunkler, die Zeiten bleiben.'),
        Karte(kinder: [
          Text(rest, style: TextStyle(fontSize: 16, color: rest.startsWith('Reicht nicht') ? warnung : grau)),
        ]),
        if (laeuft)
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12),
            child: SizedBox(
              width: double.infinity,
              child: OutlinedButton(
                onPressed: () => _senden(0, 100, 100, 'Urlaub beendet'),
                child: const Text('Urlaub beenden'),
              ),
            ),
          ),
      ],
      unten: Row(
        children: [
          Expanded(child: OutlinedButton(onPressed: () => Navigator.pop(context), child: const Text('Abbrechen'))),
          const SizedBox(width: 12),
          Expanded(
            child: FilledButton(
              onPressed: () => _senden(tage.round(), dosis.round(), licht.round(), 'Urlaub gesendet'),
              child: Text(laeuft ? 'Übernehmen' : 'Starten'),
            ),
          ),
        ],
      ),
    );
  }
}
