// Optionen wie am Display: Wetterort, Aquarium (Wassertyp), Verbindung.

import 'package:flutter/material.dart';

import '../stil.dart';
import '../verbindung.dart';
import 'hilfen.dart';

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
        const Karte(
          titel: 'Push-Meldungen',
          kinder: [Text('Alarme kommen über die App „ntfy“. Thema siehe secrets.yaml (ntfy_thema).', style: klein)],
        ),
      ],
    );
  }
}
