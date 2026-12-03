/* ETRA Raccolta differenziata card – part of the etra_rifiuti integration.
 * type: custom:etra-rifiuti-card
 * entity: sensor.<...>_next_collection   (the "Prossima raccolta" sensor)
 * giorni: 2..7 (default 3), titolo: text, nascondi_vuoti: false
 * Icons: Material Design Icons (Apache 2.0), https://pictogrammers.com
 */
const ICONS = {"umido": "M20,10C22,13 17,22 15,22C13,22 13,21 12,21C11,21 11,22 9,22C7,22 2,13 4,10C6,7 9,7 11,8V5C5.38,8.07 4.11,3.78 4.11,3.78C4.11,3.78 6.77,0.19 11,5V3H13V8C15,7 18,7 20,10Z", "secco": "M9,3V4H4V6H5V19A2,2 0 0,0 7,21H17A2,2 0 0,0 19,19V6H20V4H15V3H9M9,8H11V17H9V8M13,8H15V17H13V8Z", "plastica": "M15 13.77A3 3 0 0 0 15 18.23V20A2 2 0 0 1 13 22H11A2 2 0 0 1 9 20V18.23A3 3 0 0 0 9 13.77V9A12.28 12.28 0 0 0 10.91 4H10V2H14V4H13.09A12.28 12.28 0 0 0 15 9Z", "carta": "M20 3H4C2.89 3 2 3.89 2 5V19C2 20.11 2.89 21 4 21H20C21.11 21 22 20.11 22 19V5C22 3.89 21.11 3 20 3M5 7H10V13H5V7M19 17H5V15H19V17M19 13H12V11H19V13M19 9H12V7H19V9Z", "vetro": "M10,22A1,1 0 0,1 9,21V11C9,9 10,7.25 11,7V2.5A0.5,0.5 0 0,1 11.5,2H12.5A0.5,0.5 0 0,1 13,2.5V7C14,7.25 15,9 15,11V21A1,1 0 0,1 14,22H10Z", "verde": "M17,8C8,10 5.9,16.17 3.82,21.34L5.71,22L6.66,19.7C7.14,19.87 7.64,20 8,20C19,20 22,3 22,3C21,5 14,5.25 9,6.25C4,7.25 2,11.5 2,13.5C2,15.5 3.75,17.25 3.75,17.25C7,8 17,8 17,8Z", "pannolini": "M13,2V10H21A8,8 0 0,0 13,2M19.32,15.89C20.37,14.54 21,12.84 21,11H6.44L5.5,9H2V11H4.22C4.22,11 6.11,15.07 6.34,15.42C5.24,16 4.5,17.17 4.5,18.5A3.5,3.5 0 0,0 8,22C9.76,22 11.22,20.7 11.46,19H13.54C13.78,20.7 15.24,22 17,22A3.5,3.5 0 0,0 20.5,18.5C20.5,17.46 20.04,16.53 19.32,15.89M8,20A1.5,1.5 0 0,1 6.5,18.5A1.5,1.5 0 0,1 8,17A1.5,1.5 0 0,1 9.5,18.5A1.5,1.5 0 0,1 8,20M17,20A1.5,1.5 0 0,1 15.5,18.5A1.5,1.5 0 0,1 17,17A1.5,1.5 0 0,1 18.5,18.5A1.5,1.5 0 0,1 17,20Z", "altro": "M21.82,15.42L19.32,19.75C18.83,20.61 17.92,21.06 17,21H15V23L12.5,18.5L15,14V16H17.82L15.6,12.15L19.93,9.65L21.73,12.77C22.25,13.54 22.32,14.57 21.82,15.42M9.21,3.06H14.21C15.19,3.06 16.04,3.63 16.45,4.45L17.45,6.19L19.18,5.19L16.54,9.6L11.39,9.69L13.12,8.69L11.71,6.24L9.5,10.09L5.16,7.59L6.96,4.47C7.37,3.64 8.22,3.06 9.21,3.06M5.05,19.76L2.55,15.43C2.06,14.58 2.13,13.56 2.64,12.79L3.64,11.06L1.91,10.06L7.05,10.14L9.7,14.56L7.97,13.56L6.56,16H11V21H7.4C6.47,21.07 5.55,20.61 5.05,19.76Z", "ok": "M12 2C6.5 2 2 6.5 2 12S6.5 22 12 22 22 17.5 22 12 17.5 2 12 2M12 20C7.59 20 4 16.41 4 12S7.59 4 12 4 20 7.59 20 12 16.41 20 12 20M16.59 7.58L10 14.17L7.41 11.59L6 13L10 17L18 9L16.59 7.58Z", "boh": "M6,1V3H5C3.89,3 3,3.9 3,5V19A2,2 0 0,0 5,21H19A2,2 0 0,0 21,19V5A2,2 0 0,0 19,3H18V1H16V3H8V1H6M5,8H19V19H5V8M12.19,9C11.32,9 10.62,9.2 10.08,9.59C9.56,10 9.3,10.57 9.31,11.36L9.32,11.39H11.25C11.26,11.09 11.35,10.86 11.53,10.7C11.71,10.55 11.93,10.47 12.19,10.47C12.5,10.47 12.76,10.57 12.94,10.75C13.12,10.94 13.2,11.2 13.2,11.5C13.2,11.82 13.13,12.09 12.97,12.32C12.83,12.55 12.62,12.75 12.36,12.91C11.85,13.25 11.5,13.55 11.31,13.82C11.11,14.08 11,14.5 11,15H13C13,14.69 13.04,14.44 13.13,14.26C13.22,14.08 13.39,13.9 13.64,13.74C14.09,13.5 14.46,13.21 14.75,12.81C15.04,12.41 15.19,12 15.19,11.5C15.19,10.74 14.92,10.13 14.38,9.68C13.85,9.23 13.12,9 12.19,9M11,16V18H13V16H11Z", "zona": "M12,2C15.31,2 18,4.66 18,7.95C18,12.41 12,19 12,19C12,19 6,12.41 6,7.95C6,4.66 8.69,2 12,2M12,6A2,2 0 0,0 10,8A2,2 0 0,0 12,10A2,2 0 0,0 14,8A2,2 0 0,0 12,6M20,19C20,21.21 16.42,23 12,23C7.58,23 4,21.21 4,19C4,17.71 5.22,16.56 7.11,15.83L7.75,16.74C6.67,17.19 6,17.81 6,18.5C6,19.88 8.69,21 12,21C15.31,21 18,19.88 18,18.5C18,17.81 17.33,17.19 16.25,16.74L16.89,15.83C18.78,16.56 20,17.71 20,19Z", "notte": "M17.75,4.09L15.22,6.03L16.13,9.09L13.5,7.28L10.87,9.09L11.78,6.03L9.25,4.09L12.44,4L13.5,1L14.56,4L17.75,4.09M21.25,11L19.61,12.25L20.2,14.23L18.5,13.06L16.8,14.23L17.39,12.25L15.75,11L17.81,10.95L18.5,9L19.19,10.95L21.25,11M18.97,15.95C19.8,15.87 20.69,17.05 20.16,17.8C19.84,18.25 19.5,18.67 19.08,19.07C15.17,23 8.84,23 4.94,19.07C1.03,15.17 1.03,8.83 4.94,4.93C5.34,4.53 5.76,4.17 6.21,3.85C6.96,3.32 8.14,4.21 8.06,5.04C7.79,7.9 8.75,10.87 10.95,13.06C13.14,15.26 16.1,16.22 18.97,15.95M17.33,17.97C14.5,17.81 11.7,16.64 9.53,14.5C7.36,12.31 6.2,9.5 6.04,6.68C3.23,9.82 3.34,14.64 6.35,17.66C9.37,20.67 14.19,20.78 17.33,17.97Z", "indumenti": "M16,21H8A1,1 0 0,1 7,20V12.07L5.7,13.07C5.31,13.46 4.68,13.46 4.29,13.07L1.46,10.29C1.07,9.9 1.07,9.27 1.46,8.88L7.34,3H9C9,4.1 10.34,5 12,5C13.66,5 15,4.1 15,3H16.66L22.54,8.88C22.93,9.27 22.93,9.9 22.54,10.29L19.71,13.12C19.32,13.5 18.69,13.5 18.3,13.12L17,12.12V20A1,1 0 0,1 16,21", "ingombranti": "M2,10.96C1.5,10.68 1.35,10.07 1.63,9.59L3.13,7C3.24,6.8 3.41,6.66 3.6,6.58L11.43,2.18C11.59,2.06 11.79,2 12,2C12.21,2 12.41,2.06 12.57,2.18L20.47,6.62C20.66,6.72 20.82,6.88 20.91,7.08L22.36,9.6C22.64,10.08 22.47,10.69 22,10.96L21,11.54V16.5C21,16.88 20.79,17.21 20.47,17.38L12.57,21.82C12.41,21.94 12.21,22 12,22C11.79,22 11.59,21.94 11.43,21.82L3.53,17.38C3.21,17.21 3,16.88 3,16.5V10.96C2.7,11.13 2.32,11.14 2,10.96M12,4.15V4.15L12,10.85V10.85L17.96,7.5L12,4.15M5,15.91L11,19.29V12.58L5,9.21V15.91M19,15.91V12.69L14,15.59C13.67,15.77 13.3,15.76 13,15.6V19.29L19,15.91M13.85,13.36L20.13,9.73L19.55,8.72L13.27,12.35L13.85,13.36Z"};

