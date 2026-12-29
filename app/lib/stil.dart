// Aussehen wie das Display 4.3B (Farben aus include/bedienung.h):
// dunkel, Karten, Türkis als Akzent, Kanalfarben, Rot nur für den Not-Aus.

import 'dart:math';

import 'package:flutter/material.dart';

const hintergrund = Color(0xFF0A141C);
const karte = Color(0xFF122130);
const karte2 = Color(0xFF17293A);
const linie = Color(0xFF223A4F);
const textFarbe = Color(0xFFE8F0F4);
const grau = Color(0xFF8BA1B0);
const akzent = Color(0xFF22C3B0);
const gut = Color(0xFF4CC38A);
const warnung = Color(0xFFF2A93B);
const notausRot = Color(0xFFD23A40);
const hauptTaste = Color(0xFF13706A); // Bestätigen, 4,5 : 1 mit weißer Schrift

/// Dosierkanäle: 1 Hellblau, 2 Violett, 3 Türkis, 4 Pink.
const kanalFarben = [Color(0xFF3CA0FF), Color(0xFFAA5AFF), Color(0xFF00C8AA), Color(0xFFFF5A96)];

/// Lichtfarben in der Reihenfolge der Auswahl „Licht Kanal N Farbe“.
const lichtFarbeName = [
  'automatisch',
  'Weiß',
  'Warmweiß',
  'Blau',
  'Royalblau',
  'Cyan',
  'Grün',
  'Rot',
  'Amber',
  'Violett/UV',
  'Pink',
];
const lichtFarbeWert = [
  Color(0xFFE8F0F4),
  Color(0xFFFFFFFF),
  Color(0xFFFFC878),
  Color(0xFF4682FF),
  Color(0xFF5A5AFF),
  Color(0xFF00DCE6),
  Color(0xFF3CDC50),
  Color(0xFFFF463C),
  Color(0xFFFFB400),
  Color(0xFFB464FF),
  Color(0xFFFF6EBE),
];

/// Farbe aus dem Kanalnamen erkennen (wie bedienung::farbe_aus_name). 0 = keine.
int farbeAusName(String name) {
  final n = name.toLowerCase();
  bool hat(String w) => n.contains(w);
  if (hat('uv') || hat('violett') || hat('lila')) return 9;
  if (hat('royal')) return 4;
  if (hat('cyan') || hat('türkis') || hat('tuerkis')) return 5;
  if (hat('blau') || hat('blue')) return 3;
  if (hat('grün') || hat('gruen') || hat('green')) return 6;
  if (hat('pink') || hat('rosa') || hat('magenta')) return 10;
  if (hat('amber') || hat('gelb') || hat('orange')) return 8;
  if (hat('warm')) return 2;
  if (hat('rot') || hat('red')) return 7;
  if (hat('weiß') || hat('weiss') || hat('white') || hat('kalt')) return 1;
  return 0;
}

double _hell(Color c) {
  double k(double v) => v <= 0.03928 ? v / 12.92 : pow((v + 0.055) / 1.055, 2.4).toDouble();
  return 0.2126 * k(c.r) + 0.7152 * k(c.g) + 0.0722 * k(c.b);
}

double kontrast(Color a, Color b) {
  final la = _hell(a), lb = _hell(b);
  return (max(la, lb) + 0.05) / (min(la, lb) + 0.05);
}

/// Farbe als Schrift lesbar machen (mind. 4,5 : 1), wie bedienung::lesbar().
Color lesbar(Color c, [Color hg = karte2]) {
  var r = c;
  for (var anteil = 1; anteil <= 10 && kontrast(r, hg) < 4.5; anteil++) {
    r = Color.lerp(c, Colors.white, anteil / 10)!;
  }
  return r;
}

