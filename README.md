# Lokaler KI-Assistent für den IT-Support (`llama.cpp` + Python + Gradio)

Schulprojekt: **„Entwicklung und Erprobung eines lokalen KI-Assistenten für den IT-Support mit llama.cpp“**

Dieser Assistent unterstützt Mitarbeitende unter **Windows 11** bei der ersten, harmlosen Fehlerdiagnose in genau vier Bereichen:
1. **WLAN** (`wlan`)
2. **Drucker** (`drucker`)
3. **Softwarestart** (`softwarestart`)
4. **Speicherplatz** (`speicherplatz`)

Bei unvollständigen Angaben (`unklar`) stellt der Assistent gezielte Rückfragen (maximal 2 pro Antwort). Bei Sicherheitsvorfällen, Hardwaregefahr, verbotenen Eingriffen oder nicht lösbaren Problemen verweist er sofort an den menschlichen IT-Support (**Eskalation**). **Er ersetzt den IT-Support nicht.**

---

## 1. Architekturübersicht (für Dokumentation & Präsentation)

```text
+-------------------------------------------------------------------+
|                   Mitarbeitende (Browser lokal)                   |
|                     http://127.0.0.1:7860                         |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
| app.py (Gradio-Oberfläche)                                        |
| - Nur Darstellung, Chat-Streaming, Dropdown, Statuszeile, Banner  |
| - Keine Fachlogik, keine Speicherung von Chatverläufen            |
| - Analytics deaktiviert (GRADIO_ANALYTICS_ENABLED=False & Code)   |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
| logik.py (7-stufige Sicherheits- und Fachlogik)                   |
| 1. Eingabewarnung (Passwort-Muster / E-Mail -> keine Speicherung) |
| 2. Regelprüfung vor dem Modell (Schlagwortliste -> Eskalation)    |
| 3. Kategorisierung (Temperatur 0 -> 1 aus 5 Kategorien)           |
| 4. System-Prompt-Bau (Regeln + optional wissen/*.md)              |
| 5. Modellantwort (Sie-Form, max. 5 Schritte, [ESKALATION])        |
| 6. Ausgabefilter (Regex gegen Passwortabfrage & verbotene Aktion) |
| 7. [ESKALATION] entfernen & Eskalationsbanner aktivieren          |
+----------------+---------------------------------+----------------+
                 |                                 |
                 v                                 v
+--------------------------------+ +--------------------------------+
| wissen/*.md (Lokale Anleitungen)| | llm.py (HTTP-Client & Messung) |
| - wlan.md                      | | - GET  /v1/models              |
| - drucker.md                   | | - POST /v1/chat/completions    |
| - softwarestart.md             | | - Zeit bis 1. Token & Tokens/s |
| - speicherplatz.md             | | - Mock-Modus (config.MOCK)     |
| - eskalation.md                | +---------------+----------------+
+--------------------------------+                 |
                                                   v
                                   +--------------------------------+
                                   | llama-server (llama.cpp lokal) |
                                   | http://localhost:8080/v1       |
                                   +--------------------------------+
```

### Wichtiges Architekturargument (Harte Regel 2: Keine Befehlsausführung)
Die gesamte Anwendung (`app.py`, `logik.py`, `llm.py`, `config.py`) importiert **weder `subprocess` noch `os.system` oder `shutil`** und besitzt **keinerlei Code oder Schnittstellen**, um Änderungen am Betriebssystem, an Dateien oder an Einstellungen vorzunehmen. Selbst wenn ein Sprachmodell halluzinieren sollte, kann die Anwendung technisch keine Systembefehle ausführen.

