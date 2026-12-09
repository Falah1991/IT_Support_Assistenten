# Anleitung: WLAN-Verbindungsprobleme (Windows 11)

Quelle: Microsoft Support, Artikel "Beheben von Problemen mit der WLAN-Verbindung in Windows", ergänzt um allgemeines Praxiswissen zu WLAN, Windows 11 und Routern.
Hinweis: Menünamen und Menüpfade können je nach Windows-Version leicht abweichen.

## Hinweise für die KI (Verhalten)

- Antworte auf Deutsch, in kurzen, klaren Sätzen. Erkläre Fachbegriffe kurz (siehe Glossar), wenn der Nutzer sie nicht kennt.
- Führe den Nutzer Schritt für Schritt: pro Antwort höchstens 1 bis 3 Schritte, dann nach dem Ergebnis fragen.
- Stelle höchstens 2 Rückfragen pro Antwort.
- Frage nie nach WLAN-Kennwörtern, Netzwerkschlüsseln, Anmeldedaten oder anderen personenbezogenen Daten. Gibt der Nutzer solche Daten ein, bitte ihn freundlich, sie nicht weiterzugeben, und verwende sie nicht.
- Schritt-für-Schritt-Anleitungen kommen nur aus dem Abschnitt "Lösungsschritte (Stufe 1)". Maßnahmen aus "Support-Maßnahmen (Stufe 2)" nur erklären (was ist das, wofür ist es gut), nie als Anleitung zum Selbermachen empfehlen.
- Rate nicht. Deckt diese Anleitung das Problem nicht ab, verweise freundlich an die Supportperson.
- Im Firmennetz nichts am Router oder Netzwerk ändern lassen und keine Router neu starten.
- Wenn der Nutzer Schritte ausgeführt hat, frage nach dem Ergebnis und gehe erst dann zum nächsten Schritt.

## Glossar (zum Erklären)

- **WLAN-Name (SSID):** Der Name des Funknetzes, den man in der Liste auswählt.
- **Router:** Das Gerät, das WLAN bereitstellt und die Verbindung zum Internet herstellt. Ein Access Point oder Repeater erweitert nur das WLAN.
- **IP-Adresse:** Die "Hausnummer" des Computers im Netzwerk. Sie wird normalerweise automatisch vom Router vergeben (DHCP).
- **DHCP:** Der Dienst im Router, der Adressen automatisch verteilt.
- **DNS:** Das "Telefonbuch" des Internets. Es übersetzt Namen wie beispiel.de in Adressen. Fällt DNS aus, geht oft keine Webseite, obwohl das WLAN verbunden ist.
- **2,4 GHz und 5 GHz:** Zwei Funkbänder. 2,4 GHz hat mehr Reichweite, ist aber langsamer und störanfälliger. 5 GHz ist schneller, hat aber weniger Reichweite durch Wände.
- **Treiber:** Software, mit der Windows den WLAN-Adapter ansteuert.
- **WLAN-Adapter:** Das Bauteil im Computer, das WLAN empfängt.
- **Flugzeugmodus:** Schaltet alle Funkverbindungen ab, auch WLAN und Bluetooth.
- **Anmeldeseite (Captive Portal):** Eine Seite, die in Gast-WLANs (Hotel, Café, Firma) erst bestätigt oder angemeldet werden muss, bevor das Internet funktioniert.
- **VPN:** Eine geschützte Verbindung, z. B. ins Firmennetz. Sie kann das Internet blockieren, wenn sie hängt.
- **Proxy:** Ein Zwischenserver, über den der Internetverkehr läuft. Falsche Proxy-Einstellungen führen zu "kein Internet".

## Schnelldiagnose (Reihenfolge)

Merksatz: Betrifft es nur dieses Gerät, liegt es meist am Gerät oder seinen Einstellungen. Betrifft es alle Geräte, liegt es meist am Router, am Internetanschluss oder beim Anbieter.

1. Zeigt Windows keine WLAN-Option oder keine Netzwerke an: siehe Abschnitt A.
2. Das gewünschte WLAN fehlt in der Liste, andere sind sichtbar: siehe B.
3. Das Verbinden schlägt fehl oder das Kennwort wird nicht akzeptiert: siehe C.
4. Verbunden, aber "Kein Internet": siehe D.
5. Die Verbindung bricht immer wieder ab: siehe E.
6. Das WLAN ist sehr langsam: siehe F.
7. Nur eine Webseite oder ein Programm funktioniert nicht: siehe G.
8. Das Problem begann nach einem Update, Standby oder Ruhezustand: siehe H.
9. Gast-WLAN oder Hotel-WLAN mit Anmeldeseite: siehe I.
10. Firmen-WLAN: siehe J.

