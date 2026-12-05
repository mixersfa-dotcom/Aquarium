// Dosierkanal einrichten, wie der Assistent am Display.
//
// Sicherheit: Die App prüft die Grenzen, die Display und Pumpe ohnehin
// durchsetzen. Eine höhere Obergrenze gibt es nur nach ausdrücklicher
// Rückfrage („Obergrenze anheben? … Ist die Menge richtig?“).

import 'package:flutter/material.dart';

import '../verbindung.dart';
import 'hilfen.dart';

class DosierungSeite extends StatefulWidget {
  const DosierungSeite({super.key, required this.v});
  final Verbindung v;

  @override
  State<DosierungSeite> createState() => _DosierungSeiteState();
}

class _DosierungSeiteState extends State<DosierungSeite> {
  int _kanal = 1;
  final _wasser = TextEditingController(text: '100');
  final _empf = TextEditingController(text: '1');
  int _bezugArt = 2; // 0 = 1 l, 1 = eigene Menge, 2 = 100 l
  final _bezugEigen = TextEditingController(text: '10');
  final _menge = TextEditingController(text: '1');
  final _max = TextEditingController();
  int _anzahl = 1;
  int _erste = 8 * 60;
  int _letzte = 20 * 60;
  bool _vorLicht = false;
  int _vorlauf = 10;
  bool _sendet = false;

  Verbindung get v => widget.v;
  bool get _see => v.text('Wassertyp') == 'Seewasser';
  Map<String, dynamic> get _k {
    final l = (v.pumpe['k'] as List?) ?? const [];
    return l.length >= _kanal ? l[_kanal - 1] as Map<String, dynamic> : const {};
  }

  double? get _bezug => switch (_bezugArt) { 0 => 1, 2 => 100, _ => lesen(_bezugEigen.text) };

  double? get _tagesmenge {
    if (_see) return lesen(_menge.text);
    final w = lesen(_wasser.text), e = lesen(_empf.text), b = _bezug;
    if (w == null || e == null || b == null || b <= 0) return null;
    return (w * e / b * 100).round() / 100;
  }

