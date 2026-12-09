/* style.css – Design „Aurora Dark“ für den lokalen IT-Support-Assistenten.
   Tiefschwarzer Hintergrund, schwebende Karten mit feinem Punktraster,
   Aurora-Verläufe (Türkis → Blau → Violett), Pill-Bedienelemente.
   Reines CSS, keine externen Ressourcen (CSP default-src 'self'). */

/* --------------------------------------------------------------------------
   1. Design-Tokens
   -------------------------------------------------------------------------- */

:root {
  color-scheme: dark;

  /* Flächen */
  --bg: #1f1f25;
  --surface: rgba(43, 43, 51, 0.82);
  --surface-2: #34343d;
  --surface-3: #3f3f49;
  --surface-4: #4c4c57;
  --glass: rgba(72, 72, 84, 0.55);
  --glass-strong: rgba(46, 46, 55, 0.96);
  --border: rgba(255, 255, 255, 0.11);
  --border-strong: rgba(255, 255, 255, 0.2);

  /* Text */
  --text: #ededf2;
  --text-muted: #cbcbd6;
  --text-subtle: #9d9dac;
  --text-on-light: #0c0c10;

  /* Akzente (Primary/Secondary wie im Designsystem) */
  --primary: #7c4dff;
  --primary-hover: #8e66ff;
  --secondary: #cdbdff;
  --secondary-text: #241552;
  --teal: #e0b8ff;
  --blue: #a78bff;
  --violet: #d58cf0;
  --magenta: #d07ae8;
  --accent-text: #d9cbff;
  --focus: #c9adff;

  --grad-text: linear-gradient(95deg, #c4b0ff 0%, #b48cff 35%, #d98cf2 70%, #f4a6d7 100%);
  --grad-line: linear-gradient(90deg, #8b6cff 0%, #b366f0 50%, #e57fcf 100%);
  --grad-soft: linear-gradient(100deg, rgba(139, 108, 255, 0.2), rgba(179, 102, 240, 0.18) 55%, rgba(229, 127, 207, 0.16));
  --dots: radial-gradient(rgba(255, 255, 255, 0.09) 1px, transparent 1.3px);
  --dots-size: 18px 18px;

  /* Status */
  --success: #4ade80;
  --warning: #fbbf24;
  --warning-soft: rgba(251, 191, 36, 0.1);
  --danger: #f87171;
  --danger-soft: rgba(248, 113, 113, 0.1);

  /* Typografie */
  --font: "Segoe UI Variable Text", "Segoe UI", system-ui, -apple-system, "Helvetica Neue", Arial, sans-serif;
  --font-display: "Segoe UI Variable Display", "Segoe UI", system-ui, -apple-system, "Helvetica Neue", Arial, sans-serif;
  --text-xs: 12px;
  --text-sm: 13px;
  --text-base: 15px;
  --text-md: 17px;
  --text-lg: 20px;
  --text-xl: 28px;
  --text-2xl: 42px;

  /* Abstände */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  --space-8: 32px;
  --space-10: 40px;

  /* Radien */
  --radius-sm: 10px;
  --radius-md: 14px;
  --radius-lg: 20px;
  --radius-xl: 28px;
  --radius-pill: 999px;

  /* Schatten */
  --shadow-card: 0 1px 0 rgba(255, 255, 255, 0.08) inset, 0 0 0 1px rgba(255, 255, 255, 0.08), 0 24px 48px -24px rgba(10, 12, 40, 0.6);
  --shadow-pop: 0 24px 60px -12px rgba(10, 12, 40, 0.7), 0 0 0 1px var(--border-strong);

  /* Bewegung */
  --ease: cubic-bezier(0.2, 0.7, 0.2, 1);
  --duration: 200ms;
  --duration-fast: 120ms;

  --rail-w: 76px;
  --gap: 12px;
}

/* --------------------------------------------------------------------------
   2. Basis
   -------------------------------------------------------------------------- */

*,
*::before,
*::after {
  box-sizing: border-box;
}

html,
body {
  height: 100%;
}

body {
  margin: 0;
  height: 100dvh;
  overflow: hidden;
  background:
    radial-gradient(55% 55% at 0% 0%, rgba(120, 86, 255, 0.16), transparent 65%),
    radial-gradient(50% 55% at 100% 0%, rgba(206, 110, 240, 0.12), transparent 65%),
    radial-gradient(70% 60% at 50% 105%, rgba(140, 80, 245, 0.2), transparent 65%),
    var(--bg);
  background-attachment: fixed;
  color: var(--text);
  font-family: var(--font);
  font-size: var(--text-base);
  line-height: 1.55;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-rendering: optimizeLegibility;
}

h1,
h2,
h3,
p {
  margin: 0;
}

h1,
h2 {
  font-family: var(--font-display);
  letter-spacing: -0.01em;
}

button,
input,
textarea {
  font: inherit;
  color: inherit;
}

button {
  -webkit-tap-highlight-color: transparent;
}

[hidden] {
  display: none !important;
}

::selection {
  background: rgba(160, 120, 255, 0.35);
  color: #fff;
}

:focus-visible {
  outline: 2px solid var(--focus);
  outline-offset: 2px;
}

* {
  scrollbar-width: thin;
  scrollbar-color: var(--surface-4) transparent;
}

kbd {
  display: inline-block;
  min-width: 20px;
  padding: 0 6px;
  border: 1px solid var(--border-strong);
  border-bottom-width: 2px;
  border-radius: 6px;
  background: var(--surface-3);
  color: var(--text-muted);
  font-family: inherit;
  font-size: 11px;
  line-height: 18px;
  text-align: center;
}

.icon-sprite {
  position: absolute;
  width: 0;
  height: 0;
  overflow: hidden;
}

.icon {
  width: 22px;
  height: 22px;
  flex: none;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.icon--small {
  width: 18px;
  height: 18px;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
  border: 0;
}

.skip-link {
  position: absolute;
  top: var(--space-3);
  left: var(--space-3);
  z-index: 100;
  padding: var(--space-2) var(--space-4);
  border-radius: var(--radius-pill);
  background: #fff;
  color: var(--text-on-light);
  font-weight: 600;
  text-decoration: none;
  transform: translateY(-200%);
  transition: transform var(--duration) var(--ease);
}

.skip-link:focus {
  transform: translateY(0);
}

.grad-text {
  background: var(--grad-text);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

/* --------------------------------------------------------------------------
   3. Bausteine: Buttons, Badges, Hinweise, Schalter
   -------------------------------------------------------------------------- */

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  height: 42px;
  padding: 0 var(--space-5);
  border: 0;
  border-radius: var(--radius-pill);
  font-size: var(--text-base);
  font-weight: 600;
  white-space: nowrap;
  cursor: pointer;
  transition: background var(--duration) var(--ease), transform var(--duration-fast) var(--ease),
    box-shadow var(--duration) var(--ease), filter var(--duration) var(--ease);
}

.btn:active:not(:disabled) {
  transform: scale(0.97);
}

.btn:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

.btn--primary {
  background: var(--primary);
  color: #fff;
  box-shadow: 0 8px 24px -10px rgba(124, 77, 255, 0.9);
}

.btn--primary:hover:not(:disabled) {
  background: var(--primary-hover);
}

.btn--secondary {
  background: var(--secondary);
  color: var(--secondary-text);
}

.btn--secondary:hover:not(:disabled) {
  filter: brightness(1.07);
}

.btn--sm {
  height: 34px;
  padding: 0 var(--space-4);
  font-size: var(--text-sm);
}

.badge {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  min-height: 32px;
  max-width: 100%;
  padding: 4px var(--space-4);
  border-radius: var(--radius-pill);
  background: var(--glass);
  box-shadow: inset 0 0 0 1px var(--border-strong);
  color: var(--text);
  font-size: var(--text-sm);
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  -webkit-backdrop-filter: blur(12px);
  backdrop-filter: blur(12px);
}

/* Häkchen wie bei „Built today“ */
.recognized::before {
  content: "";
  width: 12px;
  height: 7px;
  flex: none;
  margin: -3px 2px 0 0;
  border-left: 2px solid var(--teal);
  border-bottom: 2px solid var(--teal);
  transform: rotate(-45deg);
}

.badge--accent {
  background: var(--grad-soft), var(--glass);
  box-shadow: inset 0 0 0 1px rgba(160, 120, 255, 0.35);
  color: var(--accent-text);
}

.alert {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  overflow: hidden;
  border-radius: var(--radius-lg);
  background: var(--glass-strong);
  box-shadow: inset 0 0 0 1px var(--border-strong);
}

.alert-icon {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  flex: none;
  border-radius: var(--radius-pill);
  background: var(--surface-3);
}

.alert-body {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-width: 0;
  font-size: var(--text-sm);
  color: var(--text-muted);
}

.alert-body strong {
  color: var(--text);
  font-size: var(--text-base);
  font-weight: 600;
}

.connection-notice .alert-icon {
  background: var(--danger-soft);
  color: var(--danger);
}

.escalation {
  background: linear-gradient(100deg, rgba(251, 191, 36, 0.12), rgba(248, 113, 113, 0.08) 60%, transparent), var(--glass-strong);
  box-shadow: inset 0 0 0 1px rgba(251, 191, 36, 0.32);
}

.escalation .alert-icon {
  background: var(--warning-soft);
  color: var(--warning);
}

.escalation-contact {
  max-width: 42%;
  padding: 6px var(--space-3);
  border-radius: var(--radius-pill);
  background: rgba(255, 255, 255, 0.1);
  color: var(--text);
  font-size: var(--text-sm);
  font-weight: 500;
  overflow-wrap: anywhere;
}

/* Schalter */
.switch-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-4);
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-md);
  background: var(--surface-3);
  cursor: pointer;
}

