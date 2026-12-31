// Dosierung wie am 4.3B: vier Kanal-Karten, Antippen öffnet das Kanal-Menü.
//
// Sicherheit: Die App prüft die Grenzen, die Display und Pumpe ohnehin
// durchsetzen. Eine höhere Obergrenze gibt es nur nach ausdrücklicher
// Rückfrage („Obergrenze anheben? … Ist die Menge richtig?“).

import 'dart:math';

import 'package:flutter/material.dart';

import '../stil.dart';
import '../verbindung.dart';
import 'dosierzeiten.dart';
import 'einschleichen.dart';
import 'hilfen.dart';
import 'schlauch.dart';

Map<String, dynamic> kanalDaten(Verbindung v, int kanal) {
  final l = (v.pumpe['k'] as List?) ?? const [];
  return l.length >= kanal ? l[kanal - 1] as Map<String, dynamic> : const {};
}

class DosierungSeite extends StatelessWidget {
  const DosierungSeite({super.key, required this.v});
  final Verbindung v;

  @override
  Widget build(BuildContext context) {
    final kanaele = (v.pumpe['k'] as List?) ?? const [];
    if (kanaele.isEmpty) {
      return ListView(
        children: const [
          Karte(kinder: [Text('Noch keine Werte von der Pumpe.', style: klein)]),
        ],
      );
    }
    final lauf = (zahl(v.pumpe['lauf']) ?? 0).round();
    final n = min(kanaele.length, 4);
    // Höhe nach Inhalt (kein festes Raster), sonst wird die Statuszeile abgeschnitten
    return ListView(
      padding: const EdgeInsets.all(12),
      children: [
        for (var i = 0; i < n; i += 2)
          Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: IntrinsicHeight(
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                spacing: 12,
                children: [
                  for (var j = i; j < i + 2; j++)
                    Expanded(
                      child: j < n
                          ? _karte(context, j, kanaele[j] as Map<String, dynamic>, lauf == j + 1)
                          : const SizedBox(),
                    ),
                ],
              ),
            ),
          ),
        MenueTaste(
          text: 'Dosierzeiten aller Kanäle',
          icon: Icons.schedule,
          onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => DosierzeitenSeite(v: v))),
        ),
        MenueTaste(
          text: 'Einschleichen',
          icon: Icons.stairs,
          onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => EinschleichenSeite(v: v))),
        ),
        MenueTaste(
          text: 'Schlauchwechsel',
          icon: Icons.build_outlined,
          onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => SchlauchSeite(v: v))),
        ),
      ],
    );
  }

  Widget _karte(BuildContext context, int i, Map<String, dynamic> k, bool laeuft) {
    final aktiv = k['aktiv'] != false;
    final heute = zahl(k['heute']) ?? 0;
    // Heute wirksame Menge (Einschleich-Rampe, Urlaub), sonst die Tagesmenge
    final menge = zahl(k['wirk']) ?? zahl(k['menge']) ?? 0;
    final rampeTag = (zahl(k['rampe']) ?? 0).round();
    final urPct = zahl(v.pumpe['ur_pct']);
    final hinweis = rampeTag >= 1
        ? 'Einschleichen $rampeTag/${zt(v.pumpe['rampe_tage'], 0)}'
        : (zahl(v.pumpe['ur_bis']) ?? 0) > 0 && urPct != null
            ? 'Urlaub ${zt(urPct, 0)} %'
            : null;
    final anteil = menge > 0 ? heute / menge : 0.0;
    final fertig = menge > 0 && heute >= menge - 0.005;
    final farbe = kanalFarben[i];
    final (String status, Color sf) = !aktiv
        ? ('deaktiviert', grau)
        : k['ueber_max'] == true
        ? ('über Obergrenze!', warnung)
        : k['kal_fehlt'] == true
        ? ('Kalibrierung fehlt', warnung)
        : laeuft
        ? ('dosiert gerade', lesbar(akzent, karte))
        : fertig
        ? ('Tagesmenge erreicht', lesbar(gut, karte))
        : ('', grau);
    return Material(
      color: karte,
      borderRadius: BorderRadius.circular(14),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: () => Navigator.of(context).push(
          MaterialPageRoute(
            builder: (_) => KanalMenue(v: v, kanal: i + 1),
          ),
        ),
        child: Column(
          children: [
            Container(height: 4, color: aktiv ? farbe : grau),
            const SizedBox(height: 12),
            Text('Kanal ${i + 1}', style: TextStyle(fontSize: 18, color: aktiv ? lesbar(farbe, karte) : grau)),
            const SizedBox(height: 10),
            Ring(
              anteil: aktiv ? anteil : 0,
              farbe: fertig ? gut : farbe,
              groesse: 112,
              mitte: Text(aktiv ? '${(anteil * 100).round()} %' : 'aus', style: const TextStyle(fontSize: 20)),
            ),
            const SizedBox(height: 12),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 8),
              child: Text(
                kanalName(k, i),
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: TextStyle(fontSize: 21, fontWeight: FontWeight.w600, color: aktiv ? textFarbe : grau),
              ),
            ),
            const SizedBox(height: 6),
            Text('${ml(heute)} / ${ml(menge)} ml', style: klein),
            if (hinweis != null) Text(hinweis, style: klein),
            const SizedBox(height: 6),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 8),
              child: Text(
                status,
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 18, color: sf),
              ),
            ),
            const SizedBox(height: 12),
          ],
        ),
      ),
    );
  }
}

