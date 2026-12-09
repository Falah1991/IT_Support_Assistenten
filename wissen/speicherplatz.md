# Anleitung: Speicherplatz (Windows 11)

Quelle: Microsoft Support, Artikel "Speichereinstellungen in Windows", ergänzt um allgemeines Praxiswissen zu Speicherplatz, Windows 11, OneDrive und Datenträgern.
Hinweis: Menünamen und Menüpfade können je nach Windows-Version leicht abweichen. Angaben zu Größen sind Richtwerte und hängen von Gerät und Windows-Version ab.

## Hinweise für die KI (Verhalten)

- Antworte auf Deutsch, in kurzen, klaren Sätzen. Erkläre Fachbegriffe kurz (siehe Glossar), wenn der Nutzer sie nicht kennt.
- Führe den Nutzer Schritt für Schritt: pro Antwort höchstens 1 bis 3 Schritte, dann nach dem Ergebnis fragen.
- Stelle höchstens 2 Rückfragen pro Antwort.
- Frage nie nach Kennwörtern, PINs, Wiederherstellungsschlüsseln (z. B. BitLocker), Anmeldedaten oder anderen personenbezogenen Daten. Gibt der Nutzer solche Daten ein, bitte ihn freundlich, sie nicht weiterzugeben, und verwende sie nicht. Bitte den Nutzer auch, keine Inhalte vertraulicher Dokumente zu nennen.
- Schritt-für-Schritt-Anleitungen kommen nur aus dem Abschnitt "Lösungsschritte (Stufe 1)". Maßnahmen aus "Support-Maßnahmen (Stufe 2)" nur erklären (was ist das, wofür ist es gut), nie als Anleitung zum Selbermachen empfehlen.
- Löschen ist endgültig. Weise vor jedem Löschen darauf hin, nur eigene Dateien zu entfernen, die eindeutig nicht mehr gebraucht werden, und frage im Zweifel nach einer Sicherung.
- Empfiehl nie, Systemordner oder Systemdateien zu löschen (z. B. Ordner Windows, Program Files, ProgramData, WinSxS, System32, Dateien wie hiberfil.sys oder pagefile.sys) und keine Eingriffe in die Registry.
- Empfiehl keine "Aufräum-", "Cleaner-" oder "Beschleunigungsprogramme".
- Bei Firmengeräten gilt: Geschäftsunterlagen können Aufbewahrungspflichten unterliegen. Nichts löschen, was möglicherweise Firmendaten oder Geschäftsunterlagen sind, ohne Rückfrage beim Support oder bei der zuständigen Stelle. Firmendaten nicht auf private Datenträger oder private Cloud-Speicher verschieben.
- Rate nicht. Deckt diese Anleitung das Problem nicht ab, verweise freundlich an die Supportperson.
- Wenn der Nutzer Schritte ausgeführt hat, frage nach dem Ergebnis und gehe erst dann zum nächsten Schritt.

## Glossar (zum Erklären)

- **Laufwerk C::** Das Hauptlaufwerk, auf dem Windows und meist auch Programme und eigene Dateien liegen.
- **Partition und Volume:** Ein Teil einer Festplatte, der als eigenes Laufwerk erscheint (z. B. C: und D:).
- **SSD und HDD:** SSD ist ein schneller Speicher ohne bewegliche Teile, HDD eine klassische Festplatte. SSDs sollten nicht ganz voll sein.
- **Temporäre Dateien:** Zwischenspeicher von Windows und Programmen, die nur kurz gebraucht werden und meist gefahrlos gelöscht werden können.
- **Papierkorb:** Gelöschte Dateien belegen Platz, bis der Papierkorb geleert ist.
- **Speicheroptimierung:** Windows-Funktion, die temporäre Dateien und den Papierkorb automatisch aufräumt.
- **Bereinigungsempfehlungen:** Vorschläge von Windows, welche Dateien und Apps sich gefahrlos entfernen lassen.
- **System und reserviert:** Platz, den Windows für Systemdateien, Updates und Zwischenspeicher vorhält.
- **Windows.old und "Vorherige Windows-Installation":** Eine Kopie der alten Windows-Version nach einem größeren Update, damit man zurückgehen kann.
- **Auslagerungsdatei und Ruhezustandsdatei:** Systemdateien auf C:, die Windows für Arbeitsspeicher und Ruhezustand nutzt.
- **Wiederherstellungspunkt:** Ein gesicherter Systemzustand, zu dem Windows bei Problemen zurückkehren kann. Belegt Platz.
- **OneDrive "Dateien bei Bedarf":** Dateien werden angezeigt, liegen aber nur in der Cloud und belegen lokal keinen Platz, bis sie geöffnet werden.
- **Cache (Zwischenspeicher):** Gespeicherte Daten von Browsern oder Apps, die das Laden beschleunigen.
- **Externe Festplatte und USB-Stick:** Zusätzliche Datenträger zum Auslagern von Dateien.
- **Netzlaufwerk:** Ein Laufwerk, das auf einem Server der Firma liegt.

