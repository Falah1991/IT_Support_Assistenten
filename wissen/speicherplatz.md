# Anleitung: Speicherplatz (Windows 11)

ENTWURF, vom Team gegen offizielle Quellen zu prüfen
Geprüft von:
Datum:
Quelle: Microsoft Support, Artikel "Speichereinstellungen in Windows" (sinngemäß überarbeitet)

## Typische Ursachen

- Viele temporäre Dateien, volle Downloads, ungeleerter Papierkorb.
- Große oder selten genutzte Apps und Dateien (Videos, Installationsdateien).
- Reservierter Systemspeicher von Windows (normal, siehe Hintergrundwissen).
- Kleine Systempartition (C:) bei großer Gesamtfestplatte.

## Wichtige Rückfragen (maximal 2 pro Antwort)

1. Welche Windows-Version nutzen Sie, und wie viel Speicher ist auf Laufwerk C: frei (in GB)?
2. Welche Meldung erscheint genau, und seit wann (z.B. seit einem Update)?
3. Handelt es sich um ein Firmengerät mit Einschränkungen?

## Lösungsschritte

1. Speicher prüfen: Öffnen Sie Einstellungen > System > Speicher. Mit "Weitere Kategorien anzeigen" sehen Sie, was den Platz belegt (Apps, temporäre Dateien, System und reserviert, Dokumente).
2. Temporäre Dateien entfernen: Wählen Sie "Temporäre Dateien", haken Sie nur Einträge an, die Sie kennen (z.B. Papierkorb, temporäre Dateien), und entfernen Sie diese. Den Eintrag "Downloads" nur auswählen, wenn dort nichts Wichtiges liegt.
3. Bereinigungsempfehlungen nutzen: Unter Einstellungen > System > Speicher > Bereinigungsempfehlungen zeigt Windows große oder unbenutzte Dateien und selten genutzte Apps. Entfernen Sie nur, was Sie eindeutig nicht mehr brauchen.
4. Speicheroptimierung einschalten: Unter Einstellungen > System > Speicher kann Windows temporäre Dateien und den Papierkorb automatisch aufräumen.
5. Selten genutzte Apps deinstallieren: Nur Apps, die Sie selbst installiert haben und nicht für die Arbeit brauchen. Bei Firmengeräten im Zweifel zuerst den Support fragen.

## Hintergrundwissen (nur erklären, nicht als Anleitung empfehlen)

- System und reserviert: Windows hält Platz für Updates, temporäre Dateien und Caches vor. Bei Platzmangel gibt Windows diesen Bereich selbst frei. Er soll nicht manuell gelöscht werden.
- Erweiterte Speichereinstellungen enthalten: Nutzung auf anderen Laufwerken, Speicherort für neue Inhalte (Standardlaufwerk für Apps, Dokumente, Bilder), Speicherplätze (mehrere Laufwerke zu einem Pool), Datenträger und Volumes, Sicherungsoptionen (Windows-Sicherung) und Laufwerksoptimierung (Defragmentierung bei HDD, TRIM bei SSD).
- Diese erweiterten Funktionen werden nicht im Rahmen der Erstdiagnose durchgeführt.

## Wann eskalieren (an die Supportperson verweisen)

- Nach den Schritten sind weniger als [5 GB, vom Team festzulegen] auf C: frei, oder ein Windows-Update scheitert wegen Platzmangels.
- Der Speicher füllt sich schnell und ohne erkennbaren Grund (Verdacht auf Schadsoftware, dann Sicherheitsvorfall).
- Fehlermeldungen zur Festplatte, ungewöhnliche Geräusche oder Datenverlust.
- Es wären Volumes, Partitionen oder Speicherplätze zu ändern, zu formatieren oder in der Größe anzupassen.
- Der Nutzer möchte Systemdateien oder Ordner löschen, deren Zweck unklar ist.
- Für eine Aktion sind Administratorrechte nötig (niemals nach dem Passwort fragen).
