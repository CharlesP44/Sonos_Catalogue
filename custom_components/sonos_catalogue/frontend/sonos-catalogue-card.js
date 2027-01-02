import { compteDe, expliquer, logo, nombre, parler, reglages, tr, enceintesPermises, sansEnceinte, separerComptes } from "./sonos-catalogue-i18n.js";
/* Sonos Catalogue : tes services Sonos dans Home Assistant */
const CLE = "sonos-catalogue-enceintes";
const CLE_SERVICE = "sonos-catalogue-service";
const CHEMINS = {
  lire: "M8 5v14l11-7z",
  retour: "M20 11H7.8l5.6-5.6L12 4l-8 8 8 8 1.4-1.4L7.8 13H20z",
  loupe: "M15.5 14h-.8l-.3-.3a6.5 6.5 0 1 0-.7.7l.3.3v.8l5 5 1.5-1.5zm-6 0a4.5 4.5 0 1 1 0-9 4.5 4.5 0 0 1 0 9z",
  croix: "M19 6.4 17.6 5 12 10.6 6.4 5 5 6.4 10.6 12 5 17.6 6.4 19 12 13.4 17.6 19 19 17.6 13.4 12z",
  melange: "M10.6 9.2 5.4 4 4 5.4l5.2 5.2zM14.5 4l2 2L4 18.6 5.4 20 18 7.5l2 2V4zm.3 9.4-1.4 1.4 3.1 3.1-2 2.1H20v-5.5l-2 2z",
  plus: "M12 8a2 2 0 1 0 0-4 2 2 0 0 0 0 4zm0 2a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm0 6a2 2 0 1 0 0 4 2 2 0 0 0 0-4z",
  note: "M12 3v10.6A4 4 0 1 0 14 17V7h4V3z",
  coche: "M9 16.2 4.8 12l-1.4 1.4L9 19 21 7l-1.4-1.4z",
};

const el = (balise, props = {}, ...enfants) => {
  const n = document.createElement(balise);
  for (const [k, v] of Object.entries(props)) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
    else if (k === "class") n.className = v;
    else n.setAttribute(k, v === true ? "" : v);
  }
  n.append(...enfants.flat().filter((e) => e !== null && e !== undefined && e !== false));
  return n;
};
const icone = (nom) => {
  const ns = "http://www.w3.org/2000/svg";
  const s = document.createElementNS(ns, "svg");
  s.setAttribute("viewBox", "0 0 24 24");
  s.setAttribute("aria-hidden", "true");
  const p = document.createElementNS(ns, "path");
  p.setAttribute("d", CHEMINS[nom]);
  s.append(p);
  return s;
};
const duree = (s) => (s ? `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}` : "");