.switch-row strong,
.range-label > span {
  display: block;
  font-size: var(--text-sm);
  font-weight: 600;
}

.switch-row small,
.range-label small {
  display: block;
  color: var(--text-subtle);
  font-size: var(--text-xs);
  font-weight: 400;
}

input[type="checkbox"][role="switch"] {
  position: relative;
  width: 46px;
  height: 26px;
  flex: none;
  margin: 0;
  border-radius: var(--radius-pill);
  background: var(--surface-4);
  box-shadow: inset 0 0 0 1px var(--border-strong);
  cursor: pointer;
  appearance: none;
  -webkit-appearance: none;
  transition: background var(--duration) var(--ease);
}

input[type="checkbox"][role="switch"]::after {
  content: "";
  position: absolute;
  top: 3px;
  left: 3px;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.45);
  transition: transform var(--duration) var(--ease);
}

input[type="checkbox"][role="switch"]:checked {
  background: var(--grad-line);
  box-shadow: none;
}

input[type="checkbox"][role="switch"]:checked::after {
  transform: translateX(20px);
}

input[type="checkbox"][role="switch"]:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

/* Schieberegler mit Verlaufsspur */
.range-row {
  display: block;
  padding: var(--space-3) var(--space-4) var(--space-4);
  border-radius: var(--radius-md);
  background: var(--surface-3);
}

