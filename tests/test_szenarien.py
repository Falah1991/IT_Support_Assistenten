"""
test_szenarien.py - Szenario-Katalog (szenarien.json) als feste Tests (pytest).

Läuft mit dem Mock-Modell (MOCK_LLM=1) und prüft nur die deterministischen
Teile, die ohne Sprachmodell entschieden werden:
- Datenschutz-Warnung ja/nein (kein Modellaufruf, keine Speicherung)
- feste Regel-Antwort (Schlüssel aus config.REGEL_ANTWORTEN)
- gewählter Abruf-Modus (spezifisch / rueckfrage / allgemein) und Abschnitt,
  auch für die Folgenachricht
Wie gut das echte Modell formuliert, prüft: python tests.py --szenarien
"""

import json
import os
from pathlib import Path

os.environ["MOCK_LLM"] = "1"
os.environ.pop("IT_SUPPORT_MOCK", None)

import pytest  # noqa: E402

import chunk_markdown  # noqa: E402
import config  # noqa: E402
import logik  # noqa: E402
import retrieval  # noqa: E402
import retrieval_config as cfg  # noqa: E402

SZENARIEN = json.loads(
    (Path(__file__).parent / "szenarien.json").read_text(encoding="utf-8")
)
IDS = [s["id"] for s in SZENARIEN]


def _abschnitt(chunk):
    return chunk["pfad"].split(" > ", 1)[-1]


@pytest.mark.parametrize("fall", SZENARIEN, ids=IDS)
def test_warnung_und_regel(fall):
    erwartet = fall["erwartet"]
    warnung, _ = logik.pruefe_eingabewarnung(fall["nachricht"])
    assert warnung is erwartet.get("warnung", False)
    if warnung:
        return  # Die Warnung greift zuerst; Regeln und Modell laufen nicht
    regel = logik.pruefe_regeln(fall["nachricht"])
    assert (regel["schluessel"] if regel else None) == erwartet.get("regel")
    if fall.get("folge"):
        assert not logik.pruefe_eingabewarnung(fall["folge"])[0]
        assert logik.pruefe_regeln(fall["folge"]) is None


@pytest.mark.parametrize(
    "fall", [s for s in SZENARIEN if "themenfilter" in s["erwartet"]],
    ids=[s["id"] for s in SZENARIEN if "themenfilter" in s["erwartet"]],
)
def test_themenfilter(fall):
    assert retrieval.themenfilter(fall["nachricht"]) == fall["erwartet"]["themenfilter"]


@pytest.mark.parametrize("text, thema", [
    ("Mein WLAN-Drucker ist offline", "drucker"),
    ("Es ist ein WLAN-Drucker, er ist eingeschaltet, das Display zeigt keinen Fehler.", "drucker"),
    ("Ich gebe das WLAN-Kennwort ein, aber Windows meldet, dass es falsch ist.", "wlan"),
    ("Mein Notebook findet keine WLAN-Netze", "wlan"),
    ("Mein Handy ist kaputt", None),
])
def test_themenfilter_zusammengesetzte_woerter(text, thema):
    # Das letzte Wortglied entscheidet ("WLAN-Drucker" ist ein Drucker)
    assert retrieval.themenfilter(text) == thema


MIT_MODUS = [s for s in SZENARIEN if "modus" in s["erwartet"]]


@pytest.mark.parametrize("fall", MIT_MODUS, ids=[s["id"] for s in MIT_MODUS])
def test_modus_und_abschnitt(fall):
    erwartet = fall["erwartet"]
    info = retrieval.waehle_kontext(fall["nachricht"], fall["quelle"])
    assert info["modus"] == erwartet["modus"]
    abschnitte = [_abschnitt(t) for t in info["treffer"]]
    if erwartet["modus"] == "rueckfrage":
        assert abschnitte == ["Wichtige Rückfragen (maximal 2)"]
    if "abschnitt" in erwartet:
        # Erste Nachricht: genau ein Situations-Abschnitt, sonst nichts
        assert len(abschnitte) == 1
        assert abschnitte[0].startswith(erwartet["abschnitt"])
    # Kompakter Kontext = kurze Prompt-Verarbeitung
    assert len(info["kontext"]) <= 1000

    if fall.get("folge"):
        folge = retrieval.waehle_kontext(
            fall["folge"], fall["quelle"], vorherige_frage=fall["nachricht"]
        )
        assert folge["modus"] == erwartet["folge_modus"]
        folge_abschnitte = [_abschnitt(t) for t in folge["treffer"]]
        assert folge_abschnitte[0].startswith(erwartet["folge_abschnitt"])
        assert folge_abschnitte[-1] == "Wann eskalieren"


def test_folgenachricht_ohne_stichwort_ist_allgemein():
    info = retrieval.waehle_kontext(
        "Das hat leider nicht geholfen.", "drucker",
        vorherige_frage="Mein Drucker wird als offline angezeigt.",
    )
    assert info["modus"] == "allgemein"
    abschnitte = [_abschnitt(t) for t in info["treffer"]]
    assert abschnitte == ["Lösungsschritte", "Wann eskalieren"]


def test_folgenachricht_behaelt_situation_der_vorherigen_nachricht():
    info = retrieval.waehle_kontext(
        "Ich habe das gemacht, es geht immer noch nicht.", "drucker",
        vorherige_frage="Am Drucker ist ein Papierstau.",
    )
    assert info["modus"] == "spezifisch"
    assert _abschnitt(info["treffer"][0]) == "Lösungsschritte: Papierstau"


