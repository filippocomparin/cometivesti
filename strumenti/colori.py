#!/usr/bin/env python3
"""Genera i disegni dei capi (giubbotto, giacca, cappello, guanti, sciarpa, scarpe) da colori.yaml.

Prende i disegni modello in strumenti/svg/, sostituisce i segnaposto come
{{giubbotto.base}} con i colori di strumenti/colori.yaml e scrive i disegni
finali in come_mi_vesto_ha/www/vestiti/. Ricava anche le versioni "fatto"
delle carte (grigie, con la spunta verde).

Uso:
    python strumenti/colori.py             genera i disegni
    python strumenti/colori.py --verifica  non scrive niente: dice se i disegni
                                           in www/vestiti/ sono allineati
"""
import hashlib
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("Manca PyYAML. Installalo con:  pip install pyyaml")

QUI = Path(__file__).resolve().parent
RADICE = QUI.parent
VESTITI = RADICE / "come_mi_vesto_ha" / "www" / "vestiti"
DASHBOARD = RADICE / "come_mi_vesto_ha" / "dashboard_vestiti.yaml"
MODELLI = QUI / "svg"
COLORI = QUI / "colori.yaml"

# modello -> disegno finale (percorso relativo a www/vestiti)
DISEGNI = {
    "base": "base.svg",
    "giubbotto": "pecs/giubbotto.svg",
    "giacca": "pecs/giacca.svg",
    "cappello_lana": "pecs/cappello_lana.svg",
    "guanti": "pecs/guanti.svg",
    "sciarpa": "pecs/sciarpa.svg",
    "scarpe": "pecs/scarpe.svg",
}

# Strati della bimba: un disegno per capo, nell'ordine di sovrapposizione. In
# dashboard ogni strato compare solo se il livello è quello giusto e la carta
# del capo non è nascosta (i pantaloni sono sempre visibili).
STRATI = {
    "gelo": ["pantaloni", "stivaletti", "piumino", "sciarpa", "cappello", "guanti"],
    "freddo": ["pantaloni", "giubbotto", "sciarpa", "cappello"],
    "fresco": ["pantaloni", "giacca"],
}
for _livello, _capi in STRATI.items():
    for _capo in _capi:
        DISEGNI[f"capi/{_livello}_{_capo}"] = f"capi/{_livello}_{_capo}.svg"
# strati non legati a un livello: sole forte (cappellino e occhiali) e scarpe
for _nome in ("cappellino", "occhiali", "scarpe"):
    DISEGNI[f"capi/{_nome}"] = f"capi/{_nome}.svg"
# carta a colori -> sua versione "fatto"
FATTO = {
    "pecs/giubbotto.svg": "pecs/giubbotto_fatto.svg",
    "pecs/giacca.svg": "pecs/giacca_fatto.svg",
    "pecs/cappello_lana.svg": "pecs/cappello_lana_fatto.svg",
    "pecs/guanti.svg": "pecs/guanti_fatto.svg",
    "pecs/sciarpa.svg": "pecs/sciarpa_fatto.svg",
    "pecs/scarpe.svg": "pecs/scarpe_fatto.svg",
}

SEGNAPOSTO = re.compile(r"\{\{\s*([a-z]+)\.([a-z]+)\s*\}\}")
ESADECIMALE = re.compile(r"#[0-9A-Fa-f]{6}")

# Parti fisse della carta "fatto": filtro grigio e spunta verde, uguali a
# quelle di tutte le altre carte (borraccia_fatto.svg, ...).
FATTO_TESTA = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">'
FATTO_FILTRO = ('<defs><filter id="grigio"><feColorMatrix type="saturate" values="0"/></filter></defs>'
                '<g filter="url(#grigio)" opacity=".6">')
FATTO_CODA = ('</g><circle cx="292" cy="292" r="86" fill="#43A047" stroke="#fff" stroke-width="12"/>'
              '<path d="M246,295 L280,329 L341,260" fill="none" stroke="#fff" stroke-width="26" '
              'stroke-linecap="round" stroke-linejoin="round"/></svg>')


class ErroreColori(Exception):
    """Problema nel file dei colori o nei modelli."""


def leggi_colori(percorso=COLORI):
    """Legge colori.yaml e controlla che ogni colore sia nel formato #RRGGBB.

    Ogni capo ha i suoi ruoli (per esempio il giubbotto ha base, linee e collo,
    la sciarpa base, scuro e strisce): se un modello usa un ruolo che manca,
    lo segnala riempi().
    """
    dati = yaml.safe_load(Path(percorso).read_text(encoding="utf-8"))
    if not isinstance(dati, dict):
        raise ErroreColori(f"{percorso}: formato non valido")
    for gruppo, colori in dati.items():
        if not isinstance(colori, dict) or not colori:
            raise ErroreColori(f"{percorso}: {gruppo} deve contenere dei colori")
        for ruolo, valore in colori.items():
            if not isinstance(valore, str) or not ESADECIMALE.fullmatch(valore):
                raise ErroreColori(f"{percorso}: {gruppo}.{ruolo} deve essere nel formato #RRGGBB")
    return dati


