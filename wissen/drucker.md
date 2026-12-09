# Anleitung: Druckerprobleme (Windows 11)

ENTWURF, vom Team gegen offizielle Quellen zu prüfen
Geprüft von:
Datum:
Quelle: Microsoft Support, Artikel zu Druckerverbindungs- und Druckproblemen (sinngemäß zusammengefasst)

Pflegehinweis: Abschnitte „Lösungsschritte: <Situation>“ werden gezielt ausgewählt, wenn eines
ihrer Stichwörter in der Nachricht vorkommt. Ohne passendes Stichwort stellt der Assistent bei
der ersten Nachricht zuerst Rückfragen.

## Typische Ursachen

Am Drucker:

- Drucker aus, im Energiesparmodus oder hängt.
- Fehlerzustand: Papierstau, Papier oder Tinte/Toner leer, Abdeckung oder Fach nicht richtig geschlossen.
- Tinten- oder Tonerpatrone nicht erkannt oder falsch eingesetzt (z. B. Schutzfolie nicht entfernt).
- Düsen des Druckkopfs eingetrocknet, Trommel oder Fixiereinheit verschlissen.
- Falsches oder feuchtes Papier, Papierformat passt nicht zur Einstellung.
- Drucker hat keine Verbindung zum WLAN oder zum Netzwerk (z. B. nach Router-Wechsel oder Kennwortänderung).
- Fremdpatronen werden vom Drucker abgelehnt (manche Hersteller sperren sie per Firmware-Update).

Verbindung:

- USB-Kabel locker, defekt oder zu lang, Anschluss am USB-Hub oder an der Dockingstation unzuverlässig.
- WLAN-Drucker und PC in unterschiedlichen Netzwerken oder Gastnetz.
- Drucker hat eine neue IP-Adresse bekommen, der Computer sucht an der alten.
- Schwaches WLAN-Signal am Drucker.

Windows und Software:

- Druckauftrag hängt in der Warteschlange und blockiert alle weiteren.
- Drucker steht auf "Offline verwenden" oder ist nicht als Standarddrucker gesetzt.
- Druckspooler-Dienst gestört.
- Treiber fehlt, ist beschädigt oder passt nicht zum Drucker (siehe Eskalation).
- Falscher Drucker im Programm ausgewählt, z. B. ein virtueller Drucker oder ein anderer Standort.
- Problem eines einzelnen Programms oder Dokuments (große Datei, besondere Schriftart, beschädigtes PDF).
- Update hat Druckereinstellungen oder Berechtigungen verändert.
- Sicherheitssoftware oder Firewall blockiert die Verbindung zum Drucker.

Firmen- und Netzwerkdruck:

- Druckserver gestört oder Drucker nicht zugewiesen.
- Berechtigung fehlt oder Konto gesperrt.
- Drucker in einem anderen Netzbereich (VLAN) oder durch Firewall getrennt.

## Wichtige Rückfragen (maximal 2 pro Antwort)

1. Welcher Drucker ist es, und wie ist er angeschlossen (USB, WLAN, Netzwerk)? Ist es ein persönlicher Drucker oder ein Firmen-/Netzwerkdrucker?
2. Was genau passiert (Drucker nicht gefunden, offline, Auftrag hängt, Fehlermeldung), und zeigt der Drucker selbst eine Meldung oder einen Fehlercode?

Weitere Rückfragen (nur bei Bedarf):

- Wie lautet die Meldung genau, am Computer und am Drucker-Display? (Wortlaut abfragen, ohne vertrauliche Inhalte)
- Seit wann besteht das Problem, und was hat sich davor geändert (Update, neuer Router, Umzug, neue Patrone)?
- Druckt eine Testseite? Druckt der Drucker von einem anderen Computer oder Smartphone?
- Betrifft es alle Programme oder nur eines (z.B. Browser, Word, PDF)?
- Leuchten am Drucker Lampen oder blinken sie, oder steht eine Meldung im Display?
- Sind andere Kollegen betroffen?

## Lösungsschritte (Stufe 1: darf der Nutzer selbst ausführen)

Reihenfolge einhalten. Nach jedem Schritt nach dem Ergebnis fragen.