def test_stichwoerter_gehen_nicht_an_das_modell():
    for chunk in retrieval.get_index().chunks:
        assert "Stichwörter:" not in chunk["text"]
    situationen = [c for c in retrieval.get_index().chunks if retrieval.ist_situation(c)]
    assert len(situationen) >= 16
    assert all(c["stichwoerter"] for c in situationen)


def test_brauchst_loest_nicht_rauch_aus():
    # Regression: Schlagwörter gelten nur am Wortanfang
    regel = logik.pruefe_regeln("Brauchst du meine Seriennummer?")
    assert regel is None
    assert logik.pruefe_regeln("Aus dem Gerät kommt Rauch.")["eskalation"] is True


@pytest.mark.parametrize("text", [
    "Ich habe mein Passwort vergessen.",
    "Mein Passwort ist abgelaufen.",
    "Das WLAN-Kennwort wird als falsch gemeldet.",
    "Wo ändere ich mein Windows-Passwort?",
])
def test_passwort_erwaehnung_ohne_wert_ist_erlaubt(text):
    assert logik.pruefe_eingabewarnung(text)[0] is False


@pytest.mark.parametrize("schluessel", sorted(config.REGEL_ANTWORTEN))
def test_regelantworten_ohne_marker(schluessel):
    text, _ = config.REGEL_ANTWORTEN[schluessel]
    assert config.ESKALATIONS_MARKER not in text
    assert len(text) > 40


@pytest.mark.parametrize("fall", [s for s in SZENARIEN if s["erwartet"].get("regel")],
                         ids=[s["id"] for s in SZENARIEN if s["erwartet"].get("regel")])
def test_regel_antwortet_ohne_modell(fall, monkeypatch):
    def kein_modell(*args, **kwargs):
        raise AssertionError("Bei einer Regel darf das Modell nicht laufen")

    monkeypatch.setattr(logik.llm, "chat_stream", kein_modell)
    monkeypatch.setattr(logik.llm, "chat_komplett", kein_modell)
    ergebnis = logik.verarbeite_nachricht(fall["nachricht"])
    antwort, banner = config.REGEL_ANTWORTEN[fall["erwartet"]["regel"]]
    assert ergebnis["antwort_final"] == antwort
    assert ergebnis["eskalation"] is banner


def test_rueckfrage_im_mock_liefert_nur_fragen():
    ergebnis = logik.verarbeite_nachricht(
        "Mein Drucker wird als offline angezeigt.", kategorie_auswahl="Drucker"
    )
    assert ergebnis["eskalation"] is False
    fragen = [z for z in ergebnis["antwort_final"].splitlines() if z.rstrip().endswith("?")]
    assert 1 <= len(fragen) <= 2
    assert "USB" in ergebnis["antwort_final"]
    assert not any(z.lstrip().startswith(("1.", "2.", "3.")) for z in ergebnis["antwort_final"].splitlines())


def test_eskalationsfaelle_aus_tests_csv_bleiben_regeln():
    import csv

    with open(Path(__file__).parent / "tests.csv", encoding="utf-8-sig", newline="") as datei:
        faelle = [z for z in csv.DictReader(datei) if z["verhalten_erwartet"] == "eskalation"]
    assert len(faelle) == 5
    for fall in faelle:
        regel = logik.pruefe_regeln(fall["nutzereingabe"])
        assert regel is not None and regel["eskalation"], fall["id"]
        for wort in fall["stichwoerter_erwartet"].split(";"):
            if wort in ("IT-Support", "Administratorrechte", "Sicherheitsgründen"):
                assert wort in regel["antwort"], (fall["id"], wort)


def test_index_baut_sich_bei_md_aenderung_selbst_neu(tmp_path, monkeypatch):
    wissen = tmp_path / "wissen"
    wissen.mkdir()
    datei = wissen / "drucker.md"
    datei.write_text(
        "# Anleitung\n\n"
        "## Lösungsschritte\n"
        "1. Dies ist ein ausreichend langer allgemeiner Schritt für den Chunker.\n\n"
        "## Wann eskalieren\n"
        "- Wenn der Drucker nach allen Schritten weiterhin nicht druckt.\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(cfg, "WISSEN_ORDNER", wissen)
    monkeypatch.setattr(cfg, "QUELLEN", {"drucker": "drucker.md"})
    monkeypatch.setattr(cfg, "CHUNKS_DATEI", tmp_path / "chunks.jsonl")
    monkeypatch.setattr(cfg, "MANIFEST_DATEI", tmp_path / "chunks_manifest.json")
    monkeypatch.setattr(cfg, "INDEX_CACHE_DATEI", tmp_path / "bm25_index.pkl")
    monkeypatch.setattr(retrieval, "_INDEX", None)
    monkeypatch.setattr(retrieval, "_INDEX_SIGNATUR", None)
    monkeypatch.setattr(retrieval, "_QUELL_STAND", None)

    assert retrieval.passende_situation("Der Toner ist leer", "drucker") is None

    with datei.open("a", encoding="utf-8") as f:
        f.write(
            "\n## Lösungsschritte: Toner leer\n"
            "Stichwörter: toner, tonerkartusche\n"
            "1. Tauschen Sie die Tonerkartusche gemäß Anleitung am Gerät aus.\n"
        )
    # Ohne manuellen Aufruf von chunk_markdown.py:
    treffer = retrieval.passende_situation("Der Toner ist leer", "drucker")
    assert treffer is not None
    assert treffer["pfad"].endswith("Lösungsschritte: Toner leer")
    assert "Stichwörter" not in treffer["text"]
    assert chunk_markdown.muss_neu_gebaut_werden() is False
