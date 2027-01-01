# Dati e licenze

## data/bmp.json — BuioMetria Partecipativa
Misure fornite da **BuioMetria Partecipativa**, https://www.pibinko.org/bmp,
con licenza **Open Database License (ODbL) v1.0**
(https://opendatacommons.org/licenses/odbl/1-0/), usate con l'autorizzazione degli autori.

Il file è stato derivato dall'esportazione originale: orari convertiti in UT (si
presuppone ora locale italiana), coordinate approssimate a circa 3 km, solo misure
in Italia con SQM ≥ 16 e con luna sotto l'orizzonte o illuminazione fino al 10%.
Essendo un database derivato, **`data/bmp.json` resta sotto ODbL 1.0**: chi lo riutilizza deve
citare la fonte e mantenere la stessa licenza.

Lo script è `scripts/import_bmp.py`.

## data/db.json — database Unihedron
Misure del database pubblico Unihedron (https://unihedron.com/projects/darksky/database/),
filtrate per l'Italia. Il file è tenuto separato da `bmp.json` perché le due fonti hanno licenze diverse.
