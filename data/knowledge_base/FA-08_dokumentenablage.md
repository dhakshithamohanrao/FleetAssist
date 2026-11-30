---
doc_id: FA-08
title: "Dokumentenablage: Fahrzeug- und Vorgangsdokumente"
owner_role: Fleet administration
version: 1.0
last_reviewed: 2026-11-30
language: de
---

## Zweck
Dieses Dokument beschreibt, wo und wie Fahrzeugdokumente und Vorgangsdokumente im System DocArchive abgelegt, benannt, aufbewahrt und gelöscht werden, damit jedes Dokument schnell auffindbar ist.

## Geltungsbereich
Gilt für alle Dokumente zu Fahrzeugen des fiktiven Werks Nordhafen: Zulassungsbescheinigungen, Leasingverträge, Wartungsnachweise, Zustandsprotokolle, Schadenakten, Kontrollprotokolle der Führerscheinkontrolle und Nutzungsvereinbarungen.

## Rollen und Verantwortlichkeiten
- Fleet administration: legt Dokumente ab, pflegt die Ordnerstruktur und löscht Dokumente nach Ablauf der Aufbewahrungsfrist.
- Fleet coordination: legt Zustandsprotokolle und Übergabeprotokolle ab.
- Fleet controlling: hat Lesezugriff auf Rechnungen und Schadenakten.

## Ordnerstruktur
- Fahrzeugakte: ein Ordner je Fahrzeug, benannt nach dem Fahrzeugcode (Format FZ-NNN), mit den Unterordnern Zulassung, Vertrag, Wartung und Zustand.
- Schadenakte: ein Ordner je Schaden, benannt nach der Schadennummer (Format SN-JJJJ-NNNN, siehe FA-06).
- Personenbezogene Nachweise: Kontrollprotokolle der Führerscheinkontrolle im geschützten Bereich "Fahrberechtigung", nur für die Fleet administration sichtbar.

## Ablauf
1. Dokument als PDF scannen oder aus dem Quellsystem exportieren.
2. Dateiname nach dem Schema JJJJ-MM-TT_Fahrzeugcode_Dokumentart vergeben, zum Beispiel 2026-11-30_FZ-014_Wartung.
3. In DocArchive den passenden Ordner öffnen und das Dokument hochladen.
4. Pflichtfelder ausfüllen: Dokumentart, Fahrzeugcode oder Schadennummer, Aufbewahrungsfrist.
5. Das Original in Papierform nur bei Zulassungsbescheinigung und Leasingvertrag im Tresor des Büros Fuhrpark aufbewahren; alle anderen Papierdokumente nach dem Scannen vernichten.

## Aufbewahrungsfristen
- Leasingverträge und Rechnungen: 10 Jahre nach Vertragsende
- Schadenakten: 6 Jahre nach Abschluss
- Zustandsprotokolle: 2 Jahre
- Kontrollprotokolle der Führerscheinkontrolle: bis 1 Jahr nach Austritt der Person

## Erforderliche Unterlagen
- Das abzulegende Dokument als PDF
- Fahrzeugcode oder Schadennummer

## Schnittstellen und Systeme
- DocArchive: Ablage, Suche, Fristenüberwachung
- FleetBook: Verweis aus dem Fahrzeugprofil auf die Fahrzeugakte
- CostTrack: Verweis auf Rechnungen in der Schadenakte

## Häufige Probleme und Lösungen
- Dokument nicht auffindbar: In DocArchive nach Fahrzeugcode oder Schadennummer suchen statt nach dem Dateinamen.
- Kein Zugriff auf einen Ordner: Zugriff bei der Fleet administration beantragen; personenbezogene Nachweise sind bewusst gesperrt.
- Falscher Ordner gewählt: Dokument in DocArchive verschieben, nicht neu hochladen, damit keine Dubletten entstehen.

## Eskalation
Bei technischen Problemen mit DocArchive den IT-Service informieren. Fragen zu Aufbewahrungsfristen klärt die Leitung Fleet administration mit dem Datenschutz.