/// Unterseite mit Kopfzeile wie am Display und „Zurück“ unten links.
class Unterseite extends StatelessWidget {
  const Unterseite({super.key, required this.titel, required this.kinder, this.unten});
  final String titel;
  final List<Widget> kinder;
  final Widget? unten;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 16, 20, 4),
              child: Row(
                children: [Expanded(child: Text(titel, style: const TextStyle(fontSize: 22)))],
              ),
            ),
            Expanded(
              child: ListView(padding: const EdgeInsets.only(top: 4), children: kinder),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(12, 8, 12, 12),
              child:
                  unten ??
                  Row(
                    children: [
                      Expanded(
                        child: OutlinedButton(onPressed: () => Navigator.pop(context), child: const Text('Zurück')),
                      ),
                      const Spacer(),
                    ],
                  ),
            ),
          ],
        ),
      ),
    );
  }
}

/// Kanal-Menü wie am Display.
class KanalMenue extends StatelessWidget {
  const KanalMenue({super.key, required this.v, required this.kanal});
  final Verbindung v;
  final int kanal;

  Future<void> _schalten(BuildContext context, bool aktiv) async {
    if (aktiv &&
        !await rueckfrage(
          context,
          'Kanal $kanal aktivieren?',
          'Der Kanal dosiert danach wieder nach seinem Zeitplan.',
          'Aktivieren',
        )) {
      return;
    }
    if (!context.mounted) return;
    await ausfuehren(context, () async {
      await v.zahlSetzen('App Kanal', kanal);
      await v.taste(aktiv ? 'App Kanal aktivieren' : 'App Kanal deaktivieren');
    }, erfolg: aktiv ? 'Kanal $kanal aktiviert' : 'Kanal $kanal deaktiviert');
  }

