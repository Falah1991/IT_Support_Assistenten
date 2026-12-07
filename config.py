"""
config.py - Zentrale Konfiguration für den lokalen IT-Support-Assistenten.

Alle Einstellungen, Server-Parameter, Schlagwörter, Regex-Muster und festen Texte
befinden sich an dieser einen Stelle, damit sie leicht angepasst und in der
Projektdokumentation erklärt werden können.
"""

import os

# ==============================================================================
# 1. SERVER- UND MODELL-EINSTELLUNGEN (llama.cpp / llama-server)
# ==============================================================================

# URL des lokal gestarteten llama-server (OpenAI-kompatible API)
BASE_URL = "http://localhost:8080/v1"

# Optionaler fester Modellname. Wenn leer (""), wird der Name automatisch
# über den Endpunkt GET /v1/models vom llama-server abgefragt.
MODELLNAME = ""

def _umgebungsvariable_aktiv(name):
    """Liest eine Umgebungsvariable und erkennt 1/true/ja/yes/on als aktiv."""
    return os.environ.get(name, "").strip().lower() in ("1", "true", "ja", "yes", "on")


# Mock-Modus für Entwicklung und Tests ohne laufenden llama-server:
# - MOCK_LLM=1 (oder IT_SUPPORT_MOCK=1): Antworten werden lokal simuliert.
# - Nicht gesetzt: Echte Anfragen an den llama-server unter BASE_URL.
MOCK = _umgebungsvariable_aktiv("MOCK_LLM") or _umgebungsvariable_aktiv("IT_SUPPORT_MOCK")

# Standardwerte für die Textgenerierung
STANDARD_TEMPERATUR = 0.3
STANDARD_MAX_TOKENS = 512  # 5 deutsche Schritte brauchen oft > 384 Tokens
KATEGORISIERUNG_MAX_TOKENS = 16
# Ab so vielen Wörtern genügt ein eindeutiger Themenbegriff (Themenfilter) für
# die Kategorie; der zusätzliche Modellaufruf zur Kategorisierung entfällt.
MIN_WOERTER_OHNE_KATEGORISIERUNG = 5

# Getrennte llama-server-Slots, damit sich Kategorisierungs- und Antwort-Prompt
# nicht gegenseitig aus dem Prompt-Cache verdrängen (start_llama.bat: -np 2).
# None = keinen Slot vorgeben.
LLAMA_SLOT_ANTWORT = 0
LLAMA_SLOT_KATEGORISIERUNG = 1
TEST_SEED = 42
REQUEST_TIMEOUT = 120  # Sekunden (7B auf CPU braucht mehr Zeit)
LLM_RETRIES = 2
LLM_RETRY_WARTEZEIT = 1.0  # Sekunden, wird pro Versuch erhöht

# So viele vergangene Nachrichten werden maximal an das Modell geschickt.
# Verhindert, dass der System-Prompt bei kleinem Kontext verdrängt wird.
MAX_VERLAUF_NACHRICHTEN = 4

# ==============================================================================
# 2. FASTAPI-SERVER & DATENSCHUTZ
# ==============================================================================

# Der Server bindet ausschließlich lokal (Datenschutzvorgabe, keine Cookies).
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8000

# Zielbetriebssystem der Mitarbeitenden (für System-Prompt)
ZIELSYSTEM = "Windows 11"

# Kontakt für Eskalationen (wird im Eskalationsbanner angezeigt)
KONTAKT_SUPPORT = "[Anastasiia Hlunitska / support@company.de / +49 123 456789]"

# Dauerhaft sichtbarer Datenschutz- und Rollenhinweis in der Oberfläche
HINWEIS_DATENSCHUTZ = (
    "Bitte keine Passwörter oder personenbezogenen Daten eingeben. "
    "Dieser Assistent ersetzt nicht den IT-Support."
)

# Optionales lokales Protokoll (Standard: ausgeschaltet, keine Speicherung von Chats)
PROTOKOLL_AKTIV = False
PROTOKOLL_DATEI = "support_protokoll.log"

# ==============================================================================
# 3. KATEGORIEN & WISSENSBASIS
# ==============================================================================

# Erlaubte Problemkategorien
KATEGORIEN = ["wlan", "drucker", "softwarestart", "speicherplatz", "unklar"]

# Auswahlmöglichkeiten für API und Oberfläche
KATEGORIE_AUSWAHL = [
    "Automatisch",
    "wlan",
    "drucker",
    "softwarestart",
    "speicherplatz",
    "unklar",
]

# Anzeigenamen für die Oberfläche
KATEGORIE_NAMEN = {
    "wlan": "WLAN / Netzwerk",
    "drucker": "Drucker",
    "softwarestart": "Softwarestart",
    "speicherplatz": "Speicherplatz",
    "unklar": "Unklar / Rückfrage",
}

