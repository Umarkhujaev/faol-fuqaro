"""Murojaat kartochkasi (1280x720 PNG) — Pillow bilan chiziladi."""
import io
import os
from datetime import datetime
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from texts import CATS, STATUS, STEP_INDEX

BASE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(BASE, "fonts", "Manrope.ttf")
ICONF = os.path.join(BASE, "fonts", "icons.ttf")
ICON = {"alarm": "\uea04",
        "alert-octagon": "\uecc6",
        "alert-triangle": "\uea06",
        "armchair-2": "\uefe7",
        "axe": "\uef9f",
        "bolt": "\uea38",
        "bottle": "\uef0b",
        "bug": "\uea48",
        "building": "\uea4f",
        "building-broadcast-tower": "\uf4be",
        "building-community": "\uebf6",
        "bulb": "\uea51",
        "bus": "\uebe4",
        "bus-stop": "\uf2d4",
        "calendar": "\uea53",
        "check": "\uea5e",
        "circle-check": "\uea67",
        "circle-dashed": "\ued27",
        "clock": "\uea70",
        "cloud-rain": "\uea72",
        "crane": "\uef27",
        "dog": "\uf660",
        "door": "\uef4e",
        "droplet": "\uea97",
        "droplet-half-2": "\uee81",
        "droplet-off": "\uee83",
        "elevator": "\uefdf",
        "flame": "\uec2c",
        "gas-station": "\uec7d",
        "home-exclamation": "\uf33c",
        "inbox": "\ueac4",
        "leaf": "\ued4f",
        "map-pin": "\ueae8",
        "mood-kid": "\uec03",
        "paw": "\ueff9",
        "photo-check": "\uf35e",
        "plant-2": "\ued7e",
        "plug-off": "\uf180",
        "refresh-alert": "\ued57",
        "ripple": "\ued82",
        "road": "\uf018",
        "send": "\ueb1e",
        "sign-right": "\uf06c",
        "snowflake": "\uec0b",
        "temperature-minus": "\uebed",
        "toilet-paper": "\uefd3",
        "tool": "\ueb40",
        "traffic-lights": "\ued39",
        "trash": "\ueb41",
        "trash-x": "\uef88",
        "tree": "\uef01",
        "truck": "\uebc4",
        "users": "\uebf2",
        "volume": "\ueb51",
        "walk": "\uec87",
        "wind": "\uec34",
        "x": "\ueb55"}
W, H = 1280, 720
NAVY = (8, 12, 46)
WHITE = (255, 255, 255)
MUT = (160, 172, 230)
STATUS_COL = {"yangi": (245, 158, 11), "qabul": (59, 130, 246), "ishda": (139, 92, 246), "rejada": (100, 116, 139),
              "tasdiq": (6, 182, 212), "hal": (34, 197, 94), "qayta": (239, 68, 68), "rad": (100, 116, 139),
              "tekshiruv": (234, 179, 8), "etiroz": (168, 85, 247)}


def _f(size, w=700):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([w])
    except Exception:
        pass
    return f


def _i(size):
    return ImageFont.truetype(ICONF, size)


def _grad(w, h, c1, c2):
    g = Image.new("RGB", (w, h), c1)
    d = ImageDraw.Draw(g)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3)))
    return g


def _cover(img, w, h):
    return ImageOps.fit(img.convert("RGB"), (w, h), Image.LANCZOS, centering=(0.5, 0.5))


def _round(img, r):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], r, fill=255)
    out = Image.new("RGBA", img.size)
    out.paste(img, (0, 0), m)
    return out


def _box(img, xy, r, fill, outline=None, width=1):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle(xy, r, fill=fill, outline=outline, width=width)
    img.alpha_composite(layer)


def _wrap(d, text, font, maxw, lines=2):
    words, out, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            out.append(cur)
            cur = w
    out.append(cur)
    if len(out) > lines:
        out = out[:lines]
        while d.textlength(out[-1] + "…", font=font) > maxw and out[-1]:
            out[-1] = out[-1][:-1]
        out[-1] += "…"
    return out


def _photo_or_placeholder(data, w, h, cat):
    if data:
        try:
            return _cover(Image.open(io.BytesIO(data)), w, h)
        except Exception:
            pass
    ph = _grad(w, h, (30, 40, 90), (14, 20, 60))
    d = ImageDraw.Draw(ph)
    ic = ICON[CATS[cat]["ic"]]
    f = _i(160)
    tw = d.textlength(ic, font=f)
    d.text(((w - tw) / 2, h / 2 - 90), ic, font=f, fill=(90, 110, 200))
    return ph