const STYLE = `
:host{display:block}
[hidden]{display:none!important}
ha-card{display:block;padding:16px;overflow:hidden;color:var(--primary-text-color);position:relative}
button,input{font:inherit;color:inherit}
button{background:none;border:0;padding:0;margin:0;cursor:pointer;text-align:left;touch-action:manipulation;-webkit-tap-highlight-color:transparent}
button:focus-visible,input:focus-visible{outline:2px solid var(--primary-color);outline-offset:2px}
svg{width:24px;height:24px;fill:currentColor;flex:none;display:block}
.pieces{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px}
.piece{display:flex;align-items:center;gap:6px;min-height:44px;padding:0 16px;border-radius:22px;background:var(--secondary-background-color);font-weight:500}
.piece svg{width:18px;height:18px}
.piece[aria-pressed=true]{background:var(--primary-color);color:var(--text-primary-color,#fff)}
.onglets{display:flex;gap:4px;margin-bottom:12px;border-bottom:1px solid var(--divider-color)}
.onglets:empty{display:none}
.logo{width:24px;height:24px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 1px rgba(128,128,128,.35)}
.onglet{display:flex;align-items:center;gap:8px;min-height:44px;padding:0 14px;font-weight:500;color:var(--secondary-text-color);border-bottom:3px solid transparent;margin-bottom:-1px}
.onglet[aria-selected=true]{color:var(--primary-text-color);border-color:var(--primary-color)}
.recherche{display:flex;align-items:center;gap:8px;height:48px;padding:0 4px 0 14px;border-radius:24px;background:var(--secondary-background-color)}
.recherche input{flex:1;min-width:0;height:100%;border:0;background:none;outline:none;font-size:16px}
.recherche input::-webkit-search-cancel-button{display:none}
.recherche svg{color:var(--secondary-text-color)}
.rond{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;flex:none}
.titre-rangee{display:flex;align-items:center;justify-content:space-between;margin:20px 0 8px;min-height:32px}
h3{margin:0;font-size:18px;font-weight:600}
.lien{color:var(--primary-color);min-height:44px;padding:0 8px;font-weight:500}
.rail{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x proximity;margin:0 -16px;padding:0 16px 4px;scrollbar-width:none}
.rail::-webkit-scrollbar{display:none}
.rail .tuile{width:132px;flex:none;scroll-snap-align:start;scroll-margin-left:16px}
.grille{display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:16px 12px}
.pochette{position:relative;display:block;width:100%;aspect-ratio:1;border-radius:10px;overflow:hidden;background:var(--secondary-background-color)}
.pochette img{width:100%;height:100%;object-fit:cover;display:block}
.pochette .vide{position:absolute;inset:0;display:grid;place-items:center;color:var(--secondary-text-color)}
.pochette .joue{position:absolute;right:8px;bottom:8px;width:36px;height:36px;border-radius:50%;display:grid;place-items:center;background:rgba(0,0,0,.65);color:#fff}
.pochette:active{transform:scale(.97)}
.artiste .pochette{border-radius:50%}
.nom{display:flex;flex-direction:column;align-items:stretch;justify-content:flex-start;width:100%;padding:6px 0;min-height:44px}
.nom b{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-weight:500;line-height:1.25;font-size:14px}
.nom small,.piste small{display:block;color:var(--secondary-text-color);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.entete{display:flex;gap:16px;align-items:center;margin:16px 0 8px}
.entete .pochette{width:112px;flex:none}
.entete h2{margin:0 0 2px;font-size:22px;line-height:1.2;overflow-wrap:anywhere}
.entete p{margin:0 0 10px;color:var(--secondary-text-color)}
.actions{display:flex;flex-wrap:wrap;gap:8px}
.bouton{display:flex;align-items:center;gap:6px;min-height:44px;padding:0 16px 0 12px;border-radius:22px;background:var(--secondary-background-color);font-weight:500}
.bouton.principal{background:var(--primary-color);color:var(--text-primary-color,#fff)}
.piste{display:flex;align-items:center;gap:4px}
.piste>button:first-child{display:flex;align-items:center;gap:12px;flex:1;min-width:0;min-height:56px}
.piste .pochette{width:44px;flex:none;border-radius:6px}
.piste .texte{flex:1;min-width:0}
.piste .texte b{display:block;font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.piste time{color:var(--secondary-text-color);font-size:13px;font-variant-numeric:tabular-nums}
.message{padding:24px 0;text-align:center;color:var(--secondary-text-color)}
.menu{position:fixed;inset:0;z-index:9;display:grid;place-items:end center;background:rgba(0,0,0,.5)}
.menu>div{width:min(480px,100%);box-sizing:border-box;padding:16px 16px max(16px,env(safe-area-inset-bottom));border-radius:20px 20px 0 0;color:var(--primary-text-color);background:var(--card-background-color,var(--primary-background-color,#fff))}
.menu p{margin:0 0 8px;font-weight:600}
.menu button{display:block;width:100%;min-height:52px;border-top:1px solid var(--divider-color)}
.toast{position:sticky;bottom:12px;margin:12px auto 0;width:fit-content;max-width:100%;box-sizing:border-box;padding:12px 18px;border-radius:12px;background:var(--primary-text-color);color:var(--card-background-color,#fff);z-index:5}
.toast.erreur{background:var(--error-color,#db4437);color:#fff}
.toast:empty{display:none}
`;

