#!/usr/bin/env python3
"""Scarica il database Unihedron (CSV) e scrive data/db.json con le sole
misure italiane valide: luna sotto l'orizzonte oppure illuminazione <= 10%.
Le coordinate vengono approssimate a una griglia di circa 3 km e i nomi degli
utenti non vengono salvati.

Uso:  python3 scripts/update_db.py [--input file.html] [--output data/db.json]
"""
import argparse, datetime, json, math, os, re, sys, urllib.request

URL = "https://unihedron.com/projects/darksky/database/index.php?csv=true"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from moonlib import moon  # noqa: E402
POLYS = json.load(open(os.path.join(HERE, "italy.json")))["coordinates"]


def in_ring(x, y, ring):
    c = False
    for i in range(len(ring)):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % len(ring)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def seg_km(x, y, a, b):
    kx, ky = 111.32 * math.cos(math.radians(y)), 111.32
    ax, ay, bx, by = (a[0] - x) * kx, (a[1] - y) * ky, (b[0] - x) * kx, (b[1] - y) * ky
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, -(ax * dx + ay * dy) / L))
    return math.hypot(ax + t * dx, ay + t * dy)


def in_italy(lon, lat):
    for p in POLYS:
        if sum(in_ring(lon, lat, r) for r in p) % 2 == 1:
            return True
    for p in POLYS:  # tolleranza di 2 km per coste e confini semplificati
        r = p[0]
        if any(seg_km(lon, lat, r[i], r[(i + 1) % len(r)]) <= 2.0 for i in range(len(r))):
            return True
    return False


def approx(lat, lon):
    ls = 3 / 111.32
    a = round(lat / ls) * ls
    os_ = 3 / (111.32 * math.cos(math.radians(a)))
    return round(a, 4), round(round(lon / os_) * os_, 4)


def clean(site):
    s = re.sub(r"\s+", " ", site)
    s = re.sub(r"\s*[-,]?\s*\b(via|v\.|viale|strada)\s+[^()]*?(?=\(|$)", "", s, flags=re.I)
    return s.strip(" -,")[:60]


def load(args):
    if args.input:
        return open(args.input, encoding="utf-8", errors="replace").read()
    hdr = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
        "Accept": "text/html,text/csv,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://unihedron.com/projects/darksky/database/index.php",
    }
    req = urllib.request.Request(URL, headers=hdr)
    try:
        r = urllib.request.urlopen(req, timeout=120)
    except Exception as e:
        print("Download fallito: %s" % e)
        return ""
    txt = r.read().decode("utf-8", "replace")
    print("HTTP %s, %d caratteri, tipo %s" % (r.status, len(txt), r.headers.get("Content-Type")))
    return txt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input")
    ap.add_argument("--output", default=os.path.join(HERE, "..", "data", "db.json"))
    args = ap.parse_args()
    txt = load(args)
    manual = os.path.join(HERE, "..", "data", "unihedron.csv")
    if not args.input and not re.search(r"<pre|\d{4}-\d\d-\d\d \d\d:", txt) and os.path.exists(manual):
        print("Download non utilizzabile: uso il file salvato a mano data/unihedron.csv")
        txt = open(manual, encoding="utf-8", errors="replace").read()
    m = re.search(r"<pre[^>]*>(.*?)</pre>", txt, re.S | re.I)
    if m:
        lines = m.group(1).strip().split("\n")
    else:
        lines = [l for l in txt.strip().split("\n") if l.count(", ") >= 11 or l.count(",") >= 11]
        if len(lines) < 100:
            print("Inizio della risposta ricevuta:")
            print(txt[:600].replace("\r", ""))
            sys.exit("Formato inatteso: né blocco <pre> né righe CSV trovate")
        lines = [""] + lines if not re.match(r"\d{4}-", lines[0]) else [""] + lines
    total, rows = 0, []
    for l in lines[1:]:
        p = [x.strip() for x in l.split(", ")]
        if len(p) < 12:
            continue
        total += 1
        try:
            la, lo, b, ma, mi = float(p[5]), float(p[6]), float(p[2]), float(p[7]), float(p[8])
        except ValueError:
            continue
        if b < 16:
            continue
        if ma == 0 and mi == 0:
            # dati della luna mancanti (accade per le misure più vecchie): li calcoliamo
            try:
                t = datetime.datetime.strptime(p[0], "%Y-%m-%d %H:%M:%S").replace(tzinfo=datetime.timezone.utc)
                ma, mi = moon(t, la, lo)
            except ValueError:
                continue
        if not (35 <= la <= 48 and 6 <= lo <= 19) or not in_italy(lo, la):
            continue
        if not (ma < 0 or mi <= 10):
            continue
        a, o = approx(la, lo)
        rows.append([p[0].replace(" ", "T") + "Z", round(b, 2), a, o, int(ma), int(mi), clean(p[10])])
    if total < 5000 or len(rows) < 300:
        sys.exit("Dati sospetti (%d righe lette, %d italiane): file non aggiornato" % (total, len(rows)))
    rows.sort(key=lambda r: r[0], reverse=True)
    out = {"updated": datetime.date.today().isoformat(), "source": "Unihedron SQM database", "rows": rows}
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    json.dump(out, open(args.output, "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
    print("Righe lette: %d, misure italiane valide: %d" % (total, len(rows)))


if __name__ == "__main__":
    main()
