# HofKarte

Private, lokal betriebene Home-Assistant-Custom-Integration zur Verwaltung
und Darstellung von Hofläden (Direktvermarkter, Selbstbedienungsläden,
Hofläden mit und ohne Personal).

> **Status:** Release `2026.12.0`. Die Integration ist funktional
> vollständig und durchgehend getestet (siehe `CHANGELOG.md` für den
> aktuellen Versionsstand). Home Assistant ist sowohl Laufzeit- als
> auch Verwaltungsoberfläche für HofKarte – die vom Benutzer gepflegten
> Hofläden werden in einem integrationsinternen, persistenten Store
> gehalten (keine externe Datenbank, kein externer Dienst).
> Zusätzlich zu den regulären Home-Assistant-Entities bietet HofKarte
> eine **eigene grafische Verwaltungsoberfläche** (Sidebar-Panel) für
> Administrator:innen sowie die **mobile Begleit-App HofKarte-PWA**
> (siehe Abschnitt „Mobile PWA“).

**📖 Für die vollständige Anleitung als Endanwender:in siehe das
[Anwendungshandbuch](docs/handbuch.md)** – Installation, Ersteinrichtung,
alle Entities, Öffnungszeiten, Actions/Automationen, Dashboard-Beispiele,
Fehlerbehebung, Datenschutz und Support in einem Dokument.

## Zweck

HofKarte verwaltet Hofläden lokal in Home Assistant: Stammdaten,
Öffnungszeiten, Sortiment (Angebote, Zahlungsarten) und Bilder. Jeder
Hofladen erscheint als Device
mit Entities für Öffnungsstatus, nächste Öffnung/Schliessung, Entfernung
zum eigenen Zuhause und Hauptbild. Eine Home-Assistant-Action erlaubt
das Durchsuchen und Filtern aus Automationen und Skripten heraus. Es
gibt keine eigenständige Webanwendung, kein externes Backend und keine
externe Datenbank – Home Assistant ist Laufzeit- **und**
Verwaltungsumgebung zugleich.

## Voraussetzungen

- Eine laufende Home-Assistant-Installation, Version **2026.12.2 oder
  neuer** (siehe `hacs.json`). Diese Mindestversion ist eine
  **Sicherheitsvorgabe**: Home Assistant 2026.12.1 und älter enthalten die
  kritisch bewerteten Schwachstellen der JSON-Bibliothek `orjson` (Advisory
  von Trail of Bits vom 10.12.2026), behoben in 2026.12.2. HofKarte nutzt
  `orjson` nicht selbst, läuft aber im Home-Assistant-Prozess und ist von der
  Lücke im Kern mitbetroffen. Getestet wird mit dem Test-Framework für
  Home Assistant 2026.10.4 und einer Importprüfung gegen 2026.12.2 (siehe
  `CONTRIBUTING.md`).
- [HACS](https://hacs.xyz/) für die empfohlene Installation (nicht
  zwingend – manuelle Installation ist möglich, siehe unten).
- Kein Cloud-Konto, kein externer Dienst und keine zusätzlichen
  Python-Pakete für HofKarte selbst nötig (`requirements: []` in
  `manifest.json`). Der geführte Bilder-Upload nutzt Home Assistants
  eingebaute `image_upload`-Komponente (Abhängigkeit `Pillow`), die von
  Home Assistant automatisch mitinstalliert wird.
- Für den Entfernungs-Sensor: eine sinnvoll gesetzte Position der
  Home-Assistant-Installation (**Einstellungen → System → Allgemein**).
  Ohne diese bleibt der Sensor auf „unbekannt“.

## Installation

### Über HACS (empfohlen)

1. HACS öffnen.
2. Über die Drei-Punkte-Menü-Schaltfläche **Benutzerdefinierte
   Repositories** auswählen.
3. Dieses Repository (`https://github.com/rest-be/HofKarte`) als
   **Integration** hinzufügen.
4. „HofKarte“ in HACS suchen und installieren.
5. Home Assistant neu starten.

*Hinweis: Solange dieses Projekt nicht im HACS-Default-Store gelistet
ist, sind die Schritte 2–3 (benutzerdefiniertes Repository) nötig.*

### Manuelle Installation

Nur nötig, wenn HACS nicht zur Verfügung steht oder eine
Entwicklungsversion getestet werden soll:

1. Den Ordner `custom_components/hofkarte/` in das
   `custom_components`-Verzeichnis der Home-Assistant-Konfiguration
   kopieren.
2. Home Assistant neu starten.
3. Prüfen, dass beim Start keine Fehler zur Domain `hofkarte` im Log
   erscheinen (siehe „Fehlerbehebung“ unten).

### Deinstallation

1. Unter **Einstellungen → Geräte & Dienste** die HofKarte-Integration
   entfernen (Drei-Punkte-Menü → **Löschen**). Dabei werden Devices und
   Entities automatisch entfernt.
2. Die gespeicherten Hofladen-Daten liegen als JSON-Datei unter
   `.storage/hofkarte_hoflaeden` im Home-Assistant-Konfigurationsverzeichnis
   und werden **nicht** automatisch mitgelöscht – bei Bedarf manuell
   entfernen.
3. Bei manueller Installation zusätzlich den Ordner
   `custom_components/hofkarte/` löschen. Bei einer Installation über
   HACS die Integration in HACS deinstallieren.
4. Home Assistant neu starten.

## Einrichtung

Nach der Installation:

1. In Home Assistant zu **Einstellungen → Geräte & Dienste** wechseln.
2. **Integration hinzufügen** wählen und nach „HofKarte“ suchen.
3. Im Einrichtungsdialog einen Anzeigenamen für die Integration vergeben
   (z. B. „HofKarte“) und bestätigen.

HofKarte ist als Single-Instance-Integration konzipiert: Es kann nur
eine Instanz pro Home-Assistant-Installation eingerichtet werden, da sie
eine zentrale, HA-weite Hofladen-Verwaltung darstellt. Ein erneuter
Einrichtungsversuch wird entsprechend abgelehnt.

## Konfiguration

HofKarte unterscheidet zwei Arten von „Konfiguration“:

- **Die Integration selbst:** Der Config Flow fragt ausschliesslich
  einen Anzeigenamen ab (siehe „Einrichtung“). Über „Konfigurieren“ bei
  der Integration steht zusätzlich ein Options Flow („Einstellungen“)
  zur Verfügung: Standard-Sortierfeld/-richtung für die
  Hofladen-Übersicht sowie ein dauerhaft gespeicherter Standard-
  Suchradius für „🔍 Angaben automatisch ermitteln“ (20–2000 m,
  voreingestellt 200 m). Neu in `2026.11.0`: Schalter und Namen für die
  automatische Zuordnung von **Bereich und Label «HofKarte»** (siehe
  „Bereich und Label «HofKarte»“). Der Abruf-Timeout des Coordinators ist davon
  unabhängig und weiterhin nur auf Code-Ebene änderbar (ein
  Update-Intervall gibt es seit `2026.10.0-dev.7` nicht mehr) (siehe „Bekannte Einschränkungen“).
- **Die Hofladen-Daten:** Hofläden, ihre Stammdaten, Öffnungszeiten und
  ihr Sortiment werden **nicht** über die Home-Assistant-Konfiguration
  gepflegt, sondern über die grafische Verwaltungsoberfläche (siehe
  nächster Abschnitt) bzw. programmatisch über den Coordinator.

## Grafische Hofladenverwaltung

**Architekturentscheid:** Der ursprüngliche Umsetzungsplan sah für
Suche/Filter/Actions ohne eigene UI vor („Keine proprietäre REST-API“,
„Keine eigene UI“). Für HofKarte wurde davon bewusst abgewichen: Da Home
Assistant sowohl Laufzeit- als auch Verwaltungsoberfläche ist, wird die
Pflege der Hofladen-Daten über ein **eigenes Sidebar-Panel** mit
WebSocket-Backend abgebildet statt ausschliesslich über
Home-Assistant-Actions.

Nach der Einrichtung steht im Home-Assistant-Seitenmenü die
Verwaltungsseite **HofKarte** zur Verfügung (nur für Administratoren
sichtbar).

**Übersicht (Kacheln, Liste oder Karte):** Eine gemeinsame Steuerleiste
(Suche, „Nur geöffnet“, Sortierung, Umschalter) gilt für alle drei
Ansichten. **Kacheln:** ganze Kachel anklickbar (Details), ⋮-Menü mit
Route, Bearbeiten und Löschen; Auswahl-Checkboxen im Auswahlmodus (⋮-Menü oben rechts).
**Liste:** sortierbare Spalten (Name & Adresse, Ort, Status, Bewertung),
Kopf-Checkbox, ⋮-Menü je Zeile. **Karte:** Seitenliste neben der
eingebetteten Karte, abgeglichen mit den Stecknadeln, Info-Karte im Popup
und Legende der Statusfarben. Ausführlich im Handbuch
(`docs/handbuch.md`, „Übersicht“). Der
Öffnungsstatus wird serverseitig über dieselbe Funktion berechnet, die
auch die Entity „Geöffnet“ verwendet (`opening_hours.is_open`, siehe
`management.py`) – keine abweichende Berechnung im Browser. Details
zur Kartenansicht (Bibliothekswahl, externe Kommunikation) siehe
Abschnitt „Standort auf Karte anzeigen“ unten und
„Datenschutz- und Standort-Hinweise“.

