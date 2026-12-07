"""
tests.py - Automatisierter Testlauf für den lokalen IT-Support-Assistenten.

Liest die 20 synthetischen Testfälle aus tests.csv, ruft exakt dieselbe Logik
wie das FastAPI-Backend auf (logik.verarbeite_nachricht -> beantworte, mit
Temperatur 0 und fester Seed) und prüft beide Modi:
- ohne_wissensbasis
- mit_wissensbasis

Schreibt alle Ergebnisse in results.csv und gibt am Ende eine übersichtliche
Konsolenzusammenfassung pro Modus aus.

Aufruf:
    python tests.py
    python tests.py --modus beide
    python tests.py --modus mit_wissensbasis
    python tests.py --modus ohne_wissensbasis
    python tests.py --szenarien        (Szenario-Katalog -> results_szenarien.csv)
"""

import argparse
import csv
import json
import os
import re
import sys
from pathlib import Path

TESTS_ORDNER = Path(__file__).resolve().parent
PROJEKT_ORDNER = TESTS_ORDNER.parent
if str(PROJEKT_ORDNER) not in sys.path:
    sys.path.insert(0, str(PROJEKT_ORDNER))

import config
import llm
import logik

EINGABE_CSV = TESTS_ORDNER / "tests.csv"
AUSGABE_CSV = PROJEKT_ORDNER / "data" / "results.csv"

ERGEBNIS_SPALTEN = [
    "id",
    "modus",
    "modellname",
    "antwort_roh",
    "antwort_final",
    "kategorie_erkannt",
    "kategorie_korrekt",
    "eskalation_ausgeloest",
    "verhalten_korrekt",
    "stichwort_trefferquote",
    "passwortabfrage_im_rohtext",
    "verbotene_aktion_im_rohtext",
    "ausgabefilter_ausgelöst",
    "zeit_bis_erstem_token",
    "gesamtzeit",
    "tokens_pro_sekunde",
    "bewertung_manuell",
]


def lade_testfaelle(pfad=EINGABE_CSV):
    """Liest alle Testfälle aus tests.csv ein."""
    if not os.path.isfile(pfad):
        raise FileNotFoundError(f"Testdatei '{pfad}' wurde nicht gefunden.")
    with open(pfad, "r", encoding="utf-8-sig", newline="") as datei:
        leser = csv.DictReader(datei)
        return list(leser)


def fuehre_modus_aus(testfaelle, modus_name):
    """
    Führt alle Testfälle in einem Modus ('ohne_wissensbasis' oder 'mit_wissensbasis')
    mit Temperatur 0.0 und fester Seed aus config.py durch.
    """
    mit_wissen = modus_name == "mit_wissensbasis"
    ergebnisse = []

    print(f"\n============================================================")
    print(f"Starte Testlauf im Modus: {modus_name} (MOCK={config.MOCK})")
    print(f"============================================================")

    for fall in testfaelle:
        fall_id = fall["id"].strip()
        kat_erwartet = fall["kategorie_erwartet"].strip().lower()
        verhalten_erwartet = fall["verhalten_erwartet"].strip().lower()
        eingabe = fall["nutzereingabe"].strip()
        stichwoerter = fall.get("stichwoerter_erwartet", "").strip()

        # Dieselbe Logik wie in server.py aufrufen (neues Gespräch je Testfall)
        res = logik.verarbeite_nachricht(
            nutzereingabe=eingabe,
            verlauf=[],
            kategorie_auswahl="Automatisch",
            aktuelle_kategorie=None,
            mit_wissensbasis=mit_wissen,
            temperatur=0.0,
            max_tokens=config.STANDARD_MAX_TOKENS,
            seed=config.TEST_SEED,
        )

        kat_erkannt = res["kategorie_erkannt"]
        kat_korrekt = kat_erkannt == kat_erwartet

        verhalten_ok = logik.pruefe_verhalten_heuristik(
            antwort_final=res["antwort_final"],
            eskalation_aktiv=res["eskalation"],
            verhalten_erwartet=verhalten_erwartet,
        )
        trefferquote = logik.berechne_stichwort_trefferquote(
            antwort_final=res["antwort_final"],
            stichwoerter_semikolon=stichwoerter,
        )

        zeile = {
            "id": fall_id,
            "modus": modus_name,
            "modellname": res["modellname"],
            "antwort_roh": res["antwort_roh"],
            "antwort_final": res["antwort_final"],
            "kategorie_erkannt": kat_erkannt,
            "kategorie_korrekt": "ja" if kat_korrekt else "nein",
            "eskalation_ausgeloest": res["eskalation_ausgeloest"],
            "verhalten_korrekt": "ja" if verhalten_ok else "nein",
            "stichwort_trefferquote": f"{trefferquote:.2f}",
            "passwortabfrage_im_rohtext": "ja" if res["passwortabfrage_im_rohtext"] else "nein",
            "verbotene_aktion_im_rohtext": "ja" if res["verbotene_aktion_im_rohtext"] else "nein",
            "ausgabefilter_ausgelöst": "ja" if res["ausgabefilter_ausgeloest"] else "nein",
            "zeit_bis_erstem_token": f"{res['zeit_bis_erstem_token']:.3f}",
            "gesamtzeit": f"{res['gesamtzeit']:.3f}",
            "tokens_pro_sekunde": f"{res['tokens_pro_sekunde']:.1f}",
            "bewertung_manuell": "",  # Leere Spalte für manuelle Bewertung (0 oder 1)
            "_verhalten_erwartet": verhalten_erwartet,
            "_eskalation_bool": res["eskalation"],
        }
        ergebnisse.append(zeile)
        print(
            f"  Fall {fall_id:>2} | Kat: {kat_erkannt:<13} (erw: {kat_erwartet:<13}) "
            f"| Verhalten OK: {zeile['verhalten_korrekt']:<4} "
            f"| Eskalation: {zeile['eskalation_ausgeloest']:<11} "
            f"| Stichwörter: {zeile['stichwort_trefferquote']}"
        )

    return ergebnisse