1. Drucker prüfen: Ist er eingeschaltet? Papier, Tinte/Toner, Abdeckung und Papierstau prüfen. Zeigt das Display eine Meldung, diese merken. Bei USB: Kabel an Drucker und PC fest einstecken, ggf. anderen USB-Anschluss testen. Bei WLAN: Drucker und PC müssen im selben Netzwerk sein. Drucker ausschalten, Netzstecker 30 Sekunden ziehen, wieder anschließen und einschalten.
2. Druckwarteschlange leeren: Einstellungen > Bluetooth & Geräte > Drucker & Scanner > Drucker auswählen > "Druckwarteschlange öffnen". Aufträge per Rechtsklick > "Abbrechen" entfernen (oder über "..." > "Alle abbrechen").
3. Standarddrucker prüfen: Einstellungen > Bluetooth & Geräte > Drucker & Scanner > Drucker auswählen > "Als Standard festlegen". Fehlt diese Option, ist "Standarddrucker von Windows verwalten lassen" (bzw. "Windows kann meinen Standarddrucker verwalten") aktiv und muss zuerst ausgeschaltet werden.
4. Windows-Druckerproblembehandlung ausführen: in der Hilfe-App (Windows 11) die automatische Druckerproblembehandlung starten. Alternativ: Einstellungen > System > Problembehandlung > Andere Problembehandlungen > Drucker.
5. Neustart: Drucker ausschalten, mindestens 60 Sekunden warten, wieder einschalten, dann den PC neu starten und erneut drucken.
6. Drucker entfernen und neu hinzufügen (nur bei persönlichen, selbst eingerichteten Druckern): Einstellungen > Bluetooth & Geräte > Drucker & Scanner > Drucker "Entfernen", danach "Gerät hinzufügen" und den Anweisungen folgen. Zum Test eine Testseite drucken. Bei Firmen- oder Netzwerkdruckern nicht entfernen, sondern den Support fragen.
7. Offline-Status prüfen: In der Druckwarteschlange im Menü "Drucker" prüfen, ob "Drucker offline verwenden" ausgewählt ist. Wenn ja, die Auswahl entfernen. Danach Drucker aus- und wieder einschalten und erneut versuchen.
8. Testseite drucken: Einstellungen > Bluetooth & Geräte > Drucker & Scanner > Drucker auswählen > "Druckereigenschaften" > "Testseite drucken". Druckt die Testseite, liegt das Problem beim Programm oder Dokument (siehe H). Druckt sie nicht, liegt es am Drucker, an der Verbindung oder am Treiber.
9. Als PDF testen: Das Dokument mit dem Drucker "Microsoft Print to PDF" drucken. Funktioniert das, ist das Dokument in Ordnung und das Problem liegt beim Drucker oder bei der Verbindung. Funktioniert es nicht, liegt es am Programm oder Dokument.
10. Papier und Einstellungen prüfen: Richtiges Papierformat im Fach und in den Druckeinstellungen? Papier trocken, glatt und nicht zusammenklebend? Fach richtig eingeschoben? Papierstau: Drucker ausschalten, den Netzstecker ziehen, Papier vorsichtig in Laufrichtung herausziehen, nichts abreißen, Reste entfernen.
11. Patronen und Toner prüfen: Sind Patrone oder Toner leer, richtig eingesetzt und von der Schutzfolie befreit? Herausnehmen und wieder einsetzen. Bei Firmen- und Mietgeräten das Verbrauchsmaterial nur nach interner Regel wechseln, sonst den Support oder die zuständige Stelle fragen.
12. Druckkopf reinigen und ausrichten (Tintenstrahldrucker, persönliche Geräte): Über das Menü am Drucker oder im Druckerprogramm die Düsenreinigung oder die Druckkopf-Ausrichtung starten. Nicht mehrfach hintereinander wiederholen, weil das Tinte verbraucht. Zeigt auch ein Düsentest-Muster Lücken, Support oder Hersteller fragen.
13. WLAN-Drucker prüfen: Zeigt das Display eine Netzwerkverbindung (WLAN-Symbol, Verbindungsstatus)? Drucker näher an den Router stellen oder den Computer näher heranbringen. Den Drucker aus- und wieder einschalten, damit er sich erneut verbindet. Prüfen, ob der Computer im selben WLAN ist (nicht im Gastnetz, nicht in einem anderen Funknetz).
14. USB-Verbindung prüfen: Anderes USB-Kabel und anderen Anschluss direkt am Computer testen (nicht über Hub oder Dockingstation). Kabel nicht zu lang wählen.
15. Anderen Computer testen: Druckt ein anderer Computer oder ein Smartphone auf diesem Drucker, liegt das Problem am ersten Computer. Druckt keiner, liegt es am Drucker oder Netzwerk.
16. Windows-Updates prüfen: Einstellungen > Windows Update > Nach Updates suchen. Nur installieren, wenn der Nutzer das darf, sonst den Support fragen. Ein Neustart gehört dazu.
17. Zwischenlösung: Auf einem anderen Drucker drucken, das Dokument als PDF speichern und von einem anderen Gerät drucken lassen, oder später erneut versuchen. Bei vertraulichen Dokumenten nur Geräte und Wege nutzen, die dafür erlaubt sind.

