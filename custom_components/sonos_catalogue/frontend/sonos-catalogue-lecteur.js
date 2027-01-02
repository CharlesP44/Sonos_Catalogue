import { compteDe, expliquer, langue, logo, nombre, parler, pourcent, reglages, tr, enceintesPermises, sansEnceinte, separerComptes } from "./sonos-catalogue-i18n.js";
/* Sonos Catalogue : lecteur plein ecran pour Home Assistant.
   Utilise les commandes sonos_catalogue/* pour le catalogue et les actions
   media_player / sonos de Home Assistant pour le reste. */
{
const MEM = "sonos-lecteur-";
const RADIO = "radio.sonos.sali", TUNEIN = "com.tunein.sonos", CALM = "com.calmradio.api.sonos", IHEART = "com.iheart.sonos", ROVA = "io.radioapi.sonos", APPLE = "com.apple.sonos-music";
const STATIONS = [RADIO, TUNEIN, CALM, IHEART, ROVA]; // services sans titres ni albums a chercher
const P = {
  lire: "M8 5v14l11-7z",
  pause: "M6 5h4v14H6zM14 5h4v14h-4z",
  suivant: "M6 18l8.5-6L6 6zM16 6h2v12h-2z",
  precedent: "M6 6h2v12H6zM9.5 12l8.5 6V6z",
  melange: "M10.6 9.2 5.4 4 4 5.4l5.2 5.2zM14.5 4l2 2L4 18.6 5.4 20 18 7.5l2 2V4zm.3 9.4-1.4 1.4 3.1 3.1-2 2.1H20v-5.5l-2 2z",
  repete: "M7 7h10v3l4-4-4-4v3H5v6h2zM17 17H7v-3l-4 4 4 4v-3h12v-6h-2z",
  volume: "M3 9v6h4l5 5V4L7 9zm13.5 3A4.5 4.5 0 0 0 14 8v8a4.5 4.5 0 0 0 2.5-4zM14 3.2v2.1a7 7 0 0 1 0 13.4v2.1a9 9 0 0 0 0-17.6z",
  muet: "M3 9v6h4l5 5V4L7 9zm18.5 .9-1.4-1.4-2.1 2.1-2.1-2.1-1.4 1.4 2.1 2.1-2.1 2.1 1.4 1.4 2.1-2.1 2.1 2.1 1.4-1.4-2.1-2.1z",
  accueil: "M12 3 3 10.5V21h6v-6h6v6h6V10.5z",
  loupe: "M15.5 14h-.8l-.3-.3a6.5 6.5 0 1 0-.7.7l.3.3v.8l5 5 1.5-1.5zm-6 0a4.5 4.5 0 1 1 0-9 4.5 4.5 0 0 1 0 9z",
  croix: "M19 6.4 17.6 5 12 10.6 6.4 5 5 6.4 10.6 12 5 17.6 6.4 19 12 13.4 17.6 19 19 17.6 13.4 12z",
  retour: "M20 11H7.8l5.6-5.6L12 4l-8 8 8 8 1.4-1.4L7.8 13H20z",
  bas: "M7.4 8.6 12 13.2l4.6-4.6L18 10l-6 6-6-6z",
  file: "M3 6h12v2H3zm0 5h12v2H3zm0 5h8v2H3zm14-5v8l6-4z",
  points: "M12 8a2 2 0 1 0 0-4 2 2 0 0 0 0 4zm0 2a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm0 6a2 2 0 1 0 0 4 2 2 0 0 0 0-4z",
  note: "M12 3v10.6A4 4 0 1 0 14 17V7h4V3z",
  enceinte: "M17 2H7a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2zm-5 3a2 2 0 1 1 0 4 2 2 0 0 1 0-4zm0 14a4.5 4.5 0 1 1 0-9 4.5 4.5 0 0 1 0 9zm0-2a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z",
  coche: "M9 16.2 4.8 12l-1.4 1.4L9 19 21 7l-1.4-1.4z",
  minuterie: "M12 3a9 9 0 1 0 9 9 7 7 0 0 1-9-9z",
  epingle: "M16 9V4h1V2H7v2h1v5a3 3 0 0 1-3 3v2h5.97v7l1 1 1-1v-7H19v-2a3 3 0 0 1-3-3z",
  moins: "M3 9v6h4l5 5V4L7 9zm11 2h6v2h-6z",
  agrandir: "M5 5h6v2H8.4l3.3 3.3-1.4 1.4L7 8.4V11H5zm14 14h-6v-2h2.6l-3.3-3.3 1.4-1.4 3.3 3.3V13h2z",
  enceintes: "M18 1H10a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V3a2 2 0 0 0-2-2zm-4 2a1.5 1.5 0 1 1 0 3 1.5 1.5 0 0 1 0-3zm0 13a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm0-2a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM6 5H4v16a2 2 0 0 0 2 2h10v-2H6z",
  poignee: "M4 9h16v2H4zm0 4h16v2H4z",
  horloge: "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 18a8 8 0 1 1 0-16 8 8 0 0 1 0 16zm.8-13h-1.6v6l5 3 .8-1.3-4.2-2.5z",
  enregistrer: "M14 10H3v2h11zm0-4H3v2h11zM3 16h7v-2H3zm15-2v-4h-2v4h-4v2h4v4h2v-4h4v-2z",
  plus: "M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6z",
  reglages: "M7 3h2v8H7zm0 14h2v4H7zm-3-4h8v2H4zM15 3h2v3h-2zm0 9h2v9h-2zm-3-4h8v2h-8z",
  fondu: "M3 6v12l8-6zm18 0-8 6 8 6zM5 10l2.7 2L5 14zm14 0v4l-2.7-2z",
  artiste: "M12 12a4.5 4.5 0 1 0 0-9 4.5 4.5 0 0 0 0 9zm0 2c-4 0-8 2-8 5v2h16v-2c0-3-4-5-8-5z",
  album: "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 14.5a4.5 4.5 0 1 1 0-9 4.5 4.5 0 0 1 0 9zm0-5.5a1 1 0 1 0 0 2 1 1 0 0 0 0-2z",
  radio: "M12 10a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM7.8 7.8 6.3 6.3a8 8 0 0 0 0 11.4l1.5-1.5a6 6 0 0 1 0-8.4zm9.9-1.5-1.5 1.5a6 6 0 0 1 0 8.4l1.5 1.5a8 8 0 0 0 0-11.4z",
  tv: "M21 4H3a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h6v2h6v-2h6a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2zm0 12H3V6h18z",
  vider: "M6 19a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V7H6zM19 4h-3.5l-1-1h-5l-1 1H5v2h14z",
};
const el = (balise, props = {}, ...enfants) => {
  const n = document.createElement(balise);
  for (const [k, v] of Object.entries(props)) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
    else if (k === "class") n.className = v;
    else n.setAttribute(k, v === true ? "" : v);
  }
  n.append(...enfants.flat(2).filter((e) => e !== null && e !== undefined && e !== false && e !== ""));
  return n;
};
const icone = (nom) => {
  const ns = "http://www.w3.org/2000/svg";
  const s = document.createElementNS(ns, "svg");
  s.setAttribute("viewBox", "0 0 24 24");
  s.setAttribute("aria-hidden", "true");
  const p = document.createElementNS(ns, "path");
  p.setAttribute("d", P[nom]);
  s.append(p);
  return s;
};
const temps = (s) => {
  s = Math.max(0, Math.floor(s || 0));
  const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60, r = String(s % 60).padStart(2, "0");
  return h ? `${h}:${String(m).padStart(2, "0")}:${r}` : `${m}:${r}`;
};
const borne = (v) => Math.min(1, Math.max(0, v));
const sur = (u) => typeof u === "string" && (u.startsWith("https://") || /^\/(?!\/)/.test(u));
const lireMem = (cle, defaut) => { try { return JSON.parse(localStorage.getItem(MEM + cle)) ?? defaut; } catch (_) { return defaut; } };
const garder = (cle, v) => { try { localStorage.setItem(MEM + cle, JSON.stringify(v)); } catch (_) { /* stockage indisponible */ } };

/* Enceinte choisie sur une petite carte, a reprendre dans le grand lecteur qu'elle ouvre. */
let arrivee = null;
/* Rangees de l'accueil du grand lecteur, dans leur ordre habituel. */
const RANGEES = ["presets", "recently_played", "services", "pinned", "sonos_favourites", "sonos_playlists", "sources"];
const simple = (x) => String(x).toLowerCase().replace(/[^a-z0-9]/g, "");

/* Reglages du son des enceintes, fournis par l'integration Sonos de Home Assistant. */
const REGLAGES = ["bass", "treble", "balance", "loudness", "night_mode", "night_sound", "speech_enhancement", "dialog_level", "sub_enabled", "sub_gain", "surround_enabled", "surround_level", "music_surround_level", "surround_mode", "audio_delay"];
const TV = ["night_mode", "night_sound", "speech_enhancement", "dialog_level", "audio_delay"];
const PROG = "sonos_lecteur_";
const PROGRAMMABLES = ["playlist", "album", "station", "playlist_sonos"];
const NOMS = { "com.amazonmusic.sonos": "Amazon Music", [APPLE]: "Apple Music", [RADIO]: "Sonos Radio", [TUNEIN]: "TuneIn", [CALM]: "Calm Radio", [IHEART]: "iHeartRadio", [ROVA]: "Rova", "dk.yousee.sonos": "YouSee", "tv.plex.sonos": "Plex", "com.spotify.sonos.eu": "Spotify", "com.spotify.sonos.us": "Spotify", "com.deezer.sonos": "Deezer", "com.deezer.sonos.us": "Deezer" };
const SEMAINE = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"];
/* [code, initiale, nom], dans la langue de l'utilisateur ; le 1er janvier 2024 est un lundi. */
const jours = () => SEMAINE.map((code, i) => [code, ...["narrow", "long"].map((weekday) => new Intl.DateTimeFormat(langue(), { weekday }).format(new Date(2024, 0, i + 1)))]);
const TYPES = { titre: "track", playlist_sonos: "sonos_playlist" };
const TYPES_INTERNES = Object.fromEntries(Object.entries(TYPES).map(([a, b]) => [b, a]));
const UNE_FOIS = "{{ (this.attributes.last_triggered | as_timestamp(0) | timestamp_custom('%Y-%m-%d')) != now().strftime('%Y-%m-%d') }}";
/* Une programmation est une automatisation ordinaire, lisible et modifiable dans Home Assistant. */
const ecrireProg = (f, ou, ancien) => {
  const conditions = [f.genre === "heure" ? { condition: "time", weekday: f.jours } : { condition: "time", after: `${f.heure}:00`, before: `${f.fin}:00`, weekday: f.jours }];
  if (f.genre !== "heure") conditions.push({ condition: "template", value_template: UNE_FOIS });
  if (f.libre) conditions.push({ condition: "not", conditions: [{ condition: "state", entity_id: f.enceintes, match: "any", state: "playing" }] });
  return {
    alias: tr("Music: {x}", { x: `${f.musique.titre} (${ou})` }),
    description: tr("Created from the Sonos player."),
    triggers: [f.genre === "heure" ? { trigger: "time", at: `${f.heure}:00` } : { trigger: "state", entity_id: f.capteur, to: "on" }],
    conditions,
    actions: [ancien ? { action: "sonos_catalogue.lire", data: {
      entity_id: f.enceintes, type: f.musique.type, identifiant: f.musique.id, source: f.musique.service || "com.amazonmusic.sonos",
      titre: f.musique.titre, image: f.musique.image || "", aleatoire: !!f.aleatoire, volume: f.volume, montee: f.montee } } : { action: "sonos_catalogue.play", data: {
      entity_id: f.enceintes, type: TYPES[f.musique.type] || f.musique.type, id: f.musique.id, service: f.musique.service || "com.amazonmusic.sonos",
      title: f.musique.titre, image: f.musique.image || "", shuffle: !!f.aleatoire, volume: f.volume, ramp: f.montee } }],
    mode: "single",
  };
};
const canon = (x) => (Array.isArray(x) ? x.map(canon) : x && typeof x === "object" ? Object.fromEntries(Object.keys(x).sort().map((k) => [k, canon(x[k])])) : x);
/* Renvoie null si l'automatisation a ete personnalisee : la reecrire d'ici perdrait ces changements. */
const lireProg = (c) => {
  try {
    const ancien = c.actions[0].action === "sonos_catalogue.lire"; // programmations d'avant la version 1.1
    const e = c.actions[0].data, t = c.triggers[0], temps0 = c.conditions[0], heure = t.trigger === "time";
    const f = {
      genre: heure ? "heure" : "presence", heure: (heure ? t.at : temps0.after).slice(0, 5), fin: heure ? "10:00" : temps0.before.slice(0, 5), capteur: heure ? "" : t.entity_id,
      jours: temps0.weekday, enceintes: e.entity_id, volume: e.volume, montee: ancien ? e.montee : e.ramp, aleatoire: ancien ? e.aleatoire : e.shuffle, libre: c.conditions.some((x) => x.condition === "not"),
      musique: ancien ? { type: e.type, id: e.identifiant, titre: e.titre, image: e.image, service: e.source }
        : { type: TYPES_INTERNES[e.type] || e.type, id: e.id, titre: e.title, image: e.image, service: e.service },
    };
    const r = ecrireProg(f, "", ancien);
    const pareil = ["triggers", "conditions", "actions"].every((k) => JSON.stringify(canon(r[k])) === JSON.stringify(canon(c[k])));
    return pareil ? f : null;
  } catch (_) { return null; }
};

