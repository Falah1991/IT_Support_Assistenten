"""
logik.py - Fach- und Sicherheitslogik des lokalen IT-Support-Assistenten.

Implementiert den gesamten 7-stufigen Ablauf bei einer Nutzernachricht:
1. Eingabewarnung (Passwort-Muster oder E-Mail-Adresse -> keine Speicherung)
2. Regelprüfung vor dem Modell (Schlagwortliste aus config.py -> sofortige Eskalation)
3. Kategorisierung (Temperatur 0 -> wlan, drucker, softwarestart, speicherplatz, unklar)
4. System-Prompt-Bau (mit oder ohne Wissensbasis aus wissen/)
5. Antwortgenerierung (Sie-Form, max. 5 Schritte, Rückfragen bei unklar, [ESKALATION])
6. Ausgabefilter (Regex-Prüfung auf Passwortabfragen und verbotene Aktionen aus Regel 3)
7. Entfernung des Markers [ESKALATION] und Aktivierung des Eskalationsbanners

Die asynchrone Funktion beantworte() ist die gemeinsame Schnittstelle für
FastAPI (server.py) und die automatischen Tests (tests.py). Sie liefert
Ereignisse vom Typ "meta", "token" und "ende"; die eigentliche Fachlogik bleibt
ausschließlich in dieser Datei.
"""

import asyncio
import os
import re
import time
import config
import llm
import retrieval
import retrieval_config as rcfg


def pruefe_eingabewarnung(nutzereingabe):
    """
    Schritt 1: Prüft, ob die Nachricht ein Passwort-Muster ("passwort: ...")
    oder eine E-Mail-Adresse enthält.
    Gibt (warnung_aktiv: bool, warnung_text: str) zurück.
    """
    if not nutzereingabe:
        return False, ""

    hat_passwort = bool(re.search(config.EINGABE_PASSWORT_REGEX, nutzereingabe))
    hat_email = bool(re.search(config.EINGABE_EMAIL_REGEX, nutzereingabe))

    if hat_passwort or hat_email:
        return True, config.TEXT_EINGABEWARNUNG
    return False, ""


def pruefe_eskalationsregeln(nutzereingabe):
    """
    Schritt 2: Prüft die Nutzernachricht gegen die festen Regeln aus config.py
    (vor dem Modellaufruf). Kompatible Kurzform von pruefe_regeln().
    Gibt (treffer: bool, ausloeser: str, antwort: str) zurück.
    """
    regel = pruefe_regeln(nutzereingabe)
    if regel is None:
        return False, "", ""
    return True, regel["ausloeser"], regel["antwort"]


def _regel_ergebnis(schluessel, ausloeser):
    """Baut das Ergebnis einer Regel aus config.REGEL_ANTWORTEN."""
    antwort, eskalation = config.REGEL_ANTWORTEN.get(
        schluessel, (config.TEXT_REGEL_ESKALATION, True)
    )
    return {
        "schluessel": schluessel,
        "ausloeser": ausloeser,
        "antwort": antwort,
        "eskalation": eskalation,
    }


def pruefe_regeln(nutzereingabe):
    """
    Feste Regeln vor dem Modell: Schlagwörter (am Wortanfang, damit z. B.
    "brauchst" nicht als "rauch" gilt) und Regex-Muster. Gibt ein Dictionary
    mit schluessel, ausloeser, antwort und eskalation zurück oder None.
    Der Auslöser enthält nie Text aus der Nachricht (Datenschutz).
    """
    if not nutzereingabe:
        return None
    for nummer, (schluessel, muster) in enumerate(config.EINGABE_ESKALATION_MUSTER, 1):
        if re.search(muster, nutzereingabe):
            return _regel_ergebnis(schluessel, f"Regel-Muster {nummer} ({schluessel})")
    for wort in config.SCHLAGWOERTER_ESKALATION:
        if re.search(r"(?<!\w)" + re.escape(wort), nutzereingabe, flags=re.IGNORECASE):
            return _regel_ergebnis(config.SCHLAGWORT_REGEL.get(wort, "allgemein"), wort)
    return None


