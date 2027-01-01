# Dark Sky Italia

Mappa dell'Italia con le misure di qualità del cielo (Sky Quality Meter).

## Come funziona l'aggiornamento automatico

- `index.html` è tutto il sito. All'apertura legge `data/db.json` e, se hai collegato il Google Sheet, rilegge il foglio ogni minuto.
- Ogni notte, GitHub Actions (`.github/workflows/update-db.yml`) scarica il database Unihedron, tiene solo le misure italiane con luna sotto l'orizzonte o illuminazione fino al 10%, approssima le coordinate a circa 3 km e aggiorna `data/db.json`.
- `data/bmp.json` contiene le misure di BuioMetria Partecipativa (ODbL 1.0, vedi `DATA-LICENSE.md`). Per aggiornarlo: `python3 scripts/import_bmp.py file_bmp.csv data/bmp.json`. Il workflow notturno non lo tocca.
- Mappa e gradiente si ricalcolano nel browser con le regole attuali: unione dei punti entro 8 km, mediana per notte dell'anno più recente, gradiente solo con misure degli ultimi 3 anni.

## Pubblicazione

1. Crea un repository pubblico e carica tutti questi file, compresa la cartella `.github`.
2. Settings → Pages → Branch `main`, cartella `/ (root)`.
3. Settings → Actions → General → Workflow permissions: "Read and write permissions".
4. Actions → "Aggiorna database Unihedron" → Run workflow, per provare subito.

## Google Sheet

Intestazione del foglio: `ts, luogo, sqm, bortle, note, lat, lon, luna, luna_pct, nome, cognome, strumento, letture, quota`.

```javascript
function doGet() {
  var v = SpreadsheetApp.getActiveSheet().getDataRange().getValues();
  var h = v.shift();
  var rows = v.map(function (r) { var o = {}; h.forEach(function (k, i) { o[k] = r[i]; }); return o; });
  return ContentService.createTextOutput(JSON.stringify({ rows: rows })).setMimeType(ContentService.MimeType.JSON);
}
function doPost(e) {
  var d = JSON.parse(e.postData.contents);
  SpreadsheetApp.getActiveSheet().appendRow([d.ts, d.luogo, d.sqm, d.bortle, d.note, d.lat, d.lon, d.luna, d.luna_pct, d.nome, d.cognome, d.strumento, d.letture, d.quota]);
  return ContentService.createTextOutput("ok");
}
```

Il campo per l'indirizzo del foglio non compare sul sito. Scrivi l'URL dell'app web in `var SHEET_URL = ""` all'inizio dello script di `index.html`: così il collegamento vale per tutti e i visitatori non vedono né modificano nulla.

## Fonti

- Misure: database Unihedron (la licenza d'uso non è indicata: cita la fonte o chiedi a Unihedron) e BuioMetria Partecipativa (ODbL 1.0).
- Località: GeoNames (CC BY 4.0). Confini: Natural Earth e Datamaps.
