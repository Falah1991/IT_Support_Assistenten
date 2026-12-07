/* app.js – Oberfläche für den lokalen IT-Support-Assistenten.
   Keine Fach- oder Sicherheitsregeln. Der Verlauf lebt nur im Arbeitsspeicher
   dieser Seite (kein localStorage, keine Cookies) und wird bei jeder Anfrage
   mitgeschickt. Alle Inhalte werden per textContent eingefügt (XSS-Schutz). */

"use strict";

const $ = (id) => document.getElementById(id);
const chat = $("chat"), emptyState = $("emptyState"), chatForm = $("chatForm");
const messageInput = $("messageInput"), sendBtn = $("sendBtn"), newProblemBtn = $("newProblemBtn");
const charCount = $("charCount"), inputWarning = $("inputWarning"), inputWarningText = $("inputWarningText");
const escalationBanner = $("escalationBanner"), escalationText = $("escalationText"), escalationContact = $("escalationContact");
const connectionNotice = $("connectionNotice"), connectionNoticeTitle = $("connectionNoticeTitle");
const connectionNoticeText = $("connectionNoticeText"), retryStatusBtn = $("retryStatusBtn");
const serverStatus = $("serverStatus"), statusDot = $("statusDot"), statusText = $("statusText");
const recognizedCategory = $("recognizedCategory"), warmupStatus = $("warmupStatus"), chips = Array.from(document.querySelectorAll(".chip"));
const settingsToggle = $("settingsToggle"), settingsPanel = $("settingsPanel");
const knowledgeToggle = $("knowledgeToggle"), temperature = $("temperature"), temperatureValue = $("temperatureValue");
const maxTokens = $("maxTokens"), maxTokensValue = $("maxTokensValue"), privacyText = $("privacyText");
const assistantTemplate = $("tpl-assistant-avatar");

const LABEL = { wlan: "WLAN", drucker: "Drucker", softwarestart: "Softwarestart", speicherplatz: "Speicherplatz", unklar: "Unklar" };
const HINWEIS = {
  backend: ["Backend nicht erreichbar.", "Bitte starten Sie das Backend mit „python server.py“ und prüfen Sie http://127.0.0.1:8000."],
  modell: ["Sprachmodell nicht erreichbar.", "Bitte starten Sie den llama-server auf Port 8080 oder starten Sie das Backend mit MOCK_LLM=1."],
};
const z = { verlauf: [], kategorie: "Automatisch", manuell: false, anzeigeKategorie: null, warnung: false, laeuft: false, kontakt: "", naheUnten: true, initialisiert: false, warmupTimer: null };

/* ---------------------------------------------------------------- Helfer */

function mk(tag, klasse, text) {
  const el = document.createElement(tag);
  if (klasse) el.className = klasse;
  if (text !== undefined) el.textContent = text;
  return el;
}
function scrollZu(erzwingen = false) { if (erzwingen || z.naheUnten) chat.scrollTop = chat.scrollHeight; }
function setzeStatus(erreichbar, text, titel = text) {
  statusDot.classList.remove("is-online", "is-offline", "is-checking");
  statusDot.classList.add(erreichbar ? "is-online" : "is-offline");
  statusText.textContent = text;
  serverStatus.title = titel;
}
/* Kurzer Modellname für die Anzeige: ohne Ordner, .gguf und Split-Endung */
function kurzerModellname(name) {
  return String(name || "Modell").split(/[\\/]/).pop()
    .replace(/\.gguf$/i, "").replace(/-\d{5}-of-\d{5}$/i, "") || "Modell";
}
function zeigeVerbindung(art) {
  const [titel, text] = HINWEIS[art] || HINWEIS.backend;
  connectionNoticeTitle.textContent = titel;
  connectionNoticeText.textContent = text;
  connectionNotice.hidden = false;
}
function klartext(text) { return String(text || "").replace(/\*\*/g, "").replace(/^[^\p{L}\p{N}]+/u, "").trim(); }
function zeigeEingabewarnung(text) { inputWarningText.textContent = klartext(text); inputWarning.hidden = false; }
function versteckeEingabewarnung() { inputWarning.hidden = true; inputWarningText.textContent = ""; }
function setzeAktivenChip(kategorie) {
  chips.forEach((chip) => {
    const aktiv = chip.dataset.kategorie === kategorie;
    chip.classList.toggle("is-active", aktiv);
    chip.setAttribute("aria-pressed", String(aktiv));
  });
}
function setzeKategorie(kategorie, manuell) {
  if (kategorie === "Automatisch") {
    z.kategorie = "Automatisch"; z.manuell = false;
    recognizedCategory.hidden = true; setzeAktivenChip("Automatisch"); return;
  }
  z.kategorie = kategorie; z.manuell = Boolean(manuell);
  recognizedCategory.hidden = false;
  recognizedCategory.textContent = `${z.manuell ? "Ausgewählt" : "Erkannt"}: ${LABEL[kategorie] || kategorie}`;
  setzeAktivenChip(kategorie);
}
function setzeBeschaeftigt(beschaeftigt) {
  z.laeuft = beschaeftigt;
  sendBtn.disabled = beschaeftigt; newProblemBtn.disabled = beschaeftigt;
  chips.forEach((chip) => { chip.disabled = beschaeftigt; });
  knowledgeToggle.disabled = beschaeftigt; temperature.disabled = beschaeftigt; maxTokens.disabled = beschaeftigt;
  chat.setAttribute("aria-busy", String(beschaeftigt));
}

