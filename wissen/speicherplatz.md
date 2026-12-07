# Anleitung: Speicherplatz (Windows 11)

ENTWURF, vom Team gegen offizielle Quellen zu prüfen
Geprüft von:
Datum:
Quelle: Microsoft Support, „Speichereinstellungen in Windows“ (sinngemäß überarbeitet)

Pflegehinweis: Abschnitte „Lösungsschritte: <Situation>“ werden gezielt ausgewählt, wenn eines
ihrer Stichwörter in der Nachricht vorkommt. Ohne passendes Stichwort stellt der Assistent bei
der ersten Nachricht zuerst Rückfragen.

## Typische Ursachen
- Viele temporäre Dateien, volle Downloads, ungeleerter Papierkorb.
- Große oder selten genutzte Dateien und Apps.
- Windows reserviert Speicher (normal, nicht manuell löschen).
- Kleine Systempartition C: bei großer Gesamtfestplatte.

## Wichtige Rückfragen (maximal 2)
1. Wie viel Speicher ist auf **Laufwerk C:** noch frei (in GB)?
2. Welche Meldung erscheint, und seit wann tritt das Problem auf?

## Lösungsschritte: Herausfinden, was den Speicher belegt
Stichwörter: was belegt, belegt am meisten, am meisten platz, am meisten speicher, was frisst, speicherbelegung, wo ist mein speicher, was nimmt
1. **Speichereinstellungen öffnen:** Einstellungen > System > **Speicher**. Oben sehen Sie die Belegung von **Laufwerk C:** nach Kategorien.
2. **Alle Kategorien anzeigen:** Klicken Sie auf **Weitere Kategorien anzeigen**, um z. B. Apps, Temporäre Dateien und Dokumente zu sehen.
3. **Bereinigungsempfehlungen:** Unter Speicher > **Bereinigungsempfehlungen** zeigt Windows große oder ungenutzte Dateien, die Sie prüfen können.
4. **Nur Eindeutiges entfernen:** Löschen Sie nur eigene Dateien, die Sie sicher nicht mehr brauchen, und nie Systemdateien.

## Lösungsschritte: Temporäre Dateien löschen
Stichwörter: temporär, temp-dateien, temp-ordner, tmp, temporäre dateien
1. **Temporäre Dateien öffnen:** Einstellungen > System > Speicher > **Temporäre Dateien**.
2. **Auswahl prüfen:** Lassen Sie Einträge wie „Temporäre Dateien“, „Miniaturansichten“ und „Übermittlungsoptimierung“ angehakt. **Entfernen Sie den Haken bei „Downloads“**, falls dort noch etwas Wichtiges liegt.
3. **Dateien entfernen:** Klicken Sie auf **Dateien entfernen** und warten Sie, bis der Vorgang abgeschlossen ist.
4. **Neustart:** Starten Sie den PC neu und prüfen Sie den freien Speicher erneut.

## Lösungsschritte: Laufwerk C: fast voll – Platz freigeben
Stichwörter: voll, fast voll, kaum noch, kaum speicher, wenig speicher, wenig platz, freigeben, platz schaffen, was kann ich löschen, was darf ich löschen
1. **Zuerst die Belegung prüfen:** Einstellungen > System > **Speicher** zeigt, was auf **Laufwerk C:** am meisten Platz belegt.
2. **Temporäre Dateien entfernen:** Unter Speicher > **Temporäre Dateien** die vorgeschlagenen Einträge entfernen; den Haken bei „Downloads“ nur setzen, wenn dort nichts Wichtiges liegt.
3. **Papierkorb leeren:** Inhalt im **Papierkorb** prüfen und **Papierkorb leeren** wählen.
4. **Bereinigungsempfehlungen:** Unter Speicher > **Bereinigungsempfehlungen** nur eindeutig nicht mehr benötigte eigene Dateien entfernen. Keine Systemdateien oder Windows-Ordner löschen.

## Lösungsschritte: Große Ordner mit Arbeitsdokumenten
Stichwörter: arbeitsdokumente, arbeitsdateien, dienstlich, große ordner, großer ordner, projektordner, projektdaten, dokumente verschieben, ordner verschieben
1. **Nicht eigenmächtig löschen:** Arbeitsdokumente nur nach Rücksprache mit Ihrer Führungskraft oder dem Team löschen; es können Aufbewahrungsregeln gelten.
2. **Ablageort klären:** Fragen Sie, ob die Dateien auf ein freigegebenes Netzlaufwerk oder in den Firmen-Cloudspeicher gehören.
3. **Sicher Platz schaffen:** Entfernen Sie bis dahin nur Temporäre Dateien (Einstellungen > System > Speicher > Temporäre Dateien) und leeren Sie den Papierkorb.

## Lösungsschritte
1. **Speicher prüfen:** Einstellungen > System > Speicher; „Weitere Kategorien anzeigen“ zeigt die Belegung auf **Laufwerk C:**.
2. **Papierkorb leeren:** Öffnen Sie den **Papierkorb** auf dem Desktop, prüfen Sie den Inhalt und klicken Sie auf **Papierkorb leeren**.
3. **Datenträgerbereinigung:** Einstellungen > System > Speicher > Temporäre Dateien (oder **Datenträgerbereinigung**). Nur bekannte Einträge entfernen; **Downloads** nur prüfen, wenn dort nichts Wichtiges liegt.
4. **Bereinigungsempfehlungen:** Unter Speicher > Bereinigungsempfehlungen große oder unbenutzte Dateien prüfen und nur eindeutig nicht benötigte entfernen.
5. **Neustart:** Starten Sie den PC neu, damit temporäre Dateien freigegeben werden.

## Wann eskalieren
- Weniger als [5 GB, vom Team festzulegen] auf C: frei oder ein Windows-Update scheitert.
- Der Speicher füllt sich schnell und ohne erkennbaren Grund (Verdacht auf Schadsoftware).
- Fehlermeldungen zur Festplatte, ungewöhnliche Geräusche oder Datenverlust.
- Volumes, Partitionen oder Speicherplätze müssten geändert oder formatiert werden.
- Systemdateien oder Ordner mit unklarem Zweck (z. B. WinSxS) sollen gelöscht werden.
- Personal-, Gesundheits- oder andere vertrauliche Daten sollen gelöscht werden.
- Für eine Aktion sind Administratorrechte nötig.

## Sicherheitsgrenzen
Keine Systemdateien löschen, keine Apps deinstallieren, keine Partitionen formatieren oder ändern und keine Registry-/BIOS-Änderungen. Das ist Support-Aufgabe.