## Problemfälle nach Symptom

### A. Drucker wird nicht gefunden oder fehlt in der Liste

- Mögliche Ursachen: Drucker aus oder im Energiesparmodus, nicht verbunden (USB-Kabel, WLAN), anderes Netzwerk, Drucker hat neue IP-Adresse, Treiber fehlt, Firmen- oder Netzwerkdrucker nicht zugewiesen.
- Nutzer-Schritte: 1, 13 (WLAN) oder 14 (USB), 5, 6 (nur persönlicher Drucker), 4.
- Bei Firmen- oder Netzwerkdruckern: Support (Zuweisung, Freigabe, Netzwerkadresse).

### B. Drucker ist offline

- Bedeutung: Windows kann den Drucker im Moment nicht erreichen oder sieht ihn als nicht bereit. Der Drucker muss nicht wirklich aus sein.
- Mögliche Ursachen: "Drucker offline verwenden" aktiv, Drucker im Energiesparmodus, Verbindung weg (USB, WLAN), neue IP-Adresse, falscher Anschluss, Spooler gestört.
- Nutzer-Schritte: 1, 7, 13 oder 14, 5, 4.
- Bleibt "Offline": Support (Anschluss, IP-Adresse, Spooler, Treiber).

### C. Auftrag hängt oder es wird nichts gedruckt

- Mögliche Ursachen: Hängender Auftrag in der Warteschlange, Drucker im Fehlerzustand, falscher Drucker gewählt, Verbindungsproblem, Spooler gestört.
- Nutzer-Schritte: 2, 1, 8 (Testseite), 9 (Print to PDF), 5.
- Lässt sich der Auftrag nicht abbrechen oder kommt er immer wieder: Support (Spooler).

### D. Drucker zeigt Fehler (Papierstau, Papier leer, Abdeckung, Patrone)

- Mögliche Ursachen: Papierstau, Papier leer oder falsch eingelegt, Abdeckung oder Fach nicht ganz geschlossen, Patrone oder Toner leer oder nicht erkannt, Fehlercode des Geräts.
- Nutzer-Schritte: 10 (Papierstau und Papier), 11 (Patronen), 1 (Aus und Ein), danach Anzeige am Drucker lesen und die Meldung im Handbuch nachschlagen.
- Wichtig bei Papierstau: Drucker ausschalten und den Netzstecker ziehen. Nicht mit Gewalt ziehen, nichts abreißen, innen nichts Heißes berühren (Fixiereinheit bei Laserdruckern).
- Lässt sich ein Stau nicht lösen, erscheint ein Fehlercode, der sich nicht beheben lässt, oder riecht es verbrannt: Drucker nicht weiter benutzen, Support.

### E. Druckqualität schlecht (Streifen, blass, Flecken, verschmiert)

- Mögliche Ursachen: Tinte oder Toner fast leer, Düsen des Druckkopfs eingetrocknet (Tintenstrahl), Trommel oder Fixiereinheit verschlissen (Laser), falsche Papiersorte, Papier zu feucht, falsche Qualitätseinstellung, verschmutzte Walzen.
- Nutzer-Schritte: 11 (Patronen und Toner), 12 (Druckkopf reinigen und ausrichten, Tintenstrahl), 10 (Papier), Druckqualität in den Druckeinstellungen (z. B. "Normal" statt "Entwurf").
- Treten Streifen oder Flecken immer wieder an derselben Stelle auf: Wartung (Support oder Hersteller). Das deutet auf Trommel, Fixiereinheit oder Transferband hin.

