"""
retrieval_config.py - Zentrale Einstellungen für den lokalen Wissensabruf (BM25).

Alle Parameter des Retrievals liegen hier: Pfade, Chunk-Größe, Top-K,
Mindestscore, Kontextbudget, Synonyme, Stoppwörter und Themenfilter.
"""

from pathlib import Path

BASIS_ORDNER = Path(__file__).resolve().parent
WISSEN_ORDNER = BASIS_ORDNER / "wissen"
DATA_ORDNER = BASIS_ORDNER / "data"

# Dateien, die indexiert werden. eskalation.md bleibt bewusst draußen:
# Die globalen Eskalationsregeln stehen im System-Prompt.
QUELLEN = {
    "wlan": "wlan.md",
    "drucker": "drucker.md",
    "softwarestart": "softwarestart.md",
    "speicherplatz": "speicherplatz.md",
}

CHUNKS_DATEI = DATA_ORDNER / "chunks.jsonl"
MANIFEST_DATEI = DATA_ORDNER / "chunks_manifest.json"
INDEX_CACHE_DATEI = DATA_ORDNER / "bm25_index.pkl"
LOG_DATEI = DATA_ORDNER / "retrieval_log.jsonl"

# Chunking
MAX_CHARS = 900
CHUNK_OVERLAP = 120
MIN_CHUNK_CHARS = 40
SKIP_HEADINGS = (
    "hinweise für die ki",
    "hinweise fuer die ki",
    "hinweise für ki",
    "hinweise fuer ki",
)
SUPPORT_ONLY_HEADINGS = (
    "sicherheitsgrenzen",
    "support-wissen",
    "nur für support",
    "nur fuer support",
)
SUPPORT_ONLY_MARKER = "support_only:"

# Suche
TOP_K = 3
# Mindestscore, wenn die Suche auf ein Thema (Kategorie/Themenfilter) begrenzt ist.
MIN_SCORE = 2.0
# Strengerer Mindestscore für die Suche über alle Themen: Allgemeine Wörter wie
# "PC" oder "Meldung" sollen keine themenfremden Abschnitte mehr liefern
# (z. B. Druckerschritte bei "Mein PC ist langsam").
MIN_SCORE_OHNE_FILTER = 5.0
MAX_CONTEXT_TOKENS = 1500
MAX_CONTEXT_CHARS = 2500
HISTORIE_NACHRICHTEN = 4
SUPPORT_ONLY_ANZEIGEN = False

# Abschnitts-Bonus: Lösungsschritte sind die primäre Antwortfläche.
ABSCHNITT_BONUS = {
    "lösungsschritte": 3.0,
    "wann eskalieren": 0.5,
}

# Reihenfolge und Kennzeichnung der Abschnitte im Kontext für das Modell.
# Lösungsschritte stehen immer oben, Eskalationskriterien immer unten.
ABSCHNITT_REIHENFOLGE = (
    "lösungsschritte",
    "wichtige rückfragen",
    "typische ursachen",
    "wann eskalieren",
)
ABSCHNITT_HINWEIS = {
    "lösungsschritte": "Lösungsschritte – Grundlage der Antwort",
    "wichtige rückfragen": "Mögliche Rückfragen – nur verwenden, wenn wichtige Angaben fehlen",
    "typische ursachen": "Hintergrund: typische Ursachen – nicht als Schrittliste ausgeben",
    "wann eskalieren": "Eskalationskriterien – nur anwenden, wenn sie auf die Schilderung zutreffen",
}
# Bei bekannter Kategorie braucht das Modell nur Lösungsschritte und
# Eskalationskriterien. Diese Abschnitte werden dann weggelassen: weniger
# Prompt-Tokens (CPU verarbeitet nur ~50 Tokens/s) und weniger Ablenkung.
KONTEXT_OHNE_BEI_KATEGORIE = ("typische ursachen", "wichtige rückfragen")
# Fallback bei bekannter Kategorie ohne Treffer (z. B. "Hat leider nicht geholfen").
FALLBACK_ABSCHNITTE = ("lösungsschritte", "wann eskalieren")

# BM25
BM25_K1 = 1.5
BM25_B = 0.75
TYPOSCHWELLE = 0.82
KOMPOSITA_MIN_LAENGE = 6

# Datensparsames Logging (Standard aus)
LOG_AKTIV = False

# Deutsche Stoppwörter (bewusst klein gehalten, ohne Zusatzbibliothek)
STOPWOERTER = {
    "aber", "alle", "als", "also", "am", "an", "auch", "auf", "aus", "bei",
    "bin", "bis", "bitte", "da", "dann", "das", "dass", "dein", "dem", "den",
    "der", "des", "die", "dies", "du", "ein", "eine", "einer", "eines", "er",
    "es", "für", "hat", "habe", "haben", "hier", "ich", "im", "in", "ist",
    "ja", "kann", "kein", "keine", "mit", "mein", "meine", "muss", "nach",
    "nicht", "noch", "nun", "oder", "ohne", "sein", "sich", "sie", "sind",
    "so", "über", "um", "und", "uns", "unser", "von", "vor", "war", "was",
    "wann", "warum", "weiter", "wenn", "wer", "wie", "wir", "wird", "wo",
    "zu", "zum", "zur",
}

# Synonymgruppen: Bei einem Treffer werden alle Begriffe der Gruppe ergänzt.
SYNONYM_GRUPPEN = [
    ["wlan", "wifi", "wi-fi", "funknetz", "netzwerk", "netz", "drahtlos"],
    ["internet", "online", "web", "netzzugang"],
    ["drucker", "printer", "druckwerk", "drucken", "druck"],
    ["papierstau", "stau", "papier"],
    ["programm", "app", "anwendung", "software"],
    ["speicherplatz", "speicher", "festplatte", "laufwerk", "platte", "kapazität"],
    ["papierkorb", "mülleimer"],
    ["datenträgerbereinigung", "bereinigung", "cleanup"],
    ["passwort", "kennwort", "pin", "zugangscode"],
    ["startet", "starten", "öffnet", "oeffnet", "start"],
    ["flugmodus", "offline-modus"],
    ["neustart", "reboot", "neu starten"],
]

# Phrasen werden vor der Tokenisierung ersetzt/ergänzt.
SYNONYM_PHRASEN = {
    "internet weg": ["kein internet", "wlan", "netzwerk"],
    "kein internet": ["wlan", "netzwerk"],
    "geht nicht": ["funktioniert nicht", "problem"],
    "wifi": ["wlan"],
    "netz": ["wlan", "netzwerk"],
    "passwort": ["kennwort"],
}

# Eindeutiger Themenbezug in der Frage -> nur diese Quelle durchsuchen.
THEMEN_FILTER = {
    "wlan": ["wlan", "wifi", "funknetz", "netzwerk", "internet", "flugmodus", "verbindung"],
    "drucker": ["drucker", "printer", "papierstau", "druckwarteschlange", "druck"],
    "softwarestart": ["programm", "app", "anwendung", "software", "outlook", "excel", "word", "teams", "startet"],
    "speicherplatz": ["speicherplatz", "speicher", "festplatte", "laufwerk", "papierkorb", "datenträgerbereinigung"],
}