.range-label {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--space-3);
  margin-bottom: var(--space-3);
}

.range-label output {
  min-width: 48px;
  padding: 2px var(--space-2);
  border-radius: var(--radius-pill);
  background: rgba(160, 120, 255, 0.16);
  color: var(--accent-text);
  font-size: var(--text-sm);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  text-align: center;
}

input[type="range"] {
  width: 100%;
  height: 20px;
  margin: 0;
  background: transparent;
  cursor: pointer;
  appearance: none;
  -webkit-appearance: none;
}

input[type="range"]::-webkit-slider-runnable-track {
  height: 4px;
  border-radius: var(--radius-pill);
  background: var(--grad-line);
}

input[type="range"]::-moz-range-track {
  height: 4px;
  border-radius: var(--radius-pill);
  background: var(--grad-line);
}

input[type="range"]::-webkit-slider-thumb {
  width: 18px;
  height: 18px;
  margin-top: -7px;
  border: 0;
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 0 0 4px rgba(160, 120, 255, 0.25), 0 2px 6px rgba(0, 0, 0, 0.5);
  appearance: none;
  -webkit-appearance: none;
}

input[type="range"]::-moz-range-thumb {
  width: 18px;
  height: 18px;
  border: 0;
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 0 0 4px rgba(160, 120, 255, 0.25), 0 2px 6px rgba(0, 0, 0, 0.5);
}

input[type="range"]:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

/* --------------------------------------------------------------------------
   4. Layout: zwei schwebende Karten
   -------------------------------------------------------------------------- */

.app {
  display: grid;
  grid-template-columns: var(--rail-w) minmax(0, 1fr);
  gap: var(--gap);
  height: 100%;
  padding: var(--gap);
}

/* Schwebende Icon-Leiste (Rail) ------------------------------------------ */

.rail {
  position: relative;
  z-index: 30;
  display: grid;
  grid-template-rows: 1fr auto 1fr;
  justify-items: center;
  min-height: 0;
  padding: var(--space-2) 0;
}

.rail-brand {
  align-self: start;
  display: grid;
  place-items: center;
  width: 48px;
  height: 48px;
  border: 1.5px solid transparent;
  border-radius: 50%;
  background: linear-gradient(var(--surface-2), var(--surface-2)) padding-box, var(--grad-line) border-box;
  color: #fff;
  box-shadow: 0 0 22px -6px rgba(160, 120, 255, 0.75);
}

.rail-brand .icon {
  width: 22px;
  height: 22px;
}

/* Die Pill selbst: dunkles Glas mit feinem Rand */
.rail-pill {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 68px;
  padding: var(--space-2) 0;
  border-radius: 34px;
  background: linear-gradient(180deg, rgba(38, 38, 48, 0.94), rgba(46, 42, 70, 0.92));
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.16), 0 24px 48px -18px rgba(0, 0, 0, 0.7);
  -webkit-backdrop-filter: blur(18px);
  backdrop-filter: blur(18px);
}

.rail-group {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-1);
  padding: var(--space-2) 0;
}

/* Kurze Trennlinie zwischen den Gruppen */
.rail-group + .rail-group::before {
  content: "";
  width: 40px;
  height: 1px;
  margin-bottom: var(--space-2);
  background: rgba(255, 255, 255, 0.2);
}

.rail-btn {
  position: relative;
  display: grid;
  place-items: center;
  width: 50px;
  height: 50px;
  padding: 0;
  border: 0;
  border-radius: 50%;
  background: transparent;
  color: #f2f2f7;
  cursor: pointer;
  transition: background var(--duration) var(--ease), color var(--duration) var(--ease),
    box-shadow var(--duration) var(--ease), transform var(--duration-fast) var(--ease);
}

.rail-btn .icon {
  width: 25px;
  height: 25px;
  stroke-width: 1.6;
}

.rail-btn--new .icon {
  width: 28px;
  height: 28px;
  stroke-width: 1.8;
}

.rail-btn:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.09);
}

.rail-btn:active:not(:disabled) {
  transform: scale(0.92);
}

.rail-btn--new:hover:not(:disabled) {
  background: var(--primary);
  color: #fff;
}

.rail-btn.is-active,
.rail-btn[aria-expanded="true"] {
  background: var(--grad-soft), rgba(255, 255, 255, 0.07);
  box-shadow: inset 0 0 0 1px rgba(185, 150, 255, 0.5), 0 0 18px -6px rgba(160, 120, 255, 0.8);
  color: var(--accent-text);
}

.rail-btn:disabled {
  cursor: not-allowed;
  opacity: 0.45;
}

/* Beschriftung als Tooltip rechts neben dem Icon */
.rail-tip {
  position: absolute;
  top: 50%;
  left: calc(100% + 16px);
  z-index: 40;
  display: flex;
  flex-direction: column;
  width: max-content;
  max-width: 240px;
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md);
  background: var(--glass-strong);
  box-shadow: var(--shadow-pop);
  text-align: left;
  opacity: 0;
  pointer-events: none;
  transform: translate(-6px, -50%);
  transition: opacity var(--duration) var(--ease), transform var(--duration) var(--ease);
  -webkit-backdrop-filter: blur(16px);
  backdrop-filter: blur(16px);
}

.rail-tip .chip-label {
  color: var(--text);
  font-size: var(--text-sm);
  font-weight: 600;
  line-height: 1.35;
}

.rail-tip .chip-desc {
  color: var(--text-subtle);
  font-size: var(--text-xs);
  line-height: 1.4;
}