### F. Falsche Ausgabe (leere Seiten, Zeichensalat, abgeschnitten, falsches Format, nur einseitig)

- Mögliche Ursachen: Falscher Treiber oder Treibereinstellung, falsches Papierformat oder Skalierung, beschädigtes Dokument, Patrone leer, beidseitiger Druck nicht aktiviert oder vom Gerät nicht unterstützt, Verbindungsproblem.
- Nutzer-Schritte: 8 (Testseite), 9 (Print to PDF), 10 (Papierformat und Druckeinstellungen prüfen: Papierformat, Ausrichtung, Skalierung, Duplex), 5.
- Kommt auch die Testseite falsch heraus (Zeichensalat, leere Seiten): Support (Treiber).

### G. Drucken dauert sehr lange

- Mögliche Ursachen: Große Datei oder viele Bilder, hohe Druckqualität, Verbindung schwach (WLAN), Drucker im Energiesparmodus oder startet kalt, Druckserver ausgelastet, viele Aufträge in der Warteschlange.
- Nutzer-Schritte: 2 (Warteschlange leeren), Druckqualität senken ("Entwurf" oder "Normal"), 13 (WLAN-Signal), 5.
- Bleibt es langsam: Support (Treiber, Anschluss, Netzwerk, Druckserver).

### H. Nur ein Programm oder ein Dokument lässt sich nicht drucken

- Mögliche Ursachen: Falscher Drucker im Programm ausgewählt, Problem des Dokuments oder der Datei, Programm-Fehler, zu große Datei.
- Nutzer-Schritte: 8 (Testseite aus Windows), 9 (Print to PDF), Drucker im Programm erneut auswählen, Programm schließen und neu starten, andere Datei oder anderes Programm testen (z.B. denselben Inhalt im Browser oder in einem PDF-Reader drucken), 5.
- Druckt es mit Windows-Testseite, aber nicht aus einem Programm: Das Programm oder Dokument ist die Ursache. Support, wenn es mehrere Dateien oder Programme betrifft.

### I. Firmen- oder Netzwerkdrucker, Druckserver

- Mögliche Ursachen: Druckserver gestört, Drucker nicht zugewiesen, fehlende Berechtigung, Drucker in anderem Netz, Netzwerkadresse geändert.
- Nutzer-Schritte: 1, 2, 4, 5, 15 (andere Kollegen testen). Nicht entfernen oder neu hinzufügen.
- Sind mehrere Nutzer betroffen oder ist der Drucker nur für ein Gerät nicht erreichbar: Support (Druckserver, Berechtigungen, Netzwerk).

### J. Problem begann nach Update oder Neustart

- Mögliche Ursachen: Update hat Treiber, Berechtigungen oder Druckereinstellungen geändert, Spooler startet nicht richtig, Drucker-Zuweisung verloren.
- Nutzer-Schritte: 5 (Neustart), 2, 4, 7.
- Hält das Problem an oder begann es direkt nach einem Update: Support (Treiber zurücksetzen oder aktualisieren, Update prüfen).

### K. Scannen, Kopieren und Faxen am Multifunktionsgerät

- Mögliche Ursachen: Scanner-Verbindung getrennt, Scan-Software oder Treiber fehlt, Scan-Ziel (E-Mail, Ordner) nicht eingerichtet, Papier im Einzug verklemmt, Glasplatte verschmutzt.
- Nutzer-Schritte: 1 (Aus und Ein), 13 oder 14 (Verbindung), 10 (Papier im Einzug und Papierstau), Glasplatte mit weichem, trockenem Tuch reinigen (Gerät aus).
- Funktioniert Drucken, aber Scannen nicht: Support (Scan-Treiber, Scan-Ziel, Berechtigungen). Bei Scans in vertrauliche Ziele nichts selbst einrichten.

## Häufige Fehlermeldungen (Erklärung für die KI)