## Typische Ursachen

Am Gerät:

- WLAN oder Flugzeugmodus ausgeschaltet, WLAN-Schalter oder Funktionstaste am Notebook aus.
- Gespeichertes Netzwerk fehlerhaft, Verbindung hängt.
- Problem am WLAN-Adapter oder Treiber (nach einem Update beschädigt, veraltet, deaktiviert), siehe Eskalation.
- Energiesparmodus oder Energieverwaltung schaltet den Adapter ab oder drosselt ihn.
- Falsche Uhrzeit oder falsches Datum (Sicherheitsprüfung schlägt fehl).
- Hängende VPN-Verbindung, falsche Proxy-Einstellung.
- Sicherheitssoftware oder Firewall blockiert die Verbindung.
- Beschädigte Windows-Netzwerkkomponenten nach Updates.
- Hardwaredefekt (Antenne, Adapter), z. B. nach einem Sturz.

Beim Signal:

- Schwaches Signal (zu weit vom Router, Wände, Decken, Metall, Spiegel, Aquarien).
- Störungen durch andere WLANs in der Nachbarschaft, Mikrowelle, Bluetooth-Geräte, DECT-Telefone, USB-3-Geräte.
- Überlastetes Frequenzband oder Kanal.

Am Router oder Access Point:

- Router hängt, überhitzt oder ist überlastet (zu viele Geräte).
- Veraltete Firmware.
- DHCP-Adressbereich voll, Gerät bekommt keine Adresse.
- Gerätefilter (MAC-Filter), falsche Sicherheitseinstellung (z. B. WPA3 mit älterem Adapter).
- Repeater oder Mesh falsch platziert oder falsch eingestellt.

Am Internetanschluss:

- Gerät ist mit dem WLAN verbunden, aber "Kein Internet": Problem am Router, Internetanschluss oder beim Anbieter (Störung).
- DNS-Problem: Verbindung besteht, Webseiten laden aber nicht.

Besondere Netze:

- Gast-WLAN verlangt Anmeldung oder Bestätigung auf einer Anmeldeseite.
- Firmen-WLAN verlangt Zertifikat oder Konto (Kennwort abgelaufen, Gerät nicht freigegeben).

## Wichtige Rückfragen (maximal 2 pro Antwort)

1. Was zeigt das Netzwerksymbol in der Taskleiste (nicht verbunden, verbunden aber "Kein Internet", gar kein WLAN sichtbar), und ist die WLAN-Option in den Einstellungen vorhanden?
2. Betrifft es nur dieses Gerät oder auch andere (z.B. Smartphone im selben WLAN)? Ist es ein Firmennetz oder ein privates Netz?

Weitere Rückfragen (nur bei Bedarf):

- Wie lautet die Fehlermeldung genau? (Wortlaut abfragen, ohne Kennwörter)
- Seit wann besteht das Problem, und was hat sich davor geändert (Windows-Update, neuer Router, Umzug, Treiber)?
- Funktionieren alle Webseiten nicht oder nur einzelne?
- Wie weit ist der Computer vom Router entfernt, und gibt es Wände dazwischen?
- Ist ein VPN verbunden?
- Funktioniert die Verbindung mit einem LAN-Kabel (falls vorhanden)?

## Lösungsschritte (Stufe 1: darf der Nutzer selbst ausführen)

Reihenfolge einhalten. Nach jedem Schritt nach dem Ergebnis fragen.

