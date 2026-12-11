# Colori dei capi

Qui si decide di che colore sono **giubbotto, giacca, cappello, guanti, sciarpa
e scarpe**, sia nel disegno della bimba sia nelle carte PECS. Si cambia in un
solo posto e i disegni si rigenerano da soli.

## Cambiare un colore

1. Apri `strumenti/colori.yaml` e cambia il valore (formato `#RRGGBB`).
   Ogni capo ha i suoi colori, spiegati nei commenti del file:
   - giubbotto e giacca: `base` (corpo e maniche), `linee` (cuciture e bordi
     scuri), `collo` (colletto e dettagli);
   - cappello: `base` (cupola), `fascia` (fascia e paraorecchie), `pompon`;
   - guanti: `base`, `polsini`;
   - sciarpa: `base`, `scuro` (la parte piegata), `strisce`;
   - scarpe: `base` (le scarpe della bimba e quella davanti nella carta),
     `scuro` (quella dietro nella carta).
2. Dalla cartella del progetto lancia:

   ```powershell
   python strumenti/colori.py
   ```

   Lo script riscrive i disegni e aggiorna gli indirizzi delle immagini nella
   dashboard (il `?v=`), così telefono e tablet scaricano subito i colori nuovi.
3. Guarda il risultato (per esempio aprendo i file `.svg` in un browser) e
   poi pubblica su Home Assistant, come spiegato sotto.

Per controllare, senza scrivere niente, che tutto sia allineato:

```powershell
python strumenti/colori.py --verifica
```

Risponde "Tutto allineato", oppure elenca i disegni che non corrispondono a
`colori.yaml` (per esempio perché sono stati modificati a mano).

## Quali disegni cambiano

| Capo | Disegni |
|---|---|
| giubbotto | bimba con "freddo" (`capi/freddo_giubbotto.svg`), bimba con "gelo" (`capi/gelo_piumino.svg`), carta (`pecs/giubbotto.svg` e `pecs/giubbotto_fatto.svg`) |
| giacca | bimba con "fresco" (`capi/fresco_giacca.svg`), carta (`pecs/giacca.svg` e `pecs/giacca_fatto.svg`) |
| cappello | bimba con "freddo" e "gelo" (`capi/freddo_cappello.svg`, `capi/gelo_cappello.svg`), carta (`pecs/cappello_lana.svg` e `_fatto`) |
| guanti | bimba con "gelo" (`capi/gelo_guanti.svg`), carta (`pecs/guanti.svg` e `_fatto`) |
| sciarpa | bimba con "freddo" e "gelo" (`capi/freddo_sciarpa.svg`, `capi/gelo_sciarpa.svg`), carta (`pecs/sciarpa.svg` e `_fatto`) |
| scarpe | scarpe della bimba sotto ogni livello (`capi/scarpe.svg`), stivaletti di "gelo" (`capi/gelo_stivaletti.svg`), carta (`pecs/scarpe.svg` e `_fatto`) |

## Come è fatto il disegno della bimba

Ogni capo è un disegno a sé in `come_mi_vesto_ha/www/vestiti/capi/`, uno per
livello e per capo (per esempio `capi/gelo_guanti.svg`). La dashboard li
sovrappone e mostra ogni capo solo se il livello è quello giusto e **la sua
carta non è nascosta**: nascondendo la carta guanti dalla vista "Carte" i guanti
spariscono anche dal disegno. Con la carta scarpe nascosta la bimba ha i piedi
nudi (`base.svg`). Cappellino e occhiali da sole sono `capi/cappellino.svg` e
`capi/occhiali.svg`, visibili con il sole forte. I pantaloni
(`capi/gelo_pantaloni.svg`, `capi/freddo_pantaloni.svg`,
`capi/fresco_pantaloni.svg`), il corpo e il resto (`base.svg`, `mite.svg`,
`caldo.svg`) sono sempre disegnati.

La carta "fatto" è sempre grigia con la spunta verde: il colore scelto non la
riguarda. Stivali da pioggia, cappellino da sole, occhiali, pantaloni e il resto
dei disegni non sono configurabili (cappellino e occhiali, però, sono disegni
separati in `capi/`, come i capi qui sopra).

## Non modificare i disegni a mano

I file in `come_mi_vesto_ha/www/vestiti/` elencati sopra sono **generati**: la
modifica a mano si perde al lancio successivo dello script. I disegni di
partenza, con dei segnaposto al posto dei colori (per esempio
`{{giubbotto.base}}`), stanno in `strumenti/svg/` (gli strati dei capi in
`strumenti/svg/capi/`). Se serve cambiare la forma di un capo, si modifica il
modello lì e si rilancia lo script.

## Pubblicare su Home Assistant

1. Copia in `/config/www/vestiti/` i disegni cambiati (lo script li elenca:
   per esempio `base.svg`, la cartella `capi/` e, nella cartella `pecs/`, le
   carte con le loro versioni `_fatto`).
2. Incolla `come_mi_vesto_ha/dashboard_vestiti.yaml` nell'editor testuale della
   dashboard (⋮ → Modifica → ⋮ → Editor di configurazione testuale), perché ha
   gli indirizzi aggiornati.
3. Ricarica la pagina sul tablet e sul telefono.

## Requisiti

Python con PyYAML (`pip install pyyaml`). Non serve altro.
