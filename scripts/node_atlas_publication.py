"""Publish the independent Node Atlas from approved Git objects without source copies."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from mkdocs.exceptions import ConfigurationError
from mkdocs.structure.files import File

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "https://github.com/ecological-interaction/ecological-node-atlas"
PLACEHOLDER = "<!-- NODE_ATLAS_PINNED_SOURCE -->\n"
EXPECTED = {'docs/assets/regional-atlas/ATTRIBUTION.txt': 'assets/regional-atlas/ATTRIBUTION.txt',
 'docs/assets/regional-atlas/atlas.css': 'assets/regional-atlas/atlas.css',
 'docs/assets/regional-atlas/atlas.js': 'assets/regional-atlas/atlas.js',
 'docs/assets/regional-atlas/boundaries/rn-0001/boundary_display.geojson': 'assets/regional-atlas/boundaries/rn-0001/boundary_display.geojson',
 'docs/assets/regional-atlas/boundaries/rn-0001/boundary_silhouette-outline.svg': 'assets/regional-atlas/boundaries/rn-0001/boundary_silhouette-outline.svg',
 'docs/assets/regional-atlas/boundaries/rn-0001/boundary_silhouette.svg': 'assets/regional-atlas/boundaries/rn-0001/boundary_silhouette.svg',
 'docs/assets/regional-atlas/boundaries/rn-0002/DATA-LICENCE.txt': 'assets/regional-atlas/boundaries/rn-0002/DATA-LICENCE.txt',
 'docs/assets/regional-atlas/boundaries/rn-0002/boundary_display.geojson': 'assets/regional-atlas/boundaries/rn-0002/boundary_display.geojson',
 'docs/assets/regional-atlas/boundaries/rn-0002/boundary_silhouette-outline.svg': 'assets/regional-atlas/boundaries/rn-0002/boundary_silhouette-outline.svg',
 'docs/assets/regional-atlas/boundaries/rn-0002/boundary_silhouette.svg': 'assets/regional-atlas/boundaries/rn-0002/boundary_silhouette.svg',
 'docs/assets/regional-atlas/boundaries/rn-0002/provenance.json': 'assets/regional-atlas/boundaries/rn-0002/provenance.json',
 'docs/assets/regional-atlas/boundaries/rn-0003/DATA-LICENCE.txt': 'assets/regional-atlas/boundaries/rn-0003/DATA-LICENCE.txt',
 'docs/assets/regional-atlas/boundaries/rn-0003/boundary_display.geojson': 'assets/regional-atlas/boundaries/rn-0003/boundary_display.geojson',
 'docs/assets/regional-atlas/boundaries/rn-0003/boundary_silhouette-outline.svg': 'assets/regional-atlas/boundaries/rn-0003/boundary_silhouette-outline.svg',
 'docs/assets/regional-atlas/boundaries/rn-0003/boundary_silhouette.svg': 'assets/regional-atlas/boundaries/rn-0003/boundary_silhouette.svg',
 'docs/assets/regional-atlas/boundaries/rn-0003/provenance.json': 'assets/regional-atlas/boundaries/rn-0003/provenance.json',
 'docs/assets/regional-atlas/boundaries/rn-0003/regional-reference-map.svg': 'assets/regional-atlas/boundaries/rn-0003/regional-reference-map.svg',
 'docs/assets/regional-atlas/boundaries/rn-0001/DATA-LICENCE.txt': 'assets/regional-atlas/boundaries/rn-0001/DATA-LICENCE.txt',
 'docs/assets/regional-atlas/boundaries/rn-0001/provenance.json': 'assets/regional-atlas/boundaries/rn-0001/provenance.json',
 'docs/assets/regional-atlas/boundaries/rn-0001/reference-map-data.geojson': 'assets/regional-atlas/boundaries/rn-0001/reference-map-data.geojson',
 'docs/assets/regional-atlas/boundaries/rn-0001/regional-reference-map.svg': 'assets/regional-atlas/boundaries/rn-0001/regional-reference-map.svg',
 'docs/assets/regional-atlas/boundaries/rn-0002/reference-map-data.geojson': 'assets/regional-atlas/boundaries/rn-0002/reference-map-data.geojson',
 'docs/assets/regional-atlas/boundaries/rn-0002/regional-reference-map.svg': 'assets/regional-atlas/boundaries/rn-0002/regional-reference-map.svg',
 'docs/assets/regional-atlas/globe.js': 'assets/regional-atlas/globe.js',
 'docs/assets/regional-atlas/ne_10m_land_display.geojson': 'assets/regional-atlas/ne_10m_land_display.geojson',
 'docs/assets/regional-atlas/regional-nodes-and-comparative-atlas.svg': 'assets/regional-atlas/regional-nodes-and-comparative-atlas.svg',
 'docs/assets/regional-atlas/registry.json': 'assets/regional-atlas/registry.json',
 'docs/assets/regional-atlas/vendor/LICENSE.txt': 'assets/regional-atlas/vendor/LICENSE.txt',
 'docs/assets/regional-atlas/vendor/maplibre-gl.css': 'assets/regional-atlas/vendor/maplibre-gl.css',
 'docs/assets/regional-atlas/vendor/maplibre-gl.js': 'assets/regional-atlas/vendor/maplibre-gl.js',
 'docs/assets/regional-atlas/vendor/maplibre-gl.js.map': 'assets/regional-atlas/vendor/maplibre-gl.js.map',
 'docs/index.md': 'index.md',
 'docs/notebooks/rn-0001/index.md': 'notebooks/rn-0001/index.md',
 'docs/notebooks/rn-0002/index.md': 'notebooks/rn-0002/index.md',
 'docs/notebooks/rn-0003/index.md': 'notebooks/rn-0003/index.md'}


def manifest():
    data = json.loads((ROOT / "publications/node-atlas.json").read_text())
    items = data.get("files", [])
    if (data.get("repository") != REPOSITORY
            or not re.fullmatch(r"[0-9a-f]{40}", data.get("commit", ""))
            or len(items) != len(EXPECTED)
            or {item.get("source"): item.get("page") for item in items} != EXPECTED
            or any(not re.fullmatch(r"[0-9a-f]{64}", item.get("sha256", "")) for item in items)):
        raise ConfigurationError("Unexpected Node Atlas source, commit, allowlist or checksum.")
    return data


def read_file(source, commit, item):
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(source), "show", f"{commit}:{item['source']}"],
        capture_output=True,
    )
    if result.returncode or hashlib.sha256(result.stdout).hexdigest() != item["sha256"]:
        raise ConfigurationError("Pinned Node Atlas content unavailable or checksum mismatch; check NODE_ATLAS_SOURCE.")
    return result.stdout


def on_files(files, config):
    data = manifest()
    if os.environ.get("GITHUB_ACTIONS", "").lower() == "true" and not os.environ.get("NODE_ATLAS_SOURCE", "").strip():
        raise ConfigurationError("Hosted builds require NODE_ATLAS_SOURCE.")
    source = Path(os.environ.get("NODE_ATLAS_SOURCE", str(ROOT.parent / "ecological-node-atlas"))).expanduser()
    home = files.get_file_from_path("index.md")
    if home is None or home.content_string != PLACEHOLDER:
        raise ConfigurationError("Node Atlas requires its reserved homepage placeholder; preserve the former homepage at About.")
    if any(f.src_uri in set(EXPECTED.values()) - {"index.md"} for f in files):
        raise ConfigurationError("Node Atlas publication destination already exists.")
    # Verify the complete allowlist before adding any generated pages or binary assets.
    contents = [(item, read_file(source, data["commit"], item)) for item in data["files"]]
    files.remove(home)
    for item, content in contents:
        files.append(File.generated(config, item["page"], content=content))
    return files