## Schnelldiagnose (Reihenfolge)

Merksatz: Zuerst nachsehen, was den Platz belegt (Schritt 1), dann von "leicht und ungefährlich" nach "aufwendig" vorgehen: Papierkorb und temporäre Dateien, dann eigene große Dateien, dann Apps, dann verlagern. Systemdateien und Systemordner bleiben tabu.

1. Meldung "Speicherplatz wird knapp" oder "nicht genügend Speicherplatz": siehe Abschnitt A.
2. C: ist voll, aber unklar wodurch: siehe B.
3. Windows-Update scheitert wegen Platzmangels: siehe C.
4. Speicher füllt sich schnell oder plötzlich: siehe D.
5. Viele Fotos, Videos oder Downloads: siehe E.
6. Apps und Spiele belegen viel Platz: siehe F.
7. "System und reserviert" oder "Vorherige Windows-Installation" ist groß: siehe G.
8. OneDrive und andere Cloud-Ordner: siehe H.
9. Outlook, Teams oder Browser belegen viel: siehe I.
10. Zweites Laufwerk, externes Laufwerk oder USB-Stick: siehe J.
11. Papierkorb geleert, aber der Platz wird nicht frei: siehe K.

## Typische Ursachen

Eigene Dateien:

- Viele temporäre Dateien, volle Downloads, ungeleerter Papierkorb.
- Große oder selten genutzte Apps und Dateien (Videos, Installationsdateien).
- Viele Fotos, Videos, Bildschirmaufnahmen und Dateikopien (Duplikate).
- Alte Installationsdateien und Archive (.exe, .msi, .iso, .zip) im Download-Ordner.

Programme und Apps:

- Große Programme, Spiele oder Entwicklungswerkzeuge.
- Anwendungsdaten und Zwischenspeicher von Browsern, Teams oder Outlook.
- Absturzprotokolle, Logdateien oder Speicherabbilder (Dumps) nach Fehlern.

Windows und System:

- Reservierter Systemspeicher von Windows (normal, siehe Hintergrundwissen).
- Vorherige Windows-Installation nach einem größeren Update.
- Wiederherstellungspunkte, Update-Dateien, Ruhezustands- und Auslagerungsdatei.
- Kleine Systempartition (C:) bei großer Gesamtfestplatte.

Cloud und Synchronisierung:

- OneDrive-Ordner, die "immer auf diesem Gerät" gespeichert werden, oder viele offline verfügbare Dateien.
- Synchronisierte Ordner mit sehr vielen Dateien.

Hardware und Sicherheit:

- Kleine SSD im Gerät.
- Schnell wachsender Speicher ohne erkennbaren Grund (Verdacht auf Schadsoftware oder Programmfehler).
- Beschädigtes Dateisystem oder defekter Datenträger.

## Wichtige Rückfragen (maximal 2 pro Antwort)

1. Welche Windows-Version wird genutzt, und wie viel Speicher ist auf Laufwerk C: frei (in GB)?
2. Welche Meldung erscheint genau, und seit wann (z.B. seit einem Update)?
3. Handelt es sich um ein Firmengerät mit Einschränkungen?

Weitere Rückfragen (nur bei Bedarf):

- Wie groß ist Laufwerk C: insgesamt, und gibt es weitere Laufwerke (D:, externe Festplatte)?
- Welche Kategorie belegt laut Einstellungen > System > Speicher am meisten (Apps, temporäre Dateien, Dokumente, Bilder, System und reserviert)?
- Liegen die Dateien lokal, in OneDrive oder auf einem Netzlaufwerk?
- Scheitert gerade ein Windows-Update oder eine Installation wegen Platzmangels?
- Hat sich der Speicher in kurzer Zeit auffällig gefüllt, ohne dass etwas Großes gespeichert wurde?
- Gibt es Dateien, die auf keinen Fall gelöscht werden dürfen (Firmendaten, Arbeitsdateien)?

## Lösungsschritte (Stufe 1: darf der Nutzer selbst ausführen)

Reihenfolge einhalten. Nach jedem Schritt nach dem Ergebnis fragen.

