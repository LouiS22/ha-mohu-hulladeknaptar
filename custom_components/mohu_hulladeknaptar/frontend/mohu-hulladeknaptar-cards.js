/**
 * MOHU Hulladéknaptár – kártyák a Home Assistanthoz.
 * Az ikonok a Material Design Icons készletből származnak (Apache 2.0, pictogrammers.com).
 */
(async () => {
  "use strict";

  // A Home Assistant induláskor lecseréli az elemregisztert. Ami előtte kerül be, azt később
  // nem találja, ezért a kártyák csak a felület saját elemének megjelenése után készülnek el.
  await customElements.whenDefined("home-assistant");

  const DOMAIN = "mohu_hulladeknaptar";
  const DOCS = "https://github.com/LouiS22/ha-mohu-hulladeknaptar";
  const ORDER = ["communal", "selective", "green", "bio", "other"];

  const TYPES = {
    communal: { color: "#5f6b76", icon: "M9,3V4H4V6H5V19A2,2 0 0,0 7,21H17A2,2 0 0,0 19,19V6H20V4H15V3H9M9,8H11V17H9V8M13,8H15V17H13V8Z" },
    selective: { color: "#e0a100", icon: "M21.82,15.42L19.32,19.75C18.83,20.61 17.92,21.06 17,21H15V23L12.5,18.5L15,14V16H17.82L15.6,12.15L19.93,9.65L21.73,12.77C22.25,13.54 22.32,14.57 21.82,15.42M9.21,3.06H14.21C15.19,3.06 16.04,3.63 16.45,4.45L17.45,6.19L19.18,5.19L16.54,9.6L11.39,9.69L13.12,8.69L11.71,6.24L9.5,10.09L5.16,7.59L6.96,4.47C7.37,3.64 8.22,3.06 9.21,3.06M5.05,19.76L2.55,15.43C2.06,14.58 2.13,13.56 2.64,12.79L3.64,11.06L1.91,10.06L7.05,10.14L9.7,14.56L7.97,13.56L6.56,16H11V21H7.4C6.47,21.07 5.55,20.61 5.05,19.76Z" },
    green: { color: "#4b9b3c", icon: "M17,8C8,10 5.9,16.17 3.82,21.34L5.71,22L6.66,19.7C7.14,19.87 7.64,20 8,20C19,20 22,3 22,3C21,5 14,5.25 9,6.25C4,7.25 2,11.5 2,13.5C2,15.5 3.75,17.25 3.75,17.25C7,8 17,8 17,8Z" },
    bio: { color: "#9a5b2e", icon: "M20,10C22,13 17,22 15,22C13,22 13,21 12,21C11,21 11,22 9,22C7,22 2,13 4,10C6,7 9,7 11,8V5C5.38,8.07 4.11,3.78 4.11,3.78C4.11,3.78 6.77,0.19 11,5V3H13V8C15,7 18,7 20,10Z" },
    other: { color: "#7a68b3", icon: "M20,8H19L17,8H15V14H2V17H3A3,3 0 0,0 6,20A3,3 0 0,0 9,17H15A3,3 0 0,0 18,20A3,3 0 0,0 21,17H23V12L20,8M6,18.5A1.5,1.5 0 0,1 4.5,17A1.5,1.5 0 0,1 6,15.5A1.5,1.5 0 0,1 7.5,17A1.5,1.5 0 0,1 6,18.5M18,18.5A1.5,1.5 0 0,1 16.5,17A1.5,1.5 0 0,1 18,15.5A1.5,1.5 0 0,1 19.5,17A1.5,1.5 0 0,1 18,18.5M17,12V9.5H19.5L21.46,12H17M18,7H14V13H3L1.57,8H1V6H13L14,5H18V7Z" },
  };
  const ICONS = {
    prev: "M15.41,16.58L10.83,12L15.41,7.41L14,6L8,12L14,18L15.41,16.58Z",
    next: "M8.59,16.58L13.17,12L8.59,7.41L10,6L16,12L10,18L8.59,16.58Z",
    check: "M21,7L9,19L3.5,13.5L4.91,12.09L9,16.17L19.59,5.59L21,7Z",
  };

  const TEXTS = {
    hu: {
      locale: "hu-HU",
      types: { communal: "Kommunális", selective: "Szelektív", green: "Kerti zöld", bio: "Konyhai", other: "Egyéb" },
      today: "Ma",
      tomorrow: "Holnap",
      dayAfter: "Holnapután",
      inDays: (n) => `${n} nap múlva`,
      daysAgo: (n) => `${n} napja volt`,
      putOut: "Kitettem",
      isOut: "Kitéve",
      undo: "Visszavonás",
      none: "Nincs kiírt szállítás",
      noneDay: "Ezen a napon nincs szállítás.",
      noneMonth: "Erre a hónapra még nincs kiírt szállítás.",
      until: (d) => `A MOHU naptára jelenleg eddig tart: ${d}`,
      prev: "Előző",
      next: "Következő",
      prevMonth: "Előző hónap",
      nextMonth: "Következő hónap",
      thisWeek: "Ezen a héten",
      nextWeek: "Jövő héten",
      weekOf: (from, to) => `${from} – ${to}`,
      more: (n) => `További ${n} szállítás`,
      less: "Kevesebb",
      filter: "Hulladékfajták szűrése",
      noFilter: "Minden hulladékfajta ki van kapcsolva.",
      noEntity: "Nincs beállított cím. Vedd fel a címedet a MOHU Hulladéknaptár integrációban.",
      unavailable: "A hulladéknaptár most nem érhető el.",
      names: {
        next: "Következő szállítás",
        calendar: "Hulladéknaptár",
        list: "Szállítások",
        bins: "Kukák",
        compact: "Hulladékszállítás",
      },
      editor: {
        entity: "Cím",
        title: "Kártya címe",
        types: "Megjelenített hulladékfajták",
        show_filter: "Szűrőgombok a kártyán",
        show_button: "„Kitettem” gomb",
        show_address: "Cím megjelenítése",
        max_items: "Egyszerre látható szállítások",
        language: "Nyelv",
        language_auto: "Az integráció szerint",
      },
    },
    en: {
      locale: "en-GB",
      types: { communal: "Mixed waste", selective: "Recycling", green: "Garden", bio: "Food waste", other: "Other" },
      today: "Today",
      tomorrow: "Tomorrow",
      dayAfter: "In 2 days",
      inDays: (n) => `In ${n} days`,
      daysAgo: (n) => (n === 1 ? "Yesterday" : `${n} days ago`),
      putOut: "It's out",
      isOut: "Put out",
      undo: "Undo",
      none: "No collection scheduled",
      noneDay: "No collection on this day.",
      noneMonth: "No collection scheduled for this month yet.",
      until: (d) => `The MOHU calendar currently ends on ${d}`,
      prev: "Previous",
      next: "Next",
      prevMonth: "Previous month",
      nextMonth: "Next month",
      thisWeek: "This week",
      nextWeek: "Next week",
      weekOf: (from, to) => `${from} – ${to}`,
      more: (n) => `${n} more`,
      less: "Show less",
      filter: "Filter waste types",
      noFilter: "All waste types are turned off.",
      noEntity: "No address set up. Add yours in the MOHU Waste Calendar integration.",
      unavailable: "The waste calendar is unavailable right now.",
      names: {
        next: "Next collection",
        calendar: "Waste calendar",
        list: "Collections",
        bins: "Bins",
        compact: "Waste collection",
      },
      editor: {
        entity: "Address",
        title: "Card title",
        types: "Waste types to show",
        show_filter: "Filter buttons on the card",
        show_button: "\"It's out\" button",
        show_address: "Show address",
        max_items: "Collections visible at once",
        language: "Language",
        language_auto: "Same as the integration",
      },
    },
  };

  // --- Segédfüggvények ---

  const esc = (value) =>
    String(value ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
  const cap = (value) => value.charAt(0).toUpperCase() + value.slice(1);
  const toDate = (iso) => {
    const [y, m, d] = iso.split("-").map(Number);
    return new Date(Date.UTC(y, m - 1, d));
  };
  const toIso = (date) => date.toISOString().slice(0, 10);
  const addDays = (iso, n) => {
    const date = toDate(iso);
    date.setUTCDate(date.getUTCDate() + n);
    return toIso(date);
  };
  const diffDays = (from, to) => Math.round((toDate(to) - toDate(from)) / 864e5);
  const monday = (iso) => addDays(iso, -((toDate(iso).getUTCDay() + 6) % 7));
  const format = (iso, t, options) =>
    new Intl.DateTimeFormat(t.locale, { timeZone: "UTC", ...options }).format(toDate(iso));
  const longDate = (iso, t) => format(iso, t, { month: "long", day: "numeric", weekday: "long" });
  const shortDate = (iso, t) => format(iso, t, { month: "short", day: "numeric" });

  const svg = (path, cls = "") =>
    `<svg class="i ${cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="${path}"/></svg>`;

  const bin = (type) => `
    <svg class="bin" viewBox="0 0 64 78" aria-hidden="true" style="--c:${TYPES[type].color}">
      <circle cx="19" cy="71" r="6" class="wheel"/><circle cx="45" cy="71" r="6" class="wheel"/>
      <path class="body" d="M10 21h44l-4.4 45.2a5 5 0 0 1-5 4.8H19.4a5 5 0 0 1-5-4.8z"/>
      <path class="shade" d="M10 21h44l-.7 7H10.7z"/>
      <rect class="lid" x="5" y="11" width="54" height="11" rx="4"/>
      <rect class="lid" x="24" y="5" width="16" height="8" rx="3"/>
      <circle cx="32" cy="47" r="14" class="badge"/>
      <svg x="22" y="37" width="20" height="20" viewBox="0 0 24 24"><path class="glyph" d="${TYPES[type].icon}"/></svg>
    </svg>`;

  const mainEntities = (hass) =>
    Object.keys(hass?.states ?? {}).filter(
      (id) => id.startsWith("sensor.") && hass.states[id].attributes.integration === DOMAIN,
    );

  /** Az integráció bármelyik entitásához a cím fő szenzora. */
  const mainEntityOf = (hass, entityId) => {
    const entry = hass.entities?.[entityId];
    if (entry?.platform !== DOMAIN) return undefined;
    return mainEntities(hass).find((id) => hass.entities[id]?.device_id === entry.device_id);
  };

  const todayIn = (hass) =>
    new Intl.DateTimeFormat("en-CA", {
      timeZone: hass?.config?.time_zone,
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
    }).format(new Date());

  const STYLE = `
    :host { display: block; height: 100%; }
    * { box-sizing: border-box; }
    ha-card {
      height: 100%; padding: 16px; overflow: hidden; container-type: inline-size;
      color: var(--primary-text-color); --muted: var(--secondary-text-color);
      --line: var(--divider-color, rgba(127,127,127,.25));
      --soft: color-mix(in srgb, var(--primary-text-color) 6%, transparent);
    }
    button { font: inherit; color: inherit; background: none; border: 0; padding: 0; cursor: pointer;
      -webkit-tap-highlight-color: transparent; }
    button:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
    button[disabled] { opacity: .3; cursor: default; }
    .i { width: 20px; height: 20px; fill: currentColor; flex: none; display: block; }
    .head { display: flex; align-items: center; gap: 8px; margin-bottom: 12px; min-height: 36px; }
    .head .titles { flex: 1; min-width: 0; }
    .title { font-size: 16px; font-weight: 500; line-height: 1.3; }
    .address { font-size: 12px; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .nav { width: 36px; height: 36px; border-radius: 50%; display: grid; place-items: center; flex: none; }
    .nav:not([disabled]):hover { background: var(--soft); }
    .msg { color: var(--muted); font-size: 14px; line-height: 1.45; padding: 8px 0; }
    .foot { color: var(--muted); font-size: 12px; margin-top: 12px; }

    .bin { display: block; width: 100%; height: auto; }
    .bin .body, .bin .lid { fill: var(--c); }
    .bin .shade { fill: #000; opacity: .18; }
    .bin .wheel { fill: #30363b; }
    .bin .badge { fill: #fff; }
    .bin .glyph { fill: var(--c); }

    .chips { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
    .chip { display: inline-flex; align-items: center; gap: 6px; min-height: 34px; padding: 0 12px 0 8px;
      border-radius: 17px; border: 1px solid var(--line); font-size: 13px; }
    .chip .dot { width: 18px; height: 18px; }
    .chip[aria-pressed="false"] { color: var(--muted); }
    .chip[aria-pressed="false"] .dot { background: transparent; color: var(--muted);
      box-shadow: inset 0 0 0 1.5px currentColor; }
    .dot { width: 24px; height: 24px; border-radius: 50%; display: inline-grid; place-items: center;
      background: var(--c); color: #fff; flex: none; }
    .dot .i { width: 62%; height: 62%; }

    .done { display: inline-flex; align-items: center; justify-content: center; gap: 8px; min-height: 44px;
      padding: 0 18px; border-radius: 22px; font-weight: 500; font-size: 14px;
      background: var(--primary-color); color: var(--text-primary-color, #fff); }
    .done.on { background: transparent; color: var(--success-color, #3a8a3a);
      box-shadow: inset 0 0 0 1.5px currentColor; }
    @media (prefers-reduced-motion: no-preference) {
      .hero.fresh .bins > * { animation: roll .35s ease-out both; }
      @keyframes roll { from { transform: translateX(14px); opacity: 0; } }
    }

    /* Következő szállítás */
    .hero { display: flex; align-items: center; gap: 16px; }
    .hero .bins { display: flex; gap: 6px; flex: none; }
    .hero .bins > * { width: 62px; }
    .hero .bins.many > * { width: 48px; }
    .hero .when { flex: 1; min-width: 0; }
    .hero .big { font-size: 28px; font-weight: 600; line-height: 1.15; letter-spacing: -.01em; }
    .hero .date { font-size: 14px; color: var(--muted); margin-top: 2px; }
    .hero .kinds { font-size: 14px; margin-top: 6px; line-height: 1.35; }
    .action { margin-top: 16px; }
    .action .done { width: 100%; }
    @container (max-width: 300px) {
      .hero { flex-direction: column; align-items: flex-start; gap: 12px; }
      .hero .big { font-size: 24px; }
    }

    /* Havi naptár */
    .grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 2px; }
    .wd { text-align: center; font-size: 12px; color: var(--muted); padding: 4px 0; }
    .day { height: 48px; border-radius: 10px; display: flex; flex-direction: column; align-items: center;
      padding-top: 5px; gap: 3px; font-size: 14px; font-variant-numeric: tabular-nums; width: 100%; }
    .day.past { color: var(--muted); }
    .day.past .pips { opacity: .5; }
    .day.has { background: var(--soft); }
    .day.today .num { background: var(--primary-color); color: var(--text-primary-color, #fff); }
    .day.sel { box-shadow: inset 0 0 0 2px var(--primary-color); }
    .num { min-width: 22px; height: 22px; border-radius: 11px; display: grid; place-items: center; }
    .pips { display: flex; gap: 2px; }
    .pips .dot { width: 14px; height: 14px; }
    .month-name { flex: 1; text-align: center; font-weight: 500; font-size: 15px; }
    .month-nav { display: flex; align-items: center; margin-bottom: 4px; }
    .detail { margin-top: 12px; padding-top: 12px; border-top: 1px solid var(--line); min-height: 58px; }
    .detail .d { font-weight: 500; font-size: 14px; }
    .detail .rel { color: var(--muted); font-weight: 400; }
    .tags { display: flex; flex-wrap: wrap; gap: 6px 14px; margin-top: 6px; font-size: 14px; }
    .tag { display: inline-flex; align-items: center; gap: 6px; }
    .tag .dot { width: 18px; height: 18px; }

    /* Lista */
    .group { font-size: 12px; color: var(--muted); margin: 14px 0 2px; }
    .group:first-child { margin-top: 0; }
    .row { display: flex; align-items: center; gap: 12px; padding: 9px 0; border-bottom: 1px solid var(--line); }
    .row:last-child { border-bottom: 0; }
    .leaf { width: 44px; text-align: center; flex: none; line-height: 1.1; }
    .leaf b { display: block; font-size: 20px; font-weight: 600; font-variant-numeric: tabular-nums; }
    .leaf span { font-size: 12px; color: var(--muted); }
    .row .mid { flex: 1; min-width: 0; }
    .row .tags { margin-top: 0; }
    .row .in { font-size: 13px; color: var(--muted); text-align: right; flex: none; }
    .row.soon .in { color: var(--primary-text-color); font-weight: 600; }
    .more { min-height: 40px; width: 100%; color: var(--primary-color); font-size: 14px; font-weight: 500; }

    /* Kukasor */
    .shelf { display: grid; grid-template-columns: repeat(auto-fit, minmax(64px, 1fr)); gap: 8px; }
    .slot { display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 10px 4px 8px;
      border-radius: 12px; min-width: 0; }
    .slot:hover { background: var(--soft); }
    .slot[aria-expanded="true"] { background: var(--soft); box-shadow: inset 0 0 0 2px var(--primary-color); }
    .slot .bin { width: 46px; }
    .slot.idle .bin { opacity: .35; }
    .slot .n { font-size: 15px; font-weight: 600; margin-top: 6px; line-height: 1.2; text-align: center; }
    .slot .k { font-size: 12px; color: var(--muted); text-align: center; line-height: 1.25; overflow-wrap: anywhere; }
    .dates { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
    .dates span { background: var(--soft); border-radius: 8px; padding: 5px 9px; font-size: 13px; }

    /* Egysoros */
    ha-card.compact { padding: 10px 12px; display: flex; align-items: center; gap: 12px; min-height: 56px; }
    .compact .stack { display: flex; }
    .compact .stack .dot { width: 34px; height: 34px; }
    .compact .stack .dot + .dot { margin-left: -10px; box-shadow: 0 0 0 2px var(--card-background-color, #fff); }
    .compact .txt { flex: 1; min-width: 0; }
    .compact .l1 { font-weight: 500; font-size: 15px; line-height: 1.3; }
    .compact .l2 { font-size: 13px; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .compact .round { width: 44px; height: 44px; border-radius: 50%; display: grid; place-items: center; flex: none;
      box-shadow: inset 0 0 0 1.5px var(--line); color: var(--muted); }
    .compact .round.on { background: var(--success-color, #3a8a3a); color: #fff; box-shadow: none; }
  `;

  // --- Közös alap ---

  class MohuCard extends HTMLElement {
    static kind = "next";
    static filterDefault = false;

    static getConfigElement() {
      const editor = document.createElement("mohu-hulladeknaptar-editor");
      editor.kind = this.kind;
      return editor;
    }

    static getStubConfig(hass) {
      const [entity] = mainEntities(hass);
      return entity ? { entity } : {};
    }

    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this._off = new Set();
      this.shadowRoot.addEventListener("click", (event) => {
        const target = event.composedPath().find((node) => node.dataset?.act);
        if (!target || target.disabled) return;
        this._act(target.dataset.act, target.dataset.arg);
      });
    }

    setConfig(config) {
      if (!config) throw new Error("Hiányzó beállítás / Missing configuration");
      if (config.types !== undefined && !Array.isArray(config.types)) {
        throw new Error("types: lista kell legyen / must be a list");
      }
      this._config = config;
      this._off.clear();
      this._draw();
    }

    set hass(hass) {
      const before = this._hass;
      this._hass = hass;
      const id = this._entityId;
      if (
        !before ||
        before.states[id] !== hass.states[id] ||
        this._drawnFor !== id ||
        this._drawnDay !== todayIn(hass)
      ) {
        this._draw();
      }
    }

    connectedCallback() {
      this._timer = setInterval(() => {
        if (this._hass && this._drawnDay !== todayIn(this._hass)) this._draw();
      }, 60000);
      this._draw();
    }

    disconnectedCallback() {
      clearInterval(this._timer);
    }

    getCardSize() {
      return 3;
    }

    getGridOptions() {
      return { columns: 12, min_columns: 6, rows: "auto" };
    }

    get _entityId() {
      return this._config?.entity || mainEntities(this._hass)[0];
    }

    get _state() {
      return this._hass?.states[this._entityId];
    }

    get _t() {
      const wanted = this._config?.language || this._state?.attributes.language;
      return TEXTS[wanted] ?? TEXTS.hu;
    }

    /** A címen elérhető fajták közül azok, amelyeket a kártya beállítása enged. */
    get _types() {
      const available = this._state?.attributes.available_types ?? [];
      const wanted = this._config.types;
      return ORDER.filter((k) => available.includes(k) && (!wanted || wanted.includes(k)));
    }

    /** Szállítások az éppen bekapcsolt fajtákkal. */
    _pickups(all = false) {
      const shown = this._types.filter((k) => all || !this._off.has(k));
      return (this._state?.attributes.pickups ?? [])
        .map((p) => ({ date: p.date, types: shown.filter((k) => p.types.includes(k)) }))
        .filter((p) => p.types.length);
    }

    _upcoming(all = false) {
      return this._pickups(all).filter((p) => p.date >= this._today);
    }

    _relative(iso) {
      const t = this._t;
      const n = diffDays(this._today, iso);
      if (n < 0) return t.daysAgo(-n);
      return [t.today, t.tomorrow, t.dayAfter][n] ?? t.inDays(n);
    }

    _names(types) {
      const names = types.map((k) => this._t.types[k]);
      return names.map((name, i) => (i ? name.toLowerCase() : name)).join(", ");
    }

    _dot(type) {
      return `<span class="dot" style="--c:${TYPES[type].color}">${svg(TYPES[type].icon)}</span>`;
    }

    _tags(types) {
      return `<div class="tags">${types
        .map((k) => `<span class="tag">${this._dot(k)}${esc(this._t.types[k])}</span>`)
        .join("")}</div>`;
    }

    _head(extra = "") {
      const title = this._config.title ?? this._t.names[this.constructor.kind];
      const address = this._config.show_address ? this._state.attributes.address : "";
      if (!title && !address && !extra) return "";
      return `<div class="head"><div class="titles">
        ${title ? `<div class="title">${esc(title)}</div>` : ""}
        ${address ? `<div class="address">${esc(address)}</div>` : ""}
      </div>${extra}</div>`;
    }

    _filter() {
      const types = this._types;
      if (!(this._config.show_filter ?? this.constructor.filterDefault) || types.length < 2) return "";
      return `<div class="chips" role="group" aria-label="${esc(this._t.filter)}">${types
        .map(
          (k) => `<button class="chip" data-act="filter" data-arg="${k}" aria-pressed="${!this._off.has(k)}">
            ${this._dot(k)}${esc(this._t.types[k])}</button>`,
        )
        .join("")}</div>`;
    }

    _empty() {
      const allOff = this._types.length && this._types.every((k) => this._off.has(k));
      return `<div class="msg">${esc(allOff ? this._t.noFilter : this._t.none)}</div>`;
    }

    _isOut(iso) {
      return (this._state.attributes.marked_dates ?? []).includes(iso);
    }

    _canMark(iso) {
      const { target_date: target, switch_entity: entity } = this._state.attributes;
      return (this._config.show_button ?? true) && !!entity && target === iso;
    }

    _act(action, arg) {
      if (action === "filter") {
        if (!this._off.delete(arg)) this._off.add(arg);
      } else if (action === "mark") {
        const { switch_entity: entity, target_date: target } = this._state.attributes;
        this._hass.callService("switch", this._isOut(target) ? "turn_off" : "turn_on", {
          entity_id: entity,
        });
        return;
      } else {
        this._local(action, arg);
      }
      this._draw();
    }

    _local() {}

    _draw() {
      if (!this._config || !this._hass || !this.isConnected) return;
      this._today = todayIn(this._hass);
      this._drawnDay = this._today;
      this._drawnFor = this._entityId;
      const state = this._state;
      let body;
      let cls = "";
      if (!state) body = `<div class="msg">${esc(this._t.noEntity)}</div>`;
      else if (state.state === "unavailable" || !state.attributes.pickups)
        body = `<div class="msg">${esc(this._t.unavailable)}</div>`;
      else {
        body = this._body();
        cls = this.constructor.kind;
      }
      // Az újrarajzolás után a fókusz ugyanazon a gombon marad.
      const focus = this.shadowRoot.activeElement?.dataset;
      const key = focus?.act && `[data-act="${focus.act}"]${focus.arg ? `[data-arg="${focus.arg}"]` : ""}`;
      this.shadowRoot.innerHTML = `<style>${STYLE}</style><ha-card class="${cls}">${body}</ha-card>`;
      if (key) this.shadowRoot.querySelector(key)?.focus({ preventScroll: true });
    }
  }

  // --- 1. Következő szállítás ---

  class MohuNextCard extends MohuCard {
    static kind = "next";

    _local(action, arg) {
      if (action === "step") {
        this._index = (this._index ?? 0) + Number(arg);
        this._fresh = true;
      }
    }

    _body() {
      const t = this._t;
      let list = this._upcoming();
      // A mai szállítás a beállított reggeli időpont után már nem aktuális.
      const target = this._state.attributes.target_date;
      const later = list.filter((p) => !target || p.date >= target);
      if (later.length) list = later;
      if (!list.length) return this._head() + this._filter() + this._empty();
      const index = Math.min(Math.max(this._index ?? 0, 0), list.length - 1);
      this._index = index;
      const item = list[index];
      const fresh = this._fresh ? "fresh" : "";
      this._fresh = false;
      const nav = `
        <button class="nav" data-act="step" data-arg="-1" aria-label="${esc(t.prev)}" ${index ? "" : "disabled"}>${svg(ICONS.prev)}</button>
        <button class="nav" data-act="step" data-arg="1" aria-label="${esc(t.next)}" ${index < list.length - 1 ? "" : "disabled"}>${svg(ICONS.next)}</button>`;
      const out = this._isOut(item.date);
      const button = this._canMark(item.date)
        ? `<div class="action"><button class="done ${out ? "on" : ""}" data-act="mark" aria-pressed="${out}"
            title="${esc(out ? t.undo : t.putOut)}">${svg(ICONS.check)}${esc(out ? t.isOut : t.putOut)}</button></div>`
        : "";
      return `${this._head(nav)}${this._filter()}
        <div class="hero ${fresh}" aria-live="polite">
          <div class="bins ${item.types.length > 1 ? "many" : ""}">${item.types.map((k) => `<div>${bin(k)}</div>`).join("")}</div>
          <div class="when">
            <div class="big">${esc(this._relative(item.date))}</div>
            <div class="date">${esc(cap(longDate(item.date, t)))}</div>
            <div class="kinds">${esc(this._names(item.types))}</div>
          </div>
        </div>${button}`;
    }
  }

  // --- 2. Havi naptár ---

  class MohuCalendarCard extends MohuCard {
    static kind = "calendar";
    static filterDefault = true;

    getCardSize() {
      return 8;
    }

    _local(action, arg) {
      if (action === "month") {
        const [y, m] = this._month.split("-").map(Number);
        this._month = toIso(new Date(Date.UTC(y, m - 1 + Number(arg), 1))).slice(0, 7);
        this._selected = undefined;
      } else if (action === "day") {
        this._selected = arg;
      }
    }

    _body() {
      const t = this._t;
      const pickups = this._pickups();
      const byDate = new Map(pickups.map((p) => [p.date, p.types]));
      const everything = this._pickups(true);
      this._month ??= this._today.slice(0, 7);
      const month = this._month;
      const first = `${month}-01`;
      const last = everything.at(-1)?.date ?? this._today;
      const min = [everything[0]?.date ?? this._today, this._today].sort()[0].slice(0, 7);
      const max = [last, this._today].sort()[1].slice(0, 7);

      let selected = this._selected;
      if (!selected) {
        const next = pickups.find((p) => p.date >= this._today && p.date.startsWith(month));
        selected = next?.date ?? (this._today.startsWith(month) ? this._today : undefined);
      }

      const start = monday(first);
      const weekdays = Array.from({ length: 7 }, (_, i) => {
        const day = addDays(start, i);
        return `<div class="wd" title="${esc(format(day, t, { weekday: "long" }))}">${esc(format(day, t, { weekday: "short" }))}</div>`;
      }).join("");
      let cells = "<div></div>".repeat(diffDays(start, first));
      for (let day = first; day.startsWith(month); day = addDays(day, 1)) {
        const types = byDate.get(day) ?? [];
        const cls = [
          "day",
          types.length && "has",
          day < this._today && "past",
          day === this._today && "today",
          day === selected && "sel",
        ].filter(Boolean).join(" ");
        const label = `${longDate(day, t)}${types.length ? `: ${this._names(types)}` : ""}`;
        cells += `<button class="${cls}" data-act="day" data-arg="${day}" aria-label="${esc(label)}" aria-pressed="${day === selected}">
          <span class="num">${Number(day.slice(8))}</span>
          <span class="pips">${types.map((k) => this._dot(k)).join("")}</span></button>`;
      }

      const types = selected ? byDate.get(selected) : undefined;
      const detail = selected
        ? `<div class="d">${esc(cap(longDate(selected, t)))} <span class="rel">· ${esc(this._relative(selected))}</span></div>
           ${types ? this._tags(types) : `<div class="tags">${esc(t.noneDay)}</div>`}`
        : `<div class="tags">${esc(t.noneMonth)}</div>`;

      return `${this._head()}${this._filter()}
        <div class="month-nav">
          <button class="nav" data-act="month" data-arg="-1" aria-label="${esc(t.prevMonth)}" ${month > min ? "" : "disabled"}>${svg(ICONS.prev)}</button>
          <div class="month-name" aria-live="polite">${esc(cap(format(first, t, { year: "numeric", month: "long" })))}</div>
          <button class="nav" data-act="month" data-arg="1" aria-label="${esc(t.nextMonth)}" ${month < max ? "" : "disabled"}>${svg(ICONS.next)}</button>
        </div>
        <div class="grid">${weekdays}${cells}</div>
        <div class="detail" aria-live="polite">${detail}</div>
        ${everything.length ? `<div class="foot">${esc(t.until(format(last, t, { month: "long", day: "numeric" })))}</div>` : ""}`;
    }
  }

  // --- 3. Lista ---

  class MohuListCard extends MohuCard {
    static kind = "list";
    static filterDefault = true;

    getCardSize() {
      return 5;
    }

    _local(action) {
      if (action === "more") this._open = !this._open;
    }

    _body() {
      const t = this._t;
      const list = this._upcoming();
      if (!list.length) return this._head() + this._filter() + this._empty();
      const max = Math.max(1, Number(this._config.max_items) || 5);
      const shown = this._open ? list : list.slice(0, max);
      const thisWeek = monday(this._today);
      let week;
      let rows = "";
      for (const item of shown) {
        const start = monday(item.date);
        if (start !== week) {
          week = start;
          const n = diffDays(thisWeek, start) / 7;
          rows += `<div class="group">${esc([t.thisWeek, t.nextWeek][n] ?? t.weekOf(cap(shortDate(start, t)), shortDate(addDays(start, 6), t)))}</div>`;
        }
        const soon = diffDays(this._today, item.date) <= 1;
        rows += `<div class="row ${soon ? "soon" : ""}">
          <div class="leaf"><b>${Number(item.date.slice(8))}</b><span>${esc(format(item.date, t, { weekday: "short" }))}</span></div>
          <div class="mid">${this._tags(item.types)}</div>
          <div class="in">${esc(this._relative(item.date))}</div></div>`;
      }
      const rest = list.length - max;
      const more =
        rest > 0
          ? `<button class="more" data-act="more" aria-expanded="${!!this._open}">${esc(this._open ? t.less : t.more(rest))}</button>`
          : "";
      return `${this._head()}${this._filter()}<div>${rows}</div>${more}`;
    }
  }

  // --- 4. Kukasor ---

  class MohuBinsCard extends MohuCard {
    static kind = "bins";

    _local(action, arg) {
      if (action === "open") this._openType = this._openType === arg ? undefined : arg;
    }

    _body() {
      const t = this._t;
      const upcoming = this._upcoming();
      const types = this._types.filter((k) => !this._off.has(k));
      if (!types.length) return this._head() + this._filter() + this._empty();
      const dates = Object.fromEntries(
        types.map((k) => [k, upcoming.filter((p) => p.types.includes(k)).map((p) => p.date)]),
      );
      const open = types.includes(this._openType) ? this._openType : undefined;
      const slots = types
        .map((k) => {
          const next = dates[k][0];
          return `<button class="slot ${next ? "" : "idle"}" data-act="open" data-arg="${k}" aria-expanded="${k === open}">
            ${bin(k)}<span class="n">${esc(next ? this._relative(next) : "–")}</span>
            <span class="k">${esc(t.types[k])}</span></button>`;
        })
        .join("");
      const detail = open
        ? `<div class="detail"><div class="d">${esc(t.types[open])}</div>${
            dates[open].length
              ? `<div class="dates">${dates[open]
                  .map((d) => `<span>${esc(format(d, t, { month: "short", day: "numeric", weekday: "short" }))}</span>`)
                  .join("")}</div>`
              : `<div class="tags">${esc(t.none)}</div>`
          }</div>`
        : "";
      return `${this._head()}${this._filter()}<div class="shelf">${slots}</div>${detail}`;
    }
  }

  // --- 5. Egysoros ---

  class MohuCompactCard extends MohuCard {
    static kind = "compact";

    getCardSize() {
      return 1;
    }

    _body() {
      const t = this._t;
      const target = this._state.attributes.target_date;
      const list = this._upcoming();
      const item = list.find((p) => !target || p.date >= target) ?? list[0];
      if (!item) return this._empty();
      const out = this._isOut(item.date);
      const button = this._canMark(item.date)
        ? `<button class="round ${out ? "on" : ""}" data-act="mark" aria-pressed="${out}" aria-label="${esc(t.putOut)}"
            title="${esc(out ? t.undo : t.putOut)}">${svg(ICONS.check)}</button>`
        : "";
      return `<div class="stack">${item.types.map((k) => this._dot(k)).join("")}</div>
        <div class="txt"><div class="l1">${esc(this._relative(item.date))} · ${esc(shortDate(item.date, t))}</div>
        <div class="l2">${esc(this._names(item.types))}</div></div>${button}`;
    }
  }

  // --- Vizuális szerkesztő ---

  class MohuEditor extends HTMLElement {
    setConfig(config) {
      this._config = config;
      this._draw();
    }

    set hass(hass) {
      this._hass = hass;
      this._draw();
    }

    _draw() {
      if (!this._hass || !this._config) return;
      const entities = mainEntities(this._hass);
      const entity = this._config.entity || entities[0];
      const attributes = this._hass.states[entity]?.attributes ?? {};
      const t = TEXTS[this._config.language || attributes.language] ?? TEXTS.hu;
      const available = ORDER.filter((k) => (attributes.available_types ?? []).includes(k));
      const has = (...kinds) => kinds.includes(this.kind);

      const schema = [
        {
          name: "entity",
          required: true,
          selector: {
            select: {
              mode: "dropdown",
              options: entities.map((id) => ({
                value: id,
                label: this._hass.states[id].attributes.address || id,
              })),
            },
          },
        },
        {
          name: "types",
          selector: {
            select: {
              multiple: true,
              mode: "list",
              options: available.map((k) => ({ value: k, label: t.types[k] })),
            },
          },
        },
        !has("compact") && { name: "title", selector: { text: {} } },
        has("list") && { name: "max_items", selector: { number: { min: 1, max: 20, mode: "box" } } },
        !has("compact") && { name: "show_filter", selector: { boolean: {} } },
        !has("compact") && { name: "show_address", selector: { boolean: {} } },
        has("next", "compact") && { name: "show_button", selector: { boolean: {} } },
        {
          name: "language",
          selector: {
            select: {
              mode: "dropdown",
              options: [
                { value: "auto", label: t.editor.language_auto },
                { value: "hu", label: "Magyar" },
                { value: "en", label: "English" },
              ],
            },
          },
        },
      ].filter(Boolean);

      if (!this._form) {
        this._form = document.createElement("ha-form");
        this._form.addEventListener("value-changed", (event) => this._changed(event));
        this.append(this._form);
      }
      this._available = available;
      this._form.hass = this._hass;
      this._form.computeLabel = (field) => t.editor[field.name];
      this._form.schema = schema;
      this._form.data = {
        show_filter: has("calendar", "list"),
        show_address: false,
        show_button: true,
        max_items: 5,
        title: t.names[this.kind],
        ...this._config,
        entity,
        types: this._config.types ?? available,
        language: this._config.language ?? "auto",
      };
      this._defaultTitle = t.names[this.kind];
    }

    _changed(event) {
      event.stopPropagation();
      const config = { ...this._config, ...event.detail.value };
      if (config.language === "auto") delete config.language;
      if (config.title === this._defaultTitle) delete config.title;
      // Ha minden fajta be van jelölve, a később megjelenők is látszódjanak.
      if (this._available.every((k) => config.types?.includes(k))) delete config.types;
      if (config.show_filter === ["calendar", "list"].includes(this.kind)) delete config.show_filter;
      if (config.show_address === false) delete config.show_address;
      if (config.show_button === true) delete config.show_button;
      if (config.max_items === 5) delete config.max_items;
      this._config = config;
      this.dispatchEvent(
        new CustomEvent("config-changed", { detail: { config }, bubbles: true, composed: true }),
      );
      this._draw();
    }
  }

  // --- Regisztráció ---

  const define = (tag, cls) => customElements.get(tag) || customElements.define(tag, cls);
  define("mohu-hulladeknaptar-editor", MohuEditor);

  window.customCards = window.customCards || [];
  [
    ["mohu-kovetkezo-card", MohuNextCard, "MOHU – Következő szállítás", "A soron következő szállítás kukákkal, lapozható, „Kitettem” gombbal."],
    ["mohu-naptar-card", MohuCalendarCard, "MOHU – Havi naptár", "Lapozható havi nézet, a napokra koppintva a részletekkel."],
    ["mohu-lista-card", MohuListCard, "MOHU – Szállítások listája", "A közelgő szállítások hetekre bontva."],
    ["mohu-kukasor-card", MohuBinsCard, "MOHU – Kukasor", "Fajtánként egy kuka a hátralévő napokkal, koppintásra a további időpontok."],
    ["mohu-egysoros-card", MohuCompactCard, "MOHU – Egysoros", "Helytakarékos sor a következő szállítással."],
  ].forEach(([type, cls, name, description]) => {
    define(type, cls);
    if (!window.customCards.some((card) => card.type === type)) {
      window.customCards.push({
        type,
        name,
        description,
        preview: true,
        documentationURL: DOCS,
        getEntitySuggestion: (hass, entityId) => {
          const entity = mainEntityOf(hass, entityId);
          return entity ? { config: { type: `custom:${type}`, entity } } : null;
        },
      });
    }
  });
})();