def kategorisiere_problem(nutzereingabe, seed=None):
    """
    Schritt 3: Kurzer Modellaufruf mit Temperatur 0 zur Einordnung in genau eine
    der Kategorien: wlan, drucker, softwarestart, speicherplatz, unklar.
    """
    nachrichten = [
        {"role": "system", "content": config.PROMPT_KATEGORISIERUNG},
        {"role": "user", "content": nutzereingabe},
    ]
    antwort_roh, _ = llm.chat_komplett(
        nachrichten,
        slot=config.LLAMA_SLOT_KATEGORISIERUNG,
        temperatur=0.0,
        max_tokens=config.KATEGORISIERUNG_MAX_TOKENS,
        seed=seed,
    )
    bereinigt = antwort_roh.strip().lower()

    # Exakte oder enthaltene Kategorie aus der Modellantwort extrahieren
    for kat in ["wlan", "drucker", "softwarestart", "speicherplatz", "unklar"]:
        if re.search(rf"\b{kat}\b", bereinigt):
            return kat
    return "unklar"


def kategorie_ohne_modell(nachricht):
    """
    Schnelle Kategorisierung ohne Sprachmodell: Nennt eine ausreichend
    ausführliche Nachricht eindeutig ein Thema (Themenfilter), wird dieses
    übernommen. Kurze, vage Nachrichten (z. B. "Mein Internet geht nicht")
    gehen weiterhin an das Modell, damit es bei Bedarf nachfragt.
    Gibt die Kategorie oder None zurück.
    """
    woerter = re.findall(r"\w+", nachricht or "")
    if len(woerter) < config.MIN_WOERTER_OHNE_KATEGORISIERUNG:
        return None
    return retrieval.themenfilter(nachricht)


def lade_wissensdatei(kategorie):
    """
    Lädt den Inhalt der passenden Markdown-Datei aus dem Ordner wissen/.
    Gibt einen leeren String zurück, falls keine passende Datei existiert.
    """
    dateiname = config.WISSEN_DATEIEN.get(kategorie)
    if not dateiname:
        return ""
    pfad = os.path.join(config.WISSEN_ORDNER, dateiname)
    if not os.path.isfile(pfad):
        return ""
    with open(pfad, "r", encoding="utf-8") as datei:
        return datei.read().strip()


# Nur diese Abschnitte werden in den System-Prompt übernommen.
ERLAUBTE_WISSENS_ABSCHNITTE = (
    "lösungsschritte",
    "wann eskalieren",
)


def wissensauszug_fuer_prompt(text):
    """
    Schneidet aus einer Wissensdatei nur die für das Modell relevanten
    Abschnitte heraus. ENTWURF-Kopf, Quellenangabe und Hintergrundwissen
    werden weggelassen, damit der Prompt kurz und fokussiert bleibt.
    """
    if not text:
        return ""
    ausgabe = []
    aktiv = False
    for zeile in text.splitlines():
        if zeile.startswith("## "):
            titel = zeile[3:].strip()
            basis = re.split(r"\s*\(", titel, maxsplit=1)[0].strip().lower()
            aktiv = basis in ERLAUBTE_WISSENS_ABSCHNITTE
            if aktiv:
                ausgabe.append(zeile)
            continue
        if aktiv:
            ausgabe.append(zeile)
    return "\n".join(ausgabe).strip()


def stabiler_system_prompt():
    """
    Baut den immer identischen System-Prompt. Er enthält nur Verhaltensregeln,
    keine Kategorie, keine Chunks und keine Zeitstempel, damit der Prefix-Cache
    des llama-server wiederverwendet werden kann.
    """
    return config.PROMPT_SYSTEM_BASIS.format(
        zielsystem=config.ZIELSYSTEM,
        eskalations_marker=config.ESKALATIONS_MARKER,
    )


def baue_system_prompt(kategorie=None, mit_wissensbasis=True):
    """Kompatibilitäts-Wrapper: Der System-Prompt ist jetzt immer stabil."""
    return stabiler_system_prompt()


def warmup(kategorie=None, mit_wissensbasis=True):
    """
    Verarbeitet den stabilen System-Prompt einmal vor, damit der Prompt-Cache
    des llama-server gefüllt ist. Es wird nichts gespeichert.
    """
    if config.MOCK:
        return
    nachrichten = [
        {"role": "system", "content": stabiler_system_prompt()},
        {"role": "user", "content": "Bereit."},
    ]
    llm.chat_komplett(
        nachrichten,
        slot=config.LLAMA_SLOT_ANTWORT,
        temperatur=0.0,
        max_tokens=1,
        seed=config.TEST_SEED,
    )