def riempi(modello, colori):
    """Sostituisce i segnaposto del modello con i colori. Dà errore se ne manca uno."""
    def sostituisci(m):
        gruppo, ruolo = m.group(1), m.group(2)
        try:
            return colori[gruppo][ruolo]
        except KeyError:
            raise ErroreColori(f"nel modello c'è {{{{{gruppo}.{ruolo}}}}} ma in colori.yaml non è definito")
    risultato = SEGNAPOSTO.sub(sostituisci, modello)
    if "{{" in risultato:
        raise ErroreColori("nel modello resta un segnaposto non riconosciuto")
    return risultato


def carta_fatta(carta):
    """Ricava la versione "fatto" (grigia con spunta) dalla carta a colori."""
    if not carta.startswith(FATTO_TESTA):
        raise ErroreColori("la carta non inizia con l'intestazione attesa")
    corpo = carta[len(FATTO_TESTA):carta.rindex("</svg>")]
    a_capo = "\r\n" if "\r\n" in carta else "\n"  # stesso stile della carta da cui deriva
    return FATTO_TESTA + FATTO_FILTRO + corpo + FATTO_CODA + a_capo


def genera(colori):
    """Restituisce {percorso relativo a www/vestiti: contenuto} di tutti i disegni."""
    risultato = {}
    for nome, destinazione in DISEGNI.items():
        modello = (MODELLI / f"{nome}.svg").read_text(encoding="utf-8", newline="")
        risultato[destinazione] = riempi(modello, colori)
    for carta, fatto in FATTO.items():
        risultato[fatto] = carta_fatta(risultato[carta])
    return risultato


def normalizza(testo):
    """Ignora le differenze tra a capo LF e CRLF."""
    return testo.replace("\r\n", "\n")


def impronta(contenuto):
    """Impronta breve del contenuto: cambia solo se cambia il disegno."""
    return hashlib.sha1(normalizza(contenuto).encode("utf-8")).hexdigest()[:8]


def aggiorna_dashboard(testo, disegni):
    """Rimette in ogni indirizzo dei disegni il ?v=<impronta> calcolato dal contenuto.

    I browser tengono le immagini in cache per settimane: un indirizzo nuovo li
    costringe a scaricare il disegno nuovo. Restituisce (testo nuovo, indirizzi trovati).
    """
    impronte = {"/local/vestiti/" + relativo: impronta(c) for relativo, c in disegni.items()}
    percorsi = "|".join(re.escape(p) for p in sorted(impronte, key=len, reverse=True))
    modello = re.compile("(" + percorsi + r")(\?v=[0-9A-Za-z]+)?(?![\w.])")
    trovati = []

    def sostituisci(m):
        trovati.append(m.group(1))
        return m.group(1) + "?v=" + impronte[m.group(1)]

    return modello.sub(sostituisci, testo), trovati


def main(argv):
    solo_verifica = "--verifica" in argv
    try:
        disegni = genera(leggi_colori())
        dashboard = DASHBOARD.read_text(encoding="utf-8", newline="")
    except (ErroreColori, OSError) as errore:
        print(f"Errore: {errore}")
        return 2

    diversi = []
    for relativo, contenuto in disegni.items():
        file = VESTITI / relativo
        attuale = file.read_text(encoding="utf-8", newline="") if file.exists() else None
        if attuale is None or normalizza(attuale) != normalizza(contenuto):
            diversi.append(relativo)
            if not solo_verifica:
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(contenuto, encoding="utf-8", newline="")

    nuova, indirizzi = aggiorna_dashboard(dashboard, disegni)
    dashboard_diversa = normalizza(nuova) != normalizza(dashboard)
    if dashboard_diversa and not solo_verifica:
        DASHBOARD.write_text(nuova, encoding="utf-8", newline="")

    if not diversi and not dashboard_diversa:
        print(f"Tutto allineato: {len(disegni)} disegni e {len(indirizzi)} indirizzi nella dashboard.")
        return 0
    esito = "diversi dal risultato atteso" if solo_verifica else "aggiornati"
    if diversi:
        print(f"Disegni {esito}: " + ", ".join(diversi))
    if dashboard_diversa:
        print(f"Dashboard: indirizzi con ?v= {esito} ({len(indirizzi)} trovati).")
    return 1 if solo_verifica else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
