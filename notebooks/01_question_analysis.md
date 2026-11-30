# User-requirements analysis: the 20 most likely fleet questions

Written before the documents (Phase 2, step 2.2). Each question group shows what a
fleet user needs to know, and which document must answer it. Every document was then
checked against this list: could a new colleague act on the answer without asking anyone?

| # | Likely question | Topic | Document |
|---|---|---|---|
| 1 | Der Schlüsselkasten öffnet nicht, was tun? | Key box problem | FA-09 |
| 2 | Wen rufe ich abends an, wenn ich nicht an den Schlüssel komme? | Key box problem | FA-09 |
| 3 | Meine PIN wird nicht angenommen. | Key box problem | FA-09 |
| 4 | Wie buche ich ein Poolfahrzeug? | Booking | FA-03 |
| 5 | Bis wann kann ich kostenlos stornieren? | Booking | FA-03 |
| 6 | Was passiert, wenn ich das Auto nicht abhole? | Booking | FA-03 |
| 7 | Wie lange vorher kann ich buchen? | Booking | FA-03 |
| 8 | Wo hole ich den Schlüssel ab und was prüfe ich vor der Fahrt? | Handover | FA-04 |
| 9 | Wie gebe ich das Fahrzeug zurück? | Return | FA-04 |
| 10 | Was kostet eine verspätete Rückgabe? | Return / billing | FA-04, FA-07 |
| 11 | Wie oft muss ich meinen Führerschein zeigen? | Licence check | FA-01 |
| 12 | Warum bin ich in FleetBook gesperrt? | Licence check | FA-01 |
| 13 | Ich habe einen Kratzer entdeckt, muss ich das melden? | Condition check | FA-05 |
| 14 | Eine Warnleuchte ist an, darf ich weiterfahren? | Condition check | FA-05 |
| 15 | Ich hatte einen Unfall, was muss ich tun? | Damage | FA-06 |
| 16 | Muss ich bei einem Schaden selbst zahlen? | Damage | FA-06 |
| 17 | Was kostet ein Kilometer mit dem Kombi? | Billing | FA-07 |
| 18 | Wie bekomme ich Parkgebühren erstattet? | Billing | FA-07 |
| 19 | Wo finde ich den Wartungsnachweis eines Fahrzeugs? | Document storage | FA-08 |
| 20 | Kann ich ein Hochzeitsauto für meine Hochzeit leihen? | Wedding vehicles | FA-02 |

## What the list taught us

- Most questions are about doing something now (open the box, book, return). The
  "Ablauf" sections therefore use short numbered steps with the role and the system.
- Users ask about money and deadlines (cost per km, free cancellation, late fees),
  so every number lives in exactly one document and others refer to it.
- Users use their own words (Schlüsselschrank, Dienstwagen, key box). These went into
  `config/glossary.yaml`, and typical wordings went into the "Häufige Probleme" sections.