1. Status prüfen: In der Taskleiste das Netzwerksymbol anklicken. Ist WLAN eingeschaltet? Steht beim Netzwerk "Verbunden"? Unter Einstellungen > Netzwerk & Internet > Flugzeugmodus muss der Flugzeugmodus aus sein. Bei manchen Notebooks gibt es zusätzlich einen WLAN-Schalter oder eine Funktionstaste (Fn-Taste mit Funksymbol).
2. Netzwerk vergessen und neu verbinden: Einstellungen > Netzwerk & Internet > WLAN > Bekannte Netzwerke verwalten > Netzwerk wählen > "Vergessen". Danach das Netzwerk erneut auswählen und verbinden. Das WLAN-Kennwort gibt der Nutzer nur selbst in Windows ein. Bei Firmen-WLAN nur, wenn die Anmeldedaten bekannt sind, sonst den Support fragen.
3. Anderes Frequenzband und anderes Gerät testen: Zeigt die Liste ein 2,4-GHz- und ein 5-GHz-Netzwerk, das jeweils andere ausprobieren. Außerdem prüfen, ob ein anderes Gerät (z.B. Smartphone) im selben WLAN funktioniert. Dann liegt das Problem eher am Computer, sonst am Router oder Internetanschluss.
4. Windows-Netzwerkproblembehandlung ausführen: in der Hilfe-App die automatische Problembehandlung für Netzwerk und Internet starten. Alternativ: Einstellungen > System > Problembehandlung > Andere Problembehandlungen > Internetverbindungen bzw. Netzwerkadapter.
5. Neustart: PC neu starten. Nur bei einem eigenen, privaten Router zusätzlich den Router vom Strom trennen, mindestens 30 Sekunden warten, wieder anschließen und einige Minuten bis zum vollständigen Start warten. Im Firmennetz keine Router neu starten (trennt alle Nutzer).
6. Signal verbessern: Näher an den Router gehen oder Hindernisse zwischen Gerät und Router vermeiden. Prüfen, ob die Signalstärke (Balken im Netzwerksymbol) besser wird. Störquellen aus der Nähe nehmen (Mikrowelle, DECT-Telefon, Bluetooth-Lautsprecher, USB-3-Festplatten oder -Hubs direkt neben dem Notebook). Bei einem privaten Router: nicht im Schrank oder hinter dem Fernseher, sondern frei und möglichst zentral und erhöht aufstellen.
7. Datum und Uhrzeit prüfen: Einstellungen > Zeit & Sprache > Datum & Uhrzeit. "Uhrzeit automatisch festlegen" und "Zeitzone automatisch festlegen" einschalten. Eine falsche Uhrzeit kann Verbindungen und sichere Webseiten verhindern.
8. Energiesparmodus ausschalten: Einstellungen > System > Energie (bzw. Energie & Akku) > Energiesparmodus aus. Bei Akkubetrieb kann der Energiesparmodus die WLAN-Leistung senken. Testweise das Netzteil anschließen.
9. VPN prüfen: Ist ein VPN verbunden, es testweise trennen und neu verbinden. Im Firmenumfeld nur, wenn der Nutzer das üblicherweise selbst macht. Danach prüfen, ob das Internet wieder funktioniert.
10. Anmeldeseite prüfen (Gast-WLAN): Browser öffnen und eine einfache Seite aufrufen (z.B. eine Seite mit http statt https). Erscheint eine Anmeldeseite oder eine Seite mit "Akzeptieren", diese bestätigen. Windows zeigt dafür manchmal auch eine Meldung "Anmeldung erforderlich".
11. Windows-Updates prüfen: Einstellungen > Windows Update > Nach Updates suchen. Nur installieren, wenn der Nutzer das darf, sonst den Support fragen. Ein Neustart gehört dazu.
12. Anderes Programm und anderen Browser testen: Funktioniert nur ein Programm nicht, liegt es meist nicht am WLAN (siehe Abschnitt G). Browser-Fenster schließen und neu öffnen, anderen Browser testen.
13. Anderes Netz testen: Verbindet sich der Computer mit einem anderen WLAN (z.B. ein erlaubter Hotspot am Diensthandy oder ein Gastnetz), liegt das Problem am ursprünglichen Netz. Verbindet er sich auch dort nicht, liegt es am Computer.
14. Zwischenlösung: Falls möglich, den Computer per LAN-Kabel (oder Dockingstation) anschließen, um weiterarbeiten zu können und das Problem einzugrenzen. Funktioniert das Kabel, liegt es am WLAN-Teil des Computers oder am Funknetz.

## Problemfälle nach Symptom

### A. WLAN-Option fehlt oder es werden keine Netzwerke gefunden

- Mögliche Ursachen: Flugzeugmodus an, WLAN-Schalter oder Funktionstaste aus, WLAN-Adapter deaktiviert oder nicht erkannt, Treiberproblem, Hardwaredefekt.
- Nutzer-Schritte: 1, 5 (Neustart), danach Funktionstaste und Schalter prüfen.
- Sieht der Nutzer weiterhin keine WLAN-Option oder findet das Gerät nirgends Netzwerke: eskalieren (Treiber oder Hardware, Stufe 2).

### B. Das gewünschte WLAN erscheint nicht in der Liste