// Waste type -> icon, colour (prefix match on lowercase name). Colours follow
// the usual Italian bin colours; any unknown type falls back to "altro".
const TYPES = [
  ["umido", "umido", "#8d6e4f"],
  ["organico", "umido", "#8d6e4f"],
  ["secco", "secco", "#6f7780"],
  ["indifferenziat", "secco", "#6f7780"],
  ["plastica", "plastica", "#e0a800"],
  ["imballaggi", "plastica", "#e0a800"],
  ["carta", "carta", "#2f74c0"],
  ["vetro", "vetro", "#2e9a5a"],
  ["verde", "verde", "#6aa84f"],
  ["sfalci", "verde", "#6aa84f"],
  ["pannolini", "pannolini", "#9b6bbf"],
  ["pannoloni", "pannolini", "#9b6bbf"],
  ["indumenti", "indumenti", "#c0587e"],
  ["ingombranti", "ingombranti", "#a0522d"],
];
const typeOf = (name) => {
  const low = String(name).toLowerCase();
  const t = TYPES.find(([p]) => low.startsWith(p));
  return t ? { icon: t[1], color: t[2] } : { icon: "altro", color: "#5b7a8c" };
};

const svg = (name, size = 24) =>
  `<svg viewBox="0 0 24 24" width="${size}" height="${size}" aria-hidden="true"><path fill="currentColor" d="${ICONS[name]}"/></svg>`;