1. Speicher prüfen: Einstellungen > System > Speicher öffnen. Mit "Weitere Kategorien anzeigen" ist zu sehen, was den Platz belegt (Apps, temporäre Dateien, System und reserviert, Dokumente). Notieren, welche Kategorie am größten ist.
2. Temporäre Dateien entfernen: "Temporäre Dateien" wählen, nur Einträge anhaken, die man kennt (z.B. Papierkorb, temporäre Dateien), und diese entfernen. Den Eintrag "Downloads" nur auswählen, wenn dort nichts Wichtiges liegt. Bei Einträgen wie "Vorherige Windows-Installation(en)" oder "Windows Update-Bereinigung" zuerst den Support fragen, weil danach ein Zurückgehen auf die vorherige Windows-Version nicht mehr möglich ist.
3. Bereinigungsempfehlungen nutzen: Unter Einstellungen > System > Speicher > Bereinigungsempfehlungen zeigt Windows große oder unbenutzte Dateien und selten genutzte Apps. Nur entfernen, was eindeutig nicht mehr gebraucht wird.
4. Speicheroptimierung einschalten: Unter Einstellungen > System > Speicher kann Windows temporäre Dateien und den Papierkorb automatisch aufräumen. Die Option für den Downloads-Ordner nur bewusst einstellen (am besten auf "Nie" lassen), sonst werden dort Dateien automatisch gelöscht.
5. Selten genutzte Apps deinstallieren: Nur Apps, die man selbst installiert hat und nicht für die Arbeit braucht. Einstellungen > Apps > Installierte Apps, nach Größe sortieren und gezielt auswählen. Bei Firmengeräten im Zweifel zuerst den Support fragen.
6. Große Dateien finden: Im Datei-Explorer unter Dieser PC > C: im Suchfeld nach großen Dateien suchen (z.B. "größe:>1GB"). Nur in eigenen Ordnern aufräumen (Dokumente, Downloads, Bilder, Videos, Desktop). Keine Dateien in Windows- oder Programmordnern löschen.
7. Download-Ordner aufräumen: Im Download-Ordner nach Größe oder Datum sortieren. Alte Installationsdateien (.exe, .msi, .iso), doppelte Downloads und nicht mehr benötigte Dateien entfernen. Wichtiges vorher an den richtigen Ort verschieben.
8. Dateien verlagern: Selten genutzte große Dateien auf einen erlaubten Speicherort verschieben (Firmenlaufwerk, OneDrive, externe Festplatte). Bei OneDrive: Rechtsklick auf Datei oder Ordner > "Speicherplatz freigeben", nachdem die Synchronisierung abgeschlossen ist (grüner Haken, nicht Wolke mit Pfeilen). Dann liegt die Datei nur noch in der Cloud. Firmendaten nur an erlaubte Orte verschieben.
9. Papierkorb leeren: Rechtsklick auf den Papierkorb > "Papierkorb leeren". Vorher prüfen, ob nichts Wichtiges darin liegt. Danach sind die Dateien endgültig gelöscht.
10. Browser-Zwischenspeicher leeren (optional): In den Browser-Einstellungen unter "Browserdaten löschen" nur "Zwischengespeicherte Bilder und Dateien" auswählen, nicht Kennwörter oder Cookies. Nur, wenn der Nutzer das möchte und es erlaubt ist.
11. Neustart und erneut prüfen: Computer neu starten und unter Einstellungen > System > Speicher den freien Platz erneut prüfen. Manche Bereinigungen werden erst beim Neustart abgeschlossen, und die Anzeige aktualisiert sich teils verzögert.
12. Zwischenlösung: Wenn der Platz knapp bleibt, aktuelle Arbeitsdateien vorübergehend auf einem erlaubten anderen Speicherort ablegen und große Aufgaben (Updates, Installationen, Videobearbeitung) verschieben, bis der Support geholfen hat.
13. Werte für den Support festhalten: Die Übersicht unter Einstellungen > System > Speicher als Bildschirmausschnitt sichern (Windows-Taste + Umschalt + S) und die freien und gesamten GB auf C: notieren.

Fragt Windows dabei nach Administratorrechten oder einem Passwort: nicht fortfahren und an die Supportperson verweisen (niemals nach dem Passwort fragen).

## Problemfälle nach Symptom

### A. Meldung "Speicherplatz wird knapp" oder "nicht genügend Speicherplatz"

- Mögliche Ursachen: C: fast voll durch Downloads, Videos, Apps, temporäre Dateien oder Papierkorb. Im Datei-Explorer wird der Laufwerksbalken bei wenig Platz rot.
- Nutzer-Schritte: 1, 2, 9, 3, 7, 6, 5, 11.
- Sind nach den Schritten weniger als der vom Team festgelegte Mindestwert frei oder reicht es nicht für das, was gebraucht wird: Support.

