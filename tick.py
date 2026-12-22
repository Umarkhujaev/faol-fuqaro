"""Cron uchun: har 5 daqiqada muddat nazoratini ishga tushiradi.

    */5 * * * *  cd ~/faolfuqaro_app && python3 tick.py

Bot tokeni kerak emas: manzil va kalitni server o'zi bazaga yozib qo'ygan (kv: public_url, tick_key).
"""
import os
import sqlite3
import sys
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
db = sqlite3.connect(os.path.join(BASE, os.environ.get("FAOL_DB_PATH") or "faolfuqaro.db"), timeout=15)
kv = dict(db.execute("SELECT k, v FROM kv WHERE k IN ('public_url', 'tick_key')").fetchall())
if len(kv) < 2:
    sys.exit("Server hali bir marta ham ishga tushmagan (public_url / tick_key yo'q)")
with urllib.request.urlopen(f"{kv['public_url']}/tick?key={kv['tick_key']}", timeout=60) as r:
    print(r.status, r.read()[:200].decode())