def render(r: dict, before: bytes | None = None, after: bytes | None = None, ball: int | None = None) -> bytes:
    """r: id, cat, status, created (datetime), due (datetime), addr, joins, org."""
    c = CATS[r["cat"]]
    img = _grad(W, H, (6, 10, 38), (14, 22, 84)).convert("RGBA")
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([820, -260, 1460, 300], fill=(90, 60, 230, 120))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)

    # suratlar (chap tomon)
    px, py, pw, ph = 40, 40, 560, 640
    if after:
        a = _round(_photo_or_placeholder(before, pw, (ph - 16) // 2, r["cat"]), 26)
        b = _round(_photo_or_placeholder(after, pw, (ph - 16) // 2, r["cat"]), 26)
        img.alpha_composite(a, (px, py))
        img.alpha_composite(b, (px, py + (ph + 16) // 2))
        for lbl, yy in (("OLDIN", py), ("KEYIN", py + (ph + 16) // 2)):
            _box(img, [px + 16, yy + 16, px + 16 + 92, yy + 50], 17, (8, 12, 46, 200))
            d.text((px + 30, yy + 21), lbl, font=_f(18, 800), fill=WHITE)
    else:
        img.alpha_composite(_round(_photo_or_placeholder(before, pw, ph, r["cat"]), 30), (px, py))
        _box(img, [px + 18, py + ph - 62, px + 330, py + ph - 18], 22, (8, 12, 46, 200))
        d.text((px + 36, py + ph - 55), ICON["map-pin"], font=_i(24), fill=(126, 240, 196))
        d.text((px + 68, py + ph - 53), (r.get("dist") or "GPS nuqta tasdiqlangan")[:22], font=_f(19, 700), fill=WHITE)

    # o'ng panel
    x0 = 640
    try:
        lg = Image.open(os.path.join(BASE, "assets", "logo.png")).convert("RGBA").resize((44, 44), Image.LANCZOS)
        img.alpha_composite(lg, (x0, 44))
    except Exception:
        pass
    d.text((x0 + 56, 52), "Faol", font=_f(24, 500), fill=WHITE)
    d.text((x0 + 56 + d.textlength("Faol ", font=_f(24, 500)), 52), "Fuqaro", font=_f(24, 800), fill=(176, 196, 255))
    d.text((x0 + 210, 57), "· murojaat kartochkasi", font=_f(19, 600), fill=MUT)
    d.text((x0, 104), r["id"], font=_f(64, 800), fill=WHITE)
    st_l, _ = STATUS[r["status"]]
    sc = STATUS_COL[r["status"]]
    tw = d.textlength(st_l, font=_f(20, 800))
    _box(img, [x0, 190, x0 + tw + 46, 226], 18, sc + (70,), sc + (255,), 2)
    d.ellipse([x0 + 14, 203, x0 + 24, 213], fill=sc)
    d.text((x0 + 32, 193), st_l, font=_f(20, 800), fill=WHITE)

    # toifa
    d.rounded_rectangle([x0, 252, x0 + 64, 316], 18, fill=c["col"])
    icf = _i(36)
    ic = ICON[c["ic"]]
    d.text((x0 + 32 - d.textlength(ic, font=icf) / 2, 264), ic, font=icf, fill=WHITE)
    lines = _wrap(d, c["n"], _f(30, 800), 520, 1)
    d.text((x0 + 84, 252), lines[0], font=_f(30, 800), fill=WHITE)
    d.text((x0 + 84, 292), _wrap(d, r.get("org") or c["o"], _f(19, 600), 520, 1)[0], font=_f(19, 600), fill=MUT)

    # ma'lumot qatorlari
    rows = [("clock", "Muddat", r["due"].strftime("%d.%m.%Y · %H:%M"))]
    if r.get("joins"):
        rows.append(("users", "Qo'shilganlar", f"{r['joins']} fuqaro"))
    rows.append(("map-pin", "Manzil", r.get("addr") or "Joylashuv yuborilgan"))
    y = 346
    for icn, k, v in rows[:3]:
        d.text((x0, y + 2), ICON[icn], font=_i(24), fill=(126, 150, 255))
        d.text((x0 + 38, y), k, font=_f(19, 600), fill=MUT)
        d.text((x0 + 200, y), _wrap(d, v, _f(19, 700), 400, 1)[0], font=_f(19, 700), fill=WHITE)
        y += 40

    # bosqichlar
    steps = [("send", "Yuborildi"), ("inbox", "Qabul"), ("truck", "Ishda"), ("photo-check", "Bajarildi"), ("circle-check", "Tasdiq")]
    k = STEP_INDEX[r["status"]]
    sx, sy, gap = x0 + 26, 510, 128
    for i in range(4):
        col = (61, 90, 254) if i < k else (40, 50, 110)
        d.rounded_rectangle([sx + i * gap + 26, sy - 3, sx + (i + 1) * gap - 26, sy + 3], 3, fill=col)
    for i, (icn, lbl) in enumerate(steps):
        on = i <= k
        cx = sx + i * gap
        fill = ((34, 197, 94) if r["status"] == "hal" else (61, 90, 254)) if on else (30, 38, 92)
        if r["status"] == "qayta" and i == k:
            fill = (239, 68, 68)
        d.ellipse([cx - 24, sy - 24, cx + 24, sy + 24], fill=fill)
        g = ICON[icn]
        d.text((cx - d.textlength(g, font=_i(24)) / 2, sy - 13), g, font=_i(24), fill=WHITE if on else (110, 120, 190))
        d.text((cx - d.textlength(lbl, font=_f(16, 700)) / 2, sy + 34), lbl, font=_f(16, 700), fill=WHITE if on else MUT)

    # pastki chiziq
    _box(img, [x0, 606, W - 40, 680], 22, (255, 255, 255, 20), (255, 255, 255, 48), 1)
    d.text((x0 + 22, 628), ICON["leaf"], font=_i(30), fill=(134, 239, 172))
    if ball is not None:
        txt = f"+{ball} Yashil ball hisobingizga tushdi" if r["status"] == "hal" else f"Tasdiqlasangiz +{ball} Yashil ball"
    else:
        txt = "Holat o'zgarsa, shu botga xabar keladi"
    d.text((x0 + 66, 630), txt, font=_f(22, 700), fill=WHITE)

    out = io.BytesIO()
    img.convert("RGB").save(out, "JPEG", quality=90)
    return out.getvalue()


if __name__ == "__main__":
    from datetime import timedelta
    now = datetime.now()
    demo = dict(id="FF-24501", cat="oqova", status="ishda", created=now, due=now + timedelta(hours=24),
                addr="Yunusobod, Amir Temur ko'chasi, 108", joins=4, dist="Yunusobod tumani")
    open("/tmp/card1.jpg", "wb").write(render(demo, ball=35))
    demo["status"] = "tasdiq"
    open("/tmp/card2.jpg", "wb").write(render(demo, b"", b"x", ball=35))
