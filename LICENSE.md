# Licence

## OpenStreetMap data (`osm_cache/` in the release assets)

The snapshots published as release assets of this repository contain data from
[OpenStreetMap](https://www.openstreetmap.org/).

**© OpenStreetMap contributors.** The data is available under the
[Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The full licence text
is at https://opendatacommons.org/licenses/odbl/1-0/, and OpenStreetMap's copyright and attribution
guidance is at https://www.openstreetmap.org/copyright.

In short, and the licence itself is what counts:

- you may copy, distribute and use the data, and make works from it;
- **attribute** OpenStreetMap and its contributors in any public use, and make clear that the data is
  under ODbL;
- **share alike:** if you publicly use an altered version of the data, or a database built from it,
  offer it under ODbL as well.

The snapshots are unaltered extracts for an area: up to `osm-data-v4` Overpass API answers, merged; from
`osm-data-v5` a cut from [Geofabrik](https://download.geofabrik.de/)'s dated extract of Finland. Each file
carries the copyright line in `osm3s.copyright`.

## City of Helsinki data (`city_registers/` in the release assets, from `osm-data-v4`)

**© City of Helsinki.** Records from the city's open map service (kartta.hel.fi: YLRE street and park
registers, tree register, buildings) and CityInfra (cityinfra.api.hel.fi), fetched on the date in each
file's `meta`. They are extracts: the areas above, only the properties we use, otherwise unchanged.
**Attribute** the City of Helsinki in any public use. The city's own terms apply; this repository adds none.

## DigiRoad data (`digiroad/` in the release assets, from `osm-data-v6`)

**© Väylävirasto (Finnish Transport Infrastructure Agency), Digiroad.** From the open WFS
(avoinapi.vaylapilvi.fi), fetched at the time in each file's `area_meta`, under
[Creative Commons Attribution 4.0 (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). They are
extracts: four layers for the areas above, the features themselves unaltered. **Attribute** Väylävirasto /
Digiroad in any public use.

## The scripts and documents

`fetch_snapshot.py`, the manifests and this repository's documents are under the MIT licence:

```
MIT License

Copyright (c) 2026 Open-TLC

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
associated documentation files (the "Software"), to deal in the Software without restriction, including
without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the
following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial
portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT
LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO
EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE
USE OR OTHER DEALINGS IN THE SOFTWARE.
```