  Future<void> _drehen(BuildContext context, bool umkehren) async {
    if (!await rueckfrage(
      context,
      umkehren ? 'Drehrichtung von Kanal $kanal umkehren?' : 'Drehrichtung von Kanal $kanal auf normal?',
      'Falsch herum saugt die Pumpe Aquarienwasser in die Flasche. Gilt für Gaben, Füllen, Ansaugen, '
          'Kalibrieren und Entleeren. Danach kurz ansaugen und die Richtung prüfen.',
      umkehren ? 'Umkehren' : 'Normal',
    )) {
      return;
    }
    if (!context.mounted) return;
    await ausfuehren(context, () async {
      await v.zahlSetzen('App Kanal', kanal);
      await v.taste(umkehren ? 'App Drehrichtung umkehren' : 'App Drehrichtung normal');
    }, erfolg: 'Drehrichtung an die Pumpe gesendet');
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: v,
      builder: (context, _) {
        final k = kanalDaten(v, kanal);
        final richtung = zahl(k['richtung']);
        final aktiv = k['aktiv'] != false;
        final vl = zahl(k['vorlauf']) ?? -1;
        final e = zahl(k['erste']), l = zahl(k['letzte']);
        final zeit = vl >= 5
            ? '${vl.round()} min vor Licht-an'
            : (e == null || e < 0)
            ? '–'
            : (l == null || l <= e)
            ? 'um ${uhr(e.round())}'
            : '${uhr(e.round())} bis ${uhr(l.round())}';
        return Unterseite(
          titel: 'Kanal $kanal · ${kanalName(k, kanal - 1)}',
          kinder: [
            Karte(
              titel: 'Jetzt',
              kinder: [
                _zeile('Tagesmenge', '${ml(k['menge'])} ml'),
                _zeile('Obergrenze', '${ml(k['max'])} ml'),
                _zeile('Heute gedosiert', '${ml(k['heute'])} ml'),
                _zeile('Dosierzeit', zeit),
                _zeile('Rest in der Flasche', '${zt(k['rest'], 0)} ml'),
                _zeile('Flasche angebrochen am', anbruchText(k['anbruch'])),
                Zustand(text: aktiv ? 'Kanal aktiv' : 'Kanal deaktiviert', ok: aktiv),
              ],
            ),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 12),
              child: Column(
                children: [
                  SizedBox(
                    width: double.infinity,
                    child: FilledButton(
                      onPressed: !v.verbunden
                          ? null
                          : () => Navigator.of(context).push(
                              MaterialPageRoute(
                                builder: (_) => EinrichtenSeite(v: v, kanal: kanal),
                              ),
                            ),
                      child: const Text('Dosierung einrichten'),
                    ),
                  ),
                  const SizedBox(height: 4),
                  MenueTaste(
                    text: 'Obergrenze ändern',
                    onTap: !v.verbunden
                        ? null
                        : () => Navigator.of(context).push(
                            MaterialPageRoute(
                              builder: (_) => ObergrenzeSeite(v: v, kanal: kanal),
                            ),
                          ),
                  ),
                  MenueTaste(
                    text: aktiv ? 'Kanal deaktivieren' : 'Kanal aktivieren',
                    onTap: !v.verbunden ? null : () => _schalten(context, !aktiv),
                  ),
                  // Bei laufendem Motor lehnt die Pumpe die Umstellung ab.
                  MenueTaste(
                    text: 'Drehrichtung: ${richtung == null ? 'unbekannt' : richtung == 1 ? 'umgekehrt' : 'normal'}',
                    onTap: !v.verbunden || v.pumpe['verbunden'] != true || richtung == null || zahl(v.pumpe['lauf']) != 0
                        ? null
                        : () => _drehen(context, richtung != 1),
                  ),
                ],
              ),
            ),
          ],
        );
      },
    );
  }

  Widget _zeile(String a, String b) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 3),
    child: Row(
      children: [
        Expanded(child: Text(a, style: klein)),
        Text(b, style: normal),
      ],
    ),
  );
}

/// Obergrenze ändern. Anheben nur nach Rückfrage.
class ObergrenzeSeite extends StatefulWidget {
  const ObergrenzeSeite({super.key, required this.v, required this.kanal});
  final Verbindung v;
  final int kanal;

  @override
  State<ObergrenzeSeite> createState() => _ObergrenzeSeiteState();
}

class _ObergrenzeSeiteState extends State<ObergrenzeSeite> {
  late final _max = TextEditingController(text: ml(kanalDaten(widget.v, widget.kanal)['max']).replaceAll('–', ''));

