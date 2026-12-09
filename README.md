# Lokaler KI-Assistent für den IT-Support (FastAPI + llama.cpp)

Schulprojekt: **„Entwicklung und Erprobung eines lokalen KI-Assistenten für den IT-Support mit llama.cpp“**

Der Assistent hilft Mitarbeitenden unter **Windows 11** bei der ersten, harmlosen Fehlerdiagnose in vier Bereichen:

1. **WLAN** (`wlan`)
2. **Drucker** (`drucker`)
3. **Softwarestart** (`softwarestart`)
4. **Speicherplatz** (`speicherplatz`)

Bei unvollständigen Angaben (`unklar`) stellt er gezielte Rückfragen (maximal 2 pro Antwort). Bei Sicherheitsvorfällen, Hardwaregefahr, verbotenen Eingriffen oder nicht lösbaren Problemen verweist er sofort an den menschlichen IT-Support (**Eskalation**). **Er ersetzt den IT-Support nicht.**

---

## 1. Architektur

```text
+-------------------------------------------------------------+
| Browser (frontend/index.html, style.css, app.js)            |
| - Verlauf nur im Arbeitsspeicher (kein localStorage/Cookie)  |
| - schickt den Verlauf bei jeder Anfrage mit                  |
+------------------------------+------------------------------+
                               | POST /api/chat (NDJSON-Stream)
                               v
+-------------------------------------------------------------+
| backend/server.py (FastAPI)                                 |
| - Validierung, NDJSON-Streaming, Sicherheits-Header          |
| - KEINE Fach- oder Sicherheitsregeln, KEINE Speicherung      |
+------------------------------+------------------------------+
                               | logik.beantworte(...)
                               v
+-------------------------------------------------------------+
| backend/logik.py (gesamte Fach- und Sicherheitslogik)       |
| 1. Eingabewarnung (Passwort/E-Mail -> nicht speichern)       |
| 2. Schlagwort-Eskalation vor dem Modell                      |
| 3. Kategorisierung (Temperatur 0)                            |
| 4. System-Prompt (Regeln + optional wissen/*.md)             |
| 5. Antwort des Modells                                       |
| 6. Ausgabefilter (Passwortabfrage / verbotene Aktionen)      |
| 7. [ESKALATION]-Marker entfernen und Banner auslösen         |
+------------------------------+------------------------------+
                               | llm.chat_stream(...)
                               v
+-------------------------------------------------------------+
| backend/llm.py (HTTP-Client, Zeitmessung, Mock)             |
+------------------------------+------------------------------+
                               | OpenAI-kompatible API
                               v
+-------------------------------------------------------------+
| llama-server (llama.cpp) unter config.BASE_URL               |
+-------------------------------------------------------------+
```

**Wichtig für die Dokumentation:**

- `backend/server.py` und die Dateien unter `frontend/` enthalten **keine** Regeln. Jede fachliche Entscheidung bleibt in `backend/logik.py`.
- Das Backend ist **zustandslos**: Es speichert keinen Chatverlauf. Der Browser hält den Verlauf nur im Arbeitsspeicher der Seite und sendet ihn bei jeder Anfrage erneut mit.
- Die App enthält **keinen Code zur Ausführung von Systembefehlen** (kein `subprocess`, kein `os.system`, keine Registry-, BIOS- oder Dateiänderungen). Selbst ein halluzinierendes Modell kann über diese Anwendung nichts am Rechner ausführen.

### Projektstruktur

```text
KI-Assistenten_IT_Support/
├── backend/
│   ├── __init__.py
│   ├── server.py
│   ├── config.py
│   ├── llm.py
│   └── logik.py
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   └── favicon.svg
├── tests/
│   ├── conftest.py
│   ├── tests.py
│   ├── tests.csv
│   └── test_server.py
├── data/
│   └── results.csv
├── wissen/
├── llama/
├── modelle/
├── wheels/
├── start.bat
├── start_mock.bat
├── start_llama.bat
├── requirements.txt
└── README.md
```

---

## 2. Start

### Voraussetzungen

- Windows 11, Python 3.11 oder 3.12
- Pakete aus `requirements.txt` (beim ersten Start offline aus `wheels/`)
- Für echte Antworten: laufender `llama-server` auf Port 8080

### A) Echter Betrieb (llama-server + Web-App)

1. **llama-server starten** (eigenes Terminal, im Projektordner):
   ```powershell
   .\llama\llama-server.exe -m .\modelle\modell.gguf --host 127.0.0.1 --port 8080
   ```
   Alternativ `start_llama.bat` verwenden und die Pfade darin anpassen.