const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

const DAYS = ["domenica", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato"];
const MONTHS = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"];

function dayLabel(iso, i) {
  const d = new Date(iso + "T12:00:00");
  const sub = `${DAYS[d.getDay()]} ${d.getDate()} ${MONTHS[d.getMonth()]}`;
  if (i === 0) return { main: "Oggi", sub };
  if (i === 1) return { main: "Domani", sub };
  return { main: DAYS[d.getDay()].replace(/^./, (c) => c.toUpperCase()), sub: `${d.getDate()} ${MONTHS[d.getMonth()]}` };
}

class EtraRifiutiCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement("etra-rifiuti-card-editor");
  }

  static getStubConfig(hass) {
    const e = Object.keys(hass.states).find(
      (id) => id.startsWith("sensor.") && Array.isArray(hass.states[id].attributes.giorni)
    );
    return { entity: e || "", giorni: 3 };
  }

  setConfig(config) {
    if (!config.entity) throw new Error("Scegli il sensore 'Prossima raccolta' (entity)");
    const g = Number(config.giorni ?? 3);
    this._config = { ...config, giorni: Math.min(7, Math.max(2, isNaN(g) ? 3 : g)) };
    this._key = "";
    if (this._hass) this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  getCardSize() {
    return 1 + (this._config?.giorni ?? 3);
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6, rows: "auto" };
  }

  _render() {
    if (!this._config || !this._hass) return;
    const st = this._hass.states[this._config.entity];
    const key = JSON.stringify([st?.last_updated, st?.attributes, this._config, new Date().toDateString()]);
    if (key === this._key) return;
    this._key = key;
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });

    const title = this._config.titolo ?? "Raccolta differenziata";
    let body;
    if (!st || !Array.isArray(st.attributes.giorni)) {
      body = `<div class="warn">Sensore non trovato: ${esc(this._config.entity)}</div>`;
    } else {
      let days = st.attributes.giorni.slice(0, this._config.giorni).map((d, i) => ({ ...d, i }));
      if (this._config.nascondi_vuoti) {
        const full = days.filter((d) => d.rifiuti.length || !d.pubblicato);
        days = full.length ? full : days.slice(0, 1);
      }
      body = days.map((d) => this._row(d)).join("");
    }
    const zona = st?.attributes?.zona;
    this.shadowRoot.innerHTML = `
      <style>${STYLE}</style>
      <ha-card>
        ${this._config.titolo === "" ? "" : `
        <div class="head">
          <span class="logo">${svg("altro", 20)}</span>
          <span class="title">${esc(title)}</span>
          ${zona ? `<span class="zone">${svg("zona", 14)} Zona ${esc(zona)}</span>` : ""}
        </div>`}
        <div class="days">${body}</div>
      </ha-card>`;
  }

  _row(d) {
    const lab = dayLabel(d.data, d.i);
    let content;
    if (!d.pubblicato) {
      content = `<div class="none muted">${svg("boh", 20)}<span>Calendario non ancora pubblicato</span></div>`;
    } else if (!d.rifiuti.length) {
      content = `<div class="none">${svg("ok", 20)}<span>Nessun ritiro</span></div>`;
    } else {
      content = `<div class="items">${d.rifiuti
        .map((w) => {
          const t = typeOf(w);
          return `<div class="item"><span class="badge" style="--c:${t.color}">${svg(t.icon, 26)}</span><span class="name">${esc(w)}</span></div>`;
        })
        .join("")}</div>`;
    }
    const hint =
      d.i === 1 && d.rifiuti.length
        ? `<div class="hint">${svg("notte", 14)} da mettere fuori stasera</div>`
        : d.i === 0 && d.rifiuti.length
        ? `<div class="hint">ritiro di oggi</div>`
        : "";
    return `
      <div class="day ${d.i === 0 ? "today" : ""} ${d.i === 1 && d.rifiuti.length ? "tomorrow" : ""}">
        <div class="when"><div class="main">${esc(lab.main)}</div><div class="sub">${esc(lab.sub)}</div></div>
        <div class="what">${content}${hint}</div>
      </div>`;
  }
}

