// Gewitter und Eingewöhnung wie am Display.
//
// Gewitter: Gewittert es am Wetterort, wird das Licht dunkler und am vollen Tag
// blitzen die gewählten Kanäle. „Vorführen“ übernimmt die Werte und zeigt 60 s Blitze.
// Eingewöhnung: Das Licht startet schwächer (optional kürzer) und wird jeden Tag
// heller, bis nach der Dauer 100 % erreicht sind. Danach endet es von selbst.
// Gesendet wird erst mit „Übernehmen“ bzw. „Starten“ (Display → Lichtsteuerung).

import 'package:flutter/material.dart';

import '../stil.dart';
import '../verbindung.dart';
import 'dosierung.dart' show Unterseite;
import 'hilfen.dart';

String gewitterJetzt(Map<String, dynamic> l) {
  if (l['verbunden'] != true) return 'Lichtsteuerung nicht verbunden';
  final j = zahl(l['gw_jetzt']) ?? 0;
  if (j > 1.5) return 'Jetzt: Vorführung läuft (60 s)';
  if (j > 0.5) return 'Jetzt: Gewitter am Wetterort, Licht dunkler, Blitze am vollen Tag';
  final code = zahl(l['wetter_code']);
  if (code != null && code >= 95) return 'Jetzt: Gewitter am Wetterort (Simulation aus)';
  return 'Jetzt: kein Gewitter am Wetterort';
}

/// null = nicht aktiv
String? eingewoehnungJetzt(Map<String, dynamic> l) {
  final tag = zahl(l['ew_tag']);
  if (l['verbunden'] != true || tag == null || tag < 0) return null;
  final tage = (zahl(l['ew_tage']) ?? 0).round();
  final p = (zahl(l['ew_prozent']) ?? 100).round();
  return 'Läuft: Tag ${tag.round() + 1} von $tage, heute $p % Helligkeit';
}

class GewitterKarte extends StatelessWidget {
  const GewitterKarte({super.key, required this.v});
  final Verbindung v;

  @override
  Widget build(BuildContext context) {
    final l = v.licht;
    final an = (zahl(l['gw_an']) ?? 0) > 0.5;
    return Karte(
      titel: 'Gewitter',
      rechts: const Icon(Icons.chevron_right, color: grau),
      onTap: l['verbunden'] == true
          ? () => Navigator.push(context, MaterialPageRoute<void>(builder: (_) => GewitterSeite(v: v)))
          : null,
      kinder: [
        Text(an ? 'Simulation an' : 'Simulation aus', style: normal),
        const SizedBox(height: 4),
        Text(gewitterJetzt(l), style: klein),
      ],
    );
  }
}

class EingewoehnungKarte extends StatelessWidget {
  const EingewoehnungKarte({super.key, required this.v});
  final Verbindung v;

  @override
  Widget build(BuildContext context) {
    final l = v.licht;
    return Karte(
      titel: 'Eingewöhnung',
      rechts: const Icon(Icons.chevron_right, color: grau),
      onTap: l['verbunden'] == true
          ? () => Navigator.push(context, MaterialPageRoute<void>(builder: (_) => EingewoehnungSeite(v: v)))
          : null,
      kinder: [Text(eingewoehnungJetzt(l) ?? 'Nicht aktiv', style: normal)],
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

class GewitterSeite extends StatefulWidget {
  const GewitterSeite({super.key, required this.v});
  final Verbindung v;

  @override
  State<GewitterSeite> createState() => _GewitterSeiteState();
}

class _GewitterSeiteState extends State<GewitterSeite> {
  late bool an;
  late double dunkel, staerke, proH;
  late int kanaele; // Bitmaske, Bit 0 = Kanal 1

  @override
  void initState() {
    super.initState();
    final l = widget.v.licht;
    an = (zahl(l['gw_an']) ?? 0) > 0.5;
    dunkel = ((zahl(l['gw_dunkel']) ?? 20) / 5).round().clamp(0, 10) * 5.0;
    staerke = ((zahl(l['gw_staerke']) ?? 60) / 10).round().clamp(1, 10) * 10.0;
    proH = (zahl(l['gw_pro_h']) ?? 20).round().clamp(1, 60).toDouble();
    kanaele = (zahl(l['gw_kanaele']) ?? 2047).round().clamp(0, 2047);
  }

  Future<void> _senden(bool vorfuehren) async {
    final v = widget.v;
    final ok = await ausfuehren(context, () async {
      await v.zahlSetzen('App Gewitter an', an ? 1 : 0);
      await v.zahlSetzen('App Gewitter dunkler', dunkel.round());
      await v.zahlSetzen('App Blitzstaerke', staerke.round());
      await v.zahlSetzen('App Blitze pro Stunde', proH.round());
      await v.zahlSetzen('App Blitz-Kanaele', kanaele);
      await v.taste(vorfuehren ? 'App Gewitter vorfuehren' : 'App Gewitter senden');
    }, erfolg: vorfuehren ? 'Vorführung gestartet (60 s)' : 'Gewitter an die Lichtsteuerung gesendet');
    if (ok && !vorfuehren && mounted) Navigator.pop(context);
  }

  String _name(int k) {
    final eigen = widget.v.text('Licht Kanal ${k + 1} Name');
    return eigen.isNotEmpty ? '${k + 1} · $eigen' : 'Kanal ${k + 1}';
  }

  @override
  Widget build(BuildContext context) {
    return Unterseite(
      titel: 'Gewitter',
      kinder: [
        Padding(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 6),
          child: Text(gewitterJetzt(widget.v.licht), style: klein),
        ),
        Karte(
          titel: 'Gewitter-Simulation',
          rechts: Switch(value: an, onChanged: (x) => setState(() => an = x)),
          kinder: const [
            Text('Nur wenn es am Wetterort gewittert. Blitze nur am vollen Tag, '
                'nicht nachts und nicht während Auf- und Untergang.', style: klein),
          ],
        ),
        _regler('Zusätzlich dunkler', '${dunkel.round()} %', dunkel, 0, 50, 10, (x) => setState(() => dunkel = x),
            hinweis: 'Kommt zur Wolkendimmung dazu.'),
        _regler('Blitzstärke', '${staerke.round()} %', staerke, 10, 100, 9, (x) => setState(() => staerke = x),
            hinweis: 'Bezogen auf das Maximum des Kanals.'),
        _regler('Blitze pro Stunde', 'höchstens ${proH.round()}', proH, 1, 60, 59, (x) => setState(() => proH = x)),
        Karte(
          titel: 'Blitz-Kanäle',
          kinder: [
            Wrap(
              spacing: 6,
              runSpacing: 6,
              children: [
                for (var k = 0; k < 11; k++)
                  FilterChip(
                    label: Text(_name(k)),
                    selected: kanaele & (1 << k) != 0,
                    onSelected: (x) => setState(() => kanaele = x ? kanaele | (1 << k) : kanaele & ~(1 << k)),
                  ),
              ],
            ),
          ],
        ),
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 12),
          child: SizedBox(
            width: double.infinity,
            child: OutlinedButton(onPressed: () => _senden(true), child: const Text('Vorführen (60 s, übernimmt die Werte)')),
          ),
        ),
      ],
      unten: Row(
        children: [
          Expanded(child: OutlinedButton(onPressed: () => Navigator.pop(context), child: const Text('Abbrechen'))),
          const SizedBox(width: 12),
          Expanded(child: FilledButton(onPressed: () => _senden(false), child: const Text('Übernehmen'))),
        ],
      ),
    );
  }
}