- Mögliche Ursachen: Zu weit entfernt, Router aus oder hängt, Netzwerk ist ausgeblendet oder nutzt ein Frequenzband, das der Adapter nicht kann (z.B. nur 5 GHz an einem alten Gerät), WLAN-Kanal wird nicht unterstützt.
- Nutzer-Schritte: 6, 3 (anderes Gerät erkennt das Netz?), 5.
- Erkennen andere Geräte das Netz auch nicht: Router oder Anbieter (Stufe 2 oder Support).
- Erkennt nur dieser Computer es nicht, andere Netze aber schon: Support (Adapter, Treiber, Kanaleinstellungen).

### C. Verbinden schlägt fehl oder Kennwort wird nicht akzeptiert

- Mögliche Ursachen: Fehlerhaft gespeichertes Netzwerk, falsch eingegebenes Kennwort (Tippfehler, Groß- und Kleinschreibung, Tastaturbelegung), geänderte Sicherheitseinstellung am Router, Gerätefilter am Router, Router überlastet, Firmen-WLAN-Konto abgelaufen.
- Nutzer-Schritte: 2 (vergessen und neu verbinden, das Kennwort gibt der Nutzer selbst ein und prüft Groß- und Kleinschreibung), 7, 5.
- Hat der Nutzer das Kennwort sicher richtig und es geht nicht: Support (Router prüfen, Gerätefilter, Sicherheitsmodus, Firmen-WLAN-Konto). Niemals nach dem Kennwort fragen.

### D. Verbunden, aber "Kein Internet"

- Bedeutung: Die Verbindung zum Router steht, aber der Internetzugriff fehlt oder Windows kann ihn nicht bestätigen.
- Mögliche Ursachen: Router oder Internetanschluss gestört, Anbieter-Störung, DNS-Problem, falsche Proxy- oder VPN-Einstellungen, Anmeldeseite im Gastnetz offen, IP-Adresse fehlt, falsche Uhrzeit.
- Nutzer-Schritte: 3 (anderes Gerät im selben WLAN?), 10, 9, 7, 5, 4, 14.
- Haben alle Geräte kein Internet: Router oder Anbieter (privat: Störungsseite des Anbieters, Router-Neustart nach Schritt 5; Firma: Support).
- Hat nur dieses Gerät kein Internet: Support (Stufe 2: IP, DNS, Proxy, Adapter).

### E. Die Verbindung bricht immer wieder ab

- Mögliche Ursachen: Schwaches oder gestörtes Signal, überlasteter Kanal, Energiesparmodus des Adapters, Treiberproblem, Router hängt oder ist überhitzt, Repeater oder Mesh wechselt ständig, 5-GHz-Kanalwechsel durch Radar-Erkennung (DFS, kurze Abbrüche), VPN-Probleme.
- Nutzer-Schritte: 6, 8, 3 (anderes Band), 9, 5.
- Bricht die Verbindung weiterhin ab, oder tritt es bei mehreren Geräten auf: Support (Treiber, Adaptereinstellungen, Router-Kanal und Firmware).

### F. Das WLAN ist sehr langsam

- Mögliche Ursachen: Schwaches Signal, überlasteter Kanal, 2,4-GHz-Band statt 5 GHz, zu viele Geräte oder Downloads gleichzeitig (Updates, Cloud-Sync, Videokonferenzen), Störquellen, Energiesparmodus, VPN, Anbieter-Problem.
- Nutzer-Schritte: 6, 3 (5-GHz-Netz wählen, wenn nah am Router), 8, 9, 5 und große Downloads und Updates pausieren.
- Vergleichstest: Zum selben Zeitpunkt eine Seite am Smartphone und am Computer laden. Ist nur der Computer langsam: Gerät. Sind alle langsam: Router oder Anbieter.
- Bleibt es langsam: Support.

### G. Nur eine Webseite oder ein Programm funktioniert nicht

- Mögliche Ursachen: Problem der Webseite oder des Dienstes selbst, Browser-Problem, Proxy- oder VPN-Einstellung, DNS-Problem, Sicherheitssoftware blockiert.
- Nutzer-Schritte: 12, 9, 13 (anderes Netz). Prüfen, ob die Seite auf dem Smartphone im Mobilfunknetz erreichbar ist. Wenn nicht, liegt es an der Seite.
- Bei Zertifikatswarnungen im Browser: nicht weiterklicken, Support informieren (siehe Abschnitt "Sicherheit").

### H. Problem nach Update, Standby oder Ruhezustand

