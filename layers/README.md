# Google Earth layers

- `rtk-link.kml`: the one file to open in Google Earth. It holds two network links, GEODNET and NYSNet, and each refreshes every hour.
- `geodnet-stations.kmz`: every tracked GEODNET (Pilotbyte) station in NY, PA, VT, CT, MA, OH and NJ, with an orange pin and a 15 km ring. Rebuilt by WF 36 (Pilotbyte station check) on the Automation Server each Monday. Do not edit by hand.
- `nysnet-stations.kmz`: the NYSDOT NYSNet reference stations (58, including the border stations in VT, MA, CT and NJ), with a blue pin and a 15 km ring. Built by hand from the NYSDOT coordinate list dated October 14, 2025. NYSNet is a network, so a gap between rings is not a gap in coverage.
- `geodnet-link.kml`: the older link, GEODNET only. Still works.
- `tools/build_geodnet_layer.py`: builds the GEODNET KMZ from the station register JSON. Usage: `python3 build_geodnet_layer.py register.json geodnet-stations.kmz` (needs pyproj).
- `tools/build_nysnet_layer.py` and `tools/nysnet-stations.csv`: build the NYSNet KMZ. To update, edit the CSV from the NYSDOT list at cors.dot.ny.gov, then run `python3 build_nysnet_layer.py nysnet-stations.csv ../nysnet-stations.kmz "coordinates as of <date>"`.
- `geodnet-test.kml`: the Dec 30, 2026 test file. No longer linked.