class SonosCatalogueCard extends HTMLElement {
  setConfig(brut) {
    const config = reglages(brut);
    if (config.enceintes && !Array.isArray(config.enceintes)) throw new Error(tr("\"speakers\" must be a list"));
    this._config = config;
    this._enceintes = (config.enceintes || []).map((e) => (typeof e === "string" ? { entity: e } : e));
  }

  static getStubConfig() { return {}; }
  getCardSize() { return 10; }
  getGridOptions() { return { columns: "full", min_columns: 6 }; }

  set hass(hass) {
    this._hass = hass;
    if (!this._pret) { parler(hass); this._demarrer(); }
  }

  async _demarrer() {
    this._pret = true;
    this._pile = [];
    this._ouvertes = new Set();
    this.attachShadow({ mode: "open" });
    this._pieces = el("div", { class: "pieces", role: "group", "aria-label": tr("Speakers") });
    this._onglets = el("div", { class: "onglets", role: "tablist", "aria-label": tr("Services") });
    this._champ = el("input", {
      type: "search", placeholder: tr("Search"), "aria-label": tr("Search"),
      autocomplete: "off", enterkeyhint: "search", oninput: () => this._saisie(),
      onkeydown: (e) => { e.stopPropagation(); if (e.key === "Enter") { this._champ.blur(); this._saisie(0); } },
    });
    this._effacer = el("button", { class: "rond", "aria-label": tr("Clear the search"), hidden: true, onclick: () => { this._champ.value = ""; this._saisie(0); } }, icone("croix"));
    this._corps = el("div", {});
    this._toast = el("div", { class: "toast", role: "status" });
    this.shadowRoot.append(
      el("style", {}, STYLE),
      el("ha-card", {}, this._pieces, this._onglets, el("div", { class: "recherche" }, icone("loupe"), this._champ, this._effacer), this._corps, this._toast),
    );
    await this._charger();
  }

  _ws(type, donnees = {}) { return this._hass.callWS({ type: `sonos_catalogue/${type}`, ...(this._service ? { service: this._service.id } : {}), ...donnees }); }

  async _charger() {
    this._message(tr("Loading your catalogue…"));
    try {
      this._accueil = separerComptes(await this._ws("accueil"));
    } catch (e) {
      this._message(expliquer(this._hass, e) || tr("Catalogue unavailable"), () => this._charger());
      return;
    }
    this._enceintes = enceintesPermises(this._accueil, this._config);
    if (!this._enceintes.length) return this._message(sansEnceinte(this._accueil), () => this._charger());
    this._choix = this._choixInitial();
    this._dessinerPieces();
    let garde;
    try { garde = localStorage.getItem(CLE_SERVICE); } catch (_) { /* stockage indisponible */ }
    this._choisirService(compteDe(this._accueil, garde) || this._accueil.services[0]);
  }

  /* --- services --- */
  _choisirService(service) {
    this._service = service;
    try { localStorage.setItem(CLE_SERVICE, service.id); } catch (_) { /* idem */ }
    const services = this._accueil.tous; // un onglet par compte
    this._onglets.replaceChildren(...(services.length > 1 ? services : []).map((x) => el("button", {
      class: "onglet", role: "tab", "aria-selected": String(x === service), onclick: () => x !== this._service && this._choisirService(x),
    }, logo(x, ""), x.compte ? `${x.nom} · ${x.compte}` : x.nom)));
    this._champ.placeholder = { "radio.sonos.sali": tr("Search for a station"), "com.tunein.sonos": tr("Search for a station"), "com.calmradio.api.sonos": tr("Search for a station"), "com.iheart.sonos": tr("Search for a station"), "io.radioapi.sonos": tr("Search for a station"), "com.apple.sonos-music": tr("Track or artist") }[service.cle] || tr("Track, album, artist, playlist");
    this._champ.value = "";
    this._effacer.toggleAttribute("hidden", true);
    clearTimeout(this._minuteur);
    this._cherche = "";
    this._resultats = null;
    this._pile = [];
    if (service.rangees.length || service.complet) this._afficher();
    else this._message(tr("Loading…"));
    if (!service.complet) this._decouvrir(service);
  }