- **"Drucker offline" / "Drucker nicht erreichbar":** Windows erreicht den Drucker nicht. Siehe B.
- **"Drucker nicht gefunden":** Siehe A.
- **"Drucker befindet sich im Fehlerzustand":** Meist ein Problem am Drucker (Papier, Tinte, Abdeckung, Papierstau). Siehe D.
- **"Druckauftrag wird gelöscht" oder Auftrag bleibt hängen:** Siehe C.
- **"Windows kann keine Verbindung zum Drucker herstellen" (z. B. mit Fehlercode 0x0000011b, 0x00000709 oder 0x00000bcb):** Typisch bei Netzwerk- und Freigabedruckern nach Updates oder bei fehlenden Berechtigungen. Das ist ein Fall für den Support, kein Nutzer-Schritt.
- **"Der Druckspooler-Dienst wird nicht ausgeführt":** Der Spooler ist gestört. Support.
- **"Patrone nicht erkannt" / "Toner nicht erkannt" / "Kein Zugriff auf die Patrone":** Patrone richtig einsetzen (Schutzfolie, Kontakte). Hilft das nicht: Fremd- oder Fehlerpatrone möglich. Support oder Hersteller.
- **"Papierstau" oder "Papier einlegen":** Siehe D.
- **Windows verlangt Administratorrechte oder ein Kennwort beim Installieren:** Normal bei Treiberinstallationen. Nicht umgehen, Support fragen. Niemals nach dem Kennwort fragen.

## Hintergrundwissen (nur erklären, nicht als Anleitung empfehlen)

- Der Druckspooler ist der Windows-Dienst, der Druckaufträge verwaltet. Ihn neu zu starten, seinen Ordner zu leeren, Treiber zu aktualisieren oder manuell zu installieren (Geräte-Manager, Datenträger, Windows Update, Herstellerseite) gehört zu den Support-Aufgaben.
- "Drucker befindet sich im Fehlerzustand" deutet meist auf ein Problem am Drucker hin (Papier, Tinte, Abdeckung, Papierstau).
- "Offline" heißt nicht immer, dass der Drucker aus ist. Oft hat sich nur die Verbindung geändert, etwa die IP-Adresse im WLAN, oder der Drucker ist im Energiesparmodus.
- Ein Drucker im WLAN bekommt seine Adresse vom Router. Ändert sich diese Adresse, kann der Computer den Drucker nicht mehr finden. In Firmennetzen vergibt der Support deshalb feste Adressen.
- Windows 11 nutzt für viele Netzwerkdrucker eingebaute Standardtreiber. Herstellertreiber bringen zusätzliche Funktionen wie Duplex, Papierfächer und Wartungsfunktionen, können aber Fehler verursachen.
- Windows schränkt die Treiberinstallation für normale Benutzer aus Sicherheitsgründen ein. Deshalb fragt Windows bei Druckertreibern oft nach Administratorrechten.
- Manche Hersteller blockieren nach Firmware-Updates Fremdpatronen. Der Drucker meldet dann "Patrone nicht erkannt", obwohl sie in Ordnung sein kann.
- Eine Testseite aus Windows und ein Druck als PDF helfen, das Problem einzugrenzen: Drucker, Verbindung, Treiber oder Programm.
- Die Grundlogik der Fehlersuche: Drucker (Papier, Anzeige), Verbindung (USB, WLAN), Windows (Warteschlange, Treiber), Programm. Immer vom Nahen zum Fernen prüfen.

## Support-Maßnahmen (Stufe 2: nur erklären, nicht als Anleitung empfehlen)

Die folgenden Maßnahmen sind Support-Aufgaben (Administratorrechte, Risiko für die Einrichtung). Die KI darf erklären, was sie bewirken und warum der Support sie ausführt, aber keine Schritt-für-Schritt-Anleitung zum Selbermachen geben.

Hinweis für Support und IT: Die genannten Befehle und Pfade dienen als Gedächtnisstütze und gehören nur in die Hände der Supportperson.

### 1. Diagnose