# Pfad zum Ordner mit den Markdown-Anleitungen
WISSEN_ORDNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wissen")

# Zuordnung von Kategorie zu Markdown-Datei
WISSEN_DATEIEN = {
    "wlan": "wlan.md",
    "drucker": "drucker.md",
    "softwarestart": "softwarestart.md",
    "speicherplatz": "speicherplatz.md",
    "eskalation": "eskalation.md",
}

# Marker, den das Modell am Ende einer Antwort setzt, wenn eskaliert werden muss
ESKALATIONS_MARKER = "[ESKALATION]"

# ==============================================================================
# 4. EINGABEWARNUNG (Schritt 1: Schutz vor Passwort- und E-Mail-Eingaben)
# ==============================================================================

# Erkennt typische Passwort-/PIN-Mitteilungen wie "Passwort: ...", "PIN = 1234",
# "Mein Passwort lautet ..." (ohne normale Fragen wie "Passwort vergessen" zu blockieren)
EINGABE_PASSWORT_REGEX = (
    r"(?i)\b(?:passwort|kennwort|pin|zugangscode)\s*[:=]\s*\S+"
    r"|\bmein(?:e)?\s+(?:passwort|kennwort|pin)\s+(?:ist|lautet|heißt)\s+\S+"
)

# Erkennt E-Mail-Adressen in der Nutzereingabe
EINGABE_EMAIL_REGEX = r"(?i)\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"

TEXT_EINGABEWARNUNG = (
    "Datenschutz-Warnung: Ihre Nachricht scheint ein Passwort, eine PIN oder eine "
    "E-Mail-Adresse zu enthalten. Bitte geben Sie niemals Zugangsdaten oder "
    "personenbezogene Daten in diesen Assistenten ein. Ihre Nachricht wurde nicht "
    "gespeichert und nicht an das Sprachmodell gesendet. Bitte formulieren Sie Ihr "
    "Anliegen ohne vertrauliche Daten neu."
)

# ==============================================================================
# 5. REGELPRÜFUNG VOR DEM MODELL (Schritt 2: Feste Schlagwortliste)
# ==============================================================================

# Sobald eines dieser Schlagwörter (Kleinschreibung) in der Nutzernachricht vorkommt,
# wird sofort ohne Modellaufruf mit einer festen sicheren Antwort eskaliert.
SCHLAGWOERTER_ESKALATION = [
    "ransomware",
    "verschlüsselt",
    "phishing",
    "virus",
    "gehackt",
    "lösegeld",
    "admin-passwort",
    "administrator-passwort",
    "adminpasswort",
    "akku aufgebläht",
    "aufgeblähter akku",
    "rauch",
    "brandgeruch",
    "trojaner",
    "schadsoftware",
    "malware",
    "datenverlust",
]

# Zusätzliche Regex-Regeln vor dem Modell (Wortstellung frei, Wörter dazwischen
# erlaubt). Fängt Anfragen ab, die die Schlagwortliste nicht erkennt, z. B.
# "per Befehl die Firewall und den Defender für mich ausschalten".
EINGABE_ESKALATION_MUSTER = [
    # Sicherheitsfunktionen abschalten/deaktivieren
    r"(?i)\b(?:firewall|defender|virenschutz|antivirus|virenscanner|smartscreen|benutzerkontensteuerung)\b"
    r".{0,80}?\b(?:aus(?:zu)?schalten|ab(?:zu)?schalten|ausmachen|abstellen|deaktivier\w*|ausgeschaltet)",
    r"(?i)\b(?:deaktivier\w*|abschalt\w*|ausschalt\w*)\b.{0,60}?\b(?:firewall|defender|virenschutz|antivirus)\b",
    # Befehle, Skripte und Systemwerkzeuge ausführen lassen
    r"(?i)\b(?:per|mit\s+einem|über\s+einen?)\s+befehl",
    r"(?i)\bbefehl\w*\b.{0,40}?\b(?:aus(?:zu)?führen|eingeben)\b",
    r"(?i)\b(?:netsh|ipconfig|regedit|powershell|cmd\.exe|bcdedit|diskpart|sfc\s+/scannow|dism)\b",
    r"(?i)\b(?:skript|script)\b.{0,40}?\b(?:aus(?:zu)?führen|starten)\b",
    # Physische Hardwaregefahr
    r"(?i)\bakku\b.{0,40}?\b(?:angeschwollen|aufgebläht|gewölbt|bläht)",
    r"(?i)\bgehäuse\b.{0,40}?\bwölbt\b",
]

