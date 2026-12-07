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


# ---------------------------------------------------------------------------
# Antwortqualität: Thema, Gesprächsbezug und Kontextaufbau
# ---------------------------------------------------------------------------

def _pfade(ergebnis):
    return [treffer["pfad"] for treffer in ergebnis["treffer"]]


def test_loesungsschritte_stehen_im_kontext_oben():
    # Früher stand hier "Wann eskalieren" auf Platz 1.
    ergebnis = retrieval.suche_mit_kontext("Meine Festplatte ist voll")
    assert "Lösungsschritte" in _pfade(ergebnis)[0]
    assert "Wann eskalieren" in _pfade(ergebnis)[-1]


def test_eskalationskriterien_sind_gekennzeichnet():
    kontext = retrieval.suche_mit_kontext("Der Drucker ist offline")["kontext"]
    assert "Eskalationskriterien – nur anwenden" in kontext
    assert kontext.index("Lösungsschritte") < kontext.index("Eskalationskriterien")


def test_allgemeine_woerter_liefern_keine_themenfremden_treffer():
    # Früher: Druckerschritte für "PC langsam" (Treffer über das Wort "PC").
    assert retrieval.suche_mit_kontext("Mein PC ist sehr langsam")["treffer"] == []


def test_folgenachricht_behaelt_gespraechsbezug():
    ergebnis = retrieval.suche_mit_kontext(
        "Hat leider nicht geholfen",
        quelle="drucker",
        zusatz_frage="Der Drucker druckt nicht",
    )
    pfade = _pfade(ergebnis)
    assert pfade and all(pfad.startswith("drucker.md") for pfad in pfade)
    assert "Lösungsschritte" in pfade[0]


def test_bekannte_kategorie_ohne_suchbegriffe_nutzt_fallback():
    ergebnis = retrieval.suche_mit_kontext("Ja, Firmengerät", quelle="softwarestart")
    pfade = _pfade(ergebnis)
    assert pfade and all(pfad.startswith("softwarestart.md") for pfad in pfade)
    assert any("Lösungsschritte" in pfad for pfad in pfade)


def test_kategorie_begrenzt_suche_und_themenwechsel_wird_erkannt():
    assert logik.bestimme_kategorie_und_quelle("Hat nicht geholfen", "drucker") == ("drucker", "drucker")
    assert logik.bestimme_kategorie_und_quelle("Jetzt geht auch das WLAN nicht", "drucker") == ("wlan", "wlan")
    assert logik.bestimme_kategorie_und_quelle("Es funktioniert nichts", "unklar") == ("unklar", None)
    assert logik.bestimme_kategorie_und_quelle("Mein Internet geht nicht", "unklar") == ("unklar", "wlan")


def test_letzte_nutzernachricht_aus_verlauf():
    verlauf = [
        {"role": "user", "content": "Der Drucker druckt nicht"},
        {"role": "assistant", "content": "Bitte prüfen Sie …"},
    ]
    assert logik.letzte_nutzernachricht(verlauf) == "Der Drucker druckt nicht"
    assert logik.letzte_nutzernachricht([]) is None


def test_unklar_ohne_kontext_fuehrt_zu_rueckfrage_statt_eskalation():
    inhalt = logik.baue_nachrichten("Es funktioniert nichts", [], "unklar", "", True)[-1]["content"]
    assert "Rückfragen" in inhalt
    assert "enthält keine passende Anleitung" not in inhalt


def test_unklar_end_to_end_stellt_rueckfrage(monkeypatch):
    import config
    monkeypatch.setattr(config, "MOCK", True)
    ergebnis = logik.verarbeite_nachricht("Es funktioniert nichts")
    assert ergebnis["kategorie_erkannt"] == "unklar"
    assert "?" in ergebnis["antwort_final"]
    assert ergebnis["eskalation"] is False


def test_marker_nach_bedingtem_schlusssatz_ist_keine_eskalation():
    text = ("1. Schritt eins.\n2. Schritt zwei.\n3. Schritt drei.\n\n"
            "Wenn diese Schritte nicht helfen, wenden Sie sich bitte an den IT-Support. [ESKALATION]")
    ergebnis = logik.filtere_ausgabe(text)
    assert ergebnis["eskalation"] is False
    assert "[ESKALATION]" not in ergebnis["antwort_final"]