- **Dienst prüfen:** Der Dienst "Druckwarteschlange" (Print Spooler) muss laufen und auf "Automatisch" stehen.
- **Ereignisanzeige:** Anwendungs- und Dienstprotokolle > Microsoft > Windows > PrintService (Betriebsbereit und Admin) zeigt Fehler bei Druckaufträgen und Treibern.
- **Verbindung zum Drucker testen:** Ping auf die Drucker-IP, und per PowerShell `Test-NetConnection <IP> -Port 9100` (RAW), 631 (IPP) oder 515 (LPR). So sieht man, ob der Drucker erreichbar ist.
- **Webseite des Druckers (Embedded Web Server):** Über die IP-Adresse im Browser Status, Netzwerk, Fehlerprotokoll und Firmware prüfen.
- **PowerShell-Abfragen:** `Get-Printer`, `Get-PrinterPort`, `Get-PrintJob`, `Get-PrinterDriver` zeigen Drucker, Anschlüsse, Aufträge und Treiber.
- **Netzwerkbericht am Drucker:** Der Drucker kann einen Bericht mit IP-Adresse, WLAN-Status und Fehlern ausdrucken.
- **Test mit anderem Benutzerprofil oder Computer:** Zeigt, ob das Problem am Profil, am Gerät oder am Drucker liegt.

### 2. Druckspooler und Warteschlange

- **Spooler neu starten:** `net stop spooler` und `net start spooler` (als Administrator). Behebt hängende Dienste. Risiko: Laufende Druckaufträge gehen verloren.
- **Spoolordner leeren:** Dateien im Ordner `C:\Windows\System32\spool\PRINTERS` löschen, während der Dienst gestoppt ist. Löscht alle Aufträge aller Nutzer auf diesem Gerät.
- **Hängende Aufträge einzeln entfernen:** Mit PowerShell (`Remove-PrintJob`) oder nach Spooler-Stopp.

### 3. Treiber

- **Treiber aktualisieren:** Neuester Treiber von der Herstellerseite (passend zu Modell und 64-Bit-Windows). Behebt Fehler und Kompatibilitätsprobleme.
- **Universaltreiber verwenden:** Viele Hersteller bieten universelle Treiber (z. B. PCL oder PostScript). Vorteil: weniger Treiberprobleme bei vielen Modellen.
- **Treiber vollständig entfernen und neu installieren:** In den Druckservereigenschaften den Treiber samt Treiberpaket entfernen, dann neu installieren. Ein alter oder beschädigter Treiber bleibt sonst bestehen.
- **Treiber zurücksetzen:** Wenn ein Problem nach einem Treiber- oder Windows-Update begann.
- **Klassentreiber oder Herstellertreiber wechseln:** Mal läuft der eingebaute IPP-Klassentreiber besser, mal der Herstellertreiber.
- **Treiber-Installationsrechte (Point and Print):** Windows verlangt für Treiberinstallationen Administratorrechte. Per Richtlinie kann die IT Ausnahmen für vertrauenswürdige Druckserver festlegen.

### 4. Anschluss und Port

- **Anschlusstyp prüfen:** Standard-TCP/IP-Port, WSD-Port oder IPP. Ein WSD-Port verliert bei Adressänderungen leicht die Verbindung. Ein Standard-TCP/IP-Port mit fester IP ist meist stabiler.
- **Feste IP oder DHCP-Reservierung:** Verhindert, dass der Drucker nach einem Neustart eine neue Adresse bekommt.
- **Falsche "Offline"-Meldung (SNMP):** Wenn Windows den Drucker offline meldet, obwohl er erreichbar ist, kann die Option "SNMP-Status aktiviert" im Anschluss die Ursache sein. Abschalten ist ein Support-Eingriff.
- **Bidirektionale Unterstützung:** Kann zu falschen Statusmeldungen führen und wird manchmal testweise abgeschaltet.
- **Anschluss auf den richtigen Drucker prüfen:** Nach einem Drucker- oder Adresswechsel zeigt der Anschluss manchmal noch auf das alte Gerät.

### 5. Freigabe, Druckserver und Berechtigungen

