"""Snapshot the four app sites (text, icon, one screen) into content.json + assets/apps/.
Run from a folder that has the app site repos next to this one, then run build.py."""
import json, os
from PIL import Image
from sitebase import LANGS

APPS = [  # key (anchor + subdomain), repo, screen shown in the phone
    ("foodscore", "foodscoreai-web", "results-kids"),
    ("lora", "loraai-web", "result"),
    ("vakit", "vakit-web", "vakitler"),
    ("firsatbul", "firsatbul-web", "piyasalar"),
]
out = {"apps": [], "text": {l: {} for l in LANGS}}
for key, repo, shot in APPS:
    root = f"../{repo}"
    site = json.load(open(f"{root}/site.json", encoding="utf-8"))
    locs = site["screen_locales"]
    for loc in locs:
        im = Image.open(f"{root}/assets/screens/{loc}/{shot}.webp").convert("RGB")
        w, h = im.size
        im = im.crop((0, 0, w, min(h, w * 2))).resize((860, 1720), Image.LANCZOS)
        os.makedirs(f"assets/apps/{key}", exist_ok=True)
        im.save(f"assets/apps/{key}/{loc}.webp", "WEBP", quality=82)
    Image.open(f"{root}/assets/app-icon-256.png").save(f"assets/apps/{key}/icon.png")
    out["apps"].append({"key": key, "name": site["app_name"], "url": site["site_url"],
                        "ios": site["store"]["ios"], "android": site["store"]["android"], "screen_locales": locs})
    for l in LANGS:
        t = json.load(open(f"{root}/i18n/{l}.json", encoding="utf-8"))
        out["text"][l][key] = {"lead": t["hero"]["lead"], "about": t["s1"]["p"]}
        out["text"][l].setdefault("ui", {"download": t["ui"]["download"], "language": t["ui"]["language"],
                                         "nav_label": t["ui"]["nav_label"], "rights": t["footer"]["rights"],
                                         "ios_aria": t["badges"]["ios_aria"],
                                         "android_aria": t["badges"]["android_aria"]})
json.dump(out, open("content.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("collected", len(out["apps"]), "apps")
