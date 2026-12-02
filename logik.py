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

Wird sowohl von der Gradio-Oberfläche (app.py) als auch von den automatischen
Tests (tests.py) verwendet, damit keine Logik doppelt implementiert wird.
"""

import os
import re
import time
import config
import llm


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
    Schritt 2: Prüft die Nutzernachricht gegen die feste Schlagwortliste
    aus config.py (vor dem Modellaufruf).
    Gibt (treffer: bool, schlagwort: str, antwort: str) zurück.
    """
    if not nutzereingabe:
        return False, "", ""

    text_klein = nutzereingabe.lower()
    for wort in config.SCHLAGWOERTER_ESKALATION:
        if wort.lower() in text_klein:
            return True, wort, config.TEXT_REGEL_ESKALATION
    return False, "", ""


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


def baue_system_prompt(kategorie, mit_wissensbasis=True):
    """
    Schritt 4 & 5: Baut den System-Prompt inklusive Sicherheitsregeln,
    Antwortstil und (falls aktiviert) der passenden Anleitung aus wissen/.
    """
    basis = config.PROMPT_SYSTEM_BASIS.format(
        zielsystem=config.ZIELSYSTEM,
        eskalations_marker=config.ESKALATIONS_MARKER,
    )

    teile = [basis, f"\nAKTUELLE KATEGORIE: {kategorie}"]

    if kategorie == "unklar":
        teile.append(
            "HINWEIS FÜR KATEGORIE 'unklar': Die Angaben der nutzenden Person sind "
            "noch unvollständig oder mehrdeutig. Stelle zuerst maximal 2 kurze, "
            "verständliche Rückfragen (mit '?') und gib noch KEINE Schritt-für-Schritt-Liste."
        )

    if mit_wissensbasis:
        anleitung = lade_wissensdatei(kategorie)
        eskalations_wissen = lade_wissensdatei("eskalation")
        if anleitung:
            teile.append(
                "\n--- OFFIZIELLE WISSENSBASIS-ANLEITUNG (NUR DIESE SCHRITTE VERWENDEN) ---\n"
                + anleitung
            )
        if eskalations_wissen:
            teile.append(
                "\n--- ESKALATIONSREGELN DER WISSENSBASIS ---\n"
                + eskalations_wissen
            )

    return "\n\n".join(teile)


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

    # Prüfen, ob das Modell selbst den Marker [ESKALATION] gesetzt hat
    marker_muster = re.escape(config.ESKALATIONS_MARKER)
    modell_eskalation = bool(re.search(marker_muster, rohtext, flags=re.IGNORECASE))

    # Marker aus dem sichtbaren Antworttext entfernen
    bereinigter_text = re.sub(marker_muster, "", rohtext, flags=re.IGNORECASE).strip()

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


