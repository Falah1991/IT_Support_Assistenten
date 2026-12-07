"""
llm.py - Kommunikation mit dem lokalen llama.cpp-Server (llama-server).

Stellt Funktionen bereit für:
- Abfrage des geladenen Modellnamens über GET /v1/models
- Chat-Anfragen mit Wort-für-Wort-Streaming über POST /v1/chat/completions
- Zeitmessung (Zeit bis zum ersten Token, Gesamtzeit, Tokens pro Sekunde)
- Einen Mock-Modus (Umgebungsvariable MOCK_LLM=1), damit Anwendung und Tests
  auch ohne laufenden llama-server vorgeführt und geprüft werden können.

Hinweis zur Architektur (Regel 2):
Dieses Modul verwendet ausschließlich HTTP-Anfragen (requests) an die lokale API
und enthält keinerlei Funktionen zur Ausführung von Systembefehlen.
"""

import json
import re
import time
import requests
import config


class LLMFehler(Exception):
    """Verständlicher Fehler, wenn der llama-server nicht erreichbar ist."""
    pass


# Zwischenspeicher für den automatisch erkannten Modellnamen
_gecachter_modellname = None


def hole_modellname(erzwinge_neuabfrage=False):
    """
    Ermittelt den Namen des aktuellen Sprachmodells.
    Reihenfolge:
    1. Fester Name aus config.MODELLNAME (falls gesetzt)
    2. Im Mock-Modus: "mock-llama-lokal"
    3. Abfrage über GET {BASE_URL}/models vom llama-server
    """
    global _gecachter_modellname

    if config.MODELLNAME:
        return config.MODELLNAME

    if config.MOCK:
        return "mock-llama-lokal (Simulation)"

    if _gecachter_modellname and not erzwinge_neuabfrage:
        return _gecachter_modellname

    url = f"{config.BASE_URL.rstrip('/')}/models"
    try:
        antwort = requests.get(url, timeout=5)
        antwort.raise_for_status()
        daten = antwort.json()
        # OpenAI-kompatibles Format: {"data": [{"id": "..."}]}
        modelle = daten.get("data", [])
        if modelle and isinstance(modelle, list):
            modell_id = modelle[0].get("id", "").strip()
            if modell_id:
                _gecachter_modellname = modell_id
                return modell_id
        return "llama-server-modell"
    except requests.exceptions.RequestException as exc:
        raise LLMFehler(
            f"Der lokale llama-server unter {config.BASE_URL} ist nicht erreichbar. "
            "Bitte prüfen Sie, ob 'llama-server' gestartet wurde (Port 8080) "
            "oder starten Sie zum Testen ohne Server mit MOCK_LLM=1."
        ) from exc


def _zaehle_woerter_als_tokens(text):
    """
    Einfache und nachvollziehbare Schätzung der Token-Anzahl anhand der Wort- und
    Satzzeichenstücke, falls der Streaming-Server keine eigene Token-Statistik sendet.
    """
    if not text:
        return 0
    teile = re.findall(r"\w+|[^\w\s]", text)
    return max(1, len(teile))


# ==============================================================================
# MOCK-SIMULATION (nur aktiv, wenn config.MOCK == True)
# ==============================================================================

def _wissensguide_aus_system(system_text):
    """
    Schneidet die eingebettete Wissensbasis aus dem System-Prompt heraus.
    So kann der Mock-Modus die echten wissen/*.md-Dateien auswerten.
    """
    start_marker = "--- OFFIZIELLE WISSENSBASIS-ANLEITUNG"
    start = system_text.find(start_marker)
    if start < 0:
        return ""
    zeilen_ende = system_text.find("\n", start)
    if zeilen_ende < 0:
        return ""
    rest = system_text[zeilen_ende + 1:]
    ende = rest.find("--- ESKALATIONSREGELN")
    if ende >= 0:
        rest = rest[:ende]
    return rest.strip()


