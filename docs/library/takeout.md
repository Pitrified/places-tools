# Takeout parsers

The `places_tools.takeout` package parses Google Takeout exports into typed `SavedList` models.

## Supported formats

**CSV** (`parse_csv`) - Handles both English (`Title`, `Note`, `URL`, `Comment`) and Italian (`Titolo`, `Nota`, `URL`, `Commento`) column headers, plus saved-at columns (`Created`, `Updated`, `Data di creazione`, `Aggiornato`). The list name is derived from the filename stem. Encoding is `utf-8-sig` to handle BOM markers. When two columns map to the same canonical field (e.g. both `Note` and `Comment`), the first non-empty value wins.

**GeoJSON** (`parse_geojson`) - Handles Google Maps GeoJSON `FeatureCollection` exports. Extracts coordinates (converting from GeoJSON `[lng, lat]` order), place names (from `name` or nested `location.name`), and Google Maps URLs under any of the common property keys (`google_maps_url`, `Google Maps URL`, `url`).

Both parsers populate `place_id` whenever it can be extracted from the URL via `places_tools.takeout.url_utils.extract_place_id_from_url`. Recognised URL shapes:

- `?q=place_id:ChIJ...`
- `?query_place_id=ChIJ...`
- `/maps/place/.../!1sChIJ...` (data-encoded URLs)

The CSV parser also fills `saved_at` from any recognised timestamp column using ISO-8601 parsing (with `Z` normalised to `+00:00`).

## Auto-detection

`parse_takeout(path)` inspects the file extension and dispatches to the correct parser:

- `.csv` files go through `parse_csv`
- `.json` / `.geojson` files go through `parse_geojson`
- Other extensions raise `UnsupportedTakeoutFormatError`

## Usage

```python
from pathlib import Path
from places_tools.takeout.parse_takeout import parse_takeout

saved_list = parse_takeout(Path("Favourites.csv"))
for sp in saved_list.places:
    print(sp.name, sp.url)
```