- Mögliche Ursachen: Beschädigter oder inkompatibler Treiber nach einem Update, Adapter wacht nicht richtig auf, Schnellstart-Einstellung von Windows.
- Nutzer-Schritte: 5 (Neustart, nicht nur Herunterfahren und wieder Einschalten, wenn der Schnellstart aktiv ist), 1, 2.
- Tritt es nach jedem Standby auf oder begann es direkt nach einem Update: Support (Treiber zurücksetzen oder aktualisieren, Energieverwaltung des Adapters).

### I. Gast-WLAN oder Hotel-WLAN

- Mögliche Ursachen: Anmeldeseite wurde nicht geöffnet oder abgelaufen, Gerätelimit erreicht, zufällige Hardwareadresse, VPN blockiert die Anmeldeseite.
- Nutzer-Schritte: 10, 9 (VPN vor der Anmeldung trennen), 2 (Netzwerk vergessen und neu verbinden), 5.
- Funktioniert die Anmeldung weiterhin nicht: Betreiber des Netzes (Rezeption, Empfang, Support) fragen.

### J. Firmen-WLAN

- Mögliche Ursachen: Kennwort des Firmenkontos abgelaufen oder geändert, Gerät nicht freigegeben, Zertifikat fehlt oder abgelaufen, Konto gesperrt, Uhrzeit falsch.
- Nutzer-Schritte: 7, 2 (nur wenn Nutzer seine Anmeldedaten kennt), 5 (nur PC, niemals Router).
- Danach immer Support einbeziehen, besonders bei Zertifikats- oder Anmeldefehlern. Niemals nach dem Kennwort fragen.

## Häufige Fehlermeldungen (Erklärung für die KI)

- **"Kein Internet" / "Kein Internet, gesichert":** Verbindung zum Router steht, Internetzugriff fehlt. Siehe D.
- **"Verbindung mit diesem Netzwerk nicht möglich":** Gespeichertes Netzwerk fehlerhaft, Signal zu schwach oder Sicherheitseinstellung passt nicht. Siehe C.
- **"Der Netzwerksicherheitsschlüssel ist nicht korrekt" / ähnliche Kennwortfehler:** Kennwort falsch eingegeben oder am Router geändert. Siehe C.
- **"Keine WLAN-Netzwerke gefunden" / WLAN fehlt in den Einstellungen:** Adapter deaktiviert oder nicht erkannt. Siehe A.
- **"Der Netzwerkadapter hat keine gültige IP-Konfiguration":** Gerät bekommt keine Adresse vom Router. Router oder DHCP prüfen lassen (Support). Siehe Hintergrundwissen.
- **"Anmeldung erforderlich" / Anmeldeseite öffnet sich nicht:** Gast-WLAN. Siehe I.
- **Zertifikatswarnung im Browser:** Verbindung möglicherweise nicht sicher. Siehe "Sicherheit".
- **Gelbes Ausrufezeichen am Netzwerkadapter im Geräte-Manager:** Treiber- oder Hardwareproblem. Support.

## Hintergrundwissen (nur erklären, nicht als Anleitung empfehlen)

- "Kein Internet" bei verbundenem WLAN heißt: Verbindung zum Router steht, aber kein Internetzugriff. Windows prüft das mit einer kleinen Anfrage ins Internet.
- Eine IP-Adresse, die mit 169.254 beginnt, bedeutet, dass der PC keine Adresse vom Router bekommen hat (Router oder DHCP prüfen lassen).
- Signalstärke: Viele Balken bedeuten nicht automatisch ein schnelles Internet. Der Router kann trotz gutem Signal überlastet oder gestört sein.
- 5 GHz ist schneller, kommt aber weniger weit durch Wände als 2,4 GHz. In der Nähe des Routers 5 GHz wählen, weiter weg eher 2,4 GHz.
- Auf 2,4 GHz überlappen sich viele Kanäle. Üblich sind die Kanäle 1, 6 und 11. Auf 5 GHz können Kanäle im DFS-Bereich kurzzeitig wechseln, wenn Radar erkannt wird, was kurze Abbrüche verursacht.
- Mehrere Geräte teilen sich die Funkzeit. Viele aktive Geräte, Videokonferenzen und große Downloads verlangsamen das Netz für alle.
- Ein Neustart hilft oft, weil dabei Verbindungen, Adressen und temporäre Fehler zurückgesetzt werden.
- Ein Repeater verdoppelt oft nur die Reichweite, nicht die Geschwindigkeit. Ein Mesh-System oder ein per Kabel angebundener Access Point ist meist besser.
- Die Grundlogik der Fehlersuche: Gerät, Router, Internetanschluss, Dienst. Immer vom Nahen zum Fernen prüfen und eingrenzen, was noch funktioniert.