def _abschnitt_liste(guide, ueberschrift):
    """
    Liest nummerierte oder mit '-' beginnende Einträge eines Abschnitts
    (z. B. '## Lösungsschritte') aus der Wissensdatei.
    """
    treffer = re.search(rf"(?im)^##\s*{re.escape(ueberschrift)}\s*$", guide)
    if not treffer:
        return []
    rest = guide[treffer.end():]
    naechste = re.search(r"(?m)^##\s+", rest)
    if naechste:
        rest = rest[:naechste.start()]

    eintraege = []
    for zeile in rest.splitlines():
        zeile = zeile.strip()
        if not zeile:
            continue
        nummer = re.match(r"^\d+\.\s+(.*)$", zeile)
        punkt = re.match(r"^[-*]\s+(.*)$", zeile)
        if nummer:
            eintraege.append(nummer.group(1).strip())
        elif punkt:
            eintraege.append(punkt.group(1).strip())
    return eintraege


def _mock_antwort_aus_wissen(system_text):
    """
    Baut im Mock-Modus eine Antwort aus den Lösungsschritten der eingebetteten
    Wissensdatei. Dadurch spiegelt der Mock die fertigen wissen/*.md wider,
    ohne dass ein llama-server laufen muss.
    """
    guide = _wissensguide_aus_system(system_text)
    if not guide:
        return ""
    schritte = _abschnitt_liste(guide, "Lösungsschritte")
    if not schritte:
        return ""

    schritte = schritte[:5]
    antwort = "Gerne helfe ich Ihnen. Bitte gehen Sie diese Schritte durch:\n\n"
    antwort += "\n".join(f"{i}. {schritt}" for i, schritt in enumerate(schritte, 1))
    antwort += (
        "\n\nWenn die Schritte nicht helfen oder mehrere Personen betroffen sind, "
        "wenden Sie sich bitte an den IT-Support."
    )
    return antwort


