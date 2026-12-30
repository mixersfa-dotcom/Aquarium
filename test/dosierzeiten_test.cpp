// Prüft Dosierzeiten und Zeitversatz (include/dosierzeiten.h, dosierung.h) ohne Hardware.
// Visual Studio: cl /std:c++20 /EHsc /utf-8 /I include /I test\stub test\dosierzeiten_test.cpp && dosierzeiten_test.exe
#undef NDEBUG
#include <cassert>
#include <cstdio>
#include <string>
#include "dosierung.h"
namespace dz = dosierzeiten;

static std::string lage(const dz::Kanal (&k)[4], int a, bool kurz = false) {
  char t[64];
  dz::lage_text(t, sizeof(t), k, a, kurz);
  return t;
}

int main() {
  const float nv = -1.0f;
  // Wie beim Nutzer: Kanal 1 und 2 gleich, Kanal 3 vor Licht-an, Kanal 4 aus
  dz::Kanal k[4] = {dz::lesen(502, true, nv, 540, 1350), dz::lesen(500, true, nv, 540, 1350),
                    dz::lesen(100, true, 10, 566, 566), dz::lesen(100, false, nv, 540, 540)};
  dz::verteilen(k, 0);
  assert(k[0].n == 5 && k[0].erledigt == 2 && k[0].minute(4) == 1350);
  assert(lage(k, 0) == "gleichzeitig mit Kanal 2" && lage(k, 3) == "ausgeschaltet");
  assert(lage(k, 2) == "zeitversetzt, 26 min nach Kanal 1, 2" && lage(k, 2, true) == "26 min nach K1, 2");
  for (int v = 1; v <= 30; v++) {
    dz::verteilen(k, v);
    assert(k[0].versatz == 0 && k[2].versatz == 0 && k[3].versatz == 0);
    assert(k[1].versatz == (v == 26 ? 52 : v == 13 ? 13 : v));   // 26 träfe Kanal 3
    assert(!dz::gleichzeitig(k[0], k[1]) && !dz::gleichzeitig(k[1], k[2]));
  }
  // Vier gleiche Kanäle: jeder rückt weiter; ohne Platz bis Mitternacht bleiben die Zeiten
  for (auto &c : k) c = dz::lesen(100, true, nv, 600, 600);
  dz::verteilen(k, 10);
  assert(k[1].versatz == 10 && k[2].versatz == 20 && k[3].versatz == 30);
  for (auto &c : k) c = dz::lesen(100, true, nv, 1420, 1420);
  dz::verteilen(k, 30);
  assert(k[3].versatz == 0 && lage(k, 3) == "gleichzeitig mit Kanal 1, 2, 3");
  // Noch keine Werte von der Pumpe
  k[0] = dz::lesen(NAN, true, NAN, NAN, NAN);
  dz::verteilen(k, 5);
  assert(lage(k, 0) == "keine Daten" && dz::versatz_ok(NAN) == 0 && dz::versatz_ok(99) == 30);

  // Pumpe: Der Versatz wird kleiner, während die Gabe von Kanal 2 noch offen ist.
  // Sie darf nicht als verpasst gelten (sonst fehlte die Menge).
  using namespace dosierung;
  esphome::switch_::Switch an[4]; esphome::number::Number n[4]; esphome::datetime::TimeEntity z[4];
  int erledigt[4] = {0, 0, 0, 0}, licht = -1;
  licht_an = &licht;
  for (int i = 0; i < 4; i++) {
    an[i].state = i < 2; n[i].state = 1; z[i].hour = 9; z[i].minute = 0;
    kanal[i].aktiv = &an[i]; kanal[i].anzahl = &n[i]; kanal[i].erste = kanal[i].letzte = &z[i]; kanal[i].erledigt = &erledigt[i];
  }
  versatz_aktualisieren(30, 530); assert(kanal[1].versatz == 30);          // 09:30
  versatz_aktualisieren(0, 565); assert(kanal[1].versatz == 30);           // 09:25: bleibt bis nach der Gabe
  versatz_aktualisieren(0, 545); assert(kanal[1].versatz == 0);            // 09:05: im Nachholfenster, sofort
  versatz_aktualisieren(30, 530); an[0].state = false;                     // Kanal 1 aus (z. B. Entleeren)
  versatz_aktualisieren(30, 565); assert(kanal[1].versatz == 30);
  erledigt[1] = 1; versatz_aktualisieren(30, 571); assert(kanal[1].versatz == 0);
  puts("Dosierzeiten: alles ok");
}