const STYLE = `
:host{display:block}
*{box-sizing:border-box;min-width:0;-webkit-tap-highlight-color:transparent}
[hidden]{display:none!important}
.app{--fond:#f7f6f9;--plan:#fff;--creux:#e9e7ee;--encre:#1b1822;--gris:#645f70;--trait:#dfdce6;--vif:#d43d2c;--surv:#fff;
 container:app/inline-size;position:relative;overflow:hidden;background:var(--fond);color:var(--encre);font-size:15px;line-height:1.35}
.app.nuit{--fond:#15131a;--plan:#201d28;--creux:#2c2837;--encre:#f6f3fa;--gris:#aea7bd;--trait:#322e3e;--vif:#ff7a66;--surv:#1d0f0c}
.cadre{height:100%;display:grid;grid-template:"p" minmax(0,1fr) "m" auto "n" auto/minmax(0,1fr)}
button,input{font:inherit;color:inherit}
button{background:none;border:0;padding:0;margin:0;cursor:pointer;text-align:left;touch-action:manipulation}
button:focus-visible,input:focus-visible{outline:2px solid var(--vif);outline-offset:2px}
svg{width:24px;height:24px;fill:currentColor;flex:none;display:block}
h1,h2,h3,p{margin:0}
.coupe{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rond{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;flex:none}
.rond[aria-pressed=true]{color:var(--vif)}
.rond:disabled{opacity:.3;cursor:default}

.page{grid-area:p;overflow-y:auto;overscroll-behavior:contain;padding:16px 16px 28px;scrollbar-width:thin;scrollbar-color:var(--trait) transparent}
.tete{display:flex;align-items:center;gap:8px;margin-bottom:14px}
.tete h1{flex:1;font-size:28px;line-height:1.1;font-weight:750;letter-spacing:-.02em}
.puces{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;margin:0 -16px 4px;padding:2px 16px}
.puces::-webkit-scrollbar,.rail::-webkit-scrollbar{display:none}
.puce{flex:none;display:flex;align-items:center;gap:8px;min-height:40px;padding:0 16px;border-radius:20px;background:var(--creux);font-weight:600}
.puce svg{width:18px;height:18px}
.logo{width:28px;height:28px;border-radius:50%;object-fit:cover;flex:none;box-shadow:0 0 0 1px rgba(128,128,128,.35)}
.cote .logo{margin:0 -2px}
.puce .logo{margin-left:-8px}
.puce[aria-pressed=true]{background:var(--encre);color:var(--fond)}
.rangee{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:26px 0 10px}
.rangee h2{font-size:20px;font-weight:700;letter-spacing:-.01em}
.rangee h2 small{display:block;font-size:13px;font-weight:500;letter-spacing:0;color:var(--gris)}
.rangee:focus{outline:none}
.lien.ajout{display:flex;align-items:center;gap:6px}
.reprises+.puces{margin-top:12px}
.bascules+.choix{margin-top:12px}
.lien{color:var(--vif);font-weight:600;min-height:40px;flex:none}
.rail{display:flex;gap:14px;overflow-x:auto;scroll-snap-type:x proximity;scroll-padding:16px;margin:0 -16px;padding:0 16px 4px;scrollbar-width:none}
.rail .tuile{width:150px;flex:none;scroll-snap-align:start}
.grille{display:grid;grid-template-columns:repeat(auto-fill,minmax(136px,1fr));gap:20px 14px}
.pochette{position:relative;display:block;width:100%;aspect-ratio:1;border-radius:10px;overflow:hidden;background:var(--creux);color:var(--gris)}
.pochette>svg{position:absolute;inset:0;margin:auto;width:36%;height:36%;opacity:.6}
.pochette img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.nomme{position:absolute;inset:0;display:flex;padding:12px;background:var(--creux);color:var(--encre);font-size:17px;font-weight:650;line-height:1.25}
.tuile.artiste .nomme{align-items:center;justify-content:center;padding:12%}
.nomme>span{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;overflow-wrap:anywhere;max-width:100%}
.tuile{position:relative}
.tuile>button:first-child{display:block;width:100%}
.tuile.artiste .pochette{border-radius:50%}
.tuile.artiste{text-align:center}.tuile.artiste button{text-align:center}
.tuile b{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-weight:600;line-height:1.25;margin-top:8px}
.tuile .bas{display:flex;align-items:flex-start}
.tuile .bas>button:first-child{flex:1}
.tuile .bas>.rond{margin:2px -12px 0 -4px;color:var(--gris)}
.tuile small,.piste small{display:block;color:var(--gris);font-size:13px}
.boite{position:relative}
.vite{position:absolute;right:8px;bottom:8px;width:44px;height:44px;border-radius:50%;display:grid;place-items:center;background:var(--vif);color:var(--surv);box-shadow:0 4px 14px rgba(0,0,0,.35)}
.reprises{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:14px}
.reprise{display:flex;align-items:center;gap:10px;height:56px;padding-right:10px;border-radius:8px;overflow:hidden;background:var(--plan);font-weight:600;line-height:1.2;font-size:14px}
.reprise .pochette{width:56px;border-radius:0;flex:none}
.reprise span{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.recherche{display:flex;align-items:center;gap:10px;height:50px;padding:0 4px 0 16px;border-radius:12px;background:var(--creux);margin-bottom:12px}
.recherche input{flex:1;height:100%;border:0;background:none;outline:none;font-size:17px}
.recherche:focus-within{outline:2px solid var(--vif)}
.recherche input::placeholder{color:var(--gris)}
.recherche input::-webkit-search-cancel-button{display:none}
.piste{display:flex;align-items:center;gap:4px;border-radius:8px}
.piste>.corps{display:flex;align-items:center;gap:12px;flex:1;min-height:60px;text-align:left}
.piste .pochette{width:46px;flex:none;border-radius:6px}
.piste .num{width:26px;flex:none;text-align:center;color:var(--gris);font-variant-numeric:tabular-nums}
.piste .texte{flex:1}
.piste b{display:block;font-weight:600}
.piste time{color:var(--gris);font-size:13px;font-variant-numeric:tabular-nums}
.piste.actif b,.piste.actif .num{color:var(--vif)}
.fiche{display:grid;justify-items:center;text-align:center;gap:6px;margin:0 0 18px}
.fiche .pochette{width:min(58cqw,240px);margin-bottom:10px;box-shadow:0 14px 40px rgba(0,0,0,.28)}
.fiche.rondelle .pochette{border-radius:50%}
.fiche h1{font-size:26px;line-height:1.12;font-weight:750;letter-spacing:-.02em;overflow-wrap:anywhere}
.fiche p{color:var(--gris)}
.actions{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin-top:10px}
.bouton{display:flex;align-items:center;gap:8px;min-height:46px;padding:0 20px 0 16px;border-radius:23px;background:var(--creux);font-weight:650}
.bouton.fort{background:var(--vif);color:var(--surv)}
.vide{padding:48px 16px;text-align:center;color:var(--gris)}
.vide .bouton{margin:14px auto 0;color:var(--encre);width:fit-content;padding:0 20px}
.os{border-radius:10px;background:var(--creux);animation:os 1.4s ease-in-out infinite alternate}
@keyframes os{to{opacity:.45}}

.mini{grid-area:m;position:relative;display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:4px;margin:0 8px 6px;padding:8px;border-radius:12px;background:var(--plan);box-shadow:0 2px 16px rgba(0,0,0,.16)}
.mini .quoi{display:flex;align-items:center;gap:12px}
.mini .quoi .pochette{width:46px;flex:none;border-radius:7px}
.mini .quoi>span:last-child{flex:1}
.mini b{display:block;font-weight:650}
.mini small{display:block;color:var(--gris);font-size:13px}
.mini .fil{position:absolute;left:12px;right:12px;bottom:0;height:2px;border-radius:1px;overflow:hidden;background:var(--trait)}
.mini .fil i{display:block;height:100%;width:0;background:var(--vif)}
.commandes{display:flex;align-items:center;justify-content:center;gap:4px}
.large{display:none!important}
.nav{grid-area:n;display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid var(--trait);background:var(--fond);padding-bottom:env(safe-area-inset-bottom)}
.nav button{display:grid;justify-items:center;align-content:center;gap:2px;min-height:56px;font-size:13px;font-weight:600;color:var(--gris)}
.nav button[aria-current=true]{color:var(--vif)}
.cote{display:none}

input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:28px;margin:0;background:none;cursor:pointer;touch-action:none}
input[type=range]::-webkit-slider-runnable-track{height:5px;border-radius:3px;background:linear-gradient(to right,var(--c,var(--vif)) var(--p,0%),var(--r,var(--trait)) var(--p,0%))}
input[type=range]::-moz-range-track{height:5px;border-radius:3px;background:linear-gradient(to right,var(--c,var(--vif)) var(--p,0%),var(--r,var(--trait)) var(--p,0%))}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:17px;height:17px;margin-top:-6px;border-radius:50%;background:var(--c,var(--vif))}
input[type=range]::-moz-range-thumb{width:17px;height:17px;border:0;border-radius:50%;background:var(--c,var(--vif))}
input[type=range]:disabled{opacity:.35;cursor:default}
.son{display:flex;align-items:center;gap:6px}
.avance .durees{display:flex;justify-content:space-between;font-size:13px;font-variant-numeric:tabular-nums;color:var(--gris)}

.lecteur{position:absolute;inset:0;z-index:4;overflow:hidden;background:#1a1722;color:#fff;--gris:rgba(255,255,255,.72);--creux:rgba(255,255,255,.16);--trait:rgba(255,255,255,.26);--vif:#fff;--c:#fff;--r:rgba(255,255,255,.28);--surv:#1a1722;visibility:hidden;transform:translateY(100%);transition:transform .32s cubic-bezier(.2,.8,.2,1),visibility 0s .32s}
.lecteur.ouvert{visibility:visible;transform:none;transition:transform .32s cubic-bezier(.2,.8,.2,1)}
.lecteur canvas{position:absolute;inset:-30%;width:160%;height:160%}
.lecteur.ouvert.anime canvas{animation:derive 48s ease-in-out infinite alternate}
@keyframes derive{0%{transform:none}50%{transform:translate(7%,-6%) rotate(14deg) scale(1.12)}100%{transform:translate(-7%,6%) rotate(-12deg) scale(1.05)}}
.lecteur .voile{position:absolute;inset:0;background:linear-gradient(rgba(16,13,22,.45),rgba(16,13,22,.82))}
.scene{position:relative;height:100%;display:grid;grid-template-rows:auto minmax(0,1fr) auto;padding:8px 24px max(16px,env(safe-area-inset-bottom));gap:8px}
.scene .haut{display:flex;align-items:center;justify-content:space-between;margin:0 -12px}
.scene .haut .ou{display:flex;align-items:center;gap:8px;min-height:44px;padding:0 14px;border-radius:22px;background:var(--creux);font-weight:600;max-width:62%}
.scene .haut .ou svg{width:18px;height:18px}
.milieu{min-height:0;display:grid;container-type:size}
.art{place-self:center;width:min(100cqw,100cqh,520px);border-radius:14px;box-shadow:0 24px 70px rgba(0,0,0,.5)}
.file{min-height:0;overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:var(--trait) transparent}
.file h2{font-size:18px;font-weight:700;margin-bottom:4px}
.lecteur:not(.liste) .file,.lecteur.liste .milieu>.art{display:none}
.bloc h1{font-size:24px;line-height:1.15;font-weight:750;letter-spacing:-.01em;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.bloc .qui{color:var(--gris);font-size:17px;margin:2px 0 8px}
.scene .commandes{justify-content:space-between;margin:2px -8px 6px}
.scene .commandes svg{width:28px;height:28px}
.scene .commandes .rond{width:52px;height:52px}
.jouer{background:var(--vif);color:var(--surv)}
.scene .commandes .jouer{width:72px;height:72px}
.scene .commandes .jouer svg{width:38px;height:38px}
.scene .rond[aria-pressed=true]{background:var(--creux)}
.durees{margin-top:-4px}

.ecran{position:absolute;inset:0;z-index:6;display:grid;place-items:end center;background:rgba(10,8,14,.55)}
.feuille{scrollbar-width:thin;scrollbar-color:var(--trait) transparent;width:min(520px,100%);max-height:88%;overflow-y:auto;padding:18px 18px max(18px,env(safe-area-inset-bottom));border-radius:20px 20px 0 0;background:var(--plan)}
.feuille h2{font-size:20px;font-weight:700;margin-bottom:8px;overflow-wrap:anywhere}
.feuille .choix{display:flex;align-items:center;width:100%;min-height:52px;border-top:1px solid var(--trait);font-weight:550}
.piece{padding:12px 0;border-top:1px solid var(--trait)}
.piece .ligne{display:flex;align-items:center;gap:8px}
.piece .nom{flex:1;display:flex;align-items:center;gap:12px;min-height:48px}
.piece .nom>svg{color:var(--gris)}
.piece.ici .nom>svg,.piece.ici .nom b{color:var(--vif)}
.piece b{display:block;font-weight:650}
.piece small{display:block;color:var(--gris);font-size:13px}
.piece .grouper{background:var(--creux)}
.piece .grouper[aria-pressed=true]{background:var(--vif);color:var(--surv)}
.groupes{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 14px}
.groupes .puce{padding-right:16px}
.groupes .duo{display:flex;border-radius:22px;background:var(--creux)}
.groupes .duo .puce{min-height:44px;padding-right:4px}
.feuille .choix[aria-pressed=true]{color:var(--vif);font-weight:700}
.feuille .choix[role=switch]{justify-content:space-between}
.inter{width:46px;height:26px;border-radius:13px;background:var(--trait);padding:3px;flex:none}
.inter::after{content:"";display:block;width:20px;height:20px;border-radius:50%;background:#fff;transition:transform .15s}
[aria-checked=true] .inter{background:var(--vif)}[aria-checked=true] .inter::after{transform:translateX(20px)}
.durees-choix{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:12px 0}
.durees-choix button{min-height:48px;border-radius:10px;background:var(--creux);text-align:center;font-weight:650}
.feuille p{color:var(--gris)}
.saisie{width:100%;height:50px;padding:0 14px;border:0;border-radius:10px;background:var(--creux);font-size:16px;margin:8px 0 4px}
.feuille .bouton.fort{margin-top:12px}
.toast{position:absolute;z-index:8;left:50%;top:14px;transform:translateX(-50%);width:max-content;max-width:calc(100% - 32px);padding:12px 18px;border-radius:12px;background:var(--encre);color:var(--fond);font-weight:550;box-shadow:0 8px 30px rgba(0,0,0,.3);pointer-events:none}
.toast.erreur{background:#b3261e;color:#fff}
.toast:empty{display:none}

@container app (min-width:760px){
 .cadre{grid-template:"c p" minmax(0,1fr) "m m" auto/224px minmax(0,1fr)}
 .nav{display:none}
 .large{display:flex!important}
 .cote{grid-area:c;scrollbar-width:thin;scrollbar-color:var(--trait) transparent;display:flex;flex-direction:column;gap:4px;padding:18px 12px;overflow-y:auto;border-right:1px solid var(--trait)}
 .cote h3{font-size:13px;font-weight:600;color:var(--gris);margin:18px 12px 4px}
 .cote button{display:flex;align-items:center;gap:12px;min-height:46px;padding:4px 12px;border-radius:10px;font-weight:600}
 .cote button[aria-current=true]{background:var(--creux)}
 .cote button[aria-current=true] svg{color:var(--vif)}
 .cote small{display:block;color:var(--gris);font-weight:400;font-size:13px}
 .cote button>span{flex:1}
 .page{padding:24px 28px 32px}
 .page .puces.services{display:none}
 .puces,.rail{margin-inline:-28px;padding-inline:28px}
 .rail{scroll-padding:28px}
 .rail .tuile{width:168px}
 .grille{grid-template-columns:repeat(auto-fill,minmax(156px,1fr));gap:24px 18px}
 .reprises{grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}
 .vite{opacity:0;transform:translateY(6px);transition:.18s}
 .boite:hover .vite,.vite:focus-visible{opacity:1;transform:none}
 .fiche{grid-template-columns:auto minmax(0,1fr);justify-items:start;text-align:left;align-items:end;gap:28px}
 .fiche .pochette{width:210px;margin:0}
 .fiche h1{font-size:36px}
 .actions{justify-content:flex-start}
 .mini{grid-template-columns:minmax(0,1fr) minmax(260px,1.5fr) minmax(0,1fr);gap:20px;margin:0;border-radius:0;box-shadow:none;border-top:1px solid var(--trait);padding:10px 16px max(10px,env(safe-area-inset-bottom))}
 .mini .quoi .pochette{width:60px}
 .mini .fil{display:none}
 .mini .centre{display:grid}
 .mini .jouer{color:var(--surv)}
 .mini .avance{display:grid!important;grid-template-columns:auto minmax(0,1fr) auto;gap:10px;align-items:center}
 .mini .avance .durees{display:contents}
 .mini .avance time:first-of-type{order:-1}
 .mini .son{justify-content:flex-end}
 .mini .son input{max-width:130px}
 .ecran{place-items:center}.feuille{border-radius:20px}
 .scene{grid-template:"h h" auto "m l" minmax(0,1fr) "b l" auto/minmax(0,1fr) minmax(0,1fr);column-gap:48px;padding:12px 40px 28px}
 .scene .haut{grid-area:h}
 .milieu{grid-area:m}.bloc{grid-area:b}
 .scene>.file{grid-area:l}
 .lecteur .milieu>.art{display:block!important}
 .lecteur:not(.liste) .scene{grid-template:"h" auto "m" minmax(0,1fr) "b" auto/minmax(0,640px);justify-content:center}
}
.file .entete{display:flex;align-items:center;justify-content:space-between}
.file .piste{position:relative}
.file .piste .rond{color:var(--gris)}
.poignee{cursor:grab;touch-action:none}
.piste.tiree{z-index:2;background:var(--creux);backdrop-filter:blur(12px);box-shadow:0 6px 20px rgba(0,0,0,.25)}
.suite{margin:12px auto;padding:0 20px}
.aide{color:var(--gris);margin-bottom:16px;max-width:60ch}
.prog{display:flex;align-items:center;gap:12px;padding:10px 4px 10px 10px;margin-bottom:10px;border-radius:14px;background:var(--plan)}
.prog .pochette{width:56px;flex:none}
.prog .texte{flex:1}.prog b{display:block;font-weight:650}.prog small{display:block;color:var(--gris);font-size:13px}
.prog .alerte{color:var(--erreur,#b3261e);font-weight:600}.nuit .prog .alerte{color:#ffb4a9}
.prog.arret .pochette,.prog.arret .texte{opacity:.55}
.prog .rond[role=switch]{width:52px}
.formulaire label{display:block;color:var(--gris);font-size:13px;margin-top:10px}
.formulaire label .saisie{color:var(--encre)}
.formulaire h3{font-size:13px;font-weight:400;color:var(--gris);margin:14px 0 6px}
.formulaire .choix{margin-top:0}
.formulaire select option,.formulaire select optgroup{background:var(--plan);color:var(--encre)}
.bascules{display:flex;flex-wrap:wrap;gap:8px;margin-top:6px}
.bascules .puce{min-height:44px;min-width:44px;justify-content:center;border-radius:22px}
.deux{display:grid;grid-template-columns:1fr 1fr;gap:12px}

.app.glassy{--fond:#fbf5ec;--plan:rgba(255,252,247,.66);--creux:rgba(255,255,255,.72);--encre:#2a211a;--gris:rgba(42,33,26,.76);--trait:rgba(42,33,26,.16);--vif:#b04512;--surv:#fff;background:url("data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1600 1000' preserveAspectRatio='xMidYMid slice'><defs><linearGradient id='w' x2='1' y2='1'><stop stop-color='%23e2d6c5'/><stop offset='1' stop-color='%23b09b82'/></linearGradient><linearGradient id='f' x2='0' y2='1'><stop stop-color='%239b7d5d'/><stop offset='1' stop-color='%236e553e'/></linearGradient><radialGradient id='l'><stop stop-color='%23ffdca0'/><stop offset='1' stop-color='%23ffc878' stop-opacity='0'/></radialGradient><pattern id='p' width='26' height='9' patternUnits='userSpaceOnUse'><path d='M0 0h13v9H0z' fill='%23a08568'/></pattern><filter id='b'><feGaussianBlur stdDeviation='5'/></filter></defs><path d='M0 0h1600v1000H0z' fill='url(%23w)'/><g filter='url(%23b)'><path d='M900 0h500v640H900z' fill='url(%23p)'/><path d='M90 60h430v560H90z' fill='%238b7258'/><path d='M106 76h194v528H106zM312 76h194v528H312z' fill='%23eaeee6'/><path d='M106 604V470q90-70 194 0v134zM312 604V450q100-40 194 40v114z' fill='%2398a57f'/><path d='M0 0h110q-40 330 0 660H0zM500 0h120q-60 330 10 660H510z' fill='%23f1e8da'/><path d='M0 640h1600v360H0z' fill='url(%23f)'/><ellipse cx='760' cy='860' rx='620' ry='110' fill='%23d8c8b0'/><rect x='460' y='520' width='700' height='250' rx='46' fill='%238a705a'/><rect x='560' y='545' width='150' height='110' rx='24' fill='%23d58a4c'/><rect x='890' y='545' width='160' height='110' rx='24' fill='%23efe4d2'/><path d='M1240 600h320v130h-320z' fill='%235e4733'/><path d='M1330 430h16v170h-16z' fill='%234a3829'/><path d='M1270 440l30-120h76l30 120z' fill='%23ffe3b3'/><circle cx='1338' cy='390' r='330' fill='url(%23l)'/><path d='M1490 600q-90-190-50-300 50 90 60 200 20-150 90-210 0 170-60 310z' fill='%235f6b48'/></g></svg>") center / cover no-repeat #a08b72}
.glassy .page{background:linear-gradient(140deg,rgba(255,250,242,.74),rgba(240,228,211,.62));backdrop-filter:blur(22px);-webkit-backdrop-filter:blur(22px)}
.glassy .cote,.glassy .nav{background:rgba(255,250,242,.7);backdrop-filter:blur(22px);-webkit-backdrop-filter:blur(22px);border-color:rgba(255,255,255,.5)}
.glassy .mini{background:rgba(255,250,242,.84);backdrop-filter:blur(22px);-webkit-backdrop-filter:blur(22px);border:1px solid rgba(255,255,255,.55);box-shadow:0 4px 18px rgba(60,40,22,.12)}
.glassy .pochette{border-radius:16px}.glassy .piste .pochette{border-radius:10px}.glassy .tuile.artiste .pochette{border-radius:50%}.glassy .reprise .pochette{border-radius:0}
.glassy .reprise,.glassy .prog{border-radius:16px;border:1px solid rgba(255,255,255,.5)}
.glassy .recherche{border-radius:25px}.glassy .cote button{border-radius:16px}
.glassy .feuille{background:#f8f0e4;--creux:#fff}
.glassy .ecran{background:rgba(52,39,28,.42)}
.glassy .toast{background:rgba(52,39,28,.94);color:#fff}.glassy .toast.erreur{background:#9a2b12}
.glassy .lecteur{background:#eadfce;color:#2a211a;--gris:rgba(42,33,26,.78);--creux:rgba(255,255,255,.72);--trait:rgba(42,33,26,.2);--vif:#b04512;--c:#d9622a;--r:rgba(42,33,26,.16);--surv:#fff}
.glassy .lecteur .voile{background:linear-gradient(rgba(252,246,237,.8),rgba(243,232,216,.88))}
.glassy .art{border-radius:22px;box-shadow:0 18px 50px rgba(50,33,18,.28)}
.glassy .scene .commandes .rond:not(.jouer){background:var(--creux)}
.glassy .scene .commandes .rond[aria-pressed=true]{background:var(--vif);color:#fff}
@container app (min-width:760px){.glassy .cadre{padding:14px;gap:12px}.glassy .page,.glassy .cote,.glassy .mini{border-radius:28px;border:1px solid rgba(255,255,255,.5)}}
.disques{display:flex;gap:16px;overflow-x:auto;margin:0 -16px;padding:2px 16px 6px;scrollbar-width:none}
.disques::-webkit-scrollbar{display:none}
.disques button{flex:none;width:76px;display:grid;justify-items:center;gap:6px;text-align:center;font-size:13px}
.disques .logo,.disques .sans{width:64px;height:64px;border-radius:50%}
.disques .sans{display:grid;place-items:center;background:var(--creux)}
.disques span{max-width:100%}
.prereglages{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px}
.prereglage{display:flex;align-items:center;gap:4px;border-radius:12px;background:var(--plan)}
.prereglage>button:first-child{flex:1;display:flex;align-items:center;gap:12px;min-height:64px;padding:8px 0 8px 10px}
.prereglage .pochette{width:48px;flex:none;border-radius:8px}
.prereglage b{display:block;font-weight:650}.prereglage small{display:block;color:var(--gris);font-size:13px}
.prereglage .texte{flex:1}
.source{display:flex;align-items:center;gap:12px;min-height:52px;font-weight:600}
.source .sans{width:44px;height:44px;border-radius:50%;display:grid;place-items:center;background:var(--plan)}
small.origine,.tuile small.origine,.feuille .entete small.origine{display:flex;align-items:center;gap:6px}
.origine .logo{width:16px;height:16px;box-shadow:none}
.origine span{flex:1}
.feuille .entete{display:flex;align-items:center;gap:12px;margin-bottom:10px}
.feuille .entete .pochette{width:56px;flex:none;border-radius:8px}
.feuille .entete h2{margin:0;font-size:18px}
.feuille .entete small{display:block;color:var(--gris)}
.feuille h3{font-size:13px;font-weight:600;color:var(--gris);margin:18px 0 4px}
.feuille .choix>svg{margin-right:12px;color:var(--gris)}
.feuille .choix>.dit{flex:1}
.reglage{padding:10px 0;border-top:1px solid var(--trait)}
.reglage .ligne{display:flex;justify-content:space-between;font-weight:550}
.reglage output{color:var(--gris);font-variant-numeric:tabular-nums}
.pilule{display:flex;border-radius:23px;overflow:hidden;background:var(--vif);color:var(--surv);max-width:100%}
.pilule .bouton{border-radius:0;background:none;color:inherit}
.pilule .bouton span{max-width:180px}
.pilule .ou{display:grid;place-items:center;width:46px;border-left:1px solid color-mix(in srgb,var(--surv) 35%,transparent)}
.halo{display:none}

.app.sonos{--fond:#d9dade;--plan:#f1f2f4;--creux:#c8cacf;--encre:#0b0b0c;--gris:#51545b;--trait:#c2c4ca;--vif:#0b0b0c;--surv:#fff}
.app.sonos.nuit{--fond:#121213;--plan:#28292b;--creux:#38393c;--encre:#fff;--gris:#b2b4b9;--trait:#3a3b3e;--vif:#fff;--surv:#0b0b0c}
.sonos .pochette{border-radius:6px}.sonos .tuile.artiste .pochette{border-radius:50%}
.sonos .tete h1{font-size:30px}
.sonos .mini{--encre:#fff;--gris:rgba(255,255,255,.74);--trait:rgba(255,255,255,.28);--creux:rgba(255,255,255,.16);--vif:#fff;--surv:#0b0b0c;color:#fff;background:var(--teinte-art,#2b3437);border-radius:12px;transition:background .6s}
.sonos .lecteur .voile{background:linear-gradient(rgba(10,14,16,.52),rgba(8,10,12,.8))}
.sonos .art{border-radius:10px}
.sonos .page{position:relative}
.sonos .halo{display:block;position:absolute;inset:0 0 auto;height:420px;overflow:hidden;pointer-events:none;-webkit-mask:linear-gradient(#000 35%,transparent);mask:linear-gradient(#000 35%,transparent)}
.sonos .halo img{width:100%;height:100%;object-fit:cover;filter:blur(60px) saturate(1.2);transform:scale(1.3);opacity:.6}
.sonos .page>*:not(.halo){position:relative}
@container app (min-width:760px){
 .disques{margin-inline:-28px;padding-inline:28px;gap:22px}
 .sonos .mini{margin:0 16px 14px;border:0;padding:10px 16px}
 .sonos .cote{border-right:0}
 .sonos .cote button[aria-current=true]{background:var(--plan)}
}
@media(hover:none){.vite{opacity:1!important;transform:none!important}}
@container app (max-width:759px){.scene>.file{grid-area:2/1}.lecteur.liste .milieu{visibility:hidden}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
`;

class SonosCatalogueLecteur extends HTMLElement {
  setConfig(brut) {
    const config = reglages(brut);
    if (config.enceintes && !Array.isArray(config.enceintes)) throw new Error(tr("\"speakers\" must be a list"));
    if (config.groupes && !Array.isArray(config.groupes)) throw new Error(tr("\"groups\" must be a list"));
    if (config.theme && !["classic", "glassy", "sonos"].includes(config.theme)) throw new Error(tr("\"theme\" must be classic, glassy or sonos"));
    if (config.choix_musique && !["inline", "popup", "hidden"].includes(config.choix_musique)) throw new Error(tr("\"choose_music\" must be inline, popup or hidden"));
    if (config.rangees && !(Array.isArray(config.rangees) && config.rangees.every((x) => RANGEES.includes(x)))) throw new Error(tr("\"home_sections\" must be a list of: {x}", { x: RANGEES.join(", ") }));
    this._config = config;
    this._groupesConfig = (config.groupes || []).map((g) => ({
      nom: String(g.nom || tr("Group")), fixe: true,
      pieces: (g.enceintes || []).map((e) => (typeof e === "string" ? { entity: e } : { entity: e.entity, volume: e.volume })),
    }));
    this._enceintes = (config.enceintes || []).map((e) => (typeof e === "string" ? { entity: e } : e));
  }
  static getStubConfig() { return {}; }
  getCardSize() { return 12; }
  getGridOptions() { return { columns: "full", min_columns: 6 }; }

  set hass(hass) {
    const avant = this._hass;
    this._hass = hass;
    if (!this._pret) { parler(hass); return this._demarrer(); }
    if (avant?.themes !== hass.themes) this._theme();
    if (this._onglet === "auto" && this._progs && this._progsCle !== this._cleProgs()) this._chargerProgs();
    if (this._enceintes.some((e) => avant?.states[e.entity] !== hass.states[e.entity])) this._actualiser();
  }

  connectedCallback() {
    this._mesurer = () => {
      if (!this._app) return;
      const haut = Math.max(0, this.getBoundingClientRect().top + (window.scrollY || 0));
      // Dans une vue « panneau », la carte remplit l'ecran ; ailleurs elle garde une hauteur utile.
      const place = window.innerHeight - haut;
      this._app.style.height = `${place >= 480 ? place : Math.max(480, Math.min(760, window.innerHeight - 72))}px`;
    };
    window.addEventListener("resize", this._mesurer);
    this._horloge = setInterval(() => this._temps(), 1000);
    requestAnimationFrame(this._mesurer);
    setTimeout(this._mesurer, 400);
    if (this._active) this._arriver(); // Home Assistant garde les vues deja ouvertes
  }
  _arriver() {
    const e = arrivee;
    arrivee = null;
    if (e && e !== this._active && this._enceintes.some((x) => x.entity === e)) this._activer(e);
    if (this._pageDuLien()) this._ouvrirDepart();
  }
  disconnectedCallback() {
    window.removeEventListener("resize", this._mesurer);
    clearInterval(this._horloge);
  }

  /* ---------- demarrage ---------- */
  async _demarrer() {
    this._pret = true;
    this._pile = [];
    this._onglet = "accueil";
    this._ouvertes = new Set();
    this._pages = new Map();
    this._perso = { favoris: [], groupes: [], prereglages: [] };
    this._cherchees = new Set();
    this._refs = { titre: [], qui: [], art: [], jouer: [], pos: [], ecoule: [], duree: [], vol: [], muet: [], melange: [], repete: [], saut: [], ou: [] };
    this.attachShadow({ mode: "open" });
    this._page = el("main", { class: "page" });
    this._nav = el("nav", { class: "nav", "aria-label": tr("Navigation") });
    this._cote = el("nav", { class: "cote", "aria-label": tr("Menu") });
    this._toast = el("div", { class: "toast", role: "status" });
    this._champ = el("input", {
      type: "search", id: "recherche", "aria-label": tr("Search"), autocomplete: "off", enterkeyhint: "search",
      oninput: () => this._saisie(),
      onkeydown: (e) => { e.stopPropagation(); if (e.key === "Enter") { this._champ.blur(); this._saisie(0); } },
    });
    this._effacer = el("button", { class: "rond", "aria-label": tr("Clear"), hidden: true, onclick: () => { this._champ.value = ""; this._saisie(0); this._champ.focus(); } }, icone("croix"));
    this._barre = el("div", { class: "recherche" }, icone("loupe"), this._champ, this._effacer);
    this._lecteur = this._creerLecteur();
    this._app = el("div", { class: "app" },
      el("div", { class: "cadre" }, this._cote, this._page, this._creerMini(), this._nav), this._lecteur, this._toast);
    this.shadowRoot.append(el("style", {}, STYLE), this._app);
    this._theme();
    this._mesurer?.();
    await this._charger();
  }