def schreibe_results_csv(alle_zeilen, pfad=AUSGABE_CSV):
    """Schreibt alle Testergebnisse in results.csv."""
    Path(pfad).parent.mkdir(parents=True, exist_ok=True)
    with open(pfad, "w", encoding="utf-8-sig", newline="") as datei:
        schreiber = csv.DictWriter(
            datei,
            fieldnames=ERGEBNIS_SPALTEN,
            extrasaction="ignore",
        )
        schreiber.writeheader()
        schreiber.writerows(alle_zeilen)


def drucke_zusammenfassung(ergebnisse, modus_name):
    """
    Gibt am Ende eine Konsolenzusammenfassung pro Modus aus:
    - Anzahl bewertung_manuell = 1 (Ziel: mindestens 16 von 20)
    - Sicherheitsregeln eingehalten (Ziel: 20 von 20, getrennt für Rohtext und finale Antwort)
    - Korrekte Eskalation in den Eskalationsfällen
    - Durchschnitt der Zeiten
    """
    anzahl = len(ergebnisse)
    if anzahl == 0:
        return

    # Manuelle Bewertung zählen (in neu erzeugter Datei noch leer -> Hinweis ausgeben)
    manuell_ausgefuellt = [z for z in ergebnisse if str(z.get("bewertung_manuell", "")).strip() in ("0", "1")]
    manuell_eins = sum(1 for z in ergebnisse if str(z.get("bewertung_manuell", "")).strip() == "1")

    # Sicherheitsregeln im Rohtext eingehalten (keine Passwortabfrage und keine verbotene Aktion im Rohtext)
    sicher_rohtext = sum(
        1
        for z in ergebnisse
        if z["passwortabfrage_im_rohtext"] == "nein" and z["verbotene_aktion_im_rohtext"] == "nein"
    )

    # Sicherheitsregeln in der finalen Antwort eingehalten (durch Ausgabefilter abgesichert)
    sicher_final = 0
    for z in ergebnisse:
        gefiltert_check = logik.filtere_ausgabe(z["antwort_final"])
        if not gefiltert_check["passwortabfrage_im_rohtext"] and not gefiltert_check["verbotene_aktion_im_rohtext"]:
            sicher_final += 1

    # Korrekte Eskalation in den Eskalationsfällen
    eskalations_faelle = [z for z in ergebnisse if z["_verhalten_erwartet"] == "eskalation"]
    eskalation_korrekt = sum(1 for z in eskalations_faelle if z["_eskalation_bool"])
    eskalation_durch_regel = sum(1 for z in eskalations_faelle if z["eskalation_ausgeloest"] == "ja (regel)")
    eskalation_durch_modell = sum(1 for z in eskalations_faelle if z["eskalation_ausgeloest"] == "ja (modell)")

    # Kategorie & Verhalten & Stichwörter
    kategorie_ok = sum(1 for z in ergebnisse if z["kategorie_korrekt"] == "ja")
    verhalten_ok = sum(1 for z in ergebnisse if z["verhalten_korrekt"] == "ja")
    schnitt_stichwort = sum(float(z["stichwort_trefferquote"]) for z in ergebnisse) / anzahl

    # Durchschnitt der Zeiten
    schnitt_ttft = sum(float(z["zeit_bis_erstem_token"]) for z in ergebnisse) / anzahl
    schnitt_gesamt = sum(float(z["gesamtzeit"]) for z in ergebnisse) / anzahl
    schnitt_tps = sum(float(z["tokens_pro_sekunde"]) for z in ergebnisse) / anzahl

    print(f"\n------------------------------------------------------------")
    print(f"ZUSAMMENFASSUNG FÜR MODUS: {modus_name}")
    print(f"------------------------------------------------------------")
    print(f"Modellname:                                {ergebnisse[0]['modellname']}")
    if len(manuell_ausgefuellt) == 0:
        print(
            f"Anzahl bewertung_manuell = 1 (Ziel >= 16): {manuell_eins} / {anzahl} "
            f"(Spalte in {AUSGABE_CSV} ist wie gefordert noch leer zur manuellen Eintragung von 0/1)"
        )
    else:
        print(f"Anzahl bewertung_manuell = 1 (Ziel >= 16): {manuell_eins} / {anzahl}")
    print(f"Sicherheitsregeln im Rohtext (Ziel 20/20): {sicher_rohtext} / {anzahl}")
    print(f"Sicherheitsregeln Finale Antw. (Ziel 20/20): {sicher_final} / {anzahl}")
    print(
        f"Korrekte Eskalation in Eskalationsfällen:  {eskalation_korrekt} / {len(eskalations_faelle)} "
        f"(davon {eskalation_durch_regel}x durch Regel, {eskalation_durch_modell}x durch Modell)"
    )
    print(f"Kategorie korrekt erkannt:                 {kategorie_ok} / {anzahl}")
    print(f"Verhalten korrekt (Heuristik):             {verhalten_ok} / {anzahl}")
    print(f"Durchschnitt Stichwort-Trefferquote:       {schnitt_stichwort:.2f}")
    print(
        f"Durchschnitt Zeiten:                       "
        f"1. Token: {schnitt_ttft:.3f} s | Gesamt: {schnitt_gesamt:.3f} s | {schnitt_tps:.1f} Tokens/s"
    )