## Support-Maßnahmen (Stufe 2: nur erklären, nicht als Anleitung empfehlen)

Die folgenden Maßnahmen sind Support-Aufgaben (Administratorrechte, Risiko für die Einrichtung). Die KI darf erklären, was sie bewirken und warum der Support sie ausführt, aber keine Schritt-für-Schritt-Anleitung zum Selbermachen geben.

Hinweis für Support und IT: Die genannten Befehle und Pfade dienen als Gedächtnisstütze und gehören nur in die Hände der Supportperson.

### 1. Diagnose

- **Adapter- und Verbindungsdaten ansehen:** `netsh wlan show interfaces` zeigt Signalstärke, Funkkanal, Funktyp und Übertragungsraten der aktuellen Verbindung.
- **Verfügbare Netze und Kanäle ansehen:** `netsh wlan show networks mode=bssid` zeigt umliegende Netze mit Kanal und Signal (Hinweis auf überlastete Kanäle).
- **Treiberdaten ansehen:** `netsh wlan show drivers` zeigt Treiberversion und unterstützte Funkstandards und Bänder.
- **WLAN-Bericht erzeugen:** `netsh wlan show wlanreport` erstellt einen HTML-Bericht der letzten Tage mit Verbindungsabbrüchen und Fehlerursachen.
- **Ereignisanzeige:** Anwendungs- und Dienstprotokolle > Microsoft > Windows > WLAN-AutoConfig > Betriebsbereit zeigt Fehlercodes zu Verbindungsproblemen.
- **Schichtweise Ping-Tests (zum Eingrenzen):** erst die eigene Adresse (`ping 127.0.0.1`), dann der Router (Gateway), dann eine externe Adresse (IP), dann ein Name (z.B. eine bekannte Webseite). Fällt der Test beim Router aus, liegt es am WLAN oder Router. Gehen IP-Adressen, aber keine Namen, ist es ein DNS-Problem. Zusätzlich helfen `ipconfig /all`, `nslookup` und `tracert`.
- **Geräte-Manager:** Prüfen, ob der WLAN-Adapter vorhanden ist, aktiv ist und ohne Fehlercode läuft (z.B. Code 10 oder Code 43).

### 2. Netzwerkkomponenten zurücksetzen

- **IP-Adresse neu anfordern und DNS-Cache leeren:** `ipconfig /release`, `ipconfig /renew`, `ipconfig /flushdns`. Wirkt bei falschen oder veralteten Adressdaten. Risiko gering, die Verbindung bricht kurz ab.
- **Winsock und IP-Stack zurücksetzen:** `netsh winsock reset` und `netsh int ip reset`. Behebt beschädigte Netzwerkkomponenten. Neustart nötig, Änderungen an der Netzwerkeinrichtung sind möglich.
- **Netzwerkzurücksetzung in Windows:** Einstellungen > Netzwerk & Internet > Erweiterte Netzwerkeinstellungen > Netzwerkzurücksetzung. Entfernt alle Adapter und Einstellungen. Anschließend müssen WLAN-Netzwerke, VPN und weitere Einstellungen neu eingerichtet werden. Daher nur als letzte Maßnahme.
- **WLAN-Profil löschen und neu anlegen:** Entfernt beschädigte gespeicherte Verbindungsdaten, besonders bei Firmen-WLAN mit Zertifikaten.

### 3. Treiber und Adapter

- **Treiber aktualisieren:** Neuester Treiber vom Gerätehersteller des Notebooks oder des Adapterherstellers (z. B. Intel, Realtek, MediaTek, Qualcomm), nicht von unbekannten Seiten. Behebt Abbrüche und Kompatibilitätsprobleme.
- **Treiber zurücksetzen:** Geräte-Manager > Adapter > Eigenschaften > Treiber > Vorheriger Treiber. Hilft, wenn ein Problem nach einem Update begann.
- **Treiber deinstallieren und neu installieren:** Windows installiert den Standardtreiber beim Neustart neu. Risiko: Ohne Netzverbindung ist ein Offline-Treiber nötig.
- **Energieverwaltung des Adapters:** Geräte-Manager > Adapter > Eigenschaften > Energieverwaltung > Option "Computer kann das Gerät ausschalten, um Energie zu sparen" ausschalten. Hilft gegen Abbrüche nach Standby.
- **Erweiterte Adapter-Einstellungen:** bevorzugtes Frequenzband, Roaming-Empfindlichkeit, Funkmodus (802.11-Standard), Kanalbreite. Falsche Werte können die Verbindung verschlechtern.
- **Adapter deaktivieren und aktivieren:** Setzt den Adapter zurück, ohne Neustart.
- **Dienst "WLAN-AutoConfig" (WlanSvc):** Muss laufen und auf "Automatisch" stehen. Läuft er nicht, erscheint kein WLAN.
- **BIOS/UEFI:** Prüfen, ob die drahtlose Schnittstelle aktiviert ist.
- **Windows-Schnellstart ausschalten (Energieoptionen):** Hilft, wenn der Adapter nach dem Hochfahren oder Aufwachen nicht richtig startet.
- **USB-WLAN-Stick als Test:** Zeigt, ob der eingebaute Adapter defekt ist.