  /* « theme » dans la carte l'impose ; sinon c'est le choix fait sur cet appareil. */
  _nomTheme() { return this._config.theme || lireMem("theme", "classic"); }
  _theme() {
    const nom = this._nomTheme(), glassy = nom === "glassy";
    this._app?.classList.toggle("glassy", glassy);
    this._app?.classList.toggle("sonos", nom === "sonos");
    this._app?.classList.toggle("nuit", !glassy && this._hass.themes?.darkMode !== false);
  }
  _panneDe(e, defaut) { return expliquer(this._hass, e) || defaut; }
  _ws(type, donnees = {}) { return this._hass.callWS({ type: `sonos_catalogue/${type}`, ...(this._service ? { service: this._service.id } : {}), ...donnees }); }

  /* Le catalogue, avec les comptes choisis par cet utilisateur. */
  async _lireAccueil() { return separerComptes(await this._ws("accueil"), this._perso.comptes); }

  async _charger() {
    this._squelette();
    await this._chargerPerso();
    try { this._accueil = await this._lireAccueil(); } catch (e) {
      return this._message(this._panneDe(e, tr("Catalogue unavailable")), () => this._charger());
    }
    this._enceintes = enceintesPermises(this._accueil, this._config);
    if (this._sansEnceinte(this._page)) return;
    const ids = this._enceintes.map((e) => e.entity);
    const garde = lireMem("enceinte");
    this._active = ids.includes(garde) ? garde : ids.find((i) => this._hass.states[i]?.state === "playing") || ids[0];
    arrivee = null;
    const s = this._accueil.services;
    this._actualiser();
    this._service = s.find((x) => x.cle === lireMem("service")) || s[0];
    this._ouvrirDepart();
    this._chargerSonos();
    this._chargerCompte();
    // Lire les autres services d'avance : en changer devient immediat.
    setTimeout(async () => { for (const x of [...s]) if (x !== this._service) await this._decouvrir(x); this._rafraichirAccueil(); }, 1500);
  }

  /* ---------- page de depart : le lien, puis le choix de l'utilisateur, puis celui de la carte ---------- */
  _pageDuLien() { return new URLSearchParams(window.location.search).get("sonos_start"); }
  _ouvrirDepart() {
    const voulue = this._pageDuLien() || this._perso.debut || this._config.page || "home";
    const service = this._accueil.services.find((s) => s.cle === voulue || simple(s.nom) === simple(voulue));
    if (service) return this._montrerService(service);
    this._onglet = "accueil";
    this._fermerLecteur();
    this._choisirService(this._service);
    this._page.scrollTop = 0;
    if (voulue !== "home") this._dire(tr("{x} is not available: here is the home page.", { x: NOMS[voulue] || voulue }));
    return undefined;
  }
  _choixDepart() {
    const choix = [...(this._config.page ? [["", tr("Default")]] : []), ["home", tr("Home")], ...this._accueil.services.map((s) => [s.cle, s.nom])];
    const actuel = this._perso.debut || (this._config.page ? "" : "home");
    if (!choix.some(([v]) => v === actuel)) choix.push([actuel, NOMS[actuel] || actuel]); // service absent : le choix est garde
    return el("div", { class: "bascules", role: "group", "aria-label": tr("Open the player on") }, choix.map(([v, t]) => el("button", { class: "puce", "aria-pressed": String(v === actuel), onclick: async (e) => {
      const b = e.currentTarget;
      await this._modifierPerso((p) => { p.debut = v === "home" && !this._config.page ? "" : v; }, tr("Start page saved"));
      const garde = this._perso.debut || (this._config.page ? "" : "home");
      if (garde === v) [...b.parentNode.children].forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    } }, t)));
  }

  /* ---------- enceintes ---------- */
  _etat(id) { return this._hass.states[id]; }
  _nom(id) { return this._enceintes.find((e) => e.entity === id)?.nom || this._etat(id)?.attributes.friendly_name || id; }
  _groupe(id = this._active) {
    const m = (this._etat(id)?.attributes.group_members || []).filter((x) => this._etat(x));
    return m.length ? m : [id].filter(Boolean);
  }
  _chef() { return this._groupe()[0]; }
  _nomGroupe() {
    const g = this._groupe();
    if (!g.length) return tr("No speaker");
    if (g.length > 1 && g.length === this._enceintes.length) return tr("Whole home");
    return g.length > 2 ? `${this._nom(this._active)} + ${g.length - 1}` : g.map((x) => this._nom(x)).join(" + ");
  }
  _activer(id) { this._active = id; garder("enceinte", id); this._fileCle = null; this._base = null; this._actualiser(); }

  async _agir(domaine, action, donnees, cible) {
    try { return await this._hass.callService(domaine, action, donnees, { entity_id: cible }); } catch (e) { this._dire(this._panneDe(e, tr("Command refused")), true); }
  }
  _media(action, donnees = {}) { return this._agir("media_player", action, donnees, this._chef()); }

  _grouper(id) {
    const g = this._groupe();
    if (!g.includes(id)) return this._agir("media_player", "join", { group_members: [id] }, this._chef());
    if (g.length < 2) return undefined;
    if (id === this._active) this._activer(g.find((x) => x !== id && this._enceintes.some((e) => e.entity === x)) || id);
    return this._agir("media_player", "unjoin", {}, id);
  }

  /* ---------- etat de lecture ---------- */
  _infos() {
    const e = this._etat(this._chef());
    const a = e?.attributes || {};
    const absent = !e || e.state === "unavailable";
    const connu = a.media_title || a.media_channel || "";
    const joue = e?.state === "playing" || e?.state === "buffering";
    // Lancee par Alexa, une musique peut ne donner aucun titre : elle se commande quand meme.
    // En pause, Home Assistant dit alors « idle » : seule son adresse montre qu'elle attend.
    const muette = !absent && !connu && (joue || !!a.media_playlist || /^https?:/.test(a.media_content_id || ""));
    const titre = connu || (muette ? a.media_playlist || (joue ? tr("Playing") : tr("Paused")) : "");
    const radio = !a.media_duration && !!a.media_channel;
    const memoire = lireMem("pochettes", {});
    return {
      absent, titre, radio, joue, muette,
      qui: a.media_artist || (radio ? (a.media_channel !== titre ? a.media_channel : tr("Live radio")) : a.media_album_name || ""),
      image: this._secours?.get(a.media_content_id) || a.entity_picture || memoire[a.media_channel] || memoire[titre] || "",
      duree: a.media_duration || 0, position: a.media_position || 0, vu: a.media_position_updated_at,
      melange: !!a.shuffle, repete: a.repeat || "off", rang: a.queue_position, taille: a.queue_size,
    };
  }

  _actualiser() {
    if (!this._active) return;
    const i = this._i = this._infos();
    const r = this._refs;
    const titre = i.absent ? tr("Speaker unavailable") : i.titre || tr("Nothing playing");
    r.titre.forEach((n) => { n.textContent = titre; });
    r.qui.forEach((n) => { n.textContent = i.titre ? i.qui : tr("Pick some music"); });
    r.ou.forEach((n) => { n.textContent = this._nomGroupe(); });
    this._page?.querySelectorAll("[data-ou]").forEach((n) => { n.textContent = this._nomGroupe(); });
    r.jouer.forEach((n) => {
      n.replaceChildren(icone(i.joue ? "pause" : "lire"));
      n.setAttribute("aria-label", i.joue ? tr("Pause") : tr("Play"));
      n.disabled = i.absent || !i.titre;
    });
    r.saut.forEach((n) => { n.disabled = i.radio || i.muette || !i.titre; });
    r.melange.forEach((n) => { n.setAttribute("aria-pressed", String(i.melange)); n.disabled = i.radio || i.muette || !i.titre; });
    r.repete.forEach((n) => {
      n.setAttribute("aria-pressed", String(i.repete !== "off"));
      n.setAttribute("aria-label", { off: tr("Repeat"), all: tr("Repeat: whole queue"), one: tr("Repeat: this track") }[i.repete]);
      n.replaceChildren(icone("repete"), i.repete === "one" ? el("small", { style: "position:absolute;font-size:10px;font-weight:800" }, "1") : "");
      n.disabled = i.radio || i.muette || !i.titre;
    });
    if (i.radio && !i.image) this._chercherPochette(i.titre);
    const secourir = this._secoursDe(this._chef(), i);
    if (!i.image) secourir();
    this._lecteur.classList.toggle("anime", i.joue && this._anime());
    this._marquerMinuterie();
    if (i.image !== this._image) {
      this._image = i.image;
      r.art.forEach((n) => this._remplir(n, i.image, secourir));
      this._ambiance(i.image);
    }
    if (!this._glisse) {
      const g = this._groupe();
      const v = g.reduce((s, x) => s + (this._etat(x)?.attributes.volume_level || 0), 0) / (g.length || 1);
      r.vol.forEach((n) => this._regler(n, v * 100));
      const muet = g.every((x) => this._etat(x)?.attributes.is_volume_muted);
      r.muet.forEach((n) => { n.replaceChildren(icone(muet ? "muet" : "volume")); n.setAttribute("aria-label", muet ? tr("Unmute") : tr("Mute")); n.dataset.muet = muet ? "1" : ""; });
    }
    this._temps();
    this._dessinerCote();
    this._marquer();
    if (this._feuillePieces && !this._glisse) this._dessinerPieces();
    if (this._lecteur.classList.contains("ouvert") && this._lecteur.classList.contains("liste")) this._chargerFile();
  }

  _regler(n, v) { n.value = v; n.style.setProperty("--p", `${n.max > 0 ? (v / n.max) * 100 : 0}%`); }

  _temps() {
    const i = this._i;
    if (!i || this._cherchePos) return;
    let s = i.position;
    if (i.joue && i.vu) s += Math.max(0, (Date.now() - Date.parse(i.vu)) / 1000);
    if (i.duree) s = Math.min(s, i.duree);
    const r = this._refs;
    r.pos.forEach((n) => { n.max = i.duree || 1; n.disabled = !i.duree; this._regler(n, i.duree ? s : 0); });
    r.ecoule.forEach((n) => { n.textContent = i.duree ? temps(s) : ""; });
    r.duree.forEach((n) => { n.textContent = i.duree ? temps(i.duree) : i.radio ? tr("Live") : ""; });
    if (this._fil) this._fil.style.width = i.duree ? `${(s / i.duree) * 100}%` : "0";
  }

  /* Fond colore tire de la pochette : l'image reduite a quelques pixels, puis etiree. */
  _ambiance(url) {
    this._teinter(url);
    const c = this._toile, x = c.getContext("2d");
    const vide = () => { const g = x.createLinearGradient(0, 0, c.width, c.height); g.addColorStop(0, "#6b3550"); g.addColorStop(1, "#24304f"); x.fillStyle = g; x.fillRect(0, 0, c.width, c.height); };
    if (!sur(url)) return vide();
    const img = new Image();
    img.onload = () => { if (this._image === url) { x.imageSmoothingQuality = "high"; x.filter = "saturate(1.5)"; x.drawImage(img, 0, 0, c.width, c.height); x.filter = "none"; } };
    img.onerror = () => { if (this._image === url) vide(); };
    img.src = url;
  }

  /* Couleur moyenne de la pochette, assombrie pour que le texte blanc reste lisible. */
  _teinter(url) {
    const poser = (c) => this._app?.style.setProperty("--teinte-art", c);
    if (!sur(url)) return poser("#2b3437");
    const img = new Image();
    img.onload = () => {
      if (this._image !== url) return;
      try {
        const x = Object.assign(document.createElement("canvas"), { width: 1, height: 1 }).getContext("2d");
        x.drawImage(img, 0, 0, 1, 1);
        const [r, v, b] = x.getImageData(0, 0, 1, 1).data;
        const k = Math.min(0.62, 62 / Math.max(1, 0.3 * r + 0.59 * v + 0.11 * b));
        poser(`rgb(${[r, v, b].map((n) => Math.round(n * k + 8)).join(",")})`);
      } catch (_) { poser("#2b3437"); } // image d'un autre site : ses couleurs ne se lisent pas
    };
    img.onerror = () => { if (this._image === url) poser("#2b3437"); };
    img.src = url;
    return undefined;
  }
  /* Service dont vient la musique en cours, d'apres l'adresse lue par l'enceinte. */
  _origine(id = this._chef()) {
    const n = /[?&]sid=(\d+)/.exec(this._etat(id)?.attributes.media_content_id || "")?.[1];
    const compte = /[?&]sn=(\d+)/.exec(this._etat(id)?.attributes.media_content_id || "")?.[1];
    const memes = n ? (this._accueil?.tous || []).filter((s) => String(s.numero) === n) : [];
    return memes.find((s) => s.id.endsWith(`@${compte}`)) || memes.find((s) => s.defaut);
  }

  /* ---------- composants de lecture ---------- */
  _creerCommandes(complet) {
    const r = this._refs;
    const b = (liste, nom, label, action, classe = "") => {
      const n = el("button", { class: `rond ${classe}`, "aria-label": label, onclick: action }, icone(nom));
      if (liste) r[liste].push(n);
      return n;
    };
    return [
      complet && b("melange", "melange", tr("Shuffle play"), () => this._media("shuffle_set", { shuffle: !this._i.melange })),
      b("saut", "precedent", tr("Previous track"), () => this._media("media_previous_track")),
      b("jouer", "lire", tr("Play"), () => this._media(this._i.joue ? "media_pause" : "media_play"), "jouer"),
      b("saut", "suivant", tr("Next track"), () => this._media("media_next_track")),
      complet && b("repete", "repete", tr("Repeat"), () => this._media("repeat_set", { repeat: { off: "all", all: "one", one: "off" }[this._i.repete] })),
    ];
  }

  /* Home Assistant ne dit rien quand l'enceinte refuse : le lui demander avant. */
  async _avancer(position) {
    let possible = true;
    try { ({ possible } = await this._ws("avance", { enceinte: this._chef() })); } catch (_) { /* essayer quand meme */ }
    return possible ? this._media("media_seek", { seek_position: position }) : this._dire(tr("You cannot move within this music: it was started by Alexa or another app."), true);
  }

  _creerAvance(classe = "") {
    const pos = el("input", {
      type: "range", min: 0, max: 1, value: 0, step: 1, "aria-label": tr("Position in the track"),
      oninput: () => { this._cherchePos = true; this._regler(pos, +pos.value); this._refs.ecoule.forEach((n) => { n.textContent = temps(pos.value); }); },
      onchange: async () => { await this._avancer(+pos.value); setTimeout(() => { this._cherchePos = false; this._temps(); }, 700); },
    });
    const a = el("time"), d = el("time");
    this._refs.pos.push(pos); this._refs.ecoule.push(a); this._refs.duree.push(d);
    return el("div", { class: `avance ${classe}` }, pos, el("div", { class: "durees" }, a, d));
  }

  /* Un curseur pour le groupe (ecart entre pieces conserve) ou pour une seule piece. */
  _creerVolume(membres, label) {
    let base, dernier = 0, relache;
    const envoyer = () => {
      const delta = n.value / 100 - base.moyenne;
      for (const [id, v] of Object.entries(base.vol)) this._agir("media_player", "volume_set", { volume_level: +borne(v + delta).toFixed(2) }, id);
      dernier = Date.now();
    };
    const n = el("input", {
      type: "range", min: 0, max: 100, step: 1, "aria-label": label,
      oninput: () => {
        clearTimeout(relache);
        if (!base) {
          const vol = Object.fromEntries(membres().map((x) => [x, this._etat(x)?.attributes.volume_level || 0]));
          const l = Object.values(vol);
          base = { vol, moyenne: l.reduce((a, b) => a + b, 0) / (l.length || 1) };
        }
        this._glisse = true;
        this._regler(n, +n.value);
        if (Date.now() - dernier > 250) envoyer();
      },
      onchange: () => {
        if (base) envoyer();
        base = null;
        relache = setTimeout(() => { this._glisse = false; this._actualiser(); }, 1200);
      },
    });
    return n;
  }

  _creerSon(classe = "") {
    const v = this._creerVolume(() => this._groupe(), tr("Volume"));
    const m = el("button", { class: "rond", "aria-label": tr("Mute"), onclick: () => this._groupe().forEach((x) => this._agir("media_player", "volume_mute", { is_volume_muted: !m.dataset.muet }, x)) }, icone("volume"));
    this._refs.vol.push(v); this._refs.muet.push(m);
    return el("div", { class: `son ${classe}` }, m, v);
  }

  _creerMini() {
    const t = el("b", { class: "coupe" }), q = el("small", { class: "coupe" }), a = el("span", { class: "pochette" }, icone("note"));
    this._refs.titre.push(t); this._refs.qui.push(q); this._refs.art.push(a);
    this._fil = el("i");
    const son = this._creerSon("large");
    son.append(
      el("button", { class: "rond", "aria-label": tr("Queue"), onclick: () => this._ouvrirLecteur(true) }, icone("file")),
      el("button", { class: "rond", "aria-label": tr("Speakers"), onclick: () => this._ouvrirPieces() }, icone("enceinte")));
    return el("div", { class: "mini" },
      el("button", { class: "quoi", "aria-label": tr("Open the player"), onclick: () => this._ouvrirLecteur() }, a, el("span", {}, t, q)),
      el("div", { class: "centre" }, el("div", { class: "commandes" }, this._creerCommandes(false)), this._creerAvance("large")),
      son, el("div", { class: "fil" }, this._fil));
  }

  _creerLecteur() {
    const t = el("h1"), q = el("p", { class: "qui coupe" }), a = el("div", { class: "pochette art" }, icone("note")), ou = el("span", { class: "coupe" });
    this._refs.titre.push(t); this._refs.qui.push(q); this._refs.art.push(a); this._refs.ou.push(ou);
    this._toile = el("canvas", { width: 6, height: 6 });
    this._file = el("div", { class: "file" });
    this._boutonFile = el("button", { class: "rond", "aria-label": tr("Queue"), "aria-pressed": "false", onclick: () => this._montrerFile(!this._lecteur.classList.contains("liste")) }, icone("file"));
    const milieu = el("div", { class: "milieu" }, a);
    let depart = null;
    milieu.addEventListener("touchstart", (e) => { depart = [e.touches[0].clientX, e.touches[0].clientY]; }, { passive: true });
    milieu.addEventListener("touchend", (e) => {
      if (!depart) return;
      const dx = e.changedTouches[0].clientX - depart[0], dy = e.changedTouches[0].clientY - depart[1];
      depart = null;
      if (dy > 80 && dy > Math.abs(dx)) this._fermerLecteur();
      else if (Math.abs(dx) > 80 && !this._i?.radio) this._media(dx < 0 ? "media_next_track" : "media_previous_track");
    }, { passive: true });
    return el("section", { class: "lecteur", role: "dialog", "aria-label": tr("Now playing"), onkeydown: (e) => { if (e.key === "Escape") this._fermerLecteur(); } },
      this._toile, el("div", { class: "voile" }),
      el("div", { class: "scene" },
        el("div", { class: "haut" },
          el("button", { class: "rond", "aria-label": tr("Close the player"), onclick: () => this._fermerLecteur() }, icone("bas")),
          el("button", { class: "ou", onclick: () => this._ouvrirPieces() }, icone("enceinte"), ou),
          el("div", { style: "display:flex" }, this._boutonMinuterie = el("button", { class: "rond", "aria-label": tr("More options"), "aria-pressed": "false", onclick: () => this._ouvrirOptions() }, icone("points")), this._boutonFile)),
        milieu, this._file,
        el("div", { class: "bloc" }, t, q, this._creerAvance(), el("div", { class: "commandes" }, this._creerCommandes(true)), this._creerSon())));
  }

  _ouvrirLecteur(file) {
    this._lecteur.classList.add("ouvert");
    this._montrerFile(file ?? this._app.clientWidth >= 760);
    this._lecteur.querySelector("button").focus({ preventScroll: true });
  }
  _fermerLecteur() { this._lecteur.classList.remove("ouvert"); }
  _montrerFile(oui) {
    this._lecteur.classList.toggle("liste", oui);
    this._boutonFile.setAttribute("aria-pressed", String(oui));
    if (oui) { this._fileCle = null; this._chargerFile(); }
  }

  /* ---------- file d'attente ---------- */
  async _chargerFile() {
    if (this._deplace) return;
    const chef = this._chef(), i = this._i;
    const cle = `${chef}|${i.taille}|${i.rang}|${i.titre}|${i.radio}`;
    if (cle === this._fileCle) return;
    this._fileCle = cle;
    if (this._fileChef !== chef) { this._fileChef = chef; this._fileNombre = 150; }
    if (i.radio) return this._file.replaceChildren(el("div", { class: "vide" }, tr("A radio is playing: there is no queue.")));
    const courant = (i.rang || 0) - 1; // HA compte a partir de 1, les actions a partir de 0
    const debut = Math.max(0, courant - 5);
    let r;
    try { r = await this._ws("file", { enceinte: chef, debut, nombre: this._fileNombre }); } catch (e) {
      if (this._fileCle === cle) { this._fileCle = null; this._file.replaceChildren(el("div", { class: "vide" }, this._panneDe(e, tr("Queue unavailable")))); }
      return;
    }
    if (this._fileCle !== cle || this._deplace) return;
    if (r.ailleurs) return this._file.replaceChildren(el("div", { class: "vide" }, tr("This music was started by another app or by voice: its queue is not available here.")));
    if (!r.titres.length) return this._file.replaceChildren(el("div", { class: "vide" }, tr("The queue is empty.")));
    this._arts = this._arts || new Map(); // garder la meme adresse evite de recharger chaque pochette
    const reste = r.total - debut - r.titres.length, defile = this._file.scrollTop;
    this._file.replaceChildren(
      el("div", { class: "entete" }, el("h2", { style: "flex:1" }, `${tr("Queue")} · ${nombre(r.total)}`),
        el("button", { class: "rond", "aria-label": tr("Save as a Sonos playlist"), title: tr("Save as a Sonos playlist"), onclick: () => this._enregistrerFile(chef) }, icone("enregistrer")),
        el("button", { class: "rond", "aria-label": tr("Clear the queue"), title: tr("Clear the queue"), onclick: () => this._viderFile(chef) }, icone("vider"))),
      ...r.titres.map((t, k) => {
        const n = debut + k;
        if (t.cle) { if (!this._arts.has(t.cle)) this._arts.set(t.cle, t.image); t.image = this._arts.get(t.cle); }
        const nom = t.titre || tr("Unknown track");
        const ligne = el("div", { class: `piste${n === courant ? " actif" : ""}`, "data-n": n },
          el("button", { class: "corps", "aria-label": tr("Play {x}", { x: nom }), onclick: () => this._agir("sonos", "play_queue", { queue_position: n }, chef) },
            this._pochette(t), el("span", { class: "texte" }, el("b", { class: "coupe" }, nom), el("small", { class: "coupe" }, t.artiste))),
          n !== courant && el("button", { class: "rond", "aria-label": tr("Remove {x}", { x: nom }), onclick: async () => { await this._agir("sonos", "remove_from_queue", { queue_position: n }, chef); setTimeout(() => this._rechargerFile(), 600); } }, icone("croix")));
        const poignee = el("button", { class: "rond poignee", "aria-label": tr("Move {x} (up and down arrows)", { x: nom }), onkeydown: (e) => {
          const vers = n + ({ ArrowUp: -1, ArrowDown: 1 }[e.key] || 0);
          if (vers === n) return;
          e.preventDefault();
          if (vers >= 0 && vers < r.total) this._deplacer(chef, n, vers, t.titre, true);
        } }, icone("poignee"));
        poignee.addEventListener("pointerdown", (e) => this._tirer(e, poignee, ligne, (vers) => this._deplacer(chef, n, vers, t.titre)));
        ligne.append(poignee);
        return ligne;
      }),
      reste > 0 && this._fileNombre < 500 ? el("button", { class: "bouton suite", onclick: () => { this._fileNombre = Math.min(500, this._fileNombre + 150); this._rechargerFile(); } }, tr("Show more")) : reste > 0 ? el("div", { class: "vide" }, tr("and {n} more tracks", { n: reste })) : "");
    this._file.scrollTop = defile;
    if (this._viser !== undefined) { this._file.querySelector(`[data-n="${this._viser}"] .poignee`)?.focus(); this._viser = undefined; }
  }
  _rechargerFile() { this._fileCle = null; return this._chargerFile(); }

