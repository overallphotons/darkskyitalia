"""Calcolo approssimato di altezza e illuminazione della Luna (formule ridotte
di Meeus). Precisione tipica: circa 0,3 gradi in altezza e 0,3% in illuminazione,
sufficiente per applicare la regola "luna sotto l'orizzonte o illuminazione <= 10%".
"""
import math

RAD = math.pi / 180


def jd(dt):
    return dt.timestamp() / 86400 + 2440587.5


def sun_lon(d):
    L = (280.460 + 0.9856474 * d) % 360
    g = (357.528 + 0.9856003 * d) % 360 * RAD
    return (L + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g)) % 360


def moon_pos(d):
    """Posizione geocentrica della Luna (formule ridotte di Meeus)."""
    Lp = 218.3164477 + 13.17639648 * d
    D = (297.8501921 + 12.19074912 * d) * RAD
    M = (357.5291092 + 0.98560028 * d) * RAD
    Mp = (134.9633964 + 13.06499295 * d) * RAD
    F = (93.2720950 + 13.22935 * d) * RAD
    lon = Lp + 6.289 * math.sin(Mp) + 1.274 * math.sin(2 * D - Mp) + 0.658 * math.sin(2 * D) \
        + 0.214 * math.sin(2 * Mp) - 0.186 * math.sin(M) - 0.114 * math.sin(2 * F) \
        + 0.059 * math.sin(2 * D - 2 * Mp) + 0.057 * math.sin(2 * D - M - Mp) \
        + 0.053 * math.sin(2 * D + Mp) + 0.046 * math.sin(2 * D - M) + 0.041 * math.sin(Mp - M)
    lat = 5.128 * math.sin(F) + 0.281 * math.sin(Mp + F) + 0.278 * math.sin(Mp - F) \
        + 0.173 * math.sin(2 * D - F)
    return lon % 360, lat


def moon(dt_utc, lat, lon):
    """Ritorna (altezza in gradi, illuminazione in %)."""
    d = jd(dt_utc) - 2451545.0
    ml, mb = moon_pos(d)
    sl = sun_lon(d)
    eps = (23.4393 - 3.563e-7 * d) * RAD
    l, b = ml * RAD, mb * RAD
    ra = math.atan2(math.sin(l) * math.cos(eps) - math.tan(b) * math.sin(eps), math.cos(l))
    dec = math.asin(math.sin(b) * math.cos(eps) + math.cos(b) * math.sin(eps) * math.sin(l))
    gmst = (280.46061837 + 360.98564736629 * d) % 360
    H = (gmst + lon) * RAD - ra
    phi = lat * RAD
    alt = math.asin(math.sin(phi) * math.sin(dec) + math.cos(phi) * math.cos(dec) * math.cos(H))
    alt_deg = alt / RAD - 0.95 * math.cos(alt)  # parallasse
    cosE = math.cos(b) * math.cos(l - sl * RAD)
    elong = math.acos(max(-1, min(1, cosE)))
    ill = (1 - math.cos(elong)) / 2 * 100
    return alt_deg, ill