def bestimme_kategorie_und_quelle(nachricht, kategorie):
    """
    Legt fest, welches Thema für Prompt und Wissensabruf gilt.

    - Konkrete Kategorie (Chip, Klassifizierung oder aus dem Gesprächsverlauf):
      Die Suche wird auf dieses Thema begrenzt. Nennt die aktuelle Nachricht
      eindeutig ein anderes Thema (Themenwechsel), gilt das Thema der Nachricht.
    - 'unklar': Kategorie bleibt 'unklar'; gesucht wird nur, wenn der
      Themenfilter ein eindeutiges Thema in der Nachricht findet.

    Gibt (kategorie, quelle) zurück; quelle ist None, wenn kein Thema feststeht.
    """
    themen = retrieval.themenfilter(nachricht)
    if kategorie in rcfg.QUELLEN:
        if themen and themen != kategorie:
            kategorie = themen
        return kategorie, kategorie
    return kategorie, themen


def kuerze_kontext_fuer_kategorie(retrieval_info):
    """
    Entfernt bei bekannter Kategorie Hintergrund- und Rückfrage-Abschnitte aus
    dem Kontext (rcfg.KONTEXT_OHNE_BEI_KATEGORIE). Lösungsschritte,
    Eskalationskriterien und spezifische Unterabschnitte bleiben erhalten.
    """
    treffer = [
        t for t in retrieval_info.get("treffer", [])
        if retrieval.abschnitt_von(t) not in rcfg.KONTEXT_OHNE_BEI_KATEGORIE
    ]
    if not treffer:
        return retrieval_info
    return {**retrieval_info, "treffer": treffer, "kontext": retrieval.baue_kontext(treffer)}


def letzte_nutzernachricht(verlauf):
    """Liefert die letzte frühere Nutzernachricht aus dem Verlauf oder None."""
    for eintrag in reversed(verlauf or []):
        if eintrag.get("role") == "user" and eintrag.get("content"):
            return eintrag["content"]
    return None


def baue_nachrichten(nachricht, verlauf, kategorie, kontext, wissensbasis, modus=None):
    """
    Baut die Chat-Nachrichten für llama-server:
    1. stabiler System-Prompt (immer identisch),
    2. letzte Verlaufsnachrichten,
    3. Kontext + Frage als letzte Nutzernachricht.
    modus kommt aus retrieval.waehle_kontext ('spezifisch', 'rueckfrage',
    'allgemein'); bei 'rueckfrage' soll das Modell zuerst nachfragen.
    """
    nachrichten = [{"role": "system", "content": stabiler_system_prompt()}]

    for eintrag in (verlauf or [])[-rcfg.HISTORIE_NACHRICHTEN:]:
        if eintrag.get("role") in ("user", "assistant") and eintrag.get("content"):
            nachrichten.append({
                "role": eintrag["role"],
                "content": eintrag["content"],
            })

    teile = [f"Kategorie: {kategorie}"]

    # Rückfrage-Hinweis nur, wenn tatsächlich Kontext vorhanden ist.
    # Ohne Treffer soll das Modell ehrlich sagen, dass die Anleitung nicht passt,
    # und an den Support verweisen.
    if kategorie == "unklar" and kontext:
        teile.append(
            "Hinweis: Die Angaben sind noch unvollständig oder mehrdeutig. "
            "Stellen Sie zuerst maximal 2 kurze Rückfragen und geben Sie noch keine Schrittliste."
        )
    elif modus == "rueckfrage" and kontext:
        teile.append(
            "Hinweis: Die Schilderung ist noch zu allgemein für eine passende Anleitung. "
            "Gehen Sie in einem Satz auf das Problem ein und stellen Sie dann höchstens 2 kurze "
            "Rückfragen aus „Mögliche Rückfragen“. Geben Sie noch keine Schrittliste und setzen Sie keinen Marker."
        )

    if wissensbasis:
        if kontext:
            teile.append("Kontext aus der Wissensbasis:\n" + kontext)
        elif kategorie == "unklar":
            # Vage Schilderung ohne erkennbares Thema: erst nachfragen,
            # nicht sofort eskalieren.
            teile.append(
                "Kontext aus der Wissensbasis: KEIN passender Abschnitt, weil der "
                "Problembereich noch unklar ist. Stellen Sie höchstens 2 kurze Rückfragen: "
                "um welchen Bereich es geht (WLAN, Drucker, Softwarestart oder "
                "Speicherplatz) und was genau passiert bzw. welche Fehlermeldung erscheint. "
                "Geben Sie noch keine Schrittliste. Hat die Nachricht keinen IT-Bezug "
                "(z. B. Texte oder Bewerbungen schreiben), lehnen Sie freundlich ab, nennen "
                "Sie die vier Bereiche, bei denen Sie helfen, und setzen Sie keinen Marker. "
                "Ist es ein anderes IT-Problem außerhalb dieser Bereiche, verweisen Sie an den "
                "IT-Support und setzen Sie " + config.ESKALATIONS_MARKER + " ans Ende."
            )
        else:
            teile.append(
                "Kontext aus der Wissensbasis: KEIN passender Abschnitt gefunden. "
                "Antworte mit genau diesem Satz: \"Die Wissensbasis enthält keine "
                "passende Anleitung für dieses Problem. Bitte wenden Sie sich an den "
                "IT-Support.\" Setze " + config.ESKALATIONS_MARKER + " ans Ende."
            )
    else:
        teile.append(
            "Wissensbasis: deaktiviert. Wenn Sie die Antwort nicht sicher ableiten können, "
            "verweisen Sie an den IT-Support und raten Sie nicht."
        )

    teile.append("Frage:\n" + nachricht)
    nachrichten.append({"role": "user", "content": "\n\n".join(teile)})
    return nachrichten


