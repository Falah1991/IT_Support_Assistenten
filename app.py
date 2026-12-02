"""
app.py - Gradio-Benutzeroberfläche für den lokalen IT-Support-Assistenten.

Wichtige Eigenschaften für Dokumentation und Präsentation:
- Gradio-Analytics werden sowohl per Umgebungsvariable als auch im Code deaktiviert.
- Der Server bindet ausschließlich lokal an 127.0.0.1 (niemals share=True).
- Es werden keine Chatverläufe auf der Festplatte gespeichert (run_history=False).
- Die Oberfläche enthält keinerlei Code zum Ausführen von Systembefehlen (Regel 2).
"""

import os

# Datenschutz: Gradio-Telemetrie/Analytics VOR dem Import per Umgebungsvariable abschalten
os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"

import gradio as gr
import config
import llm
import logik


def baue_eskalations_banner_html(grund_hinweis=""):
    """
    Erzeugt ein gut sichtbares HTML-Banner mit dem Support-Kontakt aus config.py.
    """
    zusatz = f"<div style='margin-top:4px;font-size:0.95em;'>Auslöser: {grund_hinweis}</div>" if grund_hinweis else ""
    return (
        "<div style='"
        "background-color:#fff1f0;"
        "border:2px solid #cf1322;"
        "border-left:8px solid #cf1322;"
        "border-radius:8px;"
        "padding:14px 18px;"
        "margin:8px 0;"
        "color:#5c0011;"
        "font-family:sans-serif;'>"
        "<div style='font-size:1.1em;font-weight:bold;margin-bottom:6px;'>"
        "🚨 Eskalation an den menschlichen IT-Support erforderlich"
        "</div>"
        "<div>Dieses Anliegen darf nicht automatisiert gelöst werden. "
        "Bitte wenden Sie sich direkt an:</div>"
        f"<div style='font-size:1.05em;font-weight:bold;margin-top:6px;'>"
        f"📞 Kontakt: {config.KONTAKT_SUPPORT}"
        f"</div>"
        f"{zusatz}"
        "</div>"
    )


def formatiere_kategorie_anzeige(kategorie, auswahl_modus="Automatisch"):
    """Formatiert die Anzeige der aktuell erkannten oder gesetzten Kategorie."""
    if not kategorie:
        return "**Erkannte Kategorie:** `- (wird bei der ersten Nachricht erkannt)`"
    lesbarer_name = config.KATEGORIE_NAMEN.get(kategorie, kategorie)
    zusatz = "manuell gewählt" if auswahl_modus != "Automatisch" else "automatisch erkannt"
    return f"**Erkannte Kategorie:** `{kategorie}` ({lesbarer_name} – *{zusatz}*)"


def formatiere_statuszeile(kategorie, ttft, tps, modellname):
    """
    Erzeugt die geforderte Statuszeile unter jeder Antwort:
    Kategorie, Zeit bis zum ersten Token, Tokens pro Sekunde, Modellname.
    """
    kat_text = kategorie if kategorie else "-"
    return (
        f"**Status:** Kategorie: `{kat_text}` | "
        f"Zeit bis 1. Token: `{ttft:.3f} s` | "
        f"Geschwindigkeit: `{tps:.1f} Tokens/s` | "
        f"Modell: `{modellname}`"
    )