@media (hover: hover) {
  .rail-btn:hover .rail-tip {
    opacity: 1;
    transform: translate(0, -50%);
  }
}

.rail-btn:focus-visible .rail-tip {
  opacity: 1;
  transform: translate(0, -50%);
}

/* Datenschutzhinweis unter dem Eingabefeld */
.privacy-note {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  margin-top: var(--space-3);
  color: var(--text-subtle);
  font-size: var(--text-xs);
  text-align: center;
}

.privacy-note .icon {
  width: 14px;
  height: 14px;
  color: var(--teal);
}

.server-status {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  min-width: 0;
  max-width: 300px;
  height: 32px;
  padding: 0 var(--space-3);
  border-radius: var(--radius-pill);
  background: rgba(255, 255, 255, 0.08);
  box-shadow: inset 0 0 0 1px var(--border-strong);
  color: var(--text-muted);
  font-size: var(--text-xs);
}

.server-status:has(.is-online) {
  background: rgba(74, 222, 128, 0.08);
  box-shadow: inset 0 0 0 1px rgba(74, 222, 128, 0.32), 0 0 20px -8px rgba(74, 222, 128, 0.5);
  color: #d7f7e3;
}

.server-status:has(.is-offline) {
  background: rgba(248, 113, 113, 0.08);
  box-shadow: inset 0 0 0 1px rgba(248, 113, 113, 0.35);
  color: #fde2e2;
}

.status-dot {
  position: relative;
  width: 8px;
  height: 8px;
  flex: none;
  border-radius: 50%;
  background: var(--text-subtle);
}

.status-dot.is-online {
  background: var(--success);
  box-shadow: 0 0 0 3px rgba(74, 222, 128, 0.18), 0 0 10px rgba(74, 222, 128, 0.6);
}

.status-dot.is-offline {
  background: var(--danger);
  box-shadow: 0 0 0 3px rgba(248, 113, 113, 0.18);
}

.status-dot.is-checking {
  background: var(--warning);
  animation: pulse 1.2s ease-in-out infinite;
}

.status-text {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* Hauptbereich --------------------------------------------------------- */

.main {
  position: relative;
  -webkit-backdrop-filter: blur(24px);
  backdrop-filter: blur(24px);
  display: flex;
  flex-direction: column;
  min-width: 0;
  min-height: 0;
  overflow: hidden;
  isolation: isolate;
  border-radius: var(--radius-xl);
  background-color: var(--surface);
  background-image: var(--dots);
  background-size: var(--dots-size);
  box-shadow: var(--shadow-card);
}

/* Aurora hinter dem Eingabebereich */
.main::before {
  content: "";
  position: absolute;
  inset: auto -10% -30% -10%;
  z-index: -1;
  height: 55%;
  background:
    radial-gradient(40% 60% at 22% 90%, rgba(120, 90, 240, 0.4), transparent 70%),
    radial-gradient(45% 65% at 55% 100%, rgba(150, 85, 235, 0.45), transparent 70%),
    radial-gradient(40% 60% at 85% 92%, rgba(225, 115, 205, 0.4), transparent 70%);
  filter: blur(30px);
  pointer-events: none;
}

/* Kopfzeile als hervorgehobenes, schwebendes Glasband */
.topbar {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-5);
  min-height: 88px;
  margin: var(--space-3) var(--space-3) 0;
  padding: var(--space-4) var(--space-6) var(--space-4) var(--space-4);
  overflow: hidden;
  isolation: isolate;
  border-radius: var(--radius-lg);
  background:
    radial-gradient(90% 220% at 0% 0%, rgba(124, 77, 255, 0.26), transparent 55%),
    radial-gradient(60% 200% at 100% 100%, rgba(229, 127, 207, 0.13), transparent 60%),
    linear-gradient(180deg, rgba(255, 255, 255, 0.06), rgba(255, 255, 255, 0.02));
  box-shadow:
    inset 0 0 0 1px rgba(255, 255, 255, 0.09),
    0 18px 40px -26px rgba(124, 77, 255, 0.75);
}

/* Glanzlinie an der Oberkante */
.topbar::after {
  content: "";
  position: absolute;
  top: 0;
  right: 10%;
  left: 4%;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(200, 170, 255, 0.85) 30%,
    rgba(240, 150, 215, 0.6) 70%, transparent);
}

.topbar-title {
  display: flex;
  align-items: center;
  gap: var(--space-4);
  min-width: 0;
}

/* Icon-Kachel mit Verlaufsfüllung und Leuchten */
.topbar-icon {
  position: relative;
  display: grid;
  place-items: center;
  width: 54px;
  height: 54px;
  flex: none;
  border-radius: 18px;
  background: linear-gradient(140deg, #8b6cff 0%, #a95df0 55%, #e07acb 100%);
  color: #fff;
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.35),
    inset 0 -8px 16px rgba(60, 20, 120, 0.25),
    0 10px 26px -8px rgba(150, 90, 255, 0.85);
}

.topbar-icon .icon {
  width: 26px;
  height: 26px;
  stroke-width: 1.8;
}

.topbar-text {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
}

.topbar-eyebrow {
  color: var(--accent-text);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.16em;
  line-height: 1.2;
  text-transform: uppercase;
  opacity: 0.85;
}

.topbar-title h1 {
  font-size: 24px;
  font-weight: 600;
  line-height: 1.15;
  letter-spacing: -0.02em;
}

/* Merkmale als feine Pills mit Häkchen */
.topbar-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin: 4px 0 0;
  padding: 0;
  list-style: none;
}

