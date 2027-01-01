#!/usr/bin/env python3
"""Importa le misure di BuioMetria Partecipativa (BMP) in data/bmp.json.

Uso:  python3 scripts/import_bmp.py file_bmp.csv [data/bmp.json]

Il CSV ha colonne LOCALITA, DATA_ORA, SQM, anno, lat2, lon2.
DATA_ORA e' considerata ora locale italiana (Europe/Rome) e convertita in UT.
Filtri (gli stessi del database Unihedron): dentro i confini italiani,
SQM >= 16, luna sotto l'orizzonte oppure illuminazione <= 10%,
coordinate approssimate a circa 3 km.

Dati: BuioMetria Partecipativa, https://www.pibinko.org/bmp
Licenza dei dati: Open Database License (ODbL) v1.0.
"""
import csv, json, math, os, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from update_db import in_italy, approx  # noqa: E402
from moonlib import moon  # noqa: E402

ROME = ZoneInfo("Europe/Rome")
def parse_time(s):
    s = s.strip().replace("/", "-")
    for f in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(s, f)
        except ValueError:
            pass
    raise ValueError(s)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "data", "bmp.json")
    rows, skip = [], {"formato": 0, "fuori Italia": 0, "SQM<16": 0, "luna": 0}
    with open(src, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            try:
                t = parse_time(r["DATA_ORA"]).replace(microsecond=0, tzinfo=ROME).astimezone(timezone.utc)
                sqm = float(r["SQM"].replace(",", "."))
                la, lo = float(r["lat2"]), float(r["lon2"])
            except (ValueError, KeyError, TypeError):
                skip["formato"] += 1
                continue
            if not (35 <= la <= 48 and 6 <= lo <= 19) or not in_italy(lo, la):
                skip["fuori Italia"] += 1
                continue
            if sqm < 16:
                skip["SQM<16"] += 1
                continue
            ma, mi = moon(t, la, lo)
            if not (ma < 0 or mi <= 10):
                skip["luna"] += 1
                continue
            a, o = approx(la, lo)
            rows.append([t.strftime("%Y-%m-%dT%H:%M:%SZ"), round(sqm, 2), a, o, int(ma), int(round(mi)), (r.get("LOCALITA") or "").strip()])
    rows.sort(key=lambda x: x[0], reverse=True)
    doc = {
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "source": "BuioMetria Partecipativa",
        "url": "https://www.pibinko.org/bmp",
        "license": "ODbL 1.0",
        "rows": rows,
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
    print("Righe lette:", sum(skip.values()) + len(rows), "- tenute:", len(rows), "- scartate:", skip)


if __name__ == "__main__":
    main()
