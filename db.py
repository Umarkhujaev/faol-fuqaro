"""SQLite ombori: foydalanuvchilar, murojaatlar, tarix, ball."""
import math
import sqlite3
from datetime import datetime, timedelta

from texts import CATS, MONTH_LIMIT

OPEN = ("yangi", "qabul", "ishda", "qayta")


class DB:
    def __init__(self, path, tz):
        self.tz = tz
        self.path = path
        # timeout: serverda bir necha jarayon bir bazaga yozadi — band bo'lsa kutadi
        self.c = sqlite3.connect(path, check_same_thread=False, timeout=15)
        self.c.row_factory = sqlite3.Row
        self.c.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, phone TEXT, name TEXT, ball INTEGER DEFAULT 0,
            blocked_until TEXT, created TEXT);
        CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, cat TEXT, status TEXT,
            lat REAL, lon REAL, text TEXT, photo1 TEXT, photo2 TEXT, uniq1 TEXT, uniq2 TEXT, video TEXT, after_photo TEXT,
            created TEXT, due TEXT, plan TEXT, done_at TEXT, closed_at TEXT, esc INTEGER DEFAULT 0, brigade TEXT,
            op_chat INTEGER, op_msg INTEGER);
        CREATE TABLE IF NOT EXISTS joins(report_id INTEGER, user_id INTEGER, PRIMARY KEY(report_id, user_id));
        CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY AUTOINCREMENT, report_id INTEGER, t TEXT, status TEXT, note TEXT);
        CREATE TABLE IF NOT EXISTS codes(code TEXT PRIMARY KEY, user_id INTEGER, t TEXT, used INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS logins(code TEXT PRIMARY KEY, user_id INTEGER, t TEXT);
        CREATE TABLE IF NOT EXISTS ledger(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, t TEXT, delta INTEGER, note TEXT);
        CREATE TABLE IF NOT EXISTS msgmap(chat INTEGER, msg INTEGER, rid INTEGER, PRIMARY KEY(chat, msg));
        CREATE TABLE IF NOT EXISTS reps(user_id INTEGER PRIMARY KEY, org TEXT, name TEXT, username TEXT, t TEXT);
        CREATE TABLE IF NOT EXISTS invites(token TEXT PRIMARY KEY, org TEXT, t TEXT, used INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS topics(chat INTEGER, org TEXT, thread INTEGER, PRIMARY KEY(chat, org));
        CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v TEXT);
        CREATE TABLE IF NOT EXISTS notices(id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, rid INTEGER, kind TEXT, title TEXT, text TEXT, t TEXT);
        CREATE INDEX IF NOT EXISTS notices_uid ON notices(uid);
        CREATE TABLE IF NOT EXISTS partners(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, url TEXT, logo TEXT, offer TEXT, t TEXT);
        CREATE TABLE IF NOT EXISTS partner_apps(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, org TEXT, phone TEXT, kind TEXT, msg TEXT, ip TEXT, t TEXT);
        """)
        cols = {r[1] for r in self.c.execute("PRAGMA table_info(reports)")}
        for col, typ in (("rating", "INTEGER"), ("ai", "INTEGER"), ("org", "TEXT"), ("thread", "INTEGER"),
                         ("region_id", "TEXT"), ("region", "TEXT"), ("district_id", "TEXT"), ("district", "TEXT"),
                         ("fake_by", "TEXT"), ("fake_reason", "TEXT"), ("fake_photo", "TEXT"), ("fake_at", "TEXT"),
                         ("prev_status", "TEXT"), ("verdict_by", "TEXT"), ("appeal_text", "TEXT"), ("appeal_photo", "TEXT"),
                         ("appeal_at", "TEXT"), ("appeal_state", "TEXT"), ("voice", "TEXT"), ("source", "TEXT")):
            if col not in cols:
                self.c.execute(f"ALTER TABLE reports ADD COLUMN {col} {typ}")
        ucols = {r[1] for r in self.c.execute("PRAGMA table_info(users)")}
        if "warned" not in ucols:
            self.c.execute("ALTER TABLE users ADD COLUMN warned TEXT")
        rcols = {r[1] for r in self.c.execute("PRAGMA table_info(reps)")}
        for col in ("region_id", "district_id"):
            if col not in rcols:
                self.c.execute(f"ALTER TABLE reps ADD COLUMN {col} TEXT")
        self.c.commit()

    # ---------- vaqt ----------
    def now(self):
        return datetime.now(self.tz).replace(microsecond=0)

    def dt(self, s):
        return datetime.fromisoformat(s) if s else None

    # ---------- foydalanuvchi ----------
    def user(self, uid):
        return self.c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()

    def save_user(self, uid, phone, name):
        self.c.execute("INSERT INTO users(id, phone, name, created) VALUES(?,?,?,?) ON CONFLICT(id) DO UPDATE SET phone=excluded.phone, name=excluded.name",
                       (uid, phone, name, self.now().isoformat()))
        self.c.commit()

    def phone_taken(self, phone, uid):
        return self.c.execute("SELECT 1 FROM users WHERE phone=? AND id<>?", (phone, uid)).fetchone() is not None

    def blocked(self, uid):
        u = self.user(uid)
        return bool(u and u["blocked_until"] and self.dt(u["blocked_until"]) > self.now())

    def block(self, uid, days=30):
        self.c.execute("UPDATE users SET blocked_until=? WHERE id=?", ((self.now() + timedelta(days=days)).isoformat(), uid))
        self.c.commit()

    # ---------- ball ----------
    def month_earned(self, uid):
        n = self.now()
        m0 = n.replace(day=1, hour=0, minute=0, second=0).isoformat()
        r = self.c.execute("SELECT COALESCE(SUM(delta),0) FROM ledger WHERE user_id=? AND delta>0 AND t>=?", (uid, m0)).fetchone()
        return r[0]

    def add_ball(self, uid, delta, note):
        """Oylik limitni hisobga olib ball qo'shadi. Haqiqatda qo'shilgan ballni qaytaradi."""
        if delta > 0:
            delta = max(0, min(delta, MONTH_LIMIT - self.month_earned(uid)))
            if delta == 0:
                return 0
        self.c.execute("INSERT INTO ledger(user_id, t, delta, note) VALUES(?,?,?,?)", (uid, self.now().isoformat(), delta, note))
        self.c.execute("UPDATE users SET ball=MAX(0, ball+?) WHERE id=?", (delta, uid))
        self.c.commit()
        return delta

    def ledger(self, uid, n=6):
        return self.c.execute("SELECT * FROM ledger WHERE user_id=? ORDER BY id DESC LIMIT ?", (uid, n)).fetchall()

    # ---------- murojaat ----------
    @staticmethod
    def code(rid):
        return f"FF-{24500 + rid}"

    def create(self, uid, d):
        n = self.now()
        due = n + timedelta(hours=CATS[d["cat"]]["h"])
        cur = self.c.execute("""INSERT INTO reports(user_id, cat, status, lat, lon, text, photo1, photo2, uniq1, uniq2, video, created, due, ai, voice, source)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (uid, d["cat"], "yangi", d["lat"], d["lon"], d["text"], d["photo1"], d["photo2"],
                                                    d.get("uniq1"), d.get("uniq2"), d.get("video"), n.isoformat(), due.isoformat(), d.get("ai"),
                                                    d.get("voice"), d.get("source") or "bot"))
        rid = cur.lastrowid
        self.log(rid, "yangi", "Fuqaro yubordi")
        return rid

    def get(self, rid):
        return self.c.execute("SELECT * FROM reports WHERE id=?", (rid,)).fetchone()

    def by_code(self, code):
        try:
            return self.get(int(code.upper().replace("FF-", "")) - 24500)
        except ValueError:
            return None

    def set(self, rid, **kw):
        keys = ", ".join(f"{k}=?" for k in kw)
        self.c.execute(f"UPDATE reports SET {keys} WHERE id=?", (*kw.values(), rid))
        self.c.commit()

    def log(self, rid, status, note):
        self.c.execute("INSERT INTO history(report_id, t, status, note) VALUES(?,?,?,?)", (rid, self.now().isoformat(), status, note))
        self.c.commit()

    def status(self, rid, st, note):
        self.set(rid, status=st)
        self.log(rid, st, note)

    def history(self, rid):
        return self.c.execute("SELECT * FROM history WHERE report_id=? ORDER BY id", (rid,)).fetchall()

    def mine(self, uid, n=10):
        return self.c.execute("SELECT * FROM reports WHERE user_id=? ORDER BY id DESC LIMIT ?", (uid, n)).fetchall()

    def photo_used(self, uniq):
        return self.c.execute("SELECT 1 FROM reports WHERE uniq1=? OR uniq2=?", (uniq, uniq)).fetchone() is not None

    def nearby_open(self, cat, lat, lon, radius_m):
        rows = self.c.execute(f"SELECT * FROM reports WHERE cat=? AND status IN {OPEN + ('tasdiq', 'rejada')}", (cat,)).fetchall()
        best = None
        for r in rows:
            dist = haversine(lat, lon, r["lat"], r["lon"])
            if dist <= radius_m and (best is None or dist < best[1]):
                best = (r, dist)
        return best

    def join(self, rid, uid):
        try:
            self.c.execute("INSERT INTO joins VALUES(?,?)", (rid, uid))
            self.c.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    # ---- ilova/sayt uchun bir martalik kirish kodi (6 raqam, 5 daqiqa) ----
    def code_new(self, uid):
        import secrets
        self.c.execute("DELETE FROM codes WHERE user_id=? OR t<?", (uid, (self.now() - timedelta(hours=1)).isoformat()))
        while True:
            code = f"{secrets.randbelow(10**6):06d}"
            if not self.c.execute("SELECT 1 FROM codes WHERE code=?", (code,)).fetchone():
                break
        self.c.execute("INSERT INTO codes(code, user_id, t, used) VALUES(?,?,?,0)", (code, uid, self.now().isoformat()))
        self.c.commit()
        return code

    def code_use(self, code, minutes=5):
        r = self.c.execute("SELECT * FROM codes WHERE code=? AND used=0", (code,)).fetchone()
        if not r or (self.now() - self.dt(r["t"])).total_seconds() > minutes * 60:
            return None
        self.c.execute("UPDATE codes SET used=1 WHERE code=?", (code,))
        self.c.commit()
        return self.user(r["user_id"])

    def login_set(self, code, uid):
        self.c.execute("INSERT OR REPLACE INTO logins VALUES(?,?,?)", (code, uid, self.now().isoformat()))
        self.c.commit()

    def login_get(self, code, minutes=10):
        r = self.c.execute("SELECT * FROM logins WHERE code=?", (code,)).fetchone()
        if not r or (self.now() - self.dt(r["t"])).total_seconds() > minutes * 60:
            return None
        return self.user(r["user_id"])

    def near_all(self, lat, lon, radius_m, n=8):
        rows = self.c.execute(f"SELECT * FROM reports WHERE status IN {OPEN + ('tasdiq', 'rejada')}").fetchall()
        out = sorted(((r, haversine(lat, lon, r["lat"], r["lon"])) for r in rows), key=lambda x: x[1])
        return [x for x in out if x[1] <= radius_m][:n]

    def joiners(self, rid):
        return [r[0] for r in self.c.execute("SELECT user_id FROM joins WHERE report_id=?", (rid,)).fetchall()]

    def deadline(self, r):
        return self.dt(r["plan"]) if r["plan"] else self.dt(r["due"])

    def overdue(self):
        n = self.now()
        out = []
        for r in self.c.execute(f"SELECT * FROM reports WHERE status IN {OPEN}").fetchall():
            due = self.deadline(r)
            if n > due:
                span = timedelta(hours=CATS[r["cat"]]["h"])
                lvl = 3 if n - due >= 2 * span else 2 if n - due >= span else 1
                out.append((r, lvl))
        return out

    def waiting_confirm(self, hours):
        lim = (self.now() - timedelta(hours=hours)).isoformat()
        return self.c.execute("SELECT * FROM reports WHERE status='tasdiq' AND done_at<=?", (lim,)).fetchall()

    # ---------- guruh: xabar ↔ murojaat, vakillar, mavzular ----------
    def map_msg(self, chat, msg, rid):
        self.c.execute("INSERT OR REPLACE INTO msgmap(chat, msg, rid) VALUES(?,?,?)", (chat, msg, rid))
        self.c.commit()

    def msg_rid(self, chat, msg):
        r = self.c.execute("SELECT rid FROM msgmap WHERE chat=? AND msg=?", (chat, msg)).fetchone()
        return r[0] if r else None

    def rep_set(self, uid, org, name, username, region_id=None, district_id=None):
        self.c.execute("INSERT OR REPLACE INTO reps(user_id, org, name, username, t, region_id, district_id) VALUES(?,?,?,?,?,?,?)",
                       (uid, org, name, username, self.now().isoformat(), region_id, district_id))
        self.c.commit()

    def rep_area(self, uid, region_id, district_id):
        self.c.execute("UPDATE reps SET region_id=?, district_id=? WHERE user_id=?", (region_id, district_id, uid))
        self.c.commit()

    def reps_for(self, org, region_id=None, district_id=None):
        """Tashkilot vakillari: hududi mos kelganlar (hudud belgilanmagan vakil — butun respublika)."""
        return [x for x in self.reps(org)
                if (not x["region_id"] or x["region_id"] == region_id) and (not x["district_id"] or x["district_id"] == district_id)]

    def user_stats(self, uid):
        rows = self.c.execute("SELECT status, COUNT(*) n FROM reports WHERE user_id=? GROUP BY status", (uid,)).fetchall()
        return {r["status"]: r["n"] for r in rows}

    def ball_force(self, uid, delta, note):
        """Oylik limitsiz (masalan, e'tiroz qanoatlantirilganda jarimani qaytarish)."""
        self.c.execute("INSERT INTO ledger(user_id, t, delta, note) VALUES(?,?,?,?)", (uid, self.now().isoformat(), delta, note))
        self.c.execute("UPDATE users SET ball=MAX(0, ball+?) WHERE id=?", (delta, uid))
        self.c.commit()

    def by_area(self):
        return self.c.execute("SELECT region, district, status, COUNT(*) n FROM reports WHERE region IS NOT NULL "
                              "GROUP BY region, district, status").fetchall()

    def rep_del(self, uid):
        self.c.execute("DELETE FROM reps WHERE user_id=?", (uid,))
        self.c.commit()

    def rep(self, uid):
        return self.c.execute("SELECT * FROM reps WHERE user_id=?", (uid,)).fetchone()

    def reps(self, org=None):
        if org:
            return self.c.execute("SELECT * FROM reps WHERE org=? ORDER BY t", (org,)).fetchall()
        return self.c.execute("SELECT * FROM reps ORDER BY org, t").fetchall()

    def invite_new(self, org):
        import secrets
        tok = secrets.token_urlsafe(9).replace("-", "x").replace("_", "y")
        self.c.execute("INSERT INTO invites(token, org, t) VALUES(?,?,?)", (tok, org, self.now().isoformat()))
        self.c.commit()
        return tok

    def invite_use(self, tok, days=7):
        r = self.c.execute("SELECT * FROM invites WHERE token=?", (tok,)).fetchone()
        if not r or r["used"] or self.dt(r["t"]) < self.now() - timedelta(days=days):
            return None
        self.c.execute("UPDATE invites SET used=1 WHERE token=?", (tok,))
        self.c.commit()
        return r["org"]

    def topic_get(self, chat, org):
        r = self.c.execute("SELECT thread FROM topics WHERE chat=? AND org=?", (chat, org)).fetchone()
        return r[0] if r else None

    def topic_set(self, chat, org, thread):
        if thread is None:
            self.c.execute("DELETE FROM topics WHERE chat=? AND org=?", (chat, org))
        else:
            self.c.execute("INSERT OR REPLACE INTO topics(chat, org, thread) VALUES(?,?,?)", (chat, org, thread))
        self.c.commit()

    def kv_get(self, k, default=None):
        r = self.c.execute("SELECT v FROM kv WHERE k=?", (k,)).fetchone()
        return r[0] if r else default

    def kv_set(self, k, v):
        self.c.execute("INSERT OR REPLACE INTO kv(k, v) VALUES(?,?)", (k, v))
        self.c.commit()

    def stats(self):
        rows = self.c.execute("SELECT status, COUNT(*) n FROM reports GROUP BY status").fetchall()
        return {r["status"]: r["n"] for r in rows}

    def all_reports(self):
        return self.c.execute("SELECT * FROM reports ORDER BY id").fetchall()

    def user_reports(self, uid):
        return [r[0] for r in self.c.execute("SELECT id FROM reports WHERE user_id=? UNION SELECT report_id FROM joins WHERE user_id=?", (uid, uid))]

    # ---------- MJtK 199 ogohlantirishi ----------
    def warned(self, uid):
        u = self.user(uid)
        return bool(u and u["warned"])

    def set_warned(self, uid):
        self.c.execute("UPDATE users SET warned=? WHERE id=?", (self.now().isoformat(), uid))
        self.c.commit()

    # ---------- bildirishnomalar (ilova qo'ng'iroqchasi) ----------
    def notice_add(self, uid, title, text, rid=None, kind="info"):
        """uid=None — hammaga (administrator e'loni)."""
        cur = self.c.execute("INSERT INTO notices(uid, rid, kind, title, text, t) VALUES(?,?,?,?,?,?)",
                             (uid, rid, kind, title[:120], text[:2000], self.now().isoformat()))
        self.c.commit()
        return cur.lastrowid

    def notices_for(self, uid, limit=50):
        if uid:
            q = "SELECT * FROM notices WHERE uid IS NULL OR uid=? ORDER BY id DESC LIMIT ?"
            return self.c.execute(q, (uid, limit)).fetchall()
        return self.c.execute("SELECT * FROM notices WHERE uid IS NULL ORDER BY id DESC LIMIT ?", (limit,)).fetchall()

    def all_user_ids(self):
        return [r[0] for r in self.c.execute("SELECT id FROM users WHERE phone IS NOT NULL")]

    # ---------- hamkorlar ----------
    def partners(self):
        return self.c.execute("SELECT * FROM partners ORDER BY id").fetchall()

    def partner_add(self, name, url, logo, offer):
        cur = self.c.execute("INSERT INTO partners(name, url, logo, offer, t) VALUES(?,?,?,?,?)", (name, url, logo, offer, self.now().isoformat()))
        self.c.commit()
        return cur.lastrowid

    def partner_del(self, pid):
        self.c.execute("DELETE FROM partners WHERE id=?", (pid,))
        self.c.commit()

    def partner_app_add(self, name, org, phone, kind, msg, ip):
        cur = self.c.execute("INSERT INTO partner_apps(name, org, phone, kind, msg, ip, t) VALUES(?,?,?,?,?,?,?)",
                             (name, org, phone, kind, msg, ip, self.now().isoformat()))
        self.c.commit()
        return cur.lastrowid

    def partner_apps_recent(self, ip, minutes=60):
        since = (self.now() - timedelta(minutes=minutes)).isoformat()
        return self.c.execute("SELECT COUNT(*) FROM partner_apps WHERE ip=? AND t>?", (ip, since)).fetchone()[0]


def haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))
