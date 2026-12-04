"""
test_retrieval.py - Tests für Tokenisierung, Synonyme, Themenfilter und BM25-Suche.
"""

import retrieval
import retrieval_config as cfg


def test_tokenisierung_normalisiert_umlaute():
    tokens = retrieval.tokenisiere("Lösung für WLAN")
    assert "loesung" in tokens
    assert "fuer" not in tokens  # Stoppwort


def test_stoppwoerter_werden_entfernt():
    tokens = retrieval.tokenisiere("Das WLAN und der Drucker")
    assert "wlan" in tokens
    assert "druck" in tokens  # "Drucker" wird leicht gestemmt
    assert "und" not in tokens
    assert "das" not in tokens


def test_synonym_erweiterung():
    tokens = retrieval.erweitere_query("WiFi")
    assert "wlan" in tokens


def test_themenfilter_drucker():
    assert retrieval.themenfilter("Mein Drucker druckt nicht") == "drucker"


def test_themenfilter_kompositum():
    assert retrieval.themenfilter("Der Netzwerkadapter wird nicht erkannt") == "wlan"


def test_suche_liefert_loesungsschritte_top3():
    ergebnis = retrieval.suche_mit_kontext("Outlook startet nicht")
    assert ergebnis["treffer"]
    pfade = [treffer["pfad"] for treffer in ergebnis["treffer"]]
    assert any("Lösungsschritte" in pfad for pfad in pfade)


def test_out_of_domain_ohne_treffer():
    ergebnis = retrieval.suche_mit_kontext("Mein Handy ist kaputt")
    assert ergebnis["treffer"] == []


def test_kontextbudget_wird_eingehalten():
    treffer = [{
        "id": "test::1",
        "quelle": "wlan",
        "pfad": "test.md > Lösungsschritte",
        "support_only": False,
        "text": "x" * 500,
        "score": 1.0,
    }]
    kontext = retrieval.baue_kontext(treffer, max_chars=120)
    assert len(kontext) <= 140
