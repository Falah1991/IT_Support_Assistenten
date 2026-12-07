"""
retrieval.py - Lokaler BM25-Wissensabruf ohne Datenbank, Embeddings oder Zusatzmodell.

Enthält:
- deutsche Tokenisierung mit Umlaut-Vereinheitlichung, Stoppwörtern und leichtem Stemming,
- Synonym- und Phrasen-Erweiterung,
- Tippfehler- und Kompositum-Erweiterung,
- BM25-Index im RAM mit optionalem Pickle-Cache,
- Themenfilter, support_only-Filter und Kontextbudget.

Die Chunk-Struktur (id, quelle, pfad, support_only, text) bleibt so, dass später
auch ein Embedding- oder Datenbank-Backend dieselben Felder nutzen kann.
"""

import difflib
import hashlib
import json
import math
import pickle
import re
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import config
import retrieval_config as cfg
import chunk_markdown

_INDEX = None
_INDEX_SIGNATUR = None


# ---------------------------------------------------------------------------
# Tokenisierung
# ---------------------------------------------------------------------------

def normalisiere(text: str) -> str:
    """Kleinschreibung, Umlaute/ß vereinheitlichen, Bindestriche entfernen."""
    text = (text or "").lower()
    text = text.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    text = text.replace("-", "")
    return text


_STOPWOERTER_NORMALISIERT = {normalisiere(wort) for wort in cfg.STOPWOERTER}


def stemme(wort: str) -> str:
    """
    Leichtes deutsches Stemming: nur Flexionsendungen entfernen.
    Derivationsendungen wie -ung bleiben erhalten, damit "Lösung" nicht zu "lös"
    verkürzt wird.
    """
    for endung in ("ungen", "en", "er", "es", "em", "et", "e", "n", "s"):
        if len(wort) > len(endung) + 3 and wort.endswith(endung):
            return wort[: -len(endung)]
    return wort


def tokenisiere(text: str, stopwoerter_entfernen: bool = True) -> list:
    """Zerlegt Text in normalisierte, gestemmte Tokens."""
    text = normalisiere(text)
    roh = re.findall(r"[a-z0-9]+", text)
    if stopwoerter_entfernen:
        roh = [wort for wort in roh if wort not in _STOPWOERTER_NORMALISIERT]
    return [stemme(wort) for wort in roh if wort]


# ---------------------------------------------------------------------------
# Synonyme und Query-Erweiterung
# ---------------------------------------------------------------------------

def _baue_synonym_map():
    """Map: gestemmtes Wort -> Menge gestemmter Synonyme."""
    mapping = {}
    for gruppe in cfg.SYNONYM_GRUPPEN:
        tokens = []
        for begriff in gruppe:
            tokens.extend(tokenisiere(begriff))
        for token in tokens:
            mapping.setdefault(token, set()).update(tokens)
    return mapping


_SYNONYM_MAP = _baue_synonym_map()


def erweitere_query(text: str) -> list:
    """Tokenisiert die Frage und ergänzt Synonyme und Phrasen."""
    basis = tokenisiere(text)
    erweitert = list(basis)

    for token in basis:
        erweitert.extend(_SYNONYM_MAP.get(token, ()))

    normalisiert = normalisiere(text)
    for phrase, ergaenzungen in cfg.SYNONYM_PHRASEN.items():
        if normalisiere(phrase) in normalisiert:
            for ergaenzung in ergaenzungen:
                erweitert.extend(tokenisiere(ergaenzung))

    return erweitert


def erweitere_query_mit_vokabular(tokens: list, vokabular: set) -> list:
    """Ergänzt Tippfehler und Teilwörter (Komposita) aus dem Index-Vokabular."""
    ergebnis = list(tokens)
    vokabular_sortiert = sorted(vokabular)

    for token in tokens:
        if token in vokabular:
            continue
        # Tippfehler nur bei längeren Wörtern, damit kurze Wörter nicht
        # versehentlich auf ähnliche Fachbegriffe abgebildet werden.
        if len(token) >= cfg.KOMPOSITA_MIN_LAENGE:
            naehe = difflib.get_close_matches(
                token, vokabular_sortiert, n=1, cutoff=cfg.TYPOSCHWELLE
            )
            ergebnis.extend(naehe)
        # Teilwort / Kompositum
        if len(token) >= cfg.KOMPOSITA_MIN_LAENGE:
            treffer = [
                wort
                for wort in vokabular_sortiert
                if len(wort) >= 4
                and (token in wort or wort in token)
                and abs(len(wort) - len(token)) >= 2
            ][:3]
            ergebnis.extend(treffer)
    return ergebnis


