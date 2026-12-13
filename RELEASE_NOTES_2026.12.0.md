# HofKarte 2026.12.0

Sicherheits- und Wartungs-Update nach dem Home-Assistant-Sicherheitsupdate
**2026.12.2**. Keine neuen Funktionen.

## Wichtig

- **Mindestversion Home Assistant 2026.12.2.** Home Assistant 2026.12.1 und
  älter enthalten kritisch bewertete Schwachstellen in der JSON-Bibliothek
  `orjson` (veröffentlicht am 10.12.2026 von Trail of Bits). HofKarte nutzt
  `orjson` nicht selbst, läuft aber im Home-Assistant-Prozess. Bitte zuerst
  Home Assistant auf 2026.12.2 oder neuer aktualisieren, dann HofKarte. Über
  HACS wird die Installation auf älteren Home-Assistant-Versionen nicht mehr
  angeboten.

## Geprüft

- Weitere Prüfung des Codes (Rechte der Verwaltungs-API, Abruf fremder Websites,
  Uploads, Importe, Panel-Ausgabe): keine neuen Schwachstellen gefunden.
- Alle Module laden unter Home Assistant 2026.12.2 ohne Fehler.

## Wartung

- Testumgebung auf aktuelles Home Assistant gebracht (71 Tests liefen mit
  Home Assistant 2026.x nicht); jetzt 1232 Tests, alle grün.
- Test-Abhängigkeiten festgelegt, Tests/Hassfest/HACS-Prüfung als GitHub-Aktion,
  Dependabot für Aktionen und pip.
- Aufgeräumt: eingecheckte `.DS_Store`-Dateien und eine unbenutzte SVG-Datei.

## Hinweise zum Update

- Home Assistant zuerst auf **2026.12.2 oder neuer** aktualisieren, danach
  HofKarte aktualisieren und Home Assistant neu starten.
- Nutzer der PWA: PWA `2.1.1` empfohlen; ältere PWA-Versionen bleiben nutzbar.

## Bekannte Einschränkungen

- Ein Test-Framework für Home Assistant 2026.12.x war beim Release noch nicht
  veröffentlicht. Die Tests laufen gegen Home Assistant 2026.10.4; gegen
  2026.12.2 wurde die Integration importiert, aber nicht per Test-Framework
  ausgeführt.
- Die neuen GitHub-Aktionen wurden hier nicht ausgeführt, sondern erst im
  Repository sichtbar.