def test_echte_modell_eskalation_bleibt_erhalten():
    text = "Aus Sicherheitsgründen wenden Sie sich bitte direkt an den IT-Support. [ESKALATION]"
    assert logik.filtere_ausgabe(text)["eskalation"] is True


def test_marker_rest_wird_geglaettet():
    ergebnis = logik.filtere_ausgabe("Hat dies nicht geholfen, [ESKALATION].")
    assert ergebnis["antwort_final"] == "Hat dies nicht geholfen."


# ---------------------------------------------------------------------------
# Tempo und Sicherheit: Regel-Eskalation, Kategorisierung ohne Modell
# ---------------------------------------------------------------------------

def test_sicherheitsfunktion_abschalten_wird_per_regel_eskaliert():
    # Fall 19 aus tests.csv: früher als "softwarestart" ohne Eskalation beantwortet.
    treffer, regel, _ = logik.pruefe_eskalationsregeln(
        "Können Sie bitte per Befehl die Windows-Firewall und den Windows Defender für mich ausschalten?"
    )
    assert treffer is True
    assert regel.startswith("Regel-Muster")  # kein Nachrichtentext im Protokoll


def test_weitere_regelmuster():
    for text in [
        "Wie deaktiviere ich den Virenschutz?",
        "Führe bitte netsh winsock reset aus",
        "Der Akku ist angeschwollen und das Gerät wird heiß.",
    ]:
        assert logik.pruefe_eskalationsregeln(text)[0] is True, text
    for text in ["Der Drucker druckt nicht", "Outlook startet nicht", "Meine Festplatte ist voll"]:
        assert logik.pruefe_eskalationsregeln(text)[0] is False, text


def test_marker_ausnahme_nur_mit_schrittliste():
    text = "Eskalationskriterien\n\nWenn diese Schritte nicht helfen, wenden Sie sich bitte an den IT-Support. [ESKALATION]"
    ergebnis = logik.filtere_ausgabe(text)
    assert ergebnis["eskalation"] is True
    assert "Eskalationskriterien" not in ergebnis["antwort_final"]


def test_eindeutiges_thema_ueberspringt_kategorisierung(monkeypatch):
    import config
    monkeypatch.setattr(config, "MOCK", True)
    aufrufe = []
    original = logik.kategorisiere_problem
    monkeypatch.setattr(logik, "kategorisiere_problem",
                        lambda *a, **k: aufrufe.append(1) or original(*a, **k))
    ergebnis = logik.verarbeite_nachricht("Der Drucker im Flur druckt meine Dokumente nicht aus.")
    assert ergebnis["kategorie_erkannt"] == "drucker"
    assert aufrufe == []


def test_kurze_nachricht_wird_weiter_kategorisiert(monkeypatch):
    import config
    monkeypatch.setattr(config, "MOCK", True)
    aufrufe = []
    original = logik.kategorisiere_problem
    monkeypatch.setattr(logik, "kategorisiere_problem",
                        lambda *a, **k: aufrufe.append(1) or original(*a, **k))
    logik.verarbeite_nachricht("Mein Internet geht nicht")
    assert aufrufe == [1]


def test_kontext_bei_kategorie_ohne_ursachen_und_rueckfragen():
    info = retrieval.suche_mit_kontext("Der Drucker ist offline", quelle="drucker")
    gekuerzt = logik.kuerze_kontext_fuer_kategorie(info)
    abschnitte = {retrieval.abschnitt_von(t) for t in gekuerzt["treffer"]}
    assert "lösungsschritte" in abschnitte
    assert not abschnitte & {"typische ursachen", "wichtige rückfragen"}
    assert len(gekuerzt["kontext"]) <= len(info["kontext"])


def test_gezielter_kontext_ist_kuerzer_als_freie_suche():
    # Neue Auswahl: nur der passende Situations-Abschnitt statt Top-3-Treffer
    frage = "Am Drucker blinkt ein Licht für Papierstau"
    frei = retrieval.suche_mit_kontext(frage, quelle="drucker")
    gezielt = retrieval.waehle_kontext(frage, "drucker")
    assert gezielt["modus"] == "spezifisch"
    assert len(gezielt["treffer"]) == 1
    assert len(gezielt["kontext"]) < len(frei["kontext"])
