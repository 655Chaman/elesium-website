#!/usr/bin/env python3
"""OGC KML 2.2 Local Authority Map Builder (Adrian Gana Methodology).

Generates standards-compliant OGC KML 2.2 maps from project_config.json and/or
CLI flags with:
1. Primary business/entity hub placemark with rich HTML CDATA description
   (address, coordinates, website, phone, Google Maps CID URL, YouTube URL).
2. Multi-point driving direction vectors from surrounding landmarks or computed
   geodesic approach corridors.
3. Configurable geodesic service radius polygons (default: 5km, 10km, 25km).
4. Zero brand hardcoding; compatible with Google My Maps and Google Earth.
"""

from __future__ import annotations

import argparse
import html
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

EARTH_RADIUS_KM = 6371.0
DEFAULT_RADII_KM: Tuple[float, ...] = (5.0, 10.0, 25.0)


def destination_point(
    lat: float,
    lon: float,
    bearing_deg: float,
    distance_km: float,
) -> Tuple[float, float]:
    """Calculates destination (lat, lon) given start point, bearing, and distance in km."""
    lat1 = math.radians(lat)
    lon1 = math.radians(lon)
    bearing = math.radians(bearing_deg)
    ang_dist = distance_km / EARTH_RADIUS_KM

    lat2 = math.asin(
        math.sin(lat1) * math.cos(ang_dist)
        + math.cos(lat1) * math.sin(ang_dist) * math.cos(bearing)
    )
    lon2 = lon1 + math.atan2(
        math.sin(bearing) * math.sin(ang_dist) * math.cos(lat1),
        math.cos(ang_dist) - math.sin(lat1) * math.sin(lat2),
    )
    return round(math.degrees(lat2), 6), round(math.degrees(lon2), 6)


def generate_circle_coordinates(
    lat: float,
    lon: float,
    radius_km: float,
    num_points: int = 36,
) -> List[Tuple[float, float]]:
    """Calculates geodesic boundary points (lon, lat) forming a closed circle."""
    points: List[Tuple[float, float]] = []
    for i in range(num_points + 1):
        bearing = (i * 360.0) / num_points
        p_lat, p_lon = destination_point(lat, lon, bearing, radius_km)
        points.append((p_lon, p_lat))
    return points


def generate_default_approach_landmarks(
    lat: float,
    lon: float,
    distance_km: float = 10.0,
) -> List[Tuple[str, float, float]]:
    """Generates 8 cardinal/intercardinal approach vectors when no custom landmarks exist."""
    bearings = [
        ("North Corridor Approach", 0.0),
        ("Northeast Corridor Approach", 45.0),
        ("East Corridor Approach", 90.0),
        ("Southeast Corridor Approach", 135.0),
        ("South Corridor Approach", 180.0),
        ("Southwest Corridor Approach", 225.0),
        ("West Corridor Approach", 270.0),
        ("Northwest Corridor Approach", 315.0),
    ]
    landmarks: List[Tuple[str, float, float]] = []
    for label, deg in bearings:
        lm_lat, lm_lon = destination_point(lat, lon, deg, distance_km)
        landmarks.append((label, lm_lat, lm_lon))
    return landmarks


def _format_address(raw_address: Any) -> str:
    if isinstance(raw_address, dict):
        parts = [
            raw_address.get("street", ""),
            raw_address.get("city", ""),
            raw_address.get("region", ""),
            raw_address.get("postal_code", ""),
            raw_address.get("country", ""),
        ]
        return ", ".join(p for p in parts if p)
    return str(raw_address or "").strip()


def _parse_landmarks(raw_landmarks: Any, hub_lat: float, hub_lon: float) -> List[Tuple[str, float, float]]:
    parsed: List[Tuple[str, float, float]] = []
    if isinstance(raw_landmarks, list):
        for item in raw_landmarks:
            if isinstance(item, dict) and "lat" in item and "lon" in item:
                parsed.append((str(item.get("name", "Approach Point")), float(item["lat"]), float(item["lon"])))
            elif isinstance(item, (list, tuple)) and len(item) >= 3:
                parsed.append((str(item[0]), float(item[1]), float(item[2])))
    if not parsed:
        return generate_default_approach_landmarks(hub_lat, hub_lon)
    return parsed


