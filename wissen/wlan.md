# Anleitung: WLAN-Verbindungsprobleme (Windows 11)

ENTWURF, vom Team gegen offizielle Quellen zu prüfen
Geprüft von:
Datum:
Quelle: Microsoft Support, „Beheben von Problemen mit der WLAN-Verbindung in Windows“ (sinngemäß überarbeitet)

Pflegehinweis: Abschnitte „Lösungsschritte: <Situation>“ werden gezielt ausgewählt, wenn eines
ihrer Stichwörter in der Nachricht vorkommt. Ohne passendes Stichwort stellt der Assistent bei
der ersten Nachricht zuerst Rückfragen.

## Typische Ursachen
- Flugmodus oder WLAN ist ausgeschaltet; WLAN-Schalter am Notebook aus.
- Gespeichertes Netzwerk ist fehlerhaft oder die Verbindung hängt.
- Schwaches Signal durch Entfernung oder Hindernisse.
- Router oder Internetanschluss gestört; mehrere Geräte betroffen.
- WLAN-Adapter oder Treiber defekt (dann Support).

## Wichtige Rückfragen (maximal 2)
1. Wird das Firmen-WLAN in der Liste angezeigt, und erscheint beim Verbinden eine Fehlermeldung?
2. Sind andere Geräte (z. B. Ihr Smartphone oder Kollegen) im selben WLAN online?

## Lösungsschritte: Flugmodus oder keine Netzwerke sichtbar
Stichwörter: flugmodus, flugzeug, keine netzwerke, keine netze, keine wlan-netze, keine wlans, netzwerke werden nicht angezeigt
1. **Flugmodus ausschalten:** Klicken Sie in der Taskleiste auf das Netzwerksymbol und schalten Sie den **Flugmodus** aus.
2. **WLAN einschalten:** Aktivieren Sie im selben Menü die Schaltfläche **WLAN**. Prüfen Sie auch einen WLAN-Schalter oder eine Funktionstaste am Notebook.
3. **Verbinden:** Klicken Sie auf den Pfeil neben dem WLAN-Symbol, wählen Sie das Firmen-WLAN und klicken Sie auf **Verbinden**.
4. **Neustart:** Werden weiterhin keine Netzwerke angezeigt, speichern Sie Ihre Arbeit und starten Sie den PC neu.

## Lösungsschritte: Netz sichtbar, Verbindung schlägt fehl
Stichwörter: schlägt fehl, fehlgeschlagen, wird angezeigt, wird mir angezeigt, netz sichtbar, sehe das netz, verbindung nicht möglich, kann keine verbindung, falsch, nicht akzeptiert
1. **Netzwerk vergessen:** Öffnen Sie Einstellungen > Netzwerk und Internet > WLAN > **Bekannte Netzwerke verwalten**, wählen Sie das Firmen-WLAN und klicken Sie auf **Entfernen**.
2. **Neu verbinden:** Wählen Sie das Firmen-WLAN erneut aus und klicken Sie auf **Verbinden**. Das Kennwort geben Sie nur selbst in Windows ein, nie im Chat.
3. **Problembehandlung:** Einstellungen > System > Problembehandlung > Andere Problemlöser > **Netzwerk und Internet** ausführen.
4. **Neustart:** Speichern Sie Ihre Arbeit und starten Sie den PC über Start > Ein/Aus > **Neustart** neu.

## Lösungsschritte: Weltkugel – verbunden, aber kein Internet
Stichwörter: weltkugel, globus, kein internet, kein internetzugriff, kein internetzugang, keine internetverbindung, ohne internet
1. **Neu verbinden:** Klicken Sie in der Taskleiste auf das Netzwerksymbol, wählen Sie das Firmen-WLAN, klicken Sie auf **Trennen** und danach auf **Verbinden**.
2. **Anderes Gerät prüfen:** Testen Sie, ob Ihr Smartphone im selben WLAN ins Internet kommt. Ändern Sie nichts am Router.
3. **Problembehandlung:** Einstellungen > System > Problembehandlung > Andere Problemlöser > **Netzwerk und Internet** ausführen.
4. **Neustart:** Speichern Sie Ihre Arbeit und starten Sie den PC neu.

## Lösungsschritte: Verbindung bricht ständig ab
Stichwörter: bricht, abbruch, abbrüche, abbrechen, trennt sich, getrennt, wackelig, instabil
1. **Näher an den Zugangspunkt:** Prüfen Sie, ob die Verbindung in der Nähe des WLAN-Zugangspunkts stabil bleibt.
2. **Neu verbinden:** Wählen Sie beim Firmen-WLAN **Trennen** und danach **Verbinden**.
3. **Problembehandlung:** Einstellungen > System > Problembehandlung > Andere Problemlöser > **Netzwerk und Internet** ausführen.
4. **Neustart:** Speichern Sie Ihre Arbeit und starten Sie den PC neu. Bricht die Verbindung weiter ab, wenden Sie sich an den IT-Support.

## Lösungsschritte
1. **Flugmodus und WLAN prüfen:** Klicken Sie in der Taskleiste auf das Netzwerksymbol. Schalten Sie den **Flugmodus** aus und **WLAN** ein.
2. **WLAN neu verbinden:** Schalten Sie WLAN für 10 Sekunden aus und wieder ein. Wählen Sie das Firmen-WLAN, klicken Sie auf **Trennen** und danach auf **Verbinden**. Das WLAN-Kennwort gibt die Person nur selbst in Windows ein und nennt es niemals im Chat.
3. **Signal und anderes Gerät prüfen:** Gehen Sie näher an den Zugangspunkt. Testen Sie mit einem Smartphone, ob das WLAN dort funktioniert. Das ist nur eine Diagnose; ändern Sie nichts am Router.
4. **Windows-Problembehandlung:** Öffnen Sie Einstellungen > System > Problembehandlung > Andere Problemlöser > Netzwerk und Internet und lassen Sie die Diagnose laufen.
5. **Neustart:** Speichern Sie Ihre Arbeit und starten Sie den PC über Start > Ein/Aus > **Neustart** neu.

## Wann eskalieren
- Mehrere Mitarbeitende oder Geräte sind betroffen oder niemand im Büro hat Internet (zentraler Ausfall).
- Keine WLAN-Netzwerke sichtbar, obwohl der Flugmodus aus ist, oder der WLAN-Adapter fehlt.
- VPN, Zertifikat, Netzwerkschlüssel oder Administratorrechte sind nötig.
- Router, Modem oder Netzwerkdose müssten geprüft oder neu gestartet werden.
- Die Schritte helfen nicht oder die Verbindung bricht ständig ab.

## Sicherheitsgrenzen
Keine Admin-Eingabeaufforderung, keine Befehle (netsh/ipconfig), keine Treiber-Deinstallation, keinen Netzwerk-Reset und keine Registry-/BIOS-/Firewall-Änderungen. Das ist Support-Aufgabe.
