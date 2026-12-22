import 'package:flutter/material.dart';

import '../stil.dart';
import '../verbindung.dart';

/// „Zurück zum Start nach“ in Sekunden, 0 = aus. Gilt nur für dieses Gerät.
final startNach = ValueNotifier<int>(20);

double? zahl(dynamic w) => w is num ? w.toDouble() : null;

/// Zahl mit Komma, ohne überflüssige Nullen. Fehlt der Wert: „–“.
String zt(dynamic w, [int stellen = 1]) {
  final d = zahl(w);
  if (d == null) return '–';
  var s = d.toStringAsFixed(stellen);
  if (s.contains('.')) s = s.replaceFirst(RegExp(r'\.?0+$'), '');
  return s.replaceAll('.', ',');
}

/// Mengen wie am Display: immer eine Nachkommastelle („1,2 / 2,0 ml“).
String ml(dynamic w) => zahl(w) == null ? '–' : zahl(w)!.toStringAsFixed(1).replaceAll('.', ',');

/// Minute des Tages als HH:MM.
String uhr(int m) => '${(m ~/ 60).toString().padLeft(2, '0')}:${(m % 60).toString().padLeft(2, '0')}';

/// Anbruchdatum der Flasche: Tage seit 1970 (Ortszeit), 0 oder null = unbekannt.
String anbruchText(dynamic w) {
  final t = zahl(w);
  if (t == null || t <= 0) return 'unbekannt';
  final d = DateTime.utc(1970).add(Duration(days: t.round()));
  return '${d.day.toString().padLeft(2, '0')}.${d.month.toString().padLeft(2, '0')}.${d.year}';
}

/// Liest eine Zahl mit Komma oder Punkt.
double? lesen(String s) => double.tryParse(s.trim().replaceAll(',', '.'));

const wochentage = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag'];
const monate = [
  'Januar',
  'Februar',
  'März',
  'April',
  'Mai',
  'Juni',
  'Juli',
  'August',
  'September',
  'Oktober',
  'November',
  'Dezember',
];

/// Wie licht::wetter_text (WMO-Code von Open-Meteo).
String wetterText(int code) {
  if (code < 0) return 'unbekannt';
  if (code == 0) return 'klar';
  if (code == 1) return 'fast klar';
  if (code == 2) return 'teils bewölkt';
  if (code == 3) return 'bedeckt';
  if (code == 45 || code == 48) return 'Nebel';
  if (code >= 51 && code <= 57) return 'Niesel';
  if (code >= 61 && code <= 67) return 'Regen';
  if (code >= 71 && code <= 77) return 'Schnee';
  if (code >= 80 && code <= 82) return 'Schauer';
  if (code >= 85 && code <= 86) return 'Schneeschauer';
  if (code >= 95) return 'Gewitter';
  return 'unbekannt';
}

/// Wie licht::mond_name (Alter in Tagen seit Neumond).
String mondName(double alter) {
  if (alter < 0) return 'unbekannt';
  const namen = [
    'Neumond',
    'zunehmende Sichel',
    'erstes Viertel',
    'zunehmender Mond',
    'Vollmond',
    'abnehmender Mond',
    'letztes Viertel',
    'abnehmende Sichel',
  ];
  return namen[((alter / 29.530588853 * 8) + 0.5).floor() % 8];
}

/// Wetterzeile wie am Display: „teils bewölkt · 38 % Wolken“.
String wetterZeile(Map<String, dynamic> l) {
  if (l['wetter_ok'] != true) return 'keine Wetterdaten, Standardverlauf';
  final code = zahl(l['wetter_code'])?.round() ?? -1;
  return '${wetterText(code)} · ${zt(l['wolken'], 0)} % Wolken';
}

/// Mondzeile: „abnehmende Sichel, 21 %“ oder null.
String? mondZeile(Map<String, dynamic> l) {
  final a = zahl(l['mond_alter']);
  if (a == null || a < 0) return null;
  return '${mondName(a)}, ${zt(l['mond'], 0)} %';
}

/// Name eines Dosierkanals (Lösung) oder „Kanal N“.
String kanalName(Map<String, dynamic> k, int i) =>
    (k['name'] as String?)?.isNotEmpty == true ? k['name'] as String : 'Kanal ${i + 1}';

/// Farbe eines Lichtkanals: Auswahl am Display, bei „automatisch“ aus dem Namen.
Color lichtFarbe(Verbindung v, int kanal, String name) {
  final wahl = v.text('Licht Kanal $kanal Farbe');
  var i = lichtFarbeName.indexWhere((n) => n != 'automatisch' && wahl == n);
  if (i < 1) i = farbeAusName(name);
  return lichtFarbeWert[i < 0 ? 0 : i];
}

/// Befehl ausführen, Fehler unten anzeigen.
Future<bool> ausfuehren(BuildContext context, Future<void> Function() befehl, {String? erfolg}) async {
  final bote = ScaffoldMessenger.of(context);
  try {
    await befehl();
    if (erfolg != null) bote.showSnackBar(SnackBar(content: Text(erfolg, style: normal)));
    return true;
  } catch (e) {
    bote.showSnackBar(SnackBar(content: Text('Fehler: $e', style: normal)));
    return false;
  }
}

/// Rückfrage: Verlassen links („Abbrechen“), Bestätigen rechts.
Future<bool> rueckfrage(BuildContext context, String titel, String text, String ja) async {
  final erg = await showDialog<bool>(
    context: context,
    builder: (c) => AlertDialog(
      title: Text(titel, style: const TextStyle(fontSize: 22, color: textFarbe)),
      content: Text(text, style: normal),
      actionsAlignment: MainAxisAlignment.spaceBetween,
      actions: [
        OutlinedButton(onPressed: () => Navigator.pop(c, false), child: const Text('Abbrechen')),
        FilledButton(onPressed: () => Navigator.pop(c, true), child: Text(ja)),
      ],
    ),
  );
  return erg ?? false;
}

/// Zustand mit Zeichen und Text (nie nur über Farbe).
class Zustand extends StatelessWidget {
  const Zustand({super.key, required this.text, required this.ok});
  final String text;
  final bool? ok; // null = unbekannt

  @override
  Widget build(BuildContext context) {
    final (icon, farbe) = switch (ok) {
      true => (Icons.check_circle, gut),
      false => (Icons.warning_amber_rounded, warnung),
      null => (Icons.help_outline, grau),
    };
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        children: [
          Icon(icon, color: farbe, size: 22),
          const SizedBox(width: 10),
          Expanded(child: Text(text, style: normal)),
        ],
      ),
    );
  }
}

/// Zeile einer Liste wie das Kanal-Menü am Display (Taste über die ganze Breite).
class MenueTaste extends StatelessWidget {
  const MenueTaste({super.key, required this.text, required this.onTap, this.icon});
  final String text;
  final VoidCallback? onTap;
  final IconData? icon;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Material(
        color: karte2,
        borderRadius: BorderRadius.circular(12),
        child: InkWell(
          borderRadius: BorderRadius.circular(12),
          onTap: onTap,
          child: SizedBox(
            height: 56,
            child: Row(
              children: [
                const SizedBox(width: 16),
                if (icon != null) ...[Icon(icon, color: akzent), const SizedBox(width: 12)],
                Expanded(child: Text(text, style: normal)),
                const Icon(Icons.chevron_right, color: grau),
                const SizedBox(width: 8),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