  /* La suite de l'accueil arrive apres, sans bloquer les playlists. */
  async _decouvrir(service) {
    if (service.charge) return;
    service.charge = true;
    const visible = () => this._service === service && !this._pile.length && !this._resultats && !this._cherche;
    try {
      const { rangees } = await this._ws("decouvrir");
      const vide = !service.rangees.length;
      service.rangees.push(...rangees);
      service.complet = true;
      if (visible()) vide ? this._afficher() : this._corps.append(...rangees.flatMap((r) => this._rangee(r)));
    } catch (e) {
      if (visible() && !service.rangees.length) this._message(expliquer(this._hass, e) || tr("Service unavailable"), () => this._choisirService(service));
    } finally { service.charge = false; }
  }

  /* --- enceintes --- */
  _choixInitial() {
    const ids = this._enceintes.map((e) => e.entity);
    try {
      const garde = JSON.parse(localStorage.getItem(CLE) || "[]").filter((e) => ids.includes(e));
      if (garde.length) return new Set(garde);
    } catch (_) { /* stockage indisponible */ }
    const joue = ids.find((e) => this._hass.states[e]?.state === "playing");
    return new Set([joue || ids[0]].filter(Boolean));
  }

  _dessinerPieces() {
    this._pieces.replaceChildren(...this._enceintes.map((e) => {
      const actif = this._choix.has(e.entity);
      return el("button", { class: "piece", "aria-pressed": String(actif), onclick: () => this._basculer(e.entity) }, actif && icone("coche"), this._nom(e.entity));
    }));
  }

  _basculer(id) {
    if (!this._choix.delete(id)) this._choix.add(id);
    else if (!this._choix.size) { this._choix.add(id); this._dire(tr("Keep at least one speaker")); }
    try { localStorage.setItem(CLE, JSON.stringify([...this._choix])); } catch (_) { /* idem */ }
    this._dessinerPieces();
  }

  _nom(id) {
    return this._enceintes.find((e) => e.entity === id)?.nom || this._hass.states[id]?.attributes.friendly_name || id;
  }

  /* --- navigation --- */
  _saisie(attente = 450) {
    clearTimeout(this._minuteur);
    const texte = this._champ.value.trim();
    this._effacer.toggleAttribute("hidden", !texte);
    this._minuteur = setTimeout(async () => {
      if (texte === this._cherche) return;
      this._cherche = texte;
      this._pile = [];
      this._resultats = null;
      if (texte.length < 2) { this._afficher(); return; }
      this._message(tr("Searching…"));
      const service = this._service;
      try {
        const r = await this._ws("recherche", { texte });
        if (this._cherche !== texte || this._service !== service) return;
        this._resultats = r.rangees;
        this._afficher();
      } catch (e) {
        if (this._cherche === texte && this._service === service) this._message(expliquer(this._hass, e) || tr("Search failed"), () => { this._cherche = null; this._saisie(0); });
      }
    }, attente);
  }

  async _ouvrir(item) {
    const page = { item };
    this._pile.push(page);
    this._message(tr("Loading…"));
    try {
      page.contenu = await this._ws("contenu", { genre: item.type, objet: item.id });
      if (this._pile.at(-1) === page) this._afficher();
    } catch (e) {
      if (this._pile.at(-1) !== page) return;
      this._pile.pop();
      this._afficher();
      this._dire(expliquer(this._hass, e) || tr("Content unavailable"), true);
    }
  }