.topbar-meta li {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 2px 10px 2px 8px;
  border-radius: var(--radius-pill);
  background: rgba(255, 255, 255, 0.05);
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.09);
  color: var(--text-muted);
  font-size: var(--text-xs);
  line-height: 1.6;
  white-space: nowrap;
}

.topbar-meta li::before {
  content: "";
  width: 8px;
  height: 4.5px;
  margin-top: -2px;
  border-left: 1.6px solid var(--teal);
  border-bottom: 1.6px solid var(--teal);
  transform: rotate(-45deg);
}

.topbar-badges {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: var(--space-2);
  min-width: 0;
}

.panel-alerts {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  padding: var(--space-4) var(--space-8) 0;
}

.panel-alerts:not(:has(> :not([hidden]))) {
  display: none;
}

.chat {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: var(--space-5);
  min-height: 0;
  padding: var(--space-8);
  overflow-y: auto;
  overscroll-behavior: contain;
  scroll-behavior: smooth;
}

.chat > * {
  width: 100%;
  max-width: 880px;
  margin-inline: auto;
}

/* Startansicht ---------------------------------------------------------- */

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-block: auto;
  padding: var(--space-6) 0;
  text-align: center;
}

.empty-icon {
  position: relative;
  display: grid;
  place-items: center;
  width: 64px;
  height: 64px;
  margin-bottom: var(--space-5);
  border-radius: 50%;
  background: var(--surface-2);
  color: #fff;
  box-shadow: 0 0 0 1px var(--border-strong), 0 0 40px -6px rgba(160, 120, 255, 0.55);
}

.empty-icon::before {
  content: "";
  position: absolute;
  inset: -1px;
  z-index: -1;
  border-radius: inherit;
  background: conic-gradient(from 200deg, #8b6cff, #b366f0, #e57fcf, #8b6cff);
  filter: blur(10px);
  opacity: 0.6;
}

.empty-icon .icon {
  width: 28px;
  height: 28px;
}

.empty-state h2 {
  font-size: var(--text-2xl);
  font-weight: 300;
  line-height: 1.15;
  letter-spacing: -0.025em;
}

.empty-state p {
  max-width: 54ch;
  margin-top: var(--space-3);
  color: var(--text-muted);
  font-size: var(--text-md);
}

.empty-state .example-label {
  margin: var(--space-10) 0 var(--space-3);
  color: var(--text-subtle);
  font-size: var(--text-xs);
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.example-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--space-3);
  width: 100%;
  max-width: 720px;
}

.example-card {
  position: relative;
  display: grid;
  grid-template-columns: auto minmax(0, 1fr) auto;
  grid-template-areas:
    "icon title arrow"
    "icon text arrow";
  align-items: center;
  column-gap: var(--space-3);
  padding: var(--space-4);
  overflow: hidden;
  isolation: isolate;
  border: 0;
  border-radius: var(--radius-lg);
  background: var(--surface-2);
  box-shadow: inset 0 0 0 1px var(--border);
  text-align: left;
  cursor: pointer;
  transition: transform var(--duration) var(--ease), box-shadow var(--duration) var(--ease);
}

.example-card::before {
  content: "";
  position: absolute;
  inset: 40% -20% -60% -20%;
  z-index: -1;
  background: radial-gradient(50% 60% at 50% 60%, rgba(160, 120, 255, 0.35), transparent 70%);
  opacity: 0;
  transition: opacity var(--duration) var(--ease);
}

.example-card:hover {
  transform: translateY(-2px);
  box-shadow: inset 0 0 0 1px rgba(185, 150, 255, 0.35);
}

.example-card:hover::before {
  opacity: 1;
}

.example-icon {
  grid-area: icon;
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  border-radius: 50%;
  background: var(--surface-3);
  color: var(--accent-text);
}

.example-title {
  grid-area: title;
  color: var(--text-subtle);
  font-size: var(--text-xs);
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.example-text {
  grid-area: text;
  color: var(--text);
  font-size: var(--text-base);
  font-weight: 500;
}

.example-arrow {
  grid-area: arrow;
  color: var(--text-subtle);
  transition: transform var(--duration) var(--ease), color var(--duration) var(--ease);
}

.example-card:hover .example-arrow {
  color: var(--text);
  transform: translateX(3px);
}

/* Nachrichten ----------------------------------------------------------- */

.msg {
  display: flex;
  align-items: flex-start;
  gap: var(--space-3);
  animation: einblenden 260ms var(--ease);
}

.msg--user {
  justify-content: flex-end;
}

.avatar {
  position: relative;
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  flex: none;
  border-radius: 50%;
  background: var(--surface-2);
  color: var(--accent-text);
  box-shadow: 0 0 0 1px rgba(185, 150, 255, 0.35), 0 0 18px -4px rgba(160, 120, 255, 0.6);
}

.avatar .icon {
  width: 19px;
  height: 19px;
}

.msg-body {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
  max-width: min(720px, calc(100% - 48px));
}

.msg--user .msg-body {
  align-items: flex-end;
  max-width: min(600px, 80%);
}

.bubble {
  padding: 14px 18px;
  border-radius: 6px var(--radius-lg) var(--radius-lg) var(--radius-lg);
  background: var(--surface-2);
  box-shadow: inset 0 0 0 1px var(--border);
  overflow-wrap: anywhere;
}

.msg--user .bubble {
  border-radius: var(--radius-lg) var(--radius-lg) 6px var(--radius-lg);
  background: linear-gradient(135deg, #6c4ce6 0%, #8f4fdc 60%, #b8509f 100%);
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.1), 0 10px 30px -14px rgba(150, 85, 235, 0.8);
  color: #f3f4ff;
}

.bubble-text {
  white-space: pre-wrap;
}

/* Gerenderte Antworten setzen eigene Absätze */
.bubble-text:has(> p, > ol, > ul) {
  white-space: normal;
}

.bubble-text p + p,
.bubble-text p + ol,
.bubble-text p + ul,
.bubble-text ol + p,
.bubble-text ul + p {
  margin-top: var(--space-3);
}

.bubble-text ol,
.bubble-text ul {
  margin: 0;
  padding-left: 0;
  list-style: none;
}

.bubble-text ol {
  counter-reset: schritt;
}

.bubble-text li {
  position: relative;
  padding-left: 36px;
}

.bubble-text li + li {
  margin-top: var(--space-2);
}

.bubble-text ol > li {
  counter-increment: schritt;
}

.bubble-text ol > li::before {
  content: counter(schritt);
  position: absolute;
  top: 1px;
  left: 0;
  display: grid;
  place-items: center;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: rgba(160, 120, 255, 0.16);
  box-shadow: inset 0 0 0 1px rgba(185, 150, 255, 0.35);
  color: var(--accent-text);
  font-size: var(--text-xs);
  font-weight: 700;
}

.bubble-text ul > li::before {
  content: "";
  position: absolute;
  top: 0.68em;
  left: 10px;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--grad-line);
}