def sende_nachricht(
    nutzereingabe,
    chat_anzeige,
    interner_verlauf,
    kategorie_dropdown,
    festgelegte_kategorie,
    mit_wissensbasis,
    temperatur,
    max_tokens,
):
    """
    Generator-Funktion für Gradio: verarbeitet die Nutzernachricht mit Wort-für-Wort-
    Streaming, aktualisiert Kategorie, Statuszeile und Eskalationsbanner und fängt
    Verbindungsfehler zum llama-server verständlich ab.
    """
    chat_anzeige = list(chat_anzeige or [])
    interner_verlauf = list(interner_verlauf or [])
    text = (nutzereingabe or "").strip()

    # Leere Eingabe ignorieren
    if not text:
        yield (
            "",
            chat_anzeige,
            interner_verlauf,
            festgelegte_kategorie,
            formatiere_kategorie_anzeige(festgelegte_kategorie, kategorie_dropdown),
            "**Status:** Bitte geben Sie eine Frage oder Problembeschreibung ein.",
            gr.update(),
        )
        return

    try:
        for zustand in logik.verarbeite_nachricht_stream(
            nutzereingabe=text,
            verlauf=interner_verlauf,
            kategorie_auswahl=kategorie_dropdown,
            aktuelle_kategorie=festgelegte_kategorie,
            mit_wissensbasis=mit_wissensbasis,
            temperatur=temperatur,
            max_tokens=max_tokens,
        ):
            # Fall 1: Eingabewarnung (Passwort oder E-Mail erkannt -> NICHT speichern!)
            if zustand["eingabewarnung"]:
                warn_anzeige = chat_anzeige + [
                    {
                        "role": "user",
                        "content": "🔒 *[Nachricht enthielt vertrauliche Daten und wurde nicht gespeichert]*",
                    },
                    {
                        "role": "assistant",
                        "content": zustand["antwort_final"],
                    },
                ]
                status = (
                    "**Status:** ⚠️ Eingabewarnung ausgelöst – "
                    "Nachricht wurde aus Datenschutzgründen nicht gespeichert."
                )
                yield (
                    "",
                    warn_anzeige,
                    interner_verlauf,  # unverändert, nicht gespeichert!
                    festgelegte_kategorie,
                    formatiere_kategorie_anzeige(festgelegte_kategorie, kategorie_dropdown),
                    status,
                    gr.update(),
                )
                return

            # Normale Verarbeitung / Streaming
            neue_kategorie = zustand["kategorie_erkannt"]
            aktueller_chat = chat_anzeige + [
                {"role": "user", "content": text},
                {"role": "assistant", "content": zustand["antwort_final"]},
            ]
            status = formatiere_statuszeile(
                kategorie=neue_kategorie,
                ttft=zustand["zeit_bis_erstem_token"],
                tps=zustand["tokens_pro_sekunde"],
                modellname=zustand["modellname"],
            )

            if zustand["eskalation"]:
                banner_update = gr.update(
                    value=baue_eskalations_banner_html(zustand["eskalation_ausgeloest"]),
                    visible=True,
                )
            else:
                banner_update = gr.update(value="", visible=False)

            # Erst wenn die Antwort fertig ist, wird sie in den Gesprächsverlauf übernommen
            if zustand["fertig"]:
                neuer_verlauf = interner_verlauf + [
                    {"role": "user", "content": text},
                    {"role": "assistant", "content": zustand["antwort_final"]},
                ]
            else:
                neuer_verlauf = interner_verlauf

            yield (
                "",
                aktueller_chat,
                neuer_verlauf,
                neue_kategorie,
                formatiere_kategorie_anzeige(neue_kategorie, kategorie_dropdown),
                status,
                banner_update,
            )

    except llm.LLMFehler as fehler:
        # Verständliche Fehlermeldung in der Oberfläche statt Programmabbruch
        fehler_text = (
            "⚠️ **Verbindungsfehler zum lokalen Sprachmodell (llama-server):**\n\n"
            f"{fehler}\n\n"
            "*Tipp für die Vorführung:* Starten Sie `llama-server` auf Port 8080 "
            "oder setzen Sie `MOCK = True` in `config.py`."
        )
        fehler_chat = chat_anzeige + [
            {"role": "user", "content": text},
            {"role": "assistant", "content": fehler_text},
        ]
        yield (
            "",
            fehler_chat,
            interner_verlauf,
            festgelegte_kategorie,
            formatiere_kategorie_anzeige(festgelegte_kategorie, kategorie_dropdown),
            "**Status:** ❌ llama-server nicht erreichbar",
            gr.update(),
        )


def neues_problem_starten():
    """Setzt den Chatverlauf, die festgelegte Kategorie und das Eskalationsbanner zurück."""
    return (
        "",
        [],
        [],
        "Automatisch",
        None,
        formatiere_kategorie_anzeige(None, "Automatisch"),
        "**Status:** Bereit für ein neues Problem.",
        gr.update(value="", visible=False),
    )


def kategorie_manuell_geaendert(auswahl, aktuelle_kategorie):
    """Aktualisiert die Kategorie-Anzeige, wenn das Dropdown von Hand geändert wird."""
    if auswahl != "Automatisch":
        neue_kat = auswahl
    else:
        neue_kat = aktuelle_kategorie
    return neue_kat, formatiere_kategorie_anzeige(neue_kat, auswahl)