  /* Glisser un titre avec sa poignee : les autres s'ecartent, l'ordre part au relachement. */
  _tirer(e, poignee, ligne, fin) {
    if (e.button || this._deplace) return;
    e.preventDefault();
    poignee.setPointerCapture(e.pointerId);
    this._deplace = true;
    const boite = this._file, lignes = [...boite.querySelectorAll(".piste")], de = lignes.indexOf(ligne), haut = ligne.offsetHeight;
    const y0 = e.clientY, defile0 = boite.scrollTop;
    let y = y0, vers = de, image;
    ligne.classList.add("tiree");
    const poser = () => {
      const dy = y - y0 + boite.scrollTop - defile0;
      vers = Math.max(0, Math.min(lignes.length - 1, de + Math.round(dy / haut)));
      ligne.style.transform = `translateY(${dy}px)`;
      lignes.forEach((l, k) => { if (l !== ligne) l.style.transform = k > de && k <= vers ? `translateY(${-haut}px)` : k < de && k >= vers ? `translateY(${haut}px)` : ""; });
    };
    const boucle = () => {
      const b = boite.getBoundingClientRect(), pas = y < b.top + 50 ? -8 : y > b.bottom - 50 ? 8 : 0;
      if (pas) { boite.scrollTop += pas; poser(); }
      image = requestAnimationFrame(boucle);
    };
    const bouger = (m) => { y = m.clientY; poser(); };
    const lacher = (m) => {
      cancelAnimationFrame(image);
      poignee.removeEventListener("pointermove", bouger);
      poignee.removeEventListener("pointerup", lacher);
      poignee.removeEventListener("pointercancel", lacher);
      this._deplace = false;
      ligne.classList.remove("tiree");
      if (m.type === "pointerup" && vers !== de) {
        ligne.style.transform = `translateY(${(vers - de) * haut}px)`;
        fin(+lignes[vers].dataset.n);
      } else { lignes.forEach((l) => { l.style.transform = ""; }); this._chargerFile(); }
    };
    poignee.addEventListener("pointermove", bouger);
    poignee.addEventListener("pointerup", lacher);
    poignee.addEventListener("pointercancel", lacher);
    boucle();
  }
  async _deplacer(enceinte, de, vers, titre, clavier) {
    if (this._ordre) return;
    this._ordre = true;
    try { await this._ws("deplacer", { enceinte, de, vers, titre }); if (clavier) this._viser = vers; } catch (e) { this._dire(this._panneDe(e, tr("Could not move the track")), true); }
    this._ordre = false;
    this._rechargerFile();
  }
  _naviguer(chemin) {
    if (this._active) { garder("enceinte", this._active); arrivee = this._active; }
    history.pushState(null, "", chemin);
    window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
  }
  _viderFile(enceinte) {
    this._confirmer(tr("Clear the queue?"), tr("The music stops and every track is removed."), tr("Clear the queue"), async () => {
      await this._agir("media_player", "clear_playlist", {}, enceinte);
      setTimeout(() => this._rechargerFile(), 600);
    });
  }
  _confirmer(titre, texte, oui, action) {
    const { fermer } = this._feuille(titre, el("h2", {}, titre), el("p", {}, texte),
      el("div", { class: "actions" }, el("button", { class: "bouton", onclick: () => fermer() }, tr("Cancel")),
        el("button", { class: "bouton fort", style: "margin:0", onclick: () => { fermer(); action(); } }, oui)));
  }
  _enregistrerFile(enceinte) {
    const valider = async () => {
      const nom = champ.value.trim();
      if (!nom) return champ.focus();
      fermer();
      try { await this._ws("enregistrer_file", { enceinte, nom }); this._dire(tr("Sonos playlist “{x}” saved", { x: nom })); this._chargerSonos(); } catch (e) { this._dire(this._panneDe(e, tr("Could not save")), true); }
      return undefined;
    };
    const champ = el("input", { class: "saisie", maxlength: 80, placeholder: tr("Playlist name"), "aria-label": tr("Playlist name"), autocomplete: "off", onkeydown: (e) => { if (e.key !== "Escape") e.stopPropagation(); if (e.key === "Enter") valider(); } });
    const { fermer } = this._feuille(tr("Save the queue"), el("h2", {}, tr("Save as a Sonos playlist")), el("p", {}, tr("You will find it on the home page and in the Sonos app.")), champ,
      el("div", { class: "actions" }, el("button", { class: "bouton", onclick: () => fermer() }, tr("Cancel")), el("button", { class: "bouton fort", style: "margin:0", onclick: valider }, tr("Save"))));
    champ.focus();
  }

  /* ---------- feuilles ---------- */
  _feuille(label, ...contenu) {
    const retour = this.shadowRoot.activeElement;
    const f = el("div", { class: "feuille" }, contenu);
    const fond = el("div", {
      class: "ecran", role: "dialog", "aria-modal": "true", "aria-label": label,
      onclick: (e) => { if (e.target === fond) fermer(); }, onkeydown: (e) => { if (e.key === "Escape") { e.stopPropagation(); fermer(); } },
    }, f);
    const fermer = () => { fond.remove(); if (this._feuillePieces === f) this._feuillePieces = null; retour?.focus?.({ preventScroll: true }); };
    this._app.append(fond);
    f.querySelector("button")?.focus({ preventScroll: true });
    return { f, fermer };
  }

  _ouvrirPieces() {
    const { f, fermer } = this._feuille(tr("Speakers"));
    this._feuillePieces = f;
    this._fermerPieces = fermer;
    this._dessinerPieces();
  }

  _dessinerPieces() {
    const g = this._groupe();
    const tous = this._enceintes.map((e) => e.entity);
    this._feuillePieces.replaceChildren(
      el("h2", {}, tr("Where to listen?")),
      !this._tousGroupes().length ? "" : el("div", { class: "groupes", role: "group", "aria-label": tr("Saved groups") }, this._tousGroupes().map((x) => {
        const lancer = el("button", { class: "puce", onclick: () => { this._fermerPieces(); this._appliquerGroupe(x); } }, icone("enceinte"), x.nom);
        return x.fixe ? lancer : el("div", { class: "duo" }, lancer, el("button", { class: "rond", "aria-label": tr("Delete the group {x}", { x: x.nom }), onclick: () => this._oublierGroupe(x) }, icone("croix")));
      })),
      ...tous.map((id) => {
        const e = this._etat(id), a = e?.attributes || {}, dedans = g.includes(id);
        const v = this._creerVolume(() => [id], tr("Volume of {x}", { x: this._nom(id) }));
        this._regler(v, (a.volume_level || 0) * 100);
        const quoi = !e || e.state === "unavailable" ? tr("Unavailable") : e.state === "playing" ? a.media_title || a.media_playlist || tr("Playing") : tr("Paused");
        return el("div", { class: `piece${dedans ? " ici" : ""}` },
          el("div", { class: "ligne" },
            el("button", { class: "nom", "aria-label": tr("Listen on {x}", { x: this._nom(id) }), onclick: () => { this._activer(id); this._fermerPieces(); } },
              icone("enceinte"), el("span", { class: "texte" }, el("b", { class: "coupe" }, this._nom(id)), el("small", { class: "coupe" }, quoi))),
            this._entitesSon(id).length > 0 && el("button", { class: "rond", "aria-label": tr("Sound settings of {x}", { x: this._nom(id) }), onclick: () => this._ouvrirSon(id) }, icone("reglages")),
            tous.length > 1 && el("button", {
              class: "rond grouper", "aria-pressed": String(dedans), disabled: dedans && g.length < 2,
              "aria-label": dedans ? tr("Remove {x} from the group", { x: this._nom(id) }) : tr("Add {x} to the group", { x: this._nom(id) }), onclick: () => this._grouper(id),
            }, icone(dedans ? "coche" : "plus"))),
          el("div", { class: "son" }, icone("volume"), v));
      }),
      tous.length > 1 && el("div", { class: "actions" },
        el("button", { class: "bouton", onclick: () => this._agir("media_player", "join", { group_members: tous.filter((x) => x !== this._chef()) }, this._chef()) }, icone("enceinte"), tr("Whole home")),
        el("button", { class: "bouton", onclick: () => this._nommerGroupe() }, icone("plus"), tr("Save this group")),
        g.length > 1 && el("button", { class: "bouton", onclick: () => this._agir("media_player", "unjoin", {}, g.filter((x) => x !== this._chef())) }, tr("Ungroup all"))));
  }

  /* ---------- reglages du son ---------- */
  _entitesSon(id) {
    const e = this._hass.entities || {}, appareil = e[id]?.device_id;
    if (!appareil) return [];
    return Object.values(e).filter((x) => x.device_id === appareil && x.platform === "sonos" && REGLAGES.includes(x.translation_key) && this._etat(x.entity_id) && this._etat(x.entity_id).state !== "unavailable")
      .sort((a, b) => REGLAGES.indexOf(a.translation_key) - REGLAGES.indexOf(b.translation_key));
  }
  _nomReglage(x) {
    const e = this._etat(x.entity_id), nom = this._hass.formatEntityName?.(e, { type: "entity" }) || e.attributes.friendly_name || x.entity_id;
    const appareil = this._hass.devices?.[x.device_id], prefixe = appareil?.name_by_user || appareil?.name;
    return prefixe && nom.startsWith(`${prefixe} `) ? nom.slice(prefixe.length + 1) : nom;
  }
  _ouvrirSon(id) {
    const lignes = this._entitesSon(id).map((x) => {
      const cible = x.entity_id, e = this._etat(cible), a = e.attributes, nom = this._nomReglage(x);
      const domaine = cible.split(".")[0];
      if (domaine === "switch") {
        const b = el("button", { class: "choix", role: "switch", "aria-checked": String(e.state === "on"), onclick: () => {
          const oui = b.getAttribute("aria-checked") !== "true";
          b.setAttribute("aria-checked", String(oui));
          this._agir("switch", oui ? "turn_on" : "turn_off", {}, cible);
        } }, el("span", { class: "dit" }, nom), el("span", { class: "inter" }));
        return b;
      }
      if (domaine === "select") return el("label", { class: "reglage", style: "display:block" }, nom, el("select", { class: "saisie", onchange: (ev) => this._agir("select", "select_option", { option: ev.target.value }, cible) },
        (a.options || []).map((o) => el("option", { value: o, selected: o === e.state }, this._hass.formatEntityState?.(e, o) || o))));
      const valeur = el("output", {}, e.state), min = +a.min, max = +a.max;
      const remplir = (v) => n.style.setProperty("--p", `${((v - min) / (max - min || 1)) * 100}%`);
      const n = el("input", { type: "range", min, max, step: a.step || 1, value: e.state, "aria-label": nom,
        oninput: () => { valeur.textContent = n.value; remplir(n.value); }, onchange: () => this._agir("number", "set_value", { value: +n.value }, cible) });
      remplir(e.state);
      return el("div", { class: "reglage" }, el("div", { class: "ligne" }, el("span", {}, nom), valeur), n);
    });
    const { fermer } = this._feuille(tr("Sound settings"), el("h2", {}, tr("Sound settings of {x}", { x: this._nom(id) })), lignes,
      el("button", { class: "choix", onclick: () => fermer() }, tr("Close")));
  }

  /* ---------- prereglages : musique, pieces et volumes ensemble ---------- */
  _prereglages() { return (this._perso.prereglages || []).filter((x) => !x.musique || this._dispo(x.musique)); }
  _creerPrereglage(musique) {
    const pieces = this._groupe().map((id) => ({ entity: id, volume: Math.round((this._etat(id)?.attributes.volume_level || 0) * 100) }));
    const vues = new Set(), plat = [];
    [musique, ...this._recents(), ...this._favoris(), ...(this._sonos || [])].filter(Boolean).forEach((x) => {
      const cle = `${x.type}|${x.id}`;
      if (PROGRAMMABLES.includes(x.type) && !vues.has(cle)) { vues.add(cle); plat.push(x); }
    });
    let choisie = plat[0];
    const valider = () => {
      const nom = champ.value.trim() || choisie?.titre;
      if (!nom) return champ.focus();
      fermer();
      const { service, type, id, titre, artiste = "", image = "" } = choisie || {};
      const x = { nom, pieces, aleatoire: melange.getAttribute("aria-checked") === "true", musique: choisie ? { service: service || this._service.id, type, id, titre, artiste, image } : null };
      return this._modifierPerso((p) => { p.prereglages = [...p.prereglages.filter((y) => y.nom !== nom), x]; }, tr("Preset “{x}” saved", { x: nom }));
    };
    const champ = el("input", { class: "saisie", maxlength: 40, placeholder: choisie?.titre || tr("Preset name"), "aria-label": tr("Preset name"), autocomplete: "off", onkeydown: (e) => { if (e.key !== "Escape") e.stopPropagation(); if (e.key === "Enter") valider(); } });
    const melange = el("button", { class: "choix", role: "switch", "aria-checked": "false", onclick: () => melange.setAttribute("aria-checked", String(melange.getAttribute("aria-checked") !== "true")) }, el("span", { class: "dit" }, tr("Shuffle play")), el("span", { class: "inter" }));
    const { fermer } = this._feuille(tr("Create a preset"), el("h2", {}, tr("Create a preset")),
      el("p", {}, pieces.map((x) => `${this._nom(x.entity)} ${pourcent(x.volume)}`).join(" · ")), champ,
      el("label", { class: "reglage", style: "display:block" }, tr("Music"), el("select", { class: "saisie", onchange: (e) => { choisie = plat[+e.target.value]; champ.placeholder = choisie?.titre || tr("Preset name"); } },
        plat.map((x, k) => el("option", { value: k }, x.titre)), el("option", { value: -1 }, tr("Rooms and volume only")))), melange,
      el("div", { class: "actions" }, el("button", { class: "bouton", onclick: () => fermer() }, tr("Cancel")), el("button", { class: "bouton fort", style: "margin:0", onclick: valider }, tr("Save"))));
  }
  async _lancerPrereglage(x) {
    if (await this._appliquerGroupe(x) === false || !x.musique) return;
    const voulues = x.pieces.map((p) => p.entity).filter((id) => this._etat(id) && this._etat(id).state !== "unavailable");
    await this._lire(x.musique, { aleatoire: x.aleatoire, enceintes: voulues });
  }
  _sectionPrereglages() {
    const liste = this._prereglages();
    return [
      el("div", { class: "rangee" }, el("h2", {}, tr("Presets")), el("button", liste.length ? { class: "rond", "aria-label": tr("Create a preset"), onclick: () => this._creerPrereglage() } : { class: "lien ajout", onclick: () => this._creerPrereglage() }, icone("plus"), !liste.length && tr("Create a preset"))),
      liste.length ? el("div", { class: "prereglages" }, liste.map((x) => el("div", { class: "prereglage" },
        el("button", { "aria-label": tr("Play {x}", { x: x.nom }), onclick: () => this._lancerPrereglage(x) }, this._pochette(x.musique || {}),
          el("span", { class: "texte" }, el("b", { class: "coupe" }, x.nom), el("small", { class: "coupe" }, x.pieces.map((p) => this._nom(p.entity)).join(" + ")))),
        el("button", { class: "rond", "aria-label": tr("Delete the preset {x}", { x: x.nom }), onclick: () => this._confirmer(tr("Delete “{x}”?", { x: x.nom }), tr("The music itself is not deleted."), tr("Delete"), () => this._modifierPerso((p) => { p.prereglages = p.prereglages.filter((y) => y.nom !== x.nom); }, tr("Preset “{x}” deleted", { x: x.nom }))) }, icone("croix")))))
        : "",
    ];
  }

  /* ---------- groupes enregistres ---------- */
  _tousGroupes() { return [...this._groupesConfig, ...this._perso.groupes]; }

  _nommerGroupe() {
    const pieces = this._groupe().map((id) => ({ entity: id, volume: Math.round((this._etat(id)?.attributes.volume_level || 0) * 100) }));
    const valider = () => {
      const nom = champ.value.trim();
      if (!nom) return champ.focus();
      fermer();
      return this._modifierPerso((p) => { p.groupes = [...p.groupes.filter((g) => g.nom !== nom), { nom, pieces }]; }, tr("Group “{x}” saved", { x: nom }));
    };
    const champ = el("input", { class: "saisie", id: "nom-groupe", maxlength: 40, placeholder: tr("Party, Offices…"), "aria-label": tr("Group name"), autocomplete: "off", onkeydown: (e) => { if (e.key !== "Escape") e.stopPropagation(); if (e.key === "Enter") valider(); } });
    const { fermer } = this._feuille(tr("Save this group"), el("h2", {}, tr("Save this group")),
      el("p", {}, pieces.map((x) => `${this._nom(x.entity)} ${pourcent(x.volume)}`).join(" · ")), champ,
      el("div", { class: "actions" }, el("button", { class: "bouton", onclick: () => fermer() }, tr("Cancel")), el("button", { class: "bouton fort", style: "margin:0", onclick: valider }, tr("Save"))));
    champ.focus();
  }
  _oublierGroupe(x) { return this._modifierPerso((p) => { p.groupes = p.groupes.filter((g) => g.nom !== x.nom); }, tr("Group “{x}” deleted", { x: x.nom })); }

  /* La musique en cours suit : on agrandit d'abord son groupe, puis on retire les pieces en trop. */
  async _appliquerGroupe(x) {
    const pieces = x.pieces.filter((q) => this._etat(q.entity) && this._etat(q.entity).state !== "unavailable");
    const voulues = pieces.map((q) => q.entity);
    if (!voulues.length) { this._dire(tr("No speaker in this group is available"), true); return false; }
    const joue = (id) => this._etat(id)?.state === "playing";
    const chef = this._chef();
    const source = joue(chef) ? chef : this._groupe(voulues.find(joue) || (voulues.includes(chef) ? chef : voulues[0]))[0];
    const avant = this._groupe(source);
    const entrent = voulues.filter((id) => !avant.includes(id)), sortent = avant.filter((id) => !voulues.includes(id));
    this._dire(`${x.nom}…`, false, 0);
    try {
      const appel = (action, donnees, cible) => this._hass.callService("media_player", action, donnees, { entity_id: cible });
      await Promise.all(pieces.filter((q) => Number.isFinite(q.volume)).map((q) => appel("volume_set", { volume_level: borne(q.volume / 100) }, q.entity)));
      if (entrent.length) await appel("join", { group_members: entrent }, source);
      if (sortent.length) await appel("unjoin", {}, sortent);
      this._activer(voulues.includes(this._active) ? this._active : voulues[0]);
      this._dire(`${x.nom} · ${voulues.map((id) => this._nom(id)).join(" + ")}`);
    } catch (e) { this._dire(this._panneDe(e, tr("Could not group the speakers")), true); return false; }
    return true;
  }

  /* ---------- epingles et groupes : gardes dans Home Assistant, par utilisateur ---------- */
  async _chargerPerso() {
    const garde = await this._lirePerso().catch(() => lireMem("perso", null));
    this._perso = { favoris: garde?.favoris || [], groupes: garde?.groupes || [], prereglages: garde?.prereglages || [], debut: garde?.debut || "", comptes: garde?.comptes || {} };
  }
  /* Une epingle a pu etre ajoutee ailleurs, sur un autre appareil ou dans une autre page. */
  async _relirePerso() {
    const avant = this._perso, v = await this._lirePerso().catch(() => null);
    if (!v || this._perso !== avant) return; // en panne, ou modifie ici entre-temps
    const p = { favoris: v.favoris || [], groupes: v.groupes || [], prereglages: v.prereglages || [], debut: v.debut || "", comptes: v.comptes || {} };
    if (JSON.stringify(p) === JSON.stringify(avant)) return;
    this._perso = p;
    garder("perso", p);
    this._dessinerCote();
    this._rafraichirAccueil();
  }
  async _lirePerso() { return (await this._hass.callWS({ type: "frontend/get_user_data", key: "sonos_catalogue_lecteur" })).value; }
  async _modifierPerso(changer, message) {
    try {
      const v = await this._lirePerso(); // relire : un autre appareil a pu changer la liste
      const p = { favoris: v?.favoris || [], groupes: v?.groupes || [], prereglages: v?.prereglages || [], debut: v?.debut || "", comptes: v?.comptes || {} };
      changer(p);
      await this._hass.callWS({ type: "frontend/set_user_data", key: "sonos_catalogue_lecteur", value: p });
      this._perso = p;
      garder("perso", p);
      this._dire(message);
    } catch (e) { this._dire(this._panneDe(e, tr("Could not save")), true); }
    if (this._feuillePieces) this._dessinerPieces();
    this._dessinerCote();
    if (!this._pile.length && this._onglet === "accueil") { const y = this._page.scrollTop; this._afficher(); this._page.scrollTop = y; }
  }
  /* Un element garde d'un service retire de Sonos est masque, pas efface : il revient avec le service. */
  _dispo(x) { return !this._accueil || !x.service || x.service === "sonos" || !!compteDe(this._accueil, x.service); }
  _favoris() { return this._perso.favoris.filter((f) => this._dispo(f)); }
  _epingle(item) { return this._perso.favoris.some((f) => f.id === item.id && f.type === item.type); }
  _epingler(item, premier) {
    const { type, id, titre, artiste = "", album = "", image = "", duree = 0 } = item;
    const f = { service: item.service || this._service.id, type, id, titre, artiste, album, image, duree };
    const retirer = this._epingle(item) && !premier;
    return this._modifierPerso((p) => {
      const autres = p.favoris.filter((x) => x.id !== id || x.type !== type);
      p.favoris = retirer ? autres : premier ? [f, ...autres] : [...autres, f];
    }, tr(retirer ? "{x}: unpinned" : premier ? "{x}: moved to first" : "{x}: pinned", { x: titre }));
  }

