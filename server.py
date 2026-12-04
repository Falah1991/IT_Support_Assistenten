"""
server.py - FastAPI-Backend für den lokalen IT-Support-Assistenten.

Architektur:
    Browser (static/) -> FastAPI (diese Datei) -> logik.py -> llama-server

Wichtige Eigenschaften:
- Enthält KEINE Fach- oder Sicherheitsregeln; die Logik bleibt in logik.py.
- Speichert nichts: Der Verlauf kommt bei jeder Anfrage vom Browser und wird
  nur für die Dauer der Anfrage im Arbeitsspeicher gehalten.
- Streamt die Ereignisse von logik.beantworte() als NDJSON (eine JSON-Zeile
  pro Ereignis).
- Setzt Sicherheits-Header inklusive Content-Security-Policy.
- Bindet ausschließlich an 127.0.0.1:8000 und setzt keine Cookies.
"""

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

import config
import llm
import logik

BASIS_ORDNER = Path(__file__).resolve().parent
STATIC_ORDNER = BASIS_ORDNER / "static"
logger = logging.getLogger("it_support")


async def _startup_warmup():
    """Wärmt den stabilen System-Prompt im Hintergrund vor."""
    try:
        await asyncio.to_thread(logik.warmup)
    except Exception as fehler:  # noqa: BLE001 - Start darf nicht abbrechen
        logger.warning("Startup-Warmup fehlgeschlagen: %s", type(fehler).__name__)


@asynccontextmanager
async def lifespan(app):
    """Startet den Warm-up, ohne den Serverstart zu blockieren."""
    if not config.MOCK:
        asyncio.create_task(_startup_warmup())
    yield


app = FastAPI(
    title="Lokaler IT-Support-Assistent",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
    lifespan=lifespan,
)

# Statische Dateien (HTML, CSS, JS, Favicon) unter /static ausliefern
app.mount("/static", StaticFiles(directory=str(STATIC_ORDNER)), name="static")


# ==============================================================================
# Sicherheits-Header für alle Antworten
# ==============================================================================

@app.middleware("http")
async def sicherheits_header(request: Request, call_next):
    """
    Setzt Sicherheits-Header. Die CSP erlaubt nur eigene Ressourcen
    (default-src 'self'), damit keine externen Skripte/CDNs geladen werden.
    """
    antwort = await call_next(request)
    antwort.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "img-src 'self' data:; "
        "font-src 'self'; "
        "connect-src 'self'; "
        "object-src 'none'; "
        "base-uri 'none'; "
        "form-action 'self'; "
        "frame-ancestors 'none'"
    )
    antwort.headers["X-Content-Type-Options"] = "nosniff"
    antwort.headers["X-Frame-Options"] = "DENY"
    antwort.headers["Referrer-Policy"] = "no-referrer"
    antwort.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    antwort.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    antwort.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    return antwort


# ==============================================================================
# Datenmodelle (Eingabe-Validierung)
# ==============================================================================

class VerlaufEintrag(BaseModel):
    """Eine frühere Nachricht aus dem Browser-Verlauf."""
    rolle: Literal["user", "assistant"]
    inhalt: str = Field(min_length=1, max_length=8000)


class ChatAnfrage(BaseModel):
    """JSON-Body für POST /api/chat."""
    nachricht: str = Field(min_length=1, max_length=2000)
    verlauf: list[VerlaufEintrag] = Field(default_factory=list, max_length=40)
    kategorie: str = "Automatisch"
    wissensbasis: bool = True
    temperatur: float = Field(default=config.STANDARD_TEMPERATUR, ge=0.0, le=1.0)
    max_tokens: int = Field(default=config.STANDARD_MAX_TOKENS, ge=16, le=2048)

    @field_validator("nachricht")
    @classmethod
    def nachricht_nicht_leer(cls, wert):
        """Lehnt reine Leerzeichen-Eingaben ab."""
        if not wert.strip():
            raise ValueError("Die Nachricht darf nicht leer sein.")
        return wert.strip()

    @field_validator("kategorie")
    @classmethod
    def kategorie_gueltig(cls, wert):
        """Erlaubt nur 'Automatisch' oder eine der definierten Kategorien."""
        if wert not in config.KATEGORIE_AUSWAHL:
            raise ValueError(
                "Ungültige Kategorie. Erlaubt sind: "
                + ", ".join(config.KATEGORIE_AUSWAHL)
            )
        return wert


# ==============================================================================
# Endpunkte
# ==============================================================================