ThemeData thema() {
  final schema = const ColorScheme.dark(
    primary: akzent,
    onPrimary: hintergrund,
    secondary: akzent,
    surface: karte,
    onSurface: textFarbe,
    error: notausRot,
  );
  final rund = RoundedRectangleBorder(borderRadius: BorderRadius.circular(12));
  return ThemeData(
    useMaterial3: true,
    colorScheme: schema,
    scaffoldBackgroundColor: hintergrund,
    canvasColor: karte2,
    textTheme: ThemeData.dark().textTheme.apply(bodyColor: textFarbe, displayColor: textFarbe),
    appBarTheme: const AppBarTheme(backgroundColor: hintergrund, surfaceTintColor: Colors.transparent),
    dialogTheme: DialogThemeData(backgroundColor: karte, shape: rund),
    snackBarTheme: const SnackBarThemeData(
      backgroundColor: karte2,
      contentTextStyle: TextStyle(color: textFarbe),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        backgroundColor: hauptTaste,
        foregroundColor: Colors.white,
        minimumSize: const Size(64, 52),
        shape: rund,
        textStyle: const TextStyle(fontSize: 18),
      ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        backgroundColor: karte2,
        foregroundColor: textFarbe,
        side: BorderSide.none,
        minimumSize: const Size(64, 52),
        shape: rund,
        textStyle: const TextStyle(fontSize: 18),
      ),
    ),
    segmentedButtonTheme: SegmentedButtonThemeData(
      style: ButtonStyle(
        minimumSize: const WidgetStatePropertyAll(Size(44, 52)),
        side: const WidgetStatePropertyAll(BorderSide.none),
        shape: WidgetStatePropertyAll(rund),
        backgroundColor: WidgetStateProperty.resolveWith((s) => s.contains(WidgetState.selected) ? akzent : karte2),
        foregroundColor: WidgetStateProperty.resolveWith(
          (s) => s.contains(WidgetState.selected) ? hintergrund : textFarbe,
        ),
      ),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: karte2,
      labelStyle: const TextStyle(color: grau),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: linie, width: 2),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: akzent, width: 2),
      ),
      border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
    ),
    sliderTheme: const SliderThemeData(activeTrackColor: akzent, inactiveTrackColor: linie, thumbColor: textFarbe),
    progressIndicatorTheme: const ProgressIndicatorThemeData(color: akzent),
  );
}

/// Karte wie am Display: dunkelblau, Überschrift in grauen Großbuchstaben.
class Karte extends StatelessWidget {
  const Karte({super.key, this.titel, this.rechts, required this.kinder, this.farbe = karte, this.onTap});
  final String? titel;
  final Widget? rechts;
  final List<Widget> kinder;
  final Color farbe;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 6, 12, 6),
      child: Material(
        color: farbe,
        borderRadius: BorderRadius.circular(14),
        child: InkWell(
          borderRadius: BorderRadius.circular(14),
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (titel != null)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 10),
                    child: Row(
                      children: [
                        Expanded(child: Text(titel!.toUpperCase(), style: ueberschrift)),
                        if (rechts != null) rechts!,
                      ],
                    ),
                  ),
                ...kinder,
              ],
            ),
          ),
        ),
      ),
    );
  }
}

const ueberschrift = TextStyle(fontSize: 14, letterSpacing: 1.2, color: grau, fontWeight: FontWeight.w500);
const klein = TextStyle(fontSize: 18, color: grau);
const normal = TextStyle(fontSize: 18, color: textFarbe);

/// Fortschrittsring wie auf den Kanal-Karten.
class Ring extends StatelessWidget {
  const Ring({super.key, required this.anteil, required this.farbe, required this.mitte, this.groesse = 96});
  final double anteil;
  final Color farbe;
  final Widget mitte;
  final double groesse;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: groesse,
      height: groesse,
      child: CustomPaint(
        painter: _RingMaler(anteil.clamp(0, 1).toDouble(), farbe, groesse / 9),
        child: Center(child: mitte),
      ),
    );
  }
}

class _RingMaler extends CustomPainter {
  _RingMaler(this.anteil, this.farbe, this.breite);
  final double anteil;
  final Color farbe;
  final double breite;

  @override
  void paint(Canvas canvas, Size size) {
    final r = Rect.fromLTWH(breite / 2, breite / 2, size.width - breite, size.height - breite);
    final p = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = breite
      ..strokeCap = StrokeCap.round;
    canvas.drawArc(r, 0, 2 * pi, false, p..color = linie);
    if (anteil > 0) canvas.drawArc(r, -pi / 2, 2 * pi * anteil, false, p..color = farbe);
  }

  @override
  bool shouldRepaint(_RingMaler alt) => alt.anteil != anteil || alt.farbe != farbe;
}

/// Balken wie auf der Licht-Seite.
class Balken extends StatelessWidget {
  const Balken({super.key, required this.anteil, required this.farbe});
  final double anteil;
  final Color farbe;

