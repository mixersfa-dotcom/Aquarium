// Findet die App das Display wieder, wenn sich seine Adresse geändert hat?
import 'dart:io';

import 'package:aquarium_app/verbindung.dart';
import 'package:flutter_test/flutter_test.dart';

/// Kleiner Web-Server; liefert seine Adresse mit Port.
Future<String> geraet(void Function(HttpRequest) antwort) async {
  final s = await HttpServer.bind('127.0.0.1', 0);
  addTearDown(() => s.close(force: true));
  s.listen(antwort);
  return '127.0.0.1:${s.port}';
}

void display(HttpRequest r) {
  if (r.headers.value('authorization') == null) {
    r.response.statusCode = 401;
    r.response.headers.set('www-authenticate', 'Digest realm="t", nonce="n", qop="auth"');
    r.response.close();
    return;
  }
  r.response.headers.set('content-type', 'text/event-stream');
  r.response.bufferOutput = false;
  r.response.write('event: state\ndata: {"name":"Test","value":"da"}\n\n');
}

void fremd(HttpRequest r) {
  r.response.headers.set('content-type', 'text/html');
  r.response.write('Drucker');
  r.response.close();
}

void falschesPasswort(HttpRequest r) {
  r.response.statusCode = 401;
  r.response.headers.set('www-authenticate', 'Digest realm="t", nonce="n", qop="auth"');
  r.response.close();
}

Future<void> warten(bool Function() fertig) async {
  final ende = DateTime.now().add(const Duration(seconds: 15));
  while (!fertig() && DateTime.now().isBefore(ende)) {
    await Future<void>.delayed(const Duration(milliseconds: 20));
  }
}

void main() {
  Future<void> findet(String alt, List<String> treffer, String richtig) async {
    String? gemerkt;
    final v = Verbindung(
      adresse: alt,
      benutzer: 'u',
      passwort: 'p',
      neueAdresse: (a) => gemerkt = a,
      suchen: () async => treffer,
    )..starten();
    addTearDown(v.beenden);
    await warten(() => v.text('Test') == 'da');
    expect(v.text('Test'), 'da');
    expect(v.adresse, richtig);
    expect(gemerkt, richtig);
    expect(v.fehler, isNull);
  }

  const tot = '127.0.0.1:1';

  test('alte Adresse antwortet nicht, fremdes Gerät wird übersprungen', () async {
    final d = await geraet(display);
    await findet(tot, [tot, await geraet(fremd), d], d);
  });

  test('unter der alten Adresse antwortet ein anderes Gerät', () async {
    final d = await geraet(display);
    await findet(await geraet(fremd), [d], d);
    await findet(await geraet(falschesPasswort), [d], d);
  });

  test('nichts gefunden: Adresse bleibt, Meldung sagt es', () async {
    var gesucht = 0;
    final v = Verbindung(
      adresse: tot,
      benutzer: 'u',
      passwort: 'p',
      neueAdresse: (_) => fail('darf nichts merken'),
      suchen: () async {
        gesucht++;
        return [];
      },
    )..starten();
    addTearDown(v.beenden);
    await warten(() => gesucht > 0);
    expect(gesucht, 1);
    expect(v.adresse, tot);
    expect(v.fehler, 'Display wird gesucht …');
  });
}