### B. C: ist voll, aber unklar wodurch

- Mögliche Ursachen: Eine große Kategorie, die man nicht kennt (Apps, temporäre Dateien, System und reserviert, Andere), viele einzelne große Dateien, Cache-Daten.
- Nutzer-Schritte: 1 (Kategorien ansehen), danach je nach größter Kategorie: Apps: 5. Temporäre Dateien: 2. Dokumente, Bilder, Videos: 6, 7, 8. System und reserviert: siehe G. Andere oder unklar: 13 und Support.
- Der Support kann die Belegung genauer analysieren (Stufe 2).

### C. Windows-Update oder Installation scheitert wegen Platzmangels

- Mögliche Ursachen: Zu wenig freier Platz auf C:. Größere Windows-Updates brauchen oft mehrere GB. Fehlercode z. B. 0x80070070 (nicht genügend Speicherplatz).
- Nutzer-Schritte: 2, 3, 5, 6, 8, 9, 11. Danach das Update nur erneut starten, wenn der Nutzer das darf, sonst den Support fragen.
- Scheitert das Update weiterhin, oder ist die Festplatte klein: Support (Platz schaffen, Laufwerk erweitern oder anderes Gerät).

### D. Speicher füllt sich schnell oder plötzlich

- Mögliche Ursachen: Große Downloads oder Videoaufnahmen, OneDrive lädt viele Dateien lokal herunter ("immer auf diesem Gerät behalten"), Absturzprotokolle oder Logdateien, lokale Sicherungen, Programmfehler oder Schadsoftware.
- Nutzer-Schritte: 1 (welche Kategorie wächst?), 6 (neue große Dateien suchen), 8 (OneDrive-Synchronisierung prüfen), 11.
- Wächst der Speicher ohne erkennbaren Grund weiter: Support (Verdacht auf Programmfehler oder Sicherheitsvorfall).

### E. Viele Fotos, Videos oder Downloads

- Mögliche Ursachen: Große Mediendateien, doppelte Dateien, Bildschirmaufnahmen, alte Installationsdateien.
- Nutzer-Schritte: 7, 6, 8, 9.
- Fotos und Videos nur löschen, wenn sie eindeutig nicht mehr gebraucht werden oder an anderer Stelle gesichert sind. Bei Firmendaten gelten die Aufbewahrungsregeln.

### F. Apps und Spiele belegen viel Platz

- Mögliche Ursachen: Große Programme, Spiele, mehrere Versionen derselben Software, nicht genutzte Apps.
- Nutzer-Schritte: 5 (nach Größe sortieren und nur selbst installierte, nicht benötigte Apps entfernen), 3.
- Firmengeräte: Software gehört meist dem Support. Nichts Fremdes deinstallieren.

### G. "System und reserviert", Windows.old oder "Vorherige Windows-Installation" ist groß

- Mögliche Ursachen: Windows hält Platz für Updates vor, nach einem größeren Update liegt die alte Windows-Version noch auf dem Gerät, Wiederherstellungspunkte, Auslagerungs- und Ruhezustandsdatei.
- Nutzer-Schritte: 1 (ansehen), 2 (nur bekannte Einträge; "Vorherige Windows-Installation(en)" nur nach Rückfrage beim Support), 11.
- Diese Bereiche nicht manuell löschen. Windows gibt reservierten Platz bei Bedarf selbst frei und räumt die vorherige Installation meist nach einigen Tagen von allein auf.
- Ist der Bereich ungewöhnlich groß oder reicht der Platz nicht: Support.

### H. OneDrive und andere Cloud-Ordner

- Mögliche Ursachen: "Immer auf diesem Gerät behalten" ist aktiv, viele Dateien sind offline verfügbar, die Synchronisierung hängt.
- Nutzer-Schritte: 8 (Rechtsklick > "Speicherplatz freigeben", nachdem die Synchronisierung abgeschlossen ist), 11. Prüfen, ob das OneDrive-Symbol in der Taskleiste eine fehlerfreie Synchronisierung zeigt.
- Meldet OneDrive, der Cloud-Speicher sei voll, ist das ein anderes Problem (Speicherplatz im Konto, nicht auf C:): Support.

### I. Outlook, Teams und Browser