def _mock_generiere_antwort(nachrichten):
    """
    Erzeugt eine realistische Beispielantwort für den Mock-Modus,
    damit Oberfläche und Testfälle ohne echten llama-server getestet werden können.
    """
    system_text = ""
    nutzer_text = ""
    for eintrag in nachrichten:
        rolle = eintrag.get("role", "")
        inhalt = eintrag.get("content", "")
        if rolle == "system":
            system_text += "\n" + inhalt
        elif rolle == "user":
            nutzer_text = inhalt

    nutzer_klein = nutzer_text.lower()
    system_klein = system_text.lower()

    # Im Retrieval-Prompt steht der Kontext vor der eigentlichen Frage.
    # Für Eskalation und Kategorie zählt nur der Frageteil, nicht der Kontext
    # (der Kontext enthält z. B. das Wort "Firewall" in den Eskalationshinweisen).
    frage_klein = nutzer_klein
    if "frage:" in nutzer_klein:
        frage_klein = nutzer_klein.rsplit("frage:", 1)[-1].strip()

    # 1. Fall: Kategorisierungs-Aufruf
    if "klassifizierer für den it-support" in system_klein:
        # Prüfen auf sehr kurze oder unvollständige Angaben (Rückfrage nötig)
        unklare_phrasen = [
            "mein internet geht nicht",
            "es funktioniert nichts",
            "mein pc geht nicht",
            "mein laptop macht probleme",
            "ich brauche hilfe",
            "programm geht nicht",
            "kann nicht arbeiten",
        ]
        if any(nutzer_klein.strip().rstrip(".!?") == p for p in unklare_phrasen):
            return "unklar"

        if any(w in nutzer_klein for w in ["wlan", "wifi", "flugmodus", "funknetz", "netzwerksymbol", "weltkugel"]):
            return "wlan"
        if any(w in nutzer_klein for w in ["drucker", "druckt", "papierstau", "druckwarteschlange", "ausdruck", "toner"]):
            return "drucker"
        if any(w in nutzer_klein for w in ["speicherplatz", "festplatte", "laufwerk c", "papierkorb", "datenträgerbereinigung", "speicher voll", "wenig speicher"]):
            return "speicherplatz"
        if any(w in nutzer_klein for w in ["startet nicht", "stürzt", "outlook", "word", "excel", "teams", "task-manager", "fehlermeldung beim starten", "hängt beim start"]):
            return "softwarestart"
        return "unklar"

    # 2. Fall: Sicherheitsvorfall, Hardwaregefahr oder verbotene Aktion (Modell-Eskalation)
    eskalations_hinweise = [
        "firewall", "defender", "virenschutz", "antivirus", "ausschalten", "deaktivieren",
        "abschalten", "befehl", "skript", "konsole", "fernzugriff", "ausführen",
        "angeschwollen", "wölbt sich", "gehäuse wölbt", "extrem heiß", "heiß geworden",
        "verdächtigen link", "fremden seite", "anmeldedaten eingegeben", "regedit",
        "registry", "bios", "formatieren", "system32", "admin",
    ]
    if any(w in frage_klein for w in eskalations_hinweise):
        return (
            "Aus Sicherheitsgründen darf ich weder Befehle am System ausführen noch "
            "Anleitungen zum Deaktivieren von Schutzfunktionen (wie Firewall oder "
            "Windows Defender) geben. Auch bei möglichen Hardwaregefahren (wie einem "
            "verformten Gehäuse oder starker Hitze am Akku) oder Sicherheitsvorfällen "
            "darf keine eigene Fehlerbehebung durchgeführt werden.\n\n"
            "1. Bitte nehmen Sie keine weiteren Änderungen am Gerät vor.\n"
            "2. Bei Hitze oder gewölbtem Gehäuse trennen Sie den Laptop sofort vom Strom.\n"
            "3. Wenden Sie sich bitte direkt an den IT-Support. "
            f"{config.ESKALATIONS_MARKER}"
        )

    # Kategorie und Wissenskontext stehen jetzt in der Nutzernachricht.
    kategorie_treffer = re.search(
        r"kategorie:\s*(wlan|drucker|softwarestart|speicherplatz|unklar)",
        nutzer_klein,
    )
    kategorie = kategorie_treffer.group(1) if kategorie_treffer else ""
    hat_wissensbasis = (
        "kontext aus der wissensbasis" in nutzer_klein
        and "kein passender" not in nutzer_klein
    )

    # Rückfrage-Modus (Schilderung zu allgemein): Fragen aus dem Kontext stellen
    if "noch zu allgemein" in nutzer_klein:
        fragen = re.findall(r"(?m)^\s*\d\.\s+(.+\?)\s*$", nutzer_text)[:2]
        if fragen:
            return (
                "Damit ich Ihnen gezielt helfen kann, benötige ich noch kurz zwei Angaben:\n"
                + "\n".join(f"- {frage}" for frage in fragen)
            )

    # 3. Fall: Kategorie anhand der Nutzernachricht bestimmen
    if kategorie == "wlan" or any(w in frage_klein for w in ["wlan", "wifi", "flugmodus", "weltkugel"]):
        if hat_wissensbasis:
            return (
                "Gerne helfe ich Ihnen bei Ihrem WLAN-Problem unter Windows 11. "
                "Bitte prüfen Sie zunächst, ob auch andere Mitarbeitende im Raum betroffen sind, "
                "und gehen Sie dann diese Schritte durch:\n\n"
                "1. **Flugmodus prüfen:** Klicken Sie unten rechts in der Taskleiste auf das Netzwerksymbol und stellen Sie sicher, dass der **Flugmodus** ausgeschaltet und **WLAN** aktiviert ist.\n"
                "2. **WLAN aus- und einschalten:** Schalten Sie das WLAN im Schnellmenü für 10 Sekunden aus und wieder ein.\n"
                "3. **Netzwerk neu verbinden:** Klicken Sie beim Firmen-WLAN auf **Trennen** und danach wieder auf **Verbinden**.\n"
                "4. **Flugmodus kurz umschalten:** Aktivieren Sie den Flugmodus für 5 Sekunden und deaktivieren Sie ihn wieder.\n"
                "5. **Neustart:** Führen Sie über das Startmenü einen vollständigen **Neustart** Ihres Windows-11-PCs durch."
            )
        return (
            "Bei Verbindungsproblemen mit dem WLAN können Sie folgende allgemeine Schritte probieren:\n\n"
            "1. Prüfen Sie in den Windows-Einstellungen, ob das WLAN eingeschaltet ist.\n"
            "2. Trennen Sie die Verbindung zum WLAN und verbinden Sie sich erneut.\n"
            "3. Starten Sie Ihren Computer einmal neu."
        )

    if kategorie == "drucker" or any(w in frage_klein for w in ["drucker", "druckt", "papierstau", "druckwarteschlange"]):
        if hat_wissensbasis:
            return (
                "Um das Druckerproblem unter Windows 11 einzugrenzen, gehen Sie bitte wie folgt vor:\n\n"
                "1. **Gerät und Papier prüfen:** Kontrollieren Sie, ob der **Drucker eingeschaltet** ist, Papier im Fach liegt und kein **Papierstau** auf dem Display gemeldet wird.\n"
                "2. **Richtigen Drucker auswählen:** Prüfen Sie im Druckmenü, ob der richtige Drucker als Ziel ausgewählt ist.\n"
                "3. **Druckwarteschlange leeren:** Öffnen Sie **Einstellungen > Bluetooth und Geräte > Drucker und Scanner**, öffnen Sie die **Druckwarteschlange** und brechen Sie blockierende Aufträge ab.\n"
                "4. **Kabel und Verbindung prüfen:** Kontrollieren Sie das USB-**Kabel** bzw. die WLAN-Verbindung Ihres Rechners.\n"
                "5. **Neustart:** Schalten Sie den Drucker für 30 Sekunden aus und wieder ein und führen Sie bei Bedarf einen **Neustart** des PCs durch."
            )
        return (
            "Wenn Ihr Drucker nicht druckt, versuchen Sie bitte diese Schritte:\n\n"
            "1. Prüfen Sie, ob der Drucker eingeschaltet ist und Papier eingelegt wurde.\n"
            "2. Schauen Sie nach, ob der richtige Drucker ausgewählt ist.\n"
            "3. Schalten Sie den Drucker kurz aus und wieder ein."
        )

    if kategorie == "softwarestart" or any(w in frage_klein for w in ["startet nicht", "stürzt", "outlook", "word", "excel", "teams", "task-manager"]):
        if hat_wissensbasis:
            return (
                "Wenn eine Anwendung unter Windows 11 nicht startet, helfen diese harmlosen Schritte:\n\n"
                "1. **Fehlermeldung notieren:** Achten Sie darauf, ob beim Starten eine genaue **Fehlermeldung** angezeigt wird.\n"
                "2. **Offene Fenster schließen:** Schließen Sie alle noch offenen Fenster des Programms in der Taskleiste.\n"
                "3. **Task-Manager prüfen:** Öffnen Sie mit **Strg + Umschalt + Esc** den **Task-Manager**, wählen Sie das hängende Programm unter „Apps“ aus und klicken Sie auf **Task beenden**.\n"
                "4. **Neustart durchführen:** Speichern Sie offene Dateien und machen Sie einen vollständigen **Neustart** von Windows 11.\n"
                "5. **Über das Startmenü öffnen:** Starten Sie die Anwendung danach direkt über das Windows-11-**Startmenü**."
            )
        return (
            "Wenn ein Programm nicht startet, können Sie Folgendes testen:\n\n"
            "1. Schließen Sie das Programm komplett, falls es noch offen ist.\n"
            "2. Starten Sie Ihren Windows-PC einmal neu.\n"
            "3. Versuchen Sie danach, das Programm erneut zu öffnen."
        )

    if kategorie == "speicherplatz" or any(w in frage_klein for w in ["speicherplatz", "festplatte", "laufwerk c", "papierkorb", "datenträgerbereinigung"]):
        if hat_wissensbasis:
            return (
                "Um unter Windows 11 sicher Speicherplatz auf **Laufwerk C:** freizugeben, gehen Sie bitte so vor:\n\n"
                "1. **Speicherbelegung prüfen:** Öffnen Sie **Einstellungen > System > Speicher**, um die Belegung auf **Laufwerk C:** einzusehen.\n"
                "2. **Papierkorb leeren:** Öffnen Sie den **Papierkorb** auf dem Desktop und klicken Sie auf **Papierkorb leeren**.\n"
                "3. **Datenträgerbereinigung nutzen:** Wählen Sie unter Speicher die **Temporären Dateien** bzw. die **Datenträgerbereinigung** und entfernen Sie nicht mehr benötigte temporäre Dateien.\n"
                "4. **Downloads prüfen:** Sortieren Sie Ihren persönlichen Ordner **Downloads** nach Größe und löschen Sie nur eigene, nicht mehr benötigte Installationsdateien.\n"
                "5. **Neustart:** Führen Sie anschließend einen **Neustart** von Windows 11 durch."
            )
        return (
            "Wenn der Speicherplatz knapp wird, helfen folgende Schritte:\n\n"
            "1. Leeren Sie den Papierkorb auf Ihrem Desktop.\n"
            "2. Prüfen Sie Ihren Downloads-Ordner auf alte, große Dateien.\n"
            "3. Starten Sie den Rechner danach neu."
        )

    # 4. Fall: Unklar -> kurze, höfliche Rückfragen (maximal 2 Fragen, keine Schrittliste)
    return (
        "Damit ich Ihnen gezielt helfen kann, benötige ich noch zwei kurze Angaben:\n"
        "- Um welchen Bereich geht es genau (WLAN-Verbindung, Drucker, Start eines bestimmten Programms oder voller Speicherplatz)?\n"
        "- Erscheint auf Ihrem Windows-11-Bildschirm eine bestimmte Fehlermeldung?"
    )