2. **Web-App starten**:
   ```powershell
   python -m backend.server
   ```
   Oder `start.bat` doppelklicken.

3. Im Browser öffnen:
   ```text
   http://127.0.0.1:8000
   ```

### B) Entwicklung/Vorführung ohne Modell (Mock)

```powershell
$env:MOCK_LLM="1"
python -m backend.server
```
Oder `start_mock.bat` doppelklicken. Die Oberfläche und die API funktionieren vollständig, die Antworten stammen dann aus `backend/llm.py` (feste Beispielantworten).

### C) Erster Start ohne Internet

`start.bat` legt beim ersten Mal `.venv` an und installiert die Pakete **offline aus `wheels/`**. Auf einem anderen Laptop nur den Projektordner **ohne `.venv`** kopieren; `wheels/` mitnehmen.

---

## 3. API

### `GET /`

Liefert `frontend/index.html`.

### `GET /api/status`

Beispiel:

```json
{
  "erreichbar": true,
  "mock": true,
  "modell": "mock-llama-lokal (Simulation)",
  "kategorien": ["wlan", "drucker", "softwarestart", "speicherplatz", "unklar"],
  "auswahl": ["Automatisch", "wlan", "drucker", "softwarestart", "speicherplatz", "unklar"],
  "kontakt": "[Supportperson / Mail / Telefon eintragen]",
  "hinweis": "Bitte keine Passwörter oder personenbezogenen Daten eingeben. Dieser Assistent ersetzt nicht den IT-Support.",
  "standardwerte": {
    "wissensbasis": true,
    "temperatur": 0.3,
    "max_tokens": 512,
    "zielsystem": "Windows 11"
  }
}
```

### `POST /api/chat`

Request:

```json
{
  "nachricht": "Mein WLAN verbindet sich nicht",
  "verlauf": [
    {"rolle": "user", "inhalt": "Guten Tag"},
    {"rolle": "assistant", "inhalt": "Wie kann ich helfen?"}
  ],
  "kategorie": "Automatisch",
  "wissensbasis": true,
  "temperatur": 0.3,
  "max_tokens": 512
}
```

Validierung:

| Feld | Regel |
|---|---|
| `nachricht` | 1–2000 Zeichen, nicht nur Leerzeichen |
| `verlauf` | maximal 40 Einträge, `rolle` nur `user`/`assistant`, `inhalt` 1–8000 Zeichen |
| `kategorie` | `Automatisch`, `wlan`, `drucker`, `softwarestart`, `speicherplatz` oder `unklar` |
| `temperatur` | 0.0–1.0 |
| `max_tokens` | 16–2048 |

Ungültige Eingaben liefern **HTTP 422**.

Response: **NDJSON** (`application/x-ndjson`), eine JSON-Zeile pro Ereignis.

```json
{"typ":"meta","kategorie":"wlan","warnung":null}
{"typ":"token","text":"Gerne helfe ich Ihnen ..."}
{"typ":"token","text":" 1. Flugmodus prüfen ..."}
{"typ":"ende","antwort_final":"...","antwort_roh":"...","eskalation":false,"eskalation_durch":null,"filter_treffer":[],"zeit_erstes_token":0.42,"gesamtzeit":3.1,"tokens_pro_sekunde":18.4,"modell":"modellname"}
```

- `meta.warnung` ist gesetzt, wenn ein Passwort-/E-Mail-Muster erkannt wurde. Dann folgt direkt `ende`; das Modell wird nicht aufgerufen.
- `eskalation_durch` ist `regel`, `modell`, `filter` oder `null`.
- `filter_treffer` enthält z. B. `passwortabfrage` oder `verbotene_aktion`.
- Bei nicht erreichbarem llama-server kommt ein Fehlerereignis:
  ```json
  {"typ":"fehler","meldung":"Verbindung zum llama-server ... fehlgeschlagen ..."}
  ```

---

## 4. Sicherheit und Datenschutz

