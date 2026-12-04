"""
test_retrieval.py - Tests für Tokenisierung, Synonyme, Themenfilter und BM25-Suche.
"""

import json

import chunk_markdown
import logik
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


def test_tippfehler_erweiterung():
    index = retrieval.get_index()
    tokens = retrieval.erweitere_query("Speicherplaz")
    erweitert = retrieval.erweitere_query_mit_vokabular(tokens, index.vokabular)
    assert "speicherplatz" in erweitert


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


def test_stabiler_prompt_ist_identisch():
    assert logik.stabiler_system_prompt() == logik.stabiler_system_prompt()


def test_prompt_hat_stabilen_systemteil():
    a = logik.baue_nachrichten("Frage A", [], "wlan", "Kontext A", True)
    b = logik.baue_nachrichten("Frage B", [], "drucker", "Kontext B", True)
    assert a[0] == b[0]
    assert a[0]["role"] == "system"
    assert "Kategorie: wlan" in a[-1]["content"]
    assert "Frage:\nFrage A" in a[-1]["content"]


def test_kein_kontext_wird_markiert():
    nachrichten = logik.baue_nachrichten("Test", [], "wlan", "", True)
    assert "KEIN passender Abschnitt" in nachrichten[-1]["content"]


def test_wissensbasis_deaktiviert_wird_markiert():
    nachrichten = logik.baue_nachrichten("Test", [], "wlan", "", False)
    assert "Wissensbasis: deaktiviert" in nachrichten[-1]["content"]


def test_chunking_rebuild_bei_dateiaenderung(tmp_path, monkeypatch):
    wissen = tmp_path / "wissen"
    wissen.mkdir()
    datei = wissen / "wlan.md"
    datei.write_text(
        "# Anleitung\n\n"
        "## Lösungsschritte\n"
        "1. Dies ist ein ausreichend langer erster Testsatz für den Chunker.\n"
        "2. Dies ist ein ausreichend langer zweiter Testsatz für den Chunker.\n\n"
        "## Hinweise für die KI (Verhalten)\n"
        "- Dieser Abschnitt darf nicht indexiert werden.\n\n"
        "## Sicherheitsgrenzen\n"
        "support_only: true\n"
        "- Diese Warnzeile bleibt im support_only-Chunk erhalten.\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(cfg, "WISSEN_ORDNER", wissen)
    monkeypatch.setattr(cfg, "QUELLEN", {"wlan": "wlan.md"})
    monkeypatch.setattr(cfg, "CHUNKS_DATEI", tmp_path / "chunks.jsonl")
    monkeypatch.setattr(cfg, "MANIFEST_DATEI", tmp_path / "chunks_manifest.json")

    chunks = chunk_markdown.baue_chunks(force=True)
    assert len(chunks) == 2
    assert all("Hinweise für die KI" not in c["text"] for c in chunks)
    assert any(c["support_only"] for c in chunks)
    assert chunk_markdown.muss_neu_gebaut_werden() is False

    with datei.open("a", encoding="utf-8") as f:
        f.write("\nNeue Zeile nach Änderung.\n")
    assert chunk_markdown.muss_neu_gebaut_werden() is True
    chunk_markdown.baue_chunks()
    assert chunk_markdown.muss_neu_gebaut_werden() is False


def test_logging_ohne_volltext(tmp_path, monkeypatch):
    logdatei = tmp_path / "retrieval_log.jsonl"
    monkeypatch.setattr(cfg, "LOG_AKTIV", True)
    monkeypatch.setattr(cfg, "LOG_DATEI", logdatei)

    frage = "Mein Passwort: geheim123"
    retrieval.protokolliere_anfrage(
        kategorie="wlan",
        treffer=[{"id": "wlan::loesungsschritte::1", "score": 1.23}],
        suchdauer=0.01,
        ttft=0.2,
        gesamt=1.0,
        frage=frage,
        kontext_zeichen=120,
    )

    text = logdatei.read_text(encoding="utf-8")
    assert "geheim123" not in text
    eintrag = json.loads(text.strip())
    assert eintrag["frage_len"] == len(frage)
    assert len(eintrag["frage_hash"]) == 64
    assert eintrag["treffer"][0]["id"] == "wlan::loesungsschritte::1"
    assert eintrag["suchdauer_ms"] == 10.0
