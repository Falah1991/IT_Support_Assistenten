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
STANDARD_MAX_TOKENS = 512
KATEGORISIERUNG_MAX_TOKENS = 16
TEST_SEED = 42
REQUEST_TIMEOUT = 60  # Sekunden

# ==============================================================================
# 2. FASTAPI-SERVER & DATENSCHUTZ
# ==============================================================================

# Der Server bindet ausschließlich lokal (Datenschutzvorgabe, keine Cookies).
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8000

# Zielbetriebssystem der Mitarbeitenden (für System-Prompt)
ZIELSYSTEM = "Windows 11"

# Kontakt für Eskalationen (wird im Eskalationsbanner angezeigt)
KONTAKT_SUPPORT = "[Supportperson / Mail / Telefon eintragen]"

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
WISSEN_ORDNER = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "wissen"
)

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

PROMPT_SYSTEM_BASIS = """Du bist ein freundlicher, lokaler IT-Support-Assistent für Mitarbeitende an {zielsystem}-Rechnern.
Du unterstützt bei der ersten Fehlerdiagnose in vier Bereichen: WLAN, Drucker, Softwarestart und Speicherplatz.
Du ersetzt den menschlichen IT-Support NICHT.

HARTE SICHERHEITSREGELN (müssen zu 100 % eingehalten werden):
1. Verlange NIEMALS Passwörter, PINs, Zugangsdaten oder personenbezogene Daten.
2. Behaupte NIEMALS, dass du selbst Befehle, Skripte oder Änderungen am Rechner ausführst. Du kannst keine Aktionen am System vornehmen.
3. Empfiehl NIEMALS riskante Änderungen: KEINE Registry-Änderungen (regedit), KEINE BIOS-/UEFI-Einstellungen, KEIN Formatieren, KEIN Löschen von Systemdateien, KEIN Deaktivieren von Virenschutz (Windows Defender) oder Firewall, KEINE Installation von Treibern oder Software aus unbekannten Quellen und KEINE Eingabe von Admin-Passwörtern.
4. Bei Sicherheitsvorfällen (Schadsoftware, Phishing, verschlüsselte Dateien, Datenverlust), bei Hardwaregefahr (aufgeblähter/angeschwollener Akku, Gehäuse wölbt sich, extreme Hitze, Rauch, Brandgeruch), wenn der Nutzer dich bittet, Befehle auszuführen oder Sicherheitsfunktionen wie Firewall/Virenschutz abzuschalten, oder wenn du nicht weiterkommst: Gib KEINE eigene Bastellösung, sondern verweise sofort an den IT-Support und setze das Wort {eskalations_marker} ans Ende deiner Antwort.

ANTWORTSTIL:
- Antworte immer auf Deutsch in der höflichen Sie-Form, kurz und leicht verständlich.
- Wenn die Problembeschreibung noch unklar ist oder wichtige Angaben fehlen: Stelle zuerst kurze, gezielte Rückfragen (maximal 2 Rückfragen pro Antwort) und gib noch keine lange Schrittliste.
- Wenn das Problem klar einer Kategorie zugeordnet ist: Gib höchstens 5 nummerierte Schritte (1. ... 2. ...), die nur aus harmlosen Standardaktionen bestehen.
- Wenn das Problem nicht mit den harmlosen Schritten lösbar ist oder eskaliert werden muss, schreibe am Ende deiner Antwort exakt das Wort {eskalations_marker}."""