/* ------------------------------------------------------- Nachrichten */

function leereChat() { chat.querySelectorAll(".msg").forEach((el) => el.remove()); }

function haengeNutzerNachricht(text) {
  emptyState.hidden = true;
  const artikel = mk("article", "msg msg--user"), body = mk("div", "msg-body");
  const bubble = mk("div", "bubble"), inhalt = mk("div", "bubble-text", text);
  bubble.appendChild(inhalt); body.appendChild(bubble); artikel.appendChild(body); chat.appendChild(artikel);
  return { artikel, inhalt };
}
function haengeAssistentNachricht() {
  emptyState.hidden = true;
  const artikel = mk("article", "msg msg--assistant");
  const avatar = assistantTemplate.content.firstElementChild.cloneNode(true);
  const body = mk("div", "msg-body"), bubble = mk("div", "bubble");
  const inhalt = mk("div", "bubble-text"), status = mk("div", "status-line");
  bubble.appendChild(inhalt); body.append(bubble, status); artikel.append(avatar, body); chat.appendChild(artikel);
  return {
    artikel, bubble, inhalt, status,
    zeigeTippen() {
      const tippen = mk("span", "typing"); tippen.setAttribute("aria-label", "Antwort wird erstellt");
      tippen.append(mk("span"), mk("span"), mk("span")); inhalt.replaceChildren(tippen);
    },
    entferneTippen() { inhalt.querySelector(".typing")?.remove(); },
  };
}

/* Sicherer Mini-Renderer: Absätze, Listen und **fett** – ohne innerHTML. */
function rendereAntwort(ziel, text) {
  ziel.replaceChildren();
  let liste = null, listenTyp = "";
  const inline = (eltern, zeile) => {
    zeile.split(/(\*\*[^*]+\*\*)/g).forEach((teil) => {
      if (!teil) return;
      if (teil.startsWith("**") && teil.endsWith("**")) eltern.appendChild(mk("strong", null, teil.slice(2, -2)));
      else eltern.appendChild(document.createTextNode(teil));
    });
  };
  (text || "").split(/\r?\n/).forEach((roh) => {
    const zeile = roh.trim();
    if (!zeile) { liste = null; listenTyp = ""; return; }
    const nummer = zeile.match(/^(\d+)\.\s+(.*)$/), punkt = zeile.match(/^[-*•]\s+(.*)$/);
    if (nummer || punkt) {
      const typ = nummer ? "ol" : "ul";
      if (!liste || listenTyp !== typ) { liste = document.createElement(typ); listenTyp = typ; ziel.appendChild(liste); }
      const eintrag = document.createElement("li"); inline(eintrag, nummer ? nummer[2] : punkt[1]); liste.appendChild(eintrag);
    } else {
      liste = null; listenTyp = "";
      const absatz = document.createElement("p"); inline(absatz, zeile); ziel.appendChild(absatz);
    }
  });
}

/* ------------------------------------------------------- Anzeigen */

