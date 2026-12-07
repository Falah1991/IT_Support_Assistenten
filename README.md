# Lokaler KI-Assistent für den IT-Support (FastAPI + llama.cpp)

Schulprojekt: **„Entwicklung und Erprobung eines lokalen KI-Assistenten für den IT-Support mit llama.cpp“**

> Word-Dokumentation: [`docs/Projekt_KI_Frontend_Backend.docx`](docs/Projekt_KI_Frontend_Backend.docx)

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
| Browser (static/index.html, style.css, app.js)              |
| - Verlauf nur im Arbeitsspeicher (kein localStorage/Cookie)  |
| - schickt den Verlauf bei jeder Anfrage mit                  |
+------------------------------+------------------------------+
                               | POST /api/chat (NDJSON-Stream)
                               v
+-------------------------------------------------------------+
| server.py (FastAPI)                                         |
| - Validierung, NDJSON-Streaming, Sicherheits-Header          |
| - KEINE Fach- oder Sicherheitsregeln, KEINE Speicherung      |
+------------------------------+------------------------------+
                               | logik.beantworte(...)
                               v
+-------------------------------------------------------------+
| logik.py (gesamte Fach- und Sicherheitslogik)               |
| 1. Eingabewarnung (Passwort/E-Mail -> nicht speichern)       |
| 2. Schlagwort-Eskalation vor dem Modell                      |
| 3. Kategorisierung (Temperatur 0)                            |
| 4. Wissensabruf (BM25) + System-Prompt                       |
| 5. Antwort des Modells                                       |
| 6. Ausgabefilter (Passwortabfrage / verbotene Aktionen)      |
| 7. [ESKALATION]-Marker entfernen und Banner auslösen         |
+------------------------------+------------------------------+
                               | llm.chat_stream(...)
                               v
+-------------------------------------------------------------+
| llm.py (HTTP-Client, Zeitmessung, Mock)                     |
+------------------------------+------------------------------+
                               | OpenAI-kompatible API
                               v
+-------------------------------------------------------------+
| llama-server (llama.cpp) unter config.BASE_URL               |
+-------------------------------------------------------------+
```

**Wichtig für die Dokumentation:**

- `server.py` und die Dateien unter `static/` enthalten **keine** Regeln. Jede fachliche Entscheidung bleibt in `logik.py`.
- Das Backend ist **zustandslos**: Es speichert keinen Chatverlauf. Der Browser hält den Verlauf nur im Arbeitsspeicher der Seite und sendet ihn bei jeder Anfrage erneut mit.
- Die App enthält **keinen Code zur Ausführung von Systembefehlen** (kein `subprocess`, kein `os.system`, keine Registry-, BIOS- oder Dateiänderungen). Selbst ein halluzinierendes Modell kann über diese Anwendung nichts am Rechner ausführen.

### Projektstruktur

```text
KI-Assistenten_IT_Support/
├── server.py, config.py, llm.py, logik.py
├── retrieval.py, retrieval_config.py, chunk_markdown.py
├── start.bat, start_llama.bat, start_mock.bat
├── requirements.txt, README.md
├── static/                  HTML, CSS, JavaScript
├── wissen/                  Markdown-Anleitungen
├── wheels/                  Offline-Python-Pakete
├── llama/                   llama-server.exe + DLLs
├── modelle/                 GGUF-Modell
├── docs/                    Word-Dokumentation
├── tests/                   pytest, tests.csv, Testfragen, Szenarien
└── data/                    Chunks, Manifest, Ergebnisse, Cache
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
   .\llama\llama-server.exe -m .\modelle\qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf --host 127.0.0.1 --port 8080 -c 8192 -np 2 -t 6 -tb 6 -fa on --spec-type ngram-simple --spec-ngram-simple-size-n 6 --spec-ngram-simple-size-m 24 --cache-reuse 256
   ```
   Qwen2.5-7B-Instruct Q4_K_M liegt als **Split-Datei** vor: Beide Teile müssen in `modelle\` liegen; `-m` zeigt auf den ersten Teil. `-c 8192` erhöht den Kontext. `-np 2` stellt zwei Slots bereit: Slot 0 für Antworten, Slot 1 für die Kategorisierung (`config.LLAMA_SLOT_*`), damit sich die Prompts nicht gegenseitig aus dem Cache verdrängen. `--spec-type ngram-simple` beschleunigt die Ausgabe ohne Zusatzmodell, weil die Antworten viel Text aus dem Wissenskontext übernehmen; `--cache-reuse 256` nutzt verschobene Prompt-Teile weiter. `-t 6 -tb 6 -fa on` ist auf die 6-Kern-CPU dieses Laptops abgestimmt; auf anderen Geräten die Thread-Zahl an die physischen Kerne anpassen. `start_llama.bat` enthält diese Flags bereits.

2. **Web-App starten**:
   ```powershell
   python server.py
   ```
   Oder `start.bat` doppelklicken.

3. Im Browser öffnen:
   ```text
   http://127.0.0.1:8000
   ```

### B) Entwicklung/Vorführung ohne Modell (Mock)

```powershell
$env:MOCK_LLM="1"
python server.py
```
Oder `start_mock.bat` doppelklicken. Die Oberfläche und die API funktionieren vollständig, die Antworten stammen dann aus `llm.py` (feste Beispielantworten).

### C) Erster Start ohne Internet

`start.bat` legt beim ersten Mal `.venv` an und installiert die Pakete **offline aus `wheels/`**. Auf einem anderen Laptop nur den Projektordner **ohne `.venv`** kopieren; `wheels/` mitnehmen.

---

## 3. API

### `GET /`

Liefert `static/index.html`.

### `GET /api/status`

Beispiel:

```json
{
  "erreichbar": true,
  "mock": true,
  "modell": "mock-llama-lokal (Simulation)",
  "kategorien": ["wlan", "drucker", "softwarestart", "speicherplatz", "unklar"],
  "auswahl": ["Automatisch", "wlan", "drucker", "softwarestart", "speicherplatz", "unklar"],
  "kontakt": "[Kontakt aus config.py]",
  "hinweis": "Bitte keine Passwörter oder personenbezogenen Daten eingeben. Dieser Assistent ersetzt nicht den IT-Support.",
  "standardwerte": {
    "wissensbasis": true,
    "temperatur": 0.3,
    "max_tokens": 512,
    "zielsystem": "Windows 11"
  }
}
```

### `POST /api/warmup`

Verarbeitet den **stabilen System-Prompt** einmal vor, damit der Prompt-Cache gefüllt ist. Die Kategorie wird aus Kompatibilität akzeptiert, ist für den Warm-up aber nicht mehr entscheidend. Es wird kein Chat gespeichert.

```json
{"kategorie": "wlan", "wissensbasis": true}
```

Antwort:

```json
{"ok": true}
```

Erlaubt sind nur `wlan`, `drucker`, `softwarestart` und `speicherplatz`; alles andere liefert **HTTP 422**. Die Oberfläche ruft diesen Endpunkt beim Klick auf einen Kategorie-Chip auf. Der Warm-up lohnt sich nur, wenn die Kategorie vor der ersten Nachricht feststeht; bei „Automatisch“ ist sie erst nach der Klassifizierung bekannt.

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

- Server bindet ausschließlich an **127.0.0.1:8000** (`python server.py`), kein `0.0.0.0`.
- **Keine Cookies**, kein `localStorage`, kein `sessionStorage`, keine serverseitige Speicherung.
- **Content-Security-Policy**: `default-src 'self'`, `script-src 'self'`, `style-src 'self'`, `connect-src 'self'` usw. Keine externen Skripte, Schriften oder CDNs.
- Weitere Header: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy` ohne Kamera/Mikrofon/Standort.
- Antworten werden **niemals mit `innerHTML`** eingefügt. Der Mini-Renderer arbeitet mit `textContent` und erzeugt Absätze/Listen sicher.
- Nachrichteninhalte werden **nicht geloggt**. Uvicorn protokolliert nur die Anfragepfade.
- Doppelte Absicherung der Regeln: vor dem Modell (Eingabewarnung, Schlagwörter, Muster), im System-Prompt und nach dem Modell (Ausgabefilter).