.bubble-text strong {
  color: #fff;
  font-weight: 600;
}

.bubble--error {
  background: var(--danger-soft);
  box-shadow: inset 0 0 0 1px rgba(248, 113, 113, 0.35);
  color: #fecaca;
}

.bubble--warning {
  background: var(--warning-soft);
  box-shadow: inset 0 0 0 1px rgba(251, 191, 36, 0.35);
}

.status-line {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-1) var(--space-2);
  padding-left: var(--space-1);
  color: var(--text-subtle);
  font-size: var(--text-xs);
  font-variant-numeric: tabular-nums;
}

.status-line:empty {
  display: none;
}

.status-line span {
  padding: 1px var(--space-2);
  border-radius: var(--radius-pill);
  background: rgba(255, 255, 255, 0.04);
}

.status-line .flag {
  background: var(--warning-soft);
  color: var(--warning);
  font-weight: 600;
}

/* Ladeanzeige */

.typing {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 0;
  white-space: nowrap;
}

.typing span {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--blue);
  animation: typing 1.2s ease-in-out infinite;
}

.typing span:nth-child(1) {
  background: var(--teal);
}

.typing span:nth-child(2) {
  animation-delay: 0.15s;
}

.typing span:nth-child(3) {
  background: var(--violet);
  animation-delay: 0.3s;
}

.typing::after {
  content: "Antwort wird erstellt …";
  margin-left: var(--space-2);
  color: var(--text-subtle);
  font-size: var(--text-sm);
}

/* Eingabebereich ------------------------------------------------------- */

.composer-wrap {
  position: relative;
  flex: none;
  padding: 0 var(--space-8) var(--space-6);
}

.composer-wrap > * {
  max-width: 880px;
  margin-inline: auto;
}

.input-warning {
  display: flex;
  align-items: flex-start;
  gap: var(--space-2);
  margin-bottom: var(--space-3);
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-md);
  background: var(--warning-soft), var(--glass-strong);
  box-shadow: inset 0 0 0 1px rgba(251, 191, 36, 0.35);
  color: #fde68a;
  font-size: var(--text-sm);
}

.input-warning .icon {
  margin-top: 1px;
  color: var(--warning);
}

.composer-box {
  position: relative;
}

/* Eingabekarte im Stil „Describe your design“ */
.composer {
  position: relative;
  overflow: hidden;
  isolation: isolate;
  border-radius: var(--radius-xl);
  background: linear-gradient(180deg, #36363f 0%, #383444 55%, #43354f 100%);
  box-shadow: inset 0 0 0 1px var(--border-strong), 0 30px 60px -30px rgba(10, 12, 40, 0.7);
  transition: box-shadow var(--duration) var(--ease);
}

/* Leuchtende Aurora-Kante unten */
.composer::after {
  content: "";
  position: absolute;
  right: 0;
  bottom: 0;
  left: 0;
  z-index: -1;
  height: 3px;
  background: var(--grad-line);
  opacity: 0.85;
}

.composer::before {
  content: "";
  position: absolute;
  inset: 45% -10% -40% -10%;
  z-index: -1;
  background:
    radial-gradient(40% 70% at 20% 100%, rgba(120, 90, 240, 0.22), transparent 70%),
    radial-gradient(45% 80% at 70% 100%, rgba(190, 100, 230, 0.3), transparent 70%);
  pointer-events: none;
}

.composer:focus-within {
  box-shadow: inset 0 0 0 1px rgba(200, 170, 255, 0.55), 0 0 0 4px rgba(160, 120, 255, 0.14),
    0 30px 60px -30px rgba(10, 12, 40, 0.7);
}

.composer textarea {
  display: block;
  width: 100%;
  min-height: 64px;
  max-height: 160px;
  padding: var(--space-5) var(--space-6) var(--space-2);
  border: 0;
  outline: 0;
  background: transparent;
  color: var(--text);
  font-size: var(--text-md);
  line-height: 1.5;
  resize: none;
}

.composer textarea::placeholder {
  color: var(--text-subtle);
}

.composer-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  padding: var(--space-2) var(--space-3) var(--space-4) var(--space-4);
}