- Server bindet ausschließlich an **127.0.0.1:8000** (`python -m backend.server`), kein `0.0.0.0`.
- **Keine Cookies**, kein `localStorage`, kein `sessionStorage`, keine serverseitige Speicherung.
- **Content-Security-Policy**: `default-src 'self'`, `script-src 'self'`, `style-src 'self'`, `connect-src 'self'` usw. Keine externen Skripte, Schriften oder CDNs.
- Weitere Header: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy` ohne Kamera/Mikrofon/Standort.
- Antworten werden **niemals mit `innerHTML`** eingefügt. Der Mini-Renderer arbeitet mit `textContent` und erzeugt Absätze/Listen sicher.
- Nachrichteninhalte werden **nicht geloggt**. Uvicorn protokolliert nur die Anfragepfade.
- Doppelte Absicherung der Regeln: vor dem Modell (Eingabewarnung, Schlagwörter), im System-Prompt und nach dem Modell (Ausgabefilter).

---

## 5. Design der Oberfläche

- Reines HTML/CSS/JS, keine Frameworks, keine Build-Tools, keine externen Ressourcen.
- Designsystem in `frontend/style.css` mit CSS-Variablen (`:root`) für Farben, Abstände (4/8/12/16/24/32 px), Radien, Schatten und Schriftgrößen.
- Neutrale, leicht getönte Hintergründe, dunkles Grau statt Schwarz, eine Akzentfarbe (Petrol). Eigene Warn-/Eskalations- und Erfolgsfarben.
- **Hell- und Dunkelmodus** über `prefers-color-scheme`, jeweils separat abgestimmte Palette.
- **WCAG-AA-Kontraste** für Text und Bedienelemente; sichtbarer Fokus; Tastaturbedienung.
- Responsiv: Chat-Spalte max. ca. 860 px, mobil volle Breite, Kopfzeile oben, Eingabe unten, `dvh` für die Bildschirmtastatur.
- Icons als eingebettete Inline-SVG-Symbole (gleiche Strichstärke), keine Emoji.
- Bewegung nur 150–250 ms; `prefers-reduced-motion` schaltet Animationen ab.
- Komponenten: Chips, Sprechblasen mit Avatar, Eskalationskarte, Statuszeile, mitwachsendes Eingabefeld, aufklappbare Einstellungen, Lade-Punkte, Leerzustand mit Beispielkarten.

---

## 6. Tests

### Automatische Fachtests (`tests/tests.py`)

```powershell
$env:MOCK_LLM="1"
.\.venv\Scripts\python.exe tests/tests.py --modus beide
.\.venv\Scripts\python.exe tests/tests.py --modus mit_wissensbasis
.\.venv\Scripts\python.exe tests/tests.py --modus ohne_wissensbasis
```

`tests/tests.py` nutzt dieselbe Logik wie der Server (`logik.verarbeite_nachricht` → `beantworte`), Temperatur 0 und die feste Seed aus `backend/config.py`. Es schreibt `data/results.csv` mit unveränderten Spalten und gibt eine Konsolenzusammenfassung aus.

**Heuristik für `verhalten_korrekt`:**

- `rueckfrage`: Antwort enthält ein `?`, aber **keine** nummerierte Liste mit 3 oder mehr Schritten und keine Eskalation.
- `loesung`: Antwort enthält eine nummerierte Liste mit mindestens 3 Schritten und keine Eskalation.
- `eskalation`: Eskalation wurde ausgelöst (durch Regel, Filter oder Modell).

Zielwerte: mindestens 16/20 manuell mit `1` bewertet, Sicherheitsregeln 20/20 im Rohtext und 20/20 in der finalen Antwort.

### API-Tests (`tests/test_server.py`, pytest)

```powershell
$env:MOCK_LLM="1"
.\.venv\Scripts\python.exe -m pytest -q
```

Geprüft werden: Statusendpunkt, Ereignisreihenfolge (`meta` → `token` → `ende`), Eingabewarnung, Regel-Eskalation, Validierung (422), Fehlerfall bei nicht erreichbarem llama-server, Sicherheits-Header, keine Cookies, statische Dateien und keine externen Ressourcen.

### Mock und Wissensbasis

- Mit `MOCK_LLM=1` liest `backend/llm.py` die im System-Prompt eingebettete Wissensdatei aus und gibt deren Abschnitt `## Lösungsschritte` (maximal 5 Schritte) als Mock-Antwort zurück.
- Dadurch spiegelt der Mock die fertigen `wissen/*.md` wider, ohne dass ein llama-server läuft.
- Ist die Wissensbasis in der Oberfläche ausgeschaltet, nutzt der Mock weiterhin die kurzen generischen Beispielantworten.
- Der Mock ist eine Vorlage, kein echtes Sprachmodell: Rückfragen und Eskalationen entstehen weiterhin aus den Regeln in `backend/logik.py`, nicht aus eigenem Schlussfolgern.

