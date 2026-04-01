# Takeout parsers

The `places_tools.takeout` package parses Google Takeout exports into typed `SavedList` models.

## Supported formats

**CSV** (`parse_csv`) - Handles both English (`Title`, `Note`, `URL`, `Comment`) and Italian (`Titolo`, `Nota`, `URL`, `Commento`) column headers. The list name is derived from the filename stem. Encoding is `utf-8-sig` to handle BOM markers.

**GeoJSON** (`parse_geojson`) - Handles Google Maps GeoJSON `FeatureCollection` exports. Extracts coordinates (converting from GeoJSON `[lng, lat]` order), place names, and Google Maps URLs from feature properties.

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