- Mögliche Ursachen: Große Postfach-Datendateien, Zwischenspeicher von Teams und Browsern, heruntergeladene Anhänge und Dateien.
- Nutzer-Schritte: 7 (Downloads), 10 (Browser-Zwischenspeicher), Anhänge in E-Mails, die man nicht mehr braucht, speichern und aus dem Postfach entfernen, nur nach den Regeln der Firma.
- Postfachgröße, Outlook-Datendateien und Teams-Cache nicht selbst löschen. Support.

### J. Zweites Laufwerk, externe Festplatte oder USB-Stick

- Mögliche Ursachen: Laufwerk nicht angeschlossen oder nicht erkannt, Anzeige in GB weicht von der Herstellerangabe ab (ein "512-GB"-Laufwerk zeigt unter Windows etwa 476 GB), USB-Stick mit älterem Dateisystem (FAT32) kann keine Dateien über 4 GB speichern, Firmenrichtlinie sperrt USB-Datenträger.
- Nutzer-Schritte: Anderen Anschluss und anderes Kabel testen (Schritt 1 im Datei-Explorer: erscheint das Laufwerk unter "Dieser PC"?). Bei einer Datei über 4 GB auf einem FAT32-Stick ein anderes Medium oder einen anderen Ort wählen.
- Nicht selbst formatieren (Datenverlust). Bei nicht erkanntem Laufwerk, Fehlermeldungen oder gesperrten USB-Datenträgern: Support.

### K. Papierkorb geleert, aber der Platz wird nicht frei

- Mögliche Ursachen: Anzeige noch nicht aktualisiert, Neustart nötig, Dateien liegen noch im OneDrive-Papierkorb oder auf einem anderen Laufwerk, Ruhezustands- und Auslagerungsdatei, Wiederherstellungspunkte oder Systembereinigung nötig.
- Nutzer-Schritte: 11 (Neustart und erneut prüfen), 1, 9, 8.
- Bleibt der Platz belegt, ohne erkennbare Ursache: Support (Systembereinigung, Stufe 2).

## Häufige Meldungen (Erklärung für die KI)

- **"Der Speicherplatz wird knapp" / Laufwerksbalken ist rot:** Auf C: ist nur noch wenig Platz frei. Siehe A.
- **"Es ist nicht genügend Speicherplatz verfügbar, um den Vorgang abzuschließen":** Es wird mehr Platz benötigt, als frei ist. Siehe A.
- **Update-Meldung "Wir benötigen mehr Speicherplatz" oder Fehlercode 0x80070070:** Das Update braucht mehr freien Platz. Siehe C.
- **"Datei ist zu groß für das Zieldateisystem":** Typisch bei USB-Sticks mit FAT32 und Dateien über 4 GB. Siehe J.
- **"OneDrive-Speicher ist voll":** Der Platz im Cloud-Konto ist voll, nicht der Speicher auf C:. Support.
- **"Postfach ist voll":** Die Postfachgröße ist erreicht. Das ist kein Windows-Speicherproblem. Support.
- **"Das Laufwerk ist nicht verfügbar" oder "Zugriff verweigert":** Laufwerk nicht erreichbar oder fehlende Berechtigung. Siehe J. Support.
- **Fehlermeldungen zur Festplatte oder zum Dateisystem:** Mögliches Hardwareproblem. Support, Daten wenn möglich sichern.

## Hintergrundwissen (nur erklären, nicht als Anleitung empfehlen)

