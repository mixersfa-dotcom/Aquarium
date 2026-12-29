// Optionen wie am Display: Wetterort, Aquarium (Wassertyp), Verbindung.

import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../stil.dart';
import '../verbindung.dart';
import 'dosierung.dart' show kanalDaten;
import 'hilfen.dart';
import 'lichtextras.dart';
import 'sicherung.dart';

class OptionenSeite extends StatefulWidget {
  const OptionenSeite({super.key, required this.v, required this.einrichten});
  final Verbindung v;
  final VoidCallback einrichten;

  @override
  State<OptionenSeite> createState() => _OptionenSeiteState();
}

class _OptionenSeiteState extends State<OptionenSeite> {
  late final _ort = TextEditingController(text: widget.v.text('Wetterort'));
  Verbindung get v => widget.v;

  Future<void> _ortSuchen() async {
    final ort = _ort.text.trim();
    if (ort.isEmpty) return;
    FocusScope.of(context).unfocus();
    await ausfuehren(context, () async {
      await v.textSetzen('Wetterort', ort);
      await v.taste('App Wetterort suchen');
    }, erfolg: 'Display sucht „$ort“');
  }

  // Netto-Wassermenge ändern: Wirkung je Kanal zeigen, dann senden.
  Future<void> _wasserAendern() async {
    final alt = zahl(v.pumpe['wasser']);
    final feld = TextEditingController(text: alt == null ? '100' : '${alt.round()}');
    final eingabe = await showDialog<int>(
      context: context,
      builder: (c) => AlertDialog(
        title: const Text('Netto-Wassermenge', style: TextStyle(fontSize: 22, color: textFarbe)),
        content: TextField(
          controller: feld,
          autofocus: true,
          keyboardType: TextInputType.number,
          style: normal,
          decoration: const InputDecoration(labelText: 'Liter (gilt für alle Kanäle)', suffixText: 'l'),
        ),
        actionsAlignment: MainAxisAlignment.spaceBetween,
        actions: [
          OutlinedButton(onPressed: () => Navigator.pop(c), child: const Text('Abbrechen')),
          FilledButton(onPressed: () => Navigator.pop(c, lesen(feld.text)?.round()), child: const Text('Weiter')),
        ],
      ),
    );
    if (eingabe == null || !mounted) return;
    if (eingabe < 1 || eingabe > 5000) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Wassermenge: 1 bis 5000 l.')));
      return;
    }
    final zeilen = <String>[];
    for (var k = 1; k <= 4; k++) {
      final d = kanalDaten(v, k);
      final kopf = 'K$k ${kanalName(d, k - 1)}: ';
      final mpl = zahl(d['mpl']), menge = zahl(d['menge']), max = zahl(d['max']);
      if (mpl == null) {
        zeilen.add('${kopf}unbekannt');
      } else if (mpl < 0) {
        zeilen.add('${kopf}nicht betroffen');
      } else {
        final x = (eingabe * mpl * 100).round() / 100;
        if (max != null && x > max) {
          zeilen.add('$kopf${zt(x, 2)} ml über Grenze, bleibt ${zt(menge ?? 0, 2)} ml');
        } else if (menge != null && (x - menge).abs() < 0.005) {
          zeilen.add('$kopf${zt(x, 2)} ml (gleich)');
        } else {
          zeilen.add('$kopf${menge == null ? 'neu' : '${zt(menge, 2)} auf'} ${zt(x, 2)} ml');
        }
      }
    }
    if (!mounted) return;
    if (!await rueckfrage(
      context,
      'Wassermenge ${alt == null ? '' : '${alt.round()} '}auf $eingabe l?',
      '${zeilen.join('\n')}\n\nObergrenzen bleiben. Ist die Menge richtig?',
      'Ja, ändern',
    )) {
      return;
    }
    if (!mounted) return;
    await ausfuehren(context, () async {
      await v.zahlSetzen('App Wassermenge', eingabe);
      await v.taste('App Wassermenge senden');
    }, erfolg: 'Wassermenge gesendet');
  }

  @override
  Widget build(BuildContext context) {
    final gefunden = v.text('Wetterort gefunden');
    final wasser = v.text('Wassertyp');
    return ListView(
      padding: const EdgeInsets.only(top: 4, bottom: 12),
      children: [
        Karte(
          titel: 'Wetterort',
          kinder: [
            Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _ort,
                    style: normal,
                    decoration: const InputDecoration(labelText: 'Ort, z. B. Recife'),
                    onSubmitted: (_) => _ortSuchen(),
                  ),
                ),
                const SizedBox(width: 8),
                FilledButton(onPressed: v.verbunden ? _ortSuchen : null, child: const Text('Suchen')),
              ],
            ),
            if (gefunden.isNotEmpty) ...[
              const SizedBox(height: 10),
              Zustand(text: gefunden, ok: v.licht['ort_ok'] as bool?),
            ],
          ],
        ),
        Karte(
          titel: 'Aquarium',
          kinder: [
            Text(wasser.isEmpty ? 'Wassertyp: –' : 'Wassertyp: $wasser', style: normal),
            const SizedBox(height: 4),
            const Text('Umschalten am Display unter Optionen > Aquarium.', style: klein),
            if (wasser != 'Seewasser') ...[
              const SizedBox(height: 12),
              Text(
                'Netto-Wassermenge: ${zahl(v.pumpe['wasser']) == null ? '–' : '${zahl(v.pumpe['wasser'])!.round()} l'}',
                style: normal,
              ),
              const Text('Gilt für alle Kanäle, die nach Wassermenge eingerichtet sind.', style: klein),
              const SizedBox(height: 8),
              SizedBox(
                width: double.infinity,
                child: OutlinedButton(
                  onPressed: v.verbunden ? _wasserAendern : null,
                  child: const Text('Wassermenge ändern'),
                ),
              ),
            ],
          ],
        ),
        UrlaubKarte(v: v),
        SicherungKarte(v: v),
        Karte(
          titel: 'Zurück zum Start',
          kinder: [
            DropdownButtonFormField<int>(
              initialValue: startNach.value,
              decoration: const InputDecoration(labelText: 'Ohne Bedienung nach'),
              dropdownColor: karte2,
              style: normal,
              items: const [
                DropdownMenuItem(value: 0, child: Text('aus')),
                DropdownMenuItem(value: 10, child: Text('10 s')),
                DropdownMenuItem(value: 20, child: Text('20 s')),
                DropdownMenuItem(value: 30, child: Text('30 s')),
                DropdownMenuItem(value: 60, child: Text('1 min')),
                DropdownMenuItem(value: 120, child: Text('2 min')),
                DropdownMenuItem(value: 300, child: Text('5 min')),
              ],
              onChanged: (s) async {
                startNach.value = s!;
                await (await SharedPreferences.getInstance()).setInt('start_nach', s);
              },
            ),
            const SizedBox(height: 8),
            const Text('Gilt nur für dieses Gerät. Unterseiten und Eingaben bleiben mindestens 2 min offen.', style: klein),
          ],
        ),
        Karte(
          titel: 'Verbindung',
          kinder: [
            Zustand(text: v.verbunden ? 'Display verbunden' : (v.fehler ?? 'verbinde …'), ok: v.verbunden),
            Text('Adresse: ${v.adresse}', style: klein),
            const SizedBox(height: 12),
            SizedBox(
              width: double.infinity,
              child: OutlinedButton(onPressed: widget.einrichten, child: const Text('Verbindung ändern')),
            ),
          ],
        ),
        Karte(
          titel: 'Signalstärke',
          kinder: [
            const Text('WLAN zum Router', style: klein),
            SignalZeile(text: 'Display', dbm: v.pumpe['wlan_display'] as num?, funk: false),
            SignalZeile(text: 'Pumpe', dbm: v.pumpe['wlan'] as num?, funk: false),
            SignalZeile(text: 'Licht', dbm: v.licht['wlan'] as num?, funk: false),
            const SizedBox(height: 12),
            const Text('Funk zwischen den Geräten', style: klein),
            SignalZeile(text: 'Display – Pumpe', dbm: v.pumpe['funk'] as num?, funk: true),
            SignalZeile(text: 'Display – Licht', dbm: v.licht['funk'] as num?, funk: true),
            SignalZeile(text: 'Pumpe – Licht', dbm: v.pumpe['funk_licht'] as num?, funk: true),
            const SizedBox(height: 12),
            for (final (name, g) in [('Pumpe', v.pumpe), ('Licht', v.licht)])
              if (g['verbunden'] == true)
                Text('$name: Daten kommen ${ueberWlan(g) ? 'über das WLAN' : 'direkt per Funk'}', style: klein),
          ],
        ),
        const Karte(
          titel: 'Push-Meldungen',
          kinder: [Text('Alarme kommen über ntfy und Telegram, eingerichtet in secrets.yaml.', style: klein)],
        ),
      ],
    );
  }
}