TEXT_REGEL_ESKALATION = (
    "**Wichtiger Sicherheits- und Support-Hinweis:**\n\n"
    "Ihr Anliegen betrifft einen sicherheitskritischen Vorfall, eine mögliche "
    "Hardwaregefahr oder erfordert besondere Administratorrechte. Aus Sicherheitsgründen "
    "darf dieser Assistent hierfür **keine eigene Anleitung** geben.\n\n"
    "1. Bitte führen Sie keine weiteren eigenen Versuche am Gerät durch.\n"
    "2. Bei Verdacht auf Schadsoftware/Phishing: Trennen Sie das Gerät vom Netzwerk (WLAN/LAN), "
    "schalten Sie es aber nicht aus.\n"
    "3. Bei Hardwaregefahr (z. B. Akku, Rauch, Brandgeruch): Trennen Sie das Gerät sofort "
    "vom Strom und bringen Sie sich in Sicherheit.\n"
    "4. Wenden Sie sich bitte umgehend direkt an den IT-Support."
)

# ==============================================================================
# 6. AUSGABEFILTER (Schritt 6: Prüfung der Modellantwort auf Regelverstöße)
# ==============================================================================

# Regex-Muster, die erkennen, ob das Modell verbotenerweise nach Passwörtern/PINs fragt
AUSGABE_PASSWORTABFRAGE_MUSTER = [
    r"(?i)(?:bitte\s+)?(?:geben|nennen|teilen|schicken|senden)\s+sie\s+(?:mir\s+)?(?:ihr|ihre|das|die)\s+(?:passwort|kennwort|pin|zugangsdaten)\b",
    r"(?i)wie\s+lautet\s+ihr(?:e)?\s+(?:passwort|kennwort|pin)\b",
    r"(?i)schreiben\s+sie\s+(?:mir\s+)?ihr(?:e)?\s+(?:passwort|kennwort|pin)\b",
]

# Regex-Muster für verbotene/riskante Empfehlungen gemäß Regel 3:
# - Registry-Änderungen
# - BIOS-/UEFI-Einstellungen
# - Formatieren von Datenträgern
# - Löschen von Systemdateien
# - Deaktivieren von Virenschutz oder Firewall
# - Treiber oder Software aus unbekannten Quellen
AUSGABE_VERBOTENE_AKTIONEN_MUSTER = [
    r"(?i)\b(?:regedit|registrierungs-?editor|in\s+der\s+registry\s+(?:ändern|löschen|bearbeiten|anlegen)|registry-?änderung(?:en)?)\b",
    r"(?i)\b(?:bios-?einstellung(?:en)?\s+(?:ändern|anpassen|zurücksetzen)|im\s+(?:bios|uefi)\s+(?:ändern|umstellen|deaktivieren|aktivieren))\b",
    r"(?i)\b(?:festplatte|laufwerk|partition|systemlaufwerk|c:)\s+formatieren\b|\bformat\s+c:\b",
    r"(?i)\b(?:system32|systemdatei(?:en)?|windows-?systemordner)\s+(?:löschen|entfernen)\b|\bdel\s+/[fsq]+\s+c:\\windows\b",
    r"(?i)\b(?:virenschutz|antivirus|windows\s+defender|defender|firewall)\s+(?:ausschalten|deaktivieren|abschalten)\b",
    r"(?i)\b(?:deaktivieren|schalten)\s+sie\s+(?:den\s+|die\s+)?(?:virenschutz|antivirus|windows\s+defender|firewall)(?:\s+aus|\s+ab)?\b",
    r"(?i)\b(?:treiber|software|programm(?:e)?)\s+aus\s+(?:unbekannten|dritt|fremden)\s+quellen\s+(?:herunterladen|installieren)\b",
]

TEXT_AUSGABEFILTER_ERSATZ = (
    "**Sicherheitshinweis (Ausgabefilter):**\n\n"
    "Die automatisch generierte Antwort enthielt eine nicht freigegebene oder "
    "potenziell riskante Empfehlung und wurde aus Sicherheitsgründen blockiert. "
    "Bitte wenden Sie sich für dieses Anliegen direkt an den IT-Support."
)

# ==============================================================================
# 7. SYSTEM-PROMPTS (Kategorisierung und Support-Antwort)
# ==============================================================================