  _afficher() {
    const page = this._pile.at(-1);
    if (page) {
      if (page.contenu) this._corps.replaceChildren(...this._page(page));
      return;
    }
    if (this._resultats) {
      if (!this._resultats.length) return this._message(tr("No results for “{x}”", { x: this._cherche }));
      this._corps.replaceChildren(...this._resultats.flatMap((r) => this._rangee(r)));
      return;
    }
    if (this._service) this._corps.replaceChildren(...this._service.rangees.flatMap((r) => this._rangee(r)));
  }

  _message(texte, reessayer) {
    this._corps.replaceChildren(el("div", { class: "message" }, el("div", {}, texte),
      reessayer && el("button", { class: "lien", onclick: reessayer }, tr("Try again"))));
  }

  /* --- elements --- */
  _pochette(item, balise = "div", props = {}, bouton = false) {
    const boite = el(balise, { class: "pochette", ...props }, el("span", { class: "vide" }, icone("note")));
    if (item.image && item.image.startsWith("https://")) {
      const img = el("img", { src: item.image, alt: "", loading: "lazy", decoding: "async" });
      img.addEventListener("error", () => img.remove());
      img.style.position = "relative";
      boite.append(img);
    }
    if (bouton) boite.append(el("span", { class: "joue" }, icone("lire")));
    return boite;
  }

  _tuile(item) {
    const artiste = ["artiste", "dossier"].includes(item.type); // s'ouvre, sans pouvoir se lire
    return el("div", { class: `tuile ${item.type}` },
      this._pochette(item, "button", {
        "aria-label": tr(artiste ? "Open {x}" : "Play {x}", { x: item.titre }),
        onclick: () => (artiste ? this._ouvrir(item) : this._lire(item)),
      }, !artiste),
      el("button", { class: "nom", "aria-label": tr(item.type === "station" ? "Play {x}" : "View {x}", { x: item.titre }), onclick: () => (item.type === "station" ? this._lire(item) : this._ouvrir(item)) },
        el("b", {}, item.titre), item.artiste && el("small", {}, item.artiste)));
  }

  _rangee(r) {
    const titre = (suite) => el("div", { class: "titre-rangee" }, el("h3", {}, tr(r.titre)), suite);
    if (r.items[0]?.type === "titre") return [titre(), ...r.items.map((t) => this._piste(t))];
    const ouverte = r.grille || this._ouvertes.has(r.titre); // le contenu d'un dossier est montre en entier
    const lien = !r.grille && r.items.length > 4 && el("button", {
      class: "lien",
      onclick: () => { ouverte ? this._ouvertes.delete(r.titre) : this._ouvertes.add(r.titre); this._afficher(); },
    }, ouverte ? tr("Show less") : tr("See all"));
    return [titre(lien), el("div", { class: ouverte ? "grille" : "rail" }, r.items.map((i) => this._tuile(i)))];
  }

  _piste(titre, page) {
    const lancer = () => (page ? this._lire(page.item, { debut: titre.id }) : this._lire(titre));
    return el("div", { class: "piste" },
      el("button", { "aria-label": tr("Play {x}", { x: titre.titre }), onclick: lancer },
        this._pochette(titre), el("span", { class: "texte" }, el("b", {}, titre.titre), el("small", {}, titre.artiste)),
        el("time", {}, duree(titre.duree))),
      el("button", { class: "rond", "aria-label": tr("Options for {x}", { x: titre.titre }), onclick: () => this._menu(titre) }, icone("plus")));
  }

