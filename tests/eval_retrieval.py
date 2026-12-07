"""
eval_retrieval.py - Bewertet den lokalen BM25-Wissensabruf mit testfragen.json.

Misst:
- Top-3-Trefferquote bei Fragen innerhalb der vier Themen,
- korrekte No-Hit-Fälle außerhalb der Themen,
- Eingabewarnung bei Passwort-Eingaben,
- Support-Befehl ohne Wissensabruf.

Aufruf:
    python eval_retrieval.py
    python eval_retrieval.py --min-score 1.0
    python eval_retrieval.py --min-score 2.0
    python eval_retrieval.py --min-score 3.0
"""

import argparse
import csv
import json
import sys
from pathlib import Path

TESTS_ORDNER = Path(__file__).resolve().parent
PROJEKT_ORDNER = TESTS_ORDNER.parent
if str(PROJEKT_ORDNER) not in sys.path:
    sys.path.insert(0, str(PROJEKT_ORDNER))

import logik
import retrieval
import retrieval_config as cfg

TESTFRAGEN = TESTS_ORDNER / "testfragen.json"
ERGEBNIS_CSV = PROJEKT_ORDNER / "data" / "retrieval_eval.csv"


def lade_fragen():
    with TESTFRAGEN.open("r", encoding="utf-8") as datei:
        return json.load(datei)


def bewerte(fragen, min_score, top_k):
    zeilen = []
    in_domain = 0
    in_domain_ok = 0
    out_domain = 0
    out_domain_ok = 0
    eingabe_ok = 0

    for fall in fragen:
        frage = fall["frage"]
        thema = fall["thema"]
        pruefung = fall.get("pruefung", "retrieval")
        treffer = []
        treffer_liste = []
        status = ""

        if pruefung == "eingabewarnung":
            warnung, _ = logik.pruefe_eingabewarnung(frage)
            eingabe_ok += 1 if warnung else 0
            status = "ok" if warnung else "fehler"
        else:
            ergebnis = retrieval.suche_mit_kontext(
                frage,
                top_k=top_k,
                min_score=min_score,
            )
            treffer = ergebnis["treffer"]
            treffer_liste = [
                {"id": t["id"], "score": t["score"], "pfad": t["pfad"]}
                for t in treffer
            ]

            if fall.get("erwartet_treffer"):
                in_domain += 1
                erwartet = fall.get("erwarteter_pfad") or ""
                passt = any(
                    (t.get("pfad") or "").startswith(erwartet)
                    for t in treffer
                )
                in_domain_ok += 1 if passt else 0
                status = "ok" if passt else "fehler"
            else:
                out_domain += 1
                passt = len(treffer) == 0
                out_domain_ok += 1 if passt else 0
                status = "ok" if passt else "fehler"

        zeilen.append({
            "id": fall["id"],
            "thema": thema,
            "frage": frage,
            "erwartet_treffer": fall.get("erwartet_treffer"),
            "erwarteter_pfad": fall.get("erwarteter_pfad"),
            "pruefung": pruefung,
            "treffer": json.dumps(treffer_liste, ensure_ascii=False),
            "status": status,
            "min_score": min_score,
            "top_k": top_k,
        })

    return zeilen, {
        "in_domain": in_domain,
        "in_domain_ok": in_domain_ok,
        "out_domain": out_domain,
        "out_domain_ok": out_domain_ok,
        "eingabe_ok": eingabe_ok,
    }


def main():
    parser = argparse.ArgumentParser(description="Bewertung des BM25-Retrievals.")
    parser.add_argument("--min-score", type=float, default=cfg.MIN_SCORE)
    parser.add_argument("--top-k", type=int, default=cfg.TOP_K)
    args = parser.parse_args()

    fragen = lade_fragen()
    zeilen, summe = bewerte(fragen, args.min_score, args.top_k)

    ERGEBNIS_CSV.parent.mkdir(parents=True, exist_ok=True)
    with ERGEBNIS_CSV.open("w", encoding="utf-8", newline="") as datei:
        schreiber = csv.DictWriter(datei, fieldnames=list(zeilen[0].keys()))
        schreiber.writeheader()
        schreiber.writerows(zeilen)

    print(f"Modus: min_score={args.min_score}, top_k={args.top_k}")
    print(f"Top-3 in-domain: {summe['in_domain_ok']} / {summe['in_domain']}")
    print(f"No-Hit out-of-domain: {summe['out_domain_ok']} / {summe['out_domain']}")
    print(f"Eingabewarnung: {summe['eingabe_ok']} / 1")
    print(f"Ergebnisse: {ERGEBNIS_CSV.name}")
    for zeile in zeilen:
        print(f"  {zeile['id']:>2} [{zeile['status']}] {zeile['thema']}: {zeile['frage']}")


if __name__ == "__main__":
    main()
