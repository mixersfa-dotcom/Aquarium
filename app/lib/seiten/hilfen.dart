import 'package:flutter/material.dart';

/// Kanalfarben wie am Display: 1 Hellblau, 2 Violett, 3 Türkis, 4 Pink.
const kanalFarben = [Color(0xFF7CC4FA), Color(0xFFB794F6), Color(0xFF4FD1C5), Color(0xFFF687B3)];

double? zahl(dynamic w) => w is num ? w.toDouble() : null;

/// Zahl mit Komma, ohne überflüssige Nullen. Fehlt der Wert: „–“.
String zt(dynamic w, [int stellen = 1]) {
  final d = zahl(w);
  if (d == null) return '–';
  var s = d.toStringAsFixed(stellen);
  if (s.contains('.')) s = s.replaceFirst(RegExp(r'\.?0+$'), '');
  return s.replaceAll('.', ',');
}

/// Minute des Tages als HH:MM.
String uhr(int m) => '${(m ~/ 60).toString().padLeft(2, '0')}:${(m % 60).toString().padLeft(2, '0')}';

/// Liest eine Zahl mit Komma oder Punkt.
double? lesen(String s) => double.tryParse(s.trim().replaceAll(',', '.'));

/// Befehl ausführen, Fehler unten anzeigen.
Future<bool> ausfuehren(BuildContext context, Future<void> Function() befehl, {String? erfolg}) async {
  final bote = ScaffoldMessenger.of(context);
  try {
    await befehl();
    if (erfolg != null) bote.showSnackBar(SnackBar(content: Text(erfolg)));
    return true;
  } catch (e) {
    bote.showSnackBar(SnackBar(content: Text('Fehler: $e')));
    return false;
  }
}

/// Rückfrage: Verlassen links („Abbrechen“), Bestätigen rechts.
Future<bool> rueckfrage(BuildContext context, String titel, String text, String ja) async {
  final erg = await showDialog<bool>(
    context: context,
    builder: (c) => AlertDialog(
      title: Text(titel),
      content: Text(text),
      actionsAlignment: MainAxisAlignment.spaceBetween,
      actions: [
        OutlinedButton(onPressed: () => Navigator.pop(c, false), child: const Text('Abbrechen')),
        FilledButton(onPressed: () => Navigator.pop(c, true), child: Text(ja)),
      ],
    ),
  );
  return erg ?? false;
}

class Karte extends StatelessWidget {
  const Karte({super.key, required this.titel, required this.kinder});
  final String titel;
  final List<Widget> kinder;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(titel.toUpperCase(),
              style: const TextStyle(fontSize: 13, letterSpacing: 1.2, color: Colors.white70)),
          const SizedBox(height: 8),
          ...kinder,
        ]),
      ),
    );
  }
}

/// Zustand mit Zeichen und Text (nie nur über Farbe).
class Zustand extends StatelessWidget {
  const Zustand({super.key, required this.text, required this.ok});
  final String text;
  final bool? ok; // null = unbekannt

  @override
  Widget build(BuildContext context) {
    final (icon, farbe) = switch (ok) {
      true => (Icons.check_circle, const Color(0xFF68D391)),
      false => (Icons.warning_amber_rounded, const Color(0xFFF6AD55)),
      null => (Icons.help_outline, Colors.white54),
    };
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 3),
      child: Row(children: [
        Icon(icon, color: farbe, size: 20),
        const SizedBox(width: 8),
        Expanded(child: Text(text, style: const TextStyle(fontSize: 16))),
      ]),
    );
  }
}
