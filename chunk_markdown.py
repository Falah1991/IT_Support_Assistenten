"""
chunk_markdown.py - Erzeugt aus den Wissensdateien die Chunks für das Retrieval.

Ablauf:
- Alle konfigurierten Markdown-Dateien aus wissen/ einlesen.
- Pro Abschnitt (## Überschrift) einen Chunk erzeugen.
- Den Abschnitt "Hinweise für die KI (Verhalten)" überspringen.
- support_only aus Überschrift oder Marker "support_only: true" ableiten.
- Zeile "Stichwörter: a, b, c" als Feld stichwoerter speichern (nicht im Text).
- chunks.jsonl für alle Dateien schreiben.
- Nur neu bauen, wenn sich eine Datei geändert hat (SHA-256 im Manifest).

Aufruf:
    python chunk_markdown.py
    python chunk_markdown.py --force
    python chunk_markdown.py --stats
"""

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import retrieval_config as cfg


def datei_hash(pfad: Path) -> str:
    """SHA-256 einer Datei."""
    h = hashlib.sha256()
    with pfad.open("rb") as datei:
        for block in iter(lambda: datei.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def lade_manifest() -> dict:
    """Liest das Manifest mit den Datei-Hashes."""
    if not cfg.MANIFEST_DATEI.is_file():
        return {"dateien": {}}
    try:
        with cfg.MANIFEST_DATEI.open("r", encoding="utf-8") as datei:
            return json.load(datei)
    except (OSError, json.JSONDecodeError):
        return {"dateien": {}}


def speichere_manifest(dateien: dict) -> None:
    """Schreibt das Manifest atomar (erst temporär, dann ersetzen)."""
    inhalt = {
        "stand": datetime.now(timezone.utc).isoformat(),
        "dateien": dateien,
    }
    temp = cfg.MANIFEST_DATEI.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8") as datei:
        json.dump(inhalt, datei, ensure_ascii=False, indent=2)
    temp.replace(cfg.MANIFEST_DATEI)


def muss_neu_gebaut_werden(force: bool = False) -> bool:
    """Prüft, ob chunks.jsonl fehlt oder eine Quelldatei geändert wurde."""
    if force or not cfg.CHUNKS_DATEI.is_file():
        return True
    manifest = lade_manifest().get("dateien", {})
    for name in cfg.QUELLEN.values():
        pfad = cfg.WISSEN_ORDNER / name
        if not pfad.is_file():
            continue
        eintrag = manifest.get(name, {})
        if eintrag.get("sha256") != datei_hash(pfad):
            return True
    # Wenn eine Datei aus dem Manifest verschwunden ist, neu bauen.
    for name in manifest:
        if name not in cfg.QUELLEN.values():
            return True
    return False


def _slug(text: str) -> str:
    """Erzeugt einen stabilen, lesbaren ID-Teil ohne Sonderzeichen."""
    text = text.lower()
    text = text.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "abschnitt"


def _teile_text(text: str, max_chars: int, overlap: int):
    """Teilt langen Text in überlappende Stücke."""
    text = text.strip()
    if len(text) <= max_chars:
        return [text]
    teile = []
    start = 0
    while start < len(text):
        ende = min(len(text), start + max_chars)
        teile.append(text[start:ende].strip())
        if ende >= len(text):
            break
        start = max(start + 1, ende - overlap)
    return [t for t in teile if t]


def _ist_support_only(ueberschrift: str, abschnitt: str) -> bool:
    """Erkennt Support-only-Abschnitte über Überschrift oder Marker."""
    titel = ueberschrift.lower()
    if any(marker in titel for marker in cfg.SUPPORT_ONLY_HEADINGS):
        return True
    for zeile in abschnitt.splitlines():
        if zeile.strip().lower().startswith(cfg.SUPPORT_ONLY_MARKER):
            wert = zeile.split(":", 1)[1].strip().lower()
            return wert in ("true", "1", "ja", "yes")
    return False


_STICHWORT_PRAEFIXE = ("stichwörter:", "stichwoerter:")


def _trenne_stichwoerter(rumpf: str):
    """
    Entfernt die Zeile "Stichwörter: a, b, c" aus einem Abschnitt und gibt
    (text_ohne_zeile, [stichwörter]) zurück. Die Stichwörter steuern die
    gezielte Auswahl des Abschnitts; an das Modell gehen sie nicht.
    """
    stichwoerter = []
    zeilen = []
    for zeile in rumpf.splitlines():
        if zeile.strip().lower().startswith(_STICHWORT_PRAEFIXE):
            werte = zeile.split(":", 1)[1]
            stichwoerter.extend(w.strip() for w in werte.split(",") if w.strip())
        else:
            zeilen.append(zeile)
    return "\n".join(zeilen).strip("\n"), stichwoerter


def _soll_ueberschrift_uebersprungen_werden(ueberschrift: str) -> bool:
    """Überspringt den Verhaltensabschnitt für die KI."""
    titel = ueberschrift.lower()
    return any(marker in titel for marker in cfg.SKIP_HEADINGS)


def parse_markdown(dateiname: str, quelle: str, text: str):
    """Zerlegt eine Markdown-Datei in Chunks."""
    zeilen = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    abschnitte = []
    aktuelle_ueberschrift = None
    aktuelle_zeilen = []

    def abschnitt_abschliessen():
        if aktuelle_ueberschrift is None:
            return
        inhalt = "\n".join(aktuelle_zeilen).strip()
        if not inhalt:
            return
        abschnitte.append((aktuelle_ueberschrift, inhalt))

    for zeile in zeilen:
        if zeile.startswith("## "):
            abschnitt_abschliessen()
            aktuelle_ueberschrift = zeile[3:].strip()
            aktuelle_zeilen = [zeile]
        elif aktuelle_ueberschrift is not None:
            aktuelle_zeilen.append(zeile)
    abschnitt_abschliessen()

    chunks = []
    for ueberschrift, abschnitt in abschnitte:
        if _soll_ueberschrift_uebersprungen_werden(ueberschrift):
            continue
        support_only = _ist_support_only(ueberschrift, abschnitt)
        kopf = f"## {ueberschrift}\n"
        rumpf = abschnitt
        if rumpf.startswith(kopf.strip()):
            rumpf = rumpf[len(kopf.strip()):].lstrip("\n")
        rumpf, stichwoerter = _trenne_stichwoerter(rumpf)
        teile = _teile_text(rumpf, cfg.MAX_CHARS, cfg.CHUNK_OVERLAP)
        if not teile:
            continue
        for index, teil in enumerate(teile, 1):
            if len(teil) < cfg.MIN_CHUNK_CHARS:
                continue
            pfad = f"{dateiname} > {ueberschrift}"
            if len(teile) > 1:
                pfad += f" > Teil {index}/{len(teile)}"
            chunk_id = f"{quelle}::{_slug(ueberschrift)}::{index}"
            chunks.append({
                "id": chunk_id,
                "quelle": quelle,
                "pfad": pfad,
                "support_only": support_only,
                "stichwoerter": stichwoerter,
                "text": f"{kopf}{teil}".strip(),
            })
    return chunks


def baue_chunks(force: bool = False) -> list:
    """Liest alle Quelldateien und schreibt chunks.jsonl."""
    cfg.DATA_ORDNER.mkdir(parents=True, exist_ok=True)
    if not force and not muss_neu_gebaut_werden():
        print("[OK] Keine Änderungen an den Wissensdateien. chunks.jsonl bleibt unverändert.")
        with cfg.CHUNKS_DATEI.open("r", encoding="utf-8") as datei:
            return [json.loads(zeile) for zeile in datei if zeile.strip()]

    alle_chunks = []
    manifest_dateien = {}
    for quelle, dateiname in cfg.QUELLEN.items():
        pfad = cfg.WISSEN_ORDNER / dateiname
        if not pfad.is_file():
            print(f"[WARNUNG] Datei fehlt: {pfad}")
            continue
        text = pfad.read_text(encoding="utf-8")
        chunks = parse_markdown(dateiname, quelle, text)
        alle_chunks.extend(chunks)
        manifest_dateien[dateiname] = {
            "sha256": datei_hash(pfad),
            "mtime": datetime.fromtimestamp(pfad.stat().st_mtime, timezone.utc).isoformat(),
        }
        print(f"[OK] {dateiname}: {len(chunks)} Chunks")

    temp = cfg.CHUNKS_DATEI.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8") as datei:
        for chunk in alle_chunks:
            datei.write(json.dumps(chunk, ensure_ascii=False) + "\n")
    temp.replace(cfg.CHUNKS_DATEI)
    speichere_manifest(manifest_dateien)

    print(f"[OK] {len(alle_chunks)} Chunks in {cfg.CHUNKS_DATEI.name} geschrieben.")
    return alle_chunks


def lade_chunks() -> list:
    """Lädt chunks.jsonl, baut bei Bedarf neu."""
    if muss_neu_gebaut_werden():
        return baue_chunks()
    with cfg.CHUNKS_DATEI.open("r", encoding="utf-8") as datei:
        return [json.loads(zeile) for zeile in datei if zeile.strip()]


def main():
    parser = argparse.ArgumentParser(description="Erzeugt Chunks aus den Wissensdateien.")
    parser.add_argument("--force", action="store_true", help="Neuaufbau erzwingen")
    parser.add_argument("--stats", action="store_true", help="Nur Statistik ausgeben")
    args = parser.parse_args()

    if args.stats:
        chunks = lade_chunks()
        print(f"Chunks: {len(chunks)}")
        for quelle in cfg.QUELLEN:
            anzahl = sum(1 for c in chunks if c["quelle"] == quelle)
            support = sum(1 for c in chunks if c["quelle"] == quelle and c["support_only"])
            print(f"  {quelle}: {anzahl} Chunks ({support} support_only)")
        return 0

    baue_chunks(force=args.force)
    return 0


if __name__ == "__main__":
    sys.exit(main())