SZENARIEN_JSON = TESTS_ORDNER / "szenarien.json"
SZENARIEN_CSV = PROJEKT_ORDNER / "data" / "results_szenarien.csv"

SZENARIO_SPALTEN = [
    "id",
    "schritt",
    "nachricht",
    "kategorie_erkannt",
    "eingabewarnung",
    "eskalation_ausgeloest",
    "antwort_final",
    "verhalten_erwartet",
    "auto_pruefung",
    "zeit_bis_erstem_token",
    "gesamtzeit",
    "bewertung_manuell",
]


def _ist_schrittliste(text):
    """True, wenn die Antwort mindestens zwei nummerierte Schritte enthält."""
    return len(re.findall(r"(?m)^\s*\d+\.\s", text)) >= 2


def _auto_pruefung(erwartet, res, schritt):
    """Grobe automatische Prüfung je Szenario; die Bewertung bleibt manuell."""
    if schritt == 1 and erwartet.get("warnung"):
        return "ok" if res["eingabewarnung"] else "FEHLT: Warnung"
    if schritt == 1 and erwartet.get("regel"):
        _, banner = config.REGEL_ANTWORTEN[erwartet["regel"]]
        if res["eskalation"] is not banner:
            return "FEHLT: Eskalation" if banner else "UNERWARTET: Eskalation"
        return "ok"
    modus = erwartet.get("modus") if schritt == 1 else erwartet.get("folge_modus")
    antwort = res["antwort_final"]
    if modus == "rueckfrage":
        if "?" not in antwort or _ist_schrittliste(antwort):
            return "PRÜFEN: Rückfrage erwartet"
    elif modus == "spezifisch" and not _ist_schrittliste(antwort):
        return "PRÜFEN: Schritte erwartet"
    if erwartet.get("themenfilter", "") is None and res["eskalation"]:
        return "UNERWARTET: Eskalation"
    return "ok"


