// Tageslicht wie am Display: Tagesverlauf (feste Zeiten oder Sonne am
// Wetterort), Zeitverschiebung, feste Zeiten, Dauer von Auf- und Untergang, Wolkendimmung.
// Gesendet wird erst mit „Übernehmen“ (Display → Lichtsteuerung).

import 'package:flutter/material.dart';

import '../stil.dart';
import '../verbindung.dart';
import 'dosierung.dart' show Unterseite;
import 'hilfen.dart';

/// Zeile „Jetzt: …“ wie am Display.
String tageslichtJetzt(Map<String, dynamic> l) {
  if (l['verbunden'] != true) return 'Lichtsteuerung nicht verbunden';
  final an = zahl(l['an']), aus = zahl(l['aus']);
  final zeiten = an != null && aus != null && an >= 0 && aus >= 0;
  final bis = zeiten ? '${uhr(an.round())} bis ${uhr(aus.round() % 1440)}' : '';
  if ((zahl(l['sonne']) ?? 0) > 0.5 && zeiten) return 'Jetzt: Sonne am Wetterort, $bis';
  if ((zahl(l['verlauf']) ?? 0) > 0.5) return 'Jetzt: feste Zeiten (noch keine Sonnenzeiten vom Wetterort)';
  return zeiten ? 'Jetzt: feste Zeiten, $bis' : 'Jetzt: feste Zeiten';
}

/// Karte oben auf der Licht-Seite; antippen öffnet die Einstellungen.
class TageslichtKarte extends StatelessWidget {
  const TageslichtKarte({super.key, required this.v});
  final Verbindung v;

  @override
  Widget build(BuildContext context) {
    final l = v.licht;
    final dimm = zahl(l['dimm']);
    return Karte(
      titel: 'Tageslicht',
      rechts: const Icon(Icons.chevron_right, color: grau),
      onTap: l['verbunden'] == true
          ? () => Navigator.push(context, MaterialPageRoute<void>(builder: (_) => TageslichtSeite(v: v)))
          : null,
      kinder: [
        Text(tageslichtJetzt(l), style: normal),
        if (dimm != null) ...[
          const SizedBox(height: 4),
          Text('Wolken dimmen um bis zu ${dimm.round()} %', style: klein),
        ],
      ],
    );
  }
}

class TageslichtSeite extends StatefulWidget {
  const TageslichtSeite({super.key, required this.v});
  final Verbindung v;

  @override
  State<TageslichtSeite> createState() => _TageslichtSeiteState();
}

class _TageslichtSeiteState extends State<TageslichtSeite> {
  late int verlauf; // 0 = feste Zeiten, 1 = wie am Wetterort
  late double versatz, an, aus, rampe, dimm; // Minuten bzw. Prozent

  @override
  void initState() {
    super.initState();
    final l = widget.v.licht;
    verlauf = (zahl(l['verlauf']) ?? 1) > 0.5 ? 1 : 0;
    versatz = ((zahl(l['versatz']) ?? 180) / 15).round().clamp(-48, 48) * 15.0;
    an = ((zahl(l['fest_an']) ?? 660) / 30).round().clamp(0, 47) * 30.0;
    aus = ((zahl(l['fest_aus']) ?? 1200) / 30).round().clamp(0, 47) * 30.0;
    rampe = ((zahl(l['rampe']) ?? 60) / 5).round().clamp(0, 48) * 5.0;
    dimm = ((zahl(l['dimm']) ?? 60) / 5).round().clamp(0, 18) * 5.0;
  }

  Future<void> _senden() async {
    final v = widget.v;
    final ok = await ausfuehren(context, () async {
      await v.zahlSetzen('App Tagesverlauf', verlauf);
      await v.zahlSetzen('App Licht-an', an.round());
      await v.zahlSetzen('App Licht-aus', aus.round());
      await v.zahlSetzen('App Dauer Auf- und Untergang', rampe.round());
      await v.zahlSetzen('App Wolken dimmen', dimm.round());
      await v.zahlSetzen('App Zeitverschiebung', versatz.round());
      await v.taste('App Tageslicht senden');
    }, erfolg: 'Tageslicht an die Lichtsteuerung gesendet');
    if (ok && mounted) Navigator.pop(context);
  }