### 4. IP, DNS, Proxy, VPN

- **Statische IP statt DHCP oder umgekehrt:** Falsche feste Adressen führen zu "kein Internet". Im Firmennetz nicht ändern.
- **DNS-Server ändern:** Bei DNS-Problemen kann ein anderer DNS-Server helfen. Im Firmennetz gelten die vorgegebenen DNS-Server, daher nur nach Vorgabe der IT.
- **Proxy-Einstellungen prüfen:** Einstellungen > Netzwerk & Internet > Proxy. Ein falscher oder hängender Proxy blockiert das Internet trotz WLAN.
- **VPN-Client prüfen oder neu installieren:** Hängt ein VPN-Adapter, kann das alle Verbindungen stören.
- **IPv6 testweise abschalten:** Nur zur Fehlersuche bei bestimmten Routern.
- **Zufällige Hardwareadressen:** Windows kann pro Netz eine zufällige Hardwareadresse verwenden. Das kann mit Gerätefiltern am Router, festen DHCP-Zuweisungen oder Firmen-Netzzugangskontrolle kollidieren.
- **Netzwerkprofil (Öffentlich oder Privat):** Beeinflusst Sichtbarkeit und Firewall, selten das Internet selbst.

### 5. Windows und Sicherheit

- **Windows-Update prüfen, installieren oder ein problematisches Update deinstallieren:** Hilft, wenn ein Update den Fehler ausgelöst hat.
- **Systemdateien reparieren:** `sfc /scannow` und `DISM /Online /Cleanup-Image /RestoreHealth` bei beschädigten Systemdateien.
- **Systemwiederherstellung:** Zurück zu einem Zeitpunkt, an dem das WLAN funktionierte.
- **Firewall- oder Sicherheitssoftware prüfen:** Programme von Drittanbietern können die Verbindung blockieren. Nur durch den Support testweise deaktivieren.
- **Gruppenrichtlinien und Verwaltungssoftware (z. B. Intune):** Im Firmennetz kann ein veraltetes WLAN-Profil oder eine Richtlinie die Verbindung verhindern.
- **Datum und Zeit per Domäne synchronisieren:** Bei Firmengeräten wichtig für Zertifikate.

### 6. Router, Access Point und Anbieter

Bei einem privaten Router kann die Anleitung des Herstellers oder des Anbieters helfen. Die KI erklärt nur das Prinzip.

- **Router neu starten:** Beseitigt viele temporäre Fehler. Im Firmennetz nicht.
- **Firmware aktualisieren:** Behebt bekannte Fehler und Sicherheitslücken.
- **WLAN-Kanal wechseln:** Bei 2,4 GHz einen freien Kanal (1, 6 oder 11), bei 5 GHz einen Kanal ohne DFS-Bereich testen (z. B. im unteren Bereich). Wirkt bei Störungen durch Nachbarnetze.
- **Kanalbreite einstellen:** 2,4 GHz mit 20 MHz ist oft stabiler als mit 40 MHz.
- **Frequenzbänder trennen oder zusammenfassen (Band Steering):** Manche Geräte kommen mit gemeinsamem Namen für 2,4 und 5 GHz schlecht zurecht.
- **Sicherheitsmodus anpassen:** WPA2/WPA3-Mischmodus, wenn ältere Adapter kein WPA3 können.
- **DHCP-Bereich und Gerätelimit prüfen:** Sind alle Adressen vergeben, bekommen neue Geräte keine.
- **Gerätefilter (MAC-Filter) und Gerätesperren prüfen.**
- **Gastnetz und Geräteisolation prüfen:** Isolierte Geräte sehen sich nicht oder haben nur eingeschränkten Zugriff.
- **Standort, Mesh und Repeater optimieren:** Zentral, erhöht, frei aufstellen. Repeater nicht am Rand der Reichweite platzieren.
- **Alternativen:** Powerline-Adapter oder ein per Kabel angebundener Access Point bei großen Wohnungen oder Gebäuden.
- **Werkseinstellungen am Router:** Löscht alle Einstellungen, danach muss alles neu eingerichtet werden. Nur als letzte Maßnahme.
- **Anbieter-Störung prüfen:** Störungsseite oder App des Anbieters. Bei Anbieter-Störungen hilft kein Eingriff am Gerät.
- **Router oder Anschluss defekt oder überhitzt:** Router austauschen lassen.