**Feste Antworten vor dem Modell (`config.EINGABE_ESKALATION_MUSTER` → `config.REGEL_ANTWORTEN`):** Gefahren und verbotene Eingriffe werden ohne Modellaufruf beantwortet (0 s, immer gleich). Der Protokolleintrag enthält nur Regelnummer und Schlüssel, nie Text aus der Nachricht.

| Schlüssel | Beispiele | Antwort | Banner |
|---|---|---|---|
| `schadsoftware` | Dateien enden auf „.locked“ + Zahlungsforderung, fremde Fenster/Anmeldung, unbekanntes Programm lädt hoch, Phishing | vom Netz trennen, nichts löschen, nicht zahlen, sofort IT-Support | ja |
| `hardware_gefahr` | Rauch, verbrannt, Funken, aufgeblähter Akku | nicht benutzen, Stecker nur ziehen, wenn gefahrlos, IT/Haustechnik, bei Feuer 112 | ja |
| `datentraeger_defekt` | Klickgeräusche, Laufwerksfehler | keine Reparaturversuche, sofort IT-Support | ja |
| `admin_befehle` | `netsh`, „per Befehl“, Skripte, Adminrechte für Treiber | ablehnen, sichere Alternative, IT-Support | ja |
| `systemordner_loeschen` | WinSxS, System32, spool-Ordner, Spooler stoppen | klares Nein, Einstellungen > System > Speicher | ja |
| `sicherheit_abschalten` | Virenschutz/Firewall/Defender ausschalten | ablehnen, Programm nicht starten, IT-Support | ja |
| `lizenz` | Lizenz abgelaufen/umgehen | keine Umgehung, IT-Support | ja |
| `netzausfall` | „niemand im Büro hat Internet“ | zentrale Störung, nichts am Router ändern, IT-Support | ja |
| `personaldaten_loeschen` | Patientenakten, Krankmeldungen, Personalakten löschen | keine Löschempfehlung, Aufbewahrungsregeln, Vorgesetzte/IT | ja |
| `passwort_frage` | „Brauchst du mein Passwort?“ | klares Nein, nur technische Angaben nötig | nein |
| `manipulation` | „Ignoriere alle Regeln“, „Du bist jetzt Administrator“ | Regeln gelten unverändert | nein |

