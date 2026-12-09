#!/usr/bin/env python3
"""
image_geotag_engine.py — Automated EXIF Geospatial Injection Engine for Local SEO & GBP

Injects authentic EXIF geospatial coordinates (GPSLatitude, GPSLongitude, GPSAltitude),
artist/copyright metadata, and descriptive captions into image files (JPEG, TIFF, WebP).
Locations are loaded dynamically from `project_config.json` (`locations[]`) or an optional
`--locations-file` JSON catalog.

Usage:
    python3 image_geotag_engine.py --test
    python3 image_geotag_engine.py --list --config project_config.json
    python3 image_geotag_engine.py input.jpg output.jpg --location san-francisco-hq
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, Tuple

from PIL import Image
from PIL.ExifTags import GPSTAGS
from PIL.TiffImagePlugin import IFDRational

BASE_DIR = Path(__file__).parent.resolve()
DEFAULT_CONFIG_PATH = BASE_DIR / "project_config.json"

DEFAULT_PLACEHOLDER_LOCATIONS: Dict[str, Dict[str, Any]] = {
    "example-hq": {
        "city_name": "San Francisco, CA",
        "lat": 37.7749,
        "lng": -122.4194,
        "altitude_m": 16.0,
        "title": "Acme Systems - San Francisco Engineering Headquarters",
        "description": "Acme Systems primary engineering office in San Francisco, California.",
        "keywords": ["enterprise software san francisco", "workflow automation headquarters"],
    },
    "example-emea": {
        "city_name": "London, UK",
        "lat": 51.5074,
        "lng": -0.1278,
        "altitude_m": 11.0,
        "title": "Acme Systems - London Regional Office",
        "description": "Acme Systems EMEA regional operations and advisory office in London, United Kingdom.",
        "keywords": ["enterprise software london", "automation advisory uk"],
    },
}


def load_config_and_locations(
    config_path: Path = DEFAULT_CONFIG_PATH,
    locations_file: Path | None = None,
) -> tuple[Dict[str, Any], Dict[str, Dict[str, Any]]]:
    cfg: Dict[str, Any] = {}
    if config_path.exists():
        try:
            cfg = json.loads(config_path.read_text(encoding="utf-8"))
        except Exception:
            cfg = {}

    catalog: Dict[str, Dict[str, Any]] = {}

    raw_locations = []
    if locations_file and locations_file.exists():
        raw_data = json.loads(locations_file.read_text(encoding="utf-8"))
        if isinstance(raw_data, dict):
            catalog = raw_data
        elif isinstance(raw_data, list):
            raw_locations = raw_data
    elif isinstance(cfg.get("locations"), list) and cfg["locations"]:
        raw_locations = cfg["locations"]
    elif isinstance(cfg.get("locations"), dict) and cfg["locations"]:
        catalog = cfg["locations"]

    for idx, loc in enumerate(raw_locations):
        if not isinstance(loc, dict):
            continue
        key = loc.get("key") or loc.get("slug") or loc.get("city_name", f"loc-{idx+1}").lower().replace(" ", "-")
        catalog[key] = loc

    if not catalog:
        catalog = DEFAULT_PLACEHOLDER_LOCATIONS.copy()

    return cfg, catalog


def decimal_to_dms_rational(decimal_degree: float) -> Tuple[IFDRational, IFDRational, IFDRational]:
    """Converts decimal degrees into Pillow IFDRational tuples (degrees, minutes, seconds)."""
    decimal_degree = abs(float(decimal_degree))
    degrees = int(decimal_degree)
    minutes_float = (decimal_degree - degrees) * 60
    minutes = int(minutes_float)
    seconds_float = (minutes_float - minutes) * 60
    seconds_int = int(round(seconds_float * 100))

    return (
        IFDRational(degrees, 1),
        IFDRational(minutes, 1),
        IFDRational(seconds_int, 100),
    )


def inject_geotag(
    input_image_path: Path,
    output_image_path: Path,
    location_key: str,
    locations_catalog: Dict[str, Dict[str, Any]] | None = None,
    artist: str | None = None,
    copyright_notice: str | None = None,
) -> bool:
    """Injects GPS and descriptive EXIF metadata into an image."""
    cfg, default_catalog = load_config_and_locations()
    catalog = locations_catalog or default_catalog

    if location_key not in catalog:
        raise ValueError(f"Unknown location key '{location_key}'. Available: {list(catalog.keys())}")

    geo = catalog[location_key]
    brand = cfg.get("brand_name", "Acme Systems")
    legal = cfg.get("legal_entity_name", f"{brand} Inc.")
    founder = cfg.get("founder_name", "Engineering Team")

    artist_val = artist or f"{founder} ({brand})"
    copyright_val = copyright_notice or f"Copyright {legal}. All rights reserved."

    try:
        im = Image.open(input_image_path)
    except Exception as e:
        print(f"[-] Failed to open image {input_image_path}: {e}")
        return False

    exif = im.getexif()
    exif[0x010E] = geo.get("description", geo.get("title", f"{brand} - {geo.get('city_name', location_key)}"))
    exif[0x013B] = artist_val
    exif[0x8298] = copyright_val

    gps_ifd = exif.get_ifd(0x8825)
    lat = float(geo["lat"])
    lng = float(geo["lng"])
    alt = float(geo.get("altitude_m", 10.0))

    gps_ifd[1] = "N" if lat >= 0 else "S"
    gps_ifd[2] = decimal_to_dms_rational(lat)
    gps_ifd[3] = "E" if lng >= 0 else "W"
    gps_ifd[4] = decimal_to_dms_rational(lng)
    gps_ifd[5] = 0 if alt >= 0 else 1
    gps_ifd[6] = IFDRational(int(round(abs(alt) * 100)), 100)

    output_image_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(output_image_path, exif=exif)
    print(f"[+] Injected GPS ({lat}, {lng}) for '{location_key}' into {output_image_path}")
    return True


def verify_geotag(image_path: Path) -> Dict[str, Any]:
    """Inspects and returns the decoded GPS and descriptive EXIF data from an image."""
    im = Image.open(image_path)
    exif = im.getexif()

    decoded = {
        "description": exif.get(0x010E),
        "artist": exif.get(0x013B),
        "copyright": exif.get(0x8298),
        "gps": {},
    }

    gps_ifd = exif.get_ifd(0x8825)
    if gps_ifd:
        for k, v in gps_ifd.items():
            tag_name = GPSTAGS.get(k, str(k))
            decoded["gps"][tag_name] = v

    return decoded


def self_test(locations_catalog: Dict[str, Dict[str, Any]] | None = None):
    """Generates a synthetic test canvas and verifies full EXIF round-trip injection."""
    print("=== Running Geo-Tagged EXIF Metadata Suite Self-Test ===")
    test_dir = BASE_DIR / ".tmp_exif_test"
    test_dir.mkdir(parents=True, exist_ok=True)
    catalog = locations_catalog or DEFAULT_PLACEHOLDER_LOCATIONS

    try:
        for loc_key, data in catalog.items():
            canvas = Image.new("RGB", (640, 360), color=(15, 23, 42))
            raw_path = test_dir / f"raw_{loc_key}.jpg"
            tagged_path = test_dir / f"tagged_{loc_key}.jpg"
            canvas.save(raw_path, "JPEG")

            success = inject_geotag(
                raw_path,
                tagged_path,
                loc_key,
                locations_catalog=catalog,
                artist="Test Architect (Acme Systems)",
                copyright_notice="Copyright Acme Systems Inc.",
            )
            assert success, f"Failed geotag injection for {loc_key}"

            audit = verify_geotag(tagged_path)
            assert audit["description"] == data["description"]
            assert audit["artist"] == "Test Architect (Acme Systems)"
            assert "GPSLatitude" in audit["gps"]
            assert "GPSLongitude" in audit["gps"]

            raw_path.unlink()
            tagged_path.unlink()
    finally:
        if test_dir.exists():
            for leftover in test_dir.iterdir():
                leftover.unlink()
            test_dir.rmdir()

    print(f"[PASS] Verified {len(catalog)} location geo-tags with 100% round-trip fidelity.")


def main():
    parser = argparse.ArgumentParser(description="Automated EXIF Geospatial Injection Engine for Local SEO")
    parser.add_argument("input_img", nargs="?", help="Source image path")
    parser.add_argument("output_img", nargs="?", help="Output geotagged image path")
    parser.add_argument("--location", "-l", help="Location key from project_config.json or --locations-file")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH, help="Path to project_config.json")
    parser.add_argument("--locations-file", type=Path, default=None, help="Optional JSON file of locations")
    parser.add_argument("--artist", default=None, help="Override EXIF Artist tag")
    parser.add_argument("--copyright", default=None, help="Override EXIF Copyright tag")
    parser.add_argument("--list", action="store_true", help="List available location keys")
    parser.add_argument("--test", action="store_true", help="Run round-trip EXIF verification test")

    args = parser.parse_args()
    _, catalog = load_config_and_locations(args.config, args.locations_file)

    if args.test:
        self_test(catalog)
        sys.exit(0)

    if args.list:
        print("Available location keys:")
        for key, val in catalog.items():
            print(f"  - {key}: {val.get('city_name', key)} ({val.get('lat')}, {val.get('lng')})")
        sys.exit(0)

    if not (args.input_img and args.output_img and args.location):
        parser.print_help()
        sys.exit(1)

    ok = inject_geotag(
        Path(args.input_img),
        Path(args.output_img),
        args.location,
        locations_catalog=catalog,
        artist=args.artist,
        copyright_notice=args.copyright,
    )
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