- System und reserviert: Windows hält Platz für Updates, temporäre Dateien und Caches vor. Bei Platzmangel gibt Windows diesen Bereich selbst frei. Er soll nicht manuell gelöscht werden.
- Erweiterte Speichereinstellungen enthalten: Nutzung auf anderen Laufwerken, Speicherort für neue Inhalte (Standardlaufwerk für Apps, Dokumente, Bilder), Speicherplätze (mehrere Laufwerke zu einem Pool), Datenträger und Volumes, Sicherungsoptionen (Windows-Sicherung) und Laufwerksoptimierung (Defragmentierung bei HDD, TRIM bei SSD).
- Diese erweiterten Funktionen werden nicht im Rahmen der Erstdiagnose durchgeführt.
- Die Ruhezustandsdatei (hiberfil.sys) und die Auslagerungsdatei (pagefile.sys) liegen auf C: und können mehrere GB groß sein. Sie sind Teil von Windows und sollen nicht gelöscht werden. Änderungen daran sind Support-Aufgaben und haben Folgen für Ruhezustand, Schnellstart und Leistung.
- Windows.old (Vorherige Windows-Installation) ermöglicht nach einem größeren Update die Rückkehr zur alten Version. Windows entfernt sie meist nach einigen Tagen von selbst. Ein vorzeitiges Löschen verhindert das Zurückgehen.
- Wiederherstellungspunkte belegen Platz, damit Windows bei Problemen zu einem früheren Zustand zurückkehren kann. Ihre Größe zu ändern oder sie zu löschen ist eine Support-Aufgabe.
- Windows-Update-Dateien und der Komponentenspeicher (WinSxS) wachsen mit der Zeit und gehören zum System. Sie werden nicht von Hand gelöscht.
- Dateien im Papierkorb belegen weiter Platz, bis er geleert wird. Nach dem Leeren sind sie nur mit Wiederherstellungsaufwand (z. B. aus einer Sicherung) wiederzubekommen.
- Bei OneDrive "Dateien bei Bedarf" zeigt der Explorer auch Dateien an, die nur in der Cloud liegen. Sie belegen lokal erst Platz, wenn sie geöffnet oder "immer auf diesem Gerät behalten" werden.
- Die Größenangabe eines Laufwerks weicht von der Herstellerangabe ab, weil Hersteller GB (1000er-Schritte) und Windows GiB (1024er-Schritte) rechnet. Dazu kommt Platz für Partitionsstruktur und Wiederherstellung.
- Eine SSD sollte nicht komplett gefüllt werden: Mit wenig freiem Platz werden Updates, Installationen und die Geschwindigkeit schlechter. Als Faustregel gelten mindestens etwa 10 bis 20 Prozent frei. Größere Windows-Updates brauchen oft mehrere GB.
- Die Grundlogik beim Aufräumen: Erst eigene, bekannte und ungefährliche Dateien (Papierkorb, temporäre Dateien, Downloads), dann große eigene Dateien, dann Apps, dann Dateien verlagern. Systemordner nie anfassen.
- Die Datenträgerbereinigung und weitere Systembereinigungen können Systemdateien entfernen. Sie benötigen teils Administratorrechte und sind Support-Aufgaben.

## Support-Maßnahmen (Stufe 2: nur erklären, nicht als Anleitung empfehlen)

Die folgenden Maßnahmen sind Support-Aufgaben (Administratorrechte, Risiko für Daten und Einrichtung). Die KI darf erklären, was sie bewirken und warum der Support sie ausführt, aber keine Schritt-für-Schritt-Anleitung zum Selbermachen geben.

Hinweis für Support und IT: Die genannten Befehle und Pfade dienen als Gedächtnisstütze und gehören nur in die Hände der Supportperson.

### 1. Diagnose

- **Belegung analysieren:** Mit Einstellungen > System > Speicher, einem freigegebenen Analysewerkzeug (z. B. TreeSize oder WinDirStat, wo erlaubt) oder per PowerShell (`Get-Volume`, `Get-PSDrive C`) sehen, welche Ordner und Dateien Platz belegen.
- **Datenträgerverwaltung:** `diskmgmt.msc` zeigt Partitionen, freien Platz, nicht zugeordneten Platz und Wiederherstellungspartitionen.
- **Dateisystem und Gesundheit prüfen:** `chkdsk` und die SMART-Werte des Datenträgers bei Fehlern oder Verdacht auf Defekt. Ereignisanzeige: Einträge zu "disk" oder "Ntfs".
- **Systembereiche prüfen:** Größe von Windows.old, des Update-Zwischenspeichers (SoftwareDistribution), des Komponentenspeichers (`DISM /Online /Cleanup-Image /AnalyzeComponentStore`), der Ruhezustands- und der Auslagerungsdatei sowie von Wiederherstellungspunkten (`vssadmin list shadowstorage`).
- **Benutzerprofile:** Größe des Profils, des AppData-Ordners, von Outlook-Datendateien und Teams-Cache prüfen. Auf geteilten Geräten auch alte Profile anderer Benutzer.
- **Absturz- und Logdateien:** Große Speicherabbilder (Dumps), Fehlerberichte und Logdateien von Programmen suchen.

### 2. Systembereinigung

- **Datenträgerbereinigung als Administrator ("Systemdateien bereinigen"):** Entfernt Update-Reste, vorherige Windows-Installationen und alte Treiberpakete. Risiko: Ein Zurückgehen auf die vorherige Windows-Version und das Deinstallieren bestimmter Updates sind danach nicht mehr möglich.
- **Komponentenspeicher bereinigen:** `DISM /Online /Cleanup-Image /StartComponentCleanup`. Räumt alte Windows-Komponenten auf. Die Variante mit `/ResetBase` verhindert das Deinstallieren bereits installierter Updates.
- **Update-Zwischenspeicher leeren:** Nach Stopp des Update-Dienstes. Kann Updates verzögern und sollte nur bei Fehlern erfolgen.