class EingewoehnungSeite extends StatefulWidget {
  const EingewoehnungSeite({super.key, required this.v});
  final Verbindung v;

  @override
  State<EingewoehnungSeite> createState() => _EingewoehnungSeiteState();
}

class _EingewoehnungSeiteState extends State<EingewoehnungSeite> {
  late double start, tage, dauer; // %, Tage, Stunden (0 = normal)

  @override
  void initState() {
    super.initState();
    final l = widget.v.licht;
    start = ((zahl(l['ew_start']) ?? 50) / 5).round().clamp(2, 18) * 5.0;
    tage = (zahl(l['ew_tage']) ?? 28).round().clamp(7, 90).toDouble();
    dauer = ((zahl(l['ew_dauer']) ?? 0) * 2).round().clamp(0, 24) / 2.0;
  }

  Future<void> _senden(String taste, String erfolg) async {
    final v = widget.v;
    final ok = await ausfuehren(context, () async {
      await v.zahlSetzen('App Eingewoehnung Start', start.round());
      await v.zahlSetzen('App Eingewoehnung Dauer', tage.round());
      await v.zahlSetzen('App Eingewoehnung Beleuchtung anfangs', dauer);
      await v.taste(taste);
    }, erfolg: erfolg);
    if (ok && mounted) Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    final jetzt = eingewoehnungJetzt(widget.v.licht);
    final laeuft = jetzt != null;
    final dauerText = dauer == 0 ? 'normal' : '${dauer.toStringAsFixed(1).replaceAll('.', ',')} h';
    return Unterseite(
      titel: 'Eingewöhnung',
      kinder: [
        Padding(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 6),
          child: Text(jetzt ?? 'Jetzt: nicht aktiv', style: klein),
        ),
        _regler('Starthelligkeit', '${start.round()} %', start, 10, 90, 16, (x) => setState(() => start = x)),
        _regler('Dauer', '${tage.round()} Tage', tage, 7, 90, 83, (x) => setState(() => tage = x)),
        _regler('Beleuchtung anfangs', dauerText, dauer, 0, 12, 24, (x) => setState(() => dauer = x),
            hinweis: 'Normal: Licht-an und Licht-aus bleiben. Sonst ist die Beleuchtung am Anfang kürzer '
                'und wird täglich länger. Licht-an verschiebt sich dabei, die Gabe „vor Licht-an“ folgt.'),
        const Karte(
          kinder: [
            Text('Das Licht startet mit der Starthelligkeit und wird jeden Tag gleichmäßig heller. '
                'Nach der Dauer ist es wieder bei 100 % und das Programm endet von selbst. '
                'Kanalverhältnisse, Wolken und Mondlicht bleiben erhalten.', style: klein),
          ],
        ),
        if (laeuft)
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12),
            child: SizedBox(
              width: double.infinity,
              child: OutlinedButton(
                onPressed: () => _senden('App Eingewoehnung beenden', 'Eingewöhnung beendet'),
                child: const Text('Programm beenden'),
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
              onPressed: () => laeuft
                  ? _senden('App Eingewoehnung uebernehmen', 'Werte an die Lichtsteuerung gesendet')
                  : _senden('App Eingewoehnung starten', 'Eingewöhnung gestartet'),
              child: Text(laeuft ? 'Übernehmen' : 'Starten'),
            ),
          ),
        ],
      ),
    );
  }
}