const STYLE = `
  :host { display: block; }
  ha-card { padding: 14px 14px 10px; overflow: hidden; }
  .head { display: flex; align-items: center; gap: 10px; margin: 0 2px 10px; }
  .logo { display: grid; place-items: center; width: 32px; height: 32px; border-radius: 10px;
          background: color-mix(in srgb, var(--primary-color) 15%, transparent); color: var(--primary-color); }
  .title { font-size: 1.05rem; font-weight: 600; flex: 1; color: var(--primary-text-color); }
  .zone { display: inline-flex; align-items: center; gap: 4px; font-size: .8rem; font-weight: 600;
          padding: 3px 9px; border-radius: 999px; color: var(--secondary-text-color);
          background: var(--secondary-background-color, rgba(127,127,127,.12)); }
  .days { display: flex; flex-direction: column; gap: 8px; }
  .day { display: grid; grid-template-columns: 92px 1fr; gap: 10px; align-items: center;
         padding: 10px 12px; border-radius: 14px; background: var(--secondary-background-color, rgba(127,127,127,.08)); }
  .day.tomorrow { background: color-mix(in srgb, var(--primary-color) 10%, var(--card-background-color, #fff));
                  box-shadow: inset 0 0 0 1.5px color-mix(in srgb, var(--primary-color) 45%, transparent); }
  .main { font-weight: 700; font-size: 1rem; color: var(--primary-text-color); }
  .sub { font-size: .8rem; color: var(--secondary-text-color); margin-top: 1px; }
  .items { display: flex; flex-wrap: wrap; gap: 8px 14px; }
  .item { display: flex; align-items: center; gap: 8px; min-width: 0; }
  .badge { display: grid; place-items: center; width: 40px; height: 40px; border-radius: 12px; flex: none;
           color: #fff; background: var(--c); box-shadow: 0 2px 6px color-mix(in srgb, var(--c) 40%, transparent); }
  .name { font-weight: 600; font-size: .95rem; color: var(--primary-text-color); line-height: 1.15; }
  .none { display: flex; align-items: center; gap: 8px; color: var(--secondary-text-color); font-size: .9rem; min-height: 40px; }
  .none svg { opacity: .7; }
  .muted { font-style: italic; }
  .hint { display: flex; align-items: center; gap: 5px; margin-top: 6px; font-size: .78rem; font-weight: 600;
          color: var(--primary-color); }
  .warn { padding: 12px; color: var(--error-color, #c00); }
  @media (max-width: 360px) { .day { grid-template-columns: 74px 1fr; } .name { font-size: .88rem; } }
`;

class EtraRifiutiCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = config;
    this._render();
  }
  set hass(hass) {
    this._hass = hass;
    this._render();
  }
  _render() {
    if (!this._hass || !this._config) return;
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.computeLabel = (s) =>
        ({ entity: "Sensore 'Prossima raccolta'", giorni: "Giorni da mostrare", titolo: "Titolo", nascondi_vuoti: "Nascondi i giorni senza ritiro" })[s.name];
      this._form.addEventListener("value-changed", (ev) => {
        this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: ev.detail.value }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.data = { giorni: 3, ...this._config };
    this._form.schema = [
      { name: "entity", required: true, selector: { entity: { filter: { integration: "etra_rifiuti", domain: "sensor", device_class: "date" } } } },
      { name: "giorni", selector: { number: { min: 2, max: 7, mode: "slider" } } },
      { name: "titolo", selector: { text: {} } },
      { name: "nascondi_vuoti", selector: { boolean: {} } },
    ];
  }
}

if (!customElements.get("etra-rifiuti-card")) {
  customElements.define("etra-rifiuti-card", EtraRifiutiCard);
  customElements.define("etra-rifiuti-card-editor", EtraRifiutiCardEditor);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "etra-rifiuti-card",
    name: "ETRA Raccolta differenziata",
    description: "Cosa ritirano nei prossimi giorni (2-7), con icona per ogni materiale.",
    preview: true,
  });
}