  /// blass = Wert gilt gerade nicht (graue Schrift und Regler), bleibt aber einstellbar.
  Widget _regler(String titel, String wert, double w, double max, int teile, ValueChanged<double> neu,
      {String? hinweis, bool blass = false, double min = 0}) {
    return Karte(
      titel: titel,
      rechts: Text(wert, style: TextStyle(fontSize: 22, color: blass ? grau : textFarbe)),
      kinder: [
        SliderTheme(
          data: SliderThemeData(
            activeTrackColor: blass ? grau : akzent,
            inactiveTrackColor: linie,
            thumbColor: blass ? grau : textFarbe,
          ),
          child: Slider(value: w, min: min, max: max, divisions: teile, onChanged: (x) => setState(() => neu(x))),
        ),
        if (hinweis != null) Text(hinweis, style: klein),
      ],
    );
  }

  static String _versatzText(int m) =>
      '${m < 0 ? '-' : '+'}${m.abs() ~/ 60}:${(m.abs() % 60).toString().padLeft(2, '0')} h';

  @override
  Widget build(BuildContext context) {
    final fest = verlauf == 0;
    return Unterseite(
      titel: 'Tageslicht',
      kinder: [
        Padding(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 6),
          child: Text(tageslichtJetzt(widget.v.licht), style: klein),
        ),
        Karte(
          titel: 'Tagesverlauf',
          kinder: [
            SizedBox(
              width: double.infinity,
              child: SegmentedButton<int>(
                segments: const [
                  ButtonSegment(value: 0, label: Text('Feste Zeiten')),
                  ButtonSegment(value: 1, label: Text('Wie am Wetterort')),
                ],
                selected: {verlauf},
                showSelectedIcon: false,
                onSelectionChanged: (s) => setState(() => verlauf = s.first),
              ),
            ),
            const SizedBox(height: 8),
            Text(
              fest
                  ? 'Licht-an und Licht-aus nach den festen Zeiten unten.'
                  : 'Sonnenauf- und -untergang des Wetterorts, gleiche Uhrzeit hier. '
                        'Ohne Wetterdaten gelten die festen Zeiten.',
              style: klein,
            ),
          ],
        ),
        // Zeitverschiebung gilt nur bei „Wie am Wetterort“: der ganze Tag (Sonne und
        // Wetter) kommt so viel später oder früher, die Dauer bleibt.
        _regler('Zeitverschiebung', _versatzText(versatz.round()), versatz, 720, 96, (x) => versatz = x,
            min: -720,
            blass: fest,
            hinweis: fest
                ? 'Gilt nur bei „Wie am Wetterort“.'
                : 'Der Tag am Wetterort kommt so viel später, Dauer und Wetter bleiben.'),
        // Bei „Wie am Wetterort“ gelten die festen Zeiten nur ohne Wetterdaten.
        _regler(fest ? 'Licht-an (fest)' : 'Licht-an (ohne Wetterdaten)', uhr(an.round()), an, 1410, 47, (x) => an = x,
            blass: !fest, hinweis: fest ? null : 'Gilt nur, wenn keine Wetterdaten da sind.'),
        _regler(fest ? 'Licht-aus (fest)' : 'Licht-aus (ohne Wetterdaten)', uhr(aus.round()), aus, 1410, 47,
            (x) => aus = x, blass: !fest, hinweis: fest ? null : 'Gilt nur, wenn keine Wetterdaten da sind.'),
        _regler('Dauer Auf- und Untergang', '${rampe.round()} min', rampe, 240, 48, (x) => rampe = x),
        _regler(
          'Wolken dimmen um bis zu',
          '${dimm.round()} %',
          dimm,
          90,
          18,
          (x) => dimm = x,
          hinweis: 'Bei voller Bewölkung bleiben ${100 - dimm.round()} %.',
        ),
      ],
      unten: Row(
        children: [
          Expanded(
            child: OutlinedButton(onPressed: () => Navigator.pop(context), child: const Text('Abbrechen')),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: FilledButton(onPressed: _senden, child: const Text('Übernehmen')),
          ),
        ],
      ),
    );
  }
}