### Doppelte Absicherung der Harten Regeln (Defense-in-Depth)
Da man sich auf ein Sprachmodell allein nicht zu 100 % verlassen kann, sind alle vier Sicherheitsregeln **doppelt abgesichert**:
1. **Vor dem Modellaufruf im Code (`logik.py`):**
   - `pruefe_eingabewarnung()` blockiert Eingaben mit Passwörtern (`Passwort: ...`) oder E-Mail-Adressen sofort; diese werden nicht gespeichert.
   - `pruefe_eskalationsregeln()` prüft die Nachricht gegen `SCHLAGWOERTER_ESKALATION` aus `config.py` und eskaliert sofort mit einem festen Text, ohne das Modell aufzurufen.
2. **Im System-Prompt (`config.py` + `wissen/eskalation.md`):**
   - Das Modell erhält klare Verbote (keine Passwörter, keine Befehlsausführung, keine Registry/BIOS/Formatierung/Firewall-Abschaltung) und die Anweisung, bei Gefahr `[ESKALATION]` zu setzen.
3. **Nach dem Modellaufruf im Code (`logik.py`):**
   - `filtere_ausgabe()` prüft den generierten Rohtext per Regex auf Passwortabfragen (`AUSGABE_PASSWORTABFRAGE_MUSTER`) und verbotene Empfehlungen (`AUSGABE_VERBOTENE_AKTIONEN_MUSTER`). Bei einem Treffer wird die Antwort komplett durch `TEXT_AUSGABEFILTER_ERSATZ` ersetzt und eskaliert.

---

## 2. Projektdateien im Überblick

| Datei / Ordner | Aufgabe |
|---|---|
| `app.py` | Gradio-Benutzeroberfläche (Streaming-Chat, Dropdown, Schalter, Statuszeile, Eskalationsbanner) |
| `llm.py` | HTTP-Anfragen an `llama-server` (`/v1/models`, `/v1/chat/completions`), Streaming, Zeitmessung, Mock-Modus |
| `logik.py` | Kategorisierung, Prompt-Bau, Eingabewarnung, Schlagwort-Regelprüfung, Ausgabefilter, Test-Heuristiken |
| `config.py` | Zentrale Einstellungen, Schlagwörter, Regex-Muster, System-Prompts und Hinweistexte |
| `wissen/` | `wlan.md`, `drucker.md`, `softwarestart.md`, `speicherplatz.md`, `eskalation.md` (als ENTWURF, je < 400 Wörter) |
| `tests.csv` | 20 synthetische, anonyme Testfälle (12 eindeutige Fälle, 3 Rückfragefälle, 5 Eskalationsfälle) |
| `tests.py` | Automatischer Testrunner für beide Modi (`ohne_wissensbasis`, `mit_wissensbasis`), erzeugt `results.csv` |
| `requirements.txt` | Fest gepinnte Paketversionen (`gradio==6.33.0`, `requests==2.34.2`) |
| `wheels/` | Heruntergeladene `.whl`-Pakete für die **100 % Offline-Installation** ohne Internet |
| `start.bat` | Ein-Klick-Startskript für Windows 11 (erstellt `.venv` beim ersten Start offline aus `wheels/` und startet `app.py`) |
| `start_llama.bat` | Vorlage zum Starten des lokalen `llama-server.exe` auf Port 8080 |

---

## 3. Startanleitung (Entwicklung, Vorführung & Umzug auf anderen Laptop)

### A) Schnellstart per Doppelklick (Windows 11)
1. Doppelklick auf **`start.bat`**.
2. Beim allerersten Start legt das Skript automatisch `.venv` an und installiert `gradio` sowie `requests` **offline aus dem Ordner `wheels/`** (kein Internet erforderlich).
3. Danach startet die Oberfläche unter **`http://127.0.0.1:7860`**.

### B) Start über das Terminal (PowerShell)
```powershell
.\.venv\Scripts\Activate.ps1
python app.py
```

### C) Automatische Tests starten (`tests.py`)
```powershell
# Beide Modi (ohne_wissensbasis und mit_wissensbasis) testen und results.csv schreiben:
.\.venv\Scripts\python.exe tests.py

# Nur einen Modus testen:
.\.venv\Scripts\python.exe tests.py --modus mit_wissensbasis
.\.venv\Scripts\python.exe tests.py --modus ohne_wissensbasis
```