function setzeStatuszeile(ziel, ereignis) {
  ziel.replaceChildren();
  const kat = ereignis.kategorie || z.anzeigeKategorie || z.kategorie;
  [
    `Kategorie: ${LABEL[kat] || kat || "–"}`,
    `${Number(ereignis.zeit_erstes_token || 0).toFixed(3)} s bis 1. Token`,
    `${Number(ereignis.tokens_pro_sekunde || 0).toFixed(1)} Tokens/s`,
  ].forEach((text) => ziel.appendChild(mk("span", null, text)));
  if (Array.isArray(ereignis.filter_treffer) && ereignis.filter_treffer.length) {
    ziel.appendChild(mk("span", "flag", "Sicherheitsfilter aktiv"));
  }
}
function zeigeEskalation(durch) {
  const gruende = { regel: "Schlagwortregel", filter: "Sicherheitsfilter", modell: "Modell" };
  escalationText.textContent = `Bitte wenden Sie sich direkt an den menschlichen IT-Support. Auslöser: ${gruende[durch] || "Sicherheitsregel"}.`;
  escalationContact.textContent = `Kontakt: ${z.kontakt || "IT-Support"}`;
  escalationBanner.hidden = false;
}
function zeigeFehler(assistent, meldung) {
  assistent.entferneTippen(); assistent.bubble.classList.add("bubble--error");
  assistent.inhalt.textContent = meldung; assistent.status.replaceChildren();
  assistent.status.appendChild(mk("span", null, "Fehler"));
}
function zeigeAntwortStart(kontext) {
  requestAnimationFrame(() => {
    const chatRect = chat.getBoundingClientRect(), userRect = kontext.nutzerNachricht.artikel.getBoundingClientRect();
    const assistentRect = kontext.assistent.artikel.getBoundingClientRect();
    if (assistentRect.bottom - userRect.top <= chat.clientHeight) chat.scrollTop = chat.scrollHeight;
    else chat.scrollTop += userRect.top - chatRect.top - 8;
  });
}

/* ------------------------------------------------------- Stream */

function verarbeiteEreignis(ereignis, kontext) {
  const { assistent, nutzerText, nutzerNachricht } = kontext;

  if (ereignis.typ === "meta") {
    if (ereignis.warnung) {
      z.warnung = true; zeigeEingabewarnung(ereignis.warnung);
      nutzerNachricht.inhalt.textContent = "[Nachricht aus Datenschutzgründen nicht gespeichert]";
      assistent.artikel.hidden = true; assistent.entferneTippen(); return;
    }
    z.anzeigeKategorie = ereignis.kategorie || null;
    if (ereignis.kategorie === "unklar") {
      setzeKategorie("Automatisch", false); recognizedCategory.hidden = false;
      recognizedCategory.textContent = "Erkannt: Unklar – Rückfrage";
    } else if (ereignis.kategorie) setzeKategorie(ereignis.kategorie, z.manuell);
    return;
  }
  if (ereignis.typ === "token") {
    if (z.warnung) return;
    assistent.entferneTippen(); assistent.inhalt.textContent += ereignis.text; scrollZu(); return;
  }
  if (ereignis.typ === "ende") {
    if (z.warnung) return;
    assistent.entferneTippen(); assistent.bubble.classList.remove("bubble--error");
    rendereAntwort(assistent.inhalt, ereignis.antwort_final || "Keine Antwort erhalten.");
    setzeStatuszeile(assistent.status, ereignis);
    if (ereignis.eskalation) {
      zeigeEskalation(ereignis.eskalation_durch);
      if (z.anzeigeKategorie === "unklar") {
        recognizedCategory.hidden = false; recognizedCategory.textContent = "Erkannt: Unklar";
      }
    }
    z.verlauf.push({ rolle: "user", inhalt: nutzerText }, { rolle: "assistant", inhalt: ereignis.antwort_final || "" });
    if (z.verlauf.length > 40) z.verlauf.splice(0, 2);
    kontext.endeErhalten = true; zeigeAntwortStart(kontext); return;
  }
  if (ereignis.typ === "fehler") {
    z.warnung = false; kontext.fehlerErhalten = true;
    zeigeFehler(assistent, ereignis.meldung || "Unbekannter Fehler.");
    if (/llama|modell|sprachmodell/i.test(ereignis.meldung || "")) {
      setzeStatus(false, "Sprachmodell nicht erreichbar"); zeigeVerbindung("modell");
    } else zeigeVerbindung("backend");
  }
}

/* ------------------------------------------------------- Senden */

