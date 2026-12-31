**Deutsch** | [English](anleitung.en.md)

# Anleitung Aquarium-Steuerung

Diese Anleitung öffnet sich über den QR-Code auf der Hilfeseite des Displays
(Fragezeichen oben rechts). Sie beschreibt die Bedienung des Touch-Displays
Waveshare 4.3B und was die drei Geräte tun.

> **Bisheriges Display (E32R40T, 4"):** Gleiche Funktionen, andere Lage:
> Hilfe unter **Optionen → Hilfe**, Wassertyp unter **Optionen → Aquarium**, Tageslicht und Mondlicht als Reiter
> **„Sonne“** und **„Mond“** auf der Licht-Seite, Gewitter und Eingewöhnung unter dem Reiter **„Mehr“**,
> Einstellungen mit Plus/Minus statt Schiebereglern.

## Die Geräte

| Gerät | Aufgabe |
|---|---|
| Touch-Display | Anzeige und Bedienung, Not-Aus-Knopf, Wetterort |
| Dosierpumpe | 4 Kanäle Dünger, Tagesmenge auf mehrere Gaben verteilt |
| Lichtsteuerung | 11 Kanäle LED-Streifen, Tagesverlauf, Wetter, Mondlicht |

Die Geräte funken direkt miteinander (ESP-NOW), ohne Router. Ist der Funk zu
schwach, etwa vom Wohnzimmer zum Schuppen, gehen die Daten zusätzlich über das
WLAN. Dafür müssen alle im selben Netz sein (kein Gastnetz). Jedes Gerät
arbeitet auch allein weiter, wenn WLAN, Home Assistant oder ein anderes Gerät
ausfällt.

## Ersteinrichtung

Ein neues Display startet beim ersten Einschalten mit der Ersteinrichtung.
Sieben Schritte, jeder lässt sich mit „Weiter“ überspringen:

1. **WLAN**: „WLAN suchen“, Netz antippen, Passwort eingeben (Sonderzeichen am
   4.3B mit „1#“, am E32R40T mit „#+=“). Danach startet das Display neu und
   macht hier weiter. Klappt es nicht, gilt wieder das bisherige WLAN. Das
   gilt **nur für das Display**: Pumpe und Lichtsteuerung haben eigene
   Zugangsdaten und müssen im selben WLAN sein, sonst reißt der Funk ab.
   Nach dem Aufspielen einer geänderten Firmware gelten wieder die
   Zugangsdaten aus `secrets.yaml`.
2. **Wetterort**
3. **Aquarium**: Süß- oder Seewasser, Netto-Wassermenge
4. **Dosierkanäle** benennen (nicht benutzte leer lassen)
5. **Lichtkanäle** benennen
6. **Licht-an** und Licht-aus
7. **Kalibrieren** der benutzten Dosierkanäle

Die Einrichtung aktiviert keinen Kanal und setzt keine Tagesmenge. Ein
Kanal dosiert erst, wenn er kalibriert, eingerichtet und aktiviert ist.

„Später“ verlässt die Einrichtung, sie startet dann nicht mehr von selbst.
Erneut starten: am 4.3B **Optionen → Geräte und Funk → Ersteinrichtung**, am
E32R40T **Optionen → Hilfe → Ersteinrichtung**. Auf einem schon
eingerichteten Display (Name oder Wetterort gesetzt) startet sie nicht von
selbst.

## Bedienung allgemein

- Unten wechseln vier Tasten zwischen Start, Dosierung, Licht und Optionen.
- Auf jeder Unterseite steht **unten links** die Taste zum Verlassen
  („Zurück“ oder „Abbrechen“), **unten rechts** die Taste zum Bestätigen
  („Weiter“, „Übernehmen“). Im Einrichtungs-Assistenten geht „Schritt
  zurück“ (Mitte) einen Schritt zurück, ohne abzubrechen.
- Rot ist nur der Not-Aus.

## Startseite

- **Uhr und Datum**, darunter der eingestellte Wetterort.
- **Not-Aus** (großer roter Knopf).
- **Dosierung heute**: ein Ring pro Kanal. Grün mit Haken = Tagesmenge
  erreicht, orange mit Warnzeichen und „über Grenze“ = berechnete Menge liegt
  über der Obergrenze. Ausgeschaltete Kanäle erscheinen grau mit „aus“.
  Einen Ring antippen öffnet direkt das Kanal-Menü dieses Kanals.
- **Licht**: aktuelle Helligkeit, Wetter und die Tageskurve mit der
  aktuellen Uhrzeit. Antippen öffnet die Seite Licht.
- Auf dem E32R40T öffnet die Kachel „Dosierpumpe“ die Seite Dosierung und
  die Kachel „Licht“ die Seite Licht.
- In der App (Handy und Windows) funktionieren Ringe und Licht-Karte wie am
  4.3B.
- **Mondphase**: Mondsymbol mit Phase und beleuchtetem Anteil (z. B.
  „abnehmender Mond, 56 %“). Das Display berechnet sie selbst aus dem Datum,
  sie erscheint also auch ohne Verbindung zur Lichtsteuerung. Auf dem
  E32R40T steht sie unter dem Datum.
- **Kopfzeile**: Punkte für Pumpe, Licht und WLAN. Grün = verbunden,
  grau = keine Verbindung, rot = Not-Aus aktiv.

## Not-Aus

- **Auslösen**: Knopf antippen. Er wird **orange** („gesendet“), bis die
  Pumpe bestätigt, dann **gelb** („Not-Aus aktiv“). Alle Pumpen stehen.
- **Aufheben**: gelben Knopf antippen und „Freigeben“ bestätigen. Der
  Freigeben-Knopf liegt absichtlich woanders als der Not-Aus-Knopf.
- Der Not-Aus-Taster an der Pumpe selbst bleibt immer wirksam. Solange er
  gedrückt ist, kann der Not-Aus nicht aufgehoben werden.
- Gaben, die während des Not-Aus fällig waren, werden zur letzten Gabe des
  Tages addiert, sofern der Not-Aus bis dahin aufgehoben ist.

## Dosierung

Jede Kanal-Karte hat ihre feste Farbe: Kanal 1 Hellblau, 2 Violett,
3 Türkis, 4 Pink. Deaktivierte Kanäle erscheinen abgeschwächt.

**Dosierzeiten aller Kanäle** (4.3B: Taste unter den Karten, E32: „Zeiten“ in der
Kopfzeile, App: unter den Karten): zeigt für jeden Kanal die Gaben von heute mit
Uhrzeit. Voller Punkt = vorbei (gelaufen oder verpasst), leerer Punkt = kommt noch.
Rechts steht, ob der Kanal gleichzeitig mit einem anderen dosiert oder wie viele
Minuten er versetzt ist.

- **Zeitversatz** (aus oder 1 bis 30 Minuten): Fällt eine Gabe mit der eines Kanals
  davor zusammen, rückt der hintere Kanal um so viele Minuten nach hinten, ein dritter
  gleicher Kanal um das Doppelte. Das Display zeigt die neuen Zeiten schon vorher,
  gesendet wird erst mit „Übernehmen“. Mengen und Obergrenzen bleiben gleich.
- Kanäle „vor Licht-an“ werden nie verschoben. Würde die letzte Gabe nach 23:45 liegen,
  bleiben die Zeiten des Kanals, wie sie sind.
- Unter „Dosierung einrichten“ stehen weiter die eingestellten Zeiten ohne Versatz.

Eine Kanal-Karte antippen öffnet das Menü:

1. **Dosierung einrichten**, je nach Wassertyp (siehe Optionen):
   - **Süßwasser**: Netto-Wassermenge (vorausgefüllt, gilt für alle Kanäle),
     Empfehlung von der Düngerflasche
     (ml pro **1 l**, pro **eigener Menge** wie 33 l oder pro **100 l**),
     Anzahl der Gaben pro Tag, Zeitfenster. Zum Schluss zeigt das Display
     die Tagesmenge. Liegt sie über der Obergrenze, fragt es ausdrücklich
     nach („Ja, anheben“).
   - **Dünger aus Liste** (Süßwasser, erster Schritt): Für bekannte Dünger
     (z. B. Aqua Rebell Makro Basic NPK, Mikro Basic Eisen, MasterLine
     Carbo) trägt das Display die Empfehlung laut Hersteller ein, dazu
     Bezugsmenge, Name der Lösung und bei Carbo „10 min vor Licht-an“.
     Das sind nur Vorschläge: Werte mit dem Etikett vergleichen, jede Zahl
     im Assistenten bestätigen. Die Obergrenze gilt immer.
   - **Seewasser**: Tagesmenge direkt in ml, Gaben pro Tag, Zeitfenster.
     Die Obergrenze wird automatisch auf die Tagesmenge gesetzt. Deshalb
     fragt die Zusammenfassung: „Ist die Menge richtig?“
   - **Zeitfenster**: erste und letzte Gabe in 30-Minuten-Schritten, die
     Gaben werden gleichmäßig dazwischen verteilt. Bei einer Gabe gibt es
     nur eine Uhrzeit.
   - **Vor Licht-an** (nur bei 1 Gabe pro Tag): statt der Uhrzeit die
     Taste „vor Licht-an“ wählen und die Minuten einstellen (5 bis 240,
     Start 10). Die ganze Tagesmenge kommt dann jeden Tag so viele Minuten
     vor dem Beginn des Sonnenaufgangs, z. B. für MasterLine Carbo. Die
     Zeit folgt automatisch der Lichtsteuerung. Weiß die Pumpe die
     Licht-an-Zeit noch nicht, dosiert sie diesen Kanal nicht und zeigt
     „Licht-an unbekannt“.
   - **Flasche wechseln, ansaugen** (Kanal-Menü): Füllmenge der neuen
     Flasche mit −100/−10/+10/+100 einstellen und „Neue Flasche eingesetzt“
     tippen. Dann „Ansaugen“: Die Pumpe läuft schnell, bis du
     „Stopp“ tippst, sobald Dünger am Auslauf ankommt, spätestens nach der
     eingestellten Zeit (Start 60 s, in Home Assistant „Ansaugen höchstens“).
     Die geförderte Menge zählt nicht zur Tagesmenge, wird aber von der
     Restmenge abgezogen. Oben steht, wie lange die Flasche noch reicht. Ab
     weniger als 10 Tagen erscheint der Text orange. Rechts oben steht, an
     welchem Tag die Flasche eingesetzt wurde („Angebrochen am …“, nur zur
     Anzeige).
   - **Schlauch entleeren** (gleiche Seite, Taste „Entleeren“): Die Pumpe
     läuft schnell rückwärts und schiebt den Dünger aus dem Schlauch zurück in
     die Flasche, bis du „Stopp“ tippst, spätestens nach derselben Zeit wie
     beim Ansaugen. Vorher fragt das Display, ob das **Schlauchende über dem
     Wasser** hängt: Im Wasser würde Aquarienwasser in die Flasche gesaugt.
     Der Kanal wird dabei **ausgeschaltet**, weil im leeren Schlauch nur Luft
     ist. Vor dem Weiterdosieren ansaugen und den Kanal wieder aktivieren.
     Tagesmenge und Restmenge ändern sich nicht. Der Not-Aus stoppt auch das
     Entleeren. In Home Assistant gibt es dafür je Kanal zwei Tasten, dort
     ohne Rückfrage.
   - **Kalibrieren** (Kanal-Menü > „Geschwindigkeit, kalibrieren“):
     Messbecher unter den Auslauf stellen, „Kalibrierlauf starten (10 ml)“
     tippen. Nach dem Lauf die Menge im Becher ablesen, mit −1/−0,1/+0,1/+1
     einstellen und „Übernehmen“ tippen. Der Wert gilt für die gerade
     gewählte Geschwindigkeit. Beim allerersten Mal kommt oft deutlich
     weniger als 10 ml heraus, dann einfach ein zweites Mal kalibrieren.
   - **Geschwindigkeit** (auf derselben Seite): jedes Antippen schaltet weiter
     zwischen langsam (7,5 U/min), mittel (18,75 U/min) und schnell
     (37,5 U/min). Gilt für Gaben, Füllen und Kalibrierlauf. Jede
     Geschwindigkeit hat ihre eigene Kalibrierung. Wechselst du zu einer
     schon kalibrierten Geschwindigkeit, gilt deren gespeicherter Wert.
     Ist sie noch nicht kalibriert, steht dort „(nicht kalibriert)“ und
     der Kanal dosiert keine Gaben, bis du ihn in dieser Geschwindigkeit
     kalibriert hast.
   - **Drehrichtung** (auf derselben Seite, in der App im Kanal-Menü): „normal“
     oder „umgekehrt“, Änderung nur mit Rückfrage und nur, wenn keine Pumpe
     läuft. Gilt für Gaben, Füllen, Ansaugen, Kalibrieren und Entleeren.
     Mengen, Zeiten und Kalibrierung bleiben. **Falsch herum saugt die Pumpe
     Aquarienwasser in die Flasche**, und die Gabe zählt trotzdem als
     dosiert. Deshalb danach kurz ansaugen und die Richtung prüfen. In Home
     Assistant: „Kanal … Richtung umkehren“ (ohne Rückfrage).
2. **Obergrenze ändern**: höchste Tagesmenge des Kanals. Jede Änderung muss
   bestätigt werden.
3. **Kanal deaktivieren / aktivieren**: Deaktivieren wirkt sofort,
   Aktivieren erst nach einer Rückfrage.
4. **Lösung umbenennen**: Name des Düngers (z. B. „Eisen“).
5. **Standschutz**: für Kanäle, die selten laufen. Ab Werk aus. Steht der
   Kanal so viele Tage still wie eingestellt (Start 7, 1 bis 60), drehen die
   Rollen langsam ein kleines Stück zurück und genauso weit wieder vor
   (1/12 Umdrehung, etwa 0,3 ml). Das hilft gegen Verkleben des Schlauchs,
   aber nicht gegen eine dauerhafte Verformung: Bei langen Pausen den
   Pumpenkopf öffnen.
   - Vor dem Einschalten fragt das Display, ob das **Schlauchende über dem
     Wasser** hängt. Im Wasser würde beim Zurückdrehen Aquarienwasser
     angesaugt.
   - Funktioniert auch bei deaktivierten Kanälen. Tagesmenge und Restmenge
     ändern sich nicht. Jede Gabe, jedes Füllen, Ansaugen und Entleeren startet die
     Standzeit neu.
   - Er läuft nur mit gültiger Uhrzeit, nicht bei Not-Aus, nicht in den
     ersten 10 Minuten nach dem Einschalten und nicht kurz vor einer Gabe.
   - „Unterbrochen“ (Not-Aus oder Stromausfall mittendrin): Es wird nichts
     nachgeholt. Die nächste Gabe kann etwa 0,3 ml zu klein sein, nie zu
     groß. Der Hinweis verschwindet, sobald der Kanal wieder fördert.

Die Pumpe dosiert nur mit gültiger Uhrzeit (NTP oder Uhrenmodul). Die
Tagesmenge wird nie überschritten.

## Licht

- Die Liste zeigt alle 11 Kanäle: Name und Balken in der Kanalfarbe,
  rechts „jetzt / Maximum“. „= K7“ heißt: gekoppelt an Kanal 7.
  „· Mond“ markiert den Mondkanal.
- **Kanal antippen**: Maximum (Helligkeit bei vollem Tag ohne Wolken),
  Farbe und Name einstellen. „Übernehmen“ sendet das Maximum an die
  Lichtsteuerung.
- **Farbe „automatisch“**: Die Farbe wird am Namen erkannt, z. B. „Blau“.
- **Wetter**: Wolken am Wetterort dimmen alle Kanäle gleich stark, das
  Farbverhältnis bleibt. Wie stark, steht unter „Tageslicht“. Ohne
  Wetterdaten läuft der feste Tagesverlauf.
- **Andere Zeitzone**: Liegt der Wetterort in einer anderen Zeitzone, gilt
  die gleiche Uhrzeit: Um 10:00 hier kommt das Wetter von 10:00 Uhr dort,
  bei einer Zeitverschiebung von +3:00 h das Wetter von 07:00 Uhr dort.
  Die Dosierung „vor Licht-an“ folgt der verschobenen Licht-an-Zeit.
  Die Lichtsteuerung holt die Werte alle 15 Minuten.

### Tageslicht

Am Display: auf der Licht-Seite oben **„Tageslicht“** tippen, Werte
einstellen und mit „Übernehmen“ an die Lichtsteuerung senden. Die gleichen
Einstellungen gibt es in der App (Licht → Karte „Tageslicht“) und in Home
Assistant. Oben steht, was gerade gilt, z. B. „Jetzt: Sonne am Wetterort,
08:42 bis 21:00“.

| Einstellung | Bedeutung |
|---|---|
| Tagesverlauf | **Feste Zeiten** oder **Wie am Wetterort**: Sonnenaufgang und -untergang des Wetterorts, zur gleichen Uhrzeit hier plus Zeitverschiebung |
| Zeitverschiebung | nur bei „Wie am Wetterort“: der ganze Tag des Wetterorts (Sonne und Wetter) kommt so viel später (+) oder früher (−), Tageslänge und Wetterverlauf bleiben. Start +3:00 h: Sonnenaufgang 05:42 in Manaus = Licht-an 08:42 hier, Untergang 18:00 = Licht-aus 21:00. 15-Minuten-Schritte, −12 bis +12 h |
| Licht-an / Licht-aus (fest) | Beginn des Sonnenaufgangs und Ende des Sonnenuntergangs, in 30-Minuten-Schritten. Bei „Wie am Wetterort“ grau: Sie gelten dann nur, wenn keine Wetterdaten da sind |
| Dauer Auf- und Untergang | so lange dauert das Hell- und Dunkelwerden |
| Wolken dimmen um bis zu | bei voller Bewölkung so viel dunkler (Start 60 %: es bleiben 40 %, bei halber Bewölkung 70 %) |

### Mondlicht

Am Display: auf der Licht-Seite oben **„Mondlicht“** tippen, Werte
einstellen und mit „Übernehmen“ an die Lichtsteuerung senden. Die gleichen
Einstellungen gibt es in Home Assistant (Lichtsteuerung):

| Einstellung | Bedeutung |
|---|---|
| Mondkanal | welcher Kanal nachts als Mond leuchtet |
| Mondlicht | aus, nach Mondphase oder feste Stärke |
| Mondlicht bei Vollmond | Helligkeit bei Vollmond (Modus „nach Mondphase“), bei Neumond dunkel |
| Mondlicht feste Stärke | jede Nacht gleich hell (Modus „feste Stärke“) |
| Mondkanal auch im Tagesverlauf | an: der Kanal läuft tagsüber normal mit; aus: nur nachts als Mond |

Die Mondphase wird aus dem Datum berechnet und ist überall auf der Erde
gleich. Im Modus „nach Mondphase“ dimmen Wolken am Wetterort auch das
Mondlicht.

### Gewitter

Am Display: auf der Licht-Seite oben **„Gewitter“** tippen. Ab Werk aus.
Ist die Simulation an und gewittert es am Wetterort (zur gleichen Uhrzeit,
Zeitverschiebung eingerechnet), wird das Licht zusätzlich dunkler und die
gewählten Kanäle blitzen in zufälligen Abständen kurz auf (1 bis 3 Pulse).
Blitze gibt es nur am vollen Tag, nicht nachts und nicht während Auf- und
Untergang. **„Vorführen (60 s)“** übernimmt die Werte und zeigt eine Minute
lang Blitze, unabhängig vom Wetter. Grelle Blitze können Fische
erschrecken: lieber vorsichtig einstellen.

| Einstellung | Bedeutung |
|---|---|
| Gewitter-Simulation | an/aus (Start: aus) |
| Zusätzlich dunkler | kommt zur Wolkendimmung dazu (Start 20 %) |
| Blitzstärke | Helligkeit eines Blitzes, bezogen auf das Maximum des Kanals (Start 60 %) |
| Blitze pro Stunde | höchstens so viele (Start 20) |
| Blitz-Kanäle | welche Kanäle blitzen (Start: alle; gekoppelte Kanäle blitzen mit) |

### Eingewöhnung

Für ein neues Becken, neue Pflanzen oder eine neue Leuchte. Am Display: auf
der Licht-Seite oben **„Eingewöhnung“** tippen, Werte einstellen und
**„Starten“**. Das Licht beginnt mit der Starthelligkeit und wird jeden Tag
gleichmäßig heller, bis nach der Dauer wieder 100 % erreicht sind. Dann
endet das Programm von selbst (Push-Meldung „Eingewöhnung abgeschlossen“).
Kanalverhältnisse, Wolken und Mondlicht bleiben erhalten. Oben steht z. B.
„Läuft: Tag 9 von 28, heute 64 % Helligkeit“. „Programm beenden“ bricht ab.

| Einstellung | Bedeutung |
|---|---|
| Starthelligkeit | Helligkeit am ersten Tag (Start 50 %) |
| Dauer | Tage bis 100 % (Start 28) |
| Beleuchtung anfangs | „normal“ = Licht-an und Licht-aus bleiben; sonst ist der Tag am Anfang so lang und wird täglich länger. Er wird um die Tagesmitte gekürzt: Licht-an kommt später, die Gabe „vor Licht-an“ folgt automatisch. |

Ein Neustart oder Stromausfall setzt das Programm nicht zurück, es zählt in
Kalendertagen weiter.

### Lichtprofil

Drei Profile, jedes speichert die Maxima aller 11 Kanäle (z. B. „Normal“,
„Algen“, „Fotos“). Am 4.3B auf der Licht-Seite **„Profil“**, am 4,0"-Display
unter **Licht > Mehr > Lichtprofil**, in der App die Karte „Lichtprofil“.
Antippen lädt das Profil sofort. Wer danach ein Maximum ändert, ändert das
aktive Profil. Die Lichtsteuerung merkt sich das aktive Profil im Flash.

### Kanal kopieren

Kanal antippen, dann **„Kopieren auf“**. Zielkanäle antippen und den Faktor
einstellen (5 bis 200 %, Start 100 %): neues Maximum = Maximum der Quelle ×
Faktor. Jede Kachel zeigt „alt > neu“. Mehr als 100 % geht nicht, dann steht
„auf 100 % begrenzt“ dabei. Alle Kanäle folgen demselben Tagesverlauf, deshalb
bleiben Licht-an und alle Zeiten gleich. Gekoppelte Kanäle („folgt K3“) sind
gesperrt. Erst „Übernehmen“ sendet, und zwar alle Kanäle zusammen: Geht beim
Funk etwas verloren, bleibt alles beim Alten, bis die Werte vollständig sind.

### Gruppen

Bis zu vier Gruppen, um mehrere Kanäle gemeinsam heller oder dunkler zu
stellen. Am 4.3B auf der Licht-Seite **„Gruppen“**, am 4,0"-Display unter
**Licht > Mehr > Gruppen** (rechts unten in den Kacheln: nächste Gruppe).
Kanäle antippen, Helligkeit einstellen, „Übernehmen“. Die Helligkeit gilt für
den hellsten Kanal, die anderen folgen im gleichen Verhältnis, auch nach
0 %. Ein Kanal gehört zu höchstens einer Gruppe. Gruppen und Namen liegen im
Display, die Werte landen im aktiven Lichtprofil.

### Farbtemperatur

Ein Regler für die Farbtemperatur (4000–10000 K) und einer für die
Helligkeit. Daraus werden die Maxima der weißen und blauen Kanäle berechnet:
kleiner = mehr Warmweiß, größer = mehr Blau. Welcher Kanal was ist, kommt
aus der **Kanalfarbe** (Warmweiß ca. 3000 K, Weiß 6500 K, Cyan 10000 K,
Blau 15000 K, Royalblau 20000 K, Violett 25000 K, Amber 2200 K). Rot, Grün,
Pink und Kanäle ohne Farbe bleiben, wie sie sind. Vor dem Übernehmen zeigt die
Seite die neuen Werte. Die Werte landen im aktiven Lichtprofil.

### Verlauf 24 h

Kurve der letzten 24 Stunden, alle 5 Minuten ein Punkt. Umschalten
(antippen oder Tasten) zwischen **Tageslicht** (Tagesverlauf × Wetter) und
**Lichtleistung** in Watt mit dem Verbrauch in kWh. Die Leistung gibt es nur
mit der Strommessung (INA226 je Kanal). Die Wassertemperatur kommt dazu,
sobald ein Sensor eingebaut ist. Der Verlauf liegt im Speicher des Displays
und beginnt nach einem Neustart von vorn.

### LED-Störung

Mit der Strommessung meldet die Lichtsteuerung **„LED-Kanal 3 defekt“**
(soll leuchten, zieht aber kaum Strom) oder **„Kanal 3 geht nicht aus“**
(soll aus sein, es fließt Strom: MOSFET prüfen). Die Meldung steht oben auf
der Licht-Seite (orange, mit Warnzeichen), kommt per Push und in Home
Assistant. Nach dem Tausch eines Streifens in Home Assistant „Ströme neu
einlernen“ drücken.

## Urlaub

Am 4.3B unter **Optionen > Urlaub**, am 4,0"-Display unter **Licht > Mehr >
Urlaub**, in der App unter Optionen. Einstellen:

| Einstellung | Bedeutung |
|---|---|
| Dauer | Tage ab heute, der letzte Urlaubstag steht darunter |
| Dosierung | Anteil der Tagesmenge (Start 50 %). 0 % = keine Gaben |
| Licht | Helligkeit (Start 70 %). Nur dunkler, die Zeiten bleiben |

Die Seite prüft, ob die Restmengen der Flaschen bis zum Ende reichen
(„Reicht nicht: K2 …“ in Orange). **„Starten“** sendet an Pumpe und Licht.
Nach dem letzten Urlaubstag geht alles von selbst zurück (Push-Meldung).
„Beenden“ hört sofort auf. Die **Obergrenze bleibt**, sie wird nie
angehoben. Auf der Dosier-Seite steht bei jedem Kanal „Urlaub 50 %“.

## Optionen

- **Aquarium**: Wassertyp **Süßwasser** oder **Seewasser**. Er bestimmt,
  wie „Dosierung einrichten“ fragt (siehe oben).
- **Netto-Wassermenge** (nur Süßwasser, gilt für **alle Kanäle**): Am
  4.3B die Taste „Wasser … l“, am 4,0"-Display −10/−1/+1/+10 und
  „Übernehmen“, in der App „Wassermenge ändern“. Vorher zeigt eine
  Rückfrage, was sich je Kanal ändert („K1 Eisen: 2,00 auf 2,40 ml“).
  Betroffen sind nur Kanäle, die nach Wassermenge eingerichtet sind; ihre
  Tagesmenge ändert sich im gleichen Verhältnis. Die **Obergrenze wird nie
  angehoben**: Läge die neue Tagesmenge darüber, bleibt die alte („über
  Grenze, bleibt …“). Die Pumpe speichert den Wert, Display, App und
  Home Assistant zeigen denselben.
- **Wetterort**: „Ändern“ tippen, Ort eingeben (z. B. „Recife“). Das
  Display sucht den Ort und zeigt „gefunden“ mit Land. Danach holt die
  Lichtsteuerung das Wetter dort.
- **Bildschirm aus nach**: Zeit ohne Berührung, bis der Bildschirm ausgeht
  („nie“ möglich). „Jetzt aus“ schaltet sofort ab.
- **Geräte und Funk**: MAC-Adressen und Verbindung von Pumpe und
  Lichtsteuerung, für Nachbau und Fehlersuche. Dazu die Signalstärke.

### Signalstärke

Zwei Werte, getrennt angezeigt (App: Optionen → Signalstärke):

- **WLAN** (am 4.3B und in der App ein Fächer): Verbindung des Geräts zum Router.
- **Funk** (Balken): direkte Verbindung zwischen den Geräten. Darüber laufen
  Dosierbefehle und der Not-Aus vom Display, solange der Funk gut ist.

Ist der Funk zu einem Gerät schwach oder weg, gehen dieselben verschlüsselten
Pakete zusätzlich über das WLAN. Zurück geht es erst, wenn der Funk eine Minute
lang gut war. Not-Aus und Freigabe gehen immer sofort über beide Wege. Unter
„Geräte und Funk“ steht hinter dem Namen der Weg: „(Funk)“ oder „(WLAN)“.

| Anzeige | Wert | Farbe |
|---|---|---|
| sehr gut | −60 dBm oder besser | Grün |
| gut | −61 bis −75 dBm | Gelb |
| schwach | unter −75 dBm | Orange |
| keine Daten | seit 60 s nichts empfangen | Grau |

„Pumpe“ und „Licht“ auf der Startseite zeigen den Weg, den die Daten gerade
nehmen: Balken = Funk, wie ihn das Display empfängt, Fächer = WLAN des Geräts
(am E32R40T immer Balken). Bei „schwach“ zuerst die Antenne prüfen, beim WLAN
hilft ein Repeater.

## Einschleich-Rampe (Dosierung)

Wird die Tagesmenge deutlich erhöht (ab +20 %), steigt sie nicht sofort,
sondern über 7 Tage in gleichen Schritten. Beispiel: von 1 auf 2 ml →
Tag 1 1,14 ml, Tag 2 1,29 ml … Tag 7 2,00 ml. Am Display steht beim Kanal
„Einschleichen 3/7“, die heute geltende Menge ist die angezeigte Menge.
Senkungen und kleine Erhöhungen gelten sofort.

Seite „Einschleichen“ (4.3B: Dosierung > „Einschleichen“, E32: Kanal antippen >
„Einschleichen“, App: unter den Dosierkarten):

- Je Kanal der Stand, z. B. „Tag 3 von 7: 6,4 von 15,0 ml“ oder „fertig, volle Menge“.
- **Neu starten** (mit Rückfrage): Der Kanal beginnt heute wieder mit Tag 1, bei
  7 Tagen also mit einem Siebtel der Tagesmenge. Heute schon Gedosiertes zählt mit:
  Ist es mehr als die Menge von Tag 1, kommt heute nichts mehr. Die Tagesmenge wird
  dabei nie überschritten. Braucht eine gültige Uhrzeit.
- **Dauer** (0 bis 30 Tage) und **Schwelle** (5 bis 100 %) gelten für alle Kanäle, auch
  für laufendes Einschleichen. **Dauer 0 = aus: überall gilt sofort die volle Menge.**

Dasselbe geht in Home Assistant („Einschleichen über“, „Einschleichen ab Erhöhung um“,
„Kanal … Einschleichen neu starten“, dort ohne Rückfrage).

## Schlauchwechsel

Seite „Schlauchwechsel“ (4.3B: Dosierung > „Schlauchwechsel“, E32: Kanal antippen >
„Schlauchwechsel“, App: unter den Dosierkarten):

- Je Kanal steht dort z. B. „vor 76 Tagen, noch 14 Tage“. Nach dem Wechsel auf
  **„Gewechselt“** tippen und bestätigen, dann zählt die Zeit ab heute neu. Danach am
  besten neu kalibrieren. **„Datum unbekannt“: Für diesen Kanal kommt keine Erinnerung**,
  bis du einmal „Gewechselt“ getippt hast.
- **Wechseln nach** (30 bis 365 Tage, Start 90) und **Vorher hinweisen** (10 bis 20 Tage,
  Start 14) gelten für alle Kanäle.

Ist es so weit, schickt die Pumpe eine Push-Nachricht, und auf der Startseite des Displays
öffnet sich ein Hinweisfenster. Der Not-Aus-Knopf bleibt dabei frei. „Später“ schließt es
bis zum nächsten Tag, „Anzeigen“ öffnet die Seite. Es weckt den Bildschirm nicht. Die App
zeigt den Hinweis oben auf der Startseite. Am Fälligkeitstag kommt eine zweite Nachricht.
Die Dosierung läuft unverändert weiter.

## Blockade-Erkennung (Pumpe)

Der Treiber misst die Last des Motors (StallGuard). Ist ein Schlauch
abgeknickt oder der Pumpenkopf blockiert, stoppt die Pumpe den Kanal,
schaltet ihn ab und meldet „Kanal 2 blockiert“. Nach der Ursache den Kanal
wieder aktivieren. **Ab Werk aus.** Zum Einstellen in Home Assistant beim
normalen Lauf „Last (StallGuard)“ ablesen und „Blockade-Schwelle“ deutlich
darunter setzen. Bei der langsamen Stufe wird nicht geprüft.

## Sicherung (App)

In der App unter Optionen > Sicherung: **„Kopieren“** legt die Einstellungen
als Text in die Zwischenablage (in eine Notiz oder Mail einfügen).
**„Einspielen“** schreibt Licht, Tageslicht, Gewitter, Namen und Wetterort
zurück. **Keine Kalibrierwerte.** Die Dosiermengen stehen nur zum Nachlesen
darin und werden danach angezeigt, damit sie im Assistenten neu eingegeben
werden. So kann eine alte Sicherung die Obergrenze nie anheben.

## Push-Meldungen (ntfy und Telegram)

Jedes Gerät schickt seine Meldungen selbst ans Handy, auch wenn das Display
ausfällt. Dafür die App **ntfy** installieren und das Thema abonnieren, das
in `secrets.yaml` unter `ntfy_thema` steht (wer den Namen kennt, liest mit).
Zusätzlich gehen dieselben Meldungen an **Telegram**, wenn `telegram_token` und
`telegram_chat` eingetragen sind (Anleitung in `secrets.example.yaml`). Fällt
ein Dienst aus, kommt die Meldung über den anderen. Der Bot sendet nur, er
kann nichts steuern.
Meldungen gibt es z. B. für Not-Aus, Treiberfehler, keine gültige Uhrzeit,
Flasche bald leer, Schlauchwechsel fällig, keine Wetterdaten, Eingewöhnung abgeschlossen und wenn Pumpe
oder Lichtsteuerung nicht mehr erreichbar sind. Ohne WLAN warten bis zu
10 Meldungen. In Home Assistant: „Push-Meldungen“ (an/aus) und „Test-Push
senden“. Die Pumpe sendet nur, wenn gerade kein Motor läuft, das Display
nur, wenn es 30 s nicht berührt wurde.

## App (Android)

Die App spricht nur mit dem Display im Heimnetz. Beim ersten Start
„Display einrichten“: „Suchen“ findet das Display, sonst die
Adresse aus dem Router eintragen. Benutzer und Passwort stehen in
`secrets.yaml` (`web_benutzer`, `web_passwort`).

Bekommt das Display später eine andere Adresse oder wird es getauscht, sucht
die App es selbst („Display wird gesucht …“) und merkt sich die neue Adresse.

- **Übersicht**: Not-Aus (sofort), Not-Aus aufheben (mit Rückfrage),
  Verbindung von Pumpe und Licht, Dosierung heute, Warnungen.
- **Dosierung**: Kanal einrichten wie am Display (Süßwasser oder Seewasser,
  je nach Wassertyp am Display), Obergrenze, Kanal an/aus. Eine höhere
  Obergrenze gibt es nur nach „Obergrenze anheben? … Ist die Menge
  richtig?“.
- **Licht**: Wetterort suchen, Maximum je Kanal, Tageslicht (Tagesverlauf,
  feste Zeiten, Dauer, Wolkendimmung), Gewitter und Eingewöhnung. Die Kurve
  auf der Startseite zeigt den geplanten Verlauf blass und den echten
  Verlauf türkis.
- **Zurück zum Start** (Optionen): Ohne Bedienung springt die App nach der
  eingestellten Zeit auf die Startseite (aus, 10 s bis 5 min, Start 20 s).
  Unterseiten, Rückfragen und Textfelder bleiben mindestens 2 Minuten offen.
  Die Einstellung gilt nur für das jeweilige Gerät (Handy oder PC).

Die App kann keine Sicherheitsgrenze umgehen, die Pumpe prüft alles selbst.

## Bildschirm aus

Die erste Berührung weckt den Bildschirm nur und löst nichts aus.
**Ausnahme Not-Aus**: Ein Tipp auf die Stelle des Not-Aus-Knopfs löst ihn
sofort aus, auch im Dunkeln.

Die kleine Anzeige an der Pumpe (OLED) geht mit dem Bildschirm an und 10 Minuten später
aus, damit sich nichts einbrennt. Solange die Pumpe läuft, bei Not-Aus, Treiberfehler oder
fehlender Uhrzeit bleibt sie an.

## Probleme

| Anzeige | Bedeutung, was tun |
|---|---|
| Pumpe „nicht verbunden“ | Pumpe aus oder weder per Funk noch über das WLAN erreichbar |
| Pumpe „keine Uhrzeit“ | kein WLAN und keine gültige Zeit im Uhrenmodul, es wird nicht dosiert |
| Pumpe „Treiberfehler“ | Motortreiber antwortet nicht, Verkabelung prüfen |
| „Befehl nicht angekommen“ | Die Pumpe hat den Befehl nach 10 s nicht bestätigt. Einstellungen werden weiter gesendet, Ansaugen, Entleeren und Kalibrierlauf nicht: bitte noch einmal starten. Hört die Pumpe das Display, startet sie sich nach etwa 2 Minuten selbst neu |
| Not-Aus-Knopf „Taster an der Pumpe drücken!“ | Der Not-Aus vom Display ist nicht angekommen: sofort den Taster an der Pumpe drücken |
| Licht „Standardverlauf“ | keine Wetterdaten oder kein Wetterort |
| Wetterort „nicht gefunden“ | anders schreiben, z. B. ohne Zusatz oder auf Englisch |