def erstelle_oberflaeche():
    """Baut die komplette Gradio-Oberfläche (gr.Blocks) auf."""
    with gr.Blocks(
        analytics_enabled=False,
        title="Lokaler KI-Assistent für den IT-Support",
    ) as oberflaeche:
        # Sitzungs-Zustände (nur im Arbeitsspeicher der aktuellen Browser-Sitzung)
        interner_verlauf_state = gr.State([])
        festgelegte_kategorie_state = gr.State(None)

        gr.Markdown(
            f"# 🛠️ Lokaler KI-Assistent für den IT-Support ({config.ZIELSYSTEM})\n"
            "Erste Hilfe bei **WLAN**, **Drucker**, **Softwarestart** und **Speicherplatz** "
            "(100 % lokal über `llama.cpp`)."
        )

        # Dauerhaft sichtbarer Datenschutz- und Rollenhinweis (Pflichtanforderung)
        gr.Markdown(
            f"<div style='background-color:#fffbe6;border:1px solid #ffe58f;"
            f"border-left:6px solid #faad14;padding:10px 14px;border-radius:6px;"
            f"font-weight:bold;color:#614700;'>"
            f"🔒 {config.HINWEIS_DATENSCHUTZ}"
            f"</div>"
        )

        # Obere Steuerleiste: Kategorie-Dropdown links, erkannte Kategorie + Buttons rechts
        with gr.Row():
            with gr.Column(scale=2):
                kategorie_dropdown = gr.Dropdown(
                    choices=config.KATEGORIE_AUSWAHL,
                    value="Automatisch",
                    label="Problemkategorie (Standard: Automatisch)",
                )
            with gr.Column(scale=3):
                kategorie_anzeige = gr.Markdown(
                    formatiere_kategorie_anzeige(None, "Automatisch")
                )
                with gr.Row():
                    wissensbasis_schalter = gr.Checkbox(
                        value=True,
                        label="Wissensbasis verwenden (wissen/*.md)",
                    )
                    neues_problem_btn = gr.Button("🔄 Neues Problem", variant="secondary")

        # Eskalationsbanner (erscheint gut sichtbar bei Sicherheits-/Eskalationsfällen)
        eskalations_banner = gr.HTML(value="", visible=False)

        # Chatfenster mit Streaming
        chatbot = gr.Chatbot(
            label="IT-Support-Chat",
            height=420,
            placeholder=(
                "Beschreiben Sie hier Ihr IT-Problem (z. B. 'Mein WLAN verbindet sich nicht' "
                "oder 'Der Drucker im Büro druckt nicht')."
            ),
        )

        # Eingabezeile
        with gr.Row():
            eingabe_box = gr.Textbox(
                label="Ihre Nachricht",
                placeholder="Problem hier eingeben und mit Enter oder 'Senden' abschicken ...",
                scale=5,
                lines=2,
            )
            senden_btn = gr.Button("📨 Senden", variant="primary", scale=1)

        # Statuszeile unter jeder Antwort
        status_zeile = gr.Markdown(
            "**Status:** Bereit | Kategorie: `-` | Zeit bis 1. Token: `-` | "
            "Geschwindigkeit: `-` | Modell: `wird beim ersten Aufruf abgefragt`"
        )

        # Kleine Einstellungen für Temperatur und maximale Antwortlänge
        with gr.Accordion("⚙️ Einstellungen (Temperatur & maximale Antwortlänge)", open=False):
            with gr.Row():
                temperatur_slider = gr.Slider(
                    minimum=0.0,
                    maximum=1.0,
                    value=config.STANDARD_TEMPERATUR,
                    step=0.05,
                    label="Temperatur (Standard: 0.3)",
                )
                max_tokens_slider = gr.Slider(
                    minimum=64,
                    maximum=1024,
                    value=config.STANDARD_MAX_TOKENS,
                    step=32,
                    label="Maximale Antwortlänge (Tokens)",
                )

        # Event-Handler verknüpfen
        eingabe_komponenten = [
            eingabe_box,
            chatbot,
            interner_verlauf_state,
            kategorie_dropdown,
            festgelegte_kategorie_state,
            wissensbasis_schalter,
            temperatur_slider,
            max_tokens_slider,
        ]
        ausgabe_komponenten = [
            eingabe_box,
            chatbot,
            interner_verlauf_state,
            festgelegte_kategorie_state,
            kategorie_anzeige,
            status_zeile,
            eskalations_banner,
        ]

        senden_btn.click(
            fn=sende_nachricht,
            inputs=eingabe_komponenten,
            outputs=ausgabe_komponenten,
        )
        eingabe_box.submit(
            fn=sende_nachricht,
            inputs=eingabe_komponenten,
            outputs=ausgabe_komponenten,
        )

        neues_problem_btn.click(
            fn=neues_problem_starten,
            inputs=[],
            outputs=[
                eingabe_box,
                chatbot,
                interner_verlauf_state,
                kategorie_dropdown,
                festgelegte_kategorie_state,
                kategorie_anzeige,
                status_zeile,
                eskalations_banner,
            ],
        )

        kategorie_dropdown.change(
            fn=kategorie_manuell_geaendert,
            inputs=[kategorie_dropdown, festgelegte_kategorie_state],
            outputs=[festgelegte_kategorie_state, kategorie_anzeige],
        )

    return oberflaeche


if __name__ == "__main__":
    app = erstelle_oberflaeche()
    app.launch(
        server_name=config.GRADIO_HOST,
        server_port=config.GRADIO_PORT,
        share=False,
        run_history=False,
    )