# ---------------------------------------------------------------------------
# BM25-Index
# ---------------------------------------------------------------------------

def chunks_signatur() -> str:
    """Signatur der chunks.jsonl für den Cache-Vergleich."""
    if not cfg.CHUNKS_DATEI.is_file():
        return ""
    h = hashlib.sha256()
    h.update(cfg.CHUNKS_DATEI.read_bytes())
    return h.hexdigest()


class BM25Index:
    """Einfacher BM25-Index über die Chunks."""

    def __init__(self, chunks):
        self.chunks = chunks
        self.signatur = chunks_signatur()
        self.doc_tokens = [self._dokument_tokens(chunk) for chunk in chunks]
        self.doc_len = [len(tokens) for tokens in self.doc_tokens]
        self.avgdl = sum(self.doc_len) / len(self.doc_len) if self.doc_len else 0.0
        self.tf = [Counter(tokens) for tokens in self.doc_tokens]
        self.vokabular = set()
        for tokens in self.doc_tokens:
            self.vokabular.update(tokens)
        self.idf = self._berechne_idf()

    def _dokument_tokens(self, chunk):
        """Fließtext + Pfad/Überschriften (doppelt gewichtet)."""
        text_tokens = tokenisiere(chunk.get("text", ""))
        pfad_tokens = tokenisiere(chunk.get("pfad", ""))
        return text_tokens + pfad_tokens * 2

    def _berechne_idf(self):
        n = len(self.chunks)
        df = Counter()
        for tokens in self.doc_tokens:
            for token in set(tokens):
                df[token] += 1
        return {
            token: math.log((n - haeufigkeit + 0.5) / (haeufigkeit + 0.5) + 1.0)
            for token, haeufigkeit in df.items()
        }

    def score(self, query_tokens, doc_index):
        """BM25-Score eines Dokuments für die Query-Tokens."""
        score = 0.0
        dl = self.doc_len[doc_index]
        if not dl:
            return 0.0
        for token, qtf in Counter(query_tokens).items():
            idf = self.idf.get(token)
            if idf is None:
                continue
            tf = self.tf[doc_index].get(token, 0)
            if not tf:
                continue
            nenner = tf + cfg.BM25_K1 * (1 - cfg.BM25_B + cfg.BM25_B * dl / self.avgdl)
            score += idf * (tf * (cfg.BM25_K1 + 1) / nenner) * qtf
        return score

    def search(self, frage, top_k=None, min_score=None, quelle=None,
               support_only=None):
        """Sucht die besten Chunks. Gibt [] zurück, wenn der beste Score zu niedrig ist."""
        top_k = cfg.TOP_K if top_k is None else top_k
        min_score = cfg.MIN_SCORE if min_score is None else min_score
        if support_only is None:
            support_only = cfg.SUPPORT_ONLY_ANZEIGEN

        query_tokens = erweitere_query(frage)
        query_tokens = erweitere_query_mit_vokabular(query_tokens, self.vokabular)
        if not query_tokens:
            return []

        kandidaten = []
        for index, chunk in enumerate(self.chunks):
            if quelle and chunk.get("quelle") != quelle:
                continue
            if not support_only and chunk.get("support_only"):
                continue
            score = self.score(query_tokens, index)
            if score > 0:
                pfad_normalisiert = normalisiere(chunk.get("pfad", ""))
                for abschnitt, bonus in cfg.ABSCHNITT_BONUS.items():
                    if normalisiere(abschnitt) in pfad_normalisiert:
                        score += bonus
                kandidaten.append((score, index))

        if not kandidaten:
            return []
        kandidaten.sort(key=lambda paar: paar[0], reverse=True)
        if kandidaten[0][0] < min_score:
            return []

        treffer = []
        for score, index in kandidaten[:top_k]:
            if score < min_score:
                continue
            chunk = dict(self.chunks[index])
            chunk["score"] = round(score, 3)
            treffer.append(chunk)
        return treffer


# ---------------------------------------------------------------------------
# Index-Cache und öffentliche API
# ---------------------------------------------------------------------------