**Export/Import:** In Kacheln und Liste lassen sich Hofläden per
Checkbox mehrfach auswählen und über einen Button als eine JSON-Datei
exportieren (z. B. für Sicherungen oder zur Weitergabe). Eine solche
Datei lässt sich über den Import-Button wieder einlesen; erkannte
Duplikate (Übereinstimmung von Name und, falls vorhanden, Adresse)
werden in einem Konfliktdialog mit farblich hervorgehobenen
Unterschieden zur Entscheidung („Aktualisieren“/„Beibehalten“)
vorgelegt – ohne Entscheidung bleibt der bestehende Datensatz
unverändert. Details siehe Handbuch, Abschnitt „Hofläden exportieren
und importieren“.

Dort können Administratoren:

- neue Hofläden erstellen,
- bestehende Hofläden bearbeiten,
- Stammdaten und Koordinaten ändern (Koordinateneingabe als
  WGS84-Dezimalgrad, siehe unten),
- reguläre und Sonderöffnungszeiten bearbeiten (pro Wochentag:
  Geschlossen / 24 Stunden geöffnet / Zeiten festlegen, mit beliebig
  vielen Intervallen),
- einen Hofladen als **24h-Automat** kennzeichnen (Checkbox bei den
  Öffnungszeiten: rund um die Uhr geöffnet, die Wochenzeiten entfallen;
  nur eine Sonder-Schliessung wie Betriebsferien unterbricht ihn),
- Angebote (vormals getrennt: Kategorien/Produkte, seither zusätzlich
  auf eine schlichte Namensliste ohne Gruppierung vereinfacht) und
  Zahlungsarten bearbeiten,
- Kontaktdaten erfassen (Mobilnummer, E-Mail – im Bearbeitungsformular
  im Abschnitt „Kontakt & Webseite“, in der Detailansicht als
  anklickbare Telefon-/E-Mail-Links),
- eine Bewertung von 0–5 Sternen vergeben (interaktive Sterne-Auswahl;
  erneuter Klick auf das zuletzt gefüllte Symbol setzt sie zurück),
- eine optionale Bemerkung erfassen (freies Textfeld, unabhängig von
  der Beschreibung),
- Hofläden kontrolliert löschen.

Zusätzlich gibt es eine **read-only Detailansicht** je Hofladen
(Klick auf die Kachel bzw. Zeile): ein Block «Auf einen Blick» (Bild,
Status, Sterne, Adresse, Schnellaktionen Route/Anrufen/E-Mail/Webseite) und
sieben **aufklappbare Gruppen** (Grunddaten, Adresse, Kontakt,
Öffnungszeiten, Angebote, Bilder, Herkunft) mit Kurzfassung und
Vollständigkeitspunkt (✓ / ½ / leer). Die Bearbeitungsansicht verwendet
dieselben Gruppen in derselben Reihenfolge, damit Informationen in beiden
Ansichten wiedererkennbar sind. «Angaben ergänzen» gleicht fehlende Angaben
ab; «Bearbeiten» öffnet das Formular.

Änderungen werden direkt im integrationsinternen Home-Assistant-Storage
persistiert und ohne Neustart an Coordinator, Devices und Entities
weitergegeben. Die Verwaltungsoberfläche verwendet ausschliesslich
lokale Home-Assistant-Mechanismen (kein externer Dienst).

### Koordinaten (WGS84)

Die Verwaltungsoberfläche erfasst und zeigt Koordinaten als
**WGS84-Dezimalgrad** (Latitude/Longitude) – identisch zum
Speicherformat (`Hofladen.latitude`/`longitude`) und zu Home Assistants
eigener Standortangabe, daher **ohne jede Umrechnung**. Ein deutlich
sichtbarer, blau hinterlegter Infobutton (ⓘ) neben den Eingabefeldern
erklärt Latitude/Longitude kurz direkt im Formular – farblich/
gestalterisch konsistent zur restlichen Home-Assistant-Oberfläche
(nutzt die Home-Assistant-Theme-Farbe `--info-color`, passt sich damit
hellen wie dunklen Themes an).

**Standort auf Karte anzeigen (Bearbeiten):** Neben den Koordinaten
steht im Bearbeitungsformular weiterhin ein Button „🗺️ Auf Google Maps
anzeigen“ zur Verfügung, der den Standort anhand der gerade
eingegebenen WGS84-Koordinaten in einem neuen Browser-Tab auf Google
Maps öffnet (Standort-Pin, keine Route) – zur Kontrolle der Eingabe,
solange noch keine gespeicherte, konsistente Adresse vorliegt. Der
Button ist deaktiviert, solange keine gültigen Koordinaten hinterlegt
sind. Öffnet nur eine externe, rein lesende Kartenansicht – verändert
keine Daten.

**Route zum Hofladen (Kacheln, Liste, Details):** In Kacheln und Liste
liegen beide Routen im ⋮-Menü des Hofladens, in der Detailansicht steht
statt des Kartenlinks eine kompakte Routing-Auswahl mit zwei
Icon-Buttons zur Verfügung: 🗺️ öffnet eine Wegbeschreibung
(Route, nicht nur ein Pin) in Google Maps, 🧭 dieselbe Wegbeschreibung
in Apple Maps – jeweils in einem neuen Browser-Tab, ausgehend vom
aktuellen Standort. Ist eine Adresse hinterlegt, wird sie als
Routenziel verwendet; sonst, falls vorhanden, die WGS84-Koordinaten.
Ohne Adresse und ohne gültige Koordinaten sind beide Buttons
deaktiviert. Beide Kartendienste erhalten das Ziel als reinen
Freitext bzw. `lat,lon` – es findet keine eigene Geocoding-Umwandlung
und keine Kommunikation mit einem zusätzlichen Geodienst statt.