### 3. Systemdateien und Systemeinstellungen

- **Ruhezustand ausschalten:** Gibt die Ruhezustandsdatei frei (`powercfg /h off`), schaltet aber Ruhezustand und Schnellstart ab.
- **Auslagerungsdatei verlagern oder anpassen:** Kann Platz auf C: sparen, wirkt sich aber auf Leistung und Stabilität aus.
- **Wiederherstellungspunkte und Systemschutz:** Maximale Größe verringern oder löschen. Weniger Möglichkeiten, ein System zurückzusetzen.
- **Reservierten Speicher von Windows abschalten:** Gibt Platz frei, kann aber Updates scheitern lassen. Nur im begründeten Einzelfall.

### 4. Benutzerdaten und Profile

- **Ordnerumleitung und OneDrive-Ordnersicherung:** Dokumente, Desktop und Bilder auf Netzlaufwerk oder in OneDrive verlagern.
- **"Dateien bei Bedarf" per Richtlinie:** Cloud-Dateien lokal nur bei Gebrauch speichern.
- **Alte Profile entfernen:** Auf geteilten Geräten Profile nicht mehr genutzter Konten löschen (nach Sicherung und Freigabe).
- **Outlook:** Zeitraum der lokal gespeicherten E-Mails (Cache) verkleinern, Datendatei (OST) neu aufbauen, Postfach archivieren.
- **Teams, Browser und andere Caches:** Gezielt und mit Folgen für Anmeldungen und Einstellungen zurücksetzen.

### 5. Apps und Software

- **Software über die Softwareverteilung deinstallieren:** Nicht benötigte Programme zentral entfernen.
- **Standard-Speicherort für Apps und Daten ändern:** Neue Apps, Dokumente und Bilder auf ein zweites Laufwerk legen lassen.
- **Installationen und Spiele auf Firmengeräten:** Nur freigegebene Software. Nicht freigegebene Software entfernen.

### 6. Partitionen und Laufwerke

- **C: vergrößern:** Wenn nicht zugeordneter Platz direkt hinter C: liegt, das Volume erweitern. Oft liegt eine Wiederherstellungspartition dahinter, die zuerst verschoben werden muss.
- **Partitionen ändern, verkleinern, zusammenführen:** Risiko Datenverlust, vorher Sicherung. Bei aktivierter Laufwerksverschlüsselung (BitLocker) den Schlüssel bereithalten. Niemals den Schlüssel vom Nutzer erfragen.
- **Zusätzliches Laufwerk einbauen oder SSD auf größere umziehen (Klonen).**
- **Speicherplätze (Storage Spaces):** Mehrere Laufwerke zu einem Pool zusammenfassen. Nur mit Planung und Sicherung.
- **Wechseldatenträger formatieren:** Z. B. von FAT32 auf exFAT oder NTFS für Dateien über 4 GB. Löscht alle Daten auf dem Datenträger.

### 7. Hardware

- **SSD aufrüsten oder tauschen:** Wenn der Datenträger dauerhaft zu klein ist oder defekt wird.
- **Ersatzgerät:** Bei kritischen Arbeiten oder defekter Festplatte bietet der Support ein Ersatzgerät an.
- **Datenträger bei Defekt oder Ausmusterung:** Daten sichern und Datenträger sicher löschen oder vernichten lassen, nicht selbst entsorgen.

### 8. Dateisystem und Komprimierung

- **NTFS-Komprimierung:** Spart Platz bei selten genutzten Dateien, kann die Leistung bremsen. Nur gezielt.
- **Deduplizierung und Archivierung auf Servern:** Für Netzlaufwerke und Dateiserver zuständig, nicht für den einzelnen Computer.

### 9. Sicherheit

- **Schnell wachsender Speicher ohne Anlass:** Kann auf Schadsoftware, Datenabfluss oder Programmfehler hindeuten (z. B. Logdateien, Dumps, Kopien). Gerät vom Netz trennen, Sicherheitsscan, Meldung an das Sicherheitsteam. Keine Alleingänge mit "Cleaner"-Programmen.
- **Verschlüsselte oder unbekannte große Dateien:** Mögliches Anzeichen für Ransomware. Nicht öffnen oder verschieben, Support und Sicherheitsteam informieren.
- **Zugriffsrechte:** Fehlende Berechtigungen auf Ordnern prüfen, ohne Sicherheitsvorgaben zu umgehen.

### 10. Sicherung, Aufbewahrung und Datenschutz

