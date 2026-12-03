# Anleitung: WLAN-Verbindungsprobleme (Windows 11)

ENTWURF, vom Team gegen offizielle Quellen zu prüfen
Geprüft von:
Datum:
Quelle: Microsoft Support, Artikel "Beheben von Problemen mit der WLAN-Verbindung in Windows" (sinngemäß überarbeitet)

## Typische Ursachen

- WLAN oder Flugzeugmodus ausgeschaltet, WLAN-Schalter am Notebook aus.
- Gespeichertes Netzwerk fehlerhaft, Verbindung hängt.
- Schwaches Signal (zu weit vom Router, Hindernisse).
- Problem am Router oder Internetanschluss: Gerät ist mit dem WLAN verbunden, aber "Kein Internet".
- Problem am Gerät selbst (WLAN-Adapter, Treiber), siehe Eskalation.

## Wichtige Rückfragen (maximal 2 pro Antwort)

1. Was zeigt das Netzwerksymbol in der Taskleiste (nicht verbunden, verbunden aber "Kein Internet", gar kein WLAN sichtbar), und ist die WLAN-Option in den Einstellungen vorhanden?
2. Betrifft es nur dieses Gerät oder auch andere (z.B. Smartphone im selben WLAN)? Ist es ein Firmennetz oder ein privates Netz?

## Lösungsschritte

1. Status prüfen: In der Taskleiste das Netzwerksymbol anklicken. Ist WLAN eingeschaltet? Steht beim Netzwerk "Verbunden"? Unter Einstellungen > Netzwerk & Internet > Flugzeugmodus muss der Flugzeugmodus aus sein. Bei manchen Notebooks gibt es zusätzlich einen WLAN-Schalter oder eine Funktionstaste.
2. Netzwerk vergessen und neu verbinden: Einstellungen > Netzwerk & Internet > WLAN > Bekannte Netzwerke verwalten > Netzwerk wählen > "Vergessen". Danach das Netzwerk erneut auswählen und verbinden. Das WLAN-Kennwort gibt der Nutzer nur selbst in Windows ein. Bei Firmen-WLAN nur, wenn die Anmeldedaten bekannt sind, sonst den Support fragen.
3. Anderes Frequenzband und anderes Gerät testen: Zeigt die Liste ein 2,4-GHz- und ein 5-GHz-Netzwerk, das jeweils andere ausprobieren. Außerdem prüfen, ob ein anderes Gerät (z.B. Smartphone) im selben WLAN funktioniert. Dann liegt das Problem eher am Computer, sonst am Router oder Internetanschluss.
4. Windows-Netzwerkproblembehandlung ausführen: in der Hilfe-App die automatische Problembehandlung für Netzwerk und Internet starten.
5. Neustart: PC neu starten. Nur bei einem eigenen, privaten Router zusätzlich den Router vom Strom trennen, mindestens 30 Sekunden warten, wieder anschließen und einige Minuten bis zum vollständigen Start warten. Im Firmennetz keine Router neu starten (trennt alle Nutzer).

## Hintergrundwissen (nur erklären, nicht als Anleitung empfehlen)

- "Kein Internet" bei verbundenem WLAN heißt: Verbindung zum Router steht, aber kein Internetzugriff. Windows prüft das mit einer kleinen Anfrage ins Internet.
- Eine IP-Adresse, die mit 169.254 beginnt, bedeutet, dass der PC keine Adresse vom Router bekommen hat (Router oder DHCP prüfen lassen).
- Die folgenden Maßnahmen sind Support-Aufgaben (Administratorrechte, Risiko für die Einrichtung): Netzwerkbefehle (netsh, ipconfig) in der Eingabeaufforderung, Netzwerkadaptertreiber deinstallieren oder aktualisieren, Netzwerkzurücksetzung (entfernt alle Adapter und Einstellungen, VPN muss neu eingerichtet werden), Proxy-, DNS- und IP-Einstellungen ändern, Energieverwaltung des Adapters im Geräte-Manager, WLAN-Kanal, Firmware oder Werkseinstellung am Router.

## Wann eskalieren (an die Supportperson verweisen)

- Nach den Schritten besteht weiterhin keine Verbindung oder die Verbindung bricht ständig ab.
- Die WLAN-Option fehlt, es werden keine Netzwerke gefunden, oder der WLAN-Adapter wird nicht erkannt (mögliches Treiber- oder Hardwareproblem).
- Mehrere Geräte oder Nutzer sind betroffen (Router, Firmennetz, Internetanbieter).
- Anmeldung am WLAN scheitert trotz richtigem Kennwort, oder bei Firmen-WLAN (Anmeldedaten, Zertifikat). Niemals nach dem Kennwort fragen.
- Eine der Maßnahmen aus der Support-Liste oben wäre nötig, oder Windows verlangt Administratorrechte.
- Unbekannte Netzwerke, unerwartete Umleitungen oder Warnungen im Browser (Verdacht auf Sicherheitsvorfall).