def build_kml(
    name: str,
    lat: float,
    lon: float,
    website: str = "",
    phone: str = "",
    cid_url: str = "",
    youtube_url: str = "",
    address: str = "",
    summary: str = "",
    landmarks: Optional[List[Tuple[str, float, float]]] = None,
    radii_km: Sequence[float] = DEFAULT_RADII_KM,
) -> str:
    """Builds an OGC KML 2.2 XML document with driving vectors and geodesic rings."""
    safe_name = html.escape(name)
    maps_url = f"https://maps.google.com/?q={lat},{lon}"
    coord_label = f"GPS: {lat}, {lon}"

    desc_rows = [f"<h3>{safe_name}</h3>"]
    if summary:
        desc_rows.append(f"<p>{html.escape(summary)}</p>")
    if address:
        desc_rows.append(f"<p><b>Address:</b> {html.escape(address)}</p>")
    if phone:
        desc_rows.append(f"<p><b>Telephone:</b> {html.escape(phone)}</p>")
    desc_rows.append(f'<p><b>Coordinates:</b> <a href="{html.escape(maps_url)}">{coord_label}</a></p>')
    if website:
        safe_web = html.escape(website)
        desc_rows.append(f'<p><b>Official Website:</b> <a href="{safe_web}">{safe_web}</a></p>')
    if cid_url:
        safe_cid = html.escape(cid_url)
        desc_rows.append(f'<p><b>Google Maps CID:</b> <a href="{safe_cid}">{safe_cid}</a></p>')
    if youtube_url:
        safe_yt = html.escape(youtube_url)
        desc_rows.append(f'<p><b>Video Walkthrough:</b> <a href="{safe_yt}">{safe_yt}</a></p>')

    cdata_html = "\n      ".join(desc_rows)
    active_landmarks = landmarks if landmarks else generate_default_approach_landmarks(lat, lon)

    kml: List[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<kml xmlns="http://www.opengis.net/kml/2.2">',
        "  <Document>",
        f"    <name>{safe_name} - Local Authority &amp; Driving Vectors</name>",
        "    <description><![CDATA[",
        f"      {cdata_html}",
        "    ]]></description>",
        '    <Style id="hubPoint">',
        "      <IconStyle>",
        "        <scale>1.4</scale>",
        "        <Icon><href>http://maps.google.com/mapfiles/kml/paddle/red-stars.png</href></Icon>",
        "      </IconStyle>",
        "    </Style>",
        '    <Style id="vectorRoute">',
        "      <LineStyle>",
        "        <color>ff0000ff</color>",
        "        <width>4</width>",
        "      </LineStyle>",
        "    </Style>",
        '    <Style id="radiusBoundary">',
        "      <LineStyle><color>7f00ffff</color><width>2</width></LineStyle>",
        "      <PolyStyle><color>1aff0000</color></PolyStyle>",
        "    </Style>",
        "",
        "    <!-- FOCAL ENTITY NODE PLACEMARK -->",
        "    <Placemark>",
        f"      <name>{safe_name}</name>",
        "      <description><![CDATA[",
        f"        {cdata_html}",
        "      ]]></description>",
        "      <styleUrl>#hubPoint</styleUrl>",
        "      <Point>",
        f"        <coordinates>{lon},{lat},0</coordinates>",
        "      </Point>",
        "    </Placemark>",
        "",
        "    <!-- CONVERGENT DRIVING DIRECTION VECTORS -->",
        "    <Folder>",
        f"      <name>Driving Direction Vectors to {safe_name}</name>",
    ]

    for lm_name, lm_lat, lm_lon in active_landmarks:
        safe_lm = html.escape(lm_name)
        kml.extend([
            "      <Placemark>",
            f"        <name>Route: {safe_lm} -&gt; {safe_name}</name>",
            f"        <description>Driving approach vector from {safe_lm} ({lm_lat}, {lm_lon}) to {safe_name}.</description>",
            "        <styleUrl>#vectorRoute</styleUrl>",
            "        <LineString>",
            "          <tessellate>1</tessellate>",
            f"          <coordinates>{lm_lon},{lm_lat},0 {lon},{lat},0</coordinates>",
            "        </LineString>",
            "      </Placemark>",
        ])

    kml.extend([
        "    </Folder>",
        "",
        "    <!-- GEODESIC SERVICE RADIUS POLYGONS -->",
        "    <Folder>",
        f"      <name>{safe_name} Geodesic Service Radii</name>",
    ])

    for radius_km in radii_km:
        poly_coords = generate_circle_coordinates(lat, lon, float(radius_km))
        coord_str = " ".join(f"{p[0]},{p[1]},0" for p in poly_coords)
        label_km = int(radius_km) if float(radius_km).is_integer() else radius_km
        kml.extend([
            "      <Placemark>",
            f"        <name>{label_km}km Service Radius - {safe_name}</name>",
            "        <styleUrl>#radiusBoundary</styleUrl>",
            "        <Polygon>",
            "          <outerBoundaryIs>",
            "            <LinearRing>",
            f"              <coordinates>{coord_str}</coordinates>",
            "            </LinearRing>",
            "          </outerBoundaryIs>",
            "        </Polygon>",
            "      </Placemark>",
        ])

    kml.extend([
        "    </Folder>",
        "  </Document>",
        "</kml>",
    ])

    return "\n".join(kml) + "\n"