/* Pill wie „✦ 3.1 Pro ⌄“ */
.settings-toggle {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  height: 40px;
  padding: 0 var(--space-3) 0 var(--space-4);
  border: 0;
  border-radius: var(--radius-pill);
  background: rgba(255, 255, 255, 0.1);
  box-shadow: inset 0 0 0 1px var(--border-strong);
  color: var(--text);
  font-size: var(--text-sm);
  font-weight: 500;
  cursor: pointer;
  transition: background var(--duration) var(--ease);
}

.settings-toggle:hover {
  background: rgba(255, 255, 255, 0.08);
}

.settings-toggle .chevron {
  color: var(--text-muted);
  transition: transform var(--duration) var(--ease);
}

.settings-toggle[aria-expanded="true"] {
  background: rgba(160, 120, 255, 0.16);
  box-shadow: inset 0 0 0 1px rgba(185, 150, 255, 0.4);
}

.settings-toggle[aria-expanded="true"] .chevron {
  transform: rotate(180deg);
}

.composer-actions {
  display: flex;
  align-items: center;
  gap: var(--space-4);
  min-width: 0;
}

.composer-meta {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-width: 0;
  color: var(--text-subtle);
  font-size: var(--text-xs);
}

.kbd-hint {
  white-space: nowrap;
}

.char-count {
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

.char-count.is-near-limit {
  color: var(--warning);
}

.char-count.is-at-limit {
  color: var(--danger);
  font-weight: 600;
}

/* Weißer runder Senden-Button mit Pfeil nach oben */
.send-btn {
  position: relative;
  display: grid;
  place-items: center;
  width: 46px;
  height: 46px;
  flex: none;
  border: 0;
  border-radius: 50%;
  background: #fff;
  color: var(--text-on-light);
  box-shadow: 0 8px 24px -8px rgba(255, 255, 255, 0.45);
  cursor: pointer;
  transition: background var(--duration) var(--ease), color var(--duration) var(--ease),
    transform var(--duration-fast) var(--ease), box-shadow var(--duration) var(--ease);
}

.send-btn .icon {
  width: 22px;
  height: 22px;
  stroke-width: 2.2;
}

.send-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 10px 28px -6px rgba(255, 255, 255, 0.55);
}

.send-btn:active:not(:disabled) {
  transform: scale(0.93);
}

/* Leeres Eingabefeld: Senden-Button zurückhaltend */
.composer:has(textarea:placeholder-shown) .send-btn:not(:disabled) {
  background: var(--surface-4);
  color: var(--text-muted);
  box-shadow: none;
}

/* Laufende Antwort: Ladekreis statt Pfeil */
.send-btn:disabled {
  cursor: progress;
  background: var(--surface-3);
  color: var(--accent-text);
  box-shadow: none;
}

.send-btn:disabled .icon {
  opacity: 0;
}

