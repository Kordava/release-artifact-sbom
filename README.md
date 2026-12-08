# Release Artifact SBOM

A release engineer can reconcile a package list against real local build files. The synthetic release yields one CycloneDX component for museum-label 1.2 with the SHA-256 of its supplied bytes. The missing audio-missing artifact appears on stderr.

[Run and verify the demo](#run-and-verify-the-demo)

## Run and verify the demo

Verified on Linux with CPython 3.12.3, pip 24.0, and setuptools 80.9.0. The build interpreter needs setuptools 68 or newer.

Start in the checkout root in Bash. Install a wheel into a temporary environment and run the demo from outside the checkout.

```bash
PROJECT="$(pwd)"
RUN_DIR="$(mktemp -d)"
python3.12 -m pip wheel --no-build-isolation --no-deps --wheel-dir "$RUN_DIR" .
python3.12 -m venv "$RUN_DIR/venv"
. "$RUN_DIR/venv/bin/activate"
python -m pip install --no-index --no-deps "$RUN_DIR"/*.whl
cd "$RUN_DIR"
```

```bash
release-artifact-sbom "$PROJECT/examples/components.json" > release.cdx.json
cat release.cdx.json
python "$PROJECT/tests/test_cli.py"
```

## Engineering decision

A declared dependency can exist even when its build artifact is missing. This tool hashes each present file itself and adds a component only when its path resolves inside the catalog directory and opens as a regular file. Consumers can inspect the resulting CycloneDX 1.5 JSON alongside missing-artifact diagnostics.

See the [implementation](src/release_artifact_sbom.py) and the [regression tests](tests/test_cli.py).

## Run the tests

Run the full suite from the same temporary directory with its environment active.

```bash
python -m unittest discover -s "$PROJECT/tests" -v
```
