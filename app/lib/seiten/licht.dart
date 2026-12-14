// Licht wie am 4.3B: Wetter und Mond oben, Karten Tageslicht, Gewitter und Eingewöhnung, je Kanal eine Zeile mit Balken
// in der Kanalfarbe („jetzt / Maximum %“). Antippen ändert das Maximum.

import 'package:flutter/material.dart';

import '../stil.dart';
import '../verbindung.dart';
import 'hilfen.dart';
import 'lichtextras.dart';
import 'lichtprogramme.dart';
import 'tageslicht.dart';

class LichtSeite extends StatelessWidget {
  const LichtSeite({super.key, required this.v});
  final Verbindung v;

  Future<void> _kanal(BuildContext context, int i, String name, Color farbe, double max) async {
    var wert = max.clamp(0, 100).toDouble();
    final ok = await showDialog<bool>(
      context: context,
      builder: (c) => StatefulBuilder(
        builder: (c, setze) => AlertDialog(
          title: Text(name, style: TextStyle(fontSize: 22, color: lesbar(farbe, karte))),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Text('MAXIMUM', style: ueberschrift),
              Text('${wert.round()} %', style: const TextStyle(fontSize: 40, fontWeight: FontWeight.w300)),
              SliderTheme(
                data: SliderThemeData(activeTrackColor: farbe, inactiveTrackColor: linie, thumbColor: textFarbe),
                child: Slider(value: wert, min: 0, max: 100, divisions: 100, onChanged: (w) => setze(() => wert = w)),
              ),
              const Text('Maximum = Helligkeit bei vollem Tag ohne Wolken.', style: klein),
            ],
          ),
          actionsAlignment: MainAxisAlignment.spaceBetween,
          actions: [
            OutlinedButton(onPressed: () => Navigator.pop(c, false), child: const Text('Abbrechen')),
            FilledButton(onPressed: () => Navigator.pop(c, true), child: const Text('Übernehmen')),
          ],
        ),
      ),
    );
    if (ok != true || !context.mounted) return;
    final gesendet = await ausfuehren(context, () async {
      await v.zahlSetzen('App Lichtkanal', i + 1);
      await v.zahlSetzen('App Lichtmaximum', wert.round());
      await v.taste('App Lichtkanal senden');
    }, erfolg: '$name: Maximum ${wert.round()} % gesendet');
    if (gesendet) v.lichtMaxLokal(i, wert.roundToDouble());
  }

  @override
  Widget build(BuildContext context) {
    final l = v.licht;
    final kanaele = (l['k'] as List?) ?? const [];
    final mond = mondZeile(l);
    return ListView(
      padding: const EdgeInsets.only(bottom: 12),
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(20, 4, 20, 6),
          child: Text([wetterZeile(l), if (mond != null) 'Mond: $mond'].join('  ·  '), style: klein),
        ),
        if (ledFehler(l) != null)
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 0, 20, 6),
            child: Text('⚠ ${ledFehler(l)}', style: const TextStyle(fontSize: 18, color: warnung)),
          ),
        TageslichtKarte(v: v),
        GewitterKarte(v: v),
        EingewoehnungKarte(v: v),
        ProfilKarte(v: v),
        FarbtempKarte(v: v),
        VerlaufKarte(v: v),
        if (kanaele.isEmpty) const Karte(kinder: [Text('Noch keine Werte von der Lichtsteuerung.', style: klein)]),
        for (var i = 0; i < kanaele.length; i++) _zeile(context, i, kanaele[i] as Map<String, dynamic>),
      ],
    );
  }

  Widget _zeile(BuildContext context, int i, Map<String, dynamic> k) {
    final eigen = v.text('Licht Kanal ${i + 1} Name');
    final name = eigen.isNotEmpty ? eigen : 'Kanal ${i + 1}';
    final farbe = lichtFarbe(v, i + 1, name);
    final jetzt = zahl(k['jetzt']) ?? 0;
    final max = zahl(k['max']) ?? 100;
    final koppel = (zahl(k['koppel']) ?? 0).round();
    final gekoppelt = koppel >= 1;
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 4, 12, 4),
      child: Material(
        color: karte,
        borderRadius: BorderRadius.circular(12),
        child: InkWell(
          borderRadius: BorderRadius.circular(12),
          onTap: gekoppelt || !v.verbunden ? null : () => _kanal(context, i, name, farbe, max),
          child: Padding(
            padding: const EdgeInsets.fromLTRB(16, 12, 16, 12),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Expanded(
                      child: Text(
                        name,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(fontSize: 18, color: lesbar(farbe, karte)),
                      ),
                    ),
                    Text(gekoppelt ? 'wie Kanal $koppel' : '${zt(jetzt, 0)} / ${zt(max, 0)} %', style: normal),
                  ],
                ),
                const SizedBox(height: 10),
                Balken(anteil: jetzt / 100, farbe: farbe),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
