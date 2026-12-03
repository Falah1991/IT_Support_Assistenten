# Anleitung: Drucker (Windows 11)

ENTWURF, vom Team gegen offizielle Quellen zu prüfen
Geprüft von:
Datum:
Quelle: Microsoft Support, Artikel zu Druckerverbindungs- und Druckproblemen, "Drucker nicht gefunden", hängenden Druckaufträgen und Offlinedruckern (sinngemäß zusammengefasst)

## Typische Ursachen

- Drucker aus, nicht verbunden (USB-Kabel, WLAN) oder in einem anderen Netzwerk als der PC.
- Druckauftrag hängt in der Warteschlange und blockiert alle weiteren Aufträge.
- Drucker ist offline gemeldet oder nicht als Standarddrucker gesetzt.
- Fehlerzustand am Drucker selbst: Papierstau, Papier oder Tinte leer, Abdeckung offen.
- Treiberproblem (siehe Eskalation).

## Wichtige Rückfragen (maximal 2 pro Antwort)

1. Welcher Drucker ist es, und wie ist er angeschlossen (USB, WLAN, Netzwerk)? Ist es ein persönlicher Drucker oder ein Firmen-/Netzwerkdrucker?
2. Was genau passiert (Drucker nicht gefunden, offline, Auftrag hängt, Fehlermeldung), und zeigt der Drucker selbst eine Meldung oder einen Fehlercode?

## Lösungsschritte

1. Drucker prüfen: Ist er eingeschaltet? Prüfen Sie Papier, Tinte/Toner, Abdeckung und Papierstau. Bei USB: Kabel an Drucker und PC fest einstecken, ggf. anderen USB-Anschluss testen. Bei WLAN: Drucker und PC müssen im selben Netzwerk sein. Drucker ausschalten, Netzstecker 30 Sekunden ziehen, wieder anschließen und einschalten.
2. Druckwarteschlange leeren: Einstellungen > Bluetooth & Geräte > Drucker & Scanner > Drucker auswählen > "Druckwarteschlange öffnen". Aufträge per Rechtsklick > "Abbrechen" entfernen (oder über "..." > "Alle abbrechen").
3. Standarddrucker prüfen: Am selben Ort den Drucker auswählen und "Als Standard festlegen". Fehlt diese Option, ist "Windows kann meinen Standarddrucker verwalten" aktiv und muss zuerst ausgeschaltet werden.
4. Windows-Druckerproblembehandlung ausführen: in der Hilfe-App (Windows 11) die automatische Druckerproblembehandlung starten.
5. Neustart: Drucker ausschalten, mindestens 60 Sekunden warten, wieder einschalten, dann den PC neu starten und erneut drucken.
6. Drucker entfernen und neu hinzufügen (nur bei persönlichen, selbst eingerichteten Druckern): Einstellungen > Bluetooth & Geräte > Drucker & Scanner > Drucker "Entfernen", danach "Gerät hinzufügen" und den Anweisungen folgen. Zum Test eine Testseite drucken. Bei Firmen- oder Netzwerkdruckern nicht entfernen, sondern den Support fragen.

## Hintergrundwissen (nur erklären, nicht als Anleitung empfehlen)

- Der Druckspooler ist der Windows-Dienst, der Druckaufträge verwaltet. Ihn neu zu starten, seinen Ordner zu leeren, Treiber zu aktualisieren oder manuell zu installieren (Geräte-Manager, Datenträger, Windows Update, Herstellerseite) gehört zu den Support-Aufgaben.
- "Drucker befindet sich im Fehlerzustand" deutet meist auf ein Problem am Drucker hin (Papier, Tinte, Abdeckung, Papierstau).

## Wann eskalieren (an die Supportperson verweisen)

- Nach den Schritten wird der Drucker weiterhin nicht gefunden, bleibt offline oder die Warteschlange hängt.
- Ein neuer Treiber, ein Neustart des Spoolerdienstes oder das Leeren des Spoolordners wäre nötig, oder Windows verlangt Administratorrechte oder ein Passwort (niemals nach dem Passwort fragen).
- Firmen- oder Netzwerkdrucker (Druckserver, Freigabe, Netzwerkadresse) oder mehrere Nutzer sind betroffen.
- Ein neuer Drucker soll eingerichtet werden.
- Papierstau lässt sich nicht lösen, es erscheint ein Fehlercode, oder der Drucker riecht verbrannt, raucht oder ist ungewöhnlich heiß (Drucker nicht weiter benutzen).
- Unbekannte oder unerwartete Druckaufträge erscheinen (Verdacht auf Sicherheitsvorfall).
