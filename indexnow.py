#!/usr/bin/env python3
"""Tells Bing/Yandex (IndexNow) that every URL in sitemap.xml changed. Run after a deploy:
python3 indexnow.py   (the key file 2c00bf3d5a1d03378156eac21e2f7c28.txt at the site root proves ownership)"""
import json, re, urllib.request

KEY = "2c00bf3d5a1d03378156eac21e2f7c28"
urls = re.findall(r"<loc>([^<]+)</loc>", open("sitemap.xml", encoding="utf-8").read())
body = json.dumps({"host": "dortkol.app", "key": KEY, "keyLocation": f"https://dortkol.app/{KEY}.txt",
                   "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", body,
                             {"Content-Type": "application/json; charset=utf-8"})
print(urllib.request.urlopen(req).status, len(urls), "URLs")