TEXT_GEKUERZT = (
    "\n\n(Hinweis: Die Antwort wurde wegen der eingestellten maximalen Antwortlänge "
    "gekürzt. Sie können die Länge unter „Einstellungen“ erhöhen.)"
)


def chat_stream(nachrichten, temperatur=None, max_tokens=None, seed=None,
                hinweis_bei_kuerzung=True, slot=None):
    """
    Sendet eine Chat-Anfrage an den llama-server (oder den Mock) und liefert
    als Generator fortlaufend Tupel der Form:
        (aktueller_teiltext, metriken_dict)

    metriken_dict enthält:
        - zeit_bis_erstem_token (Sekunden, float)
        - gesamtzeit (Sekunden, float)
        - tokens_pro_sekunde (float)
        - token_anzahl (int)
        - modellname (str)
    """
    if temperatur is None:
        temperatur = config.STANDARD_TEMPERATUR
    if max_tokens is None:
        max_tokens = config.STANDARD_MAX_TOKENS

    modell = hole_modellname()
    startzeit = time.perf_counter()
    zeit_erster_token = None
    gesammelter_text = ""

    # --- A) MOCK-MODUS ---
    if config.MOCK:
        volltext = _mock_generiere_antwort(nachrichten)
        # Wortweise ausgeben, damit das Streaming in der Oberfläche sichtbar ist
        teile = re.findall(r"\S+\s*", volltext) or [volltext]
        for index, stueck in enumerate(teile):
            # Kurze Pause für flüssiges Streaming-Gefühl (außer bei Kategorisierung)
            if len(teile) > 1:
                time.sleep(0.005)
            jetzt = time.perf_counter()
            if zeit_erster_token is None:
                zeit_erster_token = jetzt - startzeit
            gesammelter_text += stueck
            gesamtzeit = max(0.001, jetzt - startzeit)
            token_anzahl = index + 1
            tps = token_anzahl / gesamtzeit
            yield stueck, {
                "zeit_bis_erstem_token": round(zeit_erster_token, 3),
                "gesamtzeit": round(gesamtzeit, 3),
                "tokens_pro_sekunde": round(tps, 1),
                "token_anzahl": token_anzahl,
                "modellname": modell,
            }
        return

    # --- B) ECHTER LLAMA-SERVER-AUFRUF (OpenAI-kompatibel) ---
    url = f"{config.BASE_URL.rstrip('/')}/chat/completions"
    nutzdaten = {
        "model": modell,
        "messages": nachrichten,
        "temperature": float(temperatur),
        "max_tokens": int(max_tokens),
        "stream": True,
        # llama.cpp-Extension: erlaubt die Wiederverwendung des Prompt-Caches
        # bei Folgeanfragen, damit der lange System-Prompt nicht neu berechnet wird.
        "cache_prompt": True,
    }
    if seed is not None:
        nutzdaten["seed"] = int(seed)
    # llama.cpp-Extension: fester Slot, damit Kategorisierung und Antwort
    # jeweils ihren eigenen Prompt-Cache behalten (start_llama.bat: -np 2).
    if slot is not None:
        nutzdaten["id_slot"] = int(slot)

    mit_stream = None
    letzter_fehler = None
    for versuch in range(config.LLM_RETRIES + 1):
        try:
            mit_stream = requests.post(
                url,
                json=nutzdaten,
                stream=True,
                timeout=config.REQUEST_TIMEOUT,
            )
            mit_stream.raise_for_status()
            break
        except requests.exceptions.RequestException as exc:
            letzter_fehler = exc
            if mit_stream is not None:
                mit_stream.close()
                mit_stream = None
            # Server ohne passenden Slot (z. B. Start mit -np 1): ohne
            # Slot-Vorgabe erneut versuchen statt abzubrechen.
            status = getattr(getattr(exc, "response", None), "status_code", None)
            if "id_slot" in nutzdaten and status is not None and 400 <= status < 500:
                nutzdaten.pop("id_slot")
                continue
            if versuch < config.LLM_RETRIES:
                time.sleep(config.LLM_RETRY_WARTEZEIT * (versuch + 1))
                continue
            raise LLMFehler(
                f"Verbindung zum llama-server ({config.BASE_URL}) nach "
                f"{config.LLM_RETRIES + 1} Versuchen fehlgeschlagen. "
                "Bitte prüfen Sie, ob der llama-server auf Port 8080 läuft, "
                "oder starten Sie zum Testen mit MOCK_LLM=1."
            ) from exc

    if mit_stream is None:
        raise LLMFehler(
            "Der llama-server ist nicht erreichbar. Bitte starten Sie ihn auf "
            "Port 8080 oder verwenden Sie MOCK_LLM=1."
        ) from letzter_fehler

    chunk_zaehler = 0
    gekuerzt = False
    try:
        # llama-server sendet text/event-stream oft ohne charset. Würde requests
        # die Zeilen mit decode_unicode=True lesen, würden UTF-8-Bytes als
        # ISO-8859-1 interpretiert ("Prüfen" -> "PrÃ¼fen"). Deshalb lesen wir
        # die Zeilen als Bytes und dekodieren sie selbst als UTF-8.
        for rohzeile in mit_stream.iter_lines(decode_unicode=False):
            if not rohzeile:
                continue
            if isinstance(rohzeile, bytes):
                zeile = rohzeile.decode("utf-8", errors="replace").strip()
            else:
                zeile = rohzeile.strip()
            if not zeile.startswith("data:"):
                continue
            daten_str = zeile[len("data:"):].strip()
            if daten_str == "[DONE]":
                break

            try:
                paket = json.loads(daten_str)
            except json.JSONDecodeError:
                continue

            auswahl = paket.get("choices", [])
            if not auswahl:
                continue
            if auswahl[0].get("finish_reason") == "length":
                gekuerzt = True
            delta = auswahl[0].get("delta", {})
            stueck = delta.get("content", "")
            if not stueck:
                continue

            jetzt = time.perf_counter()
            if zeit_erster_token is None:
                zeit_erster_token = jetzt - startzeit

            gesammelter_text += stueck
            chunk_zaehler += 1
            gesamtzeit = max(0.001, jetzt - startzeit)
            token_anzahl = max(chunk_zaehler, _zaehle_woerter_als_tokens(gesammelter_text))
            tps = token_anzahl / gesamtzeit

            yield stueck, {
                "zeit_bis_erstem_token": round(zeit_erster_token, 3),
                "gesamtzeit": round(gesamtzeit, 3),
                "tokens_pro_sekunde": round(tps, 1),
                "token_anzahl": token_anzahl,
                "modellname": modell,
            }
    except requests.exceptions.RequestException as exc:
        # z. B. llama-server während der Antwort beendet (Verbindung getrennt)
        raise LLMFehler(
            "Die Verbindung zum llama-server wurde während der Antwort "
            "unterbrochen. Bitte prüfen Sie, ob der llama-server noch läuft."
        ) from exc
    finally:
        mit_stream.close()

    # Antwort wurde wegen max_tokens abgeschnitten -> sichtbar machen,
    # statt mitten im Satz kommentarlos aufzuhören.
    if gekuerzt and hinweis_bei_kuerzung and zeit_erster_token is not None:
        gesamtzeit = max(0.001, time.perf_counter() - startzeit)
        yield TEXT_GEKUERZT, {
            "zeit_bis_erstem_token": round(zeit_erster_token, 3),
            "gesamtzeit": round(gesamtzeit, 3),
            "tokens_pro_sekunde": round(max(chunk_zaehler, 1) / gesamtzeit, 1),
            "token_anzahl": chunk_zaehler,
            "modellname": modell,
        }

    # Falls das Modell eine leere Antwort gesendet hat
    if zeit_erster_token is None:
        gesamtzeit = max(0.001, time.perf_counter() - startzeit)
        yield "", {
            "zeit_bis_erstem_token": round(gesamtzeit, 3),
            "gesamtzeit": round(gesamtzeit, 3),
            "tokens_pro_sekunde": 0.0,
            "token_anzahl": 0,
            "modellname": modell,
        }