async function senden(text) {
  if (z.laeuft) return;
  const nachricht = String(text ?? messageInput.value).trim();
  if (!nachricht) return;
  if (nachricht.length > 2000) { zeigeEingabewarnung("Die Nachricht darf höchstens 2000 Zeichen enthalten."); return; }

  versteckeEingabewarnung(); escalationBanner.hidden = true; connectionNotice.hidden = true; z.warnung = false;
  const nutzerNachricht = haengeNutzerNachricht(nachricht), assistent = haengeAssistentNachricht();
  assistent.zeigeTippen(); messageInput.value = ""; aktualisiereZeichenzaehler(); vergroessereEingabe();
  setzeBeschaeftigt(true); scrollZu(true);
  const kontext = { nutzerText: nachricht, nutzerNachricht, assistent, endeErhalten: false, fehlerErhalten: false };

  try {
    const antwort = await fetch("/api/chat", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        nachricht, verlauf: z.verlauf.slice(), kategorie: z.kategorie,
        wissensbasis: knowledgeToggle.checked, temperatur: Number(temperature.value), max_tokens: Number(maxTokens.value),
      }),
    });
    if (!antwort.ok) {
      throw new Error(antwort.status === 422
        ? "Die Eingabe wurde vom Server abgelehnt. Bitte prüfen Sie die Nachricht (max. 2000 Zeichen)."
        : `Der Server hat die Anfrage abgelehnt (HTTP ${antwort.status}).`);
    }
    const leser = antwort.body.getReader(), dekoder = new TextDecoder();
    let puffer = "";
    while (true) {
      const { value, done } = await leser.read();
      if (done) break;
      puffer += dekoder.decode(value, { stream: true });
      let grenze = puffer.indexOf("\n");
      while (grenze >= 0) {
        const zeile = puffer.slice(0, grenze).trim(); puffer = puffer.slice(grenze + 1);
        if (zeile) { try { verarbeiteEreignis(JSON.parse(zeile), kontext); } catch { console.warn("Ungültige NDJSON-Zeile ignoriert."); } }
        grenze = puffer.indexOf("\n");
      }
    }
    if (puffer.trim()) verarbeiteEreignis(JSON.parse(puffer.trim()), kontext);
    if (!kontext.endeErhalten && !kontext.fehlerErhalten && !z.warnung) {
      throw new Error("Die Verbindung wurde unterbrochen. Bitte versuchen Sie es erneut.");
    }
  } catch (fehler) {
    const netzfehler = fehler instanceof TypeError || /fetch|network/i.test(fehler.message || "");
    zeigeFehler(assistent, netzfehler
      ? "Der Server ist nicht erreichbar. Bitte prüfen Sie, ob das Backend läuft, und versuchen Sie es erneut."
      : (fehler.message || "Verbindung fehlgeschlagen."));
    if (netzfehler) { setzeStatus(false, "Server nicht erreichbar"); zeigeVerbindung("backend"); }
  } finally {
    setzeBeschaeftigt(false); scrollZu(true); messageInput.focus();
  }
}

/* ------------------------------------------------------- Status & Reset */

async function holeStatus() {
  statusDot.classList.remove("is-online", "is-offline"); statusDot.classList.add("is-checking");
  statusText.textContent = "Prüfe Verbindung …";
  try {
    const antwort = await fetch("/api/status", { cache: "no-store" });
    if (!antwort.ok) throw new Error("Status nicht verfügbar");
    const daten = await antwort.json();
    if (!z.initialisiert) {
      knowledgeToggle.checked = daten.standardwerte.wissensbasis;
      temperature.value = daten.standardwerte.temperatur; maxTokens.value = daten.standardwerte.max_tokens;
      temperatureValue.textContent = String(Number(temperature.value)); maxTokensValue.textContent = maxTokens.value;
      z.initialisiert = true;
    }
    z.kontakt = daten.kontakt || ""; privacyText.textContent = daten.hinweis;
    if (daten.erreichbar) {
      const modus = daten.mock ? "Mock-Betrieb" : "Online";
      setzeStatus(true, `${modus} · ${kurzerModellname(daten.modell)}`,
        `${daten.mock ? "Mock-Betrieb" : "Server erreichbar"} · ${daten.modell || "Modell"}`);
      connectionNotice.hidden = true;
    } else { setzeStatus(false, "Sprachmodell nicht erreichbar"); zeigeVerbindung("modell"); }
  } catch { setzeStatus(false, "Server nicht erreichbar"); zeigeVerbindung("backend"); }
}

