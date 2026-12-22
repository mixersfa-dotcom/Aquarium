import 'package:aquarium_app/main.dart';
import 'package:aquarium_app/seiten/dosierung.dart';
import 'package:aquarium_app/seiten/hilfen.dart';
import 'package:aquarium_app/stil.dart';
import 'package:aquarium_app/verbindung.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

// Zurück zum Start ohne Bedienung und antippbare Kacheln. Ohne Netz: Verbindung nicht gestartet.
void main() {
  int seite(WidgetTester t) => t.widget<NavigationBar>(find.byType(NavigationBar, skipOffstage: false)).selectedIndex;

  Future<void> starten(WidgetTester t) async {
    SharedPreferences.setMockInitialValues({});
    t.view.physicalSize = const Size(600, 3000); // breiter als echt, die Testschrift läuft weiter
    t.view.devicePixelRatio = 1;
    addTearDown(t.view.reset);
    startNach.value = 20;
    final v = Verbindung(adresse: 'test', benutzer: '', passwort: '')
      ..pumpe = {
        'k': [
          for (var i = 0; i < 4; i++) {'name': 'Eisen$i', 'heute': 1, 'menge': 2},
        ],
      };
    await t.pumpWidget(
      MaterialApp(
        theme: thema(),
        home: Haupt(v: v, einrichten: () {}),
      ),
    );
  }

  testWidgets('Hauptseite: zurück nach 20 s, Berührung startet neu', (t) async {
    await starten(t);
    await t.tap(find.text('LICHT'));
    await t.pump();
    expect(seite(t), 2);
    await t.pump(const Duration(seconds: 15));
    await t.tapAt(const Offset(5, 5));
    await t.pump(const Duration(seconds: 15));
    expect(seite(t), 2);
    await t.pump(const Duration(seconds: 6));
    expect(seite(t), 0);
  });

  testWidgets('Ring öffnet Kanal-Menü, das 2 min offen bleibt', (t) async {
    await starten(t);
    await t.tap(find.text('Eisen1'));
    await t.pumpAndSettle();
    expect(seite(t), 1);
    final nav = t.state<NavigatorState>(find.byType(Navigator));
    expect(nav.canPop(), true);
    await t.pump(const Duration(seconds: 100));
    expect(nav.canPop(), true);
    await t.pump(const Duration(seconds: 25));
    await t.pumpAndSettle();
    expect(nav.canPop(), false);
    expect(seite(t), 0);
  });

  testWidgets('Einstellung "aus" bleibt auf der Seite', (t) async {
    await starten(t);
    await t.tap(find.text('Optionen'));
    await t.pump();
    await t.tap(find.text('20 s'));
    await t.pumpAndSettle();
    await t.tap(find.text('aus').last);
    await t.pumpAndSettle();
    expect(startNach.value, 0);
    await t.pump(const Duration(minutes: 10));
    expect(seite(t), 3);
  });

  testWidgets('Dosierkarten schneiden die Statuszeile nicht ab', (t) async {
    t.view.physicalSize = const Size(400, 1400);
    t.view.devicePixelRatio = 1;
    addTearDown(t.view.reset);
    final v = Verbindung(adresse: 'test', benutzer: '', passwort: '')
      ..pumpe = {
        'rampe_tage': 7,
        'k': [
          for (var i = 0; i < 4; i++) {'heute': 0, 'menge': 2.1, 'rampe': 1, 'kal_fehlt': true},
        ],
      };
    await t.pumpWidget(
      MaterialApp(
        theme: thema(),
        home: Scaffold(body: DosierungSeite(v: v)),
      ),
    );
    expect(t.takeException(), null);
    final status = find.text('Kalibrierung fehlt');
    expect(status, findsNWidgets(4));
    for (var i = 0; i < 4; i++) {
      final karte = find.ancestor(of: status.at(i), matching: find.byType(InkWell)).first;
      expect(t.getRect(status.at(i)).bottom, lessThan(t.getRect(karte).bottom));
    }
  });
}
