// Aquarium-App (Android). Spricht nur mit dem Display im Heimnetz.
// Aussehen wie das Display 4.3B (siehe stil.dart).

import 'dart:async';
import 'dart:math';

import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'seiten/dosierung.dart';
import 'seiten/hilfen.dart';
import 'seiten/licht.dart';
import 'seiten/optionen.dart';
import 'seiten/start.dart';
import 'stil.dart';
import 'suche.dart';
import 'verbindung.dart';

const hilfeUrl = 'https://github.com/mixersfa-dotcom/Aquarium/blob/main/doku/anleitung.md';

void main() {
  SystemChrome.setSystemUIOverlayStyle(
    const SystemUiOverlayStyle(
      statusBarColor: hintergrund,
      systemNavigationBarColor: hintergrund,
      statusBarIconBrightness: Brightness.light,
    ),
  );
  runApp(const AquariumApp());
}

class AquariumApp extends StatelessWidget {
  const AquariumApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(title: 'Lumidos', debugShowCheckedModeBanner: false, theme: thema(), home: const Start());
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
    startNach.value = p.getInt('start_nach') ?? startNach.value;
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
    _v = Verbindung(
      adresse: adresse,
      benutzer: benutzer,
      passwort: passwort,
      neueAdresse: (a) async => (await SharedPreferences.getInstance()).setString('adresse', a),
    )..starten();
  }

  Future<void> _einrichten() async {
    final erg = await Navigator.of(
      context,
    ).push<List<String>>(MaterialPageRoute(builder: (_) => EinrichtenSeite(alt: _v)));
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
        body: SafeArea(
          child: Center(
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: Karte(
                kinder: [
                  Center(child: ClipRRect(borderRadius: BorderRadius.circular(20), child: Image.asset('assets/logo.png', width: 96))),
                  const SizedBox(height: 16),
                  const Center(child: Text('Lumidos', style: TextStyle(fontSize: 28))),
                  const SizedBox(height: 8),
                  const Center(child: Text('Noch kein Display verbunden.', style: klein)),
                  const SizedBox(height: 24),
                  SizedBox(
                    width: double.infinity,
                    child: FilledButton(onPressed: _einrichten, child: const Text('Display einrichten')),
                  ),
                ],
              ),
            ),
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
  late final Timer _uhr;
  late final Timer _ruheUhr;
  int _ruhe = 0; // Sekunden ohne Bedienung

  static const _titel = ['Lumidos', 'Dosierung', 'Licht', 'Optionen'];

  @override
  void initState() {
    super.initState();
    _uhr = Timer.periodic(const Duration(seconds: 15), (_) => setState(() {}));
    _ruheUhr = Timer.periodic(const Duration(seconds: 1), (_) => _ruhePruefen());
    // Global, damit auch Unterseiten und Dialoge als Bedienung zählen
    GestureBinding.instance.pointerRouter.addGlobalRoute(_beruehrt);
    HardwareKeyboard.instance.addHandler(_getippt);
  }

  void _beruehrt(PointerEvent _) => _ruhe = 0;

  bool _getippt(KeyEvent _) {
    _ruhe = 0;
    return false;
  }

  /// Ohne Bedienung zurück zur Startseite. Unterseiten, Dialoge und Textfelder
  /// bleiben mindestens 2 min offen, sonst gingen Eingaben verloren (Messbecher ablesen).
  void _ruhePruefen() {
    _ruhe++;
    final nach = startNach.value;
    if (nach == 0) return;
    final nav = Navigator.of(context);
    final eingabe = nav.canPop() || FocusManager.instance.primaryFocus?.context?.widget is EditableText;
    if (_ruhe < (eingabe ? max(nach, 120) : nach)) return;
    if (_seite == 0 && !nav.canPop()) return;
    nav.popUntil((r) => r.isFirst);
    setState(() => _seite = 0);
  }

  @override
  void dispose() {
    _uhr.cancel();
    _ruheUhr.cancel();
    GestureBinding.instance.pointerRouter.removeGlobalRoute(_beruehrt);
    HardwareKeyboard.instance.removeHandler(_getippt);
    super.dispose();
  }

  void _hilfe() {
    showDialog<void>(
      context: context,
      builder: (c) => AlertDialog(
        title: const Text('Hilfe', style: TextStyle(fontSize: 22)),
        content: const SingleChildScrollView(
          child: Text(
            'Start: Uhrzeit, Not-Aus, Dosierung heute, Licht.\n\n'
            'Dosierung: Kanal antippen für Einrichten, Obergrenze und An/Aus.\n\n'
            'Licht: Kanal antippen für das Maximum.\n\n'
            'Optionen: Wetterort und Verbindung zum Display.\n\n'
            'Ausführliche Anleitung:\n$hilfeUrl',
            style: normal,
          ),
        ),
        actions: [OutlinedButton(onPressed: () => Navigator.pop(c), child: const Text('Zurück'))],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: widget.v,
      builder: (context, _) {
        final v = widget.v;
        final seiten = [
          StartSeite(v: v, zuSeite: (i) => setState(() => _seite = i)),
          DosierungSeite(v: v),
          LichtSeite(v: v),
          OptionenSeite(v: v, einrichten: widget.einrichten),
        ];
        final jetzt = DateTime.now();
        return Scaffold(
          body: SafeArea(
            child: Column(
              children: [
                // Kopfzeile wie am Display: Titel, Uhrzeit, Hilfe; darunter der Zustand der Geräte.
                // Bei Not-Aus dunkelrot hinterlegt.
                Container(
                  color: v.pumpe['notaus'] == true ? const Color(0xFF5A1A1D) : hintergrund,
                  child: Column(
                    children: [
                      Padding(
                        padding: const EdgeInsets.fromLTRB(20, 12, 12, 0),
                        child: Row(
                          children: [
                            Expanded(child: Text(_titel[_seite], style: const TextStyle(fontSize: 22))),
                            if (_seite != 0)
                              Text(uhr(jetzt.hour * 60 + jetzt.minute), style: const TextStyle(fontSize: 22)),
                            IconButton(
                              tooltip: 'Hilfe',
                              onPressed: _hilfe,
                              icon: const CircleAvatar(
                                radius: 13,
                                backgroundColor: akzent,
                                child: Text(
                                  '?',
                                  style: TextStyle(color: hintergrund, fontWeight: FontWeight.bold, fontSize: 17),
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                      Padding(
                        padding: const EdgeInsets.fromLTRB(16, 4, 16, 6),
                        child: Row(
                          children: [
                            Punkt(text: 'Pumpe', ok: v.pumpe['verbunden'] as bool?, dbm: v.pumpe[ueberWlan(v.pumpe) ? 'wlan' : 'funk'] as num?, funk: !ueberWlan(v.pumpe)),
                            const SizedBox(width: 8),
                            Punkt(text: 'Licht', ok: v.licht['verbunden'] as bool?, dbm: v.licht[ueberWlan(v.licht) ? 'wlan' : 'funk'] as num?, funk: !ueberWlan(v.licht)),
                            const SizedBox(width: 8),
                            Punkt(
                              text: 'Display',
                              ok: v.verbunden ? true : (v.fehler == null ? null : false),
                              dbm: v.pumpe['wlan_display'] as num?,
                              funk: false,
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
                if (!v.verbunden && v.fehler != null)
                  Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 2),
                    child: Text(v.fehler!, style: const TextStyle(fontSize: 16, color: warnung)),
                  ),
                if (v.verbunden && v.pumpe['befehl_fehlt'] == true)
                  const Padding(
                    padding: EdgeInsets.symmetric(horizontal: 20, vertical: 2),
                    child: Text(
                      'Befehl nicht angekommen: Die Pumpe hat ihn nicht bestätigt.',
                      style: TextStyle(fontSize: 16, color: warnung),
                    ),
                  ),
                Expanded(child: seiten[_seite]),
              ],
            ),
          ),
          bottomNavigationBar: Container(
            decoration: const BoxDecoration(
              border: Border(top: BorderSide(color: linie)),
            ),
            child: NavigationBar(
              backgroundColor: hintergrund,
              indicatorColor: Colors.transparent,
              surfaceTintColor: Colors.transparent,
              height: 68,
              selectedIndex: _seite,
              labelTextStyle: WidgetStateProperty.resolveWith(
                (s) => TextStyle(fontSize: 16, color: s.contains(WidgetState.selected) ? akzent : grau),
              ),
              onDestinationSelected: (i) => setState(() => _seite = i),
              destinations: const [
                NavigationDestination(
                  icon: Icon(Icons.home, color: grau),
                  selectedIcon: Icon(Icons.home, color: akzent),
                  label: 'Start',
                ),
                NavigationDestination(
                  icon: Icon(Icons.water_drop, color: grau),
                  selectedIcon: Icon(Icons.water_drop, color: akzent),
                  label: 'Dosierung',
                ),
                NavigationDestination(
                  icon: Icon(Icons.wb_sunny, color: grau),
                  selectedIcon: Icon(Icons.wb_sunny, color: akzent),
                  label: 'Licht',
                ),
                NavigationDestination(
                  icon: Icon(Icons.settings, color: grau),
                  selectedIcon: Icon(Icons.settings, color: akzent),
                  label: 'Optionen',
                ),
              ],
            ),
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
    final ip = (await displaySuchen()).firstOrNull;
    if (!mounted) return;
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
      appBar: AppBar(title: const Text('Display verbinden', style: TextStyle(fontSize: 22))),
      body: ListView(
        children: [
          Karte(
            titel: 'Verbindung',
            kinder: [
              const Text(
                'Die App spricht nur mit dem Display im Heimnetz. Benutzer und Passwort stehen in '
                'secrets.yaml (web_benutzer, web_passwort).',
                style: klein,
              ),
              const SizedBox(height: 16),
              Row(
                children: [
                  Expanded(
                    child: TextField(
                      controller: _adresse,
                      style: normal,
                      decoration: const InputDecoration(labelText: 'Adresse'),
                    ),
                  ),
                  const SizedBox(width: 8),
                  OutlinedButton(
                    onPressed: _sucht ? null : _suchen,
                    child: _sucht
                        ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2))
                        : const Text('Suchen'),
                  ),
                ],
              ),
              if (_hinweis != null)
                Padding(
                  padding: const EdgeInsets.only(top: 8),
                  child: Text(_hinweis!, style: klein),
                ),
              const SizedBox(height: 16),
              TextField(
                controller: _benutzer,
                style: normal,
                decoration: const InputDecoration(labelText: 'Benutzer'),
              ),
              const SizedBox(height: 16),
              TextField(
                controller: _passwort,
                style: normal,
                obscureText: true,
                decoration: const InputDecoration(labelText: 'Passwort'),
              ),
            ],
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(12, 8, 12, 24),
            child: Row(
              children: [
                Expanded(
                  child: OutlinedButton(onPressed: () => Navigator.pop(context), child: const Text('Abbrechen')),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: FilledButton(
                    onPressed: () {
                      if (_adresse.text.trim().isEmpty || _passwort.text.isEmpty) return;
                      Navigator.pop(context, [_adresse.text.trim(), _benutzer.text.trim(), _passwort.text]);
                    },
                    child: const Text('Verbinden'),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