  @override
  Widget build(BuildContext context) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(7),
      child: SizedBox(
        height: 14,
        child: Stack(
          children: [
            Container(color: linie),
            FractionallySizedBox(
              widthFactor: anteil.clamp(0, 1).toDouble(),
              child: Container(color: farbe),
            ),
          ],
        ),
      ),
    );
  }
}

/// Kommen die Daten des Geräts über das WLAN statt direkt per Funk?
bool ueberWlan(Map<String, dynamic> geraet) => geraet['weg'] == 'wlan';

/// Stufe der Signalstärke wie empfang::stufe (include/empfang.h):
/// 3 = sehr gut, 2 = gut, 1 = schwach, 0 = keine Daten.
int signalStufe(num? dbm) {
  if (dbm == null || dbm > -1 || dbm < -120) return 0;
  final r = dbm.round();
  return r >= -60 ? 3 : (r >= -75 ? 2 : 1);
}

Color signalFarbe(num? dbm) => const [grau, Color(0xFFF5853F), Color(0xFFF2D14C), gut][signalStufe(dbm)];

String signalText(num? dbm) =>
    signalStufe(dbm) == 0 ? 'keine Daten' : '${dbm!.round()} dBm, ${const ['', 'schwach', 'gut', 'sehr gut'][signalStufe(dbm)]}';

/// Fächer = WLAN zum Router, Balken = Funk direkt zwischen den Geräten.
IconData signalSymbol(num? dbm, {required bool funk}) => (funk
    ? const [
        Icons.signal_cellular_off,
        Icons.signal_cellular_alt_1_bar,
        Icons.signal_cellular_alt_2_bar,
        Icons.signal_cellular_alt,
      ]
    : const [Icons.wifi_off, Icons.wifi_1_bar, Icons.wifi_2_bar, Icons.wifi])[signalStufe(dbm)];

/// Gerät mit Signalstärke in der Kopfzeile. ok == false: Warnzeichen.
class Punkt extends StatelessWidget {
  const Punkt({super.key, required this.text, required this.ok, required this.dbm, required this.funk});
  final String text;
  final bool? ok;
  final num? dbm;
  final bool funk;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
      decoration: BoxDecoration(color: karte2, borderRadius: BorderRadius.circular(14)),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(
            ok == false ? Icons.warning_amber_rounded : signalSymbol(dbm, funk: funk),
            size: 16,
            color: ok == false ? warnung : signalFarbe(dbm),
          ),
          const SizedBox(width: 6),
          Text(text, style: const TextStyle(fontSize: 16, color: Color(0xFFCFD8E0))),
        ],
      ),
    );
  }
}

/// Zeile "Gerät … Symbol Wert" für die Karte Signalstärke.
class SignalZeile extends StatelessWidget {
  const SignalZeile({super.key, required this.text, required this.dbm, required this.funk});
  final String text;
  final num? dbm;
  final bool funk;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.symmetric(vertical: 4),
        child: Row(
          children: [
            Expanded(child: Text(text, style: const TextStyle(fontSize: 18))),
            Icon(signalSymbol(dbm, funk: funk), size: 20, color: signalFarbe(dbm)),
            const SizedBox(width: 8),
            Text(signalText(dbm), style: TextStyle(fontSize: 18, color: signalFarbe(dbm))),
          ],
        ),
      );
}

/// Tageskurve wie licht::tageskurve (0..1): weicher Anstieg über die Rampe.
double tageskurve(double jetzt, int an, int aus, double rampe) {
  double weich(double x) => x <= 0 ? 0 : (x >= 1 ? 1 : 0.5 - 0.5 * cos(pi * x));
  final dauer = ((aus - an) + 1440) % 1440;
  if (dauer < 1) return 0;
  final t = (jetzt - an + 1440) % 1440;
  if (t >= dauer) return 0;
  final r = rampe.clamp(0, dauer / 2).toDouble();
  if (r <= 0) return 1;
  if (t < r) return weich(t / r);
  if (t > dauer - r) return weich((dauer - t) / r);
  return 1;
}

/// Lichtdiagramm der Startseite: Kurve über 24 h in Türkis, gelber Punkt = jetzt.
class Lichtkurve extends StatelessWidget {
  const Lichtkurve({
    super.key,
    required this.an,
    required this.aus,
    required this.rampe,
    this.verlauf = const [],
    this.jetztWert,
    this.hoehe = 100,
  });
  final int an;
  final int aus;
  final double rampe;