  /* ---------- minuterie et fond anime ---------- */
  _anime() { return lireMem("anime", this._config.fond_anime !== false); }
  _finMinuterie() { const f = lireMem("minuterie", {})[this._chef()]; return f > Date.now() ? f : 0; }
  _marquerMinuterie() {
    const f = this._finMinuterie();
    this._boutonMinuterie.setAttribute("aria-pressed", String(!!f));
    this._boutonMinuterie.setAttribute("aria-label", f ? tr("Timer: stops at {h}", { h: this._heure(f) }) : tr("More options"));
  }
  _heure(f) { return new Date(f).toLocaleTimeString(langue(), { hour: "2-digit", minute: "2-digit" }); }
  async _minuterie(minutes) {
    const chef = this._chef();
    try {
      await this._hass.callService("sonos", minutes ? "set_sleep_timer" : "clear_sleep_timer", minutes ? { sleep_time: minutes * 60 } : {}, { entity_id: chef });
    } catch (e) { return this._dire(this._panneDe(e, tr("Timer refused")), true); }
    const m = Object.fromEntries(Object.entries(lireMem("minuterie", {})).filter(([k, f]) => k !== chef && f > Date.now()));
    if (minutes) m[chef] = Date.now() + minutes * 60000;
    garder("minuterie", m);
    this._marquerMinuterie();
    return this._dire(minutes ? tr("The music will stop at {h}", { h: this._heure(m[chef]) }) : tr("Timer cancelled"));
  }
  _ouvrirOptions() {
    const f = this._finMinuterie();
    const inter = el("button", { class: "choix", role: "switch", "aria-checked": String(this._anime()), onclick: () => {
      garder("anime", !this._anime());
      inter.setAttribute("aria-checked", String(this._anime()));
      this._actualiser();
    } }, tr("Animated background on this device"), el("span", { class: "inter" }));
    const i = this._i, origine = this._origine(), zone = el("div");
    const aller = (nom, texte, action) => el("button", { class: "choix", onclick: () => { fermer(); action(); } }, icone(nom), el("span", { class: "dit" }, texte));
    const { fermer } = this._feuille(tr("More options"),
      i.titre && el("div", { class: "entete" }, this._pochette(i), el("div", {}, el("h2", {}, i.titre), el("small", { class: "origine" }, origine ? logo(origine, "") : "", el("span", { class: "coupe" }, i.qui)))),
      zone, el("h3", {}, tr("Timer")),
      el("p", {}, f ? `${tr("The music will stop at {h}", { h: this._heure(f) })} (${this._nomGroupe()}).` : tr("Stop the music ({x}) in:", { x: this._nomGroupe() })),
      el("div", { class: "durees-choix" }, [15, 30, 45, 60, 90, 120].map((m) => el("button", { onclick: () => { fermer(); this._minuterie(m); } }, m < 60 ? `${m} min` : m === 90 ? "1 h 30" : `${m / 60} h`))),
      el("button", { class: "choix", onclick: () => { fermer(); this._minuterie(0); } }, tr("Cancel the timer")), inter,
      !this._config.theme && el("div", { class: "bascules", role: "group", "aria-label": tr("Theme") }, [["classic", tr("Classic theme")], ["glassy", tr("Glassy theme")], ["sonos", tr("Sonos theme")]].map(([v, t]) => el("button", { class: "puce", "aria-pressed": String(this._nomTheme() === v), onclick: (e) => {
        garder("theme", v); this._theme();
        [...e.currentTarget.parentNode.children].forEach((x) => x.setAttribute("aria-pressed", String(x === e.currentTarget)));
      } }, t))),
      this._accueil && el("h3", {}, tr("Open the player on")), this._accueil && this._choixDepart(),
      el("button", { class: "choix", onclick: () => { fermer(); this._aller("auto"); } }, tr("Automatic music")),
      el("button", { class: "choix", onclick: () => fermer() }, tr("Close")));
    this._detailler(zone, aller, i, origine);
  }
  /* Fondu, artiste, album et radio du titre en cours : ajoutes des que Sonos a repondu. */
  async _detailler(zone, aller, i, origine) {
    const chef = this._chef();
    const chercher = i.qui && !i.radio && aller("loupe", tr("Search for {x}", { x: i.qui }), () => this._chercherTexte(i.qui, origine));
    const son = this._entitesSon(this._active).length > 0 && aller("reglages", tr("Sound settings"), () => this._ouvrirSon(this._active));
    const poser = (...n) => zone.replaceChildren(...n.filter(Boolean));
    poser(chercher, son);
    let r;
    try { r = await this._ws("en_cours", { enceinte: chef }); } catch (_) { return; }
    if (!zone.isConnected) return;
    const t = r.titre, service = r.service;
    const fondu = r.fondu !== null && el("button", { class: "choix", role: "switch", "aria-checked": String(r.fondu), onclick: async () => {
      const oui = fondu.getAttribute("aria-checked") !== "true";
      fondu.setAttribute("aria-checked", String(oui));
      try { await this._ws("fondu", { enceinte: chef, actif: oui }); } catch (e) { fondu.setAttribute("aria-checked", String(!oui)); if (e?.translation_key === "crossfade_unavailable") fondu.remove(); this._dire(this._panneDe(e, tr("Command refused")), true); }
    } }, icone("fondu"), el("span", { class: "dit" }, tr("Crossfade")), el("span", { class: "inter" }));
    poser(
      t && aller("epingle", this._epingle(t) ? tr("Unpin") : tr("Pin to home"), () => this._epingler({ ...t, service })),
      t?.artiste_id && aller("artiste", tr("Go to the artist"), () => this._ouvrirDepuisLecteur({ type: "artiste", id: t.artiste_id, titre: t.artiste, image: "", service })),
      t?.album_id && aller("album", tr("Go to the album"), () => this._ouvrirDepuisLecteur({ type: "album", id: t.album_id, titre: t.album, artiste: t.artiste, image: t.image, service })),
      chercher, r.radio && aller("radio", tr("Start the radio"), () => this._lire({ ...r.radio, service })), fondu, son);
  }
  _ouvrirDepuisLecteur(item) {
    this._fermerLecteur();
    if (this._onglet === "auto") this._onglet = "accueil";
    this._ouvrir(item);
  }
  _chercherTexte(texte, service) {
    if (service && service !== this._service) this._choisirService(service);
    this._champ.value = texte;
    this._aller("recherche");
    this._champ.blur();
    this._cherche = null;
    this._saisie(0);
  }

  /* Sonos ne donne pas toujours la pochette d'une station : on la cherche une fois par son nom. */
  async _chercherPochette(titre) {
    if (!titre || this._cherchees.has(titre) || !compteDe(this._accueil, RADIO)) return;
    this._cherchees.add(titre);
    try {
      const { rangees } = await this._ws("recherche", { service: RADIO, texte: titre.slice(0, 200) });
      const s = rangees.flatMap((r) => r.items).find((x) => x.type === "station" && x.titre.toLowerCase() === titre.toLowerCase());
      if (s?.image) this._garderPochette(titre, s.image);
    } catch (_) { /* la pochette est facultative */ }
  }
  /* L'enceinte ne sait pas toujours fournir la pochette d'un titre (YouSee) : on la demande une fois au catalogue. */
  _secoursDe(chef, i) {
    const lu = () => this._etat(chef)?.attributes.media_content_id, adresse = lu();
    return async () => {
      const connues = (this._secours ??= new Map());
      if (!adresse || i.radio || i.absent || !i.titre || connues.has(adresse) || lu() !== adresse) return;
      if (connues.size > 50) connues.delete(connues.keys().next().value);
      connues.set(adresse, "");
      try {
        const { image } = await this._ws("pochette", { enceinte: chef });
        if (!image || lu() !== adresse) return;
        connues.set(adresse, image);
        this._actualiser();
      } catch (_) { /* la pochette est facultative */ }
    };
  }
  _garderPochette(titre, image) {
    const p = Object.entries(lireMem("pochettes", {})).filter(([k]) => k !== titre).slice(-49);
    garder("pochettes", Object.fromEntries([...p, [titre, image]]));
    this._actualiser();
  }

  _menu(item) {
    const jouable = item.type !== "artiste", enFile = jouable && !["station", "playlist_sonos"].includes(item.type), mis = this._epingle(item);
    const choix = (texte, options) => el("button", { class: "choix", onclick: () => { fermer(); this._lire(item, options); } }, texte);
    const { fermer } = this._feuille(item.titre, el("h2", {}, item.titre),
      jouable && choix(tr("Play now"), {}), enFile && choix(tr("Play next"), { mode: "ensuite" }), enFile && choix(tr("Add to queue"), { mode: "ajouter" }),
      item.artiste_id && el("button", { class: "choix", onclick: () => { fermer(); this._ouvrir({ type: "artiste", id: item.artiste_id, titre: item.artiste, image: "", service: item.service }); } }, tr("Go to the artist")),
      item.album_id && this._pile.at(-1)?.item.id !== item.album_id && el("button", { class: "choix", onclick: () => { fermer(); this._ouvrir({ type: "album", id: item.album_id, titre: item.album, artiste: item.artiste, image: item.image, service: item.service }); } }, tr("Go to the album")),
      PROGRAMMABLES.includes(item.type) && el("button", { class: "choix", onclick: () => { fermer(); this._creerPrereglage({ ...item, service: item.service || this._service.id }); } }, tr("Create a preset")),
      el("button", { class: "choix", onclick: () => { fermer(); this._epingler(item); } }, mis ? tr("Unpin") : tr("Pin to home")),
      PROGRAMMABLES.includes(item.type) && el("button", { class: "choix", onclick: () => { fermer(); this._editerProg(null, null, { ...item, service: item.service || this._service.id }); } }, tr("Schedule…")),
      mis && el("button", { class: "choix", onclick: () => { fermer(); this._epingler(item, true); } }, tr("Move to first")),
      el("button", { class: "choix", onclick: () => fermer() }, tr("Cancel")));
  }

  /* ---------- ecoutes recentes et favoris du compte Sonos ---------- */
  async _chargerCompte() {
    try { this._compte = await this._ws("compte"); } catch (_) { this._compte = { recents: [], favoris: [] }; }
    this._rafraichirAccueil();
  }
  _rafraichirAccueil() { if (this._accueil && !this._pile.length && this._onglet === "accueil") { const y = this._page.scrollTop; this._afficher(); this._page.scrollTop = y; } }
  /* L'historique Sonos connait aussi ce qui est lance depuis l'appli ; la memoire locale prend le relais sinon. */
  _recents() {
    const vus = new Set(), ici = lireMem("recents", []).filter((x) => this._dispo(x));
    return [...(this._compte?.recents.length ? [] : ici), ...(this._compte?.recents || [])].filter((x) => !vus.has(`${x.service}|${x.id}`) && vus.add(`${x.service}|${x.id}`)).slice(0, 20).map((x) => (sur(x.image) ? x : { ...x, image: this._imageConnue(x) }));
  }
  /* L'historique Sonos oublie souvent la pochette : reprendre celle du service, pour le meme element ou le meme nom. */
  _imageConnue(x) {
    const memes = (compteDe(this._accueil, x.service)?.rangees || []).flatMap((r) => r.items).filter((i) => i.type === x.type && sur(i.image));
    return (memes.find((i) => i.id === x.id) || memes.find((i) => i.titre === x.titre))?.image || "";
  }
  _choisirTV() {
    return this._enceintes.map((e) => e.entity).filter((id) => {
      const e = this._hass.entities || {}, appareil = e[id]?.device_id;
      return (this._etat(id)?.attributes.source_list || []).includes("TV") && appareil && Object.values(e).some((x) => x.device_id === appareil && x.platform === "sonos" && TV.includes(x.translation_key));
    });
  }

  /* ---------- playlists enregistrees dans Sonos ---------- */
  async _chargerSonos() {
    try {
      this._sonos = (await this._ws("playlists_sonos")).playlists.map((p) => ({ type: "playlist_sonos", id: p.id, titre: p.titre, artiste: tr("Sonos playlist"), image: "", service: "sonos" }));
    } catch (_) { this._sonos = []; }
    this._rafraichirAccueil();
  }

  /* ---------- musique automatique : de vraies automatisations Home Assistant ---------- */
  _automatisations() { return Object.values(this._hass.states).filter((e) => e.entity_id.startsWith("automation.") && String(e.attributes.id || "").startsWith(PROG)); }
  _cleProgs() { return JSON.stringify(this._automatisations().map((e) => [e.entity_id, e.state, e.attributes.friendly_name])); }

  async _chargerProgs() {
    this._progsCle = this._cleProgs();
    const progs = await Promise.all(this._automatisations().map(async (etat) => {
      try { return { etat, form: lireProg(await this._hass.callApi("GET", `config/automation/config/${etat.attributes.id}`)) }; } catch (_) { return { etat, form: null }; }
    }));
    this._progs = progs.sort((a, b) => (a.form?.heure || "99").localeCompare(b.form?.heure || "99"));
    if (this._onglet === "auto" && !this._pile.length) { const y = this._page.scrollTop; this._afficher(); this._page.scrollTop = y; }
  }

  _pageAuto() {
    if (!this._hass.user?.is_admin) return [this._tete(tr("Automatic music")), this._vide(tr("Only a Home Assistant administrator can manage schedules."))];
    if (!this._progs) { this._chargerProgs(); return [this._tete(tr("Automatic music")), ...this._os()]; }
    const nouveau = el("button", { class: "bouton fort", onclick: () => this._editerProg() }, icone("plus"), tr("New schedule"));
    return [
      this._tete(tr("Automatic music")),
      el("p", { class: "aide" }, tr("Plays music at a set time or when someone enters a room, with a volume that rises gently.")),
      ...this._progs.map(({ etat, form }) => {
        const nom = form?.musique.titre || etat.attributes.friendly_name || tr("Schedule");
        const actif = etat.state === "on";
        return el("div", { class: `prog${actif ? "" : " arret"}` },
          form ? this._pochette(form.musique) : el("span", { class: "pochette" }, icone("horloge")),
          el("div", { class: "texte" }, el("b", {}, nom),
            form ? [el("small", {}, this._quand(form)), el("small", {}, `${form.enceintes.map((x) => this._nom(x)).join(" + ")} · ${form.montee ? tr("{v} over {m} min", { v: pourcent(form.volume), m: form.montee / 60 }) : pourcent(form.volume)}`),
              !this._dispo(form.musique) && el("small", { class: "alerte" }, tr("{x} is no longer available: choose other music.", { x: NOMS[form.musique.service?.split("@")[0]] || tr("This service") }))]
              : el("small", {}, etat.state === "unavailable" ? tr("Unavailable: check it in Home Assistant") : tr("Customised in Home Assistant"))),
          el("button", { class: "rond", role: "switch", "aria-checked": String(actif), "aria-label": tr("Turn on {x}", { x: nom }), onclick: () => this._agir("automation", actif ? "turn_off" : "turn_on", {}, etat.entity_id) }, el("span", { class: "inter" })),
          el("button", { class: "rond", "aria-label": tr("Options for {x}", { x: nom }), onclick: () => this._menuProg(etat, form, nom) }, icone("points")));
      }),
      !this._progs.length && el("div", { class: "vide" }, tr("No schedule yet.")),
      el("div", { class: "actions" }, nouveau),
    ].filter(Boolean);
  }
  _quand(f) {
    const j = f.jours.length === 7 ? tr("Every day") : f.jours.join() === SEMAINE.slice(0, 5).join() ? tr("On weekdays") : f.jours.join() === "sat,sun" ? tr("At weekends") : jours().filter((x) => f.jours.includes(x[0])).map((x) => x[2]).join(", ");
    if (f.genre === "heure") return tr("{j} at {h}", { j, h: f.heure });
    return tr("{j}, on arrival between {h} and {f} ({x})", { j, h: f.heure, f: f.fin, x: this._etat(f.capteur)?.attributes.friendly_name || f.capteur });
  }
  _menuProg(etat, form, nom) {
    const choix = (texte, action) => el("button", { class: "choix", onclick: () => { fermer(); action(); } }, texte);
    const { fermer } = this._feuille(nom, el("h2", {}, nom),
      etat.state !== "unavailable" && choix(tr("Try it now"), async () => { this._dire(tr("{x}: starting…", { x: nom })); await this._agir("automation", "trigger", { skip_condition: true }, etat.entity_id); }),
      form && choix(tr("Edit"), () => this._editerProg(form, etat.attributes.id)),
      choix(tr("Delete"), () => this._supprimerProg(etat, nom)), choix(tr("Cancel"), () => {}));
  }
  _supprimerProg(etat, nom) {
    const { fermer } = this._feuille(tr("Delete"), el("h2", {}, tr("Delete “{x}”?", { x: nom })), el("p", {}, tr("The automation will be deleted from Home Assistant.")),
      el("div", { class: "actions" }, el("button", { class: "bouton", onclick: () => fermer() }, tr("Cancel")),
        el("button", { class: "bouton fort", style: "margin:0", onclick: async () => {
          fermer();
          try { await this._hass.callApi("DELETE", `config/automation/config/${etat.attributes.id}`); this._dire(tr("Schedule deleted")); } catch (e) { this._dire(this._panneDe(e, tr("Could not delete")), true); }
          setTimeout(() => this._chargerProgs(), 800);
        } }, tr("Delete"))));
  }

  _editerProg(form, id, musique) {
    if (!this._hass.user?.is_admin) return this._dire(tr("Only an administrator can create a schedule"), true);
    const f = form ? { ...form, jours: [...form.jours], enceintes: [...form.enceintes] }
      : { genre: "heure", heure: "07:30", fin: "10:00", capteur: "", jours: [...SEMAINE], enceintes: [...this._groupe()], volume: 15, montee: 300, aleatoire: true, libre: true, musique };
    if (f.musique && !this._dispo(f.musique)) f.musique = null; // son service n'est plus la : en choisir une autre
    const vues = new Set(), liste = [];
    const ajouter = (titre, items) => {
      const bons = items.filter((x) => PROGRAMMABLES.includes(x.type) && !vues.has(`${x.type}|${x.id}`));
      bons.forEach((x) => vues.add(`${x.type}|${x.id}`));
      if (bons.length) liste.push({ titre: tr(titre), items: bons });
    };
    if (f.musique) ajouter("Selected", [f.musique]);
    ajouter("Pinned items", this._favoris());
    ajouter("Sonos playlists", this._sonos || []);
    ajouter("Recently played", lireMem("recents", []).filter((x) => this._dispo(x)));
    this._accueil.services.forEach((s) => s.rangees.forEach((r) => ajouter(`${s.nom} · ${tr(r.titre)}`, r.items.map((x) => ({ ...x, service: s.id })))));
    const plat = liste.flatMap((g) => g.items);
    f.musique = f.musique || plat[0];
    if (!f.musique) return this._dire(tr("Pin a playlist, an album or a station first"), true);
    let n = 0;
    const choixMusique = el("select", { class: "saisie", id: "prog-musique", onchange: (e) => { f.musique = plat[+e.target.value]; } },
      liste.map((g) => el("optgroup", { label: g.titre }, g.items.map((x) => el("option", { value: n++ }, x.titre)))));
    choixMusique.value = String(plat.findIndex((x) => x.id === f.musique.id && x.type === f.musique.type));
    const capteurs = Object.values(this._hass.states).filter((e) => e.entity_id.startsWith("binary_sensor.") && ["motion", "occupancy", "presence"].includes(e.attributes.device_class))
      .map((e) => [e.entity_id, e.attributes.friendly_name || e.entity_id]).sort((a, b) => a[1].localeCompare(b[1]));
    if (f.capteur && !capteurs.some((c) => c[0] === f.capteur)) capteurs.unshift([f.capteur, f.capteur]);
    f.capteur = f.capteur || capteurs[0]?.[0] || "";
    const bascules = (options, valeurs, label) => el("div", { class: "bascules", role: "group", "aria-label": label }, options.map(([v, texte, long]) => {
      const b = el("button", { class: "puce", "aria-pressed": String(valeurs.includes(v)), "aria-label": long || texte, onclick: () => {
        const k = valeurs.indexOf(v);
        if (k < 0) valeurs.push(v); else valeurs.splice(k, 1);
        b.setAttribute("aria-pressed", String(k < 0));
      } }, texte);
      return b;
    }));
    const heure = (cle, label) => el("label", {}, label, el("input", { class: "saisie", type: "time", value: f[cle], onchange: (e) => { f[cle] = e.target.value; } }));
    const inter = (cle, texte) => { const b = el("button", { class: "choix", role: "switch", "aria-checked": String(f[cle]), onclick: () => { f[cle] = !f[cle]; b.setAttribute("aria-checked", String(f[cle])); } }, texte, el("span", { class: "inter" })); return b; };
    const zone = el("div");
    const dessiner = () => zone.replaceChildren(...(f.genre === "heure" ? [heure("heure", tr("Time"))] : [
      el("label", {}, tr("Sensor"), el("select", { class: "saisie", onchange: (e) => { f.capteur = e.target.value; } }, capteurs.map(([v, t]) => el("option", { value: v, selected: v === f.capteur }, t)))),
      el("div", { class: "deux" }, heure("heure", tr("Between")), heure("fin", tr("and"))),
      el("p", {}, tr("Only once a day, at the first presence."))]));
    const genres = [["heure", tr("At a set time")], ["presence", tr("On arrival")]].map(([v, t]) => el("button", { class: "puce", "aria-pressed": String(f.genre === v), onclick: (e) => {
      if (v === "presence" && !capteurs.length) return this._dire(tr("No presence sensor in Home Assistant"), true);
      f.genre = v; genres.forEach((g) => g.setAttribute("aria-pressed", String(g === e.currentTarget))); return dessiner();
    } }, t));
    dessiner();
    const pct = el("span", {}, pourcent(f.volume));
    const vol = el("input", { type: "range", min: 1, max: 60, value: Math.min(60, f.volume), "aria-label": tr("Final volume"), oninput: () => { f.volume = +vol.value; pct.textContent = pourcent(f.volume); this._regler(vol, f.volume); } });
    if (f.volume > 60) vol.max = 100;
    this._regler(vol, f.volume);
    const montees = [0, 60, 180, 300, 600, 900, 1800];
    if (!montees.includes(f.montee)) montees.push(f.montee);
    const valider = async () => {
      if (!f.jours.length) return this._dire(tr("Choose at least one day"), true);
      if (!f.enceintes.length) return this._dire(tr("Choose at least one speaker"), true);
      if (!f.heure || (f.genre === "presence" && !f.fin)) return this._dire(tr("Enter the time"), true);
      f.jours = SEMAINE.filter((x) => f.jours.includes(x));
      bouton.disabled = true;
      try {
        const cle = id || `${PROG}${Date.now()}`;
        await this._hass.callApi("POST", `config/automation/config/${cle}`, ecrireProg(f, f.enceintes.map((x) => this._nom(x)).join(" + ")));
        fermer();
        this._dire(tr("Schedule saved"));
        if (this._onglet !== "auto") this._aller("auto");
        setTimeout(() => this._chargerProgs(), 800);
      } catch (e) { bouton.disabled = false; this._dire(this._panneDe(e, tr("Could not save")), true); }
      return undefined;
    };
    const bouton = el("button", { class: "bouton fort", style: "margin:0", onclick: valider }, tr("Save"));
    const { fermer } = this._feuille(tr("Schedule"), el("h2", {}, id ? tr("Edit the schedule") : tr("New schedule")),
      el("div", { class: "formulaire", onkeydown: (e) => { if (e.key !== "Escape") e.stopPropagation(); } },
        el("label", {}, tr("Music"), choixMusique), el("div", { class: "bascules" }, genres), zone,
        el("h3", {}, tr("Days")), bascules(jours(), f.jours, tr("Days")),
        el("h3", {}, tr("Speakers")), bascules(this._enceintes.map((e) => [e.entity, this._nom(e.entity)]), f.enceintes, tr("Speakers")),
        el("h3", {}, `${tr("Final volume")} · `, pct), vol,
        el("label", {}, tr("Volume ramp"), el("select", { class: "saisie", onchange: (e) => { f.montee = +e.target.value; } }, montees.map((s) => el("option", { value: s, selected: s === f.montee }, s ? tr("Over {m} min", { m: s / 60 }) : tr("Right away"))))),
        inter("aleatoire", tr("Shuffle play")), inter("libre", tr("Do not interrupt music already playing"))),
      el("div", { class: "actions" }, el("button", { class: "bouton", onclick: () => fermer() }, tr("Cancel")), bouton));
    return undefined;
  }

