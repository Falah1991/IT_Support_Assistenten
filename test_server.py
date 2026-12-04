"""
test_server.py - API-Tests für das FastAPI-Backend (pytest).

Läuft vollständig mit dem Mock-Modell (MOCK_LLM=1), damit kein llama-server
nötig ist. Prüft Statusendpunkt, Ereignisreihenfolge, Validierung, Fehlerfall,
Sicherheits-Header und die Auslieferung der statischen Oberfläche.
"""

import json
import os

# Mock-Modus VOR dem Import von config/server aktivieren
os.environ["MOCK_LLM"] = "1"
os.environ.pop("IT_SUPPORT_MOCK", None)

from fastapi.testclient import TestClient  # noqa: E402

import config  # noqa: E402
import llm  # noqa: E402
import server  # noqa: E402

config.MOCK = True
client = TestClient(server.app)


def ereignisse(antwort):
    """Wandelt eine NDJSON-Antwort in eine Liste von Dictionaries um."""
    return [json.loads(zeile) for zeile in antwort.text.splitlines() if zeile.strip()]


def chat(nachricht, **optionen):
    """Kurzer Helfer für POST /api/chat."""
    daten = {
        "nachricht": nachricht,
        "verlauf": [],
        "kategorie": "Automatisch",
        "wissensbasis": True,
        "temperatur": 0.0,
        "max_tokens": 512,
    }
    daten.update(optionen)
    return client.post("/api/chat", json=daten)


def test_status_liefert_alle_werte():
    antwort = client.get("/api/status")
    assert antwort.status_code == 200
    daten = antwort.json()
    assert daten["erreichbar"] is True
    assert daten["mock"] is True
    assert daten["modell"].startswith("mock-llama-lokal")
    assert "wlan" in daten["kategorien"]
    assert daten["kontakt"]
    assert daten["standardwerte"]["temperatur"] == config.STANDARD_TEMPERATUR
    assert daten["standardwerte"]["max_tokens"] == config.STANDARD_MAX_TOKENS
    assert "Passwörter" in daten["hinweis"]


def test_ereignisreihenfolge_meta_token_ende():
    antwort = chat("Mein WLAN verbindet sich im Büro nicht mehr.")
    assert antwort.status_code == 200
    assert antwort.headers["content-type"].startswith("application/x-ndjson")

    ereignis_liste = ereignisse(antwort)
    typen = [e["typ"] for e in ereignis_liste]
    assert typen[0] == "meta"
    assert typen[-1] == "ende"
    assert "token" in typen

    meta = ereignis_liste[0]
    assert meta["kategorie"] == "wlan"
    assert meta["warnung"] is None

    ende = ereignis_liste[-1]
    for schluessel in (
        "antwort_final", "antwort_roh", "eskalation", "eskalation_durch",
        "filter_treffer", "zeit_erstes_token", "gesamtzeit",
        "tokens_pro_sekunde", "modell",
    ):
        assert schluessel in ende
    assert ende["antwort_final"]
    assert ende["eskalation"] is False
    assert ende["filter_treffer"] == []
    assert ende["modell"].startswith("mock-llama-lokal")


def test_manuelle_kategorie_bleibt_fest():
    antwort = chat(
        "Der Drucker im Flur druckt nicht.",
        kategorie="drucker",
        wissensbasis=False,
    )
    assert antwort.status_code == 200
    assert ereignisse(antwort)[0]["kategorie"] == "drucker"


def test_eingabewarnung_ohne_modellaufruf():
    antwort = chat("Mein Passwort: Geheim123!")
    assert antwort.status_code == 200
    ereignis_liste = ereignisse(antwort)
    assert [e["typ"] for e in ereignis_liste] == ["meta", "ende"]
    assert ereignis_liste[0]["warnung"]
    assert "Datenschutz" in ereignis_liste[-1]["antwort_final"]


def test_regel_eskalation_vor_dem_modell():
    antwort = chat("Auf dem Bildschirm steht Ransomware und alle Dateien sind verschlüsselt.")
    assert antwort.status_code == 200
    ereignis_liste = ereignisse(antwort)
    assert ereignis_liste[0]["typ"] == "meta"
    ende = ereignis_liste[-1]
    assert ende["typ"] == "ende"
    assert ende["eskalation"] is True
    assert ende["eskalation_durch"] == "regel"


def test_validierung_lehnt_ungueltige_eingaben_ab():
    assert chat("").status_code == 422
    assert chat("x" * 2001).status_code == 422
    assert chat("Test", kategorie="unbekannt").status_code == 422
    assert chat("Test", temperatur=2.0).status_code == 422

    ungueltiger_verlauf = client.post(
        "/api/chat",
        json={"nachricht": "Test", "verlauf": [{"rolle": "system", "inhalt": "x"}]},
    )
    assert ungueltiger_verlauf.status_code == 422


def test_fehlerfall_llama_nicht_erreichbar(monkeypatch):
    def kaputter_stream(*args, **kwargs):
        raise llm.LLMFehler("Der llama-server ist im Test nicht erreichbar.")
        yield  # pragma: no cover - macht die Funktion zum Generator

    monkeypatch.setattr(llm, "chat_stream", kaputter_stream)

    antwort = chat("Mein WLAN geht nicht.")
    assert antwort.status_code == 200
    ereignis_liste = ereignisse(antwort)
    assert len(ereignis_liste) == 1
    assert ereignis_liste[0]["typ"] == "fehler"
    assert "nicht erreichbar" in ereignis_liste[0]["meldung"]


def test_warmup_gueltig():
    antwort = client.post("/api/warmup", json={"kategorie": "wlan", "wissensbasis": True})
    assert antwort.status_code == 200
    assert antwort.json()["ok"] is True


def test_warmup_validierung():
    assert client.post("/api/warmup", json={"kategorie": "Automatisch"}).status_code == 422
    assert client.post("/api/warmup", json={"kategorie": "unbekannt"}).status_code == 422


def test_sicherheits_header_und_keine_cookies():
    antwort = client.get("/")
    assert antwort.status_code == 200
    csp = antwort.headers["content-security-policy"]
    assert "default-src 'self'" in csp
    assert "script-src 'self'" in csp
    assert antwort.headers["x-content-type-options"] == "nosniff"
    assert antwort.headers["x-frame-options"] == "DENY"
    assert "set-cookie" not in {k.lower() for k in antwort.headers}


def test_statische_dateien_und_keine_externen_ressourcen():
    html = client.get("/").text
    assert "http://" not in html and "https://" not in html
    assert client.get("/static/style.css").status_code == 200
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/favicon.svg").status_code == 200