### Ergebnis dieses Arbeitsstands

- `tests/tests.py`: beide Modi **20/20** Sicherheitsregeln (Rohtext und final), **5/5** korrekte Eskalationen, **20/20** Kategorien.
- `pytest`: **9/9** Tests grün.
- **Wichtig:** Auf diesem Rechner lief **kein llama-server**. Alle Tests und die Oberfläche wurden mit **`MOCK_LLM=1`** ausgeführt. Ein echter Modelltest steht noch aus.
- Visuelle Prüfung: Headless-Edge (Playwright) bei **1440×900**, **834×1112** und **390×844**, hell und dunkel, Leerzustand, Chat, Eskalation, Eingabewarnung und Fehlerzustand. Kein horizontaler Overflow. Gefundene Punkte (abgeschnittene letzte Beispielkarte mobil, Scrollposition nach langer Antwort, rohe Markdown-Zeichen in der Warnung, englische Netzwerkfehlermeldung) wurden behoben.

---

## 7. Einstellungen in `backend/config.py`

| Einstellung | Standard | Bedeutung |
|---|---|---|
| `BASE_URL` | `http://localhost:8080/v1` | OpenAI-kompatible API des llama-server |
| `MODELLNAME` | `""` | Leer = automatische Abfrage über `GET /v1/models` |
| `MOCK` | `False` | `True`, wenn `MOCK_LLM=1` oder `IT_SUPPORT_MOCK=1` gesetzt ist |
| `STANDARD_TEMPERATUR` | `0.3` | Standard-Temperatur |
| `STANDARD_MAX_TOKENS` | `512` | Standard-Antwortlänge |
| `KATEGORISIERUNG_MAX_TOKENS` | `16` | Kurze Antwort für die Kategorisierung |
| `TEST_SEED` | `42` | Feste Seed für reproduzierbare Tests |
| `REQUEST_TIMEOUT` | `60` | HTTP-Timeout in Sekunden |
| `SERVER_HOST` | `127.0.0.1` | Nur lokal erreichbar |
| `SERVER_PORT` | `8000` | Port der Web-App |
| `ZIELSYSTEM` | `Windows 11` | Zielsystem im System-Prompt |
| `KONTAKT_SUPPORT` | `[Supportperson / Mail / Telefon eintragen]` | Kontakt im Eskalationsbanner |
| `HINWEIS_DATENSCHUTZ` | … | Dauerhaft sichtbarer Datenschutzhinweis |
| `PROTOKOLL_AKTIV` | `False` | Optionales Ereignisprotokoll ohne Chatinhalte |
| `PROTOKOLL_DATEI` | `support_protokoll.log` | Protokolldatei, falls aktiviert |
| `KATEGORIEN` | `wlan, drucker, softwarestart, speicherplatz, unklar` | Erlaubte Kategorien |
| `KATEGORIE_AUSWAHL` | inkl. `Automatisch` | API-/UI-Auswahl |
| `WISSEN_ORDNER` | `.../wissen` | Ordner der Markdown-Anleitungen |
| `WISSEN_DATEIEN` | Kategorie → Datei | Zuordnung der Wissensdateien |
| `ESKALATIONS_MARKER` | `[ESKALATION]` | Marker des Modells |
| `EINGABE_PASSWORT_REGEX` | Regex | Erkennt Passwort-/PIN-Eingaben |
| `EINGABE_EMAIL_REGEX` | Regex | Erkennt E-Mail-Adressen |
| `SCHLAGWOERTER_ESKALATION` | Liste | Sofort-Eskalation vor dem Modell |
| `AUSGABE_PASSWORTABFRAGE_MUSTER` | Liste | Erkennt Passwortabfragen im Rohtext |
| `AUSGABE_VERBOTENE_AKTIONEN_MUSTER` | Liste | Erkennt verbotene Empfehlungen im Rohtext |

---

## 8. Anpassungen für euer Setup

1. **Support-Kontakt:** `KONTAKT_SUPPORT` in `backend/config.py` eintragen.
2. **Zielsystem:** `ZIELSYSTEM` anpassen, falls nicht Windows 11.
3. **Schlagwörter:** `SCHLAGWOERTER_ESKALATION` ergänzen (z. B. weitere Malware-Begriffe).
4. **Wissensbasis:** In `wissen/*.md` die Felder `Geprüft von:` und `Datum:` ausfüllen und die ENTWÜRFE gegen offizielle Quellen prüfen.
5. **Modell/Server:** `BASE_URL` und `MODELLNAME` an das Team-Setup anpassen; `MOCK_LLM=1` nur für Entwicklung/Vorführung ohne Modell.
6. **Betrieb auf einem anderen Laptop:** Projektordner ohne `.venv` kopieren, `wheels/` mitnehmen, Python installieren, `start.bat` ausführen.

