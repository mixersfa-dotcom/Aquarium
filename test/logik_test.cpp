// Prüft die Rechenlogik ohne Hardware: Kopieren, Gruppen, Prüfsumme, Standschutz-Zustand.
// Visual Studio: cl /std:c++20 /EHsc /utf-8 /I include test\logik_test.cpp && logik_test.exe
#undef NDEBUG
#include <cassert>
#include <cstdint>
#include <cstdio>
#include "../components/doppelfunk/packet_transport/pfad.h"
#include "drehrichtung.h"
#include "empfang.h"
#include "funkwache.h"
#include "lichtgruppen.h"
#include "pruefsumme.h"
#include "standschutz.h"

static void funkwache_test() {
  using namespace funkwache;
  Wache w; bool neu = false; uint32_t t = 1000;
  // Normalbetrieb: gehört und angenommen
  for (int i = 0; i < 100; i++, t += 5000) { w.gehoert(t); w.angenommen(); assert(w.pruefen(t, true, neu) == NICHTS); }
  // Display aus: kein Neustart
  for (int i = 0; i < 100; i++, t += 5000) assert(w.pruefen(t, true, neu) == NICHTS);
  // Gehört, aber verworfen: nach 2 min Neustart, solange ein Motor läuft nicht
  const uint32_t start = t;
  while (t - start < GRENZE_MS) { w.gehoert(t); assert(w.pruefen(t, true, neu) == NICHTS); t += 5000; }
  w.gehoert(t); assert(w.pruefen(t, false, neu) == NICHTS && !neu);
  assert(w.pruefen(t, true, neu) == NEUSTART && neu);
  // Neustart half nicht: genau eine Meldung, nächster Neustart erst nach 6 h
  w = Wache(); int meldungen = 0;
  for (t = 0; t < PAUSE_MS; t += 5000) {
    w.gehoert(t); const Aktion a = w.pruefen(t, true, neu);
    assert(a != NEUSTART); meldungen += a == MELDEN;
  }
  assert(meldungen == 1);
  w.gehoert(t); assert(w.pruefen(t, true, neu) == NEUSTART);
  // Eine Stunde gut gelaufen: Neustart wieder frei
  w = Wache(); assert(w.pruefen(BEWAEHRT_MS + 1, true, neu) == NICHTS && !neu);
  // Überlauf von millis()
  w.gehoert(0xFFFFFF00u); assert(w.pruefen(0x100u, true, neu) == NICHTS && w.gestoert);

  Befehl b;
  assert(!b.fehlt(NAN, 50000));            // nichts gesendet
  b.gesendet(7, 1000);
  assert(!b.fehlt(6, 11000) && b.fehlt(6, 11001) && b.fehlt(NAN, 11001));
  assert(!b.fehlt(7, 20000) && !b.fehlt(6, 90000));   // bestätigt bleibt bestätigt
}

