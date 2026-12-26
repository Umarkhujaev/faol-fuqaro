"""markazcrm.uz/faolfuqaro saytini site_update/ dagi fayllar bilan yangilaydi (HTML, JS, CSS, ikonkalar, PWA).

cPanel → Setup Python App → «Execute python script»: deploy_site.py
Sayt papkasi uy papkasidan avtomatik topiladi (…/faolfuqaro/js/store.js bor joy).
"""
import glob
import os
import shutil

HOME = os.path.expanduser("~")
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site_update")
found = []
for depth in range(1, 5):
    for p in glob.glob(os.path.join(HOME, *(["*"] * depth), "faolfuqaro", "js", "store.js")):
        rp = os.path.realpath(p)
        if "faolfuqaro_app" not in rp and "virtualenv" not in rp and rp not in [os.path.realpath(x) for x in found]:
            found.append(p)
print("topildi:", [os.path.realpath(p) for p in found])
if not found:
    raise SystemExit("Sayt papkasi topilmadi")
for store in found:
    site = os.path.dirname(os.path.dirname(store))
    for root, _, files in os.walk(SRC):
        for f in files:
            src = os.path.join(root, f)
            dst = os.path.join(site, os.path.relpath(src, SRC))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            os.chmod(os.path.dirname(dst), 0o755)
            if os.path.exists(dst) and not os.path.exists(dst + ".old"):
                shutil.copy2(dst, dst + ".old")
            shutil.copy2(src, dst)
            os.chmod(dst, 0o644)
            print("yangilandi:", dst)


# brauzer keshi eski JS ni bermasligi uchun HTML dagi havolalarga versiya qo'shiladi
import re
import time
VER = str(int(time.time()))
for store in found:
    site = os.path.dirname(os.path.dirname(store))
    for name in os.listdir(site):
        if name.endswith(".html"):
            path = os.path.join(site, name)
            html = open(path, encoding="utf-8").read()
            new = re.sub(r'((?:js|css|vendor)/[\w.-]+\.(?:js|css))(\?v=\d+)?"', lambda m: m.group(1) + "?v=" + VER + '"', html)
            if new != html:
                open(path, "w", encoding="utf-8").write(new)
                print("versiya:", path)

# PWA: manifest to'g'ri MIME turi bilan berilsin (mavjud .htaccess saqlanadi, faqat qator qo'shiladi)
LINE = "AddType application/manifest+json .webmanifest"
for store in found:
    ht = os.path.join(os.path.dirname(os.path.dirname(store)), ".htaccess")
    old = open(ht, encoding="utf-8").read() if os.path.exists(ht) else ""
    if LINE not in old:
        with open(ht, "a", encoding="utf-8") as fh:
            fh.write(("\n" if old and not old.endswith("\n") else "") + LINE + "\n")
        os.chmod(ht, 0o644)
        print(".htaccess:", ht)