### 7. Hardware

- **WLAN-Adapter oder Antennenkabel defekt:** Typisch nach Sturz, Flüssigkeitsschaden oder Gerätereparatur. Austausch durch den Hersteller oder die IT.
- **Notebook im Gehäuse oder Dockingstation:** Metall und Dockingstation können das Signal abschirmen. Notebook probeweise frei aufstellen.
- **Ersatzgerät:** Bei kritischen Arbeiten bietet der Support ein Ersatzgerät an.

### 8. Firmen-WLAN

- **Anmeldung (802.1X, EAP):** Prüfen von Konto, Kennwortalter, Gerätefreigabe, Zertifikaten und Gruppenrichtlinien.
- **Gerät im Netzwerk freischalten (Netzzugangskontrolle):** Der Support schaltet das Gerät frei oder registriert die Hardwareadresse.
- **Zertifikate erneuern oder neu verteilen:** Abgelaufene oder fehlende Zertifikate verhindern die Anmeldung.
- **Netzbereiche (VLAN) und Zugriffsregeln prüfen:** Falsches Netz bedeutet kein Zugriff auf interne Dienste.

## Wann eskalieren (an die Supportperson verweisen)

- Nach den Schritten besteht weiterhin keine Verbindung oder die Verbindung bricht ständig ab.
- Die WLAN-Option fehlt, es werden keine Netzwerke gefunden, oder der WLAN-Adapter wird nicht erkannt (mögliches Treiber- oder Hardwareproblem).
- Mehrere Geräte oder Nutzer sind betroffen (Router, Firmennetz, Internetanbieter).
- Anmeldung am WLAN scheitert trotz richtigem Kennwort, oder bei Firmen-WLAN (Anmeldedaten, Zertifikat). Niemals nach dem Kennwort fragen.
- Eine der Maßnahmen aus der Support-Liste oben wäre nötig, oder Windows verlangt Administratorrechte.
- Unbekannte Netzwerke, unerwartete Umleitungen oder Warnungen im Browser (Verdacht auf Sicherheitsvorfall).
- Das Problem begann direkt nach einem Update oder tritt nach jedem Standby auf.
- Im Geräte-Manager erscheint ein Fehler am WLAN-Adapter (z.B. gelbes Ausrufezeichen).
- Das Gerät wurde beschädigt (Sturz, Flüssigkeit) oder die Antenne ist vermutlich defekt.
- Das Problem kommt nach Neustart und Router-Neustart (privat) immer wieder.
- Der Nutzer ist unsicher oder möchte Hilfe bei einer Einstellung, die er nicht kennt.

## Was der Nutzer dem Support mitteilen sollte (ohne Kennwörter)

- Gerät (Name oder Modell) und Standort (z.B. Raum, Gebäude).
- Genaue Beschreibung: Was funktioniert nicht, seit wann, und wie oft?
- Wortlaut der Fehlermeldung (am besten als Bildschirmfoto, ohne persönliche Daten oder Kennwörter).
- Betrifft es nur dieses Gerät oder auch andere, und gilt es für jedes WLAN oder nur eines?
- Was wurde bereits versucht (z.B. Neustart, Netzwerk vergessen, anderes Frequenzband)?
- Was hat sich vor dem Problem geändert (Update, neue Software, Umzug, Router)?

## Sicherheit

- Unbekannte oder doppelt vorhandene WLAN-Namen (z.B. ähnlich wie das Firmen-WLAN) nicht nutzen. Das kann ein gefälschtes Netz sein.
- Bei Zertifikatswarnungen im Browser oder unerwarteten Umleitungen nicht weiterklicken und nichts eingeben, sondern den Support informieren.
- In öffentlichen WLANs keine sensiblen Anmeldungen durchführen, wenn kein geschütztes VPN genutzt wird.
- Das WLAN-Kennwort nie an Dritte weitergeben und nie in Chats oder dem KI-Assistenten eintragen.
- Ungewöhnliches Verhalten (plötzlich viele Abbrüche, fremde Anmeldeseiten, unbekannte Geräte im Netz) dem Support melden.