class WarmupAnfrage(BaseModel):
    """JSON-Body für POST /api/warmup."""
    kategorie: str
    wissensbasis: bool = True

    @field_validator("kategorie")
    @classmethod
    def kategorie_gueltig(cls, wert):
        """Nur die vier konkreten Problemkategorien vorwärmen."""
        if wert not in ("wlan", "drucker", "softwarestart", "speicherplatz"):
            raise ValueError("Ungültige Kategorie für den Warm-up.")
        return wert


@app.get("/")
def startseite():
    """Liefert die HTML-Oberfläche aus static/index.html."""
    return FileResponse(
        STATIC_ORDNER / "index.html",
        media_type="text/html",
        headers={"Cache-Control": "no-store"},
    )


@app.get("/api/status")
def api_status():
    """
    Liefert den Serverzustand und alle Werte, die die Oberfläche benötigt.
    Die Erreichbarkeitsprüfung wirft nie eine Exception.
    """
    erreichbar, modellname = llm.pruefe_erverbindung()
    return {
        "erreichbar": erreichbar,
        "mock": config.MOCK,
        "modell": modellname or config.MODELLNAME or None,
        "kategorien": config.KATEGORIEN,
        "auswahl": config.KATEGORIE_AUSWAHL,
        "kontakt": config.KONTAKT_SUPPORT,
        "hinweis": config.HINWEIS_DATENSCHUTZ,
        "standardwerte": {
            "wissensbasis": True,
            "temperatur": config.STANDARD_TEMPERATUR,
            "max_tokens": config.STANDARD_MAX_TOKENS,
            "zielsystem": config.ZIELSYSTEM,
        },
    }


def _fehler_ereignis(meldung):
    """Baut eine NDJSON-Zeile für ein Fehlerereignis."""
    return json.dumps({"typ": "fehler", "meldung": meldung}, ensure_ascii=False) + "\n"


async def _ereignis_strom(anfrage: ChatAnfrage):
    """
    Wandelt die Ereignisse aus logik.beantworte() in NDJSON-Zeilen um.
    Fängt Verbindungsfehler ab und sendet stattdessen ein verständliches
    Fehlerereignis. Nachrichteninhalte werden nie geloggt.
    """
    verlauf = [
        {"role": eintrag.rolle, "content": eintrag.inhalt}
        for eintrag in anfrage.verlauf
    ]

    try:
        async for ereignis in logik.beantworte(
            nachricht=anfrage.nachricht,
            verlauf=verlauf,
            kategorie=anfrage.kategorie,
            wissensbasis=anfrage.wissensbasis,
            temperatur=anfrage.temperatur,
            max_tokens=anfrage.max_tokens,
        ):
            yield json.dumps(ereignis, ensure_ascii=False) + "\n"
    except llm.LLMFehler as fehler:
        yield _fehler_ereignis(str(fehler))
    except Exception as fehler:  # noqa: BLE001 - letzte Absicherung für die Oberfläche
        # Nur den Fehlertyp loggen, niemals den Nachrichteninhalt.
        logger.warning("Interner Fehler im Chat-Endpunkt: %s", type(fehler).__name__)
        yield _fehler_ereignis(
            "Es ist ein unerwarteter interner Fehler aufgetreten. "
            "Bitte versuchen Sie es erneut oder wenden Sie sich an den IT-Support."
        )


@app.post("/api/warmup")
async def api_warmup(anfrage: WarmupAnfrage):
    """
    Verarbeitet den System-Prompt der gewählten Kategorie einmal vor, damit
    der Prompt-Cache von llama.cpp gefüllt ist. Es wird nichts gespeichert.
    """
    try:
        await asyncio.to_thread(
            logik.warmup,
            anfrage.kategorie,
            anfrage.wissensbasis,
        )
        return {"ok": True}
    except Exception as fehler:  # noqa: BLE001 - Oberfläche soll nicht abbrechen
        logger.warning("Warm-up fehlgeschlagen: %s", type(fehler).__name__)
        return {"ok": False}


@app.post("/api/chat")
async def api_chat(anfrage: ChatAnfrage):
    """
    Nimmt eine Chat-Anfrage entgegen und streamt die Ereignisse als NDJSON.
    Jede Zeile ist ein eigenständiges JSON-Objekt (typ: meta/token/ende/fehler).
    """
    return StreamingResponse(
        _ereignis_strom(anfrage),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-store",
            "X-Accel-Buffering": "no",
        },
    )


if __name__ == "__main__":
    import uvicorn

    # Nur lokal erreichbar; kein share, kein 0.0.0.0.
    uvicorn.run(
        app,
        host=config.SERVER_HOST,
        port=config.SERVER_PORT,
        log_level="info",
    )
