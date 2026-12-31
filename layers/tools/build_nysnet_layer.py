#!/usr/bin/env python3
"""Build the NYSNet (NYSDOT CORS / real time network) station layer (KMZ).
usage: build_nysnet_layer.py nysnet-stations.csv out.kmz "as of text"
The CSV is typed from NYSDOT's "Current Reference Station Coordinates" PDF
(cors.dot.ny.gov). Latitude north, longitude west, degrees minutes seconds.
"""
import csv, sys, zipfile
from xml.sax.saxutils import escape
from xml.dom import minidom
from pyproj import Geod

G = Geod(ellps="WGS84")
COLOR = "ffb4c800"  # blue-green (KML order is alpha, blue, green, red); GEODNET is orange

def dd(s):
    d, m, x = s.split()
    return int(d) + int(m) / 60.0 + float(x) / 3600.0

def ring(lat, lon, r=15000.0, n=72):
    pts = []
    for i in range(n):
        lo, la, _ = G.fwd(lon, lat, i * 360.0 / n, r)
        pts.append("%.5f,%.5f,0" % (lo, la))
    pts.append(pts[0])
    return " ".join(pts)

def main(src, out, asof):
    rows = list(csv.DictReader(open(src, encoding="utf-8")))
    for r in rows:
        r["lat"], r["lon"] = dd(r["lat_dms"]), -dd(r["lon_dms"])
        assert 39.5 < r["lat"] < 45.5 and -80.5 < r["lon"] < -71.5, r  # inside the NY region
    assert len({r["id"] for r in rows}) == len(rows)
    groups = [("NYSNet - New York", [r for r in rows if not r["id"].startswith(("VT", "MA", "CT", "NJ"))]),
              ("NYSNet - border stations (VT, MA, CT, NJ)", [r for r in rows if r["id"].startswith(("VT", "MA", "CT", "NJ"))])]
    k = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<kml xmlns="http://www.opengis.net/kml/2.2"><Document>',
         '<name>NYSNet stations (NYSDOT)</name>',
         '<description>%d reference stations from the NYSDOT list, %s. Rings are 15 km, drawn to match the GEODNET layer. NYSNet is a network: the VRS and network mount points work between stations, so a gap between rings is not a gap in coverage. The rings matter for the nearest-station mount point and for PPK baselines.</description>' % (len(rows), escape(asof)),
         '<Style id="ring"><LineStyle><color>%s</color><width>15</width></LineStyle></Style>' % COLOR,
         '<Style id="pin"><IconStyle><color>%s</color><scale>1.1</scale><Icon><href>http://maps.google.com/mapfiles/kml/pushpin/wht-pushpin.png</href></Icon><hotSpot x="20" y="2" xunits="pixels" yunits="pixels"/></IconStyle></Style>' % COLOR]
    n = 0
    for name, grp in groups:
        k.append('<Folder><name>%s</name><open>0</open>' % escape(name))
        for r in sorted(grp, key=lambda r: (-r["lat"], r["lon"])):
            label = "%s %s" % (r["id"], r["name"])
            k.append('<Folder><name>%s</name>' % escape(label))
            k.append('<Placemark><name>%s Radius</name><styleUrl>#ring</styleUrl><LineString><tessellate>1</tessellate><coordinates>%s</coordinates></LineString></Placemark>' % (escape(r["id"]), ring(r["lat"], r["lon"])))
            k.append('<Placemark><name>%s</name><description>NYSNet station %s (%s), RTCM ID %s. Coordinate source on the NYSDOT list: %s.</description><styleUrl>#pin</styleUrl><Point><coordinates>%.6f,%.6f,0</coordinates></Point></Placemark>' % (escape(label), escape(r["id"]), escape(r["name"]), escape(r["rtcm_id"]), escape(r["source"]), r["lon"], r["lat"]))
            k.append('</Folder>')
            n += 1
        k.append('</Folder>')
    k.append('</Document></kml>')
    kml = "\n".join(k)
    minidom.parseString(kml.encode("utf-8"))  # validate
    assert n == len(rows), (n, len(rows))
    zi = zipfile.ZipInfo("doc.kml", date_time=(1980, 1, 1, 0, 0, 0))  # fixed date: same data gives the same file
    zi.compress_type = zipfile.ZIP_DEFLATED
    with zipfile.ZipFile(out, "w") as z:
        z.writestr(zi, kml)
    print("stations", n, "kml bytes", len(kml), "->", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