  _page(page) {
    const { item, contenu } = page;
    const jouable = !["artiste", "dossier"].includes(item.type);
    const total = contenu.titres.length;
    return [
      el("button", { class: "bouton", style: "margin-top:12px", onclick: () => { this._pile.pop(); this._afficher(); } }, icone("retour"), tr("Back")),
      el("div", { class: "entete" },
        this._pochette(item),
        el("div", {}, el("h2", {}, item.titre),
          el("p", {}, [item.artiste, jouable && nombre(total)].filter(Boolean).join(" · ")),
          jouable && total > 0 && el("div", { class: "actions" },
            el("button", { class: "bouton principal", onclick: () => this._lire(item) }, icone("lire"), tr("Play")),
            el("button", { class: "bouton", onclick: () => this._lire(item, { aleatoire: true }) }, icone("melange"), tr("Shuffle")),
            el("button", { class: "rond", "aria-label": tr("More options"), onclick: () => this._menu(item) }, icone("plus"))))),
      ...contenu.titres.map((t) => this._piste(t, page)),
      ...contenu.rangees.flatMap((r) => this._rangee(r)),
      !total && !contenu.rangees.length && el("div", { class: "message" }, tr("Nothing to play here")),
    ].filter(Boolean);
  }

  _menu(item) {
    const fermer = () => { fond.remove(); retour?.focus(); };
    const retour = this.shadowRoot.activeElement;
    const choix = (texte, options) => el("button", { onclick: () => { fermer(); this._lire(item, options); } }, texte);
    const fond = el("div", {
      class: "menu", role: "dialog", "aria-modal": "true", "aria-label": item.titre,
      onclick: (e) => { if (e.target === fond) fermer(); }, onkeydown: (e) => { if (e.key === "Escape") fermer(); },
    }, el("div", {}, el("p", {}, item.titre),
      choix(tr("Play now"), {}), choix(tr("Play next"), { mode: "ensuite" }), choix(tr("Add to queue"), { mode: "ajouter" }),
      el("button", { onclick: fermer }, tr("Cancel"))));
    this.shadowRoot.append(fond);
    fond.querySelector("button").focus();
  }

  /* --- lecture --- */
  async _lire(item, { mode = "lire", aleatoire = false, debut } = {}) {
    const cle = JSON.stringify([item.type, item.id, mode, aleatoire, debut, [...this._choix]]);
    if (this._envoi?.cle === cle) return; // double appui sur le meme bouton
    const envoi = { cle }, dernier = () => this._envoi === envoi;
    this._envoi = envoi; // un nouveau choix remplace aussitot le precedent
    const ou = [...this._choix].map((e) => this._nom(e)).join(" + ");
    this._dire(tr("Sending to {x}…", { x: ou }), false, 0);
    const { type, id, titre, artiste = "", album = "", image, duree: d = 0 } = item;
    try {
      const r = await this._ws("lire", {
        enceintes: [...this._choix], mode, aleatoire, ...(debut ? { debut } : {}),
        element: { type, id, titre, artiste, album, image: image || "", duree: d },
      });
      const nom = r.titres > 1 ? `${titre} (${nombre(r.titres)})` : titre;
      if (dernier()) this._dire(mode === "lire" ? `${nom} · ${ou}` : tr(mode === "ensuite" ? "{x}: up next" : "{x}: added to the queue", { x: nom }));
    } catch (e) {
      if (dernier()) this._dire(expliquer(this._hass, e) || tr("Could not play"), true);
    } finally {
      if (dernier()) this._envoi = null;
    }
  }

  _dire(texte, erreur = false, temps = 4000) {
    clearTimeout(this._fin);
    this._toast.className = erreur ? "toast erreur" : "toast";
    this._toast.textContent = texte;
    if (temps) this._fin = setTimeout(() => { this._toast.textContent = ""; }, erreur ? 8000 : temps);
  }
}

if (!customElements.get("sonos-catalogue-card")) {
  customElements.define("sonos-catalogue-card", SonosCatalogueCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "sonos-catalogue-card", name: "Sonos Catalogue", description: tr("Your music services on your Sonos speakers") });
}
