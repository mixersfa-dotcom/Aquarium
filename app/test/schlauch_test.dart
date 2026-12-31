import 'package:aquarium_app/seiten/schlauch.dart';
import 'package:aquarium_app/stil.dart';
import 'package:aquarium_app/verbindung.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  Verbindung v({bool verbunden = true}) => Verbindung(adresse: 'test', benutzer: '', passwort: '')
    ..pumpe = {
      'verbunden': verbunden,
      'schlauch_tage': 90,
      'schlauch_vorwarn': 14,
      'k': [
        for (final s in [75, 76, 95, -1]) {'name': 'Eisen', 'schlauch': s},
      ],
    };

  test('Vorwarnung wie am Display', () {
    expect(schlauchFaellig(v()), [2, 3]);
    expect(schlauchRest(v(), 4), null);
    expect(schlauchRestText(-5), '5 Tage überfällig');
    expect(schlauchFaellig(v(verbunden: false)), isEmpty);
  });

  testWidgets('Hinweis öffnet die Seite', (t) async {
    t.view.physicalSize = const Size(900, 3000);
    t.view.devicePixelRatio = 1;
    addTearDown(t.view.reset);
    await t.pumpWidget(MaterialApp(theme: thema(), home: Scaffold(body: SchlauchHinweis(v: v()))));
    await t.tap(find.text('Anzeigen'));
    await t.pumpAndSettle();
    expect(find.text('WECHSELN NACH'), findsOneWidget);
    expect(t.takeException(), null);
  });
}
