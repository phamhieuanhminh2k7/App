# Where the map's shapes come from
Natural Earth, downloaded on 24 December 2026 from its official GitHub, `nvkelso/natural-earth-vector`, release `v5.1.2`. The files are unchanged.

| File | What, scale | Bytes | Address |
|---|---|---|---|
| `ne_50m_admin_0_countries.geojson` | countries, 1:50 million | 3,083,490 | https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_50m_admin_0_countries.geojson |
| `ne_10m_admin_0_disputed_areas.geojson` | claimed areas, 1:10 million | 701,323 | https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_10m_admin_0_disputed_areas.geojson |

**Terms of use**, in Natural Earth's words (https://www.naturalearthdata.com/about/terms-of-use/): "All versions of Natural Earth raster + vector map data found on this website are in the public domain." and "No permission is needed to use Natural Earth." and "Crediting the authors is unnecessary."

`../build_world.py` makes `../world.json` from these two files (names, capitals, thinner borders). The tool reads only that file. No separate coast or land file: the land is the countries.