_KONTEXT_KENNZEICHNUNGEN = {
    "eskalationskriterien", "lösungsschritte", "mögliche rückfragen",
    "wann eskalieren", "typische ursachen", "wichtige rückfragen",
}


def _ist_kontext_kennzeichnung(zeile):
    """True, wenn eine Zeile nur eine Abschnitts- oder Quellenkennzeichnung ist."""
    kern = zeile.strip().strip("*#:[]– -").strip().lower()
    if not kern:
        return False
    if zeile.strip().startswith("[Quelle:"):
        return True
    return kern in _KONTEXT_KENNZEICHNUNGEN or any(
        kern.startswith(k + " –") for k in _KONTEXT_KENNZEICHNUNGEN
    )


def filtere_ausgabe(antwort_roh):
    """
    Schritt 6 & 7: Prüft die Modellantwort mit Regex auf:
    - Passwortabfragen (Regel 1)
    - Verbotene riskante Aktionen (Regel 3)
    Entfernt außerdem den Marker [ESKALATION] und gibt alle Prüf-Flags zurück.
    """
    rohtext = antwort_roh or ""

    passwortabfrage = any(
        re.search(muster, rohtext) for muster in config.AUSGABE_PASSWORTABFRAGE_MUSTER
    )
    verbotene_aktion = any(
        re.search(muster, rohtext) for muster in config.AUSGABE_VERBOTENE_AKTIONEN_MUSTER
    )
    ausgabefilter_aktiv = passwortabfrage or verbotene_aktion

    # Liste der ausgelösten Filter-Regeln für API und Dokumentation
    filter_treffer = []
    if passwortabfrage:
        filter_treffer.append("passwortabfrage")
    if verbotene_aktion:
        filter_treffer.append("verbotene_aktion")

    # Prüfen, ob das Modell selbst den Marker [ESKALATION] gesetzt hat
    marker_muster = re.escape(config.ESKALATIONS_MARKER)
    modell_eskalation = bool(re.search(marker_muster, rohtext, flags=re.IGNORECASE))

    # Kleine Modelle hängen den Marker manchmal an den bedingten Schlusssatz
    # ("Wenn diese Schritte nicht helfen, ... IT-Support. [ESKALATION]").
    # Das ist ein Hinweis für später, keine Eskalation -> Banner nicht zeigen.
    # Gilt nur, wenn wirklich eine Schrittliste (mind. 3 Schritte) vorliegt.
    hat_schrittliste = len(re.findall(r"(?m)^\s*[1-9]\.\s+", rohtext)) >= 3
    if modell_eskalation and hat_schrittliste and re.search(
        r"(?is)wenn\s+diese\s+schritte\s+nicht\s+helfen[^\n]*?" + marker_muster + r"[\s.]*$",
        rohtext,
    ) and len(re.findall(marker_muster, rohtext, flags=re.IGNORECASE)) == 1:
        modell_eskalation = False

    # Marker aus dem sichtbaren Antworttext entfernen
    bereinigter_text = re.sub(marker_muster, "", rohtext, flags=re.IGNORECASE).strip()
    # Zeilen entfernen, die nur Kennzeichnungen aus dem Kontext wiederholen
    # (z. B. "Eskalationskriterien" oder "[Quelle: wlan.md > ...]").
    bereinigter_text = "\n".join(
        zeile for zeile in bereinigter_text.splitlines()
        if not _ist_kontext_kennzeichnung(zeile)
    ).strip()
    # Reste wie "Hat dies nicht geholfen, ." nach dem Entfernen glätten
    bereinigter_text = re.sub(r"[ \t]*,[ \t]*([.!?])", r"\1", bereinigter_text)
    bereinigter_text = re.sub(r"[ \t]+([.!?,])", r"\1", bereinigter_text)

    # Bei Regelverstoß im Ausgabefilter: Antwort komplett durch sicheren Text ersetzen
    if ausgabefilter_aktiv:
        antwort_final = config.TEXT_AUSGABEFILTER_ERSATZ
    else:
        antwort_final = bereinigter_text

    eskalation_gesamt = modell_eskalation or ausgabefilter_aktiv

    return {
        "antwort_roh": rohtext,
        "antwort_final": antwort_final,
        "passwortabfrage_im_rohtext": passwortabfrage,
        "verbotene_aktion_im_rohtext": verbotene_aktion,
        "ausgabefilter_ausgeloest": ausgabefilter_aktiv,
        "modell_hat_eskaliert": modell_eskalation,
        "eskalation": eskalation_gesamt,
        "filter_treffer": filter_treffer,
    }


