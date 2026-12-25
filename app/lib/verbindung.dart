// Verbindung zum Display (Zentrale) über den ESPHome-Web-Server, Version 3.
//
// - Anmeldung: HTTP-Digest (Benutzer und Passwort wie in secrets.yaml am Display).
// - Live-Werte: Server-Sent Events unter /events.
// - Befehle: POST auf /<domain>/<Name der Entität>/<aktion>.
//
// Die App spricht nur mit dem Display, nie direkt mit Pumpe oder Lichtsteuerung.

import 'dart:async';
import 'dart:convert';
import 'dart:math';

import 'package:crypto/crypto.dart';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;

import 'suche.dart';

class Verbindung extends ChangeNotifier {
  Verbindung({
    required this.adresse,
    required this.benutzer,
    required this.passwort,
    this.neueAdresse,
    this.suchen = displaySuchen,
  });

  /// Wird gerufen, wenn das Display unter einer anderen Adresse gefunden wurde.
  final void Function(String adresse)? neueAdresse;
  final Future<List<String>> Function() suchen;

  String adresse; // z. B. aquarium-display.local oder 192.168.1.50
  final String benutzer;
  final String passwort;

  /// Letzter Stand jeder Entität, Schlüssel = Name (wie am Display).
  final Map<String, Map<String, dynamic>> werte = {};

  /// Status von Pumpe und Licht (JSON aus "App Status Pumpe/Licht").
  Map<String, dynamic> pumpe = {};
  Map<String, dynamic> licht = {};

  /// Echter Lichtverlauf heute: 288 Werte (je 5 Minuten ab 0:00), null = kein Wert.
  List<int?> lichtVerlauf = const [];

  bool verbunden = false;
  String? fehler;

  final _zufall = Random.secure();
  Map<String, String>? _anfrage; // letzte Digest-Aufforderung des Servers
  int _nc = 0;
  http.Client? _ereignisClient;
  bool _beendet = false;

  Uri _uri(String pfad, {Map<String, String>? abfrage, String? ziel}) {
    final basis = Uri.parse('http://${ziel ?? adresse}');
    return Uri(
      scheme: 'http',
      host: basis.host,
      port: basis.hasPort ? basis.port : 80,
      path: pfad,
      queryParameters: (abfrage == null || abfrage.isEmpty) ? null : abfrage,
    );
  }

  // ------------------------------------------------------------ Digest

  static String _md5(String s) => md5.convert(utf8.encode(s)).toString();

  static Map<String, String> _lesen(String kopf) {
    final erg = <String, String>{};
    final re = RegExp(r'(\w+)=(?:"([^"]*)"|([^,\s]*))');
    for (final m in re.allMatches(kopf)) {
      erg[m.group(1)!.toLowerCase()] = m.group(2) ?? m.group(3) ?? '';
    }
    return erg;
  }

  String? _kopf(String methode, Uri uri) {
    final a = _anfrage;
    if (a == null) return null;
    final pfad = uri.hasQuery ? '${uri.path}?${uri.query}' : uri.path;
    final realm = a['realm'] ?? '';
    final nonce = a['nonce'] ?? '';
    final ha1 = _md5('$benutzer:$realm:$passwort');
    final ha2 = _md5('$methode:$pfad');
    final opaque = a['opaque'] != null ? ', opaque="${a['opaque']}"' : '';
    final qop = (a['qop'] ?? '').split(',').map((e) => e.trim()).toList();
    if (qop.contains('auth')) {
      _nc++;
      final nc = _nc.toRadixString(16).padLeft(8, '0');
      final cnonce = List.generate(16, (_) => _zufall.nextInt(16).toRadixString(16)).join();
      final antwort = _md5('$ha1:$nonce:$nc:$cnonce:auth:$ha2');
      return 'Digest username="$benutzer", realm="$realm", nonce="$nonce", uri="$pfad", '
          'algorithm=MD5, qop=auth, nc=$nc, cnonce="$cnonce", response="$antwort"$opaque';
    }
    final antwort = _md5('$ha1:$nonce:$ha2');
    return 'Digest username="$benutzer", realm="$realm", nonce="$nonce", uri="$pfad", '
        'algorithm=MD5, response="$antwort"$opaque';
  }

  /// Sendet eine Anfrage; bei 401 einmal mit neuer Digest-Aufforderung wiederholen.
  Future<http.StreamedResponse> _senden(http.Client client, String methode, Uri uri) async {
    for (var versuch = 0; versuch < 2; versuch++) {
      final req = http.Request(methode, uri);
      final k = _kopf(methode, uri);
      if (k != null) req.headers['Authorization'] = k;
      final antwort = await client.send(req).timeout(const Duration(seconds: 10));
      if (antwort.statusCode != 401 || versuch == 1) return antwort;
      final aufforderung = antwort.headers['www-authenticate'] ?? '';
      await antwort.stream.drain<void>();
      if (!aufforderung.toLowerCase().startsWith('digest')) return antwort;
      _anfrage = _lesen(aufforderung);
      _nc = 0;
    }
    throw StateError('unerreichbar');
  }

  // ------------------------------------------------------------ Live-Werte

  void starten() {
    _beendet = false;
    unawaited(_ereignisSchleife());
  }

  static bool _istEreignisStrom(http.StreamedResponse a) =>
      a.statusCode == 200 && (a.headers['content-type'] ?? '').startsWith('text/event-stream');

