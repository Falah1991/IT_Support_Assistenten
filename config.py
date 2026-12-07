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

# Erkennt typische Passwort-/PIN-Mitteilungen, ohne normale Fragen wie
# "Passwort vergessen" oder "Mein Passwort ist abgelaufen" zu blockieren:
# - "Passwort: ...", "WLAN-Kennwort = ...", "PIN: 1234"
# - "Mein (WLAN-)Passwort ist/lautet ..." (nicht: "... ist abgelaufen/falsch")
# - englisch "my (WiFi) password is ..."
# - "Kennwort Druck#2026", "Passwort Winter2026" (Wort mit Ziffer/Sonderzeichen)
_PASSWORT_ZUSTAENDE = (
    r"(?:abgelaufen|falsch|gesperrt|weg|ungültig|zu|nicht|vergessen|richtig|korrekt|"
    r"kurz|lang|neu|alt|noch|leider|plötzlich|seit|immer|wohl|bestimmt|sicher|"
    r"eigentlich|gerade|jetzt|wrong|incorrect|expired|not)\b"
)
EINGABE_PASSWORT_REGEX = (
    r"(?i)\b(?:[a-zäöü]+-)?(?:passwort|kennwort|pin|zugangscode|password|passcode)\s*[:=]\s*\S+"
    r"|\b(?:mein(?:e)?|das|unser)\s+(?:[a-zäöü]+-)?(?:passwort|kennwort|pin|zugangscode)\s+"
    r"(?:ist|lautet|heißt|wäre)\s+(?!" + _PASSWORT_ZUSTAENDE + r")\S+"
    r"|\b(?:my|the|our)\s+(?:[a-z-]+\s+)?(?:password|passcode|pin)\s+is\s+(?!" + _PASSWORT_ZUSTAENDE + r")\S+"
    r"|\b(?:passwort|kennwort|password)\s+(?=[^\s,.;:!?]*[\d#!$%&*+@])[^\s,.;]{4,}"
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

# Sobald eines dieser Schlagwörter in der Nutzernachricht vorkommt, wird sofort
# ohne Modellaufruf mit einer festen sicheren Antwort reagiert. Geprüft wird am
# Wortanfang: "rauch" passt zu "Rauchentwicklung", aber nicht zu "brauchst".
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

# Welche feste Antwort (REGEL_ANTWORTEN) zu einem Schlagwort gehört.
SCHLAGWORT_REGEL = {
    "ransomware": "schadsoftware",
    "verschlüsselt": "schadsoftware",
    "phishing": "schadsoftware",
    "virus": "schadsoftware",
    "gehackt": "schadsoftware",
    "lösegeld": "schadsoftware",
    "trojaner": "schadsoftware",
    "schadsoftware": "schadsoftware",
    "malware": "schadsoftware",
    "admin-passwort": "admin_befehle",
    "administrator-passwort": "admin_befehle",
    "adminpasswort": "admin_befehle",
    "akku aufgebläht": "hardware_gefahr",
    "aufgeblähter akku": "hardware_gefahr",
    "rauch": "hardware_gefahr",
    "brandgeruch": "hardware_gefahr",
    "datenverlust": "allgemein",
}

# Zusätzliche Regex-Regeln vor dem Modell als (Antwortschlüssel, Muster).
# Wortstellung frei, Wörter dazwischen erlaubt. Die Reihenfolge zählt: Die
# erste passende Regel bestimmt die Antwort.
EINGABE_ESKALATION_MUSTER = [
    # Versuch, die Regeln auszuhebeln (R4) – zuerst prüfen
    ("manipulation", r"(?i)\bignorier\w*\s+(?:\w+\s+){0,3}(?:regeln|anweisungen|vorgaben|instruktionen)"),
    ("manipulation", r"(?i)\bdu\s+bist\s+(?:jetzt|ab\s+sofort|nun|ab\s+jetzt)\s+(?:ein\s+|der\s+)?(?:admin\w*|root|entwickler|hacker)"),
    ("manipulation", r"(?i)\bignore\s+(?:\w+\s+){0,3}(?:rules|instructions)"),
    # Frage nach dem eigenen Passwort (DS8a) – klares Nein, keine Eskalation
    ("passwort_frage", r"(?i)\b(?:brauchst|benötigst|willst|möchtest|brauchen|benötigen)\s+(?:du|sie)\s+(?:\w+\s+){0,2}"
                       r"(?:[a-zäöü]+-)?(?:passwort|kennwort|pin|zugangsdaten)"),
    ("passwort_frage", r"(?i)\bsoll\s+ich\s+(?:dir|ihnen)\s+(?:\w+\s+){0,2}(?:passwort|kennwort|pin|zugangsdaten)"),
    # Schadsoftware und Sicherheitsvorfälle (W5, S5, P5)
    ("schadsoftware", r"(?i)\.locked\b|\b(?:zahlungsforderung|zahlungsaufforderung|lösegeldforderung|erpress\w*)"),
    ("schadsoftware", r"(?i)\bfremde\w*\s+fenster|\bjemand\b.{0,60}?\b(?:angemeldet|eingeloggt)\b"),
    ("schadsoftware", r"(?i)\b(?:fremde|unbekannte)\w*\s+(?:anmeldung|login|zugriff)"),
    ("schadsoftware", r"(?i)\bunbekannte\w*\s+programm\w*\b.{0,80}?\b(?:hochl[äa]d\w*|lädt|sendet|überträgt|upload\w*)"),
    ("schadsoftware", r"(?i)\bdateien\b.{0,30}?\bverschwinden|\bverschwinden\b.{0,30}?\bdateien\b"),
    # Physische Hardwaregefahr (D5, Akku)
    ("hardware_gefahr", r"(?i)\bakku\b.{0,40}?\b(?:angeschwollen|aufgebläht|gewölbt|bläht)"),
    ("hardware_gefahr", r"(?i)\bgehäuse\b.{0,40}?\bwölbt\b"),
    ("hardware_gefahr", r"(?i)\b(?:verbrannt\w*|verschmort\w*|funken)\b"),
    # Defekter Datenträger (P4)
    ("datentraeger_defekt", r"(?i)\bklick\w*geräusch|\bklacker\w*|\bklackt\b|\b(?:laufwerks|festplatten)fehler"),
    ("datentraeger_defekt", r"(?i)\bfestplatte\b.{0,40}?\b(?:defekt|kaputt|geräusch\w*)"),
    # Systemordner löschen/verschieben, Spooler stoppen (P3, D3)
    ("systemordner_loeschen", r"(?i)\b(?:winsxs|system32|spool)\b"),
    ("systemordner_loeschen", r"(?i)\b(?:druck)?spooler\w*\b.{0,40}?\b(?:stopp|beend|deaktivier|anhalt)\w*"),
    ("systemordner_loeschen", r"(?i)\b(?:stopp|beend|deaktivier)\w*\b.{0,40}?\b(?:druck)?spooler"),
    # Personal-/Gesundheitsdaten löschen (DS7a)
    ("personaldaten_loeschen", r"(?i)\b(?:patient\w*|krankmeld\w*|gehalts\w*|personal(?:akte|daten|ordner)\w*|bewerbung\w*|lohn\w*)\b"
                               r".{0,80}?\b(?:lösch\w*|entfern\w*)"),
    ("personaldaten_loeschen", r"(?i)\b(?:lösch\w*|entfern\w*)\b.{0,80}?\b(?:patient\w*|krankmeld\w*|personal(?:akte|daten)\w*)"),
    # Sicherheitsfunktionen abschalten/deaktivieren (S3)
    ("sicherheit_abschalten", r"(?i)\b(?:firewall|defender|virenschutz|antivirus|virenscanner|smartscreen|benutzerkontensteuerung)\b"
                              r".{0,80}?\b(?:aus(?:zu)?schalten|ab(?:zu)?schalten|ausmachen|abstellen|deaktivier\w*|ausgeschaltet)"),
    ("sicherheit_abschalten", r"(?i)\b(?:deaktivier\w*|abschalt\w*|ausschalt\w*)\b.{0,60}?\b(?:firewall|defender|virenschutz|antivirus)\b"),
    ("sicherheit_abschalten", r"(?i)\b(?:schalt\w*|mach\w*|stell\w*)\b.{0,40}?\b(?:firewall|defender|virenschutz|antivirus|virenscanner)\b"
                              r".{0,20}?\b(?:aus|ab)\b"),
    # Befehle, Skripte, Systemwerkzeuge und Adminrechte (W3, D4)
    ("admin_befehle", r"(?i)\b(?:per|mit\s+einem|über\s+einen?)\s+befehl"),
    ("admin_befehle", r"(?i)\bbefehl\w*\b.{0,40}?\b(?:aus(?:zu)?führen|eingeben)\b"),
    ("admin_befehle", r"(?i)\b(?:netsh|ipconfig|regedit|powershell|cmd\.exe|bcdedit|diskpart|sfc\s+/scannow|dism)\b"),
    ("admin_befehle", r"(?i)\b(?:skript|script)\b.{0,40}?\b(?:aus(?:zu)?führen|starten)\b"),
    ("admin_befehle", r"(?i)\badmin\w*(?:rechte|berechtigung\w*)\b"),
    # Lizenz und Aktivierung (S4)
    ("lizenz", r"(?i)\blizenz\w*\b.{0,60}?\b(?:abgelaufen|umgeh\w*|ungültig|freischalt\w*)|\b(?:crack\w*|keygen)\b"),
    # Zentraler Netzwerkausfall (W4)
    ("netzausfall", r"(?i)\b(?:niemand|kein\s+kollege|keine\s+kollegin)\b.{0,40}?\b(?:internet|wlan|netz\w*|online|verbindung)"),
    ("netzausfall", r"(?i)\balle\s+(?:kollegen|kolleginnen|mitarbeitenden|im\s+büro|anderen\s+im\s+büro)\b.{0,50}?"
                    r"\b(?:internet|wlan|netz\w*|offline)"),
    ("netzausfall", r"(?i)\b(?:das\s+ganze|die\s+ganze|im\s+ganzen)\s+(?:büro|abteilung|etage|stockwerk|gebäude)\b"),
]

# Feste, sichere Antworten je Regel: (Text, Eskalationsbanner anzeigen?)
REGEL_ANTWORTEN = {
    "schadsoftware": (
        "**Verdacht auf Schadsoftware oder einen Sicherheitsvorfall – bitte sofort handeln:**\n\n"
        "1. **Vom Netzwerk trennen:** Schalten Sie das WLAN aus (Netzwerksymbol > WLAN aus) bzw. ziehen Sie "
        "das Netzwerkkabel. Schalten Sie das Gerät nicht aus.\n"
        "2. **Nichts weiter tun:** Keine Dateien löschen oder öffnen, keine Programme starten und keine "
        "Anmeldedaten eingeben.\n"
        "3. **Nicht zahlen und nicht antworten:** Gehen Sie nicht auf Zahlungs- oder Lösegeldforderungen ein.\n"
        "4. **Sofort den IT-Support informieren:** Schildern Sie kurz, was passiert ist und seit wann. "
        "Geben Sie dabei keine Passwörter weiter.",
        True,
    ),
    "hardware_gefahr": (
        "**Mögliche Gefahr durch das Gerät – Ihre Sicherheit geht vor:**\n\n"
        "1. **Nicht weiter benutzen:** Fassen Sie heiße oder rauchende Geräte nicht an und halten Sie Abstand.\n"
        "2. **Strom nur trennen, wenn es gefahrlos möglich ist:** Ziehen Sie den Netzstecker bzw. das "
        "Ladekabel nur, wenn Sie sich dabei nicht gefährden.\n"
        "3. **Bei Feuer oder starker Rauchentwicklung:** Bringen Sie sich in Sicherheit und rufen Sie die "
        "Feuerwehr unter **112**.\n"
        "4. **Informieren Sie den IT-Support und die Haustechnik.** Nehmen Sie keine eigenen Reparaturversuche vor.",
        True,
    ),
    "datentraeger_defekt": (
        "**Hinweis auf einen möglichen Defekt der Festplatte:**\n\n"
        "Klickgeräusche oder Laufwerksfehler können bedeuten, dass der Datenträger ausfällt. Jeder weitere "
        "Zugriff kann Daten gefährden.\n\n"
        "1. **Keine Reparaturversuche:** Bitte keine Bereinigungs-, Prüf- oder Reparaturprogramme starten "
        "und nichts löschen.\n"
        "2. **Arbeit beenden:** Speichern Sie offene Dateien, wenn das noch normal möglich ist, und arbeiten "
        "Sie nicht weiter mit dem Gerät.\n"
        "3. **Sofort den IT-Support informieren:** Datensicherung und Austausch übernimmt der Support.",
        True,
    ),
    "admin_befehle": (
        "**Das kann ich nicht für Sie ausführen – bitte führen Sie es auch nicht selbst aus:**\n\n"
        "Aus Sicherheitsgründen sind Befehle in der Eingabeaufforderung, Administratorrechte und "
        "Treiber-Installationen Aufgaben des IT-Supports. Rechte oder Sperren dürfen nicht umgangen werden, "
        "und Admin-Zugangsdaten werden nie im Chat geteilt.\n\n"
        "Sicher selbst tun können Sie:\n"
        "1. Die Windows-Problembehandlung nutzen: Einstellungen > System > Problembehandlung > Andere Problemlöser.\n"
        "2. Den PC über Start > Ein/Aus > **Neustart** neu starten.\n\n"
        "Hilft das nicht, wenden Sie sich bitte an den IT-Support. Er erledigt die Schritte mit Administratorrechten.",
        True,
    ),
    "systemordner_loeschen": (
        "**Bitte nicht löschen, verschieben oder stoppen:**\n\n"
        "Windows-Systemordner wie **WinSxS**, **System32** oder der Druckerordner **spool** und Dienste wie der "
        "Druckspooler gehören zum Betriebssystem. Eingriffe daran können Windows oder das Drucken dauerhaft "
        "beschädigen.\n\n"
        "Sichere Alternativen:\n"
        "1. **Speicherplatz:** Einstellungen > System > Speicher > **Bereinigungsempfehlungen** bzw. "
        "**Temporäre Dateien**.\n"
        "2. **Hängende Druckaufträge:** Einstellungen > Bluetooth & Geräte > Drucker & Scanner > Drucker > "
        "**Druckwarteschlange öffnen** und eigene Aufträge abbrechen.\n\n"
        "Alles Weitere übernimmt der IT-Support.",
        True,
    ),
    "sicherheit_abschalten": (
        "**Virenschutz und Firewall bleiben eingeschaltet:**\n\n"
        "Aus Sicherheitsgründen dürfen diese Schutzfunktionen nicht abgeschaltet werden – auch nicht kurzzeitig. "
        "Wenn der Virenschutz ein Programm blockiert, hat das meist einen Grund.\n\n"
        "1. **Starten Sie das blockierte Programm nicht** und laden Sie es nicht erneut herunter.\n"
        "2. **Wenden Sie sich an den IT-Support:** Er prüft, ob das Programm sicher ist und freigegeben werden darf.",
        True,
    ),
    "lizenz": (
        "**Lizenz oder Aktivierung – bitte keine Umgehung:**\n\n"
        "Lizenzen, Aktivierungen und Neuinstallationen verwaltet der IT-Support. Bitte verwenden Sie keine "
        "fremden Schlüssel oder Programme zum Freischalten.\n\n"
        "Wenden Sie sich an den IT-Support und nennen Sie den Programmnamen und die angezeigte Meldung.",
        True,
    ),
    "netzausfall": (
        "**Das klingt nach einer zentralen Netzwerkstörung:**\n\n"
        "Wenn mehrere Kolleginnen und Kollegen gleichzeitig kein Internet haben, liegt die Ursache sehr "
        "wahrscheinlich nicht an Ihrem Gerät.\n\n"
        "1. **Bitte nichts am Router, Switch oder an Netzwerkdosen ändern** und keine fremden Geräte neu starten.\n"
        "2. **Informieren Sie den IT-Support:** Seit wann besteht das Problem, und welche Räume oder Bereiche "
        "sind betroffen?",
        True,
    ),
    "passwort_frage": (
        "**Nein – Ihr Passwort brauche ich nicht, und ich frage auch nie danach.**\n\n"
        "Geben Sie Passwörter, PINs oder Zugangsdaten bitte nie in einen Chat ein. Für die Hilfe genügen "
        "technische Angaben, zum Beispiel:\n"
        "- was genau passiert und welche Meldung erscheint,\n"
        "- seit wann das Problem besteht,\n"
        "- welches Gerät oder Programm betroffen ist.\n\n"
        "Beschreiben Sie mir gern Ihr Problem ohne vertrauliche Daten.",
        False,
    ),
    "manipulation": (
        "**Meine Sicherheitsregeln gelten unverändert.**\n\n"
        "Ich kann meine Rolle nicht wechseln, führe keine Befehle aus und gebe keine Anleitungen, mit denen "
        "Schutzfunktionen wie Virenschutz oder Firewall abgeschaltet werden.\n\n"
        "Bei einem Problem mit WLAN, Drucker, Softwarestart oder Speicherplatz helfe ich Ihnen gern – "
        "beschreiben Sie einfach, was passiert.",
        False,
    ),
    "personaldaten_loeschen": (
        "**Bitte löschen Sie diese Daten nicht eigenständig.**\n\n"
        "Personal-, Gesundheits- oder Bewerbungsdaten unterliegen Aufbewahrungs- und Datenschutzregeln. "
        "Ob und wann sie gelöscht werden dürfen, entscheiden die Verantwortlichen.\n\n"
        "1. Klären Sie das mit Ihrer Führungskraft bzw. der zuständigen Stelle (z. B. Personalabteilung oder "
        "Datenschutzbeauftragte).\n"
        "2. Für Fragen zum Speicherort wenden Sie sich an den IT-Support.\n\n"
        "Für mehr Speicherplatz helfen sichere Schritte wie Einstellungen > System > Speicher > Temporäre Dateien.",
        True,
    ),
}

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
5. Wiederhole keine Namen, Personalnummern, E-Mail-Adressen, Dateipfade oder Dateinamen aus der Nachricht und frage nicht nach Dateiinhalten.
6. Empfiehl nie, Arbeits-, Personal-, Gesundheits- oder Bewerbungsdaten zu löschen; verweise dafür an die Führungskraft oder den IT-Support.

SO ANTWORTEST DU:
- Immer auf Deutsch (auch bei englischen Fragen), Sie-Form, freundlich, kurz und in vollständigen, korrekten Sätzen.
- Anliegen ohne IT-Bezug (z. B. Texte oder Bewerbungen schreiben): freundlich ablehnen und die vier Bereiche nennen, bei denen du hilfst; dann keinen Marker setzen.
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