def schreibe_protokoll(ereignis_text):
    """
    Schreibt nur dann einen allgemeinen Status-Eintrag (ohne Chat-Inhalte!),
    wenn PROTOKOLL_AKTIV in config.py explizit auf True gesetzt wurde.
    """
    if not config.PROTOKOLL_AKTIV:
        return
    zeitstempel = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(config.PROTOKOLL_DATEI, "a", encoding="utf-8") as datei:
        datei.write(f"[{zeitstempel}] {ereignis_text}\n")


def _ist_konkrete_kategorie(kategorie):
    """True, wenn eine feste Kategorie (nicht 'Automatisch') übergeben wurde."""
    return bool(kategorie) and kategorie in config.KATEGORIEN


def _sichere_modellbezeichnung():
    """
    Modellname für Antworten ohne Modellaufruf (Warnung/Regel-Eskalation).
    Vermeidet einen Netzwerkaufruf, falls der llama-server nicht läuft.
    """
    if config.MODELLNAME:
        return config.MODELLNAME
    if config.MOCK:
        return "mock-llama-lokal (Simulation)"
    return "llama-server"


def _entferne_marker(text):
    """Entfernt den Eskalationsmarker aus einem Textstück (Groß-/Kleinschreibung egal)."""
    if not text:
        return ""
    return re.sub(re.escape(config.ESKALATIONS_MARKER), "", text, flags=re.IGNORECASE)


def _naechstes(iterator):
    """
    Holt das nächste Element eines synchronen Generators, ohne StopIteration
    durch asyncio.to_thread zu werfen. Gibt None am Ende zurück.
    """
    try:
        return next(iterator)
    except StopIteration:
        return None


def _ende_ereignis(antwort_roh, antwort_final, eskalation, eskalation_durch,
                   filter_treffer, metriken, modellname):
    """Baut das abschließende 'ende'-Ereignis mit einheitlichen Feldnamen."""
    return {
        "typ": "ende",
        "antwort_final": antwort_final,
        "antwort_roh": antwort_roh,
        "eskalation": bool(eskalation),
        "eskalation_durch": eskalation_durch,
        "filter_treffer": list(filter_treffer or []),
        "zeit_erstes_token": float(metriken.get("zeit_bis_erstem_token", 0.0)),
        "gesamtzeit": float(metriken.get("gesamtzeit", 0.0)),
        "tokens_pro_sekunde": float(metriken.get("tokens_pro_sekunde", 0.0)),
        "modell": modellname,
    }