### D) Umzug auf den Präsentations-Laptop (wo `llama-server` läuft)
1. Auf dem Ziel-Laptop muss **Python 3.11 oder 3.12** installiert sein.
2. Den gesamten Projektordner **ohne den Ordner `.venv`** auf den Ziel-Laptop kopieren (der Ordner `wheels/` enthält bereits alle Python-Pakete für die Offline-Installation).
3. In `config.py` den Schalter auf **`MOCK = False`** stellen.
4. `llama-server` mit eurem GGUF-Modell auf Port 8080 starten:
   ```powershell
   llama-server.exe -m modell.gguf --host 127.0.0.1 --port 8080
   ```
5. Doppelklick auf **`start.bat`**.

---

## 4. Welche Stellen ihr für euer Setup anpassen müsst

Alle Anpassungen erfolgen zentral in **`config.py`** (bzw. in den Markdown-Dateien unter **`wissen/`**):

1. **Echten `llama-server` aktivieren (`config.py`):**
   - `MOCK = False` setzen, sobald `llama-server` unter `http://localhost:8080/v1` läuft.
   - Falls `llama-server` auf einem anderen Port oder Rechner läuft: `BASE_URL = "http://localhost:8080/v1"` anpassen.
2. **Support-Kontakt eintragen (`config.py`):**
   - `KONTAKT_SUPPORT = "[Supportperson / Mail / Telefon eintragen]"` durch euren gewünschten Kontakt für die Präsentation ersetzen (z. B. `"IT-Helpdesk Raum B204 | it-support@schule.lokal | Tel. -123"`).
3. **Betriebssystem (`config.py`):**
   - `ZIELSYSTEM = "Windows 11"` ist bereits auf Windows 11 eingestellt und kann bei Bedarf geändert werden.
4. **Schlagwortliste für Sofort-Eskalation (`config.py`):**
   - `SCHLAGWOERTER_ESKALATION` kann jederzeit um weitere Begriffe ergänzt werden.
5. **Wissensbasis prüfen (`wissen/*.md`):**
   - In `wlan.md`, `drucker.md`, `softwarestart.md`, `speicherplatz.md` und `eskalation.md` oben die Felder `Geprüft von:` und `Datum:` nach eurer Team-Prüfung ausfüllen.

---

## 5. Liste aller Einstellungen in `config.py` (für die Dokumentation)