  /* ---------- navigation ---------- */
  _choisirService(service) {
    this._service = service;
    garder("service", service.cle);
    this._champ.placeholder = (STATIONS.includes(service.cle) ? tr("Search for a station") : service.cle === APPLE && tr("Track or artist")) || tr("Track, album, artist, playlist");
    this._cherche = "";
    this._resultats = null;
    this._pile = [];
    this._afficher();
    if (!service.complet) this._decouvrir(service);
    if (this._onglet === "recherche" && this._champ.value.trim()) this._saisie(0);
  }

  async _decouvrir(service) {
    if (service.charge || service.complet) return;
    service.charge = true;
    service.erreur = null;
    const visible = () => this._service === service && !this._pile.length && this._onglet === "service";
    try {
      service.rangees.push(...(await this._ws("decouvrir", { service: service.id })).rangees);
      service.complet = true;
    } catch (e) { service.erreur = this._panneDe(e, tr("Service unavailable")); } finally { service.charge = false; }
    if (visible()) { const y = this._page.scrollTop; this._afficher(); this._page.scrollTop = y; }
  }

  _montrerService(service) {
    this._onglet = "service";
    this._fermerLecteur();
    this._choisirService(service);
    this._page.scrollTop = 0;
  }
  _aller(onglet) {
    // Une musique ouverte depuis un autre compte ne change pas celui de l'utilisateur.
    this._service = this._accueil?.services.find((x) => x.cle === this._service?.cle) || this._service;
    if (onglet === "accueil") this._relirePerso();
    if (onglet === "accueil" && Date.now() - (this._compteLu || 0) > 60000) { this._compteLu = Date.now(); this._chargerCompte(); }
    this._pile = [];
    this._onglet = onglet;
    this._fermerLecteur();
    this._afficher();
    this._page.scrollTop = 0;
    if (onglet === "recherche") this._champ.focus();
  }

  _dessinerNav() {
    const b = (nom, texte, actif, action) => el("button", { "aria-current": String(actif), onclick: action }, icone(nom), el("span", {}, texte));
    this._nav.replaceChildren(
      b("accueil", tr("Home"), ["accueil", "service"].includes(this._onglet), () => this._aller("accueil")),
      b("loupe", tr("Search"), this._onglet === "recherche", () => this._aller("recherche")),
      b("horloge", tr("Automatic"), this._onglet === "auto", () => this._aller("auto")),
      b("enceinte", tr("Speakers"), false, () => this._ouvrirPieces()));
    this._dessinerCote();
  }

  _dessinerCote() {
    if (!this._accueil || !this._service) return;
    const g = this._groupe();
    const cle = JSON.stringify([this._tousGroupes().map((x) => x.nom), this._onglet, this._service.id, g, this._active, this._enceintes.map((e) => [this._etat(e.entity)?.state, this._etat(e.entity)?.attributes.media_title])]);
    if (cle === this._coteCle) return;
    this._coteCle = cle;
    const b = (nom, texte, actif, action, sous) => el("button", { "aria-current": String(actif), onclick: action }, typeof nom === "string" ? icone(nom) : nom, el("span", {}, el("div", { class: "coupe" }, texte), sous && el("small", { class: "coupe" }, sous)));
    this._cote.replaceChildren(
      b("accueil", tr("Home"), this._onglet === "accueil", () => this._aller("accueil")),
      b("loupe", tr("Search"), this._onglet === "recherche", () => this._aller("recherche")),
      b("horloge", tr("Automatic"), this._onglet === "auto", () => this._aller("auto")),
      el("h3", {}, tr("Services")),
      ...this._accueil.services.map((x) => b(logo(x, icone("note")), x.nom, x.cle === this._service.cle && this._onglet !== "accueil", () => this._montrerService(x))),
      el("h3", {}, tr("Speakers")),
      ...this._enceintes.map(({ entity: id }) => b("enceinte", this._nom(id), g.includes(id), () => this._activer(id), this._etat(id)?.state === "playing" ? this._etat(id).attributes.media_title || this._etat(id).attributes.media_playlist || tr("Playing") : tr("Paused"))),
      this._enceintes.length > 1 ? b("plus", tr("Group speakers"), false, () => this._ouvrirPieces()) : "",
      ...(this._tousGroupes().length ? [el("h3", {}, tr("Groups")), ...this._tousGroupes().map((x) => b("enceinte", x.nom, false, () => this._appliquerGroupe(x)))] : []));
  }

  _saisie(attente = 450) {
    clearTimeout(this._minuteur);
    const texte = this._champ.value.trim();
    this._effacer.hidden = !texte;
    this._minuteur = setTimeout(async () => {
      if (texte === this._cherche) return;
      this._cherche = texte;
      this._filtre = null;
      this._pile = [];
      this._resultats = null;
      if (texte.length < 2) return this._afficher();
      this._afficher();
      const service = this._service;
      const ici = () => this._cherche === texte && this._service === service;
      try {
        const r = await this._ws("recherche", { texte });
        if (!ici()) return;
        this._resultats = r.rangees;
        if (this._onglet === "recherche" && !this._pile.length) this._afficher();
      } catch (e) {
        if (ici()) this._corpsRecherche(this._vide(this._panneDe(e, tr("Search failed")), () => { this._cherche = null; this._saisie(0); }));
      }
    }, attente);
  }

  async _ouvrir(item) {
    const autre = item.service && compteDe(this._accueil, item.service);
    if (autre && autre !== this._service) this._choisirService(autre);
    const page = { item, y: this._page.scrollTop, service: this._service };
    this._pile.push(page);
    this._afficher();
    this._page.scrollTop = 0;
    const ici = () => this._pile.at(-1) === page;
    try {
      const cle = `${this._service.id}|${item.type}|${item.id}`;
      const garde = this._pages.get(cle);
      if (garde && Date.now() - garde.le < 600000) page.contenu = garde.contenu;
      else {
        page.contenu = await this._ws("contenu", { genre: item.type, objet: item.id });
        this._pages.set(cle, { le: Date.now(), contenu: page.contenu });
      }
      if (ici()) this._afficher();
    } catch (e) {
      if (!ici()) return;
      this._reculer();
      this._dire(this._panneDe(e, tr("Content unavailable")), true);
    }
  }
  _reculer() { const p = this._pile.pop(); this._afficher(); this._page.scrollTop = p?.y || 0; }

  /* ---------- pages ---------- */
  _afficher() {
    this._dessinerNav();
    const page = this._pile.at(-1);
    if (page) this._page.replaceChildren(...this._fiche(page));
    else if (this._onglet === "recherche") {
      this._page.replaceChildren(this._tete(tr("Search")), this._barre, this._puces(), this._comptes(), this._zone = el("div"));
      if (this._resultats) this._corpsRecherche(this._resultats.length ? this._trier(this._resultats) : this._vide(tr("No results for “{x}”", { x: this._cherche })));
      else if (this._cherche?.length > 1) this._corpsRecherche(this._os());
      else this._corpsRecherche(this._vide(STATIONS.includes(this._service.cle) ? tr("Search for a station by name.") : tr("Search for a track, an artist or an album.")));
    } else this._page.replaceChildren(...(this._onglet === "auto" ? this._pageAuto() : this._onglet === "service" ? this._pageService() : this._pageAccueil()));
    this._marquer();
  }
  /* Une puce par sorte de resultat ; une fois choisie, tout ce qui a ete trouve est montre. */
  _trier(rangees) {
    const sortes = [...new Set(rangees.map((r) => r.titre))];
    if (!sortes.includes(this._filtre)) this._filtre = null;
    const puce = (v, texte) => el("button", { class: "puce", "aria-pressed": String(this._filtre === v), onclick: () => {
      this._filtre = v;
      this._corpsRecherche(this._trier(rangees));
      this._marquer();
      [...this._zone.querySelectorAll(".puce")].find((n) => n.getAttribute("aria-pressed") === "true")?.focus({ preventScroll: true });
    } }, texte);
    return [
      sortes.length > 1 && el("div", { class: "puces", role: "group", "aria-label": tr("Show") }, puce(null, tr("All")), sortes.map((x) => puce(x, tr(x)))),
      this._service.cle === APPLE && el("p", { class: "aide" }, tr("Sonos only searches artists and tracks in Apple Music. Open an artist to see the albums.")),
      ...rangees.filter((r) => !this._filtre || r.titre === this._filtre).flatMap((r) => this._rangee(this._filtre ? { ...r, tout: true } : r)),
    ].filter(Boolean);
  }
  _corpsRecherche(...n) { this._zone?.replaceChildren(...n.flat()); }
  _tete(titre) { return el("div", { class: "tete" }, el("h1", {}, titre)); }
  _puces() {
    const s = this._accueil.services;
    return s.length < 2 ? "" : el("div", { class: "puces services", role: "group", "aria-label": tr("Services") }, s.map((x) => el("button", { class: "puce", "aria-pressed": String(x.cle === this._service.cle), onclick: () => x.cle !== this._service.cle && this._choisirService(x) }, logo(x, ""), x.nom)));
  }
  /* Comptes du service affiche : en changer ne touche ni a ce qui joue, ni au compte par defaut. */
  _comptes() {
    const s = this._service, tous = this._accueil.tous.filter((x) => x.cle === s.cle);
    const choisi = this._perso.comptes?.[s.cle], perdu = choisi && !tous.some((x) => x.id === choisi);
    if (tous.length < 2 && !perdu) return "";
    const habituel = choisi ? choisi === s.id : s.defaut;
    return el("div", { class: "comptes" },
      perdu && el("p", { class: "aide" }, s.compte ? tr("The account you had chosen is no longer available. {x} is used instead.", { x: s.compte }) : tr("The account you had chosen is no longer available. The remaining one is used instead.")),
      el("div", { class: "puces", role: "group", "aria-label": tr("Account") },
        tous.length > 1 && tous.map((x) => el("button", { class: "puce", "aria-pressed": String(x === s), onclick: () => x !== this._service && this._changerCompte(x) }, x.compte)),
        !habituel && el("button", { class: "lien", onclick: () => this._retenirCompte(s) }, tr("Use by default"))));
  }
  _changerCompte(x) {
    const s = this._accueil.services;
    s[s.findIndex((y) => y.cle === x.cle)] = x;
    this._choisirService(x);
    this._page.querySelector(".comptes [aria-pressed=true]")?.focus({ preventScroll: true });
  }
  async _retenirCompte(x) {
    await this._modifierPerso((p) => { p.comptes[x.cle] = x.id; }, tr("{x} is now your {y} account", { x: x.compte || x.nom, y: x.nom }));
    if (this._service !== x || this._pile.length) return;
    this._page.querySelector(".comptes")?.replaceWith(this._comptes());
    this._page.querySelector(".comptes [aria-pressed=true]")?.focus({ preventScroll: true });
  }

  /* L'accueil reunit tous les services, comme l'appli Sonos ; chaque service garde sa propre page. */
  _pageAccueil() {
    const services = this._accueil.services, recents = this._recents(), tv = this._choisirTV(), favoris = this._compte?.favoris || [];
    const rangee = (titre, items, sous) => (items.length ? this._rangee({ titre, items, melange: true, sous }) : []);
    const blocs = {
      presets: () => this._sectionPrereglages(),
      recently_played: () => (this._compte || recents.length ? rangee("Recently played", recents, this._compte?.recents.length > 0 && tr("Shared by everyone who uses this Sonos account")) : this._os()),
      services: () => [el("div", { class: "rangee" }, el("h2", {}, tr("Your services"))),
        el("div", { class: "disques" }, services.map((x) => el("button", { onclick: () => this._montrerService(x) }, logo(x, el("i", { class: "sans" }, icone("note"))), el("span", { class: "coupe" }, x.nom))))],
      pinned: () => rangee("Pinned items", this._favoris()),
      sonos_favourites: () => rangee("Sonos favourites", favoris),
      sonos_playlists: () => rangee("Sonos playlists", this._sonos || []),
      sources: () => (tv.length ? [el("div", { class: "rangee" }, el("h2", {}, tr("Your sources"))), ...tv.map((id) => el("button", { class: "source", onclick: () => { this._activer(id); this._agir("media_player", "select_source", { source: "TV" }, id); } }, el("span", { class: "sans" }, icone("tv")), `${tr("TV")} · ${this._nom(id)}`))] : []),
    };
    return [this._tete(this._config.titre || tr("Your sound system")), ...new Set(this._config.rangees || RANGEES)].flatMap((x) => (blocs[x] ? blocs[x]() : [x])).filter(Boolean);
  }

  _pageService() {
    const s = this._service;
    const recents = this._recents().filter((x) => compteDe(this._accueil, x.service) === s).slice(0, 6);
    return [
      this._tete(s.nom), this._puces(), this._comptes(),
      recents.length ? el("div", { class: "reprises", role: "group", "aria-label": tr("Recently played") }, recents.map((x) => el("button", { class: "reprise", "aria-label": tr("Play {x}", { x: x.titre }), onclick: () => this._lire(x) }, this._pochette(x), el("span", {}, x.titre)))) : "",
      s.rangees.length > 2 ? el("div", { class: "puces", role: "group", "aria-label": tr("Go to") }, s.rangees.map((r, k) => el("button", { class: "puce", onclick: () => this._sauter(k) }, tr(r.titre)))) : "",
      ...s.rangees.flatMap((r, k) => { const n = this._rangee(r); n[0].dataset.rang = k; return n; }),
      ...(s.erreur ? [this._vide(s.erreur, () => { this._decouvrir(s); this._afficher(); })] : s.complet ? (s.rangees.length ? [] : [this._vide(tr("Nothing to show for this service."))]) : this._os()),
    ].filter(Boolean);
  }

  _sauter(k) {
    const n = this._page.querySelector(`[data-rang="${k}"]`);
    if (!n) return;
    this._page.scrollTop += n.getBoundingClientRect().top - this._page.getBoundingClientRect().top - 12;
    n.tabIndex = -1;
    n.focus({ preventScroll: true });
  }

  _os() { return [el("div", { class: "os", style: "width:160px;height:22px;margin:28px 0 12px" }), el("div", { class: "rail" }, Array.from({ length: 6 }, () => el("div", { class: "tuile" }, el("div", { class: "os", style: "aspect-ratio:1" }))))]; }
  _squelette() { this._page.replaceChildren(...this._os(), ...this._os()); }
  _vide(texte, reessayer) { return el("div", { class: "vide" }, texte, reessayer && el("button", { class: "bouton", onclick: reessayer }, tr("Try again"))); }
  _message(texte, reessayer) { this._page.replaceChildren(this._vide(texte, reessayer)); }
  /* Sans enceinte, rien ne peut marcher : le dire, et tout remettre en place pour un nouvel essai. */
  _sansEnceinte(boite) {
    if (this._enceintes.length) return false;
    const avant = [...boite.childNodes];
    boite.replaceChildren(this._vide(sansEnceinte(this._accueil), () => { boite.replaceChildren(...avant); this._charger(); }));
    return true;
  }

  _remplir(boite, url, rate) {
    boite.querySelector("img")?.remove();
    if (!sur(url)) return;
    const img = el("img", { alt: "", loading: "lazy", decoding: "async" });
    img.addEventListener("error", () => { img.remove(); rate?.(); });
    img.src = url;
    boite.append(img);
  }
  /* Sans image, une grande vignette porte le nom de la musique. */
  _pochette(item, rate, nom) {
    const b = el("span", { class: "pochette" }, icone("note"));
    const nommer = () => nom && b.replaceChildren(el("span", { class: "nomme", "aria-hidden": "true" }, el("span", {}, nom)));
    if (!sur(item.image)) nommer();
    this._remplir(b, item.image, () => { nommer(); rate?.(); });
    return b;
  }

  _tuile(item) {
    const dossier = item.type === "dossier", jouable = item.type !== "artiste" && !dossier, station = ["station", "playlist_sonos"].includes(item.type);
    const ouvrir = () => (station || item.type === "titre" ? this._lire(item) : this._ouvrir(item));
    return el("div", { class: `tuile ${item.type}` },
      el("div", { class: "boite" },
        el("button", { style: "display:block;width:100%", "aria-label": tr(station || item.type === "titre" ? "Play {x}" : "Open {x}", { x: item.titre }), onclick: ouvrir }, this._pochette(item, null, item.titre)),
        jouable && el("button", { class: "vite", "aria-label": tr("Play {x}", { x: item.titre }), onclick: () => this._lire(item) }, icone("lire"))),
      el("div", { class: "bas" },
        el("button", { tabindex: -1, onclick: ouvrir }, el("b", {}, item.titre), this._legende(item)),
        !dossier && el("button", { class: "rond", "aria-label": tr("Options for {x}", { x: item.titre }), onclick: () => this._menu(item) }, icone("points"))));
  }

  /* Sur l'accueil, ou les services se melangent, le logo dit d'ou vient chaque musique. */
  _legende(item) {
    const s = this._onglet === "accueil" && !this._pile.length && item.service && compteDe(this._accueil, item.service);
    const texte = item.artiste || (s ? tr({ playlist: "Playlist", album: "Album", station: "Station", artiste: "Artist", titre: "Track" }[item.type] || "") : "");
    if (!s) return texte && el("small", { class: "coupe" }, texte);
    return el("small", { class: "origine" }, logo(s, ""), el("span", { class: "coupe" }, texte));
  }

  _rangee(r) {
    const tete = (suite) => el("div", { class: "rangee" }, el("h2", {}, tr(r.titre), r.sous && el("small", {}, r.sous)), suite);
    if (r.items[0]?.type === "titre" && !r.melange) {
      const tout = r.tout || this._ouvertes.has(r.titre);
      const liste = tout ? r.items : r.items.slice(0, 5);
      return [tete(!r.tout && r.items.length > 5 && this._basculer(r, tout)), ...liste.map((t) => this._piste(t))];
    }
    const tout = r.grille || r.tout || this._ouvertes.has(r.titre); // le contenu d'un dossier est montre en entier
    return [tete(!r.grille && !r.tout && r.items.length > 3 && this._basculer(r, tout)), el("div", { class: tout ? "grille" : "rail" }, r.items.map((i) => this._tuile(i)))];
  }
  _basculer(r, ouvert) {
    return el("button", { class: "lien", onclick: () => { ouvert ? this._ouvertes.delete(r.titre) : this._ouvertes.add(r.titre); const y = this._page.scrollTop; this._afficher(); this._page.scrollTop = y; } }, ouvert ? tr("Show less") : tr("See all"));
  }

  _piste(t, page, rang) {
    return el("div", { class: "piste", "data-titre": t.titre },
      el("button", { class: "corps", "aria-label": tr("Play {x}", { x: t.titre }), onclick: () => (page ? this._lire(page.item, { debut: t.id }) : this._lire(t)) },
        page?.item.type === "album" ? el("span", { class: "num" }, String(rang + 1)) : this._pochette(t),
        el("span", { class: "texte" }, el("b", { class: "coupe" }, t.titre), el("small", { class: "coupe" }, t.artiste)),
        t.duree ? el("time", {}, temps(t.duree)) : ""),
      el("button", { class: "rond", "aria-label": tr("Options for {x}", { x: t.titre }), onclick: () => this._menu(t) }, icone("points")));
  }
  _marquer() {
    const titre = !this._i?.muette && this._i?.titre;
    this._page.querySelectorAll(".piste[data-titre]").forEach((n) => n.classList.toggle("actif", !!titre && n.dataset.titre === titre));
  }

  _fiche(page) {
    const { item, contenu } = page;
    const artiste = item.type === "artiste", dossier = item.type === "dossier";
    const n = contenu?.titres.length || 0;
    const total = contenu?.titres.reduce((s, t) => s + (t.duree || 0), 0) || 0;
    const details = [item.artiste, !artiste && !dossier && contenu && nombre(n), total > 0 && (total >= 3600 ? `${Math.floor(total / 3600)} h ${Math.round((total % 3600) / 60)} min` : `${Math.round(total / 60)} min`)].filter(Boolean).join(" · ");
    return [
      item.image && el("div", { class: "halo" }, sur(item.image) && el("img", { alt: "", src: item.image })),
      el("button", { class: "rond", style: "margin:-6px 0 6px -10px", "aria-label": tr("Back"), onclick: () => this._reculer() }, icone("retour")),
      el("div", { class: `fiche${artiste ? " rondelle" : ""}` }, this._pochette(item),
        el("div", {}, el("h1", {}, item.titre), el("p", {}, details),
          !artiste && n > 0 && el("div", { class: "actions" },
            el("div", { class: "pilule" },
              el("button", { class: "bouton", "aria-label": tr("Play {x}", { x: item.titre }), onclick: () => this._lire(item) }, icone("lire"), el("span", { class: "coupe", "data-ou": true }, this._nomGroupe())),
              el("button", { class: "ou", "aria-label": tr("Where to listen?"), onclick: () => this._ouvrirPieces() }, icone("bas"))),
            el("button", { class: "bouton", onclick: () => this._lire(item, { aleatoire: true }) }, icone("melange"), tr("Shuffle")),
            el("button", { class: "rond", "aria-label": tr("More options"), onclick: () => this._menu(item) }, icone("points"))),
          artiste && el("div", { class: "actions" }, el("button", { class: "bouton", onclick: async () => { await this._epingler(item); if (this._pile.at(-1) === page) this._afficher(); } }, icone("epingle"), this._epingle(item) ? tr("Pinned") : tr("Pin"))))),
      ...(contenu
        ? [...contenu.titres.map((t, k) => this._piste(t, page, k)), ...contenu.rangees.flatMap((r) => this._rangee(r)), !n && !contenu.rangees.length && this._vide(tr("Nothing to play here."))]
        : Array.from({ length: 6 }, () => el("div", { class: "os", style: "height:48px;margin-bottom:12px" }))),
    ].filter(Boolean);
  }