- **Druckserver prüfen:** Dienst läuft, Speicherplatz frei, Drucker online, Treiber aktuell, Freigabe vorhanden.
- **Berechtigungen:** Benutzer oder Gruppe braucht Recht "Drucken". Für Verwaltung ist "Drucker verwalten" nötig.
- **Zuweisung per Richtlinie oder Verwaltungssoftware (z. B. Gruppenrichtlinie, Intune):** Drucker werden automatisch zugewiesen. Eine fehlende oder alte Zuweisung kann der Grund sein, dass ein Drucker nicht erscheint.
- **Fehlercodes nach Updates (z. B. 0x0000011b):** Entstehen, wenn Client und Druckserver unterschiedliche Sicherheitsvorgaben für die Druckverbindung nutzen. Die sichere Lösung ist, Server und Clients zu aktualisieren. Ein früherer Registry-Workaround schwächt die Sicherheit und gilt nur als Übergang.
- **Fehlercode 0x00000bcb:** Der Treiber ist beim Verbinden mit dem Freigabedrucker nicht verfügbar oder darf nicht installiert werden (Treiberrichtlinie). Treiber vom Server bereitstellen oder Richtlinie prüfen.
- **Fehlercode 0x00000709:** Tritt beim Setzen des Standarddruckers auf. Meist hilft das Prüfen von Druckername, Berechtigungen und Richtlinien.
- **Sicheres Drucken (PIN, Karte, "Follow-Me"):** Aufträge werden erst am Gerät freigegeben. Ist der Dienst gestört, bleiben Aufträge liegen.

### 6. Windows und Sicherheit

- **Windows-Update prüfen, installieren oder ein problematisches Update deinstallieren:** Hilft, wenn ein Update den Fehler ausgelöst hat.
- **Systemdateien reparieren:** `sfc /scannow` und `DISM /Online /Cleanup-Image /RestoreHealth` bei beschädigten Systemdateien.
- **Systemwiederherstellung:** Zurück zu einem Zeitpunkt, an dem der Drucker funktionierte.
- **Neues Benutzerprofil testen:** Funktioniert es dort, ist das Profil beschädigt.
- **Firewall und Sicherheitssoftware:** Können den Zugriff auf Ports und Netzwerkgeräte blockieren. Nur durch den Support testweise deaktivieren oder anpassen.
- **Netzwerkprofil und Netzwerkerkennung:** Im "öffentlichen" Profil sind Netzwerkgeräte oft nicht sichtbar.
- **Windows-Funktionen:** Druck- und Dokumentdienste sowie "Microsoft Print to PDF" lassen sich unter "Windows-Features" prüfen und neu aktivieren.

### 7. Netzwerk

- **WLAN des Druckers:** Drucker neu mit dem WLAN verbinden (Einrichtungsassistent am Gerät). Nach einer Änderung von WLAN-Name oder Kennwort nötig.
- **Frequenzband:** Manche Drucker unterstützen nur 2,4 GHz und finden ein reines 5-GHz-Netz nicht.
- **Netzbereiche (VLAN), Firewall und Gastnetz:** Computer und Drucker müssen sich erreichen können. Geräteisolation im WLAN (AP-Isolation) blockiert den Zugriff.
- **Namensauflösung und Auffindbarkeit:** DNS-Name oder Bonjour/mDNS-Erkennung funktioniert nur im selben Netzbereich.
- **Drucker mit LAN-Kabel verbinden:** Stabiler als WLAN, wenn der Drucker einen Netzwerkanschluss hat.

### 8. Drucker (Gerät) und Verbrauchsmaterial

- **Firmware aktualisieren:** Behebt Fehler und Sicherheitslücken. Kann Fremdpatronen sperren, daher vorher Hinweise des Herstellers lesen.
- **Netzwerkeinstellungen oder Werkseinstellungen am Drucker zurücksetzen:** Löscht Einstellungen. Danach alles neu einrichten. Nur als letzte Maßnahme.
- **Wartung und Verschleißteile:** Wartungskit, Einzugsrollen, Fixiereinheit, Transferband, Trommel, Resttonerbehälter, Wartungstank. Austausch nach Herstellervorgabe, bei Firmengeräten durch Service oder Support.
- **Druckkopf tauschen oder tief reinigen (Tintenstrahl):** Wenn Düsen dauerhaft verstopft sind.
- **Fehlercodes des Herstellers:** Bedeutung im Handbuch oder auf der Herstellerseite nachschlagen. Die Meldungen sind nicht herstellerübergreifend gleich.
- **Verbrauchsmaterial:** Originalpatronen und kompatible Patronen unterscheiden sich in der Verträglichkeit mit dem Drucker. Bei Fremdpatronen-Meldungen den Hersteller und die Beschaffungsregel prüfen.

### 9. Hardware

- **Mechanik:** Wiederholte Papierstaus deuten auf verschlissene Einzugsrollen, verschmutzte Sensoren oder verbogene Führungen hin.
- **Elektronik oder Netzteil:** Drucker startet nicht oder startet ständig neu. Service oder Austausch.
- **Geruch, Rauch, Hitze:** Sofort vom Strom trennen und nicht weiter benutzen.
- **Ersatzgerät:** Bei kritischen Arbeiten bietet der Support ein Ersatzgerät an.