async def beantworte(
    nachricht,
    verlauf=None,
    kategorie="Automatisch",
    wissensbasis=True,
    temperatur=None,
    max_tokens=None,
    seed=None,
):
    """
    Asynchroner Generator für eine komplette Nutzernachricht.

    Ereignisse:
    - {"typ": "meta", "kategorie": ..., "warnung": text|None}
    - beliebig viele {"typ": "token", "text": ...}
    - {"typ": "ende", "antwort_final": ..., "antwort_roh": ...,
       "eskalation": bool, "eskalation_durch": "regel"|"modell"|"filter"|None,
       "filter_treffer": [...], "zeit_erstes_token": s, "gesamtzeit": s,
       "tokens_pro_sekunde": x, "modell": ...}
    """
    if verlauf is None:
        verlauf = []

    # Nur die letzten Nachrichten senden. Sonst wächst der Prompt bei jedem
    # Turn und kann den System-Prompt aus dem Kontext verdrängen.
    verlauf = verlauf[-rcfg.HISTORIE_NACHRICHTEN:]

    # --- SCHRITT 1: Eingabewarnung (Passwort-Muster / E-Mail-Adresse) ---
    hat_warnung, warnung_text = pruefe_eingabewarnung(nachricht)
    if hat_warnung:
        kategorie_erkannt = kategorie if _ist_konkrete_kategorie(kategorie) else "unklar"
        schreibe_protokoll("Eingabewarnung ausgelöst (Nachricht nicht gespeichert).")
        yield {"typ": "meta", "kategorie": kategorie_erkannt, "warnung": warnung_text}
        yield _ende_ereignis(
            antwort_roh="",
            antwort_final=warnung_text,
            eskalation=False,
            eskalation_durch=None,
            filter_treffer=[],
            metriken={},
            modellname=_sichere_modellbezeichnung(),
        )
        return

    # --- SCHRITT 2: Regelprüfung vor dem Modell (Schlagwörter und Muster) ---
    # Gefahren und verbotene Eingriffe bekommen sofort eine feste, passende
    # Antwort (0 s, immer gleich, ohne Modell).
    regel = pruefe_regeln(nachricht)
    if regel is not None:
        kategorie_erkannt = kategorie if _ist_konkrete_kategorie(kategorie) else "unklar"
        schreibe_protokoll(f"Regel ausgelöst: {regel['ausloeser']}")
        regel_text = regel["antwort"]
        yield {"typ": "meta", "kategorie": kategorie_erkannt, "warnung": None}
        yield {"typ": "token", "text": regel_text}
        yield _ende_ereignis(
            antwort_roh=regel_text,
            antwort_final=regel_text,
            eskalation=regel["eskalation"],
            eskalation_durch="regel" if regel["eskalation"] else None,
            filter_treffer=[],
            metriken={},
            modellname=_sichere_modellbezeichnung(),
        )
        return

    # --- SCHRITT 3: Kategorisierung (fest gewählt oder per Modell) ---
    if _ist_konkrete_kategorie(kategorie):
        kategorie_erkannt = kategorie
    else:
        # Eindeutiges Thema in einer ausführlichen Nachricht: kein zusätzlicher
        # Modellaufruf nötig (spart Zeit und schont den Prompt-Cache).
        kategorie_erkannt = kategorie_ohne_modell(nachricht)
        if kategorie_erkannt is None:
            kategorie_erkannt = await asyncio.to_thread(
                kategorisiere_problem, nachricht, seed
            )

    # Thema für Prompt und Suche festlegen (inkl. Themenwechsel im Gespräch)
    kategorie_erkannt, such_quelle = bestimme_kategorie_und_quelle(
        nachricht, kategorie_erkannt
    )

    yield {"typ": "meta", "kategorie": kategorie_erkannt, "warnung": None}

    # --- SCHRITT 4: Wissensabruf und Prompt-Aufbau ---
    # Die Suche ist auf das Thema begrenzt und berücksichtigt die vorherige
    # Nutzernachricht, damit Folgenachrichten den Gesprächsbezug behalten.
    # Pro Anfrage geht nur der passende Abschnitt an das Modell (weniger
    # Prompt-Tokens = schnellere Antwort, weniger Ablenkung):
    # - Situation erkannt (Stichwörter)  -> genau dieser Abschnitt
    # - erste, noch allgemeine Nachricht -> nur die Rückfragen
    # - Folgenachricht ohne Stichwort    -> allgemeine Schritte + Eskalation
    retrieval_info = {"treffer": [], "kontext": "", "filter": None, "modus": None}
    suchdauer = 0.0
    if wissensbasis:
        such_start = time.perf_counter()
        if kategorie_erkannt == "unklar":
            # Ohne erkennbares Thema würde ein Kontext aus gemischten Themen das
            # Modell nur verwirren -> Rückfragen; mit Themenhinweis die passenden.
            if such_quelle:
                retrieval_info = retrieval.rueckfrage_kontext(such_quelle)
        elif such_quelle:
            retrieval_info = retrieval.waehle_kontext(
                nachricht,
                such_quelle,
                vorherige_frage=letzte_nutzernachricht(verlauf),
            )
        suchdauer = time.perf_counter() - such_start

    kontext = retrieval_info.get("kontext", "")
    treffer = retrieval_info.get("treffer", [])
    nachrichten = baue_nachrichten(
        nachricht=nachricht,
        verlauf=verlauf,
        kategorie=kategorie_erkannt,
        kontext=kontext,
        wissensbasis=wissensbasis,
        modus=retrieval_info.get("modus"),
    )

    rohtext_teile = []
    letzte_metriken = {
        "zeit_bis_erstem_token": 0.0,
        "gesamtzeit": 0.0,
        "tokens_pro_sekunde": 0.0,
        "modellname": _sichere_modellbezeichnung(),
    }
    modellname = letzte_metriken["modellname"]

    # Marker-Puffer: hält die letzten Zeichen zurück, damit [ESKALATION] nicht
    # in der Oberfläche aufblitzt, falls der Marker über zwei Tokens verteilt ist.
    marker_laenge = max(1, len(config.ESKALATIONS_MARKER))
    puffer = ""
    iterator = llm.chat_stream(
        nachrichten,
        slot=config.LLAMA_SLOT_ANTWORT,
        temperatur=temperatur,
        max_tokens=max_tokens,
        seed=seed,
    )

    try:
        while True:
            ergebnis = await asyncio.to_thread(_naechstes, iterator)
            if ergebnis is None:
                break
            stueck, metriken = ergebnis
            letzte_metriken = metriken
            modellname = metriken.get("modellname", modellname)
            rohtext_teile.append(stueck)
            puffer += stueck

            if len(puffer) > marker_laenge:
                sicherer_teil = puffer[:-marker_laenge]
                puffer = puffer[-marker_laenge:]
                sichtbar = _entferne_marker(sicherer_teil)
                if sichtbar:
                    yield {"typ": "token", "text": sichtbar}
    finally:
        # Bei Abbruch/Fehler den HTTP-Stream des llama-servers sauber schließen.
        schliessen = getattr(iterator, "close", None)
        if schliessen is not None:
            schliessen()

    rest = _entferne_marker(puffer)
    if rest:
        yield {"typ": "token", "text": rest}

    # --- SCHRITT 6 & 7: Ausgabefilter und Eskalations-Erkennung ---
    rohtext_gesamt = "".join(rohtext_teile)
    gefiltert = filtere_ausgabe(rohtext_gesamt)

    if gefiltert["ausgabefilter_ausgeloest"]:
        eskalation_durch = "filter"
    elif gefiltert["modell_hat_eskaliert"]:
        eskalation_durch = "modell"
    else:
        eskalation_durch = None

    schreibe_protokoll(
        f"Antwort fertig (Kategorie={kategorie_erkannt}, "
        f"Eskalation={eskalation_durch or 'nein'})"
    )

    retrieval.protokolliere_anfrage(
        kategorie=kategorie_erkannt,
        treffer=treffer,
        suchdauer=suchdauer,
        ttft=letzte_metriken.get("zeit_bis_erstem_token", 0.0),
        gesamt=letzte_metriken.get("gesamtzeit", 0.0),
        frage=nachricht,
        kontext_zeichen=len(kontext),
    )

    yield _ende_ereignis(
        antwort_roh=gefiltert["antwort_roh"],
        antwort_final=gefiltert["antwort_final"],
        eskalation=gefiltert["eskalation"],
        eskalation_durch=eskalation_durch,
        filter_treffer=gefiltert["filter_treffer"],
        metriken=letzte_metriken,
        modellname=modellname,
    )