def _index_aus_cache_laden():
    """Lädt den Pickle-Cache, wenn die Signatur zu chunks.jsonl passt."""
    if not cfg.INDEX_CACHE_DATEI.is_file():
        return None
    try:
        with cfg.INDEX_CACHE_DATEI.open("rb") as datei:
            index = pickle.load(datei)
        if getattr(index, "signatur", None) == chunks_signatur():
            return index
    except (OSError, pickle.PickleError, AttributeError):
        return None
    return None


def _index_speichern(index):
    """Schreibt den Index als Pickle-Cache."""
    try:
        with cfg.INDEX_CACHE_DATEI.open("wb") as datei:
            pickle.dump(index, datei, protocol=pickle.HIGHEST_PROTOCOL)
    except OSError:
        pass


def get_index(force: bool = False):
    """Baut den Index beim ersten Zugriff auf und cached ihn im RAM/Pickle."""
    global _INDEX, _INDEX_SIGNATUR
    signatur = chunks_signatur()
    if not force and _INDEX is not None and _INDEX_SIGNATUR == signatur:
        return _INDEX

    index = None if force else _index_aus_cache_laden()
    if index is None:
        chunks = chunk_markdown.lade_chunks()
        index = BM25Index(chunks)
        _index_speichern(index)

    _INDEX = index
    _INDEX_SIGNATUR = signatur
    return index


def themenfilter(frage: str):
    """Liefert die Quelle, wenn die Frage eindeutig ein Thema nennt."""
    tokens = tokenisiere(frage)
    treffer = []
    for quelle, begriffe in cfg.THEMEN_FILTER.items():
        for begriff in begriffe:
            begriff_tokens = tokenisiere(begriff)
            if not begriff_tokens:
                continue
            passt = True
            for begriff_token in begriff_tokens:
                gefunden = False
                for token in tokens:
                    if begriff_token == token:
                        gefunden = True
                        break
                    if (
                        len(begriff_token) >= 5
                        and len(token) >= 4
                        and (begriff_token in token or token in begriff_token)
                    ):
                        gefunden = True
                        break
                if not gefunden:
                    passt = False
                    break
            if passt:
                treffer.append(quelle)
                break
    return treffer[0] if len(treffer) == 1 else None


def abschnitt_von(chunk):
    """Liefert den bekannten Abschnittsschlüssel (z. B. 'lösungsschritte') oder ''."""
    pfad = normalisiere(chunk.get("pfad", ""))
    for abschnitt in cfg.ABSCHNITT_REIHENFOLGE:
        if normalisiere(abschnitt) in pfad:
            return abschnitt
    return ""


def ordne_treffer(treffer):
    """
    Sortiert die Treffer für das Modell: Lösungsschritte zuerst, Eskalations-
    kriterien zuletzt; innerhalb eines Abschnitts nach Score.
    """
    rang = {abschnitt: i for i, abschnitt in enumerate(cfg.ABSCHNITT_REIHENFOLGE)}
    unbekannt = len(rang) - 1  # unbekannte Abschnitte vor "Wann eskalieren"
    return sorted(
        treffer,
        key=lambda t: (rang.get(abschnitt_von(t), unbekannt - 0.5), -(t.get("score") or 0.0)),
    )


def kern_abschnitte(quelle, abschnitte=None):
    """
    Liefert die Chunks der gewünschten Abschnitte einer Quelle (ohne Suche).
    Wird genutzt, wenn das Thema bekannt ist, die Nachricht aber keine
    Suchbegriffe enthält (z. B. "Hat leider nicht geholfen").
    """
    abschnitte = cfg.FALLBACK_ABSCHNITTE if abschnitte is None else abschnitte
    ergebnis = []
    for chunk in get_index().chunks:
        if chunk.get("quelle") != quelle or chunk.get("support_only"):
            continue
        if abschnitt_von(chunk) in abschnitte:
            kopie = dict(chunk)
            kopie["score"] = 0.0
            ergebnis.append(kopie)
    return ergebnis