  Future<void> _setzen() async {
    final v = widget.v, kanal = widget.kanal;
    final neu = lesen(_max.text);
    if (neu == null || neu < 0.5 || neu > 1000) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Obergrenze: 0,5 bis 1000 ml.')));
      return;
    }
    final alt = zahl(kanalDaten(v, kanal)['max']);
    if (alt == null || neu > alt) {
      if (!await rueckfrage(
        context,
        'Obergrenze anheben?',
        'Kanal $kanal: von ${alt == null ? '(unbekannt)' : '${ml(alt)} ml'} auf ${zt(neu, 1)} ml.\n\n'
            'Ist die Menge richtig?',
        'Ja, anheben',
      )) {
        return;
      }
    }
    if (!mounted) return;
    final ok = await ausfuehren(context, () async {
      await v.zahlSetzen('App Kanal', kanal);
      await v.zahlSetzen('App Obergrenze', neu);
      await v.taste('App Obergrenze setzen');
    }, erfolg: 'Obergrenze gesendet');
    if (ok && mounted) Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    return Unterseite(
      titel: 'Kanal ${widget.kanal} · Obergrenze',
      kinder: [
        Karte(
          titel: 'Obergrenze',
          kinder: [
            const Text(
              'Höchstens so viel dosiert die Pumpe an einem Tag, auch bei einem Fehler im Zeitplan.',
              style: klein,
            ),
            const SizedBox(height: 16),
            TextField(
              controller: _max,
              style: const TextStyle(fontSize: 22),
              keyboardType: const TextInputType.numberWithOptions(decimal: true),
              decoration: const InputDecoration(labelText: 'Obergrenze', suffixText: 'ml'),
            ),
          ],
        ),
      ],
      unten: Row(
        children: [
          Expanded(
            child: OutlinedButton(onPressed: () => Navigator.pop(context), child: const Text('Abbrechen')),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: FilledButton(onPressed: _setzen, child: const Text('Setzen')),
          ),
        ],
      ),
    );
  }
}

/// Dosierung einrichten, wie der Assistent am Display.
class EinrichtenSeite extends StatefulWidget {
  const EinrichtenSeite({super.key, required this.v, required this.kanal});
  final Verbindung v;
  final int kanal;

  @override
  State<EinrichtenSeite> createState() => _EinrichtenSeiteState();
}

class _EinrichtenSeiteState extends State<EinrichtenSeite> {
  // Vorschlag: Netto-Wassermenge der Pumpe (gilt für alle Kanäle)
  late final _wasser = TextEditingController(text: '${zahl(widget.v.pumpe['wasser'])?.round() ?? 100}');
  final _empf = TextEditingController(text: '1');
  int _bezugArt = 2; // 0 = 1 l, 1 = eigene Menge, 2 = 100 l
  final _bezugEigen = TextEditingController(text: '10');
  final _menge = TextEditingController(text: '1');
  int _anzahl = 1;
  int _erste = 8 * 60;
  int _letzte = 20 * 60;
  bool _vorLicht = false;
  int _vorlauf = 10;
  bool _sendet = false;

  Verbindung get v => widget.v;
  int get _kanal => widget.kanal;
  bool get _see => v.text('Wassertyp') == 'Seewasser';
  Map<String, dynamic> get _k => kanalDaten(v, _kanal);

  @override
  void initState() {
    super.initState();
    final d = _k;
    final m = zahl(d['menge']);
    if (m != null && m > 0) _menge.text = zt(m, 2);
    final e = zahl(d['erste']), l = zahl(d['letzte']);
    if (e != null && e >= 0) _erste = (e ~/ 30) * 30;
    if (l != null && l >= 0) _letzte = (l ~/ 30) * 30;
    final vl = zahl(d['vorlauf']);
    _vorLicht = vl != null && vl >= 5;
    if (_vorLicht) _vorlauf = ((vl! ~/ 5) * 5).clamp(5, 240);
  }

  double? get _bezug => switch (_bezugArt) {
    0 => 1,
    2 => 100,
    _ => lesen(_bezugEigen.text),
  };

  double? get _tagesmenge {
    if (_see) return lesen(_menge.text);
    final w = lesen(_wasser.text), e = lesen(_empf.text), b = _bezug;
    if (w == null || e == null || b == null || b <= 0) return null;
    return (w * e / b * 100).round() / 100;
  }

  String? _pruefen() {
    final t = _tagesmenge;
    if (_see) {
      if (t == null || t < 0.1 || t > 1000) return 'Tagesmenge muss zwischen 0,1 und 1000 ml liegen.';
    } else {
      final w = lesen(_wasser.text), e = lesen(_empf.text), b = _bezug;
      if (w == null || w < 1 || w > 5000) return 'Wassermenge: 1 bis 5000 l.';
      if (e == null || e < 0.01 || e > 100) return 'Empfehlung: 0,01 bis 100 ml.';
      if (b == null || b < 1 || b > 1000) return 'Bezugsmenge: 1 bis 1000 l.';
      if (t == null || t <= 0) return 'Tagesmenge ist 0.';
    }
    if (_anzahl > 1 && _letzte <= _erste) return 'Die letzte Gabe muss nach der ersten liegen.';
    return null;
  }

