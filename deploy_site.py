"""markazcrm.uz/faolfuqaro saytidagi JS fayllarni site_update/ dagilar bilan yangilaydi.

cPanel → Setup Python App → «Execute python script»: deploy_site.py
Sayt papkasi uy papkasidan avtomatik topiladi (…/faolfuqaro/js/store.js bor joy).
"""
import glob
import os
import shutil

HOME = os.path.expanduser("~")
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site_update")
found = [p for p in glob.glob(os.path.join(HOME, "*", "faolfuqaro", "js", "store.js")) + glob.glob(os.path.join(HOME, "*", "*", "faolfuqaro", "js", "store.js"))
         if "faolfuqaro_app" not in p]
if not found:
    raise SystemExit("Sayt papkasi topilmadi")
for store in found:
    site = os.path.dirname(os.path.dirname(store))
    for root, _, files in os.walk(SRC):
        for f in files:
            src = os.path.join(root, f)
            dst = os.path.join(site, os.path.relpath(src, SRC))
            if os.path.exists(dst) and not os.path.exists(dst + ".old"):
                shutil.copy2(dst, dst + ".old")
            shutil.copy2(src, dst)
            os.chmod(dst, 0o644)
            print("yangilandi:", dst)
