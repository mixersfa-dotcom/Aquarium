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

Die Geräte funken direkt miteinander (ESP-NOW), ohne Router. Jedes Gerät
arbeitet auch allein weiter, wenn WLAN, Home Assistant oder ein anderes Gerät
ausfällt.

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
- **Licht**: aktuelle Helligkeit, Wetter und die Tageskurve mit der
  aktuellen Uhrzeit.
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
     tippen. Dann „Ansaugen starten“: Die Pumpe läuft schnell, bis du
     „Stopp“ tippst, sobald Dünger am Auslauf ankommt, spätestens nach der
     eingestellten Zeit (Start 60 s, in Home Assistant „Ansaugen höchstens“).
     Die geförderte Menge zählt nicht zur Tagesmenge, wird aber von der
     Restmenge abgezogen. Oben steht, wie lange die Flasche noch reicht. Ab
     weniger als 10 Tagen erscheint der Text orange. Rechts oben steht, an
     welchem Tag die Flasche eingesetzt wurde („Angebrochen am …“, nur zur
     Anzeige).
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
2. **Obergrenze ändern**: höchste Tagesmenge des Kanals. Jede Änderung muss
   bestätigt werden.
3. **Kanal deaktivieren / aktivieren**: Deaktivieren wirkt sofort,
   Aktivieren erst nach einer Rückfrage.
4. **Lösung umbenennen**: Name des Düngers (z. B. „Eisen“).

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
  Lichtsteuerung, für Nachbau und Fehlersuche.

## Push-Meldungen (ntfy)

Jedes Gerät schickt seine Meldungen selbst ans Handy, auch wenn das Display
ausfällt. Dafür die App **ntfy** installieren und das Thema abonnieren, das
in `secrets.yaml` unter `ntfy_thema` steht (wer den Namen kennt, liest mit).
Meldungen gibt es z. B. für Not-Aus, Treiberfehler, keine gültige Uhrzeit,
Flasche bald leer, Schlauchwechsel fällig, keine Wetterdaten, Eingewöhnung abgeschlossen und wenn Pumpe
oder Lichtsteuerung nicht mehr erreichbar sind. Ohne WLAN warten bis zu
10 Meldungen. In Home Assistant: „Push-Meldungen“ (an/aus) und „Test-Push
senden“. Die Pumpe sendet nur, wenn gerade kein Motor läuft, das Display
nur, wenn es 30 s nicht berührt wurde.

## App (Android)

Die App spricht nur mit dem Display im Heimnetz. Beim ersten Start
„Display einrichten“: „Suchen“ findet `aquarium-display.local`, sonst die
Adresse aus dem Router eintragen. Benutzer und Passwort stehen in
`secrets.yaml` (`web_benutzer`, `web_passwort`).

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

Die App kann keine Sicherheitsgrenze umgehen, die Pumpe prüft alles selbst.

## Bildschirm aus

Die erste Berührung weckt den Bildschirm nur und löst nichts aus.
**Ausnahme Not-Aus**: Ein Tipp auf die Stelle des Not-Aus-Knopfs löst ihn
sofort aus, auch im Dunkeln.

## Probleme

| Anzeige | Bedeutung, was tun |
|---|---|
| Pumpe „nicht verbunden“ | Pumpe aus oder außer Funkreichweite |
| Pumpe „keine Uhrzeit“ | kein WLAN und keine gültige Zeit im Uhrenmodul, es wird nicht dosiert |
| Pumpe „Treiberfehler“ | Motortreiber antwortet nicht, Verkabelung prüfen |
| Licht „Standardverlauf“ | keine Wetterdaten oder kein Wetterort |
| Wetterort „nicht gefunden“ | anders schreiben, z. B. ohne Zusatz oder auf Englisch |
