---
doc_id: FA-09
title: "Störung: Schlüsselkasten lässt sich nicht öffnen"
owner_role: Fleet coordination
version: 1.1
last_reviewed: 2026-11-30
language: de
---

## Zweck
Dieses Dokument beschreibt, was Nutzerinnen und Nutzer tun, wenn sich der Schlüsselkasten (KeyBox-Terminal) bei der Fahrzeugabholung nicht öffnet. Ziel ist, dass das gebuchte Fahrzeug trotzdem pünktlich übergeben wird und die Störung dokumentiert ist. Flussdiagramm: data/diagrams/FA-09.png.

## Geltungsbereich
Gilt für alle Mitarbeitenden des fiktiven Werks Nordhafen, die ein Dienst- oder Poolfahrzeug über FleetBook gebucht haben und den Schlüssel am KeyBox-Terminal in Halle 3 (Terminal KB-01) oder am Haupttor (Terminal KB-02) abholen. Es gilt auch für die Rückgabe, wenn das Fach für die Schlüsselrückgabe nicht aufgeht.

## Rollen und Verantwortlichkeiten
- Nutzerin oder Nutzer: prüft Buchung und PIN, führt die Selbsthilfe-Schritte aus und meldet die Störung in FleetBook.
- Fleet coordination: prüft die Buchung im System, gibt das Fach aus der Ferne frei oder übergibt den Ersatzschlüssel.
- Werkschutz (Pforte): gibt außerhalb der Bürozeiten den Notfallschlüssel aus dem Tresor aus und trägt die Ausgabe im Pfortenbuch ein.
- IT-Service: behebt technische Fehler am KeyBox-Terminal (Strom, Netzwerk, Kartenleser).

## Ablauf
1. Buchung prüfen: In FleetBook unter "Meine Buchungen" kontrollieren, ob die Buchung den Status "Bestätigt" hat und die Abholzeit begonnen hat. Das Fach öffnet frühestens 15 Minuten vor Buchungsbeginn.
2. Anmeldung wiederholen: Mitarbeiterausweis erneut an den Kartenleser halten oder die 6-stellige Abhol-PIN aus der FleetBook-Bestätigung eingeben. Nach drei falschen PIN-Eingaben sperrt das Terminal für 5 Minuten.
3. Terminal neu starten lassen: Zeigt das Display "Offline" oder bleibt es schwarz, die Taste "Service" 5 Sekunden drücken. Das Terminal startet neu (etwa 2 Minuten), danach Schritt 2 wiederholen.
4. Fleet coordination anrufen: Öffnet das Fach weiterhin nicht, die Fleet coordination über die interne Durchwahl 4410 anrufen (Mo–Fr 6:00–18:00 Uhr). Sie gibt das Fach im KeyBox-Terminal aus der Ferne frei oder übergibt den Ersatzschlüssel im Büro Fuhrpark, Gebäude B, Raum 012.
5. Außerhalb der Bürozeiten: Zur Pforte am Haupttor gehen. Der Werkschutz gibt nach Prüfung von Ausweis und Buchung den Notfallschlüssel aus und trägt die Ausgabe ins Pfortenbuch ein.
6. Störung melden: In FleetBook unter "Störung melden" die Kategorie "KeyBox" wählen, Terminal-Nummer und Uhrzeit angeben. Die Fleet coordination leitet technische Fehler an den IT-Service weiter.

## Erforderliche Unterlagen
- Mitarbeiterausweis
- FleetBook-Buchungsbestätigung mit Buchungsnummer (Format FB-JJJJ-NNNNN) und Abhol-PIN
- Bei Notfallschlüssel: Eintrag im Pfortenbuch mit Unterschrift

## Schnittstellen und Systeme
- FleetBook: Buchung, Abhol-PIN, Störungsmeldung
- KeyBox-Terminal (KB-01 Halle 3, KB-02 Haupttor): Schlüsselausgabe und -rückgabe
- IT-Service: technische Störungen am Terminal
- Werkschutz: Notfallschlüssel außerhalb der Bürozeiten

## Häufige Probleme und Lösungen
- Schlüsselkasten klemmt oder Fach geht nicht auf: Schritte 1 bis 4 der Reihe nach ausführen, nicht am Fach ziehen oder hebeln.
- PIN wird nicht angenommen: Prüfen, ob die PIN der aktuellen Buchung verwendet wird; jede Buchung hat eine eigene PIN.
- Ausweis wird nicht erkannt: Ausweis flach und ruhig an den Leser halten; ist der Ausweis defekt, die PIN verwenden.
- Display zeigt "Kein Fahrzeug zugeordnet": Die Buchung wurde geändert oder storniert; Fleet coordination anrufen.
- Rückgabefach öffnet nicht: Schlüssel nicht im Fahrzeug lassen, sondern im Büro Fuhrpark oder an der Pforte abgeben und die Rückgabe in FleetBook vermerken.

## Eskalation
Wenn kein Schlüssel ausgegeben werden kann und die Fahrt dringend ist, entscheidet die Leitung Fleet coordination über ein Ersatzfahrzeug. Fällt ein Terminal länger als 4 Stunden aus, informiert die Fleet coordination alle Nutzer mit Buchungen an diesem Terminal per FleetBook-Nachricht.