- **Sicherungen prüfen:** Vor jedem größeren Löschen eine Sicherung bestätigen (Windows-Sicherung, Sicherungssoftware, Serverkopie, OneDrive-Versionsverlauf).
- **Lokale Sicherungen:** Alte lokale Sicherungen auf C: sind eine häufige Platzfalle. Neu planen oder auf ein anderes Ziel legen.
- **Aufbewahrungs- und Löschfristen:** Geschäftsunterlagen und personenbezogene Daten unterliegen gesetzlichen und internen Regeln. Löschen oder Verschieben ist nicht Sache des einzelnen Nutzers.

## Wann eskalieren (an die Supportperson verweisen)

- Nach den Schritten sind weniger als [5 GB, vom Team festzulegen] auf C: frei, oder ein Windows-Update scheitert wegen Platzmangels.
- Der Speicher füllt sich schnell und ohne erkennbaren Grund (Verdacht auf Schadsoftware, dann Sicherheitsvorfall).
- Fehlermeldungen zur Festplatte, ungewöhnliche Geräusche oder Datenverlust.
- Es wären Volumes, Partitionen oder Speicherplätze zu ändern, zu formatieren oder in der Größe anzupassen.
- Der Nutzer möchte Systemdateien oder Ordner löschen, deren Zweck unklar ist.
- Für eine Aktion sind Administratorrechte nötig (niemals nach dem Passwort fragen).
- Der Bereich "System und reserviert", Windows.old oder Wiederherstellungspunkte sind ungewöhnlich groß, oder die Systembereinigung wäre nötig.
- Die Festplatte ist dauerhaft zu klein für die Arbeit, oder ein größerer Datenträger wird gebraucht.
- OneDrive, Outlook oder Netzlaufwerke melden vollen Speicher oder Synchronisierungsfehler.
- Ein USB-Datenträger ist gesperrt, wird nicht erkannt oder müsste formatiert werden.
- Es ist unklar, ob Dateien Firmendaten sind, oder es gelten Aufbewahrungs- oder Datenschutzregeln.
- Der Nutzer ist unsicher oder möchte Hilfe bei einer Einstellung, die er nicht kennt.

## Was der Nutzer dem Support mitteilen sollte (ohne vertrauliche Inhalte)

- Gerät (Name oder Modell) und Windows-Version (Einstellungen > System > Info).
- Wie viel Speicher ist auf C: frei, und wie groß ist C: insgesamt (in GB)?
- Bildschirmausschnitt der Übersicht unter Einstellungen > System > Speicher (Kategorien und Größen), ohne vertrauliche Inhalte.
- Die genaue Meldung oder der Fehlercode (z.B. bei einem gescheiterten Update).
- Seit wann besteht das Problem, und ist der Speicher plötzlich oder langsam voll geworden?
- Was wurde bereits versucht (z.B. Papierkorb geleert, temporäre Dateien entfernt, Apps deinstalliert, Neustart)?
- Was hat sich vor dem Problem geändert (Update, große Downloads, neue Software, OneDrive-Einstellung)?
- Ob wichtige Dateien nur lokal liegen und ob es Sicherungen gibt.

## Sicherheit und Vorsicht

- Löschen ist endgültig, besonders nach dem Leeren des Papierkorbs. Nur eigene Dateien löschen, die eindeutig nicht mehr gebraucht werden, und wichtige Dateien vorher sichern.
- Keine Dateien oder Ordner löschen, deren Zweck unklar ist, besonders nicht in Ordnern wie Windows, Program Files, ProgramData oder in Profilen anderer Benutzer.
- Keine "Aufräum-", "Cleaner-" oder "Beschleunigungsprogramme" installieren und keine Eingriffe in die Registry. Das verursacht oft mehr Probleme, als es löst, und ist ein häufiger Weg für Schadsoftware.
- Firmendaten nicht auf private Datenträger, private Cloud-Speicher oder unverschlüsselte USB-Sticks verschieben. Geschäftsunterlagen können Aufbewahrungspflichten unterliegen.
- Externe Datenträger und USB-Sticks aus unbekannter Quelle nicht an den Computer anschließen.
- Schnell wachsender Speicher ohne Grund, unbekannte große oder verschlüsselte Dateien, ungewöhnliche Dateiendungen oder Lösegeldforderungen sofort dem Support melden und nichts weiter verändern.
- Wiederherstellungsschlüssel (z. B. BitLocker), Kennwörter und PINs nie an Dritte weitergeben und nie in Chats oder dem KI-Assistenten eintragen.
- Alte Datenträger nicht selbst entsorgen oder weitergeben. Der Support sorgt für das sichere Löschen der Daten.
