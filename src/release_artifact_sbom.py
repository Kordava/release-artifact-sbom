"""Build a CycloneDX document from measured local release artifacts."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote


def collect(catalog):
    """Match declared Python packages to files and calculate their SHA-256."""
    base = catalog.resolve().parent
    components = []
    packages = json.loads(catalog.read_text(encoding="utf-8"))
    seen = set()
    for package in packages:
        name, version, relative = (package[key] for key in ("name", "version", "artifact"))
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", name, re.I) or not version:
            raise ValueError(f"invalid package coordinate: {name!r} {version!r}")
        canonical = re.sub(r"[-_.]+", "-", name.lower())
        purl = f"pkg:pypi/{canonical}@{quote(version, safe='')}"
        path = (base / relative).resolve()
        if Path(relative).is_absolute() or base not in path.parents:
            raise ValueError(f"artifact escapes the release: {relative}")
        if purl in seen:
            raise ValueError(f"duplicate package coordinate: {purl}")
        seen.add(purl)
        if not path.is_file():
            print(f"{name}: {relative}: missing artifact", file=sys.stderr)
            continue
        with path.open("rb") as artifact:
            digest = hashlib.file_digest(artifact, "sha256").hexdigest()
        components.append({"type": "library", "name": name, "version": version, "purl": purl,
                           "hashes": [{"alg": "SHA-256", "content": digest}]})
    return {"bomFormat": "CycloneDX", "specVersion": "1.5", "version": 1, "components": components}


def main():
    """Print the artifact-backed bill of materials to stdout."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    try:
        result = collect(parser.parse_args().catalog)
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0