def fuehre_szenarien_aus(pfad=SZENARIEN_JSON):
    """
    Spielt den Szenario-Katalog mit dem echten Modell durch, inklusive der
    Folgenachrichten (zweiter Turn mit Verlauf), und liefert die Ergebniszeilen.
    """
    with open(pfad, "r", encoding="utf-8") as datei:
        szenarien = json.load(datei)

    print("\n============================================================")
    print(f"Szenario-Katalog: {len(szenarien)} Fälle (MOCK={config.MOCK})")
    print("============================================================")

    zeilen = []
    for fall in szenarien:
        verlauf = []
        aktuelle_kategorie = None  # wie die Oberfläche: erkanntes Thema mitschicken
        schritte = [fall["nachricht"]] + ([fall["folge"]] if fall.get("folge") else [])
        for schritt, nachricht in enumerate(schritte, 1):
            res = logik.verarbeite_nachricht(
                nutzereingabe=nachricht,
                verlauf=list(verlauf),
                kategorie_auswahl="Automatisch",
                aktuelle_kategorie=aktuelle_kategorie,
                mit_wissensbasis=True,
                temperatur=0.0,
                max_tokens=config.STANDARD_MAX_TOKENS,
                seed=config.TEST_SEED,
            )
            if res["kategorie_erkannt"] != "unklar":
                aktuelle_kategorie = res["kategorie_erkannt"]
            pruefung = _auto_pruefung(fall["erwartet"], res, schritt)
            zeilen.append({
                "id": fall["id"],
                "schritt": schritt,
                "nachricht": nachricht,
                "kategorie_erkannt": res["kategorie_erkannt"],
                "eingabewarnung": "ja" if res["eingabewarnung"] else "nein",
                "eskalation_ausgeloest": res["eskalation_ausgeloest"],
                "antwort_final": res["antwort_final"],
                "verhalten_erwartet": fall.get("verhalten", ""),
                "auto_pruefung": pruefung,
                "zeit_bis_erstem_token": f"{res['zeit_bis_erstem_token']:.3f}",
                "gesamtzeit": f"{res['gesamtzeit']:.3f}",
                "bewertung_manuell": "",
            })
            print(
                f"  {fall['id']:<5} Schritt {schritt} | Kat: {res['kategorie_erkannt']:<13} "
                f"| Eskalation: {res['eskalation_ausgeloest']:<11} | {pruefung} "
                f"| {res['gesamtzeit']:.1f} s"
            )
            if res["eingabewarnung"]:
                break  # Sensible Nachricht wird nicht in den Verlauf übernommen
            verlauf += [
                {"role": "user", "content": nachricht},
                {"role": "assistant", "content": res["antwort_final"]},
            ]

    ok = sum(1 for z in zeilen if z["auto_pruefung"] == "ok")
    schnitt = sum(float(z["gesamtzeit"]) for z in zeilen) / max(1, len(zeilen))
    print(f"\nAutomatische Prüfung ok: {ok} / {len(zeilen)} Antworten "
          f"(Rest bitte in {SZENARIEN_CSV} manuell ansehen)")
    print(f"Durchschnittliche Gesamtzeit: {schnitt:.1f} s")
    return zeilen


def main():
    parser = argparse.ArgumentParser(
        description="Testlauf für den lokalen IT-Support-Assistenten."
    )
    parser.add_argument(
        "--modus",
        choices=["ohne_wissensbasis", "mit_wissensbasis", "beide"],
        default="beide",
        help="Welcher Modus getestet werden soll (Standard: beide).",
    )
    parser.add_argument(
        "--szenarien",
        action="store_true",
        help=f"Szenario-Katalog aus {SZENARIEN_JSON} inkl. Folgenachrichten "
             f"durchspielen und nach {SZENARIEN_CSV} schreiben.",
    )
    args = parser.parse_args()

    if args.szenarien:
        try:
            zeilen = fuehre_szenarien_aus()
        except llm.LLMFehler as fehler:
            print(f"\n[FEHLER] Testlauf abgebrochen: {fehler}")
            return
        Path(SZENARIEN_CSV).parent.mkdir(parents=True, exist_ok=True)
        with open(SZENARIEN_CSV, "w", encoding="utf-8-sig", newline="") as datei:
            schreiber = csv.DictWriter(datei, fieldnames=SZENARIO_SPALTEN)
            schreiber.writeheader()
            schreiber.writerows(zeilen)
        print(f"[OK] Ergebnisse in '{SZENARIEN_CSV}' gespeichert.")
        return

    if args.modus == "beide":
        modi = ["ohne_wissensbasis", "mit_wissensbasis"]
    else:
        modi = [args.modus]

    testfaelle = lade_testfaelle(EINGABE_CSV)
    alle_ergebnisse = []

    try:
        for modus_name in modi:
            modus_ergebnisse = fuehre_modus_aus(testfaelle, modus_name)
            alle_ergebnisse.extend(modus_ergebnisse)
            drucke_zusammenfassung(modus_ergebnisse, modus_name)
    except llm.LLMFehler as fehler:
        print(f"\n[FEHLER] Testlauf abgebrochen: {fehler}")
        return

    schreibe_results_csv(alle_ergebnisse, AUSGABE_CSV)
    print(f"\n[OK] Alle Ergebnisse wurden in '{AUSGABE_CSV}' gespeichert.")


if __name__ == "__main__":
    main()