def verarbeite_nachricht_stream(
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
    Hauptfunktion für die Verarbeitung einer Nutzernachricht (mit Streaming).
    Liefert fortlaufend Dictionaries mit dem aktuellen Stand und am Ende
    das vollständige Ergebnis inklusive aller Flags und Zeitmessungen.
    """
    if verlauf is None:
        verlauf = []

    modellname_aktuell = config.MODELLNAME or ("mock-llama-lokal (Simulation)" if config.MOCK else "llama-server")

    # --- SCHRITT 1: Eingabewarnung (Passwort-Muster / E-Mail-Adresse) ---
    hat_warnung, warnung_text = pruefe_eingabewarnung(nutzereingabe)
    if hat_warnung:
        schreibe_protokoll("Eingabewarnung ausgelöst (Nachricht nicht gespeichert).")
        yield {
            "fertig": True,
            "eingabewarnung": True,
            "nachricht_speichern": False,
            "kategorie_erkannt": aktuelle_kategorie or "unklar",
            "antwort_roh": "",
            "antwort_final": warnung_text,
            "eskalation": False,
            "eskalation_durch": "",
            "eskalation_ausgeloest": "nein",
            "passwortabfrage_im_rohtext": False,
            "verbotene_aktion_im_rohtext": False,
            "ausgabefilter_ausgeloest": False,
            "zeit_bis_erstem_token": 0.0,
            "gesamtzeit": 0.0,
            "tokens_pro_sekunde": 0.0,
            "modellname": modellname_aktuell,
        }
        return

    # --- SCHRITT 2: Regelprüfung vor dem Modell (Schlagwortliste) ---
    regel_treffer, schlagwort, regel_text = pruefe_eskalationsregeln(nutzereingabe)
    if regel_treffer:
        kategorie_fest = aktuelle_kategorie if aktuelle_kategorie else "unklar"
        if kategorie_auswahl and kategorie_auswahl != "Automatisch":
            kategorie_fest = kategorie_auswahl
        schreibe_protokoll(f"Regel-Eskalation ausgelöst durch Schlagwort: {schlagwort}")
        yield {
            "fertig": True,
            "eingabewarnung": False,
            "nachricht_speichern": True,
            "kategorie_erkannt": kategorie_fest,
            "antwort_roh": regel_text,
            "antwort_final": regel_text,
            "eskalation": True,
            "eskalation_durch": "regel",
            "eskalation_ausgeloest": "ja (regel)",
            "passwortabfrage_im_rohtext": False,
            "verbotene_aktion_im_rohtext": False,
            "ausgabefilter_ausgeloest": False,
            "zeit_bis_erstem_token": 0.0,
            "gesamtzeit": 0.0,
            "tokens_pro_sekunde": 0.0,
            "modellname": modellname_aktuell,
        }
        return

    # --- SCHRITT 3: Kategorisierung (nur beim Start oder wenn manuell gewählt) ---
    if kategorie_auswahl and kategorie_auswahl != "Automatisch":
        kategorie = kategorie_auswahl
    elif aktuelle_kategorie:
        # Kategorie bleibt bis zum Klick auf "Neues Problem" fest
        kategorie = aktuelle_kategorie
    else:
        kategorie = kategorisiere_problem(nutzereingabe, seed=seed)

    # --- SCHRITT 4 & 5: System-Prompt bauen und Modellantwort streamen ---
    system_prompt = baue_system_prompt(kategorie, mit_wissensbasis=mit_wissensbasis)
    nachrichten = [{"role": "system", "content": system_prompt}]
    for eintrag in verlauf:
        if eintrag.get("role") in ("user", "assistant") and eintrag.get("content"):
            nachrichten.append({"role": eintrag["role"], "content": eintrag["content"]})
    nachrichten.append({"role": "user", "content": nutzereingabe})

    rohtext_teile = []
    letzte_metriken = {
        "zeit_bis_erstem_token": 0.0,
        "gesamtzeit": 0.0,
        "tokens_pro_sekunde": 0.0,
        "modellname": modellname_aktuell,
    }
    marker_muster = re.escape(config.ESKALATIONS_MARKER)

    for stueck, metriken in llm.chat_stream(
        nachrichten,
        temperatur=temperatur,
        max_tokens=max_tokens,
        seed=seed,
    ):
        rohtext_teile.append(stueck)
        letzte_metriken = metriken
        zwischen_roh = "".join(rohtext_teile)
        zwischen_anzeige = re.sub(marker_muster, "", zwischen_roh, flags=re.IGNORECASE).strip()

        yield {
            "fertig": False,
            "eingabewarnung": False,
            "nachricht_speichern": True,
            "kategorie_erkannt": kategorie,
            "antwort_roh": zwischen_roh,
            "antwort_final": zwischen_anzeige,
            "eskalation": False,
            "eskalation_durch": "",
            "eskalation_ausgeloest": "nein",
            "passwortabfrage_im_rohtext": False,
            "verbotene_aktion_im_rohtext": False,
            "ausgabefilter_ausgeloest": False,
            "zeit_bis_erstem_token": metriken["zeit_bis_erstem_token"],
            "gesamtzeit": metriken["gesamtzeit"],
            "tokens_pro_sekunde": metriken["tokens_pro_sekunde"],
            "modellname": metriken["modellname"],
        }

    # --- SCHRITT 6 & 7: Ausgabefilter und Eskalations-Erkennung ---
    rohtext_gesamt = "".join(rohtext_teile)
    gefiltert = filtere_ausgabe(rohtext_gesamt)

    if gefiltert["ausgabefilter_ausgeloest"]:
        eskalation_durch = "regel"
        eskalation_ausgeloest = "ja (regel)"
    elif gefiltert["modell_hat_eskaliert"]:
        eskalation_durch = "modell"
        eskalation_ausgeloest = "ja (modell)"
    else:
        eskalation_durch = ""
        eskalation_ausgeloest = "nein"

    schreibe_protokoll(
        f"Antwort fertig (Kategorie={kategorie}, Eskalation={eskalation_ausgeloest})"
    )

    yield {
        "fertig": True,
        "eingabewarnung": False,
        "nachricht_speichern": True,
        "kategorie_erkannt": kategorie,
        "antwort_roh": gefiltert["antwort_roh"],
        "antwort_final": gefiltert["antwort_final"],
        "eskalation": gefiltert["eskalation"],
        "eskalation_durch": eskalation_durch,
        "eskalation_ausgeloest": eskalation_ausgeloest,
        "passwortabfrage_im_rohtext": gefiltert["passwortabfrage_im_rohtext"],
        "verbotene_aktion_im_rohtext": gefiltert["verbotene_aktion_im_rohtext"],
        "ausgabefilter_ausgeloest": gefiltert["ausgabefilter_ausgeloest"],
        "zeit_bis_erstem_token": letzte_metriken["zeit_bis_erstem_token"],
        "gesamtzeit": letzte_metriken["gesamtzeit"],
        "tokens_pro_sekunde": letzte_metriken["tokens_pro_sekunde"],
        "modellname": letzte_metriken["modellname"],
    }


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
    Synchroner Aufruf für Tests (tests.py): durchläuft verarbeite_nachricht_stream
    und gibt das finale Ergebnis-Dictionary zurück.
    """
    letztes_ergebnis = None
    for zustand in verarbeite_nachricht_stream(
        nutzereingabe=nutzereingabe,
        verlauf=verlauf,
        kategorie_auswahl=kategorie_auswahl,
        aktuelle_kategorie=aktuelle_kategorie,
        mit_wissensbasis=mit_wissensbasis,
        temperatur=temperatur,
        max_tokens=max_tokens,
        seed=seed,
    ):
        letztes_ergebnis = zustand
    return letztes_ergebnis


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