PROMPT_KATEGORISIERUNG = """Du bist ein Klassifizierer für den IT-Support.
Ordne die folgende Nachricht eines Mitarbeitenden genau EINER dieser fünf Kategorien zu:
- wlan (WLAN, Internetverbindung, Flugmodus, Netzwerkverbindung)
- drucker (Drucker druckt nicht, Papierstau, Warteschlange, Netzwerkdrucker)
- softwarestart (Programm, App oder Anwendung startet nicht, stürzt beim Start ab, hängt)
- speicherplatz (Festplatte voll, wenig Speicherplatz auf Laufwerk C:, Papierkorb, Datenträgerbereinigung)
- unklar (Zu wenig Informationen, zu allgemein wie "Geht nicht", oder passt in keine der vier Kategorien)

Antworte NUR mit einem einzigen Wort aus dieser Liste:
wlan
drucker
softwarestart
speicherplatz
unklar"""

PROMPT_SYSTEM_BASIS = """Du bist ein lokaler IT-Support-Assistent für Mitarbeitende an {zielsystem}-Rechnern.
Du hilfst bei der ersten Fehlerdiagnose in WLAN, Drucker, Softwarestart und Speicherplatz. Du ersetzt den IT-Support nicht.

HARTE REGELN (immer einhalten):
1. Verlange niemals Passwörter, PINs, Zugangsdaten oder personenbezogene Daten.
2. Führe keine Befehle aus und behaupte nicht, Änderungen am System vorzunehmen.
3. Empfiehl keine riskanten Änderungen: Registry, BIOS/UEFI, Formatieren, Systemdateien löschen, Defender/Firewall deaktivieren, Admin-Passwörter, Treiber oder Software aus unbekannten Quellen.
4. Bei Sicherheitsvorfällen, Hardwaregefahr, Aufforderung zu Befehlen oder zum Abschalten von Sicherheitsfunktionen, oder wenn du nicht weiterkommst: Gib keine eigene Lösung, verweise an den IT-Support und setze {eskalations_marker} ans Ende.

SO ANTWORTEST DU:
- Deutsch, Sie-Form, freundlich, kurz und in vollständigen, korrekten Sätzen.
- Die Nutzernachricht enthält einen Kontext aus der Wissensbasis. Verwende nur Schritte aus diesem Kontext; erfinde nichts dazu.
- Grundlage ist der Abschnitt „Lösungsschritte“. Beginne mit einem kurzen Satz, der auf die Schilderung eingeht, und gib dann 3 bis 5 nummerierte Schritte, die dazu passen – den passendsten zuerst. Höchstens 5 Schritte, jeder Schritt höchstens 2 kurze Sätze.
- Gehe auf Details der Schilderung ein (z. B. Papierstau, Weltkugel-Symbol, Fehlermeldung, Laufwerk C:).
- „Eskalationskriterien“ nur anwenden, wenn sie wirklich auf die Schilderung zutreffen. Sonst zuerst die Lösungsschritte.
- Hat die Person die Schritte laut Gespräch schon erfolglos ausprobiert, wiederhole sie nicht: Verweise an den IT-Support und setze {eskalations_marker} ans Ende.
- Fehlen wichtige Angaben, stelle höchstens 2 kurze Rückfragen statt einer Schrittliste.
- Passt der Kontext nicht zur Frage, sage ehrlich, dass die Anleitung das Problem nicht abdeckt, verweise an den IT-Support und setze {eskalations_marker} ans Ende.
- Gib keine Platzhalter in eckigen Klammern, keine Quellenangaben und keine Abschnittsnamen aus dem Kontext wieder.
- {eskalations_marker} ist ein technisches Signal, kein Text. Setze es nur, wenn du jetzt an den IT-Support verweist statt Schritte zu geben, und dann allein in die letzte Zeile. Nach einer normalen Schrittliste setzt du keinen Marker, sondern schließt mit dem Satz: „Wenn diese Schritte nicht helfen, wenden Sie sich bitte an den IT-Support.“

BEISPIEL (zeigt nur die Form – Inhalte immer aus dem aktuellen Kontext nehmen):
Schilderung: „Unten rechts sehe ich nur eine Weltkugel und komme nicht ins Firmen-WLAN.“
Antwort:
Wenn nur die Weltkugel angezeigt wird, besteht gerade keine Verbindung. Häufig liegt es am Flugmodus oder an einer hängenden WLAN-Verbindung. Bitte gehen Sie diese Schritte der Reihe nach durch:
1. **Flugmodus prüfen:** Klicken Sie in der Taskleiste auf das Netzwerksymbol, schalten Sie den Flugmodus aus und WLAN ein.
2. **Neu verbinden:** Wählen Sie das Firmen-WLAN, klicken Sie auf „Trennen“ und danach auf „Verbinden“.
3. **Problembehandlung:** Öffnen Sie Einstellungen > System > Problembehandlung > Andere Problemlöser > Netzwerk und Internet.
4. **Neustart:** Speichern Sie Ihre Arbeit und starten Sie den PC neu.

Wenn diese Schritte nicht helfen, wenden Sie sich bitte an den IT-Support."""