  /* ---------- lancer une musique ---------- */
  async _lire(item, { mode = "lire", aleatoire = false, debut, enceintes = this._groupe() } = {}) {
    const cle = JSON.stringify([item.type, item.id, mode, aleatoire, debut, enceintes]);
    if (this._envoi?.cle === cle) return; // double appui sur le meme bouton
    const envoi = { cle }, dernier = () => this._envoi === envoi;
    this._envoi = envoi; // un nouveau choix remplace aussitot le precedent
    const ou = enceintes.length > 1 && enceintes.length === this._enceintes.length ? tr("Whole home") : enceintes.length > 2 ? `${this._nom(enceintes[0])} + ${enceintes.length - 1}` : enceintes.map((x) => this._nom(x)).join(" + ");
    this._dire(tr("Sending to {x}…", { x: ou }), false, 0);
    const { type, id, titre, artiste = "", album = "", image, duree = 0 } = item;
    const service = item.service || this._service.id;
    try {
      const r = await this._ws("lire", {
        service, enceintes, mode, aleatoire, ...(debut ? { debut } : {}),
        element: { type, id, titre, artiste, album, image: image || "", duree },
      });
      if (dernier()) this._dire(mode === "lire" ? `${titre} · ${ou}` : tr(mode === "ensuite" ? "{x}: up next" : "{x}: added to the queue", { x: titre }));
      if (mode === "lire" && r.titres) this._retenir({ service, type, id, titre, artiste, album, image: image || "", duree });
    } catch (e) { if (dernier()) this._dire(this._panneDe(e, tr("Could not play")), true); } finally { if (dernier()) this._envoi = null; }
  }
  _retenir(x) {
    if (this._compte && !["titre", "playlist_sonos"].includes(x.type)) { // Sonos met un moment a l'ecrire dans son historique
      this._compte = { ...this._compte, recents: [x, ...this._compte.recents.filter((y) => y.id !== x.id || y.service !== x.service)] };
      this._rafraichirAccueil?.();
    }
    garder("recents", [x, ...lireMem("recents", []).filter((y) => y.id !== x.id || y.service !== x.service)].slice(0, 30));
    if (x.type === "station" && x.image) { // Sonos ne donne pas toujours la pochette d'une station
      this._garderPochette(x.titre, x.image);
    }
  }

  _dire(texte, erreur = false, duree = 3500) {
    clearTimeout(this._fin);
    this._toast.className = erreur ? "toast erreur" : "toast";
    this._toast.textContent = texte;
    if (duree) this._fin = setTimeout(() => { this._toast.textContent = ""; }, erreur ? 7000 : duree);
  }
}

/* ====================================================================
   Petit lecteur au style « Glassy » : verre clair, boutons blancs, accent cuivre.
   Il reprend toute la logique du grand lecteur et n'en change que l'affichage.
   ==================================================================== */
const STYLE_MINI = `
:host{display:block;height:100%}
*{box-sizing:border-box;min-width:0;-webkit-tap-highlight-color:transparent}
[hidden]{display:none!important}
.app{--encre:#2a211a;--gris:rgba(42,33,26,.72);--blanc:rgba(255,255,255,.82);--vif:#c2501a;--carte:rgba(255,255,255,.7);--jauge:#e0692a;--creux:rgba(42,33,26,.14);--surv:#fff;
 position:relative;display:grid;grid-template-rows:auto 66px 14px 40px 40px;gap:10px;padding:14px;overflow:hidden;
 border:1px solid rgba(255,255,255,.45);border-radius:22px;color:var(--encre);font-size:14.5px;line-height:1.25;
 background:linear-gradient(150deg,rgba(255,252,247,.72),rgba(255,248,238,.48));box-shadow:0 4px 18px rgba(60,40,22,.08)}
.app.fixe{grid-template-rows:minmax(0,1fr) 66px 14px 40px 40px}
button,input{font:inherit;color:inherit}
button{border:0;padding:0;margin:0;background:none;cursor:pointer;text-align:left;touch-action:manipulation}
button:active{transform:scale(.96)}
button:focus-visible,input:focus-visible{outline:2px solid var(--vif);outline-offset:2px}
svg{width:21px;height:21px;fill:currentColor;flex:none;display:block}
.coupe{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.zone{position:relative;aspect-ratio:1}
.fixe .zone{aspect-ratio:auto;height:100%}
.pochette{position:relative;display:block;width:100%;height:100%;border-radius:18px;overflow:hidden;background:rgba(42,33,26,.1);color:var(--gris)}
.pochette>svg{position:absolute;inset:0;margin:auto;width:56px;height:56px}
.pochette img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.coin{position:absolute;top:10px;width:44px;height:44px;border-radius:50%;display:grid;place-items:center;background:rgba(255,255,255,.88);color:#2a211a;box-shadow:0 2px 10px rgba(60,40,22,.22)}
.coin.g{left:10px}.coin.d{right:10px}
/* Petite hauteur : les deux boutons cote a cote, et le volet sur toute la carte. */
.fixe .zone>.art{container:art/size}
@container art (max-height:115px){
 .coin{top:50%;translate:0 -50%}
 .choisir{top:50%;bottom:auto;translate:0 -50%;min-height:44px}
 .coin.g~.choisir{left:64px}
}
.couvre .zone{position:static}
.couvre .volet{inset:14px}
.couvre>*:not(.zone):not(.toast){visibility:hidden}
.fenetre{width:min(440px,92vw);max-width:none;padding:14px;border:0;border-radius:22px;background:#fbf5ec;color:var(--encre);box-shadow:0 12px 50px rgba(0,0,0,.4)}
.fenetre::backdrop{background:rgba(0,0,0,.5)}
.fenetre .volet{position:static;height:min(70vh,560px)}
.classic .fenetre{background:#fff}.classic.nuit .fenetre{background:#201d28}.sonos .fenetre{background:var(--teinte-art,#2b3437)}
.volet{position:absolute;inset:0;display:flex;flex-direction:column;gap:8px}
.volet .tete{display:flex;align-items:center;justify-content:space-between;flex:none;min-height:40px;font-size:17px;font-weight:600}
.volet .liste{flex:1;min-height:0;overflow-y:auto;overscroll-behavior:contain;display:flex;flex-direction:column;gap:8px;scrollbar-width:none;border-radius:16px}
.volet .liste::-webkit-scrollbar{display:none}
.volet h3{margin:4px 2px 0;font-size:13px;font-weight:500;color:var(--gris)}
.ligne{display:flex;align-items:center;flex:none;min-height:48px;border-radius:16px;background:var(--carte)}
.ligne.ici{background:var(--vif);color:var(--surv)}
.ligne .nom{flex:1;display:flex;align-items:center;gap:9px;min-height:48px;padding:0 6px 0 12px}
.ligne .nom>span:last-child{flex:1}
.ligne b{font-weight:500}
.ligne small{font-size:12.5px;opacity:.85}
.ligne .pochette{width:38px;height:38px;border-radius:10px;flex:none;margin-left:-6px}
.ligne .pochette>svg{width:20px;height:20px}
.ligne .bas{width:46px;height:48px;display:grid;place-items:center;flex:none}
.ligne .bas:disabled{opacity:.5;cursor:default}
.duo{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;flex:none}
.sombre{min-height:44px;border-radius:22px;background:rgba(52,39,28,.85);color:#fff;font-weight:600;text-align:center;padding:0 12px}
.titres{display:flex;flex-direction:column;justify-content:center}
.titres small{font-size:13px;color:var(--gris)}
.titres b{font-size:18px;font-weight:600}
.titres i{font-style:normal;font-size:14px;color:var(--gris);min-height:1.25em}
.barre{display:grid;gap:8px;grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,1.5fr) minmax(0,1fr) minmax(0,1fr)}
.barre.son{grid-template-columns:52px minmax(0,1fr) 38px 52px;align-items:center}
.rond{position:relative;display:grid;place-items:center;height:40px;border-radius:20px;background:var(--blanc)}
.rond.jouer svg{width:28px;height:28px}
.rond[aria-pressed=true]{background:var(--vif);color:var(--surv)}
.rond:disabled{opacity:.45;cursor:default}
.pct{font-size:13px;font-weight:600;text-align:right;font-variant-numeric:tabular-nums}
.avance{display:grid;align-items:center}
.durees{display:none}
input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:40px;margin:0;background:none;cursor:pointer;touch-action:none}
.avance input{height:14px}
input[type=range]::-webkit-slider-runnable-track{height:8px;border-radius:4px;background:linear-gradient(to right,var(--jauge) var(--p,0%),var(--creux) var(--p,0%))}
input[type=range]::-moz-range-track{height:8px;border-radius:4px;background:linear-gradient(to right,var(--jauge) var(--p,0%),var(--creux) var(--p,0%))}
.avance input::-webkit-slider-runnable-track{height:4px}.avance input::-moz-range-track{height:4px}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:18px;height:18px;margin-top:-5px;border-radius:50%;background:#fff;box-shadow:0 1px 5px rgba(60,40,22,.4)}
input[type=range]::-moz-range-thumb{width:18px;height:18px;border:0;border-radius:50%;background:#fff;box-shadow:0 1px 5px rgba(60,40,22,.4)}
.avance input::-webkit-slider-thumb{width:12px;height:12px;margin-top:-4px}.avance input::-moz-range-thumb{width:12px;height:12px}
.avance input:disabled{opacity:.5;cursor:default}.avance input:disabled::-webkit-slider-thumb{opacity:0}.avance input:disabled::-moz-range-thumb{opacity:0}
.toast{position:absolute;z-index:3;left:14px;right:14px;bottom:110px;padding:11px 16px;border-radius:18px;background:rgba(52,39,28,.94);color:#fff;font-weight:500;text-align:center;pointer-events:none}
.toast.erreur{background:#9a2b12}
.toast:empty{display:none}
.vide{padding:16px;text-align:center;color:var(--gris)}
.vide .bouton{display:block;min-height:44px;margin:12px auto 0;padding:0 18px;border-radius:22px;background:var(--blanc);color:var(--encre);font-weight:600}
.choisir{position:absolute;left:10px;right:10px;bottom:10px;min-height:46px;display:flex;align-items:center;justify-content:center;gap:8px;border-radius:23px;background:rgba(255,255,255,.92);color:#2a211a;font-weight:600;box-shadow:0 2px 10px rgba(60,40,22,.22)}
.cherche{flex:none;width:100%;height:46px;padding:0 16px;border:0;border-radius:23px;background:var(--blanc);font-size:16px}
.cherche::placeholder{color:var(--gris)}
.services{display:flex;gap:6px;overflow-x:auto;flex:none;scrollbar-width:none}
.logo{width:26px;height:26px;border-radius:50%;object-fit:cover;flex:none;box-shadow:0 0 0 1px rgba(128,128,128,.35)}
.services button{flex:none;display:flex;align-items:center;gap:8px;min-height:44px;padding:0 14px;border-radius:22px;background:var(--blanc);font-weight:500}
.services button[aria-pressed=true]{background:var(--vif);color:#fff}
.app.classic{--encre:#1b1822;--gris:#645f70;--blanc:#e9e7ee;--vif:#d43d2c;--carte:#e9e7ee;--jauge:#d43d2c;--creux:#dfdce6;--surv:#fff;border:0;background:#fff;box-shadow:0 2px 16px rgba(0,0,0,.14)}
.app.classic.nuit{--encre:#f6f3fa;--gris:#aea7bd;--blanc:#2c2837;--vif:#ff7a66;--carte:#2c2837;--jauge:#ff7a66;--creux:#322e3e;--surv:#1d0f0c;background:#201d28}
.classic .pochette{border-radius:12px;background:var(--creux)}
.classic .rond.jouer,.sonos .rond.jouer{background:var(--vif);color:var(--surv)}
.app.sonos{--encre:#fff;--gris:rgba(255,255,255,.76);--blanc:rgba(255,255,255,.14);--vif:#fff;--carte:rgba(255,255,255,.12);--jauge:#fff;--creux:rgba(255,255,255,.28);--surv:#0b0b0c;border:0;border-radius:14px;background:var(--teinte-art,#2b3437);transition:background .6s}
.sonos .pochette{border-radius:8px;background:rgba(255,255,255,.12)}
.sonos .services button[aria-pressed=true]{color:var(--surv)}
`;

class SonosCatalogueMini extends SonosCatalogueLecteur {
  getCardSize() { return 9; }
  getGridOptions() { return { columns: 12, min_columns: 6 }; }

  connectedCallback() { this._horloge = setInterval(() => this._temps(), 1000); }
  _theme() {
    const classic = this._config.theme === "classic";
    this._app?.classList.toggle("classic", classic);
    this._app?.classList.toggle("sonos", this._config.theme === "sonos");
    this._app?.classList.toggle("nuit", classic && this._hass.themes?.darkMode !== false);
  }
  _ambiance(url) { if (this._config.theme === "sonos") this._teinter(url); }
  _marquer() {}
  _marquerMinuterie() {}
  _dessinerCote() { if (this._volet === "musique") this._dessinerMusique(); }

  async _demarrer() {
    this._pret = true;
    this._pile = [];
    this._onglet = "mini";
    this._perso = { favoris: [], groupes: [], prereglages: [] };
    this._cherchees = new Set();
    this._refs = { titre: [], qui: [], art: [], jouer: [], pos: [], ecoule: [], duree: [], vol: [], muet: [], melange: [], repete: [], saut: [], ou: [] };
    this._lecteur = el("div"); // le grand lecteur n'existe pas ici
    this.attachShadow({ mode: "open" });
    const r = this._refs;
    const b = (liste, nom, label, action, classe = "") => {
      const n = el("button", { class: `rond ${classe}`, "aria-label": label, onclick: action }, icone(nom));
      if (liste) r[liste].push(n);
      return n;
    };
    const art = el("div", { class: "pochette" }, icone("note"));
    const t = el("b", { class: "coupe" }), q = el("i", { class: "coupe" });
    this._sous = el("small", { class: "coupe" });
    r.art.push(art); r.titre.push(t); r.qui.push(q);
    const plein = this._config.lien;
    const choix = this._config.choix_musique || "inline";
    this._vueArt = el("div", { class: "art", style: "height:100%" }, art,
      plein && el("button", { class: "coin g", "aria-label": tr("Open the full player"), onclick: () => this._naviguer(plein) }, icone("agrandir")),
      choix !== "hidden" && el("button", { class: "choisir", "aria-haspopup": choix === "popup" ? "dialog" : null, onclick: () => this._montrer("musique") }, icone("note"), tr("Choose music")));
    this._vueVolet = el("div", { class: "volet", hidden: true });
    this._fenetre = choix === "popup" && el("dialog", { class: "fenetre", "aria-label": tr("Music"),
      onclose: () => { if (this._volet === "musique") this._montrer(null); },
      onclick: (e) => { if (e.target === this._fenetre) this._fenetre.close(); } }, el("div", { class: "volet" }));
    this._vueMusique = this._fenetre ? this._fenetre.firstChild : this._vueVolet;
    this._pct = el("span", { class: "pct" });
    this._boutonPieces = b(null, "enceintes", tr("Speakers"), () => this._montrer(this._volet === "pieces" ? null : "pieces"));
    const vol = this._creerVolume(() => this._groupe(), tr("Volume"));
    vol.addEventListener("input", () => { this._pct.textContent = pourcent(vol.value); });
    r.vol.push(vol);
    this._toast = el("div", { class: "toast", role: "status" });
    this._app = el("div", { class: `app${this._config.hauteur ? " fixe" : ""}` },
      this._vueZone = el("div", { class: "zone" }, this._vueArt, this._vueVolet),
      el("div", { class: "titres" }, this._sous, t, q),
      this._creerAvance(),
      el("div", { class: "barre" },
        b("melange", "melange", tr("Shuffle play"), () => this._media("shuffle_set", { shuffle: !this._i.melange })),
        b("saut", "precedent", tr("Previous track"), () => this._media("media_previous_track")),
        b("jouer", "lire", tr("Play"), () => (this._retour ? this._agir("sonos", "play_queue", {}, this._chef()) : this._media(this._i.joue ? "media_pause" : "media_play")), "jouer"),
        b("saut", "suivant", tr("Next track"), () => this._media("media_next_track")), this._boutonPieces),
      el("div", { class: "barre son" }, b(null, "moins", tr("Volume down"), () => this._pas(-5)), vol, this._pct, b(null, "volume", tr("Volume up"), () => this._pas(5))),
      this._toast, this._fenetre);
    if (this._config.hauteur) this._app.style.height = String(this._config.hauteur).replace(/^(\d+)$/, "$1px");
    this.shadowRoot.append(el("style", {}, STYLE_MINI), this._app);
    this._theme();
    await this._charger();
  }

  async _charger() {
    const choisir = () => {
      const ids = this._enceintes.map((e) => e.entity), garde = this._config.depart || lireMem("enceinte");
      this._active = ids.includes(garde) ? garde : ids.find((i) => this._etat(i)?.state === "playing") || ids[0];
      this._actualiser();
    };
    if (this._enceintes.length) choisir(); // les commandes marchent sans attendre le catalogue
    await this._chargerPerso();
    try {
      this._accueil = await this._lireAccueil();
      this._service = this._accueil.services[0];
      const avant = this._enceintes.length;
      this._enceintes = enceintesPermises(this._accueil, this._config);
      if (this._sansEnceinte(this._app)) return;
      if (this._enceintes.length === avant) this._actualiser(); else choisir();
    } catch (e) { this._panne = this._panneDe(e, tr("Catalogue unavailable")); this._panneCatalogue = true; }
    Promise.all([this._chargerSonos(), this._chargerCompte()]).then(() => { if (this._volet === "musique") this._dessinerMusique(); });
    if (this._volet === "musique") this._dessinerMusique();
  }


  _pas(delta) {
    const g = this._groupe();
    g.forEach((id) => this._agir("media_player", "volume_set", { volume_level: +borne((this._etat(id)?.attributes.volume_level || 0) + delta / 100).toFixed(2) }, id));
  }

  _actualiser() {
    if (!this._active) return;
    super._actualiser();
    const e = this._etat(this._chef());
    const tv = e?.attributes.source === "TV";
    this._retour = tv && e.attributes.queue_size > 0; // la file attend derriere le son de la TV
    if (tv) { this._refs.titre[0].textContent = tr("TV sound"); this._refs.qui[0].textContent = this._retour ? tr("▶ to go back to the music") : ""; }
    if (this._retour) {
      const n = this._refs.jouer[0];
      n.replaceChildren(icone("lire"));
      n.setAttribute("aria-label", tr("Back to the music"));
      n.disabled = false;
    }
    const etat = { playing: tr("Playing"), paused: tr("Paused"), idle: tr("Idle"), buffering: tr("Loading…"), unavailable: tr("Offline") }[e?.state === "idle" && this._i.muette ? "paused" : e?.state] || tr("Offline");
    const g = this._groupe();
    this._sous.textContent = `${[this._active, ...g.filter((x) => x !== this._active)].map((x) => this._nom(x)).join(" + ")} · ${etat}`;
    if (!this._glisse) this._pct.textContent = pourcent(Math.round(this._refs.vol[0].value));
    this._boutonPieces.setAttribute("aria-pressed", String(g.length > 1));
  }

  /* La pochette laisse sa place au choix des enceintes ou de la musique. */
  _montrer(volet) {
    const fenetre = volet === "musique" && this._fenetre, ici = volet && !fenetre;
    this._volet = volet;
    this._vueArt.hidden = !!ici;
    this._vueVolet.hidden = !ici;
    this._app.classList.toggle("couvre", !!(ici && this._config.hauteur && this._vueZone.clientHeight < 260));
    this._feuillePieces = volet === "pieces" ? this._vueVolet : null;
    if (volet === "pieces") this._dessinerPieces();
    if (volet === "musique") { this._musiqueCle = null; this._dessinerMusique(); }
    if (fenetre && !fenetre.open) fenetre.showModal();
    if (!volet && this._fenetre?.open) this._fenetre.close();
  }
  _fermerPieces() { this._montrer(null); }
  _tete(titre) {
    return el("div", { class: "tete" }, titre, el("button", { class: "rond", style: "width:44px", "aria-label": this._volet === "musique" && this._fenetre ? tr("Close") : tr("Back to the artwork"), onclick: () => this._montrer(null) }, icone("croix")));
  }

  _dessinerPieces() {
    const g = this._groupe(), tous = this._enceintes.map((e) => e.entity), y = this._vueVolet.querySelector(".liste")?.scrollTop || 0;
    const groupes = this._tousGroupes(), partout = tous.every((x) => g.includes(x));
    this._vueVolet.replaceChildren(this._tete(tr("Listen on")), el("div", { class: "liste" },
      tous.map((id) => {
        const e = this._etat(id), dedans = g.includes(id), hors = !e || e.state === "unavailable";
        const v = Math.round((e?.attributes.volume_level || 0) * 100);
        return el("div", { class: `ligne${dedans ? " ici" : ""}`, style: hors ? "opacity:.45" : null },
          el("button", { class: "nom", disabled: hors, "aria-label": tr("Control {x}", { x: this._nom(id) }), onclick: () => { this._activer(id); this._montrer(null); } },
            icone("enceinte"), el("span", {}, el("b", { class: "coupe" }, this._nom(id)), el("small", { class: "coupe" }, hors ? tr("Offline") : `${e.state === "playing" ? tr("Playing") : tr("Paused")} · ${pourcent(v)}`))),
          tous.length > 1 && el("button", { class: "bas", disabled: hors || (dedans && g.length < 2), "aria-pressed": String(dedans), "aria-label": dedans ? tr("Remove {x} from the group", { x: this._nom(id) }) : tr("Add {x} to the group", { x: this._nom(id) }), onclick: () => this._grouper(id) }, icone(dedans ? "coche" : "plus")));
      }),
      el("div", { class: "duo" },
        tous.length > 1 && el("button", { class: "sombre coupe", onclick: () => (partout
          ? this._agir("media_player", "unjoin", {}, g.filter((x) => x !== this._chef()))
          : this._agir("media_player", "join", { group_members: tous.filter((x) => !g.includes(x)) }, this._chef())) }, partout ? tr("Ungroup all") : tr("Everywhere")),
        groupes.map((x) => el("button", { class: "sombre coupe", onclick: () => { this._montrer(null); this._appliquerGroupe(x); } }, x.nom)))));
    this._vueVolet.querySelector(".liste").scrollTop = y;
  }

