# Google Earth layers

- `geodnet-link.kml`: open this once in Google Earth and save it to My Places. It is a network link to the station layer and refreshes every hour.
- `geodnet-stations.kmz`: every tracked GEODNET (Pilotbyte) station in NY, PA, VT, CT, MA, OH and NJ, with a pin and a 15 km ring. Rebuilt by WF 36 (Pilotbyte station check) on the Automation Server each Monday. Do not edit by hand.
- `tools/build_geodnet_layer.py`: builds the KMZ from the station register JSON. Usage: `python3 build_geodnet_layer.py register.json geodnet-stations.kmz` (needs pyproj).
- `geodnet-test.kml`: the Dec 30, 2026 test file. No longer linked.