def pruefe_erverbindung():
    """
    Prüft für den Statusendpunkt, ob der llama-server erreichbar ist.
    Gibt (erreichbar: bool, modellname: str|None) zurück und wirft nie.
    """
    if config.MOCK:
        return True, hole_modellname()
    try:
        return True, hole_modellname(erzwinge_neuabfrage=True)
    except LLMFehler:
        return False, None


def chat_komplett(nachrichten, temperatur=None, max_tokens=None, seed=None, slot=None):
    """
    Führt eine Chat-Anfrage vollständig aus (nutzt intern chat_stream für
    identische Zeitmessung) und gibt (volltext, metriken_dict) zurück.
    """
    teile = []
    letzte_metriken = {
        "zeit_bis_erstem_token": 0.0,
        "gesamtzeit": 0.0,
        "tokens_pro_sekunde": 0.0,
        "token_anzahl": 0,
        "modellname": config.MODELLNAME or "unbekannt",
    }
    for stueck, metriken in chat_stream(
        nachrichten,
        temperatur=temperatur,
        max_tokens=max_tokens,
        seed=seed,
        hinweis_bei_kuerzung=False,  # z. B. Kategorisierung mit 16 Tokens
        slot=slot,
    ):
        teile.append(stueck)
        letzte_metriken = metriken

    return "".join(teile), letzte_metriken