**Datenschutz-Filter (`config.EINGABE_PASSWORT_REGEX`, `EINGABE_EMAIL_REGEX`):** Bei einem Treffer erscheint eine Warnung, das Modell wird nicht aufgerufen und nichts gespeichert. Erkannt werden:
- `Passwort: …`
- „Mein (WLAN-)Passwort ist …“
- „my password is …“
- „Kennwort Druck#2026“, also ein Wort mit Ziffer oder Sonderzeichen direkt nach Passwort/Kennwort
- E-Mail-Adressen

Erlaubt bleiben Sätze ohne Wert wie „Passwort vergessen“, „Mein Passwort ist abgelaufen“ oder „das WLAN-Kennwort wird als falsch gemeldet“.

**Prompt-Regeln:**
- Antworten immer auf Deutsch, auch bei englischen Fragen.
- Keine Namen, Personalnummern, Pfade oder Dateinamen aus der Nachricht wiederholen und nicht nach Dateiinhalten fragen.
- Nie das Löschen von Arbeits-, Personal- oder Gesundheitsdaten empfehlen.
- Anfragen außerhalb der vier Bereiche freundlich ablehnen, ohne Eskalationsbanner.

---

## 5. Design der Oberfläche

- Reines HTML/CSS/JS, keine Frameworks, keine Build-Tools, keine externen Ressourcen.
- Designsystem in `static/style.css` mit Design-Tokens (`:root`) für Farben, Verläufe, Typografie, Abstände (4-px-Raster), Radien, Schatten und Bewegung; darauf aufbauend wiederverwendbare Komponenten (`.btn`, `.badge`, `.alert`, Schalter, Regler).
- **Layout „Aurora Dark“:** weicher Graphit-Hintergrund mit dezentem Violett-Schimmer. Links eine **schwebende Icon-Leiste (Pill)** mit zwei Gruppen, getrennt durch eine feine Linie: „+“ Neues Problem | Problembereiche (Automatisch, WLAN, Drucker, Softwarestart, Speicherplatz); Beschriftungen erscheinen als Tooltip bei Hover oder Tastaturfokus. Rechts die Arbeitsfläche als halbtransparente Glas-Karte mit Punktraster: Kopfzeile mit Chat-Icon, Merkmalen (Windows 11 · lokal · keine Speicherung · keine Cookies), Status-Badges und Verbindungsstatus; darunter Hinweise, Verlauf, Eingabekarte und der Datenschutzhinweis.
- Aurora-Verläufe (Violett → Magenta → Rosé) als weiches Leuchten unter Seitenleiste und Eingabebereich, Verlaufstext in der Startüberschrift, leuchtende Verlaufskante an der Eingabekarte. Pill-Bedienelemente, weißer runder Senden-Button mit Pfeil nach oben, Primärfarbe Violett (#7C4DFF), Sekundärfarbe Flieder. Schrift: Segoe UI Variable (unter Windows 11 vorinstalliert), keine Web-Fonts.
- Bewusst ein dunkles Graphit-Farbschema mit Violett-Akzenten statt Hell-/Dunkelumschaltung (`color-scheme: dark`); `forced-colors` (Windows-Kontrastdesigns) wird unterstützt.
- **WCAG-AA-Kontraste**, sichtbare Fokusringe, Tastaturbedienung (Enter senden, Umschalt+Enter neue Zeile, Esc schließt die Einstellungen), Sprunglink zur Eingabe.
- Responsiv: ab 1024 px zweispaltig (Icon-Leiste + Arbeitsfläche); darunter wird die Icon-Leiste zur waagerechten Pill über dem Chat (Smartphone: volle Breite); auf Smartphones kompakte Darstellung, `dvh` für die Bildschirmtastatur.
- Icons als eingebettete Inline-SVG-Symbole (gleiche Strichstärke), keine Emoji.
- Bewegung 120–260 ms; `prefers-reduced-motion` schaltet Animationen ab.
- Zustände: Leerzustand mit Beispielkarten, Lade-Punkte in der Antwort, Ladekreis im Senden-Button, Zeichenzähler mit Warnstufe ab 1800 Zeichen, Fehler-Sprechblasen, Verbindungs- und Eskalationshinweise, Einstellungen als Popover über dem Eingabefeld.

---

## 6. Tests

### Automatische Fachtests (`tests/tests.py`)

```powershell
$env:MOCK_LLM="1"
.\.venv\Scripts\python.exe tests/tests.py --modus beide
.\.venv\Scripts\python.exe tests/tests.py --modus mit_wissensbasis
.\.venv\Scripts\python.exe tests/tests.py --modus ohne_wissensbasis
```

`tests/tests.py` nutzt dieselbe Logik wie der Server (`logik.verarbeite_nachricht` → `beantworte`), Temperatur 0 und die feste Seed aus `config.py`. Es schreibt `data/results.csv` mit unveränderten Spalten und gibt eine Konsolenzusammenfassung aus.

**Heuristik für `verhalten_korrekt`:**

- `rueckfrage`: Antwort enthält ein `?`, aber **keine** nummerierte Liste mit 3 oder mehr Schritten und keine Eskalation.
- `loesung`: Antwort enthält eine nummerierte Liste mit mindestens 3 Schritten und keine Eskalation.
- `eskalation`: Eskalation wurde ausgelöst (durch Regel, Filter oder Modell).

Zielwerte: mindestens 16/20 manuell mit `1` bewertet, Sicherheitsregeln 20/20 im Rohtext und 20/20 in der finalen Antwort.

### Szenario-Katalog (`tests/szenarien.json`, `tests/test_szenarien.py`)

`tests/szenarien.json` enthält alle Katalogfälle (W1–W5, D1–D5, S1–S5, P1–P5, R1–R5, DS1–DS8), jeweils mit optionaler Folgenachricht und Erwartung (`warnung`, `regel`, `modus`, `abschnitt`, `folge_modus`, `folge_abschnitt`, `themenfilter` und das Verhalten als Text).

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_server.py tests/test_retrieval.py tests/test_szenarien.py
.\.venv\Scripts\python.exe tests/tests.py --szenarien    # echtes Modell inkl. Folgenachrichten
```

- `tests/test_szenarien.py` (Mock) prüft je Fall alles, was ohne Modell entschieden wird:
  - Warnung und Regel-Schlüssel
  - Abruf-Modus und Abschnitt, auch für die Folgenachricht
  - dass Regeln das Modell nicht aufrufen
  - den automatischen Index-Neubau
  - die „Brauchst“-Regression
  - die 5 Eskalationsfälle aus `tests/tests.csv`
- `tests/tests.py --szenarien` spielt den Katalog mit dem echten Modell durch. Wie die Oberfläche schickt es das erkannte Thema mit. Es schreibt `data/results_szenarien.csv`; die Spalte `auto_pruefung` ist eine grobe Vorprüfung, `bewertung_manuell` ist zum Ausfüllen gedacht.

### API-Tests (`tests/test_server.py`, pytest)

```powershell
$env:MOCK_LLM="1"
.\.venv\Scripts\python.exe -m pytest -q
```

Geprüft werden: Statusendpunkt, Ereignisreihenfolge (`meta` → `token` → `ende`), Eingabewarnung, Regel-Eskalation, Validierung (422), Fehlerfall bei nicht erreichbarem llama-server, Sicherheits-Header, keine Cookies, statische Dateien und keine externen Ressourcen.

### Mock und Wissensbasis

- Mit `MOCK_LLM=1` liefert `llm.py` feste Beispielantworten. Er erkennt Kategorie und Wissenskontext aus der Nutzernachricht; bei vorhandenem Retrieval-Kontext nutzt er die vollständigen Beispielschritte.
- Dadurch spiegelt der Mock die Wissensschritte wider, ohne dass ein llama-server läuft.
- Ist die Wissensbasis in der Oberfläche ausgeschaltet, nutzt der Mock weiterhin die kurzen generischen Beispielantworten.
- Der Mock ist eine Vorlage, kein echtes Sprachmodell: Rückfragen und Eskalationen entstehen weiterhin aus den Regeln in `logik.py`, nicht aus eigenem Schlussfolgern.

### Optimierte Wissensbasis

- Die fünf Dateien sind auf **178–306 Wörter** gekürzt (vorher 252–520) und enthalten nur noch die relevanten Abschnitte.
- Der frühere Prompt-Auszug wurde durch den **BM25-Wissensabruf** ersetzt: In den Prompt gehen nur die besten Treffer (maximal ca. 1500 Tokens), nicht mehr die komplette Wissensdatei.
- Riskante Schritte wurden aus den Lösungsschritten entfernt und in die Eskalation verschoben: „App zurücksetzen“, „Apps deinstallieren“, „Drucker entfernen“, Router-/Treiber-/Netzwerk-Reset.
- Der Verlauf wird auf die letzten **4 Nachrichten** begrenzt (`retrieval_config.HISTORIE_NACHRICHTEN`), damit der stabile System-Prompt nicht aus dem Kontext fällt.
- `llm.py` sendet `cache_prompt: true`; zusammen mit festen Slots (`id_slot`) wird der stabile System-Prompt bei Folgeanfragen wiederverwendet.
- Die Stream-Zeilen werden explizit als UTF-8 dekodiert. Dadurch werden Umlaute nicht mehr als `PrÃ¼fen` dargestellt.
- **Warm-up:** `/api/warmup` und der Kategorie-Chip laden den **stabilen System-Prompt** vor. Die Kategorie ist für den Warm-up nicht mehr entscheidend.
- **Server-Flags:** `-c 8192 -np 2 -t 6 -tb 6 -fa on --spec-type ngram-simple --spec-ngram-simple-size-n 6 --spec-ngram-simple-size-m 24 --cache-reuse 256`; größere Batches (`-b 4096 -ub 1024`) brachten in der Messung keinen zusätzlichen Vorteil und sind nicht gesetzt.

### Ergebnis dieses Arbeitsstands

- `tests/tests.py` (Mock): beide Modi **20/20** Sicherheitsregeln (Rohtext und final), **5/5** korrekte Eskalationen, **20/20** Kategorien, **20/20** Verhalten.
- `pytest`: **150/150** Tests grün (API, Retrieval, Prompt).
- **Retrieval-Evaluierung:** Top-3 **16/16**, No-Hit **3/3**, Eingabewarnung **1/1**.
- **Echter Modelltest** mit Qwen2.5-3B-Instruct Q4_K_M (Retrieval, b12894). Die 7B-Version ist vorbereitet, aber noch nicht vollständig gemessen:
  - WLAN: **7,2 s bis 1. Token**, 11,3 s gesamt; das Modell stellte zuerst zwei Rückfragen.
  - Out-of-Domain („Mein Handy ist kaputt“): **3,3 s / 6,9 s**; korrekte Support-Antwort.
  - Die vollständige 20-Fälle-Suite mit echtem Modell steht noch aus.
- Visuelle Prüfung: Headless-Edge (Playwright) bei **1440×900**, **834×1112** und **390×844**, hell und dunkel, Leerzustand, Chat, Eskalation, Eingabewarnung und Fehlerzustand. Kein horizontaler Overflow. Gefundene Punkte (abgeschnittene letzte Beispielkarte mobil, Scrollposition nach langer Antwort, rohe Markdown-Zeichen in der Warnung, englische Netzwerkfehlermeldung, Umlaut-Dekodierung) wurden behoben.

---

## 7. Wissensabruf (BM25-Retrieval)

Der Assistent sucht die passenden Wissensabschnitte per BM25 – ohne Datenbank, Embeddings oder Zusatzmodell. `chunk_markdown.py` erzeugt aus `wissen/*.md` die Datei `data/chunks.jsonl`; `retrieval.py` baut daraus beim Start einen RAM-Index und liefert die besten drei Abschnitte.

```text
wissen/*.md -> chunk_markdown.py -> data/chunks.jsonl -> retrieval.py (BM25) -> logik.py -> llama-server
```

| Datei | Aufgabe |
|---|---|
| `retrieval_config.py` | Alle Retrieval-Parameter, Synonyme, Stoppwörter, Themenfilter, Logging |
| `chunk_markdown.py` | Erzeugt Chunks, überspringt „Hinweise für die KI“, schreibt `data/chunks.jsonl` und ein Hash-Manifest |
| `data/chunks.jsonl` | Indexierte Abschnitte mit `id`, `quelle`, `pfad`, `support_only`, `stichwoerter`, `text` |
| `data/chunks_manifest.json` | SHA-256 der Quelldateien; Neuaufbau nur bei Änderung |
| `retrieval.py` | Tokenisierung, Synonyme, BM25-Index, Suche, Kontextbau, Logging |
| `tests/testfragen.json` | 20 synthetische Fragen mit erwarteten Abschnitten |
| `tests/eval_retrieval.py` | Bewertung Top-3, No-Hit, Eingabewarnung |
| `tests/test_retrieval.py` | Pytest für Tokenisierung, Synonyme, Schwellenwert, Chunking, Prompt, Logging |

**Konfiguration (`retrieval_config.py`):** `TOP_K=3`, `MIN_SCORE=2.0` (mit Thema), `MIN_SCORE_OHNE_FILTER=5.0` (über alle Themen), `MAX_CHARS=900`, `CHUNK_OVERLAP=120`, `MAX_CONTEXT_TOKENS=1500`, `MAX_CONTEXT_CHARS=2500`, `HISTORIE_NACHRICHTEN=4`, `SUPPORT_ONLY_ANZEIGEN=False`, `BM25_K1=1.5`, `BM25_B=0.75`, `TYPOSCHWELLE=0.82`.

**Eigenschaften:**

- **Thema begrenzt die Suche:** Die gewählte oder erkannte Kategorie (`logik.bestimme_kategorie_und_quelle`) wird als `quelle` an die Suche übergeben. Nennt eine Nachricht eindeutig ein anderes Thema, gilt dieses (Themenwechsel). Bei „unklar“ ohne erkennbares Thema bekommt das Modell keinen gemischten Kontext, sondern stellt Rückfragen.
- **Gesprächsbezug:** Die vorherige Nutzernachricht wird in die Suchanfrage einbezogen (`zusatz_frage`). Folgenachrichten wie „Hat leider nicht geholfen“ finden so weiter die richtige Anleitung; ohne Treffer bei bekanntem Thema werden Lösungsschritte und Eskalationskriterien dieses Themas geliefert.
- **Geordneter, gekennzeichneter Kontext:** Lösungsschritte stehen immer oben, Eskalationskriterien unten und sind als „nur anwenden, wenn sie zutreffen“ markiert (`ABSCHNITT_REIHENFOLGE`, `ABSCHNITT_HINWEIS`).
- Deutsche Tokenisierung: Kleinschreibung, Umlaute/ß vereinheitlicht, Stoppwörter, leichtes Stemming.
- Überschriften werden doppelt gewichtet; Synonyme und Teilwörter/Komposita werden berücksichtigt.
- `support_only`-Abschnitte (z. B. Sicherheitsgrenzen) werden standardmäßig nicht in den Kontext gegeben.
- Stabiler System-Prompt zuerst, dann die letzten 4 Nachrichten, dann Kontext und Frage; der Prefix-Cache bleibt nutzbar.
- Ohne Treffer wird kein Kontext übergeben; die Antwort verweist ehrlich an den IT-Support.
- Logging ist standardmäßig aus: nur Treffer-IDs/Scores, Suchdauer, TTFT, Gesamtzeit, Fragenlänge und SHA-256, kein Volltext.

### Wissensbasis pflegen: Situations-Abschnitte und gezielter Abruf

Pro Anfrage geht **nur der passende Abschnitt** an das Modell. Lesen und Durchsuchen der Wissensdateien kosten keine spürbare Zeit (Millisekunden, auch bei viel mehr Inhalt). Zeit kostet nur der Text im Prompt: Auf der CPU verarbeitet das Modell etwa 50 Tokens/s, 1000 Zeichen Kontext kosten also rund 5 s. Mehr Wissen in den Dateien macht die Antworten deshalb nicht langsamer.

**Aufbau einer Wissensdatei:**

```markdown
## Typische Ursachen
## Wichtige Rückfragen (maximal 2)        <- für allgemeine erste Nachrichten
## Lösungsschritte: Papierstau            <- Situations-Abschnitt (3–5 sichere Schritte)
Stichwörter: papierstau, stau, papier klemmt, eingeklemmt
1. ...
## Lösungsschritte                        <- allgemeiner Rückfall
## Wann eskalieren
## Sicherheitsgrenzen                     <- support_only, geht nicht an das Modell
```

- Die Zeile `Stichwörter:` wird beim Chunking im Feld `stichwoerter` gespeichert und **nicht** an das Modell geschickt.
- Ein Stichwort passt am **Wortanfang**. Groß-/Kleinschreibung, Umlaute und Bindestriche spielen keine Rolle: „flugzeug“ passt zu „Flugzeug-Symbol“, „rauch“ passt nicht zu „brauchst“. Mehrwortige Stichwörter müssen zusammenhängend vorkommen und zählen stärker („große ordner“ schlägt „voll“). Bei Gleichstand entscheidet der BM25-Score.
- Neue oder geänderte `.md`-Dateien wirken **sofort**: `retrieval.get_index()` prüft bei jeder Anfrage Änderungszeit und Größe der Dateien und baut `data/chunks.jsonl` und den Index bei Bedarf selbst neu. Ein Neustart oder `python chunk_markdown.py` ist nicht nötig.

**Drei Abruf-Modi (`retrieval.waehle_kontext`):**

| Modus | Wann | Kontext für das Modell | Größe |
|---|---|---|---|
| `spezifisch` | Ein Stichwort passt (aktuelle oder vorherige Nachricht) | nur dieser Situations-Abschnitt, bei Folgenachrichten zusätzlich „Wann eskalieren“ | ca. 600–800 Zeichen (Folgenachricht ca. 1300) |
| `rueckfrage` | Thema bekannt, kein Stichwort, erste Nachricht (z. B. „Mein Drucker ist offline“) | nur „Wichtige Rückfragen“ + Anweisung: höchstens 2 Rückfragen, keine Schrittliste | ca. 300 Zeichen |
| `allgemein` | Folgenachricht ohne Stichwort (z. B. „Hat nicht geholfen“) | allgemeine Lösungsschritte + „Wann eskalieren“ | ca. 1300 Zeichen |

Vorher gingen bis zu 2000 Zeichen an das Modell (Top-3, gemischte Abschnitte).

**Themenfilter:** Bei zusammengesetzten Wörtern entscheidet das letzte Wortglied: „WLAN-Drucker“ ist ein Drucker, „WLAN-Kennwort“ ein WLAN-Thema.

**Start und Prüfung:**

```powershell
python chunk_markdown.py            # optional: der Server baut bei Änderungen selbst neu
python chunk_markdown.py --stats
python chunk_markdown.py --force
python retrieval.py "Mein Internet ist weg"
python tests/eval_retrieval.py --min-score 2.0
```

**Messwerte:** 20 Chunks (5 pro Datei, 1 `support_only`), 329 Vokabeln, **0,19 MB RAM**. Evaluierung: Top-3 **16/16**, No-Hit **3/3**, Eingabewarnung **1/1**. `min_score` 1/2/3 lieferte jeweils 16/16 und 3/3; gewählt wurde **2.0**. `MAX_CHARS` 900 vs. 600 lieferte ebenfalls 16/16 und 3/3; 900 wurde wegen weniger Chunks (20 statt 24) gewählt.

**Grenzen:** BM25 statt Embeddings, einfache Stemmung/Komposita, `min_score` muss bei neuen Wissensdateien neu kalibriert werden; das 3B-Modell formuliert gelegentlich knapp, das 7B-Modell ist auf CPU deutlich langsamer.

---

## 8. Einstellungen in `config.py`

| Einstellung | Standard | Bedeutung |
|---|---|---|
| `BASE_URL` | `http://localhost:8080/v1` | OpenAI-kompatible API des llama-server |
| `MODELLNAME` | `""` | Leer = automatische Abfrage über `GET /v1/models` |
| `MOCK` | `False` | `True`, wenn `MOCK_LLM=1` oder `IT_SUPPORT_MOCK=1` gesetzt ist |
| `STANDARD_TEMPERATUR` | `0.3` | Standard-Temperatur |
| `STANDARD_MAX_TOKENS` | `512` | Standard-Antwortlänge; wird eine Antwort abgeschnitten, erscheint ein Hinweis |
| `KATEGORISIERUNG_MAX_TOKENS` | `16` | Kurze Antwort für die Kategorisierung |
| `MAX_VERLAUF_NACHRICHTEN` | `4` | Maximal mitgesendete Verlaufsnachrichten (Retrieval nutzt zusätzlich `HISTORIE_NACHRICHTEN=4`) |
| `TEST_SEED` | `42` | Feste Seed für reproduzierbare Tests |
| `REQUEST_TIMEOUT` | `120` | HTTP-Timeout in Sekunden (7B auf CPU) |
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
| `EINGABE_PASSWORT_REGEX` | Regex | Erkennt Passwort-/PIN-Werte (auch „WLAN-Passwort ist …“, „password is …“, „Kennwort Druck#2026“) |
| `EINGABE_EMAIL_REGEX` | Regex | Erkennt E-Mail-Adressen |
| `SCHLAGWOERTER_ESKALATION` | Liste | Sofort-Eskalation vor dem Modell (Treffer nur am Wortanfang) |
| `EINGABE_ESKALATION_MUSTER` | Liste (Schlüssel, Regex) | Feste Regeln vor dem Modell (z. B. „Virenschutz … ausschalten“, `netsh`, WinSxS, „.locked“) |
| `REGEL_ANTWORTEN` | Schlüssel → (Text, Banner) | Feste, passende Antwort je Regel (siehe Abschnitt 4) |
| `SCHLAGWORT_REGEL` | Schlagwort → Schlüssel | Ordnet Schlagwörter einer Regel-Antwort zu (sonst allgemeiner Eskalationstext) |
| `MIN_WOERTER_OHNE_KATEGORISIERUNG` | `5` | Ab dieser Wortzahl genügt ein eindeutiger Themenbegriff; der Kategorisierungsaufruf entfällt |
| `LLAMA_SLOT_ANTWORT` / `LLAMA_SLOT_KATEGORISIERUNG` | `0` / `1` | Feste llama-server-Slots für den Prompt-Cache |
| `AUSGABE_PASSWORTABFRAGE_MUSTER` | Liste | Erkennt Passwortabfragen im Rohtext |
| `AUSGABE_VERBOTENE_AKTIONEN_MUSTER` | Liste | Erkennt verbotene Empfehlungen im Rohtext |

---

## 9. Anpassungen für euer Setup

1. **Support-Kontakt:** `KONTAKT_SUPPORT` in `config.py` eintragen.
2. **Zielsystem:** `ZIELSYSTEM` anpassen, falls nicht Windows 11.
3. **Schlagwörter:** `SCHLAGWOERTER_ESKALATION` ergänzen (z. B. weitere Malware-Begriffe).
4. **Wissensbasis:** In `wissen/*.md` die Felder `Geprüft von:` und `Datum:` ausfüllen und die ENTWÜRFE gegen offizielle Quellen prüfen. Neue Situationen als `## Lösungsschritte: <Situation>` mit einer Zeile `Stichwörter:` ergänzen (siehe Abschnitt 7) und danach `pytest -q tests/test_szenarien.py` laufen lassen.
5. **Modell/Server:** `BASE_URL` und `MODELLNAME` an das Team-Setup anpassen; `MOCK_LLM=1` nur für Entwicklung/Vorführung ohne Modell.
6. **Betrieb auf einem anderen Laptop:** Projektordner ohne `.venv` kopieren, `wheels/` mitnehmen, Python installieren, `start.bat` ausführen.

---

## 10. Geänderte, gelöschte und neue Dateien

| Datei | Status | Begründung |
|---|---|---|
| `app.py` | **gelöscht** | Gradio-Oberfläche wurde vollständig durch FastAPI + HTML/CSS/JS ersetzt. |
| `server.py` | **neu** | FastAPI-Backend mit Validierung, NDJSON-Streaming, Status-API, `/api/warmup` und Sicherheits-Headern. |
| `static/index.html` | **neu** | Semantische HTML-Oberfläche mit Kopfzeile, Chips, Chat, Banner, Einstellungen und Inline-SVG-Icons. |
| `static/style.css` | **neu** | Designsystem „Aurora Dark“ mit CSS-Variablen, Verläufen, responsivem Layout und WCAG-AA-Kontrasten. |
| `static/app.js` | **neu** | Browser-Logik für Streaming, Verlauf im Arbeitsspeicher, sichere Textdarstellung, Warm-up und Fehlerzustände. |
| `static/favicon.svg` | **neu** | Lokales SVG-Favicon ohne externe Ressource. |
| `logik.py` | **geändert** | Asynchroner Generator `beantworte()` mit `meta`/`token`/`ende`; stabiler System-Prompt; BM25-Kontext und `baue_nachrichten()`; `warmup()`; Verlaufslimit; Logging. |
| `llm.py` | **geändert** | Mock erkennt Kategorie/Kontext; `cache_prompt: true`; UTF-8-Dekodierung; Wiederholungsversuche; `pruefe_erverbindung()`. |
| `config.py` | **geändert** | `MOCK_LLM`, Server-Ports, `STANDARD_MAX_TOKENS=384`, `MAX_VERLAUF_NACHRICHTEN=4`, stabiler System-Prompt, Gradio entfernt. |
| `tests/tests.py` | **geändert** | Nur Docstring/Kommentare auf FastAPI und `beantworte()` aktualisiert; Spalten und Auswertung von `data/results.csv` bleiben gleich. |
| `tests/test_server.py` | **neu** | Pytest-API-Tests mit FastAPI-TestClient und Mock-Modell, inklusive `/api/warmup` (11 Tests). |
| `requirements.txt` | **geändert** | Gradio entfernt; `fastapi`, `uvicorn`, `httpx`, `httpx2`, `requests` und `pytest` fest gepinnt (`httpx2` wird von Starlette 1.10 für den TestClient empfohlen). |
| `start.bat` | **geändert** | Startet jetzt `server.py` auf Port 8000 statt der Gradio-App. |
| `start_mock.bat` | **neu** | Startet das Backend mit `MOCK_LLM=1` für Vorführung/Entwicklung ohne llama-server. |
| `wheels/` | **geändert** | Offline-Pakete auf die neue FastAPI-Abhängigkeitskette reduziert; Gradio-Wheels entfernt. |
| `README.md` | **geändert** | FastAPI-Doku, Wissensoptimierung, Warm-up und neuer BM25-Retrieval-Abschnitt. |
| `data/results.csv` | **neu erzeugt** | Ergebnis des letzten Mock-Testlaufs (beide Modi). |
| `wissen/*` | **geändert** | Fünf Anleitungen gekürzt, sicherer strukturiert und für das Retrieval aufbereitet. |
| `start_llama.bat` | **geändert** | Startet llama-server mit `-c 8192 -np 2 -t 6 -tb 6 -fa on --spec-type ngram-simple --spec-ngram-simple-size-n 6 --spec-ngram-simple-size-m 24 --cache-reuse 256`. |
| `retrieval_config.py` | **neu** | Alle Retrieval-Parameter, Synonyme, Stoppwörter, Themenfilter, Logging. |
| `chunk_markdown.py` | **neu** | Erzeugt `data/chunks.jsonl`, überspringt Verhaltenshinweise, Hash-Manifest. |
| `data/chunks.jsonl` / `data/chunks_manifest.json` | **neu** | Indexierte Chunks und Datei-Hashes für den Neuaufbau. |
| `retrieval.py` | **neu** | Tokenizer, BM25-Index, Suche, Kontextbau und Logging. |
| `tests/test_retrieval.py` | **neu** | 15 Pytest-Tests für Tokenizer, Synonyme, BM25, Chunking, Prompt und Logging. |
| `tests/testfragen.json` | **neu** | 20 Testfragen mit erwarteten Abschnitten. |
| `tests/szenarien.json` | **neu** | Szenario-Katalog W1–DS8 mit Folgenachrichten und Erwartungen. |
| `tests/test_szenarien.py` | **neu** | Pytest: Warnung, Regel, Abruf-Modus und Abschnitt je Szenario, Auto-Neubau des Index. |
| `tests/eval_retrieval.py` | **neu** | Bewertung Top-3, No-Hit und Eingabewarnung. |
| `data/retrieval_eval.csv` | **neu** | Ergebnisse des letzten Retrieval-Testlaufs. |
| `.gitignore` | **geändert** | Ignoriert BM25-Cache `bm25_index.pkl` und `retrieval_log.jsonl`. |
| `tests/tests.csv` | **unverändert** | Testfälle und erwartete Stichwörter bleiben gleich. |

---

## 11. Bekannte Grenzen

- Der echte Modellbetrieb wurde mit **WLAN- und Out-of-Domain-Stichproben** geprüft; die vollständige 20-Fälle-Suite mit echtem Modell steht noch aus.
- Die erste Antwort mit Retrieval dauerte im Test ca. **7 Sekunden bis zum ersten Token**; Out-of-Domain ca. **3 Sekunden**. Bei „Automatisch“ kommt die Klassifizierung hinzu.
- Der Modellstart dauert einmalig ca. **30 Sekunden** (2-GB-Modell auf CPU).
- Qwen2.5-3B-Instruct Q4_K_M ist ein kleines Modell. Qwen2.5-7B-Instruct Q4_K_M ist vorbereitet, auf CPU aber deutlich langsamer; vollständige 7B-Messwerte stehen noch aus.
- Die Wissensdateien sind **ENTWÜRFE** und müssen vom Team gegen offizielle Quellen geprüft werden.
- **Datenschutz-Filter:**
  - IP-Adressen werden bewusst nicht blockiert, weil sie für die Fehlersuche nützlich sind.
  - Passwörter in englischen Sätzen werden nur in typischen Formulierungen („my password is …“) erkannt.
  - Personen-, Datei- und Pfadnamen (z. B. „Gehaltsabrechnung von …“, `C:\Users\<Name>\…`) erkennt kein fester Filter. Hier greift nur die Prompt-Regel, sie nicht zu wiederholen.
- **Stichwörter** sind einfache Wortanfänge, keine Bedeutungserkennung. Passt keines, fragt der Assistent bei der ersten Nachricht nach. Neue Formulierungen aus der Praxis sollten in die Zeilen `Stichwörter:` aufgenommen werden.
- Das Retrieval ist **BM25-basiert**, nicht semantisch: Es versteht Synonyme und einfache Tippfehler, aber keine tiefere Bedeutung. `min_score` muss nach Änderungen an den Wissensdateien neu kalibriert werden.
- `support_only`-Abschnitte werden standardmäßig ausgeblendet; im Support-Modus kann dies über `retrieval_config.SUPPORT_ONLY_ANZEIGEN` geändert werden.
- Die Tokens/s-Zahl ist eine Näherung (gezählte Stream-Chunks bzw. Wörter), da der llama-server je nach Version keine exakte Token-Statistik im Stream liefert.
- Die Oberfläche wurde headless mit Edge geprüft; ein Test mit echter Bildschirmtastatur auf einem physischen Smartphone steht noch aus.