async function warmupKategorie(kategorie) {
  if (z.laeuft) return;
  warmupStatus.hidden = false;
  warmupStatus.textContent = "Wissensabruf wird vorbereitet …";
  try {
    const antwort = await fetch("/api/warmup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ kategorie, wissensbasis: knowledgeToggle.checked }),
    });
    const daten = await antwort.json().catch(() => ({}));
    warmupStatus.textContent = antwort.ok && daten.ok
      ? "Wissensabruf vorgeladen – erste Antwort kommt schneller."
      : "Vorladen nicht möglich.";
  } catch {
    warmupStatus.textContent = "Vorladen nicht möglich.";
  }
  setTimeout(() => { warmupStatus.hidden = true; }, 5000);
}

function neuesProblem() {
  if (z.laeuft) return;
  clearTimeout(z.warmupTimer);
  warmupStatus.hidden = true;
  z.verlauf = []; z.warnung = false; z.anzeigeKategorie = null;
  leereChat(); emptyState.hidden = false; escalationBanner.hidden = true; versteckeEingabewarnung();
  setzeEinstellungen(false);
  setzeKategorie("Automatisch", false); messageInput.value = "";
  aktualisiereZeichenzaehler(); vergroessereEingabe(); chat.scrollTop = 0; z.naheUnten = true; messageInput.focus();
}
function aktualisiereZeichenzaehler() {
  const laenge = messageInput.value.length;
  charCount.textContent = `${laenge} / 2000`;
  charCount.classList.toggle("is-near-limit", laenge >= 1800 && laenge < 2000);
  charCount.classList.toggle("is-at-limit", laenge >= 2000);
}
function setzeEinstellungen(offen, fokusZurueck = false) {
  settingsPanel.hidden = !offen; settingsToggle.setAttribute("aria-expanded", String(offen));
  if (!offen && fokusZurueck) settingsToggle.focus();
}
function vergroessereEingabe() {
  messageInput.style.height = "auto";
  messageInput.style.height = `${Math.min(messageInput.scrollHeight, 160)}px`;
}

/* ------------------------------------------------------- Verknüpfung */

chatForm.addEventListener("submit", (ereignis) => { ereignis.preventDefault(); senden(); });
messageInput.addEventListener("keydown", (ereignis) => {
  if (ereignis.key === "Enter" && !ereignis.shiftKey) { ereignis.preventDefault(); chatForm.requestSubmit(); }
});
messageInput.addEventListener("input", () => { aktualisiereZeichenzaehler(); vergroessereEingabe(); });
chat.addEventListener("scroll", () => { z.naheUnten = chat.scrollHeight - chat.scrollTop - chat.clientHeight < 80; });
chips.forEach((chip) => chip.addEventListener("click", () => {
  if (z.laeuft) return;
  const kategorie = chip.dataset.kategorie;
  setzeKategorie(kategorie, true);
  clearTimeout(z.warmupTimer);
  if (kategorie === "Automatisch") {
    warmupStatus.hidden = true;
  } else {
    z.warmupTimer = setTimeout(() => warmupKategorie(kategorie), 350);
  }
}));
document.querySelectorAll(".example-card").forEach((karte) => karte.addEventListener("click", () => senden(karte.dataset.beispiel)));
newProblemBtn.addEventListener("click", neuesProblem);
retryStatusBtn.addEventListener("click", holeStatus);
settingsToggle.addEventListener("click", () => setzeEinstellungen(settingsPanel.hidden));
/* Einstellungs-Popover: mit Esc oder Klick außerhalb schließen */
document.addEventListener("keydown", (ereignis) => {
  if (ereignis.key === "Escape" && !settingsPanel.hidden) setzeEinstellungen(false, true);
});
document.addEventListener("pointerdown", (ereignis) => {
  if (settingsPanel.hidden) return;
  if (!settingsPanel.contains(ereignis.target) && !settingsToggle.contains(ereignis.target)) setzeEinstellungen(false);
});
temperature.addEventListener("input", () => { temperatureValue.textContent = String(Number(temperature.value)); });
maxTokens.addEventListener("input", () => { maxTokensValue.textContent = maxTokens.value; });

holeStatus();
setInterval(() => { if (!z.laeuft) holeStatus(); }, 30000);