**Eingebettete Kartenansicht (alle Hofläden gleichzeitig):** Die
Übersichtsansicht „🗺️ Karte“ zeigt zusätzlich zur externen
Routing-Auswahl eine **eingebettete** Karte mit einer Stecknadel für
**jeden** Hofladen mit gültigen Koordinaten gleichzeitig – dafür
technisch nötig, da eine einzelne externe Karte immer nur einen
Standort zeigt. Die Marker sind analog zur Statusfarbgebung in
Kacheln-/Listenansicht nach Öffnungsstatus eingefärbt (grün geöffnet,
grau geschlossen, sonst die bisherige Standardfarbe bei unbekanntem
Status). Umgesetzt mit [Leaflet](https://leafletjs.com/) `1.9.4`
und OpenStreetMap-Kartenkacheln. Leaflet (und, ab 200 Markern,
`leaflet.markercluster` `1.5.3`) liegt **unverändert im Repository**
(`static/vendor/`, Lizenzen und Prüfsummen in `THIRD_PARTY_NOTICES.md`)
und wird von Home Assistant selbst ausgeliefert – **kein CDN**. Es wird
bewusst erst beim ersten Öffnen dieser Ansicht geladen, keine
Build-Pipeline, kein API-Schlüssel nötig. Lässt sich die Bibliothek nicht
laden, erscheint eine Meldung mit „Erneut versuchen“ (keine automatische
Wiederholungsschleife). Das ist eine bewusste, im Architekturdokument
begründete Ausnahme vom Projektgrundsatz „keine neuen Abhängigkeiten“
(siehe `docs/architecture.md`). Der Klick auf eine Stecknadel führt über ein
Popup mit Button „Zur Detailansicht“ zur selben Detailansicht wie in
Kacheln/Liste.

**Technischer Aufbau:** `frontend.py` registriert das Sidebar-Panel
sowie die statischen JS-Assets; `management.py` stellt dafür
WebSocket-Befehle bereit (`hofkarte/management/list|save|delete`,
require_admin-geschützt) und delegiert alle Schreibzugriffe an den
Coordinator (`async_save_hofladen`/`async_delete_hofladen`) – keine
eigene Datenhaltung neben dem Coordinator. Die Detailansicht benötigt
keinen eigenen Backend-Endpunkt: Sie zeigt read-only die über
`hofkarte/management/list` bereits geladenen Daten des jeweiligen
Hofladens an.

## Hofladen erfassen und ergänzen

In der Übersicht oben rechts auf **«Hofladen erfassen»** klicken. Die
Einstiegsseite bietet drei Wege (vor dem Speichern wird immer geprüft, ob
es den Hofladen schon gibt):

1. **Ich stehe vor dem Hofladen (Schnellerfassung):** Der Standort des
   Geräts wird auf Klick ermittelt (der Browser fragt um Freigabe;
   Voraussetzung ist HTTPS). Hofläden aus OpenStreetMap in der Nähe
   erscheinen mit Entfernung («Wahrscheinlich dieser», Warnung
   «Möglicherweise schon erfasst»); der Umkreis lässt sich auf 100/250/500 m
   stellen. Danach genügen Name, optional ein Foto (Kamera) und die
   Webseite. Abschluss ist «Gespeichert» mit der Liste **«Noch offen»**
   (Öffnungszeiten, Angebote, Zahlungsarten, Foto).
2. **Ich habe eine Webseite:** Schrittanzeige *Webseite → Auslesen →
   Prüfen*. Die Seite wird gelesen (nur wenn `robots.txt` es erlaubt,
   höchstens 4 Seiten desselben Hosts, 1 s Pause). In der Prüfansicht
   stehen die Angaben Feld für Feld mit Quelle und Abweichungswarnung,
   daneben eine **Vorschau**. «In Formular übernehmen» öffnet das
   Formular; gespeichert wird erst dort.
3. **Von Hand erfassen:** leeres Formular.

**Angaben ergänzen / aktualisieren** (Knopf im Detail, Hinweis «Noch
unvollständig», «Noch offen»-Seite): Ein bestehender Hofladen wird mit
Webseite und/oder OpenStreetMap verglichen. Die Tabelle zeigt
**Angabe · Aktuell · Gefunden · Status** (Lücke, Abweichend, Ergänzung,
Gleich). **Lücken sind vorgewählt, Abweichungen nie**; Angebote und
Zahlungsarten werden ergänzt, nie ersetzt. «Auswahl übernehmen» öffnet das
Formular mit den gewählten Werten, gespeichert wird erst dort.

Die «Erweiterte Suche» (Koordinaten von Hand, grösserer Umkreis, mehr
OpenStreetMap-Tags) bleibt über die Einstiegsseite erreichbar. Beschreibungstexte
werden nie automatisch übernommen.

**Optional: KI-Auswertung.** Wählst du in den HofKarte-Einstellungen eine
Entität von Home Assistants „AI Task“ (z. B. lokal mit Ollama), erscheint
bei den Abläufen mit Webseite die Option „Text der Webseite mit KI
auswerten“ (nie vorangekreuzt, mit Datenschutzhinweis). Die KI ergänzt
Angebote, Zahlungsarten und Öffnungszeiten, aber nur Begriffe, die
**wörtlich im Text der Website stehen**, gelten als belegt; alles andere
erscheint getrennt als „Vermutung“, nicht vorausgewählt. Die KI läuft
nachträglich: das bereits Vorliegende lässt sich vorab prüfen («Vorliegendes
prüfen»), spätere KI-Ergebnisse ändern die getroffene Auswahl nicht. Bei
Cloud-Anbietern verlässt der Website-Text dein Netzwerk. Ohne Auswahl ist
keine KI beteiligt; bei einem KI-Fehler bleibt das Ergebnis ohne KI. Die
Herkunft der Werte steht danach in der Detailansicht unter „Quellen“.
OpenStreetMap-Daten: © OpenStreetMap-Mitwirkende (ODbL). Technik:
[`architecture.md`](docs/architecture.md), Sicherheit:
[`SECURITY.md`](SECURITY.md).

**Zugänglichkeit:** Bei jedem Schrittwechsel springt der Fokus auf die
Überschrift, Schritte und Statusmeldungen sind für Screenreader
beschriftet, alle Bedienelemente sind per Tastatur erreichbar, und
Animationen respektieren «Bewegung reduzieren».

## Bereitgestellte Devices

Jeder Hofladen wird als logisches Device in der
Home-Assistant-Geräteverwaltung abgebildet
(`custom_components/hofkarte/device.py`) – **kein physisches Gerät**.

- Der Device-Identifier basiert ausschliesslich auf der stabilen
  Hofladen-ID und ändert sich nie zwischen Neustarts oder Reloads.
- Es werden bewusst **keine** Hersteller- oder Modell-Angaben gesetzt:
  Ein Hofladen hat fachlich weder Hersteller noch Modell.
- Die Device Registry wird beim Einrichten und bei jedem weiteren
  Coordinator-Update synchronisiert: neu hinzugekommene Hofläden
  erhalten ein Device, entfernte Hofläden verlieren ihres. Wiederholte
  Synchronisationen (z. B. bei einem Reload) erzeugen keine Duplikate.
- Mehrere Hofläden sind durch ihre eindeutigen Identifiers sauber
  voneinander getrennt.

### Bereich und Label «HofKarte» (ab `2026.11.0`)

Jeder Hofladen wird automatisch dem Bereich **«HofKarte»** zugeordnet
(am Device; die Entities erben den Bereich) und erhält das Label
**«HofKarte»** (am Device **und** an allen zugehörigen Entities). So lassen
sich Hofläden in Dashboards, Automationen und Filtern leicht ansprechen.

- Bereich und Label werden beim ersten Bedarf angelegt; gibt es bereits
  einen Bereich bzw. ein Label mit diesem Namen, wird es wiederverwendet.
- Hat ein Device schon einen **anderen Bereich**, bleibt dieser erhalten;
  das Label wird trotzdem gesetzt.
- Jedes Device und jede Entity wird nur **einmal** behandelt. Entfernst du
  das Label oder den Bereich von Hand, setzt HofKarte ihn nicht ungefragt
  neu.
- Bestehende Hofläden werden beim ersten Start nach dem Update einmalig
  nachgezogen.
- In den Einstellungen (**Konfigurieren**) lässt sich die Zuordnung
  **abschalten** (es wird nichts entfernt, nur nichts Neues zugeordnet) und
  der **Name** von Bereich und Label ändern (Standard «HofKarte»). Eine
  Umbenennung benennt den von HofKarte verwalteten Bereich bzw. das Label
  um, sodass bestehende Zuordnungen mitziehen; hast du den Namen selbst von
  Hand geändert, bleibt er unangetastet und es wird ein Bereich/Label mit dem
  neuen Namen verwendet oder angelegt.

## Bereitgestellte Entities

Für jeden Hofladen werden folgende Entities bereitgestellt (jeweils dem
zugehörigen Device zugeordnet, `unique_id` stabil aus der Hofladen-ID
gebildet):

| Plattform       | Entity                | Device Class | Attribute                     |
|------------------|------------------------|--------------|--------------------------------|
| `binary_sensor`  | Geöffnet               | –            | Sortiment & Eigenschaften (siehe unten) |
| `sensor`         | Nächste Öffnung        | `timestamp`  | –                              |
| `sensor`         | Nächste Schliessung    | `timestamp`  | –                              |
| `sensor`         | Entfernung             | `distance`   | –                              |
| `sensor`         | Bewertung              | –            | –                              |
| `image`          | Hauptbild              | –            | Bilder (siehe unten)          |

Für den Binary Sensor wurde bewusst **keine** Device Class gesetzt: Es
gibt keine passende Home-Assistant-Device-Class für „Geschäft geöffnet“
(vorhandene Klassen wie `opening` beziehen sich auf physische Öffnungen
wie Türen/Fenster).

Neu über die Verwaltungsoberfläche hinzukommende Hofläden erhalten
automatisch alle sechs Entities, ohne dass ein Reload nötig ist. Entities
werden „unavailable“, sobald der letzte Coordinator-Abruf fehlgeschlagen
ist oder der Hofladen aus den Daten verschwunden ist.

### Öffnungsstatus

Die drei zeit-/öffnungsbezogenen Entities beziehen ihren Wert
ausschliesslich aus dem dafür vorgesehenen Modul
`custom_components/hofkarte/opening_hours.py`. Dieses Modul berechnet
den Öffnungsstatus deterministisch anhand der regulären Öffnungszeiten
und Sonderöffnungszeiten:

- Montag bis Sonntag, mehrere Intervalle pro Tag
- Sonderöffnungszeiten überschreiben reguläre Zeiten vollständig,
  inklusive Sonder-Schliessungen über einen Datumsbereich
- Mitternachtsüberschreitende Intervalle (z. B. 22:00–02:00)
- Wochenwechsel (z. B. ein Sonntagabend-Intervall, das in den Montag
  hineinreicht)
- Zeitzone des Home-Assistant-Systems (zeitzonenbewusste Berechnung
  statt naiver Datums-/Uhrzeit-Arithmetik)

Hat ein Hofladen überhaupt keine Öffnungszeiten hinterlegt, liefern die
Funktionen bewusst „unbekannt“ statt fälschlich „geschlossen“ zu
behaupten.

**Bekannte Grenze:** Bei Uhrzeiten, die exakt in eine
Sommerzeit-Umstellungslücke fallen oder im doppelt vorkommenden Bereich
beim Zurückstellen liegen, wird die von Python/`zoneinfo` standardmässig
gewählte Auflösung verwendet (keine explizite Disambiguierung für diese
seltenen Grenzfälle).

### Sortiment und Eigenschaften

**Architekturentscheid:** Die früher getrennten Fachbereiche
„Kategorien“ und „Produkte“ wurden zunächst zu einem gemeinsamen
Fachbereich „Angebote“ zusammengelegt und danach – nach weiterer
Vereinfachung – auf eine **schlichte Namensliste ohne Gruppierung**
reduziert: Ein Angebot ist heute nur noch ein Name (z. B.
„Kartoffeln“), ohne separate Kategorien-/Gruppen-Zuordnung. Ein
zwischenzeitlich eingeführtes Gruppen-Feld wurde wieder entfernt, da
der Mehrwert der Gruppierung den zusätzlichen Pflegeaufwand nicht
rechtfertigte. Bestehende, im alten Format gespeicherte Daten
(getrennte „Kategorien“/„Produkte“) werden beim Einlesen automatisch zu
flachen Angeboten migriert (siehe „Unter der Haube“ unten); ein
eventuell noch vorhandenes Gruppen-Feld wird dabei ignoriert.

**Ebenfalls entfernt:** Die früheren Fachbereiche „Verkaufsarten“ und
„Merkmale“ existieren nicht mehr. Bestehende Daten mit diesen Feldern
werden beim Einlesen weiterhin fehlerfrei verarbeitet, die Felder aber
nicht mehr angezeigt oder durchsucht.

Angebote und Zahlungsarten sind fachlich keine Messwerte und
rechtfertigen keine eigenen Sensoren. Sie werden daher als
Zusatzattribute **ausschliesslich** am Binary Sensor „Geöffnet“
bereitgestellt (`custom_components/hofkarte/attributes.py`). Diese
beiden Fachbereiche können pro Hofladen über die Verwaltungsseite
bearbeitet werden.

```yaml
angebote: ["Kartoffeln", "Honig"]
zahlungsarten: ["Bargeld", "TWINT"]
```

- Fehlende Sammlungen ergeben stets eine leere Liste, nie einen
  fehlenden Wert (stabile Struktur unabhängig vom
  Vollständigkeitsgrad der Daten).
- Namen werden für eine deterministische Darstellung sortiert
  (Unicode-Codepoint-Reihenfolge – **keine** lokalisierte deutsche
  Kollation; Umlaute landen dadurch nach „Z“ statt bei A/O/U
  einsortiert).
- Diese Attribute werden bewusst **nicht** auf die beiden
  Zeitpunkt-Sensoren dupliziert, um dieselben (teils umfangreichen)
  Daten nicht mehrfach über mehrere Entities hinweg zu wiederholen.

### Entfernung

Der Sensor „Entfernung“ zeigt die Luftlinien-Entfernung eines Hofladens
zur konfigurierten Home-Assistant-Position in Kilometern
(`custom_components/hofkarte/distance.py`), berechnet über die
Haversine-Formel. Zustand „unbekannt“, wenn der Hofladen keine
Koordinaten hinterlegt hat oder die Home-Assistant-Position nicht
bekannt ist – es wird kein Wert erfunden oder geschätzt (siehe
„Datenschutz- und Standort-Hinweise“ unten).

### Bilder

Jeder Hofladen zeigt sein Hauptbild über eine native
Home-Assistant-`image`-Entity (`custom_components/hofkarte/image.py`,
Sicherheitsprüfung in `images.py`):

- **Hauptbild:** das erste Bild mit einer sicheren, ladbaren URL.
  Reihenfolge der hinterlegten Bilder bestimmt die Priorität; über die
  Verwaltungsoberfläche lässt sich ein beliebiges Bild als Hauptbild
  festlegen (verschiebt es an den Anfang der Liste).
- **Weitere Bilder:** stehen als Zusatzattribut (`weitere_bilder`) an
  derselben Entity zur Verfügung, nicht als eigene Entities oder
  Galerie.
- **Geführter Upload:** In der Verwaltungsoberfläche kann ein Bild
  über einen dedizierten Button „📤 Bild hochladen“ direkt hochgeladen
  werden (Dateiauswahl, JPEG/PNG/GIF, max. 10 MB) – alternativ bleibt
  die manuelle Eingabe einer externen Bild-Adresse verfügbar.
  Hochgeladene Bilder werden über Home Assistants eigene
  `image_upload`-Komponente gespeichert und ausgeliefert (kein eigener
  Upload-Mechanismus). Wird ein hochgeladenes Bild entfernt, wird die
  zugrunde liegende Datei ebenfalls gelöscht.
- **Sicherheitsprüfung:** Nur `http`/`https`-URLs werden akzeptiert
  (kein `file://`, `data:`, keine rohen Dateisystempfade), keine
  eingebetteten Zugangsdaten. Bei frei eingegebenen externen Adressen
  wird zusätzlich jede literale private/interne IP-Adresse abgelehnt;
  diese Prüfung ist rein syntaktisch (keine DNS-Auflösung, um den
  Home-Assistant-Event-Loop nicht zu blockieren; interne Hostnamen wie
  `*.local`/`*.lan` und unübliche IP-Schreibweisen werden abgelehnt) –
  ein Domainname, der
  erst später auf eine private Adresse auflöst, wird dadurch nicht
  erkannt. Über den geführten Upload erzeugte Bilder sind von der
  IP-Adressbereichs-Prüfung ausgenommen (ihre Vertrauenswürdigkeit
  ergibt sich aus der Herkunft – von HofKarte selbst über den
  offiziellen Home-Assistant-Upload-Weg erzeugt – nicht aus dem
  Adressbereich; sie zeigen typischerweise auf die eigene, private
  Home-Assistant-Instanz und würden sonst fälschlich abgelehnt).
- **Fehlende/ungültige Bilder** werden robust behandelt (leeres
  Hauptbild statt Fehler).

## Actions/Services

Für Automationen, Skripte und Dashboards steht die Action
`hofkarte.hoflaeden_suchen` zur Verfügung
(`custom_components/hofkarte/services.py`, Fachlogik in `search.py`):

**Parameter** (alle optional, werden UND-verknüpft):

| Parameter        | Typ     | Bedeutung                                              |
|-------------------|---------|----------------------------------------------------------|
| `suchbegriff`     | Text    | Freitextsuche (Gross-/Kleinschreibung egal) über Name, Beschreibung, Ort |
| `angebot`         | Text    | Exakter Name eines Angebots                              |
| `zahlungsart`     | Text    | Exakter Name einer Zahlungsart                            |
| `nur_geoeffnet`   | Bool    | Nur aktuell geöffnete Hofläden                            |

**Rückgabedaten** (`response_variable` in Skripten/Automationen
nutzbar):

```yaml
anzahl_treffer: 1
hoflaeden:
  - id: hof-mueller
    name: Hofladen Müller
    geoeffnet: true
```

- Filter (`angebot`, …) verlangen exakte Übereinstimmung
  (case-insensitive); der `suchbegriff` erlaubt Teilstring-Treffer.
- Ein Hofladen ohne bekannten Öffnungsstatus gilt bei
  `nur_geoeffnet: true` **nicht** als Treffer.
- Rückgabedaten sind bewusst knapp gehalten (ID, Name, Öffnungsstatus)
  statt einer vollständigen Kopie aller Hofladen-Felder.

**Bewusst nicht implementiert:** eine „Daten aktualisieren“-Action
(deckt Home Assistants eingebaute Action `homeassistant.update_entity`
bereits ab), separate Actions je Filterdimension, sowie eine
proprietäre REST-API oder eine Suche über andere Integrationen hinweg.

Daneben steht die Action `hofkarte.hoflaeden_in_naehe` zur Verfügung,
die – anders als `hoflaeden_suchen` und der `Entfernung`-Sensor (beide
gegen die fixe, konfigurierte Home-Assistant-Position) – gegen einen
beliebigen, bei jedem Aufruf mitgegebenen Standort prüft:

**Parameter:**

| Parameter        | Typ     | Pflicht | Bedeutung                                           |
|-------------------|---------|---------|------------------------------------------------------|
| `latitude`        | Zahl    | ja      | Breitengrad des Bezugspunkts                          |
| `longitude`       | Zahl    | ja      | Längengrad des Bezugspunkts                           |
| `radius_meter`    | Zahl    | ja      | Suchradius in Metern um den Bezugspunkt               |
| `nur_geoeffnet`   | Bool    | nein    | Nur aktuell geöffnete Hofläden                        |
| `min_bewertung`   | Zahl (0–5) | nein | Nur Hofläden mit mindestens dieser Bewertung – einfacher „nur Favoriten“-Filter, der das bestehende, geteilte `bewertung`-Feld wiederverwendet statt ein eigenes Favoriten-Feld einzuführen. Ein Hofladen ohne Bewertung (Standardwert 0) erfüllt keinen `min_bewertung`-Wert grösser 0. |

**Rückgabedaten**, aufsteigend nach Entfernung sortiert:

```yaml
anzahl_treffer: 1
hoflaeden:
  - id: hof-mueller
    name: Hofladen Müller
    geoeffnet: true
    entfernung_meter: 340
    bewertung: 5
```

Es werden dabei **keine** Standortdaten durch die Integration
gespeichert oder verfolgt – der Bezugspunkt wird bei jedem Aufruf frisch
übergeben (z. B. aus den `latitude`/`longitude`-Attributen einer
`person`- oder `device_tracker`-Entity). Siehe auch das mitgelieferte
Automation-Blueprint im Abschnitt „Mobile PWA“ unten.

## Beispiele für Automationen

**Benachrichtigung, wenn ein Lieblings-Hofladen öffnet:**

```yaml
alias: "Hofladen Müller ist offen"
trigger:
  - trigger: state
    entity_id: binary_sensor.hofladen_mueller_geoeffnet
    to: "on"
action:
  - action: notify.mobile_app
    data:
      message: "Hofladen Müller hat gerade geöffnet."
```

**Abendliche Ansage geöffneter Hofläden mit Kartoffeln in der Nähe:**

```yaml
alias: "Kartoffel-Hofläden Abendübersicht"
trigger:
  - trigger: time
    at: "17:30:00"
action:
  - action: hofkarte.hoflaeden_suchen
    data:
      angebot: Kartoffeln
      nur_geoeffnet: true
    response_variable: treffer
  - action: notify.mobile_app
    data:
      message: >-
        {% if treffer.anzahl_treffer > 0 %}
          {{ treffer.anzahl_treffer }} Hofladen/-läden mit Kartoffeln noch geöffnet:
          {{ treffer.hoflaeden | map(attribute='name') | join(', ') }}
        {% else %}
          Aktuell ist kein Hofladen mit Kartoffeln geöffnet.
        {% endif %}
```

**Dashboard-Karte für einen Hofladen** (Beispiel, nicht Teil der
Integration): Da `image`-Entities in Lovelace-Bildkarten funktionieren,
kann eine Picture-Entity-Karte direkt `image.hofladen_mueller_hauptbild`
verwenden.

**Mitgeliefertes Blueprint – Benachrichtigung bei Hofladen in der
Nähe:** Statt die Action `hoflaeden_in_naehe` selbst zu verdrahten,
kann das Automation-Blueprint
[`blueprints/automation/hofkarte/naehe_benachrichtigung.yaml`](blueprints/automation/hofkarte/naehe_benachrichtigung.yaml)
importiert werden (*Einstellungen → Automatisierungen & Szenen →
Blueprints → Blueprint importieren*). Es löst bei jeder
Standortänderung einer `person`- oder `device_tracker`-Entity eine
frei wählbare Benachrichtigungs-Aktion aus, wenn sich ein Hofladen
innerhalb des konfigurierten Radius befindet.

### Einrichtungsanleitung: Push-Benachrichtigung bei Hofladen in der Nähe

Dieser Abschnitt beschreibt Schritt für Schritt, wie die
Nähe-Benachrichtigung aufs Smartphone eingerichtet wird. **Es wird
keine eigene Push-Infrastruktur benötigt** – die Benachrichtigung
läuft über die offizielle Home Assistant Companion App, die bereits
eine zuverlässige, verschlüsselte Push-Zustellung mitbringt. Dieses
Blueprint dient lediglich dazu, bei Bedarf eine solche Aktion
auszulösen.

1. **Companion App installieren und verbinden.** Auf dem Smartphone
   die „Home Assistant“-App aus dem App Store bzw. Play Store
   installieren und mit der eigenen Home-Assistant-Instanz verbinden
   (Benutzerkonto, nicht zwingend dasselbe technische Konto wie das
   für die PWA – siehe Abschnitt „Mobile PWA“ unten). Dabei legt die
   App automatisch eine `notify.mobile_app_<gerätename>`-Aktion sowie
   eine `person`-/`device_tracker`-Entity mit dem Standort dieses
   Geräts an.
2. **Standortfreigabe aktivieren.** In den App-Einstellungen unter
   *Einstellungen → Begleit-App → Standort* die Standortfreigabe an
   Home Assistant erlauben (im Hintergrund, nicht nur bei geöffneter
   App – sonst wird kein Standortwechsel erkannt, wenn das Smartphone
   gerade nicht aktiv genutzt wird).
3. **Blueprint importieren.** In Home Assistant unter *Einstellungen
   → Automatisierungen & Szenen → Blueprints → Blueprint importieren*
   die URL
   `https://github.com/rest-be/HofKarte-HA/blob/develop/blueprints/automation/hofkarte/naehe_benachrichtigung.yaml`
   eingeben und importieren.
4. **Automation aus dem Blueprint erstellen.** Unter *Automatisierungen
   → Automatisierung erstellen → Aus Blueprint* das importierte
   Blueprint „HofKarte – Benachrichtigung bei Hofladen in der Nähe“
   auswählen und folgende Eingaben setzen:
   - **Standort:** die im Schritt 1 angelegte `person`- oder
     `device_tracker`-Entity des eigenen Smartphones.
   - **Radius:** z. B. `500` m.
   - **Nur wenn geöffnet:** aktiviert lassen, wenn nur bei
     tatsächlich offenen Hofläden benachrichtigt werden soll.
   - **Mindestbewertung (nur Favoriten):** optional – z. B. `4`, wenn
     nur bei mit mindestens 4 von 5 Sternen bewerteten
     Lieblings-Hofläden benachrichtigt werden soll. `0` (Standard)
     bedeutet keine Einschränkung.
   - **Benachrichtigungs-Aktion:** die im Schritt 1 angelegte
     `notify.mobile_app_<gerätename>`-Aktion, z. B. mit folgenden
     Daten:
     ```yaml
     action: notify.mobile_app_mein_smartphone
     data:
       title: "Hofladen in der Nähe"
       message: >-
         {{ hofladen_name }} ist {{ entfernung_meter }} m entfernt
         (Bewertung: {{ bewertung }}/5).
     ```
     Die Vorlagen-Variablen `hofladen_name`, `entfernung_meter` und
     `bewertung` stehen hier automatisch zur Verfügung (siehe
     Blueprint-Beschreibung).
5. **Automation speichern und testen.** Nach dem Speichern einmal den
   Standort des Smartphones ändern (oder testweise den Radius
   grosszügig wählen) und prüfen, ob die Benachrichtigung ankommt.
   Bei Problemen helfen *Einstellungen → System → Protokolle* sowie
   die Traces der Automation (*Automatisierungen → … → Traces/Verlauf
   öffnen*).

## Mobile PWA

Unabhängig von dieser Integration wird unter
[`rest-be/HofKarte-PWA`](https://github.com/rest-be/HofKarte-PWA) eine
Progressive Web App entwickelt, die HofKarte als dünner Client dieser
Integration nutzt – **ohne eigene Datenhaltung**: Sämtliche Hofladen-
Daten bleiben in dieser Integration, die PWA liest und schreibt
ausschliesslich über die bestehende Home-Assistant-WebSocket-API
(`hofkarte/management/*`). Die PWA ist auf Deutsch, Französisch, Italienisch
und Englisch verfügbar und lässt sich auf dem Smartphone wie eine App
installieren.

### Welche PWA-Version passt zu welcher Integrationsversion?

| HofKarte-PWA | benötigt HofKarte (HA) | Hinweis |
|---|---|---|
| 2.1.x | ab `2026.10.1` | alle Funktionen ausser dem Schalter «24h-Automat» |
| 2.1.x | ab `2026.10.2` | zusätzlich Schalter «24h-Automat» |
| 2.0.0 | ab `2026.10.1` | alle Funktionen ausser dem Schalter «24h-Automat» |
| 2.0.0 | ab `2026.10.2` | zusätzlich Schalter «24h-Automat» |
| 1.12.x | ab `2026.10.1` | „Hofladen finden“ (ab 1.12.0) |
| 1.11.x | ab `2026.10.0` | Foto-Upload über WebSocket (ab 1.11.0) |

Ist die Integration älter als von der PWA benötigt, bleiben die übrigen
Funktionen nutzbar; die betroffene Funktion meldet dann einen Fehler beim
Speichern bzw. steht nicht zur Verfügung. Bitte zuerst die Integration
aktualisieren.

### Voraussetzungen auf Seiten dieser Integration

- **Eigener Admin-Benutzer** (z. B. „HofKarte“) als technisches
  Service-Konto für die PWA, mit einem eigenen Long-Lived Access Token
  pro Gerät (granulare Widerrufbarkeit bei Geräteverlust) statt eines
  persönlichen Kontos oder eines gemeinsamen Passworts. Alle schreibenden
  Befehle sowie „Hofladen finden“ und die KI-Auswertung erfordern
  Administratorrechte.
- **`cors_allowed_origins`** in `configuration.yaml`, damit der Browser
  Anfragen von der die PWA ausliefernden Origin (z. B. GitHub Pages)
  akzeptiert – siehe Home-Assistant-Dokumentation zu `http:`. Für den
  **Foto-Upload** ist das seit `2026.10.0` nicht mehr nötig: Die PWA
  (ab 1.11.0) nutzt den WebSocket-Befehl
  `hofkarte/management/upload_image` (nur Admin, JPEG/PNG/GIF, bis
  3 MiB). Nur Fotos über ca. 2.5 MB weichen auf den REST-Upload aus,
  der CORS weiterhin braucht (die PWA verkleinert Fotos vorher auf
  max. 1600 px).
- **Interner HTTPS-Zugriff** auf diese Home-Assistant-Instanz (z. B.
  über eine eigene DuckDNS-Domain mit Let's-Encrypt-Zertifikat per
  DNS-01-Challenge): Eine über `https://` ausgelieferte PWA darf aus
  Browser-Sicherheitsgründen (*Mixed Content*) keine Verbindung zu
  einer nur über `http://` erreichbaren Home-Assistant-Instanz
  aufbauen, auch nicht innerhalb eines VPNs.
- Die Nähe-Benachrichtigung der PWA nutzt die oben beschriebene Action
  `hoflaeden_in_naehe` bzw. das mitgelieferte Automation-Blueprint,
  ausgelöst über die Standort-Entities der offiziellen Home Assistant
  Companion App.

### Was die PWA kann (Stand 2.1.0)

Übersicht als Liste oder Karte mit Suche, Filtern und Sortierung nach
Entfernung; Detailansicht mit Öffnungsstatus, Teilen und Route (Google Maps
oder Apple Karten, einstellbar); Erfassen und Bearbeiten inklusive
24h-Automat und Fotos; Sonderöffnungszeiten bearbeiten sowie Öffnungszeiten
schneller erfassen (Vorlagen, Tage kopieren, Zeittext); „Schild lesen“
(Foto eines Hofladen-Schilds, Texterkennung auf dem Gerät); „Hofladen finden“
und „Angaben ergänzen“ (Website und OpenStreetMap, optional KI); Offline-Betrieb mit Warteschlange und
Konfliktbehandlung bei gleichzeitiger Bearbeitung. Der **Standort** wird nur
auf ausdrücklichen Tipp abgefragt und nie gespeichert. Die Anleitung für
Endanwender:innen steht im Repository der PWA
(`docs/benutzerhandbuch.md`).

## Unter der Haube (technische Referenz)

Dieser Abschnitt richtet sich an technisch interessierte
Nutzer:innen/Entwickler:innen und ist für den normalen Betrieb nicht
nötig.

### Internes Datenmodell

Intern verwaltet HofKarte einen Hofladen als typisierte, unveränderliche
Datenstruktur (`custom_components/hofkarte/models.py`) mit u. a.
Stammdaten (Name, Beschreibung, Bemerkung, Adresse, PLZ/Ort, Land,
Koordinaten, Webseite), regelmässigen Öffnungszeiten und
datumsbezogenen Sonderöffnungszeiten, Angeboten/Zahlungsarten sowie
optionalen Bildern. Rohdaten werden über
`custom_components/hofkarte/parsing.py` in dieses Modell überführt und
dabei validiert (`HofladenValidationError` bei ungültigen
Pflichtfeldern; fehlende optionale Felder werden robust auf leere
Werte abgebildet). Im alten Format (getrennte `kategorien`/`produkte`)
gespeicherte Daten werden dabei automatisch und verlustfrei in die
einheitliche `angebote`-Struktur migriert (siehe Abschnitt „Sortiment
und Eigenschaften“).

Für Öffnungszeiten und Sonderöffnungszeiten gilt: Ende gleich Beginn ist
ungültig; Ende **vor** Beginn ist hingegen gültig und bedeutet ein
Intervall, das die Mitternacht überschreitet (z. B. 22:00–02:00).

### Datenabruf (Coordinator)

Ein zentraler `HofKarteUpdateCoordinator`
(`custom_components/hofkarte/coordinator.py`) ruft die Hofladen-Rohdaten
asynchron ab, validiert sie und stellt das Ergebnis für die gesamte
Integration bereit. Alle Entities lesen ausschliesslich aus dem
Coordinator – es gibt keine Mehrfachabfragen pro Entity.

- Asynchroner Abruf mit konfigurierbarem Timeout (Standard: 30 Sekunden)
- Kein periodischer Abruf (seit `2026.10.0-dev.7`): Änderungen werden
  inkrementell übernommen, zeitabhängige Zustände (Geöffnet, Nächste
  Öffnung/Schliessung) aktualisieren sich **zeitgenau** zum nächsten
  Statuswechsel
- Initialer Datenabruf beim Einrichten der Config Entry; schlägt dieser
  fehl, versucht Home Assistant die Einrichtung automatisch später
  erneut
- Einzelne ungültige Datensätze werden übersprungen und geloggt, statt
  den gesamten Abruf scheitern zu lassen
- Bei einem späteren Fehlversuch bleiben die zuletzt erfolgreich
  abgerufenen Daten erhalten

### Optimistische Versionierung und Konflikterkennung

Jeder Hofladen trägt ein Feld `version` (fortlaufende Ganzzahl, beginnt
bei 1). Grundlage dafür ist, dass mehrere Geräte denselben Hofladen
unabhängig voneinander bearbeiten können – insbesondere die
HofKarte-PWA im Offline-Betrieb (eine Änderung wird dort lokal
zwischengespeichert und erst beim nächsten Verbindungsaufbau
synchronisiert, siehe `rest-be/HofKarte-PWA`). Ohne Versionierung
würde eine verspätet nachgereichte Offline-Änderung eine
zwischenzeitlich von einem anderen Gerät bereits gespeicherte Änderung
stillschweigend überschreiben.

Beim Speichern über die WebSocket-Action `hofkarte/management/save`
(verwendet von der grafischen Verwaltungsoberfläche sowie der PWA)
gilt:

- Wird ein **neuer** Hofladen angelegt, erhält er `version: 1`.
- Wird ein **bestehender** Hofladen aktualisiert und der übergebene
  Datensatz enthält eine `version`, die nicht mehr mit der aktuell
  gespeicherten übereinstimmt, wird die Änderung **abgelehnt** – die
  Antwort enthält `"konflikt": true` sowie den aktuellen,
  serverseitigen Stand unter `"aktueller_hofladen"`, damit die
  aufrufende Oberfläche eine Konflikt-Ansicht (z. B. „Meine Version
  übernehmen“ / „Server-Version übernehmen“) anzeigen kann, statt
  Daten unbemerkt zu verlieren.
- Stimmt die mitgeschickte `version` überein (oder fehlt sie ganz –
  z. B. bei älteren Aufrufern oder beim Import, siehe
  „Bewusst nicht Teil“ unten), wird gespeichert und die Version um 1
  erhöht; die Antwort enthält dann `"konflikt": false`.
- Die mitgelieferte Verwaltungsoberfläche (`hofkarte-panel.js`) nimmt
  daran automatisch teil, ohne eigene Codeänderung: Sie schickt beim
  Speichern stets den zuletzt geladenen vollständigen Hofladen-
  Datensatz zurück, inklusive `version`.

**Bewusst nicht Teil dieser Prüfung:** der Import (`ws_import_commit`)
und jeder andere Aufrufer, der keine `version` mitschickt – dort wird
wie vor Einführung der Versionierung ohne Konfliktprüfung
geschrieben (volle Abwärtskompatibilität). Für Bild-Operationen genügt
weiterhin einfaches Last-Write-Wins (Bilder werden selten zeitgleich
auf zwei Geräten verändert) – keine Versionierung dafür nötig.

### Data Provider und Architekturentscheid zur Datenquelle

**Architekturentscheid:** Die vom Benutzer gepflegten Hofläden werden in
einem integrationsinternen, persistenten Store gehalten – keine externe
Datenbank, kein externer Dienst. Der `HofladenDataProvider` kapselt
diesen Store vollständig; Coordinator und Entities greifen
ausschliesslich über diese Abstraktion darauf zu.

- **`StorageHofladenDataProvider`** (produktiv): kapselt Home
  Assistants `helpers.storage.Store` (JSON-Datei unter `.storage/` im
  Konfigurationsverzeichnis). Startet leer; Hofläden werden vollständig
  über die Verwaltungsoberfläche gepflegt. Daten überstehen Neustarts
  und Reloads.
- **`StaticTestDataProvider`**: reiner In-Memory-Provider ausschliesslich
  für die Testsuite (keine Persistenz).

Für programmatischen Zugriff (z. B. eigene Skripte) stehen
`HofKarteUpdateCoordinator.async_add_hofladen`,
`async_update_hofladen_sortiment`, `async_save_hofladen` und
`async_delete_hofladen` zur Verfügung; alle validieren Fail-Fast und
lösen danach einen Refresh aus. `custom_components/hofkarte/sortiment_katalog.py`
bietet ausserdem vorgefertigte, gültige Rohdaten für gängige
Zahlungsarten (Bargeld/Debitkarte/Kreditkarte/TWINT) – ein
Vorschlagskatalog, keine Einschränkung. Für „Angebote“ gibt es bewusst
keinen Vorschlagskatalog, da es sich um frei formulierte Produktnamen
ohne sinnvolle Standardwerte handelt.

## Diagnostics, Fehlerbehandlung und Qualität

### Diagnostics

Über **Einstellungen → Geräte & Dienste → HofKarte → Diagnose
herunterladen** steht eine technische Übersicht zur Fehlersuche zur
Verfügung (`custom_components/hofkarte/diagnostics.py`): Status des
letzten Datenabrufs, Zeitpunkt der letzten erfolgreichen
Aktualisierung, Update-Intervall (seit `2026.10.0-dev.7` leer, da kein periodischer
Abruf), Typ des Data Providers
und dessen Schreibfähigkeit sowie die Anzahl verwalteter Hofläden.

**Bewusst nicht enthalten:** Hofladen-Inhalte (Namen, Adressen,
Koordinaten, Bild-URLs) sowie die Home-Assistant-Standortdaten. Auch
wenn diese Daten fachlich nicht „geheim“ sind, handelt es sich um
nutzerspezifische Daten, die in einer zur Fehlersuche geteilten und
damit potenziell öffentlich einsehbaren Diagnosedatei nichts verloren
haben.

### Fehlerbehandlung

- **Netzwerk-/Datenquellenfehler und Timeouts:** werden im Coordinator
  sauber abgefangen; Home Assistant zeigt betroffene Entities als
  „unavailable“ an; der Coordinator liest nur noch beim Start (und nach
  Start einmalig neu) – er pollt nicht.
- **Ungültige/fehlende Pflichtfelder:** einzelne ungültige
  Hofladen-Datensätze werden übersprungen und geloggt, statt den
  gesamten Abruf abzubrechen.
- **Config-Entry-Fehler:** Schlägt der initiale Datenabruf beim
  Einrichten fehl, löst Home Assistant automatisch eine
  Wiederholung aus.
- **Reload/Unload:** mehrfache Reloads erzeugen keine doppelten Devices
  oder Entities; das Sidebar-Panel wird beim Entladen korrekt entfernt.
- **Verwaltungsoberfläche:** unterscheidet Fehler klar (nicht
  eingerichtet, ungültige Daten, nicht unterstützt, unbekannte ID).

### Performance

- Ein gemeinsamer Coordinator verhindert Mehrfachabfragen einzelner
  Entities.
- Kein periodischer Abruf: Schreibzugriffe aktualisieren die Daten
  inkrementell (ein Import von 500 Hofläden = ein Schreibvorgang und ein
  Update), der Öffnungsstatus wird zeitgenau zum nächsten Statuswechsel
  neu berechnet (`async_track_point_in_time`) statt im 15-Minuten-Raster.
- Statische Dateien des Panels werden mit langem Browser-Cache
  ausgeliefert; die URLs tragen die Version (`?v=`), sodass Updates
  zuverlässig ankommen.
- „Angaben automatisch ermitteln“ (OpenStreetMap): Gesamtzeitbudget 40 s,
  identische Anfragen werden 10 Minuten zwischengespeichert; der Suchradius
  ist auf 2 000 m begrenzt (Fair Use der öffentlichen Overpass-Dienste).
- Keine blockierenden Aufrufe (auch die Bild-URL-Sicherheitsprüfung ist
  bewusst rein syntaktisch, siehe oben).

## Fehlerbehebung

**Die Integration erscheint nicht in „Integration hinzufügen“:**
Home Assistant neu starten; bei manueller Installation den Pfad
`custom_components/hofkarte/` prüfen.

**„HofKarte ist bereits eingerichtet“ beim erneuten Hinzufügen:**
Erwartetes Verhalten – HofKarte ist eine Single-Instance-Integration
(siehe „Einrichtung“). Die bestehende Instanz unter **Einstellungen →
Geräte & Dienste** verwenden.

**Das Verwaltungs-Panel erscheint nicht im Seitenmenü:** Nur
Administratoren sehen das Panel. Home Assistant neu laden.

**Nach einem Update von HofKarte zeigt das Panel weiterhin den alten
Stand (z. B. fehlende Kacheln-/Listen-/Kartenansicht):** Behobener Bug
(siehe CHANGELOG, `2026.9.1-dev.3`) – `js_url` des Panels enthält seit
dieser Version einen sich pro Integrationsversion ändernden
Query-Parameter (`?v=<version>`), der den Browser zwingt, nach einem
Update eine neue, ihm bisher unbekannte URL zu laden, statt eine
bereits zwischengespeicherte ältere Fassung von `hofkarte-panel.js`
unbegrenzt weiterzuverwenden. Ab dieser Version behebt sich das Problem
bei jedem künftigen Update automatisch. Beim **einmaligen** Wechsel auf
diese oder eine neuere Version kann – je nachdem, wie hartnäckig der
Browser die alte, unversionierte URL zwischengespeichert hat –
zusätzlich ein einmaliger harter Neuladen der Seite
(<kbd>Strg</kbd>/<kbd>Cmd</kbd>+<kbd>Shift</kbd>+<kbd>R</kbd>) nötig
sein.

**Entity „Geöffnet“ zeigt dauerhaft „unbekannt“:** Für den Hofladen sind
keine Öffnungszeiten hinterlegt. Über die Verwaltungsoberfläche
reguläre Öffnungszeiten ergänzen.

**Sensor „Entfernung“ zeigt „unbekannt“:** Entweder fehlen dem Hofladen
Koordinaten, oder die Home-Assistant-Position ist nicht sinnvoll
konfiguriert (**Einstellungen → System → Allgemein**).

**Hauptbild wird nicht angezeigt:** Bei hochgeladenen Bildern: prüfen,
ob die Datei erfolgreich hochgeladen wurde (Fehlermeldung im
Upload-Bereich der Verwaltungsoberfläche). Bei extern verlinkten
Bildern: Die hinterlegte Bild-Adresse ist entweder leer, kein
`http(s)`-Link, oder zeigt auf eine private/interne IP-Adresse (wird
bei manuell eingegebenen Adressen aus Sicherheitsgründen abgelehnt,
siehe Abschnitt „Bilder“) – Adresse in der Verwaltungsoberfläche
prüfen.

**Diagnose zur Fehlersuche:** Unter **Einstellungen → Geräte & Dienste →
HofKarte → Diagnose herunterladen** steht eine technische Übersicht zur
Verfügung (siehe oben). Für tiefergehende Logs das Logging für
`custom_components.hofkarte` in **Einstellungen → System → Logs** auf
„Debug“ stellen.

**Fehler melden:** über den Issue-Tracker des Repositories
(`manifest.json` → `issue_tracker`).

## Bekannte Einschränkungen

- Die Suche in der Nähe ist auf in OpenStreetMap erfasste Hofläden
  angewiesen (Kern-Tag `shop=farm`); nicht erfasste Läden finden sich nur
  über den Weg «Ich habe eine Webseite» oder von Hand. Die KI-Auswertung ist nur
  so gut wie das gewählte Modell (kleine lokale Modelle liefern oft wenig). Websites mit gesperrter
  `robots.txt`, reinem JavaScript-Aufbau oder Bildern statt Text liefern
  wenig. Die Standortübernahme benötigt HTTPS.
- Nur eine Instanz pro Home-Assistant-Installation möglich (Single
  Instance).
- Der Options Flow deckt die Übersicht-Sortiervorgabe, den
  Standard-Suchradius, die KI-Entität und die Zuordnung von Bereich und Label ab; der Timeout des Coordinators ist weiterhin nur
  auf Code-Ebene konfigurierbar.
- Bei Uhrzeiten in einer Sommerzeit-Umstellungslücke bzw. im doppelt
  vorkommenden Bereich beim Zurückstellen wird die von `zoneinfo`
  standardmässig gewählte Auflösung verwendet, ohne explizite
  Disambiguierung.
- Verschwindet ein Hofladen dauerhaft aus den Daten, wird sein Device
  entfernt, seine Entities bleiben jedoch als „unavailable“ in der
  Entity Registry bestehen, statt automatisch entfernt zu werden.
- Der Entfernungs-Sensor behandelt das Standardpaar `0.0/0.0` einer
  frischen, noch nicht sinnvoll konfigurierten Installation als
  unbekannte Position; einzelne Koordinaten `0.0` bleiben gültig.
- Die Action `hofkarte.hoflaeden_suchen` filtert case-insensitiv aber
  exakt (kein Fuzzy-Matching, keine Tippfehler-Toleranz) – ausser beim
  Freitext-`suchbegriff`, der Teilstrings erlaubt.
- Die Bild-URL-Sicherheitsprüfung ist rein syntaktisch (keine
  DNS-Auflösung); ein Domainname, der erst später auf eine private
  Adresse auflöst, wird nicht erkannt.
- Keine eigene SQL-Datenbank – Persistenz erfolgt über Home Assistants
  `helpers.storage.Store` (JSON-Datei unter `.storage/`).

## Datenschutz- und Standort-Hinweise

- **Keine Cloud, kein externer Dienst:** HofKarte kommuniziert nicht mit
  externen Servern – mit sieben Ausnahmen (die drei neuen betreffen das Erfassen und Ergänzen, siehe unten): dem Laden von Hofladen-Bildern
  über die vom Benutzer hinterlegten Bild-URLs (siehe „Bilder“), dem
  Laden der Kartenkacheln von OpenStreetMap (die Kartenbibliothek
  Leaflet selbst liegt lokal im Repository, kein CDN), sobald die Übersichtsansicht „🗺️ Karte“ tatsächlich
  geöffnet wird (siehe „Eingebettete Kartenansicht“ oben) – dabei werden
  nur Kachel-/Ausschnittkoordinaten übertragen, keine Hofladen- oder
  Standortdaten im Klartext – dem Abruf über die Funktion
  „🔍 Angaben automatisch ermitteln“ (Formular „Hofladen bearbeiten“,
  Abschnitt „Automatisch ausfüllen“). Diese eine Aktion fasst seit
  Issue #11 die beiden früheren, getrennten Funktionen „Infos
  ermitteln“ (Website) und „Ort in der Nähe suchen“ (OpenStreetMap)
  zusammen und fragt – je nachdem, was im Formular bereits eingetragen
  ist – wahlweise beide Quellen parallel ab:
  - Ist eine Website-Adresse eingetragen, ruft HofKarte auf
    ausdrücklichen Klick genau diese eine, vom Benutzer selbst
    eingegebene Adresse ab und wertet ausschliesslich strukturierte,
    von der Seite selbst veröffentlichte Daten (schema.org-JSON-LD)
    sowie Titel/Meta-Beschreibung aus. Die Adresse wird dabei
    serverseitig gegen private/interne Ziele geprüft (siehe
    [`SECURITY.md`](SECURITY.md)).
  - Sind gültige Koordinaten eingetragen, übermittelt HofKarte diese
    serverseitig an eine von mehreren bekannten, freien
    OpenStreetMap-Overpass-Instanzen (u. a. `overpass-api.de` und
    automatische Ausweichziele wie `overpass.osm.ch`, falls die
    Haupt-Instanz überlastet oder nicht erreichbar ist;
    ausschliesslich freie, kostenlose, kontofreie
    OpenStreetMap-Community-Dienste, kein kommerzieller Cloud-Dienst
    und kein LLM) und sucht dort im Formular einstellbar (20–2000 m,
    voreingestellt 200 m, dauerhaft über den Options Flow anpassbar –
    siehe „Konfiguration“) nach benannten Orten, die entweder direkt
    als Laden/Hof/Marktplatz getaggt sind (`shop`-, `craft=agricultural`-
    oder `amenity=marketplace`-Tag) oder – seit Issue #11 – anhand
    ihres Namens auf ein untertagt gebliebenes Hofgelände hindeuten
    (`landuse=farmyard`/`building=farm` mit einem Namen wie „Hof“,
    „Bauernhof“, „Hofladen“ oder „Laden“); solche namensbasierten
    Treffer werden in der Trefferauswahl ausdrücklich als „anhand des
    Namens gefunden, kein Hofladen-Tag auf OpenStreetMap“
    gekennzeichnet, statt mit tatsächlich getaggten Treffern
    gleichgesetzt zu werden. Anders als bei den rein clientseitig
    geladenen Kartenkacheln werden dabei tatsächlich
    hofladenspezifische Standortdaten (die konkreten Koordinaten) an
    den externen Dienst übertragen; siehe [`SECURITY.md`](SECURITY.md)
    für die ausführliche Einordnung dieser Ausnahme.

  In beiden Fällen werden die gefundenen Angaben (Name, Adresse,
  Beschreibung, Öffnungszeiten, Angebote, Zahlungsarten, Mobilnummer,
  E-Mail) zusammengeführt
  und ausschliesslich als **ein gemeinsamer Vorschlag zur Überprüfung**
  angezeigt, je Feld mit seiner Herkunft (Website und/oder
  OpenStreetMap) gekennzeichnet – es wird dabei nichts automatisch
  gespeichert und kein externer/Cloud-/KI-Dienst eingebunden
  (rein lokale, deterministische Auswertung bzw. freie
  OpenStreetMap-Community-Dienste). Liefert eine Quelle keine Angaben
  oder schlägt fehl, wird dies in der Statusmeldung offen ausgewiesen.
  Die Abläufe «Hofladen erfassen» und «Angaben ergänzen» (nur auf ausdrücklichen Klick, nur
  Administratoren) sendet die gewählten Suchkoordinaten an die freien
  OpenStreetMap-Overpass-Instanzen und liest – `robots.txt` beachtend,
  höchstens 4 Seiten desselben Hosts, 1 s Pause – die Website des
  gewählten Hofladens (Details: [`SECURITY.md`](SECURITY.md)). Dabei fragt
  der **Browser** nach Freigabe den Gerätestandort ab; er wird nicht
  gespeichert. Nur wenn du in den Einstellungen eine KI-Entität wählst
  und die Option im Dialog ankreuzt, wird zusätzlich der Website-Text an
  diese Entität gesendet (je nach Anbieter ausserhalb deines Netzwerks).
  Ausserhalb dieser sieben Fälle findet keine Telemetrie und keine
  Datenübertragung an Dritte statt.
- **Standort (Home-Assistant-Server):** Der Entfernungs-Sensor liest
  ausschliesslich die statische, in Home Assistant konfigurierte
  Position (`hass.config.latitude`/`longitude`) – kein `device_tracker`,
  keine Personen- oder Geräteverfolgung. Diese Position wird von
  HofKarte nicht gespeichert und nicht an externe Dienste übertragen;
  die Berechnung erfolgt vollständig lokal.
- **Routing-Auswahl (Google Maps/Apple Maps):** Die Buttons „🗺️“/„🧭“ in
  Kacheln-, Listen- und Detailansicht öffnen erst nach einem bewussten
  Klick einen neuen Browser-Tab bei Google bzw. Apple; dabei werden die
  Adresse oder Koordinaten des jeweiligen Hofladens als Link-Parameter
  an den externen Kartendienst übertragen (kein eigener Geocoding-/
  Geodienst-Aufruf durch HofKarte selbst, keine Übertragung im
  Hintergrund ohne Klick).
- **Persistenz:** Alle Hofladen-Daten liegen ausschliesslich lokal im
  Home-Assistant-Storage (`.storage/`-Verzeichnis der
  Konfiguration) – keine Cloud-Synchronisation.
- **Diagnostics:** Die herunterladbare Diagnose enthält bewusst keine
  Hofladen-Inhalte und keine Standortdaten (siehe oben).
- **Kontaktfelder (Mobilnummer, E-Mail):** liegen **unverschlüsselt** in
  `.storage/hofkarte_hoflaeden` und sind damit Teil von
  Home-Assistant-Backups. Entities und Diagnostics veröffentlichen sie
  nicht; wer Backups teilt, teilt auch diese Daten.
- **Obergrenzen und URL-Prüfung (Befunde F4/F11):** Längen- und
  Mengenlimits je Feld (siehe `const.py`), höchstens 500 Datensätze und
  2 MB je Import, ID-Regel `[A-Za-z0-9_-]{1,64}`. Abgerufene Webseiten
  werden nur über öffentliche Adressen geladen (DNS-Prüfung mit
  IP-Bindung); interne Ziele, `*.local`/`*.lan`, Einzel-Label-Hosts und
  unübliche IP-Schreibweisen werden abgelehnt (Details: `SECURITY.md`).
- **Bilder:** Extern eingegebene Bild-Adressen werden vor der Nutzung
  auf ein sicheres Format geprüft (siehe „Bilder“); dennoch lädt Home
  Assistant beim Anzeigen eines Hauptbilds das Bild von der
  hinterlegten externen Adresse – wer externe Bild-Adressen pflegt,
  sollte nur vertrauenswürdige Quellen verwenden. Hochgeladene Bilder
  werden lokal über Home Assistants eigene `image_upload`-Komponente
  gespeichert (keine externe Übertragung) und beim Entfernen wieder
  gelöscht.

## Entwicklung

### Tests ausführen

```bash
pip install -r requirements_test.txt   # Python 3.14, siehe requirements_test.txt
pytest custom_components/hofkarte/tests
```

### Release-Prozess und Versionierung

- **Versionierung folgt dem Schema von Home Assistant selbst:**
  `JAHR.MONAT.LAUFNUMMER` (z. B. `2026.9.0` = erste Veröffentlichung im
  September 2026, `2026.9.1` = zweite Veröffentlichung im selben Monat).
  Kein Semantic Versioning (`MAJOR.MINOR.PATCH`) – die drei Zahlen
  haben hier eine andere Bedeutung. Siehe `manifest.json` → `version`.
- Ein Release besteht aus: `manifest.json`-Version erhöhen,
  `CHANGELOG.md` mit den nutzerrelevanten Änderungen ergänzen, Commit,
  und ein GitHub Release mit **exakt demselben Versions-String** als
  Tag erstellen (z. B. `2026.9.0`). HACS erkennt neue Versionen über die
  GitHub-Releases-API.
- `hacs.json` deklariert die minimal unterstützte Home-Assistant-Version
  (`homeassistant`). Diese sollte bei Verwendung neuerer
  Home-Assistant-APIs entsprechend angehoben werden.

### Quality Scale

`custom_components/hofkarte/quality_scale.yaml` enthält eine ehrliche
Selbsteinschätzung gegen die Home-Assistant-Integration-Quality-Scale
(Bronze/Silber/Gold/Platin). Nicht erfüllte Kriterien sind mit
Begründung dokumentiert statt stillschweigend übersprungen oder
vorgetäuscht.

### Weiterführende Dokumentation

- [`docs/handbuch.md`](docs/handbuch.md) – vollständiges
  Anwendungshandbuch für Endanwender:innen.
- [`docs/architecture.md`](docs/architecture.md) – Architekturüberblick
  für Entwickler:innen und Beitragende.
- [`CONTRIBUTING.md`](CONTRIBUTING.md) – Entwicklungsumgebung, Tests,
  Pull-Request-Ablauf.
- [`SECURITY.md`](SECURITY.md) – Meldeweg für Sicherheitsprobleme.

## Lizenz

Dieses Projekt steht unter der [MIT-Lizenz](LICENSE).

## Support

Fragen und Fehlermeldungen bitte über den [Issue-Tracker des
Repositories](https://github.com/rest-be/HofKarte/issues) einreichen –
siehe [`docs/handbuch.md`, Kapitel 15](docs/handbuch.md#15-support) für
Details, welche Angaben dabei hilfreich sind. Sicherheitsrelevante
Probleme bitte **nicht** öffentlich melden, sondern über den in
[`SECURITY.md`](SECURITY.md) beschriebenen privaten Meldeweg.

Dies ist ein privates Freizeitprojekt ohne kommerzielle
Support-Garantie (siehe `SECURITY.md`).