  /// Echter Verlauf heute (je 5 Minuten, Prozent), null = kein Wert.
  final List<int?> verlauf;

  /// Aktuelle echte Helligkeit in Prozent (Tageslicht der Lichtsteuerung).
  final double? jetztWert;
  final double hoehe;

  @override
  Widget build(BuildContext context) {
    final j = DateTime.now();
    return SizedBox(
      height: hoehe,
      width: double.infinity,
      child: CustomPaint(painter: _KurvenMaler(an, aus, rampe, j.hour * 60.0 + j.minute + j.second / 60, verlauf, jetztWert)),
    );
  }
}

/// Zeichnet den geplanten Tagesverlauf blass, darüber den echten Verlauf
/// bis jetzt (Türkis) und einen gelben Punkt auf dem aktuellen echten Wert.
class _KurvenMaler extends CustomPainter {
  _KurvenMaler(this.an, this.aus, this.rampe, this.jetzt, this.verlauf, this.jetztWert);
  final int an, aus;
  final double rampe, jetzt;
  final List<int?> verlauf;
  final double? jetztWert;

  double _y(Size s, double w) => s.height - 4 - w.clamp(0.0, 1.0) * (s.height - 12);

  @override
  void paint(Canvas canvas, Size size) {
    // Geplanter Verlauf (ohne Wetter), blass
    final plan = Path();
    const punkte = 145;
    for (var i = 0; i < punkte; i++) {
      final m = 1440.0 * i / (punkte - 1);
      final x = size.width * i / (punkte - 1);
      final y = _y(size, tageskurve(m, an, aus, rampe));
      i == 0 ? plan.moveTo(x, y) : plan.lineTo(x, y);
    }
    canvas.drawPath(
      plan,
      Paint()
        ..color = grau.withValues(alpha: 0.45)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2
        ..strokeJoin = StrokeJoin.round,
    );

    // Echter Verlauf bis jetzt; Lücken unterbrechen die Linie
    final px = size.width * jetzt / 1440;
    final echt = Path();
    final flaeche = Path();
    var offen = false;
    double startX = 0, letztX = 0;
    void schliessen() {
      if (!offen) return;
      flaeche
        ..lineTo(letztX, size.height)
        ..lineTo(startX, size.height)
        ..close();
      offen = false;
    }

    final n = verlauf.length;
    for (var i = 0; i < n; i++) {
      final m = i * 5.0 + 2.5;
      if (m > jetzt) break;
      final w = verlauf[i];
      if (w == null) {
        schliessen();
        continue;
      }
      final x = size.width * m / 1440;
      final y = _y(size, w / 100);
      if (!offen) {
        echt.moveTo(x, y);
        flaeche
          ..moveTo(x, size.height)
          ..lineTo(x, y);
        startX = x;
        offen = true;
      } else {
        echt.lineTo(x, y);
        flaeche.lineTo(x, y);
      }
      letztX = x;
    }
    // Bis zum aktuellen Wert weiterziehen
    if (offen && jetztWert != null) {
      final y = _y(size, jetztWert! / 100);
      echt.lineTo(px, y);
      flaeche.lineTo(px, y);
      letztX = px;
    }
    schliessen();
    canvas.drawPath(flaeche, Paint()..color = akzent.withValues(alpha: 0.15));
    canvas.drawPath(
      echt,
      Paint()
        ..color = akzent
        ..style = PaintingStyle.stroke
        ..strokeWidth = 3
        ..strokeCap = StrokeCap.round
        ..strokeJoin = StrokeJoin.round,
    );

    // Gelber Punkt: echter Wert jetzt (sonst der geplante)
    final py = _y(size, jetztWert != null ? jetztWert! / 100 : tageskurve(jetzt, an, aus, rampe));
    canvas.drawCircle(Offset(px, py), 6, Paint()..color = const Color(0xFFF2C94C));
  }

  @override
  bool shouldRepaint(_KurvenMaler alt) =>
      alt.an != an ||
      alt.aus != aus ||
      alt.rampe != rampe ||
      alt.jetzt != jetzt ||
      alt.jetztWert != jetztWert ||
      !identical(alt.verlauf, verlauf);
}