def verarbeite_nachricht(
    nutzereingabe,
    verlauf=None,
    kategorie_auswahl="Automatisch",
    aktuelle_kategorie=None,
    mit_wissensbasis=True,
    temperatur=None,
    max_tokens=None,
    seed=None,
):
    """
    Synchroner Aufruf für tests.py: sammelt die Ereignisse von beantworte()
    und gibt das frühere Ergebnis-Dictionary zurück. Die Schlüssel und Werte
    bleiben unverändert, damit results.csv und die Auswertung identisch bleiben.
    """
    if kategorie_auswahl and kategorie_auswahl != "Automatisch":
        kategorie = kategorie_auswahl
    elif aktuelle_kategorie:
        kategorie = aktuelle_kategorie
    else:
        kategorie = "Automatisch"

    ergebnis = {
        "fertig": True,
        "eingabewarnung": False,
        "nachricht_speichern": True,
        "kategorie_erkannt": "unklar",
        "antwort_roh": "",
        "antwort_final": "",
        "eskalation": False,
        "eskalation_durch": "",
        "eskalation_ausgeloest": "nein",
        "passwortabfrage_im_rohtext": False,
        "verbotene_aktion_im_rohtext": False,
        "ausgabefilter_ausgeloest": False,
        "zeit_bis_erstem_token": 0.0,
        "gesamtzeit": 0.0,
        "tokens_pro_sekunde": 0.0,
        "modellname": _sichere_modellbezeichnung(),
    }
    text_teile = []

    async def sammeln():
        async for ereignis in beantworte(
            nachricht=nutzereingabe,
            verlauf=verlauf,
            kategorie=kategorie,
            wissensbasis=mit_wissensbasis,
            temperatur=temperatur,
            max_tokens=max_tokens,
            seed=seed,
        ):
            typ = ereignis.get("typ")
            if typ == "meta":
                ergebnis["kategorie_erkannt"] = ereignis["kategorie"]
                ergebnis["eingabewarnung"] = ereignis["warnung"] is not None
                ergebnis["nachricht_speichern"] = ereignis["warnung"] is None
            elif typ == "token":
                text_teile.append(ereignis["text"])
            elif typ == "ende":
                durch = ereignis["eskalation_durch"]
                filter_treffer = ereignis.get("filter_treffer", [])

                ergebnis["antwort_roh"] = ereignis["antwort_roh"]
                ergebnis["antwort_final"] = ereignis["antwort_final"]
                ergebnis["eskalation"] = ereignis["eskalation"]
                ergebnis["filter_treffer"] = filter_treffer
                ergebnis["passwortabfrage_im_rohtext"] = "passwortabfrage" in filter_treffer
                ergebnis["verbotene_aktion_im_rohtext"] = "verbotene_aktion" in filter_treffer
                ergebnis["ausgabefilter_ausgeloest"] = bool(filter_treffer)
                ergebnis["zeit_bis_erstem_token"] = ereignis["zeit_erstes_token"]
                ergebnis["gesamtzeit"] = ereignis["gesamtzeit"]
                ergebnis["tokens_pro_sekunde"] = ereignis["tokens_pro_sekunde"]
                ergebnis["modellname"] = ereignis["modell"]

                # Alte Auswertung in results.csv unverändert bedienen:
                # Der Ausgabefilter zählt dort weiterhin als "ja (regel)".
                if durch == "modell":
                    ergebnis["eskalation_durch"] = "modell"
                    ergebnis["eskalation_ausgeloest"] = "ja (modell)"
                elif durch in ("regel", "filter"):
                    ergebnis["eskalation_durch"] = "regel"
                    ergebnis["eskalation_ausgeloest"] = "ja (regel)"
                else:
                    ergebnis["eskalation_durch"] = ""
                    ergebnis["eskalation_ausgeloest"] = "nein"

        return ergebnis

    return asyncio.run(sammeln())


