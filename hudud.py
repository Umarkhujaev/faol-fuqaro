"""Joylashuv → viloyat va tuman (geoBoundaries ADM2 chegaralari, web/js/geo.js bilan bir xil manba).

Nuqta tuman ko'pburchagi ichida bo'lsa — o'sha tuman; chegarada bo'lsa — 3 km ichidagi eng yaqin tuman.
"""
import json
import math
import os
import re

_D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hududlar.json"), encoding="utf-8"))
P = _D["P"]
REGIONS = _D["R"]                       # [{id, n, sh, ll}]
DISTRICTS = _D["D"]                     # [{id, r, n, bb, rings}]
R_BY_ID = {r["id"]: r for r in REGIONS}
D_BY_ID = {d["id"]: d for d in DISTRICTS}
RAD = math.pi / 180


def proj(lat, lon):
    return lon * RAD * P["s"] + P["tx"], -math.log(math.tan(math.pi / 4 + lat * RAD / 2)) * P["s"] + P["ty"]


def _inside(x, y, ring):
    n, c, j = len(ring) // 2, False, len(ring) // 2 - 1
    for i in range(n):
        xi, yi, xj, yj = ring[2 * i], ring[2 * i + 1], ring[2 * j], ring[2 * j + 1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


def _seg_dist(x, y, ring):
    best = 1e18
    n = len(ring) // 2
    for i in range(n):
        x1, y1, x2, y2 = ring[2 * i], ring[2 * i + 1], ring[2 * ((i + 1) % n)], ring[2 * ((i + 1) % n) + 1]
        dx, dy = x2 - x1, y2 - y1
        t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy or 1)))
        best = min(best, (x1 + t * dx - x) ** 2 + (y1 + t * dy - y) ** 2)
    return math.sqrt(best)


# Toshkent shahri: manba chegaralari ~4–5 km siljigan, shuning uchun shahar ichida tumanlar
# markazlariga eng yaqinlik bo'yicha taqsimlanadi (Yangihayot tumani ham hisobga olingan).
TK_POLY = [(41.430, 69.245), (41.405, 69.365), (41.330, 69.425), (41.245, 69.390), (41.165, 69.280), (41.170, 69.190),
           (41.215, 69.135), (41.300, 69.105), (41.385, 69.160)]
TK_CENTERS = [("UZ-TO-bektemir", "Bektemir tumani", 41.2080, 69.3350), ("UZ-TK-chilanzar", "Chilonzor tumani", 41.2750, 69.2030),
              ("UZ-TO-mirabad", "Mirobod tumani", 41.2860, 69.2680), ("UZ-TK-mirzo-ulugbek", "Mirzo Ulug'bek tumani", 41.3350, 69.3350),
              ("UZ-TK-almazar", "Olmazor tumani", 41.3500, 69.2150), ("UZ-TO-sergeli", "Sergeli tumani", 41.2250, 69.2250),
              ("UZ-TK-shaykhantokhur", "Shayxontohur tumani", 41.3230, 69.2380), ("UZ-TO-uchtepa", "Uchtepa tumani", 41.2950, 69.1750),
              ("UZ-TK-yakkasaray", "Yakkasaroy tumani", 41.2850, 69.2450), ("UZ-TK-yashnobod", "Yashnobod tumani", 41.2950, 69.3200),
              ("UZ-TK-yunusabad", "Yunusobod tumani", 41.3650, 69.2850), ("UZ-TK-yangihayot", "Yangihayot tumani", 41.1950, 69.2050)]


def _in_ll(lat, lon, poly):
    c, j = False, len(poly) - 1
    for i in range(len(poly)):
        (yi, xi), (yj, xj) = poly[i], poly[j]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


def tk_districts():
    return [dict(id=i, r="UZ-TK", n=n) for i, n, _, _ in TK_CENTERS]


def where(lat, lon):
    """→ dict(region_id, region, district_id, district) yoki None (O'zbekistondan tashqarida)."""
    if _in_ll(lat, lon, TK_POLY):
        k = math.cos(lat * RAD)
        i, n, _, _ = min(TK_CENTERS, key=lambda c: (c[2] - lat) ** 2 + ((c[3] - lon) * k) ** 2)
        return dict(region_id="UZ-TK", region=R_BY_ID["UZ-TK"]["n"], district_id=i, district=n)
    x, y = proj(lat, lon)
    hit = None
    for d in DISTRICTS:
        if d["r"] == "UZ-TK":
            continue
        bb = d["bb"]
        if bb[0] <= x <= bb[2] and bb[1] <= y <= bb[3]:
            inside = False
            for ring in d["rings"]:
                if _inside(x, y, ring):
                    inside = not inside
            if inside:
                hit = d
                break
    if hit is None:
        # chegaradagi nuqta: 3 km ichidagi eng yaqin tuman
        mpu = 6378137 * math.cos(lat * RAD) / P["s"]          # 1 xarita birligi necha metr
        lim = 3000 / mpu
        best = (lim, None)
        for d in DISTRICTS:
            if d["r"] == "UZ-TK":
                continue
            bb = d["bb"]
            if bb[0] - lim <= x <= bb[2] + lim and bb[1] - lim <= y <= bb[3] + lim:
                for ring in d["rings"]:
                    dist = _seg_dist(x, y, ring)
                    if dist < best[0]:
                        best = (dist, d)
        hit = best[1]
    if hit is None:
        return None
    r = R_BY_ID[hit["r"]]
    return dict(region_id=r["id"], region=r["n"], district_id=hit["id"], district=hit["n"])


def tag(name):
    """«Mirzo Ulug'bek tumani» → #Mirzo_Ulugbek"""
    base = re.sub(r"\s+(tumani|shahri|viloyati|Respublikasi)$", "", name or "").strip()
    base = re.sub(r"[ʻʼ'‘’`]", "", base)
    base = re.sub(r"[^0-9A-Za-zА-Яа-яЎўҚқҒғҲҳ]+", "_", base).strip("_")
    return "#" + base if base else ""


def districts_of(region_id):
    if region_id == "UZ-TK":
        return tk_districts()
    return [d for d in DISTRICTS if d["r"] == region_id]