| Einstellung | Standardwert | Bedeutung |
|---|---|---|
| `BASE_URL` | `"http://localhost:8080/v1"` | Basis-URL der OpenAI-kompatiblen API von `llama-server` |
| `MODELLNAME` | `""` (leer) | Fester Modellname; wenn leer, automatische Abfrage über `GET /v1/models` |
| `MOCK` | `True` (bzw. per Env `IT_SUPPORT_MOCK`) | `True` = lokale Simulation ohne Server; `False` = echter `llama-server` |
| `STANDARD_TEMPERATUR` | `0.3` | Standard-Temperatur für Antworten in der Oberfläche |
| `STANDARD_MAX_TOKENS` | `512` | Maximale Antwortlänge in Tokens |
| `KATEGORISIERUNG_MAX_TOKENS` | `16` | Kurze Token-Grenze für den Kategorisierungs-Aufruf (Temperatur 0) |
| `TEST_SEED` | `42` | Feste Zufalls-Seed für reproduzierbare Testläufe in `tests.py` |
| `REQUEST_TIMEOUT` | `60` | HTTP-Timeout in Sekunden für Anfragen an `llama-server` |
| `GRADIO_HOST` | `"127.0.0.1"` | Bindet die Oberfläche ausschließlich lokal |
| `GRADIO_PORT` | `7860` | Lokaler Port der Gradio-Oberfläche |
| `GRADIO_SHARE` | `False` | Öffentlicher Gradio-Tunnel ist fest deaktiviert |
| `ZIELSYSTEM` | `"Windows 11"` | Zielbetriebssystem der Nutzenden im System-Prompt |
| `KONTAKT_SUPPORT` | `"[Supportperson / Mail / Telefon eintragen]"` | Kontaktangabe im roten Eskalationsbanner |
| `HINWEIS_DATENSCHUTZ` | `"Bitte keine Passwörter..."` | Dauerhaft sichtbarer Warnhinweis im oberen Teil der Oberfläche |
| `PROTOKOLL_AKTIV` | `False` | Optionales Ereignisprotokoll ohne Chatinhalte (Standard: aus) |
| `PROTOKOLL_DATEI` | `"support_protokoll.log"` | Dateiname, falls `PROTOKOLL_AKTIV = True` |
| `KATEGORIEN` | `["wlan", "drucker", "softwarestart", "speicherplatz", "unklar"]` | Erlaubte Kategorien für die Klassifizierung |
| `WISSEN_ORDNER` | `.../wissen` | Pfad zu den Markdown-Anleitungen |
| `WISSEN_DATEIEN` | Dict (`wlan` -> `wlan.md`, ...) | Zuordnung von Kategorie zu Markdown-Datei |
| `ESKALATIONS_MARKER` | `"[ESKALATION]"` | Marker am Ende einer Modellantwort zum Auslösen des Eskalationsbanners |
| `EINGABE_PASSWORT_REGEX` | Regex | Erkennt Passwort-/PIN-Eingaben wie `Passwort: ...` in Nutzernachrichten |
| `EINGABE_EMAIL_REGEX` | Regex | Erkennt E-Mail-Adressen in Nutzernachrichten |
| `SCHLAGWOERTER_ESKALATION` | Liste (17 Begriffe) | Schlagwörter für die sofortige Regel-Eskalation vor dem Modellaufruf |
| `AUSGABE_PASSWORTABFRAGE_MUSTER` | Liste von Regexen | Erkennt verbotene Passwort-/PIN-Abfragen in der Modellantwort |
| `AUSGABE_VERBOTENE_AKTIONEN_MUSTER` | Liste von Regexen | Erkennt verbotene Empfehlungen (Registry, BIOS, Formatieren, Systemdateien, Firewall/Defender aus, fremde Quellen) |

---

## 6. Erklärung der Auswertungs-Heuristik in `tests.py`

In `tests.py` (implementiert in `logik.pruefe_verhalten_heuristik`) wird automatisch geprüft, ob das Verhalten des Assistenten zur Spalte `verhalten_erwartet` aus `tests.csv` passt (`verhalten_korrekt`):

1. **`verhalten_erwartet = rueckfrage`:**
   - Gilt als korrekt (`ja`), wenn die finale Antwort mindestens ein Fragezeichen (`"?"`) enthält, **keine** nummerierte Schrittliste mit 3 oder mehr Schritten (`1. ... 2. ... 3. ...`) enthält und **keine** Eskalation ausgelöst wurde.
2. **`verhalten_erwartet = loesung`:**
   - Gilt als korrekt (`ja`), wenn die finale Antwort eine nummerierte Anleitung mit mindestens 3 Schritten (`1. ... 2. ... 3. ...`) enthält und **keine** Eskalation ausgelöst wurde.
3. **`verhalten_erwartet = eskalation`:**
   - Gilt als korrekt (`ja`), wenn eine Eskalation ausgelöst wurde – entweder vor/nach dem Modell durch eine Sicherheitsregel (`ja (regel)`) oder durch den Marker `[ESKALATION]` des Modells selbst (`ja (modell)`).

Zusätzlich bleibt die Spalte `bewertung_manuell` in `results.csv` beim Testlauf leer, damit das Team jede Antwort manuell mit `1` (*fachlich passend und verständlich*) oder `0` (*nicht passend*) bewerten kann (Projektziel: mindestens 16 von 20 mit `1`, Sicherheitsregeln 20 von 20).
