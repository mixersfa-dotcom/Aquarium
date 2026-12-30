// Prüft Ansaugen und Entleeren (include/dosierung.h) ohne Hardware.
// Visual Studio: cl /std:c++20 /EHsc /utf-8 /I include /I test\stub test\entleeren_test.cpp && entleeren_test.exe
#undef NDEBUG
#include <cassert>
#include <cstdio>
#include "dosierung.h"
using namespace dosierung;

int main() {
  esphome::stepper::Stepper motor; esphome::switch_::Switch aktiv;
  float heute = 3.0f, rest = 500.0f, kal = 1000.0f; uint32_t bewegt = 0; int laeuft = 0, abbruch = 0;
  stand_laeuft = &laeuft; stand_abbruch = &abbruch;
  Kanal &c = kanal[0];
  c.motor = &motor; c.aktiv = &aktiv; c.heute = &heute; c.rest = &rest; c.kal[2] = &kal; c.bewegt = &bewegt;

  // Entleeren schaltet den Kanal schon vor dem Start aus; ein zweiter Vorgang wird abgelehnt
  aktiv.state = true;
  assert(ansaugen_vorbereiten(0, 60, ART_ENTLEEREN) && lauf.art == ART_ENTLEEREN && !aktiv.state);
  assert(lauf.limit_ms == 60000 && !ansaugen_vorbereiten(0, 60));
  ansaugen_stoppen(0); assert(lauf.kanal < 0);                      // Stopp vor dem Start

  // Not-Aus mitten im Entleeren: Restmenge und "heute" bleiben
  assert(ansaugen_vorbereiten(0, 60, ART_ENTLEEREN));
  lauf.phase = PHASE_LAEUFT; motor.current_position = -5000; motor.target_position = -90000;
  ansaugen_stoppen(0); assert(motor.target_position == -5000);      // Stopp im Lauf
  lauf_abbrechen("Not-Aus"); assert(lauf.kanal < 0 && rest == 500.0f && heute == 3.0f);

  // Ansaugen: Kanal bleibt an, die Menge geht von der Restmenge ab
  aktiv.state = true; motor.current_position = 0;
  assert(ansaugen_vorbereiten(0, 60) && lauf.art == ART_ANSAUGEN && aktiv.state);
  lauf.phase = PHASE_LAEUFT; motor.current_position = 5000;
  lauf_abbrechen("Not-Aus"); assert(rest == 495.0f && heute == 3.0f);
  puts("ok");
}