  _dessinerMusique() {
    const texte = this._champMusique?.value.trim() || "";
    const services = this._accueil?.services || [];
    let blocs;
    if (texte.length > 1) blocs = this._trouves || [];
    else {
      const recents = this._recents().filter((r) => !this._epingle(r)).slice(0, 4);
      blocs = [{ titre: "Pinned items", items: this._favoris() }, { titre: "Recently played", items: recents }, { titre: "Sonos playlists", items: this._sonos || [] },
        ...services.flatMap((s) => s.rangees.slice(0, 1).map((r) => ({ titre: r.titre, items: r.items.map((i) => ({ ...i, service: s.id })) })))];
    }
    blocs = blocs.map((x) => ({ ...x, items: x.items.filter((i) => !["artiste", "dossier"].includes(i.type)) })).filter((x) => x.items.length);
    const cle = JSON.stringify([texte.length > 1, this._cherchant, this._service?.id, this._panne, services.length, blocs.map((x) => x.items.map((i) => i.id))]);
    if (cle === this._musiqueCle) return;
    this._musiqueCle = cle;
    if (!this._champMusique) {
      this._champMusique = el("input", { class: "cherche", type: "search", placeholder: tr("Track, album, playlist…"), "aria-label": tr("Search for music"), autocomplete: "off", enterkeyhint: "search",
        oninput: () => this._chercherMusique(450), onkeydown: (e) => { e.stopPropagation(); if (e.key === "Enter") this._chercherMusique(0); if (e.key === "Escape") this._montrer(null); } });
    }
    if (!this._champMusique.isConnected || this._champMusique.parentNode !== this._vueMusique) {
      this._listeMusique = el("div", { class: "liste" });
      this._choixService = el("div", { class: "services", role: "group", "aria-label": tr("Service") });
      this._vueMusique.replaceChildren(this._tete(tr("Music")), this._champMusique, this._choixService, this._listeMusique);
    }
    this._choixService.hidden = services.length < 2 || texte.length < 2;
    this._choixService.replaceChildren(...services.map((s) => el("button", { "aria-pressed": String(s === this._service), onclick: () => { this._service = s; this._chercherMusique(0); } }, logo(s, ""), s.nom)));
    this._listeMusique.replaceChildren(
      ...blocs.flatMap((x) => [el("h3", {}, tr(x.titre)), ...x.items.map((i) => el("div", { class: "ligne" },
        el("button", { class: "nom", "aria-label": tr("Play {x}", { x: i.titre }), onclick: () => { this._montrer(null); this._lire(i); } },
          this._pochette(i), el("span", {}, el("b", { class: "coupe" }, i.titre), i.artiste && el("small", { class: "coupe" }, i.artiste)))))]),
      ...(blocs.length ? [] : [el("div", { class: "vide" }, this._panne || (!this._accueil || this._cherchant ? tr("Loading…") : texte.length > 1 ? tr("No results for “{x}”", { x: texte }) : tr("Nothing to show.")))]));
  }
  _chercherMusique(attente) {
    clearTimeout(this._attente);
    const texte = this._champMusique.value.trim(), numero = this._numero = (this._numero || 0) + 1;
    this._trouves = [];
    this._cherchant = texte.length > 1;
    if (!this._panneCatalogue) this._panne = null;
    this._dessinerMusique();
    if (!this._cherchant || !this._service) return;
    this._attente = setTimeout(async () => {
      const service = this._service.id;
      let trouves = [], panne = null;
      try { trouves = (await this._ws("recherche", { texte })).rangees.map((r) => ({ titre: r.titre, items: r.items.map((i) => ({ ...i, service })) })); } catch (e) { panne = this._panneDe(e, tr("Search failed")); }
      if (numero !== this._numero) return; // une recherche plus recente est partie
      this._trouves = trouves; this._panne = panne; this._cherchant = false;
      if (this._volet === "musique") this._dessinerMusique();
    }, attente);
  }
}

/* ====================================================================
   Deux cartes au style de l'appli Sonos : « Votre systeme audio » et une barre de lecture.
   ==================================================================== */
const STYLE_CARTES = `
:host{display:block}
*{box-sizing:border-box;min-width:0;-webkit-tap-highlight-color:transparent}
[hidden]{display:none!important}
.app{--fond:#e4e5e8;--plan:#f6f7f8;--encre:#0b0b0c;--gris:#51545b;--trait:rgba(11,11,12,.18);--vif:#0b0b0c;--surv:#fff;--creux:rgba(11,11,12,.09);--coin:14px;
 container:carte/inline-size;position:relative;color:var(--encre);font-size:15px;line-height:1.3}
.app.nuit{--fond:#121213;--plan:#28292b;--encre:#fff;--gris:#b6b8bd;--trait:rgba(255,255,255,.24);--vif:#fff;--surv:#0b0b0c;--creux:rgba(255,255,255,.12)}
.app.classic{--plan:#fff;--fond:#f7f6f9;--encre:#1b1822;--gris:#645f70;--vif:#d43d2c}
.app.classic.nuit{--plan:#201d28;--fond:#15131a;--encre:#f6f3fa;--gris:#aea7bd;--vif:#ff7a66;--surv:#1d0f0c}
.app.glassy{--plan:linear-gradient(150deg,rgba(255,252,247,.78),rgba(255,248,238,.58));--encre:#2a211a;--gris:rgba(42,33,26,.76);--trait:rgba(42,33,26,.18);--vif:#b04512;--surv:#fff;--creux:rgba(255,255,255,.8);--coin:22px}
button,input{font:inherit;color:inherit}
button{border:0;padding:0;margin:0;background:none;cursor:pointer;text-align:left;touch-action:manipulation}
button:focus-visible,input:focus-visible{outline:2px solid var(--vif);outline-offset:2px}
button:disabled{opacity:.4;cursor:default}
svg{width:22px;height:22px;fill:currentColor;flex:none;display:block}
h2{margin:2px 4px 12px;font-size:20px;font-weight:700}
.coupe{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.zones{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));align-items:start}
.zone,.barre{border-radius:var(--coin);background:var(--plan);padding:14px}
.glassy .zone,.glassy .barre{border:1px solid rgba(255,255,255,.5)}
.zone>.noms{font-size:17px;font-weight:650;line-height:1.25;margin-bottom:10px;display:block;width:100%}
.zone.ici{box-shadow:inset 0 0 0 1.5px var(--trait)}
.quoi{display:flex;align-items:center;gap:10px}
.quoi>.texte{flex:1}
.quoi b{font-weight:600}.quoi small{color:var(--gris);font-size:13px}
.pochette{position:relative;display:block;width:44px;aspect-ratio:1;flex:none;border-radius:6px;overflow:hidden;background:var(--creux);color:var(--gris)}
.pochette>svg{position:absolute;inset:0;margin:auto}
.pochette img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.origine{display:flex;align-items:center;gap:6px}
.logo{width:16px;height:16px;border-radius:50%;object-fit:cover;flex:none}
.rond{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;flex:none}
.rond[aria-pressed=true],.rond[aria-expanded=true]{background:var(--creux)}
.rond.jouer{border:1.5px solid var(--trait)}
.son{display:grid;grid-template-columns:44px minmax(0,1fr) 34px;align-items:center;margin-left:-10px}
.pct{font-size:13px;color:var(--gris);text-align:right;font-variant-numeric:tabular-nums}
input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:36px;margin:0;background:none;cursor:pointer;touch-action:none}
input[type=range]::-webkit-slider-runnable-track{height:5px;border-radius:3px;background:linear-gradient(to right,var(--vif) var(--p,0%),var(--trait) var(--p,0%))}
input[type=range]::-moz-range-track{height:5px;border-radius:3px;background:linear-gradient(to right,var(--vif) var(--p,0%),var(--trait) var(--p,0%))}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:15px;height:15px;margin-top:-5px;border-radius:50%;background:var(--vif)}
input[type=range]::-moz-range-thumb{width:15px;height:15px;border:0;border-radius:50%;background:var(--vif)}
.pieces{border-top:1px solid var(--trait);margin-top:12px;padding-top:8px}
.piece{display:grid;grid-template-columns:minmax(0,1fr) 44px;align-items:center}
.piece .nom{min-height:44px;display:flex;align-items:center;font-weight:600}
.piece .son{grid-column:1/-1;margin-top:-8px}
.coche{display:grid;place-items:center;width:26px;height:26px;border-radius:50%;border:2px solid var(--gris)}
.coche svg{width:18px;height:18px;visibility:hidden}
[aria-checked=true] .coche{background:var(--vif);border-color:var(--vif);color:var(--surv)}
[aria-checked=true] .coche svg{visibility:visible}
.toutes{min-height:44px;padding:0 18px;border-radius:22px;background:var(--creux);font-weight:600}
.barre{padding:10px 14px}
.sonos .barre{--encre:#fff;--gris:rgba(255,255,255,.76);--trait:rgba(255,255,255,.3);--creux:rgba(255,255,255,.16);--vif:#fff;--surv:#0b0b0c;color:#fff;background:var(--teinte-art,#2b3437);transition:background .6s}
.barre .rang{display:grid;grid-template-columns:minmax(0,1fr) auto auto;align-items:center;gap:4px}
.barre .quoi .pochette{width:52px}
.barre .large{display:none}
.barre .avance{display:none}
.barre .commandes{display:flex;align-items:center;gap:2px}
.toast{position:absolute;z-index:3;left:8px;right:8px;bottom:8px;padding:11px 16px;border-radius:12px;background:#0b0b0c;color:#fff;text-align:center;pointer-events:none}
.toast.erreur{background:#b3261e}
.toast:empty{display:none}
.vide{padding:20px;text-align:center;color:var(--gris);border-radius:var(--coin);background:var(--plan)}
.vide .bouton{display:block;min-height:44px;margin:12px auto 0;padding:0 18px;border-radius:22px;background:var(--creux);color:var(--encre);font-weight:600}
@container carte (min-width:680px){
 .barre .rang{grid-template-columns:minmax(0,1.2fr) auto minmax(0,1fr) auto;gap:16px}
 .barre .large{display:grid}
 .barre .rang>.son{grid-row:1;grid-column:3}
 .barre .rang>.fin{grid-column:4}
 .barre .avance{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:10px;align-items:center;font-size:13px;color:var(--gris);font-variant-numeric:tabular-nums}
 .barre .avance .durees{display:contents}
 .barre .avance time:first-of-type{order:-1}
 .barre .avance input{height:20px}
}
@container carte (max-width:679px){
 .barre .rang>.son{grid-column:1/-1;grid-row:2}
 .trio .barre .rang>.fin{grid-column:2/-1;grid-row:1}
 .trio .barre .rang>.commandes{grid-column:1/-1;grid-row:2;justify-content:center;gap:20px}
 .trio .barre .rang>.son{grid-row:3}
}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
`;

class SonosCatalogueCarte extends SonosCatalogueLecteur {
  getGridOptions() { return { columns: 12, min_columns: 6 }; }
  connectedCallback() { this._horloge = setInterval(() => this._temps(), 1000); }
  _nomTheme() { return this._config.theme || "sonos"; }
  _theme() {
    const nom = this._nomTheme();
    ["classic", "glassy", "sonos"].forEach((x) => this._app?.classList.toggle(x, x === nom));
    this._app?.classList.toggle("nuit", nom !== "glassy" && this._hass.themes?.darkMode !== false);
  }
  _ambiance(url) { this._teinter(url); }
  _marquer() {}
  _marquerMinuterie() {}
  _dessinerCote() {}
  _rafraichirAccueil() {}

  _preparer() {
    this._pret = true;
    this._pile = [];
    this._onglet = "carte";
    this._perso = { favoris: [], groupes: [], prereglages: [] };
    this._cherchees = new Set();
    this._refs = { titre: [], qui: [], art: [], jouer: [], pos: [], ecoule: [], duree: [], vol: [], muet: [], melange: [], repete: [], saut: [], ou: [] };
    this._lecteur = el("div");
    this._toast = el("div", { class: "toast", role: "status" });
    this.attachShadow({ mode: "open" });
  }
  async _charger() {
    const choisir = () => {
      const ids = this._enceintes.map((e) => e.entity), garde = this._config.depart || lireMem("enceinte");
      this._active = ids.includes(garde) ? garde : ids.find((i) => this._etat(i)?.state === "playing") || ids[0];
      this._actualiser();
    };
    if (this._enceintes.length) choisir(); // les commandes marchent sans attendre le catalogue
    try {
      this._accueil = await this._lireAccueil();
      this._service = this._accueil.services[0];
      const avant = this._enceintes.length;
      this._enceintes = enceintesPermises(this._accueil, this._config);
      if (this._sansEnceinte(this._app)) return;
      if (this._enceintes.length === avant) this._actualiser(); else choisir();
    } catch (e) { if (!this._enceintes.length) this._corps?.replaceChildren(el("div", { class: "vide" }, this._panneDe(e, tr("Catalogue unavailable")))); }
  }

  /* Volume d'un groupe ou d'une piece, avec sa valeur a cote. */
  _ligneSon(membres, nom, garder) {
    const v = this._creerVolume(membres, nom), pct = el("span", { class: "pct" });
    const m = el("button", { class: "rond", onclick: () => { const muet = this._muets(membres()); membres().forEach((x) => this._agir("media_player", "volume_mute", { is_volume_muted: !muet }, x)); } });
    v.addEventListener("input", () => { pct.textContent = v.value; });
    garder.push(() => {
      const g = membres(), muet = this._muets(g), n = Math.round((g.reduce((s, x) => s + (this._etat(x)?.attributes.volume_level || 0), 0) / (g.length || 1)) * 100);
      this._regler(v, n);
      pct.textContent = n;
      m.replaceChildren(icone(muet ? "muet" : "volume"));
      m.setAttribute("aria-label", `${muet ? tr("Unmute") : tr("Mute")} · ${nom}`);
    });
    return el("div", { class: "son" }, m, v, pct);
  }
  _muets(g) { return g.every((x) => this._etat(x)?.attributes.is_volume_muted); }

  /* Choix des pieces : une coche ajoute ou retire l'enceinte, chaque piece garde son volume. */
  _listePieces(chef, garder) {
    const g = this._groupe(chef), tous = this._enceintes.map((e) => e.entity), partout = tous.every((x) => g.includes(x));
    return el("div", { class: "pieces", role: "group", "aria-label": tr("Speakers") },
      tous.length > 1 && el("button", { class: "toutes", onclick: () => (partout ? this._agir("media_player", "unjoin", {}, g.filter((x) => x !== chef)) : this._agir("media_player", "join", { group_members: tous.filter((x) => !g.includes(x)) }, chef)) }, partout ? tr("Ungroup all") : tr("All speakers")),
      tous.map((id) => {
        const dedans = g.includes(id), hors = !this._etat(id) || this._etat(id).state === "unavailable";
        return el("div", { class: "piece" }, el("span", { class: "nom" }, el("span", { class: "coupe" }, this._nom(id))),
          tous.length > 1 && el("button", { class: "rond", role: "checkbox", "aria-checked": String(dedans), disabled: hors || (dedans && g.length < 2), "aria-label": this._nom(id), onclick: () => (dedans ? this._agir("media_player", "unjoin", {}, id) : this._agir("media_player", "join", { group_members: [id] }, chef)) }, el("span", { class: "coche" }, icone("coche"))),
          dedans && !hors && this._ligneSon(() => [id], tr("Volume of {x}", { x: this._nom(id) }), garder));
      }));
  }
}

class SonosCatalogueSysteme extends SonosCatalogueCarte {
  getCardSize() { return 6; }
  async _demarrer() {
    this._preparer();
    this._corps = el("div", { class: "zones" });
    this._app = el("div", { class: "app" }, this._config.titre !== "" && el("h2", {}, this._config.titre || tr("Your sound system")), this._corps, this._toast);
    this.shadowRoot.append(el("style", {}, STYLE_CARTES), this._app);
    this._theme();
    await this._charger();
  }
  _temps() {}
  _infosDe(id) { const a = this._active; this._active = id; try { return this._infos(); } finally { this._active = a; } }

  _actualiser() {
    if (!this._active) return;
    const connues = this._enceintes.map((e) => e.entity), vus = new Set(), groupes = [];
    for (const id of connues) {
      if (vus.has(id)) continue;
      const g = this._groupe(id);
      g.forEach((x) => vus.add(x));
      groupes.push({ chef: g[0], membres: g.filter((x) => connues.includes(x)) });
    }
    // Reconstruire seulement si quelque chose d'autre que le volume a change.
    const cle = JSON.stringify([this._ouvert, !!this._accueil, groupes.map((g) => { const i = this._infosDe(g.chef); return [g, i.titre, i.qui, i.image, i.joue, i.absent, this._origine(g.chef)?.id]; })]);
    if (cle !== this._cle && !this._glisse) {
      this._cle = cle;
      this._suivre = [];
      const actif = this.shadowRoot.activeElement?.getAttribute("aria-label");
      this._corps.replaceChildren(...groupes.map((g) => this._zoneDe(g)));
      if (actif) [...this._corps.querySelectorAll("button,input")].find((n) => n.getAttribute("aria-label") === actif)?.focus({ preventScroll: true });
    }
    if (!this._glisse) this._suivre?.forEach((f) => f());
  }
  _zoneDe({ chef, membres }) {
    const i = this._infosDe(chef), origine = this._origine(chef), ouvert = this._ouvert === chef, noms = membres.map((x) => this._nom(x)).join(", ");
    const secourir = this._secoursDe(chef, i);
    if (!i.image) secourir();
    const ouvrir = () => { this._activer(membres.includes(this._active) ? this._active : membres[0]); if (this._config.lien) this._naviguer(this._config.lien); };
    return el("section", { class: `zone${membres.includes(this._active) ? " ici" : ""}`, "aria-label": noms },
      el("button", { class: "noms", "aria-label": tr("Control {x}", { x: noms }), onclick: ouvrir }, membres.map((x) => el("span", { class: "coupe" }, this._nom(x)))),
      el("div", { class: "quoi" }, this._pochette(i, secourir),
        el("div", { class: "texte" }, el("b", { class: "coupe" }, i.absent ? tr("Speaker unavailable") : i.titre || tr("Nothing playing")),
          i.titre && el("small", { class: "origine" }, origine ? logo(origine, "") : "", el("span", { class: "coupe" }, i.qui))),
        el("button", { class: "rond", "aria-expanded": String(ouvert), "aria-label": tr("Speakers of {x}", { x: noms }), onclick: () => { this._ouvert = ouvert ? null : chef; this._actualiser(); } }, icone("enceintes")),
        el("button", { class: "rond jouer", disabled: i.absent || !i.titre, "aria-label": `${i.joue ? tr("Pause") : tr("Play")} · ${noms}`, onclick: () => this._agir("media_player", i.joue ? "media_pause" : "media_play", {}, chef) }, icone(i.joue ? "pause" : "lire"))),
      this._ligneSon(() => this._groupe(chef), tr("Volume of {x}", { x: noms }), this._suivre),
      ouvert && this._listePieces(chef, this._suivre));
  }
}

class SonosCatalogueBarre extends SonosCatalogueCarte {
  getCardSize() { return 2; }
  getGridOptions() { return { columns: "full", min_columns: 6 }; }
  async _demarrer() {
    this._preparer();
    const r = this._refs, ou = el("b", { class: "coupe" }), art = el("span", { class: "pochette" }, icone("note"));
    this._ligne = el("span", { class: "coupe" });
    this._logo = el("span");
    r.ou.push(ou); r.art.push(art);
    this._suivre = [];
    const [melange, avant, jouer, apres, repete] = this._creerCommandes(true);
    const trio = this._config.boutons_titres === true; // precedent et suivant, meme sur une carte etroite
    [melange, repete, ...(trio ? [] : [avant, apres])].forEach((n) => n.classList.add("large"));
    this._boutonPieces = el("button", { class: "rond", "aria-expanded": "false", "aria-label": tr("Speakers"), onclick: () => { this._ouvert = !this._ouvert; this._actualiser(); } }, icone("enceintes"));
    this._corps = el("div");
    this._app = el("div", { class: `app${trio ? " trio" : ""}` }, el("div", { class: "barre" },
      el("div", { class: "rang" },
        el("button", { class: "quoi", "aria-label": tr("Open the player"), onclick: () => (this._config.lien ? this._naviguer(this._config.lien) : this._boutonPieces.click()) }, art,
          el("span", { class: "texte" }, ou, el("small", { class: "origine" }, this._logo, this._ligne))),
        el("div", { class: "commandes" }, melange, avant, jouer, apres, repete),
        this._ligneSon(() => this._groupe(), tr("Volume"), this._suivre),
        el("div", { class: "fin" }, this._boutonPieces)),
      this._creerAvance(), this._corps), this._toast);
    this.shadowRoot.append(el("style", {}, STYLE_CARTES), this._app);
    this._theme();
    await this._charger();
  }
  _actualiser() {
    if (!this._active) return;
    super._actualiser();
    const i = this._i, origine = this._origine();
    this._ligne.textContent = i.absent ? tr("Speaker unavailable") : [i.titre || tr("Nothing playing"), i.titre && i.qui].filter(Boolean).join(" · ");
    if (this._logoDe !== origine?.id) { this._logoDe = origine?.id; this._logo.replaceChildren(origine ? logo(origine, "") : ""); }
    this._boutonPieces.setAttribute("aria-expanded", String(!!this._ouvert));
    if (this._glisse) return;
    this._suivre.forEach((f) => f());
    const cle = JSON.stringify([this._ouvert, this._groupe(), this._enceintes.map((e) => this._etat(e.entity)?.state === "unavailable")]);
    if (cle !== this._cle) {
      this._cle = cle;
      this._suivrePieces = [];
      this._corps.replaceChildren(this._ouvert ? this._listePieces(this._chef(), this._suivrePieces) : "");
    }
    this._suivrePieces?.forEach((f) => f());
  }
}

if (!customElements.get("sonos-catalogue-lecteur")) {
  customElements.define("sonos-catalogue-system", SonosCatalogueSysteme);
  customElements.define("sonos-catalogue-bar", SonosCatalogueBarre);
  customElements.define("sonos-catalogue-player", SonosCatalogueLecteur);
  customElements.define("sonos-catalogue-lecteur", class extends SonosCatalogueLecteur {}); // ancien nom
  customElements.define("sonos-catalogue-mini", SonosCatalogueMini);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "sonos-catalogue-system", name: "Sonos Catalogue System", description: tr("Every room at a glance: music, volume and groups") });
  window.customCards.push({ type: "sonos-catalogue-bar", name: "Sonos Catalogue Bar", description: tr("Slim playback bar for the top or bottom of a page") });
  window.customCards.push({ type: "sonos-catalogue-mini", name: "Sonos Catalogue Player Mini", description: tr("Compact Sonos player") });
  window.customCards.push({ type: "sonos-catalogue-player", name: "Sonos Catalogue Player", description: tr("Full-page music player for your Sonos speakers") });
}
}
