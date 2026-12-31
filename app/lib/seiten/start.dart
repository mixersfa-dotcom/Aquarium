// Startseite wie am 4.3B: Heute (Uhr, Datum, Wetterort), Not-Aus,
// Dosierung heute (Ringe), Licht.

import 'package:flutter/material.dart';

import '../stil.dart';
import '../verbindung.dart';
import 'dosierung.dart';
import 'hilfen.dart';
import 'schlauch.dart';

const notausGelb = Color(0xFFF2C94C); // Not-Aus aktiv: gelb mit dunkler Schrift

class StartSeite extends StatelessWidget {
  const StartSeite({super.key, required this.v, required this.zuSeite});
  final Verbindung v;

  /// Wechselt die Hauptseite (Reihenfolge der Menüleiste: 1 = Dosierung, 2 = Licht).
  final ValueChanged<int> zuSeite;

  Future<void> _notaus(BuildContext context, bool aktiv) async {
    if (!aktiv) {
      await ausfuehren(context, () => v.taste('App Not-Aus'), erfolg: 'Not-Aus an die Pumpe gesendet');
      return;
    }
    if (await rueckfrage(context, 'Not-Aus aufheben?', 'Die Pumpe dosiert danach wieder nach Zeitplan.', 'Freigeben')) {
      if (context.mounted) {
        await ausfuehren(context, () => v.taste('App Not-Aus aufheben'), erfolg: 'Freigabe gesendet');
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final p = v.pumpe;
    final l = v.licht;
    final notaus = p['notaus'] == true;
    final kanaele = (p['k'] as List?) ?? const [];
    final jetzt = DateTime.now();
    final ort = v.text('Wetterort gefunden').isNotEmpty ? v.text('Wetterort gefunden') : v.text('Wetterort');
    final mond = mondZeile(l);
    final lauf = (zahl(p['lauf']) ?? 0).round();

    return ListView(
      padding: const EdgeInsets.only(top: 4, bottom: 12),
      children: [
        SchlauchHinweis(v: v),
        // ---------------------------------------------------------- Heute
        Karte(
          titel: 'Heute',
          kinder: [
            Text(
              uhr(jetzt.hour * 60 + jetzt.minute),
              style: const TextStyle(fontSize: 76, fontWeight: FontWeight.w300, height: 1.05),
            ),
            const SizedBox(height: 6),
            Text('${wochentage[jetzt.weekday - 1]}, ${jetzt.day}. ${monate[jetzt.month - 1]}', style: klein),
            if (ort.isNotEmpty) ...[
              const SizedBox(height: 6),
              Text('Wetterort: $ort', style: klein, maxLines: 1, overflow: TextOverflow.ellipsis),
            ],
          ],
        ),

        // ---------------------------------------------------------- Not-Aus
        Padding(
          padding: const EdgeInsets.fromLTRB(12, 6, 12, 6),
          child: Material(
            color: notaus ? notausGelb : notausRot,
            borderRadius: BorderRadius.circular(14),
            child: InkWell(
              borderRadius: BorderRadius.circular(14),
              onTap: () => _notaus(context, notaus),
              child: SizedBox(
                height: 150,
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(Icons.error, size: 28, color: notaus ? hintergrund : Colors.white),
                    const SizedBox(height: 6),
                    Text(
                      notaus ? 'NOT-AUS AKTIV' : 'NOT-AUS',
                      style: TextStyle(
                        fontSize: 32,
                        fontWeight: FontWeight.bold,
                        color: notaus ? hintergrund : Colors.white,
                      ),
                    ),
                    Text(
                      notaus ? 'antippen zum Freigeben' : 'alle Pumpen stoppen',
                      style: TextStyle(fontSize: 18, color: notaus ? hintergrund : Colors.white),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),

        // ---------------------------------------------------------- Dosierung heute
        Karte(
          titel: 'Dosierung heute',
          rechts: notaus
              ? const Text('NOT-AUS', style: TextStyle(fontSize: 18, color: Color(0xFFFF6B6B)))
              : (lauf > 0
                    ? Text('dosiert K$lauf', style: TextStyle(fontSize: 18, color: lesbar(akzent, karte)))
                    : null),
          kinder: [
            if (kanaele.isEmpty)
              const Text('Noch keine Werte von der Pumpe.', style: klein)
            else
              GridView.count(
                crossAxisCount: 2,
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                mainAxisSpacing: 10,
                crossAxisSpacing: 10,
                childAspectRatio: 0.92,
                children: [
                  for (var i = 0; i < kanaele.length && i < 4; i++)
                    _kachel(context, i, kanaele[i] as Map<String, dynamic>),
                ],
              ),
          ],
        ),

        // ---------------------------------------------------------- Licht
        Karte(
          titel: 'Licht',
          onTap: () => zuSeite(2),
          kinder: [
            Text('${zt(l['tageslicht'], 0)} %', style: const TextStyle(fontSize: 40, fontWeight: FontWeight.w300)),
            const SizedBox(height: 4),
            Text(wetterZeile(l), style: klein),
            if (mond != null)
              Padding(
                padding: const EdgeInsets.only(top: 6),
                child: Row(
                  children: [
                    const Icon(Icons.nightlight_round, color: Color(0xFFF5E6B3), size: 22),
                    const SizedBox(width: 10),
                    Expanded(child: Text(mond, style: klein)),
                  ],
                ),
              ),
            // Tageskurve: geplant blass, echter Verlauf türkis, gelber Punkt = jetzt (echter Wert)
            if (zahl(l['an']) != null && zahl(l['aus']) != null && zahl(l['an'])! >= 0 && zahl(l['aus'])! >= 0) ...[
              const SizedBox(height: 14),
              Lichtkurve(
                an: zahl(l['an'])!.round(),
                aus: zahl(l['aus'])!.round(),
                rampe: zahl(l['rampe']) ?? 60,
                verlauf: v.lichtVerlauf,
                jetztWert: zahl(l['tageslicht'])?.toDouble(),
              ),
              const SizedBox(height: 4),
              Row(
                children: [
                  Text(uhr(zahl(l['an'])!.round()), style: klein),
                  const Spacer(),
                  Text(uhr(zahl(l['aus'])!.round()), style: klein),
                ],
              ),
            ],
          ],
        ),
      ],
    );
  }

  /// Kachel wie auf der Startseite des 4.3B: Ring, Name in Kanalfarbe, Mengen.
  /// Antippen öffnet das Kanal-Menü, „Zurück“ führt wie am Display auf Dosierung.
  Widget _kachel(BuildContext context, int i, Map<String, dynamic> k) {
    final aktiv = k['aktiv'] != false;
    final heute = zahl(k['heute']) ?? 0;
    final menge = zahl(k['menge']) ?? 0;
    final anteil = menge > 0 ? heute / menge : 0.0;
    final ueber = k['ueber_max'] == true;
    final fertig = menge > 0 && heute >= menge - 0.005;
    final farbe = fertig ? gut : kanalFarben[i];
    Widget mitte;
    if (!aktiv) {
      mitte = const Text('aus', style: normal);
    } else if (ueber) {
      mitte = const Icon(Icons.warning_amber_rounded, color: warnung, size: 28);
    } else if (fertig) {
      mitte = Text('✓100%', style: TextStyle(fontSize: 17, color: lesbar(gut, karte2)));
    } else {
      mitte = Text('${(anteil * 100).round()}%', style: normal);
    }
    return Material(
      color: karte2,
      borderRadius: BorderRadius.circular(12),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: () {
          zuSeite(1);
          Navigator.of(context).push(
            MaterialPageRoute<void>(
              builder: (_) => KanalMenue(v: v, kanal: i + 1),
            ),
          );
        },
        child: Padding(
          padding: const EdgeInsets.all(8),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Ring(anteil: aktiv ? anteil : 0, farbe: farbe, groesse: 84, mitte: mitte),
              const SizedBox(height: 6),
              Text(
                kanalName(k, i),
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: TextStyle(fontSize: 18, color: aktiv ? lesbar(kanalFarben[i]) : grau),
              ),
              Text(
                ueber ? 'über Grenze' : '${ml(heute)}/${ml(menge)} ml',
                style: TextStyle(fontSize: 18, color: ueber ? warnung : grau),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
