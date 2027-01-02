#!/usr/bin/env python3
"""Build the full GEODNET station layer (KMZ) from the register JSON.
usage: build_geodnet_layer.py register.json out.kmz ["built time"]
The optional built time goes in the layer description, so every run makes a new file.
Stations in the register's "watch" list (offline) go in their own folder, in grey.
"""
import json, sys, zipfile, datetime
from xml.sax.saxutils import escape
from xml.dom import minidom
from pyproj import Geod

G = Geod(ellps="WGS84")
ORDER = [("NY", "GEODNET - Upstate"), ("NY-NYC", "GEODNET - NYC Area"), ("PA", "GEODNET - PA"),
         ("OH", "GEODNET - OH"), ("NJ", "GEODNET - NJ"), ("MA", "GEODNET - MA"),
         ("CT", "GEODNET - CT"), ("VT", "GEODNET - VT")]

def ring(lat, lon, r=15000.0, n=72):
    pts = []
    for i in range(n):
        lo, la, _ = G.fwd(lon, lat, i * 360.0 / n, r)
        pts.append("%.5f,%.5f,0" % (lo, la))
    pts.append(pts[0])
    return " ".join(pts)

def main(src, out, built=""):
    d = json.load(open(src, encoding="utf-8"))
    st = d["stations"]
    watch = d.get("watch", [])
    known = {k for k, _ in ORDER}
    extra = sorted({s["state"] for s in st} - known)
    order = ORDER + [(e, "GEODNET - " + e) for e in extra]
    k = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<kml xmlns="http://www.opengis.net/kml/2.2"><Document>',
         '<name>GEODNET stations (Pilotbyte)</name>',
         '<description>%d stations, as of %s. Plus %d on the offline watch list, in grey. %sBuilt by WF 36 on the Automation Server. Positions are approximate: GEODNET rounds to 0.01 deg, about 1 km. Rings are 15 km.</description>' % (len(st), escape(d["last_checked"]), len(watch), escape("Layer built %s. " % built if built else "")),
         '<Style id="ring"><LineStyle><color>ff008cff</color><width>15</width></LineStyle></Style>',
         '<Style id="pin"><IconStyle><color>ff008cff</color><scale>1.1</scale><Icon><href>http://maps.google.com/mapfiles/kml/pushpin/ylw-pushpin.png</href></Icon><hotSpot x="20" y="2" xunits="pixels" yunits="pixels"/></IconStyle></Style>',
         '<Style id="ringoff"><LineStyle><color>ff9e9e9e</color><width>6</width></LineStyle></Style>',
         '<Style id="pinoff"><IconStyle><color>ff9e9e9e</color><scale>0.9</scale><Icon><href>http://maps.google.com/mapfiles/kml/pushpin/wht-pushpin.png</href></Icon><hotSpot x="20" y="2" xunits="pixels" yunits="pixels"/></IconStyle></Style>']
    n = 0
    for code, name in order:
        rows = sorted([s for s in st if s["state"] == code], key=lambda s: (-s["lat"], s["lon"]))
        if not rows:
            continue
        k.append('<Folder><name>%s</name><open>0</open>' % escape(name))
        for s in rows:
            label = "GEOD " + str(s["id"]) + (" (unstable)" if s.get("status") == "unstable" else "")
            k.append('<Folder><name>%s</name>' % escape(label))
            k.append('<Placemark><name>GEOD %s Radius</name><styleUrl>#ring</styleUrl><LineString><tessellate>1</tessellate><coordinates>%s</coordinates></LineString></Placemark>' % (escape(str(s["id"])), ring(s["lat"], s["lon"])))
            k.append('<Placemark><name>%s</name><description>GEODNET station %s, status %s, first seen %s. Position is approximate: GEODNET rounds to 0.01 deg, about 1 km.</description><styleUrl>#pin</styleUrl><Point><coordinates>%s,%s,0</coordinates></Point></Placemark>' % (escape(label), escape(str(s["id"])), escape(str(s.get("status", ""))), escape(str(s.get("first_seen", ""))), s["lon"], s["lat"]))
            k.append('</Folder>')
            n += 1
        k.append('</Folder>')
    m = 0
    if watch:
        k.append('<Folder><name>GEODNET - Watch list (offline, do not plan on these)</name><open>0</open>')
        for s in sorted(watch, key=lambda s: (s["state"], -s["lat"], s["lon"])):
            i = escape(str(s["id"]))
            label = "GEOD %s (OFFLINE since %s)" % (i, escape(s["last_online"]))
            k.append('<Folder><name>%s</name>' % label)
            k.append('<Placemark><name>GEOD %s Radius</name><styleUrl>#ringoff</styleUrl><LineString><tessellate>1</tessellate><coordinates>%s</coordinates></LineString></Placemark>' % (i, ring(s["lat"], s["lon"])))
            k.append('<Placemark><name>%s</name><description>GEODNET station %s, %s. Offline: last data %s. Kept on the watch list in case it comes back. Position is approximate: GEODNET rounds to 0.01 deg, about 1 km.</description><styleUrl>#pinoff</styleUrl><Point><coordinates>%s,%s,0</coordinates></Point></Placemark>' % (label, i, escape(s["state"]), escape(s["last_online"]), s["lon"], s["lat"]))
            k.append('</Folder>')
            m += 1
        k.append('</Folder>')
    k.append('</Document></kml>')
    kml = "\n".join(k)
    minidom.parseString(kml.encode("utf-8"))  # validate
    assert n == len(st) and m == len(watch), (n, len(st), m, len(watch))
    zi = zipfile.ZipInfo("doc.kml", date_time=(1980, 1, 1, 0, 0, 0))  # fixed date: same data gives the same file
    zi.compress_type = zipfile.ZIP_DEFLATED
    with zipfile.ZipFile(out, "w") as z:
        z.writestr(zi, kml)
    print("stations", n, "watch", m, "kml bytes", len(kml), "->", out)

if __name__ == "__main__":
    main(*sys.argv[1:4])
