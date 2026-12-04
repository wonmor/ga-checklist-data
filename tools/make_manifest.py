#!/usr/bin/env python3
"""Writes manifest.json (version + sha256 per panel). Bump VERSION when any layout changes."""
import glob, hashlib, json, os
VERSION = 1
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
panels = {}
for p in sorted(glob.glob(os.path.join(root, "panels/*.json"))):
    data = open(p, "rb").read()
    doc = json.loads(data)
    panels[doc["id"]] = {"file": "panels/" + os.path.basename(p), "sha256": hashlib.sha256(data).hexdigest(),
                         "bytes": len(data), "version": doc.get("version", 1), "title": doc["title"]}
json.dump({"version": VERSION, "panels": panels}, open(os.path.join(root, "manifest.json"), "w"), indent=1)
print(len(panels), "panels")