int main() {
  // Drehrichtung: Bitmaske der Pumpe, ohne Verbindung oder Meldung unbekannt
  assert(drehrichtung::lesen(true, 5.0f, 0) == 1 && drehrichtung::lesen(true, 5.0f, 1) == 0 && drehrichtung::lesen(true, 5.0f, 2) == 1);
  assert(drehrichtung::lesen(false, 5.0f, 0) == -1 && drehrichtung::lesen(true, NAN, 0) == -1);
  funkwache_test();
  namespace lg = lichtgruppe;
  float jetzt[11] = {80, 40, 20, 100, 0, 0, 0, 0, 0, 0, NAN}, neu[11];
  // Kopieren: 100 %, 60 %, über 100 % (gekappt), Quelle und Nichtziele unverändert
  lg::kopie(jetzt, 0, 0b111, 100, neu);
  assert(neu[0] == -1 && neu[1] == 80 && neu[2] == 80 && neu[3] == -1);
  lg::kopie(jetzt, 0, 0b110, 60, neu);
  assert(neu[1] == 48 && neu[2] == 48);
  lg::kopie(jetzt, 0, 0b110, 150, neu);
  assert(neu[1] == 100 && lg::gekappt(80, 150) && !lg::gekappt(80, 125));
  lg::kopie(jetzt, 10, 0b110, 100, neu);   // Quelle unbekannt: nichts senden
  assert(neu[1] == -1);

  // Gruppe 80:40:20 auf 1 % und zurück: Verhältnis bleibt
  float leer[11], basis[11], b2[11];
  for (float &x : leer) x = -1;
  lg::basis_waehlen(jetzt, leer, 0b111, basis);
  for (int h : {1, 0, 3, 55, 100}) {
    lg::werte(basis, 0b111, h, neu);
    assert(lg::helligkeit(neu, 0b111) == h && neu[3] == -1);
    for (int k = 0; k < 11; k++) assert(neu[k] <= 100);
    lg::basis_waehlen(neu, basis, 0b111, b2);
    assert(b2[0] == 80 && b2[1] == 40 && b2[2] == 20);
  }
  lg::werte(basis, 0b111, 100, neu);
  assert(neu[0] == 100 && neu[1] == 50 && neu[2] == 25);
  neu[1] = 90;                             // einzeln verstellt: aktuelle Werte gelten
  lg::basis_waehlen(neu, basis, 0b111, b2);
  assert(b2[0] == 100 && b2[1] == 90 && b2[2] == 25);
  lg::werte(jetzt, 0b110000, 30, neu);     // alle 0: gleiche Werte
  assert(neu[4] == 30 && neu[5] == 30);

  // Seite Gruppen: Maximum noch unbekannt oder keine Verbindung -> nicht senden
  int masken[4] = {0b11, 1 << 10, 0b100, 0};
  for (int k = 0; k < 11; k++) lg::jetzt[k] = jetzt[k];
  lg::verbunden = true;
  lg::gruppe_start(0, masken, leer);
  assert(lg::bereit() && lg::hell == 80 && lg::gesperrt(2) == "Gruppe 3");
  lg::umschalten(2, leer);                 // gehört zu Gruppe 3: bleibt draußen
  assert(lg::maske == 0b11);
  lg::gruppe_start(1, masken, leer);
  assert(!lg::bereit());
  lg::kopieren_start(0);
  assert(!lg::bereit());                   // kein Ziel gewählt
  lg::koppel[1] = 1;
  lg::umschalten(1, leer);                 // gekoppelt: gesperrt
  lg::umschalten(0, leer);                 // Quelle selbst: gesperrt
  assert(lg::maske == 0);
  lg::umschalten(3, leer);
  assert(lg::bereit());
  lg::verbunden = false;
  assert(!lg::bereit());

  // Prüfsumme: jeder Wert zählt, NAN ist erlaubt, passt genau in einen float
  const float a = pruefsumme::aus({1, 2, NAN, 7});
  assert(a == pruefsumme::aus({1, 2, NAN, 7}) && a != pruefsumme::aus({1, 2, NAN, 8}) && a != pruefsumme::aus({1, 3, NAN, 7}));
  assert(a >= 0 && a <= 8388607.0f && a == (float) (uint32_t) a);

  // Standschutz: packen und lesen
  for (int t : {1, 7, 60})
    for (int i = 0; i < 4; i++) {
      auto z = standschutz::lesen(standschutz::packen(i & 1, i & 2, t));
      assert(z.bekannt && z.an == bool(i & 1) && z.abbruch == bool(i & 2) && z.tage == t);
    }
  assert(!standschutz::lesen(NAN).bekannt && standschutz::tage_ok(0) == 1 && standschutz::tage_ok(999) == 60);
  // Signalstärke: Grenzen, ungültige Werte, veraltet nach 60 s (auch über den millis-Überlauf)
  assert(empfang::stufe(-60) == 3 && empfang::stufe(-61) == 2 && empfang::stufe(-75) == 2 && empfang::stufe(-76) == 1);
  assert(!empfang::stufe(NAN) && !empfang::stufe(0) && !empfang::stufe(-127));
  empfang::Pegel p;
  assert(std::isnan(p.dbm(5)));
  p.neu(-50, 0xFFFFFF00u);
  assert(p.dbm(100) == -50 && std::isnan(p.dbm(70000)));
  p.neu(-60, 100);
  assert(p.dbm(100) == -52);
  p.neu(-80, 70000);
  assert(p.dbm(70000) == -80);
  // Doppelfunk: startet über WLAN, nach 60 s gutem Funk nur noch direkt, bei schwachem sofort wieder WLAN
  {
    doppelfunk::Pfad w;
    const uint32_t t0 = 0xFFFFF000u;                 // auch über den millis-Überlauf
    assert(w.pruefen(t0));
    for (uint32_t t = 0; t <= 60000; t += 5000) {
      w.funk(-70, t0 + t);
      assert(w.pruefen(t0 + t) == (t < 60000));
    }
    for (int i = 0; i < 5; i++) w.funk(-90, t0 + 65000);
    assert(w.pruefen(t0 + 65000));
    doppelfunk::Pfad s;                              // guter Funk reißt ab: nach 15 s WLAN
    for (uint32_t t = 0; t <= 60000; t += 5000) { s.funk(-60, t); s.pruefen(t); }
    s.adresse = 1; s.adresse_ms = 60000;
    assert(!s.pruefen(75000) && s.pruefen(75001) && s.adresse == 1);
    s.pruefen(120001);
    assert(s.adresse == 0);
    s.funk(-60, 130000);
    assert(s.pruefen(130000));                       // ein gutes Paket reicht nicht
    doppelfunk::Doppelte d;
    const uint8_t a1[] = {1, 2, 3}, b1[] = {1, 2, 4};
    assert(!d.schon_da(a1, 3) && d.schon_da(a1, 3) && !d.schon_da(b1, 3));
    assert(!doppelfunk::ist_eilig(5));
    doppelfunk::beide_wege(100);
    assert(doppelfunk::ist_eilig(2100) && !doppelfunk::ist_eilig(2101) && !doppelfunk::ist_eilig(200));
  }
  puts("alles in Ordnung");
}