def baue_kontext(treffer, max_chars=None):
    """Baut den Kontexttext aus den Treffern und beachtet das Zeichenbudget."""
    max_chars = cfg.MAX_CONTEXT_CHARS if max_chars is None else max_chars
    teile = []
    zeichen = 0
    for treffer_chunk in treffer:
        kopf = f"[Quelle: {treffer_chunk['pfad']}]"
        hinweis = cfg.ABSCHNITT_HINWEIS.get(abschnitt_von(treffer_chunk))
        if hinweis:
            kopf += f"\n[{hinweis}]"
        block = f"{kopf}\n{treffer_chunk['text'].strip()}"
        if treffer_chunk.get("support_only"):
            block = "[Hinweis: Support-Wissen, nur erklären, nicht als Anleitung ausgeben]\n" + block
        if zeichen + len(block) > max_chars and teile:
            break
        if len(block) > max_chars:
            block = block[:max_chars].rstrip() + "\n[... gekürzt ...]"
        teile.append(block)
        zeichen += len(block)
    return "\n\n".join(teile)


def protokolliere_anfrage(kategorie, treffer, suchdauer, ttft, gesamt,
                          frage, kontext_zeichen=0):
    """
    Schreibt einen datensparsamen JSONL-Eintrag. Der Fragetext wird nicht
    gespeichert, nur Länge und SHA-256-Hash.
    """
    if not cfg.LOG_AKTIV:
        return
    frage = frage or ""
    eintrag = {
        "zeitpunkt": datetime.now(timezone.utc).isoformat(),
        "kategorie": kategorie,
        "treffer": [
            {"id": t.get("id"), "score": t.get("score")}
            for t in (treffer or [])
        ],
        "suchdauer_ms": round(float(suchdauer) * 1000, 2),
        "ttft_s": round(float(ttft), 3),
        "gesamt_s": round(float(gesamt), 3),
        "frage_len": len(frage),
        "frage_hash": hashlib.sha256(frage.encode("utf-8")).hexdigest(),
        "kontext_zeichen": int(kontext_zeichen),
        "mock": bool(config.MOCK),
    }
    try:
        with cfg.LOG_DATEI.open("a", encoding="utf-8") as datei:
            datei.write(json.dumps(eintrag, ensure_ascii=False) + "\n")
    except OSError:
        # Logging darf die Chat-Anfrage nie blockieren.
        pass


def suche_mit_kontext(frage, top_k=None, min_score=None, quelle=None,
                      support_only=None, zusatz_frage=None):
    """
    Bequeme Funktion für die App: Treffer, Kontext und Themenfilter.

    - quelle: begrenzt die Suche auf ein Thema (z. B. die erkannte Kategorie).
      Ohne Angabe greift der Themenfilter der Frage.
    - zusatz_frage: z. B. die vorherige Nutzernachricht, damit Folgenachrichten
      wie "Hat leider nicht geholfen" den Gesprächsbezug behalten.
    - Ist das Thema bekannt, enthält der Kontext immer die Lösungsschritte;
      ohne Treffer werden Lösungsschritte und Eskalationskriterien geliefert.
    """
    index = get_index()
    filter_quelle = quelle if quelle is not None else themenfilter(frage)
    if min_score is None:
        min_score = cfg.MIN_SCORE if filter_quelle else cfg.MIN_SCORE_OHNE_FILTER
    such_text = f"{frage}\n{zusatz_frage}" if zusatz_frage else frage

    treffer = index.search(
        such_text,
        top_k=top_k,
        min_score=min_score,
        quelle=filter_quelle,
        support_only=support_only,
    )

    if filter_quelle:
        if not treffer:
            treffer = kern_abschnitte(filter_quelle)
        elif not any(abschnitt_von(t) == "lösungsschritte" for t in treffer):
            treffer = kern_abschnitte(filter_quelle, ("lösungsschritte",)) + treffer
    treffer = ordne_treffer(treffer)

    return {
        "treffer": treffer,
        "kontext": baue_kontext(treffer),
        "filter": filter_quelle,
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="BM25-Suche über die Wissens-Chunks.")
    parser.add_argument("frage", nargs="+", help="Suchfrage")
    parser.add_argument("--top-k", type=int, default=cfg.TOP_K)
    parser.add_argument("--min-score", type=float, default=cfg.MIN_SCORE)
    args = parser.parse_args()
    ergebnis = suche_mit_kontext(
        " ".join(args.frage),
        top_k=args.top_k,
        min_score=args.min_score,
    )
    print(json.dumps(ergebnis, ensure_ascii=False, indent=2))