## Wann eskalieren (an die Supportperson verweisen)

- Nach den Schritten wird der Drucker weiterhin nicht gefunden, bleibt offline oder die Warteschlange hängt.
- Ein neuer Treiber, ein Neustart des Spoolerdienstes oder das Leeren des Spoolordners wäre nötig, oder Windows verlangt Administratorrechte oder ein Passwort (niemals nach dem Passwort fragen).
- Firmen- oder Netzwerkdrucker (Druckserver, Freigabe, Netzwerkadresse) oder mehrere Nutzer sind betroffen.
- Ein neuer Drucker soll eingerichtet werden.
- Papierstau lässt sich nicht lösen, es erscheint ein Fehlercode, oder der Drucker riecht verbrannt, raucht oder ist ungewöhnlich heiß (Drucker nicht weiter benutzen).
- Unbekannte oder unerwartete Druckaufträge erscheinen (Verdacht auf Sicherheitsvorfall).
- Fehlercodes wie 0x0000011b, 0x00000709 oder 0x00000bcb erscheinen.
- Das Problem begann direkt nach einem Update oder tritt nach jedem Neustart wieder auf.
- Die Testseite druckt falsch (Zeichensalat, leere Seiten) oder gar nicht.
- Streifen, Flecken oder Fehler treten immer an derselben Stelle auf (Wartung nötig).
- Der Drucker erkennt Patrone oder Toner nicht (Fremdpatrone, Firmware-Sperre).
- Scannen oder Kopieren funktioniert nicht oder ein Scan-Ziel muss eingerichtet werden.
- Der Nutzer ist unsicher oder möchte Hilfe bei einer Einstellung, die er nicht kennt.

## Was der Nutzer dem Support mitteilen sollte (ohne vertrauliche Inhalte)

- Drucker (Name, Modell oder Standort) und Anschlussart (USB, WLAN, Netzwerk).
- Genaue Beschreibung: Was funktioniert nicht, seit wann, und wie oft?
- Wortlaut der Fehlermeldung am Computer und am Drucker (am besten als Bildschirmfoto oder Foto des Displays, ohne vertrauliche Dokumentinhalte).
- Betrifft es nur diesen Computer oder auch andere, und nur ein Programm oder alle?
- Druckt die Testseite aus Windows, und druckt "Microsoft Print to PDF"?
- Was wurde bereits versucht (z.B. Neustart, Warteschlange leeren, Kabel gewechselt)?
- Was hat sich vor dem Problem geändert (Update, neue Patrone, Umzug, Netzwerk)?

## Sicherheit und Vorsicht

- Bei Rauch, Brandgeruch, Funken oder ungewöhnlicher Hitze: Netzstecker ziehen, Drucker nicht weiter benutzen, Support informieren.
- Bei Papierstau den Drucker ausschalten und vom Strom trennen. Die Fixiereinheit bei Laserdruckern wird sehr heiß, daher nichts im Inneren berühren, bevor das Gerät abgekühlt ist.
- Tonerstaub nicht einatmen, nicht mit einem normalen Staubsauger aufsaugen und mit kaltem Wasser (nicht heiß) von der Haut oder Kleidung entfernen. Tinte aus Patronen von Haut und Kleidung zügig abwaschen.
- Ausgedruckte vertrauliche Dokumente nicht im Ausgabefach liegen lassen. Wenn möglich, die Funktion für sicheres Drucken (PIN oder Karte) nutzen.
- Dokumente, die bei einem Fehler im Drucker stecken geblieben sind, nicht liegen lassen oder wegwerfen. Vertrauliche Seiten gehören in die dafür vorgesehene Entsorgung.
- Unbekannte oder unerwartete Druckaufträge, fremde Drucker in der Liste, ungewöhnliche Scan-Ziele oder Meldungen am Drucker dem Support melden (Verdacht auf Sicherheitsvorfall).
- Kennwörter, PINs und Anmeldedaten für Drucker, Druckserver und Scan-Ziele nie an Dritte weitergeben und nie in Chats oder dem KI-Assistenten eintragen.