def load_config(config_path: Optional[Path]) -> Dict[str, Any]:
    if not config_path:
        return {}
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    return json.loads(config_path.read_text(encoding="utf-8"))


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="OGC KML 2.2 Geotagged Authority Map Builder"
    )
    parser.add_argument("--config", type=str, default=None, help="Path to project_config.json")
    parser.add_argument("--name", type=str, default=None, help="Entity or location name")
    parser.add_argument("--lat", type=float, default=None, help="Hub latitude (decimal degrees)")
    parser.add_argument("--lon", type=float, default=None, help="Hub longitude (decimal degrees)")
    parser.add_argument("--website", type=str, default=None, help="Canonical website URL")
    parser.add_argument("--phone", type=str, default=None, help="NAP telephone number")
    parser.add_argument("--cid-url", type=str, default=None, help="Google Maps CID URL")
    parser.add_argument("--youtube-url", type=str, default=None, help="YouTube walkthrough or channel URL")
    parser.add_argument("--address", type=str, default=None, help="Formatted street address")
    parser.add_argument("--landmarks", type=str, default=None, help="Path to landmarks JSON file")
    parser.add_argument(
        "--radii",
        type=str,
        default="5,10,25",
        help="Comma-separated geodesic ring radii in km (default: 5,10,25)",
    )
    parser.add_argument("--output", type=str, default="local_authority_map.kml", help="Output .kml file path")
    parser.add_argument("--json", action="store_true", help="Print JSON summary to stdout")
    args = parser.parse_args(argv)

    try:
        cfg = load_config(Path(args.config)) if args.config else {}
    except Exception as exc:
        print(f"[-] Failed to load config: {exc}", file=sys.stderr)
        return 2

    geo = cfg.get("geo", {}) if isinstance(cfg.get("geo"), dict) else {}
    locs = cfg.get("locations", []) if isinstance(cfg.get("locations"), list) else []
    first_loc = locs[0] if locs and isinstance(locs[0], dict) else {}
    name = args.name or cfg.get("brand_name") or cfg.get("legal_entity_name")
    lat = args.lat if args.lat is not None else (geo.get("latitude") if geo.get("latitude") is not None else first_loc.get("lat"))
    lon = args.lon if args.lon is not None else (geo.get("longitude") if geo.get("longitude") is not None else (first_loc.get("lng") if first_loc.get("lng") is not None else first_loc.get("lon")))

    if not name or lat is None or lon is None:
        print(
            "[-] Missing required parameters: provide --name, --lat, --lon or a --config containing brand_name and geo.latitude/longitude.",
            file=sys.stderr,
        )
        return 2

    lat_f = float(lat)
    lon_f = float(lon)
    website = args.website or cfg.get("domain_url", "")
    phone = args.phone or cfg.get("telephone", "")
    cid_url = args.cid_url or cfg.get("cid_url", "")
    youtube_url = args.youtube_url or cfg.get("youtube_url", "")
    address = args.address or _format_address(cfg.get("address"))
    summary = cfg.get("tagline", "")

    raw_landmarks = cfg.get("landmarks") or geo.get("landmarks")
    if args.landmarks:
        lm_path = Path(args.landmarks)
        if not lm_path.exists():
            print(f"[-] Landmarks file not found: {lm_path}", file=sys.stderr)
            return 2
        raw_landmarks = json.loads(lm_path.read_text(encoding="utf-8"))

    landmarks = _parse_landmarks(raw_landmarks, lat_f, lon_f)
    radii = [float(r.strip()) for r in args.radii.split(",") if r.strip()]

    kml_text = build_kml(
        name=name,
        lat=lat_f,
        lon=lon_f,
        website=website,
        phone=phone,
        cid_url=cid_url,
        youtube_url=youtube_url,
        address=address,
        summary=summary,
        landmarks=landmarks,
        radii_km=radii,
    )

    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(kml_text, encoding="utf-8")

    result = {
        "output_path": str(out_path),
        "entity_name": name,
        "coordinates": {"lat": lat_f, "lon": lon_f},
        "driving_vectors_count": len(landmarks),
        "radii_km": radii,
        "bytes_written": len(kml_text.encode("utf-8")),
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(
            f"[+] Generated OGC KML 2.2 map at {out_path} "
            f"({len(landmarks)} driving vectors, radii={radii} km)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