  Future<void> _uebernehmen() async {
    final fehler = _pruefen();
    if (fehler != null) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(fehler)));
      return;
    }
    final t = _tagesmenge!;
    final maxAlt = zahl(_k['max']);
    final zeit = _anzahl == 1
        ? (_vorLicht ? '$_vorlauf min vor Licht-an' : 'um ${uhr(_erste)}')
        : 'von ${uhr(_erste)} bis ${uhr(_letzte)}';
    final gaben = '$_anzahl ${_anzahl == 1 ? 'Gabe' : 'Gaben'}';
    double maxNeu = -1;

    if (_see) {
      // Seewasser: Obergrenze = Tagesmenge (wie am Display)
      if (!await rueckfrage(
        context,
        'Ist die Menge richtig?',
        'Kanal $_kanal: ${zt(t, 2)} ml pro Tag in $gaben $zeit.\n\n'
            'Die Obergrenze wird auf ${zt(t, 2)} ml gesetzt. Sie schützt vor Fehlern im Zeitplan, '
            'nicht vor einer falsch eingegebenen Tagesmenge.',
        'Übernehmen',
      )) {
        return;
      }
    } else if (maxAlt == null || t > maxAlt) {
      maxNeu = t.ceilToDouble();
      if (!await rueckfrage(
        context,
        'Obergrenze anheben?',
        'Die Tagesmenge ${zt(t, 2)} ml liegt über der Obergrenze '
            '${maxAlt == null ? '(unbekannt)' : '${ml(maxAlt)} ml'}.\n'
            'Neue Obergrenze: ${zt(maxNeu, 1)} ml.\n\nIst die Menge richtig?',
        'Ja, anheben',
      )) {
        return;
      }
    } else {
      if (!await rueckfrage(
        context,
        'Übernehmen?',
        'Kanal $_kanal: ${zt(t, 2)} ml pro Tag in $gaben $zeit.',
        'Übernehmen',
      )) {
        return;
      }
    }
    if (!mounted) return;
    setState(() => _sendet = true);
    final ok = await ausfuehren(context, () async {
      await v.zahlSetzen('App Kanal', _kanal);
      await v.zahlSetzen('App Gaben', _anzahl);
      await v.zahlSetzen('App Erste Gabe', _erste);
      await v.zahlSetzen('App Letzte Gabe', _anzahl == 1 ? _erste : _letzte);
      await v.zahlSetzen('App Vor Licht-an', _anzahl == 1 && _vorLicht ? _vorlauf : 0);
      if (_see) {
        await v.zahlSetzen('App Tagesmenge', t);
        await v.taste('App Dosierung Seewasser');
      } else {
        await v.zahlSetzen('App Wassermenge', lesen(_wasser.text)!.round());
        await v.zahlSetzen('App Empfehlung', lesen(_empf.text)!);
        await v.zahlSetzen('App Bezugsmenge', _bezug!.round());
        await v.zahlSetzen('App Neue Obergrenze', maxNeu);
        await v.taste('App Dosierung Suesswasser');
      }
    }, erfolg: 'Kanal $_kanal an die Pumpe gesendet');
    if (!mounted) return;
    setState(() => _sendet = false);
    if (ok) Navigator.pop(context);
  }

  Widget _zahlFeld(TextEditingController c, String label, String einheit) => TextField(
    controller: c,
    style: normal,
    keyboardType: const TextInputType.numberWithOptions(decimal: true),
    decoration: InputDecoration(labelText: label, suffixText: einheit),
    onChanged: (_) => setState(() {}),
  );

  Widget _zeitWahl(String label, int wert, ValueChanged<int> neu) => DropdownButtonFormField<int>(
    initialValue: wert,
    style: normal,
    dropdownColor: karte2,
    decoration: InputDecoration(labelText: label),
    items: [for (var m = 0; m < 1440; m += 30) DropdownMenuItem(value: m, child: Text(uhr(m)))],
    onChanged: (m) => setState(() => neu(m!)),
  );

  @override
  Widget build(BuildContext context) {
    const abstand = SizedBox(height: 12);
    final t = _tagesmenge;
    return Unterseite(
      titel: 'Kanal $_kanal · ${kanalName(_k, _kanal - 1)}',
      kinder: [
        Karte(
          titel: _see ? 'Menge (Seewasser)' : 'Menge (Süßwasser)',
          kinder: [
            if (_see) ...[
              _zahlFeld(_menge, 'Tagesmenge', 'ml'),
            ] else ...[
              _zahlFeld(_wasser, 'Netto-Wassermenge (gilt für alle Kanäle)', 'l'),
              abstand,
              _zahlFeld(_empf, 'Empfehlung (steht auf der Flasche)', 'ml'),
              abstand,
              SegmentedButton<int>(
                showSelectedIcon: false,
                segments: const [
                  ButtonSegment(value: 0, label: Text('pro 1 l')),
                  ButtonSegment(value: 1, label: Text('eigene')),
                  ButtonSegment(value: 2, label: Text('pro 100 l')),
                ],
                selected: {_bezugArt},
                onSelectionChanged: (s) => setState(() => _bezugArt = s.first),
              ),
              if (_bezugArt == 1) ...[abstand, _zahlFeld(_bezugEigen, 'Empfehlung gilt pro', 'l')],
            ],
          ],
        ),
        Karte(
          titel: 'Gaben und Zeit',
          kinder: [
            DropdownButtonFormField<int>(
              initialValue: _anzahl,
              style: normal,
              dropdownColor: karte2,
              decoration: const InputDecoration(labelText: 'Gaben pro Tag'),
              items: [for (var i = 1; i <= 12; i++) DropdownMenuItem(value: i, child: Text('$i'))],
              onChanged: (i) => setState(() => _anzahl = i!),
            ),
            abstand,
            if (_anzahl == 1) ...[
              SegmentedButton<bool>(
                showSelectedIcon: false,
                segments: const [
                  ButtonSegment(value: false, label: Text('feste Uhrzeit')),
                  ButtonSegment(value: true, label: Text('vor Licht-an')),
                ],
                selected: {_vorLicht},
                onSelectionChanged: (s) => setState(() => _vorLicht = s.first),
              ),
              abstand,
              if (_vorLicht)
                DropdownButtonFormField<int>(
                  initialValue: _vorlauf,
                  style: normal,
                  dropdownColor: karte2,
                  decoration: const InputDecoration(labelText: 'Minuten vor Licht-an'),
                  items: [for (var m = 5; m <= 240; m += 5) DropdownMenuItem(value: m, child: Text('$m min'))],
                  onChanged: (m) => setState(() => _vorlauf = m!),
                )
              else
                _zeitWahl('Uhrzeit', _erste, (m) => _erste = m),
            ] else
              Row(
                children: [
                  Expanded(child: _zeitWahl('Erste Gabe', _erste, (m) => _erste = m)),
                  const SizedBox(width: 8),
                  Expanded(child: _zeitWahl('Letzte Gabe', _letzte, (m) => _letzte = m)),
                ],
              ),
          ],
        ),
        Karte(
          titel: 'Zusammenfassung',
          kinder: [
            Text(t == null ? 'Tagesmenge: –' : 'Tagesmenge ${zt(t, 2)} ml', style: const TextStyle(fontSize: 22)),
            if (t != null) Text('je Gabe ca. ${zt(t / _anzahl, 2)} ml', style: klein),
            Text('Obergrenze jetzt: ${ml(_k['max'])} ml', style: klein),
          ],
        ),
      ],
      unten: Row(
        children: [
          Expanded(
            child: OutlinedButton(onPressed: () => Navigator.pop(context), child: const Text('Abbrechen')),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: FilledButton(
              onPressed: _sendet || !v.verbunden ? null : _uebernehmen,
              child: const Text('Übernehmen'),
            ),
          ),
        ],
      ),
    );
  }
}
