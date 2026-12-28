# OSM snapshots

Fixed, versioned snapshots of public data for the intersection areas we work on: OpenStreetMap and, from
`osm-data-v4`, City of Helsinki registers. They save the
public servers from repeated requests and make runs and tests faster and repeatable: everyone reads the
same data, and nobody waits for a server.

Data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the
[Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). City register data
© City of Helsinki. See
[LICENSE.md](LICENSE.md).

## Releases

The data is not in git. Each snapshot is a **release asset**, and a manifest in `manifests/` pins each
file in it by sha256.

| Release | Area | OSM as of | Files | Size |
|---|---|---|---|---|
| [`osm-data-v4`](https://github.com/Open-TLC/osm-snapshots/releases/tag/osm-data-v4) | as `osm-data-v3` | as v3; city registers: 2026-12-28 | the three `osm_cache/` files of v3 (same bytes) + `city_registers/area_helsinki.json`, `area_540.json`, `area_725.json` | 16.7 MB `tar.gz` |
| [`osm-data-v3`](https://github.com/Open-TLC/osm-snapshots/releases/tag/osm-data-v3) | `osm-data-v2` + fi.helsinki.540 (60.2403–60.2582 N, 25.0141–25.0503 E) + fi.helsinki.725 (60.2227–60.2407 N, 25.0614–25.0976 E), about 2 × 2 km each | Helsinki: as v2; 540, 725: 2026-12-02 06:58–07:10 UTC | `osm_cache/area_helsinki.json` (40 MB, same bytes as v2), `osm_cache/area_540.json` (1.4 MB), `osm_cache/area_725.json` (2.5 MB) | 7.1 MB `tar.gz` |
| [`osm-data-v2`](https://github.com/Open-TLC/osm-snapshots/releases/tag/osm-data-v2) | Helsinki: 60.1511–60.2171 N, 24.8807–25.0686 E (about 7 × 10 km) | 2026-11-27 11:44–13:11 UTC | `osm_cache/area_helsinki.json` (40 MB) | 6.5 MB `tar.gz` |

`osm-data-v2` covers the 107 signalised intersections Junctionary extracts, plus a 1000 m margin. It has
79,057 elements with metadata and 219,640 skeleton nodes. There is no `osm-data-v1` here: that build left
gaps between its tiles and was withdrawn before it was used.

`osm-data-v3` adds two intersections outside the v2 area, each with its own file and a 1000 m margin. The v2 file is unchanged, and no area overlaps another, so the OSM extractor's file order does not matter.

`osm-data-v4` adds City of Helsinki register data for the same three areas. The OSM files are unchanged.

Rules:

- **An asset is never replaced.** A new snapshot gets a new tag and a new manifest, in the same commit.
- Consumers **pin a manifest** (copy it into their own repo) and check the hashes after downloading. A
  manifest here says what a release holds; the copy in your repo says what you use.

## Use

No token is needed: the repo is public.

```sh
python3 fetch_snapshot.py manifests/osm-data-v4.sha256 --dest DIR    # download, check, install
python3 fetch_snapshot.py manifests/osm-data-v4.sha256 --dest DIR --check
```

`fetch_snapshot.py` is one stdlib-only file (Python 3.10.12, 3.11.4, 3.12 or later). Copy it next to
your pinned manifest. It downloads the asset, unpacks only the files the manifest names into a staging
folder, checks their hashes, and copies them to `DIR` only when all match. It does nothing when `DIR`
already matches.

Without the script:

```sh
curl -LO https://github.com/Open-TLC/osm-snapshots/releases/download/osm-data-v4/osm-data-v4.tar.gz
tar xzf osm-data-v4.tar.gz && sha256sum -c manifests/osm-data-v4.sha256
```

**With the OSM extractor** ([Open-TLC/osm_extractor](https://github.com/Open-TLC/osm_extractor)): use
`--dest <osm_extractor>/tmp`. The OSM files land in `tmp/osm_cache/`, and the extractor reads it wherever it
covers the requested area. An area outside the snapshot is still fetched from Overpass.

## Format

Each file in `osm_cache/` is an Overpass API answer in JSON, the form the OSM extractor's cache reads:

- `osm3s`: the Overpass OSM base time and the ODbL copyright line;
- `cache_meta`:
  - `name`, `bbox` (south, west, north, east);
  - `release`;
  - `fetched_at`;
  - `osm_base` (oldest and newest tile);
  - `tiles`;
  - `margin_m`;
- `elements`: the OSM elements. The roads, paths, rail and signal features the extractor asks for come
  with metadata (`version`, `timestamp`, tags). Then come the "skeleton" nodes those ways use, with
  positions only.

Each file in `city_registers/` holds the city's records for the same area, in EPSG:3879 (east, north):

- `meta`: `bbox`, `crs`, `fetched_utc`, `rights_holder`, `sources`;
- `layers`: GeoJSON features by layer name, with only the properties we use: carriageway areas, lamp posts
  and stop shelters (YLRE), trees (tree register), buildings;
- `cip_portals`: sign portal mounts from CityInfra.

## How a snapshot is made

[Junctionary](https://github.com/conveqs-fi/Junctionary) builds the snapshots (`python -m junctionary
osm-data build`).

1. **The area:** the positions of all its intersections, plus a margin.
2. **Fetching:** the area is fetched from Overpass in overlapping square tiles of about 1.5 km, with the OSM
   extractor's own query. Failed tiles are retried in later rounds.
   - A server whose data is more than 48 h old is refused, because mirrors can lag by months.
   - Tiles more than 48 h apart are refused too.
3. **Merging:** for an element in several tiles, the highest OSM version wins, and an element with metadata
   beats a skeleton node.
4. **Checking:** the build refuses a snapshot in which any way inside the area lacks one of its nodes.
   Only the outer edge of the area is cut, and the margin keeps that edge away from every intersection.

A new release is made rarely: when intersections are added outside the covered area, or to take in newer
OSM edits.

The city register files are built with `tools/build_city_registers.py` of the drawing extractor. It takes
the areas from the OSM files and refuses to write when a layer is empty or its record count differs from the
count the server gives.

## Adding a release

1. Build it (for example with Junctionary), then check it.
2. Create release `<tag>` here and upload `<tag>.tar.gz`.
3. Commit `manifests/<tag>.sha256` and add the row to the table above, in one commit.
4. Never replace an asset; never delete one that something may have pinned.

## Contact

Issues in this repo. For the OSM data itself, fix it in OpenStreetMap; the next snapshot takes it in.