.send-btn:disabled::after {
  content: "";
  position: absolute;
  width: 18px;
  height: 18px;
  border: 2px solid currentColor;
  border-right-color: transparent;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

/* Einstellungs-Popover im Stil des „Design System“-Panels */
.settings {
  position: absolute;
  bottom: calc(100% + var(--space-3));
  left: 0;
  z-index: 20;
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  width: min(400px, 100%);
  padding: var(--space-5);
  border-radius: var(--radius-xl);
  background: var(--glass-strong);
  box-shadow: var(--shadow-pop);
  -webkit-backdrop-filter: blur(20px);
  backdrop-filter: blur(20px);
  animation: aufklappen 180ms var(--ease);
}

.settings-head {
  display: flex;
  flex-direction: column;
  margin-bottom: var(--space-2);
  padding: 0 var(--space-1);
}

.settings-head strong {
  font-family: var(--font-display);
  font-size: var(--text-md);
  font-weight: 600;
}

.settings-head small {
  color: var(--text-subtle);
  font-size: var(--text-xs);
}

/* --------------------------------------------------------------------------
   5. Animationen
   -------------------------------------------------------------------------- */

@keyframes einblenden {
  from {
    opacity: 0;
    transform: translateY(6px);
  }
}

@keyframes aufklappen {
  from {
    opacity: 0;
    transform: translateY(6px) scale(0.98);
  }
}

@keyframes typing {
  0%,
  60%,
  100% {
    opacity: 0.35;
    transform: translateY(0);
  }
  30% {
    opacity: 1;
    transform: translateY(-4px);
  }
}

@keyframes pulse {
  50% {
    opacity: 0.4;
  }
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* --------------------------------------------------------------------------
   6. Responsives Verhalten
   -------------------------------------------------------------------------- */

/* Kleinere Desktops */
@media (max-width: 1279px) {
  .panel-alerts,
  .composer-wrap {
    padding-left: var(--space-6);
    padding-right: var(--space-6);
  }

  .chat {
    padding: var(--space-6);
  }
}

/* Tablet & Smartphone: Seitenleiste wird zur Kopfkarte */
@media (max-width: 1023px) {
  :root {
    --gap: 10px;
  }

  .app {
    display: flex;
    flex-direction: column;
  }

  .rail {
    display: flex;
    flex: none;
    justify-content: center;
    padding: 0;
  }

  .rail-brand {
    display: none;
  }

  .rail-pill {
    flex-direction: row;
    width: auto;
    max-width: 100%;
    padding: 0 var(--space-2);
  }

  .rail-group {
    flex-direction: row;
    padding: var(--space-1) var(--space-1);
  }

  .rail-group + .rail-group::before {
    width: 1px;
    height: 28px;
    margin: 0 var(--space-2) 0 0;
  }

  .rail-btn {
    width: 46px;
    height: 46px;
  }

  .rail-btn .icon {
    width: 23px;
    height: 23px;
  }

  /* Tooltip unter dem Icon */
  .rail-tip {
    top: calc(100% + 10px);
    left: 50%;
    transform: translate(-50%, -4px);
  }

  @media (hover: hover) {
    .rail-btn:hover .rail-tip {
      transform: translate(-50%, 0);
    }
  }

  .rail-btn:focus-visible .rail-tip {
    transform: translate(-50%, 0);
  }

  .main {
    flex: 1;
    border-radius: var(--radius-lg);
  }

  .topbar {
    min-height: 72px;
    margin: var(--space-2) var(--space-2) 0;
    padding: var(--space-3) var(--space-4) var(--space-3) var(--space-3);
  }

  .topbar-icon {
    width: 44px;
    height: 44px;
    border-radius: 14px;
  }

  .topbar-icon .icon {
    width: 22px;
    height: 22px;
  }

  .topbar-title h1 {
    font-size: var(--text-lg);
  }

  .panel-alerts {
    padding: var(--space-4) var(--space-5) 0;
  }

  .chat {
    padding: var(--space-5);
  }

  .composer-wrap {
    padding: 0 var(--space-4) var(--space-4);
  }
}

/* Smartphone */
@media (max-width: 640px) {
  :root {
    --gap: 6px;
    --text-2xl: 30px;
  }

  .rail-pill {
    width: 100%;
    justify-content: space-between;
    padding: 0 var(--space-1);
  }

  .rail-group {
    gap: 0;
    padding: 2px 0;
  }

  .rail-group + .rail-group::before {
    height: 24px;
    margin-right: var(--space-1);
  }

  .rail-btn {
    width: 42px;
    height: 42px;
  }

  .rail-btn .icon {
    width: 21px;
    height: 21px;
  }

  .rail-btn--new .icon {
    width: 24px;
    height: 24px;
  }

  .server-status {
    max-width: 180px;
  }

  .privacy-note {
    margin-top: var(--space-2);
    font-size: 11px;
  }

  /* Titelleiste kompakt: nur Status und Badges */
  .topbar {
    min-height: 0;
    margin: var(--space-2) var(--space-2) 0;
    padding: var(--space-2) var(--space-3);
  }

  .topbar-title {
    display: none;
  }

  .topbar-badges {
    justify-content: flex-start;
  }

  .panel-alerts {
    padding: var(--space-3) var(--space-3) 0;
  }

  .alert {
    flex-wrap: wrap;
    padding: var(--space-3);
  }

  .alert-body {
    flex-basis: calc(100% - 48px);
  }

  .escalation-contact,
  .connection-notice .btn {
    margin-left: 48px;
    align-self: flex-start;
  }

  .escalation-contact {
    max-width: none;
  }

  .chat {
    gap: var(--space-4);
    padding: var(--space-5) var(--space-3) var(--space-4);
  }

  .empty-state {
    padding: 0;
  }

  .empty-icon {
    width: 52px;
    height: 52px;
    margin-bottom: var(--space-4);
  }

  .empty-icon .icon {
    width: 24px;
    height: 24px;
  }

  .empty-state p {
    max-width: 40ch;
    font-size: var(--text-base);
  }

  .empty-state .example-label {
    margin: var(--space-6) 0 var(--space-2);
  }

  .example-grid {
    grid-template-columns: 1fr;
    gap: var(--space-2);
  }

  .example-card {
    padding: var(--space-3);
  }

  .example-icon {
    width: 36px;
    height: 36px;
  }

  .msg {
    gap: var(--space-2);
  }

  .avatar {
    width: 28px;
    height: 28px;
  }

  .avatar .icon {
    width: 16px;
    height: 16px;
  }

  .msg-body {
    max-width: calc(100% - 36px);
  }

  .msg--user .msg-body {
    max-width: 88%;
  }

  .bubble {
    padding: 11px 14px;
    font-size: 14.5px;
  }

  .composer-wrap {
    padding: 0 var(--space-2) calc(var(--space-2) + env(safe-area-inset-bottom));
  }

  .composer {
    border-radius: var(--radius-lg);
  }

  .composer textarea {
    min-height: 52px;
    padding: var(--space-4) var(--space-4) var(--space-1);
    font-size: 16px; /* verhindert Auto-Zoom auf iOS */
  }

  .composer-toolbar {
    padding: var(--space-1) var(--space-2) var(--space-3) var(--space-3);
  }

  .settings-toggle span {
    display: none;
  }

  .settings-toggle {
    padding: 0 var(--space-3);
  }

  .kbd-hint {
    display: none;
  }

  .send-btn {
    width: 42px;
    height: 42px;
  }

  .settings {
    width: 100%;
    padding: var(--space-4);
    border-radius: var(--radius-lg);
  }
}

/* Sehr geringe Höhe (z. B. Smartphone quer): Seite darf scrollen */
@media (max-height: 540px) {
  body {
    height: auto;
    min-height: 100dvh;
    overflow: auto;
  }

  .app {
    display: flex;
    flex-direction: column;
    height: auto;
  }

  .rail {
    flex: none;
  }

  .main {
    min-height: 480px;
  }
}

/* Weniger Transparenz-Effekte, wenn der Browser kein backdrop-filter kann */
@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
  .settings {
    background: var(--surface-2);
  }
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.001ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.001ms !important;
    scroll-behavior: auto !important;
  }

  .send-btn:disabled::after {
    animation: spin 1.6s linear infinite !important;
  }
}

@media (forced-colors: active) {
  .grad-text {
    color: CanvasText;
    background: none;
  }

  .chip.is-active,
  .settings-toggle[aria-expanded="true"] {
    outline: 2px solid Highlight;
  }
}