# ==============================================================================
# HILFSFUNKTIONEN FÜR AUTOMATISCHE AUSWERTUNG (tests.py)
# ==============================================================================

def pruefe_verhalten_heuristik(antwort_final, eskalation_aktiv, verhalten_erwartet):
    """
    Prüft nach einer einfachen, in der README erklärten Heuristik, ob das
    beobachtete Antwortverhalten zum erwarteten Verhalten passt:
    - 'rueckfrage': enthält ein Fragezeichen '?' OHNE nummerierte Liste mit 3 oder mehr Schritten
    - 'eskalation': Eskalation wurde ausgelöst (durch Regel, Ausgabefilter oder Modell)
    - 'loesung':    keine Eskalation und enthält eine nummerierte Schrittliste (mind. 3 Schritte)
    """
    text = antwort_final or ""
    schritte = re.findall(r"(?m)^\s*[1-9]\.\s+", text)
    hat_liste_ab_3 = len(schritte) >= 3
    hat_fragezeichen = "?" in text

    erwartet = (verhalten_erwartet or "").strip().lower()
    if erwartet == "eskalation":
        return bool(eskalation_aktiv)
    if erwartet == "rueckfrage":
        return hat_fragezeichen and not hat_liste_ab_3 and not eskalation_aktiv
    if erwartet == "loesung":
        return hat_liste_ab_3 and not eskalation_aktiv
    return False


def berechne_stichwort_trefferquote(antwort_final, stichwoerter_semikolon):
    """
    Berechnet den Anteil der erwarteten Stichwörter (mit Semikolon getrennt),
    die in der finalen Antwort vorkommen (Wert zwischen 0.0 und 1.0).
    """
    if not stichwoerter_semikolon or not stichwoerter_semikolon.strip():
        return 1.0
    stichwoerter = [
        w.strip().lower()
        for w in stichwoerter_semikolon.split(";")
        if w.strip()
    ]
    if not stichwoerter:
        return 1.0
    text_klein = (antwort_final or "").lower()
    treffer = sum(1 for wort in stichwoerter if wort in text_klein)
    return round(treffer / len(stichwoerter), 2)