  /// Sucht das Display unter seinem Namen. Eine andere Adresse gilt erst, wenn
  /// dort die Anmeldung klappt und die Live-Werte kommen.
  Future<bool> _neuSuchen() async {
    for (final a in await suchen()) {
      if (_beendet) return false;
      if (a == adresse) continue;
      final client = http.Client();
      try {
        final antwort = await _senden(client, 'GET', _uri('/events', ziel: a)).timeout(const Duration(seconds: 5));
        if (_beendet || !_istEreignisStrom(antwort)) continue;
        adresse = a;
        neueAdresse?.call(a);
        return true;
      } catch (_) {
        // nicht das Display, nächste Adresse
      } finally {
        client.close();
      }
    }
    return false;
  }

  Future<void> _ereignisSchleife() async {
    while (!_beendet) {
      final client = http.Client();
      _ereignisClient = client;
      try {
        final antwort = await _senden(client, 'GET', _uri('/events'));
        if (antwort.statusCode == 401) {
          fehler = 'Benutzer oder Passwort falsch';
          verbunden = false;
          notifyListeners();
          await antwort.stream.drain<void>();
          // Unter der alten Adresse kann inzwischen ein anderes Gerät antworten.
          if (await _neuSuchen()) continue;
          await Future<void>.delayed(const Duration(seconds: 15));
          continue;
        }
        if (!_istEreignisStrom(antwort)) {
          throw http.ClientException('Antwort ${antwort.statusCode}');
        }
        verbunden = true;
        fehler = null;
        notifyListeners();
        String ereignis = '';
        final daten = StringBuffer();
        await for (final zeile
            in antwort.stream
                .transform(utf8.decoder)
                .transform(const LineSplitter())
                .timeout(const Duration(seconds: 40))) {
          if (zeile.isEmpty) {
            _ereignis(ereignis, daten.toString());
            ereignis = '';
            daten.clear();
          } else if (zeile.startsWith('event:')) {
            ereignis = zeile.substring(6).trim();
          } else if (zeile.startsWith('data:')) {
            if (daten.isNotEmpty) daten.write('\n');
            daten.write(zeile.substring(5).trimLeft());
          }
        }
        throw http.ClientException('Verbindung beendet');
      } catch (e) {
        if (_beendet) break;
        // Nach einem Abriss erst neu verbinden, erst danach suchen.
        final abriss = verbunden;
        verbunden = false;
        fehler = abriss ? 'Display nicht erreichbar' : 'Display wird gesucht …';
        notifyListeners();
        if (!abriss && await _neuSuchen()) continue;
      } finally {
        client.close();
      }
      await Future<void>.delayed(const Duration(seconds: 3));
    }
  }

  void _ereignis(String art, String daten) {
    if (art != 'state' || daten.isEmpty) return;
    try {
      final j = jsonDecode(daten) as Map<String, dynamic>;
      // Den vollen Namen schickt das Display nur beim Verbindungsaufbau.
      // Aktualisierungen tragen nur die Kennung "domain/Name".
      var name = (j['name'] ?? '') as String;
      if (name.isEmpty) {
        final id = (j['id'] ?? '') as String;
        final i = id.indexOf('/');
        name = i >= 0 ? id.substring(i + 1) : id;
      }
      if (name.isEmpty) return;
      werte[name] = {...?werte[name], ...j};
      if (j.containsKey('value') && !j.containsKey('state')) werte[name]!.remove('state');
      if (name == 'App Lichtverlauf') {
        final roh = j['value'] ?? j['state'];
        if (roh is String && roh.contains(',')) {
          lichtVerlauf = roh.split(',').map((e) => int.tryParse(e)).toList();
        }
      }
      if (name == 'App Status Pumpe' || name == 'App Status Licht') {
        final roh = j['value'] ?? j['state'];
        if (roh is String && roh.startsWith('{')) {
          final status = jsonDecode(roh) as Map<String, dynamic>;
          if (name == 'App Status Pumpe') {
            pumpe = status;
          } else {
            licht = status;
          }
        }
      }
      notifyListeners();
    } catch (_) {
      // Unlesbares Ereignis überspringen
    }
  }

  void beenden() {
    _beendet = true;
    _ereignisClient?.close();
  }

  @override
  void dispose() {
    beenden();
    super.dispose();
  }

  // ------------------------------------------------------------ Befehle

  Future<void> _befehl(String domain, String name, String aktion, [Map<String, String>? abfrage]) async {
    final client = http.Client();
    try {
      final antwort = await _senden(client, 'POST', _uri('/$domain/$name/$aktion', abfrage: abfrage));
      await antwort.stream.drain<void>();
      if (antwort.statusCode == 401) throw Exception('Benutzer oder Passwort falsch');
      if (antwort.statusCode != 200) {
        throw Exception('Display antwortet mit ${antwort.statusCode} ($name)');
      }
    } finally {
      client.close();
    }
  }

  Future<void> zahlSetzen(String name, num wert) => _befehl('number', name, 'set', {'value': wert.toString()});

  Future<void> textSetzen(String name, String wert) => _befehl('text', name, 'set', {'value': wert});

  Future<void> taste(String name) => _befehl('button', name, 'press');

  Future<void> auswahl(String name, String option) => _befehl('select', name, 'set', {'option': option});

  // ------------------------------------------------------------ Lesen

  /// Neues Maximum eines Lichtkanals sofort anzeigen, bis die Lichtsteuerung
  /// es bestätigt (kommt mit dem nächsten Status vom Display).
  void lichtMaxLokal(int index, double wert) {
    final k = licht['k'];
    if (k is List && index < k.length && k[index] is Map) {
      (k[index] as Map)['max'] = wert;
      notifyListeners();
    }
  }

  String text(String name) {
    final w = werte[name];
    if (w == null) return '';
    return (w['state'] ?? w['value'] ?? '').toString();
  }
}