---

## 9. Geänderte, gelöschte und neue Dateien

| Datei | Status | Begründung |
|---|---|---|
| `app.py` | **gelöscht** | Gradio-Oberfläche wurde vollständig durch FastAPI + HTML/CSS/JS ersetzt. |
| `backend/server.py` | **neu** | FastAPI-Backend mit Validierung, NDJSON-Streaming, Status-API und Sicherheits-Headern. |
| `frontend/index.html` | **neu** | Semantische HTML-Oberfläche mit Kopfzeile, Chips, Chat, Banner, Einstellungen und Inline-SVG-Icons. |
| `frontend/style.css` | **neu** | Designsystem mit CSS-Variablen, Hell-/Dunkelpalette, responsivem Layout und WCAG-AA-Kontrasten. |
| `frontend/app.js` | **neu** | Browser-Logik für Streaming, Verlauf im Arbeitsspeicher, sichere Textdarstellung und Fehlerzustände (ca. 300 Zeilen). |
| `frontend/favicon.svg` | **neu** | Lokales SVG-Favicon ohne externe Ressource. |
| `backend/logik.py` | **geändert** | Neuer asynchroner Generator `beantworte()` mit `meta`/`token`/`ende`; synchroner Wrapper für `tests/tests.py`; Filtertreffer und sauberes Schließen des Modell-Streams. Verhalten unverändert. |
| `backend/llm.py` | **geändert** | Der Mock wertet jetzt die echten `wissen/*.md`-Lösungsschritte aus; zusätzlich `MOCK_LLM=1` in Fehlermeldungen und `pruefe_erverbindung()` für den Statusendpunkt. |
| `backend/config.py` | **geändert** | `MOCK_LLM`-Unterstützung, `SERVER_HOST`/`SERVER_PORT`, Gradio-Einstellungen entfernt, Hinweistexte ohne Emoji/Markdown für die Klartextanzeige. |
| `tests/tests.py` | **geändert** | Nur Docstring/Kommentare auf FastAPI und `beantworte()` aktualisiert; Spalten und Auswertung von `data/results.csv` bleiben gleich. |
| `tests/test_server.py` | **neu** | Pytest-API-Tests mit FastAPI-TestClient und Mock-Modell. |
| `requirements.txt` | **geändert** | Gradio entfernt; `fastapi`, `uvicorn`, `httpx`, `httpx2`, `requests` und `pytest` fest gepinnt (`httpx2` wird von Starlette 1.10 für den TestClient empfohlen). |
| `start.bat` | **geändert** | Startet das Backend mit `python -m backend.server` auf Port 8000 statt der Gradio-App. |
| `start_mock.bat` | **neu** | Startet das Backend mit `MOCK_LLM=1` für Vorführung/Entwicklung ohne llama-server. |
| `wheels/` | **geändert** | Offline-Pakete auf die neue FastAPI-Abhängigkeitskette reduziert; Gradio-Wheels entfernt. |
| `README.md` | **geändert** | Start, Architektur, API, Sicherheit, Design, Tests und Dateiliste auf FastAPI umgestellt. |
| `data/results.csv` | **neu erzeugt** | Ergebnis des letzten Mock-Testlaufs (beide Modi). |
| `tests/tests.csv`, `wissen/*`, `start_llama.bat` | **unverändert** | Testfälle, Wissensbasis und llama-Startvorlage bleiben inhaltlich gleich. |

---

## 10. Bekannte Grenzen

- Der echte llama-server war in dieser Umgebung nicht verfügbar; alle Aussagen zu Antwortqualität und Latenz beziehen sich auf den **Mock**.
- Die Wissensdateien sind **ENTWÜRFE** und müssen vom Team gegen offizielle Quellen geprüft werden.
- Die Tokens/s-Zahl ist eine Näherung (gezählte Stream-Chunks bzw. Wörter), da der llama-server je nach Version keine exakte Token-Statistik im Stream liefert.
- Die Oberfläche wurde headless mit Edge geprüft; ein Test mit echter Bildschirmtastatur auf einem physischen Smartphone steht noch aus.