  void _kanalWaehlen(int k) {
    setState(() {
      _kanal = k;
      final d = _k;
      final m = zahl(d['menge']);
      if (m != null && m > 0) _menge.text = zt(m, 2);
      final e = zahl(d['erste']), l = zahl(d['letzte']);
      if (e != null && e >= 0) _erste = (e ~/ 30) * 30;
      if (l != null && l >= 0) _letzte = (l ~/ 30) * 30;
      final vl = zahl(d['vorlauf']);
      _vorLicht = vl != null && vl >= 5;
      if (_vorLicht) _vorlauf = ((vl! ~/ 5) * 5).clamp(5, 240);
      _max.text = zt(d['max'], 1) == '–' ? '' : zt(d['max'], 1);
    });
  }

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _kanalWaehlen(1));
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
    double maxNeu = -1;

    if (_see) {
      // Seewasser: Obergrenze = Tagesmenge (wie am Display)
      if (!await rueckfrage(
          context,
          'Ist die Menge richtig?',
          'Kanal $_kanal: ${zt(t, 2)} ml pro Tag in $_anzahl ${_anzahl == 1 ? 'Gabe' : 'Gaben'} $zeit.\n\n'
              'Die Obergrenze wird auf ${zt(t, 2)} ml gesetzt. Sie schützt vor Fehlern im Zeitplan, '
              'nicht vor einer falsch eingegebenen Tagesmenge.',
          'Übernehmen')) return;
    } else {
      if (maxAlt == null || t > maxAlt) {
        maxNeu = t.ceilToDouble();
        if (!mounted) return;
        if (!await rueckfrage(
            context,
            'Obergrenze anheben?',
            'Die Tagesmenge ${zt(t, 2)} ml liegt über der Obergrenze '
                '${maxAlt == null ? '(unbekannt)' : '${zt(maxAlt, 1)} ml'}.\n'
                'Neue Obergrenze: ${zt(maxNeu, 1)} ml.\n\nIst die Menge richtig?',
            'Ja, anheben')) return;
      } else {
        if (!mounted) return;
        if (!await rueckfrage(context, 'Übernehmen?',
            'Kanal $_kanal: ${zt(t, 2)} ml pro Tag in $_anzahl ${_anzahl == 1 ? 'Gabe' : 'Gaben'} $zeit.',
            'Übernehmen')) return;
      }
    }
    if (!mounted) return;
    setState(() => _sendet = true);
    await ausfuehren(context, () async {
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
    if (mounted) setState(() => _sendet = false);
  }

  Future<void> _obergrenze() async {
    final neu = lesen(_max.text);
    if (neu == null || neu < 0.5 || neu > 1000) {
      ScaffoldMessenger.of(context)
          .showSnackBar(const SnackBar(content: Text('Obergrenze: 0,5 bis 1000 ml.')));
      return;
    }
    final alt = zahl(_k['max']);
    if (alt == null || neu > alt) {
      if (!await rueckfrage(
          context,
          'Obergrenze anheben?',
          'Kanal $_kanal: von ${alt == null ? '(unbekannt)' : '${zt(alt, 1)} ml'} auf ${zt(neu, 1)} ml.\n\n'
              'Ist die Menge richtig?',
          'Ja, anheben')) return;
    }
    if (!mounted) return;
    await ausfuehren(context, () async {
      await v.zahlSetzen('App Kanal', _kanal);
      await v.zahlSetzen('App Obergrenze', neu);
      await v.taste('App Obergrenze setzen');
    }, erfolg: 'Obergrenze gesendet');
  }

  Future<void> _schalten(bool aktiv) async {
    if (aktiv &&
        !await rueckfrage(context, 'Kanal $_kanal aktivieren?',
            'Der Kanal dosiert danach wieder nach seinem Zeitplan.', 'Aktivieren')) return;
    if (!mounted) return;
    await ausfuehren(context, () async {
      await v.zahlSetzen('App Kanal', _kanal);
      await v.taste(aktiv ? 'App Kanal aktivieren' : 'App Kanal deaktivieren');
    }, erfolg: aktiv ? 'Kanal $_kanal aktiviert' : 'Kanal $_kanal deaktiviert');
  }

  Widget _zahlFeld(TextEditingController c, String label, String einheit) => TextField(
        controller: c,
        keyboardType: const TextInputType.numberWithOptions(decimal: true),
        decoration: InputDecoration(labelText: label, suffixText: einheit, border: const OutlineInputBorder()),
        onChanged: (_) => setState(() {}),
      );

  Widget _zeitWahl(String label, int wert, ValueChanged<int> neu) => DropdownButtonFormField<int>(
        initialValue: wert,
        decoration: InputDecoration(labelText: label, border: const OutlineInputBorder()),
        items: [for (var m = 0; m < 1440; m += 30) DropdownMenuItem(value: m, child: Text(uhr(m)))],
        onChanged: (m) => setState(() => neu(m!)),
      );

  @override
  Widget build(BuildContext context) {
    final k = _k;
    final name = (k['name'] as String?)?.isNotEmpty == true ? k['name'] as String : 'Kanal $_kanal';
    final aktiv = k['aktiv'] != false;
    const abstand = SizedBox(height: 12);
    return ListView(padding: const EdgeInsets.all(8), children: [
      Padding(
        padding: const EdgeInsets.all(8),
        child: SegmentedButton<int>(
          segments: [for (var i = 1; i <= 4; i++) ButtonSegment(value: i, label: Text('Kanal $i'))],
          selected: {_kanal},
          onSelectionChanged: (s) => _kanalWaehlen(s.first),
        ),
      ),
      Karte(titel: 'Jetzt', kinder: [
        Text(name, style: TextStyle(fontSize: 18, color: kanalFarben[_kanal - 1], fontWeight: FontWeight.w600)),
        const SizedBox(height: 4),
        Text('Tagesmenge ${zt(k['menge'], 2)} ml  ·  Obergrenze ${zt(k['max'], 1)} ml',
            style: const TextStyle(fontSize: 16)),
        Text('Heute gedosiert ${zt(k['heute'], 2)} ml  ·  Rest in der Flasche ${zt(k['rest'], 0)} ml',
            style: const TextStyle(color: Colors.white70)),
        Zustand(text: aktiv ? 'Kanal aktiv' : 'Kanal deaktiviert', ok: aktiv),
        const SizedBox(height: 8),
        Row(children: [
          OutlinedButton(
            onPressed: () => _schalten(!aktiv),
            child: Text(aktiv ? 'Kanal deaktivieren' : 'Kanal aktivieren'),
          ),
        ]),
      ]),
      Karte(titel: _see ? 'Einrichten (Seewasser)' : 'Einrichten (Süßwasser)', kinder: [
        if (_see) ...[
          _zahlFeld(_menge, 'Tagesmenge', 'ml'),
        ] else ...[
          _zahlFeld(_wasser, 'Netto-Wassermenge', 'l'),
          abstand,
          _zahlFeld(_empf, 'Empfehlung laut Etikett', 'ml'),
          abstand,
          SegmentedButton<int>(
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
        abstand,
        DropdownButtonFormField<int>(
          initialValue: _anzahl,
          decoration: const InputDecoration(labelText: 'Gaben pro Tag', border: OutlineInputBorder()),
          items: [for (var i = 1; i <= 12; i++) DropdownMenuItem(value: i, child: Text('$i'))],
          onChanged: (i) => setState(() => _anzahl = i!),
        ),
        abstand,
        if (_anzahl == 1) ...[
          SegmentedButton<bool>(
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
              decoration: const InputDecoration(labelText: 'Minuten vor Licht-an', border: OutlineInputBorder()),
              items: [for (var m = 5; m <= 240; m += 5) DropdownMenuItem(value: m, child: Text('$m min'))],
              onChanged: (m) => setState(() => _vorlauf = m!),
            )
          else
            _zeitWahl('Uhrzeit', _erste, (m) => _erste = m),
        ] else
          Row(children: [
            Expanded(child: _zeitWahl('Erste Gabe', _erste, (m) => _erste = m)),
            const SizedBox(width: 8),
            Expanded(child: _zeitWahl('Letzte Gabe', _letzte, (m) => _letzte = m)),
          ]),
        abstand,
        Text(
          _tagesmenge == null
              ? 'Tagesmenge: –'
              : 'Tagesmenge ${zt(_tagesmenge, 2)} ml, je Gabe ca. ${zt(_tagesmenge! / _anzahl, 2)} ml',
          style: const TextStyle(fontSize: 16),
        ),
        abstand,
        Align(
          alignment: Alignment.centerRight,
          child: FilledButton(
            onPressed: _sendet || !v.verbunden ? null : _uebernehmen,
            child: const Text('An die Pumpe senden'),
          ),
        ),
      ]),
      Karte(titel: 'Obergrenze', kinder: [
        const Text('Höchstens so viel dosiert die Pumpe an einem Tag, auch bei einem Fehler im Zeitplan.',
            style: TextStyle(color: Colors.white70)),
        abstand,
        Row(children: [
          Expanded(child: _zahlFeld(_max, 'Obergrenze', 'ml')),
          const SizedBox(width: 8),
          FilledButton(onPressed: v.verbunden ? _obergrenze : null, child: const Text('Setzen')),
        ]),
      ]),
    ]);
  }
}
