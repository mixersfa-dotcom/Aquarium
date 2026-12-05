// Aquarium-App (Android). Spricht nur mit dem Display im Heimnetz.

import 'package:flutter/material.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'seiten/dosierung.dart';
import 'seiten/licht.dart';
import 'seiten/uebersicht.dart';
import 'suche.dart';
import 'verbindung.dart';

const akzent = Color(0xFF13706A);

void main() => runApp(const AquariumApp());

class AquariumApp extends StatelessWidget {
  const AquariumApp({super.key});

  @override
  Widget build(BuildContext context) {
    final schema = ColorScheme.fromSeed(
      seedColor: akzent,
      brightness: Brightness.dark,
      primary: const Color(0xFF4FD1C5),
    );
    return MaterialApp(
      title: 'Aquarium',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: schema,
        useMaterial3: true,
        scaffoldBackgroundColor: const Color(0xFF0E1416),
        cardTheme: const CardThemeData(color: Color(0xFF182124), margin: EdgeInsets.all(8)),
      ),
      home: const Start(),
    );
  }
}

/// Lädt die gespeicherte Verbindung oder zeigt die Einrichtung.
class Start extends StatefulWidget {
  const Start({super.key});

  @override
  State<Start> createState() => _StartState();
}

class _StartState extends State<Start> {
  static const _tresor = FlutterSecureStorage();
  Verbindung? _v;
  bool _laedt = true;

  @override
  void initState() {
    super.initState();
    _laden();
  }

  Future<void> _laden() async {
    final p = await SharedPreferences.getInstance();
    final adresse = p.getString('adresse');
    final benutzer = p.getString('benutzer');
    final passwort = await _tresor.read(key: 'passwort');
    if (adresse != null && benutzer != null && passwort != null) {
      _verbinden(adresse, benutzer, passwort);
    }
    setState(() => _laedt = false);
  }

  void _verbinden(String adresse, String benutzer, String passwort) {
    _v?.dispose();
    _v = Verbindung(adresse: adresse, benutzer: benutzer, passwort: passwort)..starten();
  }

  Future<void> _einrichten() async {
    final erg = await Navigator.of(context).push<List<String>>(
      MaterialPageRoute(builder: (_) => EinrichtenSeite(alt: _v)),
    );
    if (erg == null) return;
    final p = await SharedPreferences.getInstance();
    await p.setString('adresse', erg[0]);
    await p.setString('benutzer', erg[1]);
    await _tresor.write(key: 'passwort', value: erg[2]);
    setState(() => _verbinden(erg[0], erg[1], erg[2]));
  }

  @override
  Widget build(BuildContext context) {
    if (_laedt) return const Scaffold(body: Center(child: CircularProgressIndicator()));
    final v = _v;
    if (v == null) {
      return Scaffold(
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(32),
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              const Icon(Icons.water, size: 64),
              const SizedBox(height: 16),
              const Text('Noch kein Display verbunden.', style: TextStyle(fontSize: 18)),
              const SizedBox(height: 24),
              FilledButton(onPressed: _einrichten, child: const Text('Display einrichten')),
            ]),
          ),
        ),
      );
    }
    return Haupt(v: v, einrichten: _einrichten);
  }
}

class Haupt extends StatefulWidget {
  const Haupt({super.key, required this.v, required this.einrichten});
  final Verbindung v;
  final VoidCallback einrichten;

  @override
  State<Haupt> createState() => _HauptState();
}

class _HauptState extends State<Haupt> {
  int _seite = 0;

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: widget.v,
      builder: (context, _) {
        final v = widget.v;
        final seiten = [UebersichtSeite(v: v), DosierungSeite(v: v), LichtSeite(v: v)];
        return Scaffold(
          appBar: AppBar(
            title: const Text('Aquarium'),
            actions: [
              Padding(
                padding: const EdgeInsets.only(right: 4),
                child: Chip(
                  avatar: Icon(v.verbunden ? Icons.wifi : Icons.wifi_off, size: 18),
                  label: Text(v.verbunden ? 'Display verbunden' : (v.fehler ?? 'Verbinde …')),
                ),
              ),
              IconButton(
                tooltip: 'Verbindung',
                icon: const Icon(Icons.settings),
                onPressed: widget.einrichten,
              ),
            ],
          ),
          body: SafeArea(child: seiten[_seite]),
          bottomNavigationBar: NavigationBar(
            selectedIndex: _seite,
            onDestinationSelected: (i) => setState(() => _seite = i),
            destinations: const [
              NavigationDestination(icon: Icon(Icons.dashboard_outlined), label: 'Übersicht'),
              NavigationDestination(icon: Icon(Icons.science_outlined), label: 'Dosierung'),
              NavigationDestination(icon: Icon(Icons.light_mode_outlined), label: 'Licht'),
            ],
          ),
        );
      },
    );
  }
}

/// Adresse, Benutzer und Passwort des Displays.
class EinrichtenSeite extends StatefulWidget {
  const EinrichtenSeite({super.key, this.alt});
  final Verbindung? alt;

  @override
  State<EinrichtenSeite> createState() => _EinrichtenSeiteState();
}

class _EinrichtenSeiteState extends State<EinrichtenSeite> {
  late final _adresse = TextEditingController(text: widget.alt?.adresse ?? displayName);
  late final _benutzer = TextEditingController(text: widget.alt?.benutzer ?? 'aquarium');
  final _passwort = TextEditingController();
  bool _sucht = false;
  String? _hinweis;

  Future<void> _suchen() async {
    setState(() {
      _sucht = true;
      _hinweis = null;
    });
    final ip = await displaySuchen();
    setState(() {
      _sucht = false;
      if (ip != null) {
        _adresse.text = ip;
        _hinweis = 'Display gefunden: $ip';
      } else {
        _hinweis = 'Nicht gefunden. Bitte die Adresse aus dem Router eintragen.';
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Display verbinden')),
      body: ListView(padding: const EdgeInsets.all(16), children: [
        const Text('Die App spricht nur mit dem Display im Heimnetz. '
            'Benutzer und Passwort stehen in secrets.yaml (web_benutzer, web_passwort).'),
        const SizedBox(height: 16),
        Row(children: [
          Expanded(
            child: TextField(
              controller: _adresse,
              decoration: const InputDecoration(labelText: 'Adresse', border: OutlineInputBorder()),
            ),
          ),
          const SizedBox(width: 8),
          OutlinedButton.icon(
            onPressed: _sucht ? null : _suchen,
            icon: _sucht
                ? const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2))
                : const Icon(Icons.search),
            label: const Text('Suchen'),
          ),
        ]),
        if (_hinweis != null) Padding(padding: const EdgeInsets.only(top: 8), child: Text(_hinweis!)),
        const SizedBox(height: 16),
        TextField(
          controller: _benutzer,
          decoration: const InputDecoration(labelText: 'Benutzer', border: OutlineInputBorder()),
        ),
        const SizedBox(height: 16),
        TextField(
          controller: _passwort,
          obscureText: true,
          decoration: const InputDecoration(labelText: 'Passwort', border: OutlineInputBorder()),
        ),
        const SizedBox(height: 24),
        Row(children: [
          OutlinedButton(onPressed: () => Navigator.pop(context), child: const Text('Abbrechen')),
          const Spacer(),
          FilledButton(
            onPressed: () {
              if (_adresse.text.trim().isEmpty || _passwort.text.isEmpty) return;
              Navigator.pop(context, [_adresse.text.trim(), _benutzer.text.trim(), _passwort.text]);
            },
            child: const Text('Verbinden'),
          ),
        ]),
      ]),
    );
  }
}
