// Dünger-Datenbank: feste Vorschläge für den Einrichtungs-Assistenten (beide Displays).
//
// Nur Werte aus Etikett oder Herstellerangabe. Sie sind Vorschläge: Der
// Nutzer bestätigt jede Zahl im Assistenten, die harten Grenzen der Pumpe
// (Obergrenze, heute gedosiert) gelten immer.
//
// Nur Tagesdosierungen (wöchentliche Dosierung ist zurückgestellt). Hat ein
// Dünger mehrere Empfehlungen (z. B. nach Licht und CO2), steht jede als
// eigene Zeile da.
//
// Quellen (gelesen 2026-12-05, Produktseiten von Aquasabi, Hersteller von
// Aqua Rebell und Händler von MasterLine):
//   https://www.aquasabi.de/Aqua-Rebell-Makro-Basic-NPK_1
//   https://www.aquasabi.de/Aqua-Rebell-Mikro-Basic-Eisen_1
//   https://www.aquasabi.de/MasterLine-Carbo_1  (Flasche: "1 ml per 30 liters daily",
//     Gabe vor der täglichen Beleuchtung)
//
// Neue Einträge: nur mit Quelle (Etikett, Herstellerseite) und hier oben vermerken.

#pragma once

#include <cstdio>
#include <string>

namespace duenger {

struct Eintrag {
  const char *name;       // Anzeigename in der Liste
  const char *loesung;    // Vorschlag für den Lösungsnamen (max. 20 Zeichen)
  const char *hersteller;
  const char *art;        // Makro, Mikro/Eisen, Kohlenstoff
  const char *variante;   // Bedingung der Empfehlung, "" = keine
  float ml;               // Empfehlung in ml ...
  float liter;            // ... pro so viel Liter Aquarienwasser, täglich
  int vorlauf;            // > 0: Einzelgabe so viele Minuten vor Licht-an
};

static const Eintrag LISTE[] = {
    {"Aqua Rebell Makro Basic NPK", "Makro Basic NPK", "Aqua Rebell", "Makro",
     "viel Licht + CO2", 2.0f, 50.0f, 0},
    {"Aqua Rebell Makro Basic NPK", "Makro Basic NPK", "Aqua Rebell", "Makro",
     "wenig Licht + CO2", 0.5f, 50.0f, 0},
    {"Aqua Rebell Mikro Basic Eisen", "Mikro Basic Eisen", "Aqua Rebell", "Mikro/Eisen",
     "viel Licht + CO2", 2.0f, 100.0f, 0},
    {"Aqua Rebell Mikro Basic Eisen", "Mikro Basic Eisen", "Aqua Rebell", "Mikro/Eisen",
     "wenig Licht + CO2", 1.5f, 100.0f, 0},
    {"MasterLine Carbo", "MasterLine Carbo", "MasterLine", "Kohlenstoff",
     "", 1.0f, 30.0f, 10},
};
static const int ANZAHL = sizeof(LISTE) / sizeof(LISTE[0]);

// "2 ml pro 50 l täglich" bzw. "1 ml pro 30 l täglich, 10 min vor Licht-an"
inline std::string empfehlung_text(const Eintrag &d) {
  char t[80];
  char ml[12];
  snprintf(ml, sizeof(ml), "%g", d.ml);
  for (char *p = ml; *p; p++)
    if (*p == '.') *p = ',';
  if (d.vorlauf > 0)
    snprintf(t, sizeof(t), "%s ml pro %.0f l täglich, %d min vor Licht-an", ml, d.liter, d.vorlauf);
  else
    snprintf(t, sizeof(t), "%s ml pro %.0f l täglich", ml, d.liter);
  return t;
}

// Bezugsauswahl des Assistenten: 0 = 1 l, 1 = eigene Menge, 2 = 100 l
inline int bezug_index(const Eintrag &d) {
  if (d.liter == 1.0f) return 0;
  if (d.liter == 100.0f) return 2;
  return 1;
}

}  // namespace duenger
