// =====================================================================
//  PLANCIA ADATTA - card contenitore per la vista "Plancia"
//
//  Avvolge un'altra card (la bimba: picture-elements verticale 2:3) e la
//  rimpicciolisce quanto basta perché stia TUTTA nello schermo, qualunque
//  sia il tablet o l'orientamento. Senza HACS né card-mod.
//
//  Opzioni:
//    card:         la card da avvolgere (obbligatoria)
//    proporzione:  larghezza / altezza dell'immagine      (default 0.6667)
//    spazio:       px da togliere all'altezza dello schermo per barra
//                  in alto e margini                       (default 104)
//    colonna_min:  se indicato, larghezza minima (px) delle colonne della
//                  vista a sezioni: abbassandola la vista resta su 2
//                  colonne anche su schermi stretti        (es. 260)
//    kiosk:        true = permette la modalità kiosk su questa vista
//                  (niente barra in alto né menu laterale)
//
//  KIOSK - vale solo per il dispositivo su cui lo attivi e solo per la
//  vista che contiene questa card (le altre viste restano normali):
//    attiva:     apri una volta  .../come-mi-vesto-oggi/plancia?kiosk
//    disattiva:  apri una volta  .../come-mi-vesto-oggi/plancia?kiosk=off
//  La scelta resta memorizzata nel browser/app del dispositivo.
//
//  Installazione: copia in /config/www/vestiti/ e aggiungi la risorsa
//  /local/vestiti/plancia-adatta-card.js (tipo: modulo JavaScript) da
//  Impostazioni → Dashboard → ⋮ → Risorse. Dopo ogni modifica di questo
//  file cambia il ?v=N della risorsa, così i dispositivi lo riscaricano.
// =====================================================================
const CHIAVE_KIOSK = "plancia-adatta-kiosk";
const ALTEZZA_BARRA = 56; // px della barra in alto di HA, tolta in kiosk

const CSS_KIOSK = {
  // home-assistant-main: niente menu laterale
  main: ":host{--ha-sidebar-width:0px !important;--ha-top-app-bar-width:100% !important}" +
        "ha-sidebar{display:none !important}",
  // ha-drawer: niente spazio riservato al menu
  drawer: ".sidebar-shell{display:none !important}" +
          ".app-content{padding-inline-start:0 !important;padding-left:0 !important}",
  // hui-root: niente barra in alto con le schede
  root: ".header{display:none !important}" +
        "#view{padding-top:0 !important;min-height:100vh !important}",
};

// Legge ?kiosk / ?kiosk=off dall'indirizzo e lo ricorda sul dispositivo.
function kioskAttivo() {
  const p = new URLSearchParams(window.location.search);
  const spento = (v) => ["off", "0", "false", "no"].includes(String(v).toLowerCase());
  try {
    if (p.has("kiosk")) {
      if (spento(p.get("kiosk"))) window.localStorage.removeItem(CHIAVE_KIOSK);
      else window.localStorage.setItem(CHIAVE_KIOSK, "1");
    }
    return window.localStorage.getItem(CHIAVE_KIOSK) === "1";
  } catch (e) {
    return p.has("kiosk") && !spento(p.get("kiosk"));
  }
}

// Risale l'albero (anche attraverso gli shadow DOM) fino al tag cercato.
function risali(da, tag) {
  let n = da;
  while (n && !(n.tagName && n.tagName.toLowerCase() === tag)) n = n.parentNode || n.host;
  return n || null;
}

class PlanciaAdattaCard extends HTMLElement {
  setConfig(config) {
    if (!config || !config.card) throw new Error("plancia-adatta: manca 'card'");
    this._config = { proporzione: 2 / 3, spazio: 104, ...config };
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = `
      <style>
        :host { display: block; }
        .box {
          margin: 0 auto;
          width: 100%;
          max-width: calc((100dvh - var(--plancia-spazio, ${Number(this._config.spazio)}px)) * ${Number(this._config.proporzione)});
        }
      </style>
      <div class="box"></div>`;
    this._card = null;
    this._crea();
  }

  async _crea() {
    const helpers = await window.loadCardHelpers();
    const card = await helpers.createCardElement(this._config.card);
    if (this._hass) card.hass = this._hass;
    this._card = card;
    this.shadowRoot.querySelector(".box").replaceChildren(card);
  }

  set hass(hass) {
    this._hass = hass;
    if (this._card) this._card.hass = hass;
  }

  connectedCallback() {
    if (!this._config) return;
    if (this._config.colonna_min) {
      requestAnimationFrame(() => this._colonne(Number(this._config.colonna_min)));
    }
    if (this._config.kiosk && kioskAttivo()) this._kiosk(true);
  }

  disconnectedCallback() {
    // si esce dalla vista (o la si ricarica): rimetti barre e menu
    this._kiosk(false);
  }

  // Aggiunge o toglie gli stili kiosk nei componenti di HA.
  _kiosk(acceso, tentativi = 20) {
    const ha = document.querySelector("home-assistant");
    const main = ha && ha.shadowRoot && ha.shadowRoot.querySelector("home-assistant-main");
    const drawer = main && main.shadowRoot && main.shadowRoot.querySelector("ha-drawer");
    const root = risali(this, "hui-root") || this._root;
    if (acceso && (!main || !drawer || !root) && tentativi > 0) {
      // HA non ha ancora finito di disegnare la pagina: riprova tra poco
      setTimeout(() => this._kiosk(true, tentativi - 1), 100);
      return;
    }
    if (root) this._root = root;
    const bersagli = [
      [main, CSS_KIOSK.main],
      [drawer, CSS_KIOSK.drawer],
      [root, CSS_KIOSK.root],
    ];
    for (const [el, css] of bersagli) {
      if (!el || !el.shadowRoot) continue;
      let st = el.shadowRoot.getElementById("plancia-kiosk");
      if (acceso) {
        if (!st) {
          st = document.createElement("style");
          st.id = "plancia-kiosk";
          el.shadowRoot.appendChild(st);
        }
        st.textContent = css;
      } else if (st) {
        st.remove();
      }
    }
    // senza barra in alto la bimba può essere più alta
    const spazio = Number(this._config ? this._config.spazio : 104);
    if (acceso) this.style.setProperty("--plancia-spazio", `${Math.max(0, spazio - ALTEZZA_BARRA)}px`);
    else this.style.removeProperty("--plancia-spazio");
  }

  // Cerca la vista a sezioni che contiene la card e ne abbassa la larghezza
  // minima delle colonne; poi la "scuote" per farle ricalcolare il layout.
  _colonne(px) {
    const n = risali(this, "hui-sections-view");
    if (!n || n.style.getPropertyValue("--ha-view-sections-column-min-width") === `${px}px`) return;
    n.style.setProperty("--ha-view-sections-column-min-width", `${px}px`);
    n.style.paddingRight = "1px";
    requestAnimationFrame(() => { n.style.paddingRight = ""; });
  }

  getCardSize() {
    return 12;
  }

  getGridOptions() {
    return { columns: "full" };
  }
}

customElements.define("plancia-adatta-card", PlanciaAdattaCard);
window.customCards = window.customCards || [];
window.customCards.push({
  type: "plancia-adatta-card",
  name: "Plancia adatta",
  description: "Rimpicciolisce la card contenuta perché stia tutta nello schermo (con kiosk opzionale)",
});
